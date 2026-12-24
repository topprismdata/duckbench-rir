#!/usr/bin/env python3
"""E2 SELECTION analysis (pool 5064-5127): S(tau*=4.65) for shortlist + reference, paired seed bootstrap vs reference,
house tier points, feed038 sparring, and the pre-registered main-candidate pick.

Writes E2/selection_analysis.json and E2/selection_report.md.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
E2 = Path(__file__).resolve().parent
NAMES = ["vx046", "vx042", "vx040", "ref_feed038"]
TAU = 4.65
BOOT_N = 10000
BOOT_SEED = 20261224


def load(name: str) -> dict:
    m = json.loads((E2 / "metrics" / f"selection_{name}_stand.json").read_text())
    return m["runs"][0]


def seed_S(episodes: list[dict], tau: float) -> dict[int, float]:
    by_seed: dict[int, list[dict]] = {}
    for e in episodes:
        by_seed.setdefault(int(e["seed"]), []).append(e)
    return {s: float(np.mean([1.0 if (e["t_finish"] is not None and e["t_finish"] <= tau and not e["cracked"])
                              else 0.0 for e in es])) for s, es in by_seed.items()}


def paired_boot(a: dict[int, float], b: dict[int, float], seed=BOOT_SEED, n=BOOT_N) -> dict:
    common = sorted(set(a) & set(b))
    d = np.array([a[s] - b[s] for s in common], float)
    rng = np.random.default_rng(seed)
    boot = d[rng.integers(0, len(d), size=(n, len(d)))].mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"n": len(common), "mean_diff": float(d.mean()), "ci95": [float(lo), float(hi)],
            "p_gt_0": float((boot > 0).mean())}


def main() -> int:
    data = {}
    for name in NAMES:
        r = load(name)
        s = r["summary"]
        ss = seed_S(r["episodes"], TAU)
        # house summary (means by opponent)
        hp = E2 / "selection" / "hard" / name / "summary.json"
        house = {}
        if hp.exists():
            h = json.loads(hp.read_text())
            for opp, v in (h.get("duel", {}).get("by_opponent", {}) or {}).items():
                house[opp] = {"mean": v.get("mean"), "rounds": v.get("rounds"), "wins": v.get("wins"),
                              "losses": v.get("losses"), "draws": v.get("draws"), "invalid": v.get("invalid")}
        spar = None
        spp = E2 / "selection" / "sparring" / name / "summary.json"
        if spp.exists():
            h = json.loads(spp.read_text())
            bo = h.get("duel", {}).get("by_opponent", {}) or {}
            v = next(iter(bo.values())) if bo else {}
            spar = {"mean": v.get("mean"), "rounds": v.get("rounds"), "wins": v.get("wins"),
                    "losses": v.get("losses"), "draws": v.get("draws"), "end_reasons": v.get("end_reasons")}
        data[name] = {"summary": s, "seed_S": ss, "S_tau_star": float(np.mean(list(ss.values()))),
                      "house": house, "sparring_feed038": spar}

    ref = data["ref_feed038"]
    out = {"tau_star": TAU, "pool": "5064-5127", "bootstrap": {"n": BOOT_N, "seed": BOOT_SEED},
           "strategies": {}, "candidates_vs_ref": {}}
    for name in NAMES:
        s = data[name]["summary"]
        out["strategies"][name] = {
            "S_tau_star": data[name]["S_tau_star"],
            "finish_by_deadline": s["finish_by_deadline_rate"], "egg_crack_rate": s["egg_crack_rate"],
            "t_finish_median": s["t_finish_median"], "n_censored": s["n_censored_finish"],
            "effective_vx_mean": s["effective_vx_mean"],
            "house": data[name]["house"], "sparring_feed038": data[name]["sparring_feed038"],
        }
        if name != "ref_feed038":
            pb = paired_boot(data[name]["seed_S"], ref["seed_S"])
            out["candidates_vs_ref"][name] = {"delta_S": data[name]["S_tau_star"] - ref["S_tau_star"],
                                              "paired_bootstrap": pb}
    # selection rule: max point delta S; if top-two diff < 0.02 or paired CI vs ref crosses 0 -> INCONCLUSIVE
    cands = sorted(out["candidates_vs_ref"].items(), key=lambda kv: -kv[1]["delta_S"])
    top, second = cands[0], cands[1]
    gap = top[1]["delta_S"] - second[1]["delta_S"]
    ci_top = top[1]["paired_bootstrap"]["ci95"]
    crosses_zero = ci_top[0] <= 0 <= ci_top[1]
    if top[1]["delta_S"] > 0 and not crosses_zero and gap >= 0.02:
        main_cand = top[0]
        verdict = "MAIN_CANDIDATE_SELECTED"
    else:
        main_cand = None
        verdict = "INCONCLUSIVE"
    out["selection"] = {"ranking": [(k, v["delta_S"], v["paired_bootstrap"]["ci95"]) for k, v in cands],
                        "top": top[0], "second": second[0], "gap_top_second": gap,
                        "top_ci_crosses_zero": crosses_zero, "rule": "max delta_S; require gap>=0.02 and CI lower>0",
                        "main_candidate": main_cand, "verdict": verdict}
    (E2 / "selection_analysis.json").write_text(json.dumps(out, indent=1))
    lines = ["# Egg Run E2 SELECTION (5064-5127) — tau* = 4.65", "",
             "| strategy | S(4.65) | finish_by_deadline | crack rate | t_finish med | ΔS vs ref | CI95 vs ref | house:easy | house:medium | house:hard | feed038 sparring |",
             "|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|"]
    for name in NAMES:
        st = out["strategies"][name]
        hs = st["house"]
        deltas = out["candidates_vs_ref"].get(name)
        dstr = "—" if deltas is None else f"{deltas['delta_S']:+.3f}"
        cistr = "—" if deltas is None else f"[{deltas['paired_bootstrap']['ci95'][0]:+.3f}, {deltas['paired_bootstrap']['ci95'][1]:+.3f}]"
        g = lambda opp: "—" if opp not in hs else f"{hs[opp]['mean']:.3f}"  # noqa: E731
        sp = "—" if not st["sparring_feed038"] else f"{st['sparring_feed038']['mean']:.3f}"
        lines.append(f"| {name} | {st['S_tau_star']:.4f} | {st['finish_by_deadline']:.3f} | {st['egg_crack_rate']:.3f} | "
                     f"{st['t_finish_median']} | {dstr} | {cistr} | {g('house:easy')} | {g('house:medium')} | {g('house:hard')} | {sp} |")
    lines += ["", f"Selection verdict: **{verdict}**; main_candidate = {main_cand}; gap top-second = {gap:.4f}"]
    (E2 / "selection_report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
