#!/usr/bin/env python3
"""E2 CONFIRMATION analysis (pool 5128-5255, one shot): vx042 vs ref feed038.

Primary: S(tau*=4.65) from stand-still trajectories (seed-level paired diff, 10,000 bootstrap, RNG 20261224).
Secondary: house:hard points/round, feed038 sparring, finish_by_deadline, crack rate, t_finish median.
Pre-registered verdict: SUPPORTED if delta S>0 and CI95 lower>0; REFUTED if CI95 upper<0; else INCONCLUSIVE.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
E2 = Path(__file__).resolve().parent
TAU = 4.65
BOOT_N = 10000
BOOT_SEED = 20261224


def seed_S(episodes: list[dict], tau: float) -> dict[int, float]:
    by_seed: dict[int, list[dict]] = {}
    for e in episodes:
        by_seed.setdefault(int(e["seed"]), []).append(e)
    return {s: float(np.mean([1.0 if (e["t_finish"] is not None and e["t_finish"] <= tau and not e["cracked"])
                              else 0.0 for e in es])) for s, es in by_seed.items()}


def seed_mean(episodes: list[dict], key) -> dict[int, float]:
    by_seed: dict[int, list[float]] = {}
    for e in episodes:
        by_seed.setdefault(int(e["seed"]), []).append(float(key(e)))
    return {s: float(np.mean(v)) for s, v in by_seed.items()}


def paired_boot(a: dict[int, float], b: dict[int, float], seed=BOOT_SEED, n=BOOT_N) -> dict:
    common = sorted(set(a) & set(b))
    d = np.array([a[s] - b[s] for s in common], float)
    rng = np.random.default_rng(seed)
    boot = d[rng.integers(0, len(d), size=(n, len(d)))].mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"n": len(common), "mean_diff": float(d.mean()), "ci95": [float(lo), float(hi)],
            "p_gt_0": float((boot > 0).mean()), "n_resamples": n, "rng_seed": seed}


CHUNKS = ["5128-5191", "5192-5255"]


def load_metrics(name: str) -> dict:
    runs = []
    for ch in CHUNKS:
        m = json.loads((E2 / "confirmation" / f"metrics_{name}_stand_{ch}.json").read_text())
        runs.append(m["runs"][0])
    # combine two chunks into one episode list (same protocol, one-shot pooled confirmation)
    eps = [e for r in runs for e in r["episodes"]]
    n = len(eps)
    fin = [e for e in eps if e["t_finish"] is not None]
    seeds = sorted({e["seed"] for e in eps})
    def pct(vals, q):
        v = np.asarray(vals, float)
        return None if v.size == 0 else float(np.percentile(v, q))
    summary = {
        "n_episodes": n, "n_seeds": len(seeds),
        "finish_by_deadline_rate": sum(1 for e in eps if e["finish_by_deadline"]) / n,
        "egg_crack_rate": sum(1 for e in eps if e["cracked"]) / n,
        "n_censored_finish": n - len(fin),
        "t_finish_median": pct([e["t_finish"] for e in fin], 50),
        "t25_median": pct([e["t_25"] for e in eps if e["t_25"] is not None], 50),
        "egg_off_p95_mean": float(np.mean([e["egg_off"]["p95"] for e in eps])),
        "S_tau": {str(t): sum(1 for e in eps if e["t_finish"] is not None and e["t_finish"] <= t and not e["cracked"]) / n
                  for t in (4.8, 4.65, 4.55, 4.45, 4.3)},
    }
    return {"summary": summary, "episodes": eps, "chunks": [r["run_id"] for r in runs]}


def _merge_duel(paths: list[Path]) -> dict | None:
    agg = {}
    for p in paths:
        if not p.exists():
            continue
        h = json.loads(p.read_text())
        for k, v in (h.get("duel", {}).get("by_opponent", {}) or {}).items():
            a = agg.setdefault(k, {"rounds": 0, "wins": 0, "draws": 0, "losses": 0, "invalid": 0, "points": 0.0,
                                   "worst": 1.0})
            for f in ("rounds", "wins", "draws", "losses", "invalid"):
                a[f] += int(v.get(f, 0))
            a["points"] += float(v.get("mean", 0)) * int(v.get("rounds", 0))
            a["worst"] = min(a["worst"], float(v.get("worst", 1)))
    for k, a in agg.items():
        a["mean"] = a["points"] / a["rounds"] if a["rounds"] else None
    return agg or None


def hard_summary(name: str) -> dict | None:
    return _merge_duel([E2 / "confirmation" / "hard" / name / ch / "summary.json" for ch in CHUNKS])


def sparring_summary(name: str) -> dict | None:
    m = _merge_duel([E2 / "confirmation" / "sparring" / name / ch / "summary.json" for ch in CHUNKS])
    return next(iter(m.values())) if m else None


def main() -> int:
    cand, ref = load_metrics("vx042"), load_metrics("ref_feed038")
    cS, rS = seed_S(cand["episodes"], TAU), seed_S(ref["episodes"], TAU)
    primary = paired_boot(cS, rS)
    # secondary metrics on candidate vs ref
    cS_vals = {s: cS[s] for s in cS}
    rS_vals = {s: rS[s] for s in rS}
    primary["candidate_mean"] = float(np.mean(list(cS_vals.values())))
    primary["reference_mean"] = float(np.mean(list(rS_vals.values())))
    secondary = {"S_taustar": primary}
    for key, fn in (
        ("finish_by_deadline", lambda e: 1.0 if e["finish_by_deadline"] else 0.0),
        ("cracked", lambda e: 1.0 if e["cracked"] else 0.0),
        ("t_25", lambda e: e["t_25"] if e["t_25"] is not None else float("nan")),
        ("egg_off_p95", lambda e: e["egg_off"]["p95"]),
    ):
        if fn is None:
            continue
        a, b = seed_mean(cand["episodes"], fn), seed_mean(ref["episodes"], fn)
        if key in ("t_25", "egg_off_p95"):
            # paired only where both finite
            common = [s for s in set(a) & set(b) if np.isfinite(a[s]) and np.isfinite(b[s])]
            if not common:
                secondary[key] = {"n": 0}
                continue
            pb = paired_boot({s: a[s] for s in common}, {s: b[s] for s in common})
            pb["candidate_mean"] = float(np.mean([a[s] for s in common]))
            pb["reference_mean"] = float(np.mean([b[s] for s in common]))
        else:
            pb = paired_boot(a, b)
            pb["candidate_mean"] = float(np.mean(list(a.values())))
            pb["reference_mean"] = float(np.mean(list(b.values())))
        secondary[key] = pb
    # house:hard points/round from summaries
    hc, hr = hard_summary("vx042"), hard_summary("ref_feed038")
    hh_c = hc.get("house:hard") if hc else None
    hh_r = hr.get("house:hard") if hr else None
    sp = sparring_summary("vx042")
    verdict = ("SUPPORTED" if primary["mean_diff"] > 0 and primary["ci95"][0] > 0
               else "REFUTED" if primary["ci95"][1] < 0 else "INCONCLUSIVE")
    out = {
        "pool": "5128-5255", "tau_star": TAU,
        "candidate": {"name": "vx042", "summary": cand["summary"]},
        "reference": {"name": "ref_feed038", "summary": ref["summary"]},
        "primary_S_taustar": primary,
        "secondary": secondary,
        "house_hard": {"candidate": hh_c, "reference": hh_r},
        "sparring_feed038_vx042": sp,
        "verdict": verdict,
        "verdict_rule": "SUPPORTED if delta S(4.65)>0 and CI95 lower>0; REFUTED if CI95 upper<0; else INCONCLUSIVE",
        "notes": "proxy validity only (G2/G3 input); no training, no official submission; one-shot confirmation pool",
    }
    (E2 / "confirmation_analysis.json").write_text(json.dumps(out, indent=1))
    cs, rs = cand["summary"], ref["summary"]
    lines = [
        "# Egg Run E2 CONFIRMATION (5128-5255, one shot) — vx042 vs ref feed038, tau*=4.65", "",
        "| metric | vx042 | ref feed038 | Δ (cand−ref) | CI95 |",
        "|---|---:|---:|---:|---|",
        f"| S(4.65) primary | {secondary['S_taustar']['candidate_mean']:.4f} | {secondary['S_taustar']['reference_mean']:.4f} | {primary['mean_diff']:+.4f} | [{primary['ci95'][0]:+.4f}, {primary['ci95'][1]:+.4f}] |",
        f"| finish_by_deadline | {cs['finish_by_deadline_rate']:.4f} | {rs['finish_by_deadline_rate']:.4f} | {secondary['finish_by_deadline']['mean_diff']:+.4f} | [{secondary['finish_by_deadline']['ci95'][0]:+.4f}, {secondary['finish_by_deadline']['ci95'][1]:+.4f}] |",
        f"| egg_crack_rate | {cs['egg_crack_rate']:.4f} | {rs['egg_crack_rate']:.4f} | {secondary['cracked']['mean_diff']:+.4f} | [{secondary['cracked']['ci95'][0]:+.4f}, {secondary['cracked']['ci95'][1]:+.4f}] |",
        f"| t_finish median (s) | {cs['t_finish_median']} | {rs['t_finish_median']} | — | — |",
        f"| t_25 median (s) | {cs['t25_median']} | {rs['t25_median']} | {secondary['t_25'].get('mean_diff')} | {secondary['t_25'].get('ci95')} |",
        f"| egg_off p95 mean | {cs['egg_off_p95_mean']:.4f} | {rs['egg_off_p95_mean']:.4f} | {secondary['egg_off_p95'].get('mean_diff')} | {secondary['egg_off_p95'].get('ci95')} |",
        f"| house:hard mean pts/round | {hh_c.get('mean') if hh_c else '—'} | {hh_r.get('mean') if hh_r else '—'} | — | — |",
        f"| feed038 sparring mean (vx042) | {sp.get('mean') if sp else '—'} | — | — | — |",
        "", f"**Verdict: {verdict}** (primary S(4.65) paired seed bootstrap, 10,000 resamples, RNG 20261224).",
        "", f"n episodes: vx042 {cs['n_episodes']}, ref {rs['n_episodes']}; censored finishes: vx042 {cs['n_censored_finish']}, ref {rs['n_censored_finish']}.",
    ]
    (E2 / "confirmation_report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
