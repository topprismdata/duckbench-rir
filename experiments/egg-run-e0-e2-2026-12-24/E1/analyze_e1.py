#!/usr/bin/env python3
"""E1 analysis: Pareto, mechanism hypotheses H-E01..H-E04, shortlist for E2, and tau* re-freeze decision.

Reads E1/metrics/<arm>_stand.json (computed by tools/egg_e1_metrics.py from saved stand-still runs) and
E1/hard/<arm>.json (house:hard eval summaries). Writes E1/e1_analysis.json and E1/e1_report.md.

RNG: bootstrap seed 20261224, 10,000 resamples, seed-level paired (both sides averaged within seed).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
E1 = Path(__file__).resolve().parent
ARMS = ["vx030", "vx034", "vx036", "vx038", "vx040", "vx042", "vx044", "vx046", "vx048", "vx052", "dyn"]
TAUS = [4.80, 4.65, 4.55, 4.45, 4.30]
BOOT_N = 10000
BOOT_SEED = 20261224


def load_arm(arm: str) -> dict:
    m = json.loads((E1 / "metrics" / f"{arm}_stand.json").read_text())
    r = m["runs"][0]
    return r


def per_seed_series(episodes: list[dict]) -> dict:
    """Seed-level series: mean over the 2 sides of each seed for finish times (censored = None -> use indicator)."""
    by_seed: dict[int, list[dict]] = {}
    for e in episodes:
        by_seed.setdefault(int(e["seed"]), []).append(e)
    tfin = {}
    fbd = {}
    cracked = {}
    t25 = {}
    egg_p95 = {}
    for s, es in by_seed.items():
        fin = [e["t_finish"] for e in es if e["t_finish"] is not None]
        tfin[s] = float(np.mean(fin)) if len(fin) == len(es) else None  # seed fully finished to have a mean
        fbd[s] = float(np.mean([1.0 if e["finish_by_deadline"] else 0.0 for e in es]))
        cracked[s] = float(np.mean([1.0 if e["cracked"] else 0.0 for e in es]))
        t25[s] = float(np.mean([e["t_25"] for e in es if e["t_25"] is not None])) if any(e["t_25"] is not None for e in es) else None
        egg_p95[s] = float(np.mean([e["egg_off"]["p95"] for e in es]))
    return {"t_finish": tfin, "finish_by_deadline": fbd, "cracked": cracked, "t_25": t25, "egg_off_p95": egg_p95,
            "seeds": sorted(by_seed)}


def paired_bootstrap(a: dict[int, float], b: dict[int, float], n: int = BOOT_N, seed: int = BOOT_SEED) -> dict:
    common = sorted(set(a) & set(b))
    if not common:
        return {"n": 0}
    diffs = np.array([a[s] - b[s] for s in common], float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(diffs), size=(n, len(diffs)))
    boot = diffs[idx].mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"n": len(common), "mean_diff": float(diffs.mean()), "ci95": [float(lo), float(hi)],
            "p_gt_0": float((boot > 0).mean())}


def paired_tfin_diff(a: dict[int, float | None], b: dict[int, float | None]) -> dict:
    """Paired over seeds where both arms' seeds fully finished (no censoring imputation)."""
    common = [s for s in set(a) & set(b) if a[s] is not None and b[s] is not None]
    if not common:
        return {"n": 0, "mean_diff": None, "ci95": [None, None], "p_gt_0": None}
    da = {s: a[s] for s in common}
    db = {s: b[s] for s in common}
    out = paired_bootstrap(da, db)
    out["n_fully_finished_both"] = len(common)
    return out


def S_tau_from_seed(series: dict, tau: float) -> float:
    # S(tau) computed at episode level = mean over seeds of per-seed mean indicator (both sides)
    vals = []
    for s in series["seeds"]:
        vals.append(series["S_tau_ep"][s])
    return float(np.mean(vals))


def main() -> int:
    data = {}
    for arm in ARMS:
        r = load_arm(arm)
        eps = r["episodes"]
        by_seed: dict[int, list[dict]] = {}
        for e in eps:
            by_seed.setdefault(int(e["seed"]), []).append(e)
        series = per_seed_series(eps)
        series["S_tau_ep"] = {}
        for tau in TAUS:
            series["S_tau_ep"][str(tau)] = {
                s: float(np.mean([1.0 if (e["t_finish"] is not None and e["t_finish"] <= tau and not e["cracked"])
                                  else 0.0 for e in es]))
                for s, es in by_seed.items()}
        data[arm] = {"summary": r["summary"], "series": series}
        # hard summary
        hp = E1 / "hard" / f"{arm}.json"
        if hp.exists():
            h = json.loads(hp.read_text())
            data[arm]["hard"] = {"duel": h.get("duel", {}).get("by_opponent", {})}

    # Tau re-freeze decision (pre-registered order; takes effect before SHORTLIST / SELECTION / CONFIRMATION)
    ref = "vx038"
    ref_s = data[ref]["summary"]["S_tau"]
    tau_star = None
    if 0.10 <= ref_s["4.55"] <= 0.90:
        tau_star = 4.55
    else:
        for t in [4.65, 4.45, 4.80, 4.30]:
            v = ref_s[str(t)]
            if 0.10 <= v <= 0.90:
                tau_star = t
                break
    tau_decision = {"reference_arm": ref, "reference_S_tau": ref_s, "tau_candidate_4.55": ref_s["4.55"],
                    "in_010_090": bool(0.10 <= ref_s["4.55"] <= 0.90), "tau_star": tau_star,
                    "rule": "keep 4.55 if ref S in [0.10,0.90], else first of [4.65,4.45,4.80,4.30]; none -> G2 FAIL"}
    if tau_star is None:
        (E1 / "e1_analysis.json").write_text(json.dumps({"tau_decision": tau_decision, "G2": "FAIL"}, indent=1))
        print("G2 FAIL: no tau in [0.10,0.90]", tau_decision)
        return 2
    # Pareto: axes: S(tau*), finish_by_deadline, crack rate (tau* per re-freeze rule)
    points = {}
    for arm in ARMS:
        s = data[arm]["summary"]
        points[arm] = {
            "S_taustar": s["S_tau"][str(tau_star)],
            "S_455": s["S_tau"]["4.55"], "S_465": s["S_tau"]["4.65"], "S_480": s["S_tau"]["4.8"],
            "S_445": s["S_tau"]["4.45"], "S_430": s["S_tau"]["4.3"],
            "finish_by_deadline": s["finish_by_deadline_rate"], "crack_rate": s["egg_crack_rate"],
            "t_finish_median": s["t_finish_median"], "n_censored": s["n_censored_finish"],
            "effective_vx_mean": s["effective_vx_mean"], "actual_forward_vx": s["actual_forward_velocity_mean"],
            "t25_median": s["t_25_median"], "t50_median": s["t_50_median"], "t75_median": s["t_75_median"],
            "egg_off_p95_mean": s["egg_off_p95_mean"], "egg_off_max": s["egg_off_max"],
        }
    # non-dominated on (S(tau*) higher, crack_rate lower, finish_by_deadline higher)
    pareto = []
    for a in ARMS:
        pa = points[a]
        dominated = False
        for b in ARMS:
            if a == b:
                continue
            pb = points[b]
            if (pb["S_taustar"] >= pa["S_taustar"] and pb["finish_by_deadline"] >= pa["finish_by_deadline"]
                    and pb["crack_rate"] <= pa["crack_rate"]
                    and (pb["S_taustar"] > pa["S_taustar"] or pb["finish_by_deadline"] > pa["finish_by_deadline"]
                         or pb["crack_rate"] < pa["crack_rate"])):
                dominated = True
                break
        if not dominated:
            pareto.append(a)

    # H-E01: any arm with effective_vx > 0.38 has finish_by_deadline >= ref(0.38) and lower t_finish median (paired bootstrap)
    h_e01 = {}
    for a in ARMS:
        if points[a]["effective_vx_mean"] > 0.38 + 1e-9:
            fb = paired_bootstrap(data[a]["series"]["finish_by_deadline"], data[ref]["series"]["finish_by_deadline"])
            tf = paired_tfin_diff(data[a]["series"]["t_finish"], data[ref]["series"]["t_finish"])
            h_e01[a] = {
                "finish_by_deadline_diff_vs_038": fb,
                "t_finish_diff_vs_038": tf,
                "criteria": {
                    "fbd_not_lower": bool(fb["mean_diff"] is not None and fb["mean_diff"] >= -1e-12),
                    "t_finish_lower": bool(tf["mean_diff"] is not None and tf["mean_diff"] < 0),
                    "ci_gt0_for_speed_potential": bool(fb["mean_diff"] is not None and fb["mean_diff"] > 0 and fb["ci95"][0] > 0),
                },
            }
    h_e01_supported = any(v["criteria"]["fbd_not_lower"] and v["criteria"]["t_finish_lower"] and v["criteria"]["ci_gt0_for_speed_potential"]
                          for v in h_e01.values())
    # H-E02: crack rate rises with vx (monotone in fixed arms); crack episodes' pre-crack egg_off peak > finished episodes' peak
    fixed = [a for a in ARMS if a.startswith("vx")]
    crack_rates = [points[a]["crack_rate"] for a in fixed]
    vxs = [points[a]["effective_vx_mean"] for a in fixed]
    order = np.argsort(vxs)
    monotone_up = all(crack_rates[order[i]] <= crack_rates[order[i + 1]] + 1e-12 for i in range(len(order) - 1))
    # compare pre-crack peak vs finish episodes' egg_off p95 (same fixed arms pooled)
    crack_peaks, finish_p95 = [], []
    for a in fixed:
        for e in load_arm(a)["episodes"]:
            if e["egg_off"]["pre_crack_peak"] is not None:
                crack_peaks.append(e["egg_off"]["pre_crack_peak"])
            if e["finish_by_deadline"]:
                finish_p95.append(e["egg_off"]["p95"])
    h_e02 = {
        "crack_rate_by_vx": {a: points[a]["crack_rate"] for a in fixed},
        "monotone_non_decreasing_with_vx": bool(monotone_up),
        "crack_pre_peak_mean": float(np.mean(crack_peaks)) if crack_peaks else None,
        "finish_egg_off_p95_mean": float(np.mean(finish_p95)) if finish_p95 else None,
        "supported": bool(monotone_up and crack_peaks and finish_p95 and np.mean(crack_peaks) > np.mean(finish_p95)),
    }
    # H-E03: start segment share of t_finish difference
    t25_38 = points["vx038"]["t25_median"]; t25_30 = points["vx030"]["t25_median"]
    tfin_38 = points["vx038"]["t_finish_median"]; tfin_30 = points["vx030"]["t_finish_median"]
    t25_share = None
    if None not in (t25_38, t25_30, tfin_38, tfin_30) and abs(tfin_38 - tfin_30) > 1e-12:
        t25_share = (t25_38 - t25_30) / (tfin_38 - tfin_30)
    h_e03 = {"t25_030": t25_30, "t25_038": t25_38, "tfin_030": tfin_30, "tfin_038": tfin_38,
             "t25_change_share": t25_share,
             "supported": bool(t25_share is not None and t25_share > 0.5)}
    # H-E04: dyn improves frontier relative to fixed arms
    dyn_dom = "dyn" in pareto
    # equal finish_by_deadline compare: closest fixed arm to dyn fbd
    dyn_fbd = points["dyn"]["finish_by_deadline"]
    closest = min(fixed, key=lambda a: abs(points[a]["finish_by_deadline"] - dyn_fbd))
    h_e04 = {"dyn_pareto": bool(dyn_dom), "dyn_crack_rate": points["dyn"]["crack_rate"],
             "closest_fixed_arm": closest, "closest_fixed_fbd": points[closest]["finish_by_deadline"],
             "closest_fixed_crack_rate": points[closest]["crack_rate"],
             "supported": bool(dyn_dom and points["dyn"]["crack_rate"] <= points[closest]["crack_rate"])}

    # shortlist: <=3 non-dominated arms by S(4.55), tie-break crack rate, hard points, simpler arm, smaller vx
    def hard_pts(a):
        try:
            d = data[a].get("hard", {}).get("duel", {})
            return float(next(iter(d.values()))["mean"]) if d else -1.0
        except Exception:  # noqa: BLE001
            return -1.0
    ranked = sorted(pareto, key=lambda a: (-points[a]["S_taustar"], points[a]["crack_rate"], -hard_pts(a),
                                           len(a), points[a]["effective_vx_mean"]))
    shortlist = ranked[:3]

    out = {
        "tau_star": tau_star, "arms": points, "pareto": pareto, "shortlist": shortlist,
        "hypotheses": {"H_E01": {"per_arm": h_e01, "supported": bool(h_e01_supported)},
                       "H_E02": h_e02, "H_E03": h_e03, "H_E04": h_e04},
        "tau_decision": tau_decision,
        "hard_by_arm": {a: data[a].get("hard") for a in ARMS},
        "bootstrap": {"n": BOOT_N, "rng_seed": BOOT_SEED, "unit": "seed (sides averaged within seed)"},
    }
    (E1 / "e1_analysis.json").write_text(json.dumps(out, indent=1))
    lines = ["# Egg Run E1 — mechanism scan on DISCOVERY 5000-5063 (stand-still Tier2; house:hard Tier1)", ""]
    lines.append(f"tau* = {tau_star} (re-frozen per rule; reference feed038 S(4.55)={ref_s['4.55']:.4f})")
    lines.append("")
    lines.append("| arm | eff_vx | finish_by_deadline | crack rate | t_finish med | S(tau*) | S(4.55) | S(4.80) | t25 med | hard mean |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for a in ARMS:
        p = points[a]
        lines.append(f"| {a} | {p['effective_vx_mean']:.3f} | {p['finish_by_deadline']:.3f} | {p['crack_rate']:.3f} | "
                     f"{p['t_finish_median'] if p['t_finish_median'] is not None else '—'} | {p['S_taustar']:.3f} | {p['S_455']:.3f} | "
                     f"{p['S_480']:.3f} | {p['t25_median'] if p['t25_median'] is not None else '—'} | {hard_pts(a):.3f} |")
    lines += ["", f"Pareto (S(tau*)↑, finish_by_deadline↑, crack_rate↓): {pareto}",
              f"Shortlist (top 3): {shortlist}",
              f"Tau decision: ref S(4.55)={ref_s['4.55']:.4f} in [0.10,0.90]={tau_decision['in_010_090']} → tau*={tau_star}",
              "", "## Hypotheses"]
    for k, v in out["hypotheses"].items():
        lines.append(f"- **{k}**: supported={v.get('supported')} " +
                     (json.dumps(v, default=str)[:400] if k != "H_E01" else ""))
    (E1 / "e1_report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
