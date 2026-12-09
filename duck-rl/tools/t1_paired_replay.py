#!/usr/bin/env python3
"""T1 paired replay verdict (E07 §6). Reads m0_replay (training-env) JSONs per arm,
applies the E06 v1.2 gates G1-G7 in order (hard gates first) and emits the six-state
verdict. G8 is a pluggable flag (E08 formalizes it); auxiliary LR stats are reported
from log.jsonl best-effort.

Read sources (E07 §1.1 / §5):
  G1      TS official sim: home/runs/<arm>/ts_eval.jsonl record steps==N (16/16),
          fallback home/evals/<arm>/ts100/summary.json (supplementary eval).
  G2-G6   training env: home/evals/<arm>/m0.json (m0_replay seeds 8-39).
          G2 = sum(len(falls))==0 and 32/32 finished; G3 = mean(start.zone_s);
          G4/G5 = paired total_t diffs; G6 = total_t dual-caliber non-inferiority.

Thresholds are PRE-REGISTERED constants (E06 v1.2, docs/T1-E06-preregistered-criteria-v1.2-2026-12-09.md).
No CLI override. K53: do not change after seeing results.

Usage:
  tools/t1_paired_replay.py --pair 1201:t1-a1:t1-b1 --pair 1202:t1-a2:t1-b2 \
      --sn3-ref home/evals/t1-sn3-m0.json --out home/evals/t1-verdict [--g8 pass|fail|unknown]
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent

# ---- pre-registered constants (E06 v1.2; E07 §2.3/§6/§7) ----
N_STEPS = 7_503_872          # pre-registered common training volume (E07 §2.3, cf(30))
G3_START_THRESH = 0.810      # E06 G3: B start-zone (0-1 m) mean < 0.810 s
G4_DELTA_THRESH = -0.010     # E06 G4: per training seed mean paired diff <= -0.010 s
G5_T_975_31 = 2.0395         # E06 G5: Student t two-sided 95%, df=31 (pre-registered; NO bootstrap)
G6_TOL = 0.005               # E06 G6: non-inferiority tolerance 5 ms (provisional, frozen)
DNF_T = 30.0                 # E05: DNF = 30 s (safety net; G2 passing implies no DNF)
REPLAY_SEEDS = list(range(8, 40))   # 32 local replay seeds
TS_EVAL_N = 16               # G1: TS official sim seeds 100-115
TRAIN_SEEDS = (1201, 1202)


def load_m0(arm: str) -> dict:
    p = HERE / "home" / "evals" / arm / "m0.json"
    if not p.exists():
        sys.exit(f"OPERATIONAL ERROR: missing {p} (run m0_replay for {arm} first, E07 §5)")
    d = json.loads(p.read_text())
    eps = {e["seed"]: e for e in d["episodes"]}
    missing = [s for s in REPLAY_SEEDS if s not in eps]
    extra = [s for s in eps if s not in REPLAY_SEEDS]
    if missing or extra:
        sys.exit(f"OPERATIONAL ERROR: {arm} m0 seeds != 8-39 exactly once (missing={missing} extra={extra})")
    return d


def g1_check(arm: str, n: int) -> dict:
    """G1: TS official sim 16/16 finished at the artifact checkpoint (session step n)."""
    # primary: in-loop ts_eval.jsonl record at steps==n
    tp = HERE / "home" / "runs" / arm / "ts_eval.jsonl"
    if tp.exists():
        for line in tp.read_text().splitlines():
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("steps") == n:
                fin, nn = int(r.get("finished", -1)), int(r.get("n", -1))
                return {"source": "ts_eval.jsonl", "steps": n, "finished": fin, "n": nn,
                        "pass": fin == TS_EVAL_N and nn == TS_EVAL_N}
    # fallback: supplementary eval (E07 §5.3)
    sp = HERE / "home" / "evals" / arm / "ts100" / "summary.json"
    if sp.exists():
        d = json.loads(sp.read_text())
        ps = d.get("per_seed", [])
        fin = sum(1 for p in ps if p.get("finished"))
        return {"source": "ts100/summary.json (supplementary)", "steps": None, "finished": fin,
                "n": len(ps), "pass": fin == TS_EVAL_N and len(ps) == TS_EVAL_N}
    return {"source": None, "finished": None, "n": None, "pass": False, "missing": True}


def g2_check(m0: dict) -> dict:
    falls = sum(len(e["falls"]) for e in m0["episodes"])
    fin = sum(1 for e in m0["episodes"] if e["splits"].get("finished"))
    return {"falls_total": falls, "finished": fin, "n": len(m0["episodes"]),
            "pass": falls == 0 and fin == len(REPLAY_SEEDS)}


def total_times(m0: dict) -> list[float]:
    """per-seed total_t aligned to REPLAY_SEEDS; DNF -> 30 s (E05; G2 passing implies none)."""
    out = []
    for s in REPLAY_SEEDS:
        e = next(x for x in m0["episodes"] if x["seed"] == s)
        t = e["splits"].get("total_t")
        out.append(float(t) if (t is not None and e["splits"].get("finished")) else DNF_T)
    return out


def start_means(m0: dict) -> float:
    return statistics.mean(e["splits"]["start"]["zone_s"] for e in m0["episodes"])


def dual_caliber(ts: list[float]) -> dict:
    best16 = sorted(ts)[:16]
    return {"all32": statistics.mean(ts), "best16": statistics.mean(best16)}


def student_t_upper(diffs: list[float]) -> dict:
    n = len(diffs)
    m = statistics.mean(diffs)
    s = statistics.stdev(diffs)  # ddof=1
    half = G5_T_975_31 * s / math.sqrt(n)
    return {"mean": m, "sd": s, "n": n, "ci_lo": m - half, "ci_hi": m + half, "upper_lt_0": (m + half) < 0}


def lr_aux(run_arm: str) -> dict:
    """Best-effort second-half LR stats from log.jsonl (G8 auxiliary; E08 formalizes)."""
    p = HERE / "home" / "runs" / run_arm / "log.jsonl"
    out: dict = {"available": False}
    try:
        rows = []
        for line in p.read_text().splitlines():
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if isinstance(r.get("lr_a_mean"), (int, float)):
                rows.append(r)
        if len(rows) < 4:
            return out
        half = rows[len(rows) // 2:]
        lr = [r["lr_a_mean"] for r in half]
        out = {"available": True, "n_iters_second_half": len(half),
               "lr_a_mean_median": statistics.median(lr),
               "lr_a_mean_min": min(lr), "lr_a_mean_max": max(lr)}
    except OSError:
        pass
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pair", action="append", required=True,
                    help="<training-seed>:<a-arm>:<b-arm>  (repeatable, one per training seed)")
    ap.add_argument("--sn3-ref", default="home/evals/t1-sn3-m0.json")
    ap.add_argument("--n", type=int, default=N_STEPS, help=f"artifact session step (pre-registered {N_STEPS})")
    ap.add_argument("--out", required=True)
    ap.add_argument("--g8", choices=("pass", "fail", "unknown"), default="unknown",
                    help="G8 mechanism verdict (E08 formalizes; provisional flag)")
    a = ap.parse_args()

    pairs = {}
    for spec in a.pair:
        seed, arm_a, arm_b = spec.split(":")
        seed = int(seed)
        if seed not in TRAIN_SEEDS:
            sys.exit(f"OPERATIONAL ERROR: training seed {seed} not in {TRAIN_SEEDS} (E06 §6)")
        pairs[seed] = (arm_a, arm_b)
    if set(pairs) != set(TRAIN_SEEDS):
        sys.exit(f"OPERATIONAL ERROR: need both training seeds {TRAIN_SEEDS}, got {sorted(pairs)}")

    sn3 = json.loads((HERE / a.sn3_ref).read_text())
    sn3_ts = total_times(sn3)
    sn3_cal = dual_caliber(sn3_ts)

    verdict: dict = {"n_steps": a.n, "g8_flag": a.g8, "pairs": {}, "state": None, "notes": []}
    for seed, (arm_a, arm_b) in sorted(pairs.items()):
        m0_a, m0_b = load_m0(arm_a), load_m0(arm_b)
        g1_a, g1_b = g1_check(arm_a, a.n), g1_check(arm_b, a.n)
        g2_a, g2_b = g2_check(m0_a), g2_check(m0_b)
        ts_a, ts_b = total_times(m0_a), total_times(m0_b)
        diffs = [b - x for x, b in zip(ts_a, ts_b)]          # d_i = t_B - t_A per replay seed
        delta = student_t_upper(diffs)                        # G4 point estimate + G5 CI
        start_b = start_means(m0_b)
        cal_a, cal_b = dual_caliber(ts_a), dual_caliber(ts_b)
        # G6: B non-inferior to A_j and sn3, both calibers, +5 ms
        g6_refs = {}
        for ref_name, ref_cal in (("a_arm", cal_a), ("sn3", sn3_cal)):
            g6_refs[ref_name] = {
                "all32_ok": cal_b["all32"] <= ref_cal["all32"] + G6_TOL,
                "best16_ok": cal_b["best16"] <= ref_cal["best16"] + G6_TOL,
            }
        g6_pass = all(v["all32_ok"] and v["best16_ok"] for v in g6_refs.values())
        g3_pass = start_b < G3_START_THRESH
        g4_pass = delta["mean"] <= G4_DELTA_THRESH
        g5_pass = delta["upper_lt_0"]

        verdict["pairs"][str(seed)] = {
            "a_arm": arm_a, "b_arm": arm_b,
            "G1": {"a": g1_a, "b": g1_b, "pass": g1_a["pass"] and g1_b["pass"]},
            "G2": {"a": g2_a, "b": g2_b, "pass": g2_a["pass"] and g2_b["pass"]},
            "G3": {"b_start_mean": start_b, "thresh": G3_START_THRESH, "pass": g3_pass},
            "G4": {"delta_mean": delta["mean"], "thresh": G4_DELTA_THRESH, "pass": g4_pass},
            "G5": delta | {"pass": g5_pass},
            "G6": {"b_caliber": cal_b, "a_caliber": cal_a, "sn3_caliber": sn3_cal,
                   "refs": g6_refs, "pass": g6_pass},
            "paired_diffs": [{"seed": s, "t_a": x, "t_b": y, "d": dd}
                             for s, x, y, dd in zip(REPLAY_SEEDS, ts_a, ts_b, diffs)],
            "perf_pass": g3_pass and g4_pass and g5_pass,   # E06 §8.4: performance = G3 & G4 & G5
            "lr_aux": {"a": lr_aux(arm_a), "b": lr_aux(arm_b)},
        }

    # ---- six-state machine (E06 §5/§8, E07 §7) ----
    hard_fail = any(not verdict["pairs"][str(s)]["G1"]["pass"] or not verdict["pairs"][str(s)]["G2"]["pass"]
                    for s in TRAIN_SEEDS)
    g1_missing = any(verdict["pairs"][str(s)]["G1"][g].get("missing")
                     for s in TRAIN_SEEDS for g in ("a", "b"))
    per = {s: verdict["pairs"][str(s)]["perf_pass"] for s in TRAIN_SEEDS}
    g6_all = all(verdict["pairs"][str(s)]["G6"]["pass"] for s in TRAIN_SEEDS)

    if g1_missing:
        verdict["state"] = "G1_MISSING"
        verdict["notes"].append("G1 record absent: run supplementary eval (E07 §5.3, eval_ts --seeds 100-115) then re-run.")
    elif hard_fail:
        verdict["state"] = "FAIL_STABILITY"
        verdict["notes"].append("G1/G2 hard gate failed; second pair may be stopped, recorded as screening failure (E06 §7).")
    elif per[1201] and per[1202]:
        if a.g8 == "pass":
            verdict["state"] = "PASS_PERFORMANCE_AND_MECHANISM"
        elif a.g8 == "fail":
            verdict["state"] = "PASS_PERFORMANCE_ONLY"
        else:
            verdict["state"] = "PASS_PERFORMANCE_AND_MECHANISM"  # provisional closest branch
            verdict["notes"].append("G8 not evaluated (E08 pending): provisional branch; finalize after E08 telemetry.")
        if not g6_all:
            verdict["notes"].append("G6 failed: keep performance state but NOT campaign winner; G7 not fully satisfied (E06 §3).")
    elif per[1201] or per[1202]:
        verdict["state"] = "INCONCLUSIVE_REPLICATION"
    else:
        lr_sep = any(verdict["pairs"][str(s)]["lr_aux"]["b"].get("available") and
                     verdict["pairs"][str(s)]["lr_aux"]["a"].get("available") and
                     verdict["pairs"][str(s)]["lr_aux"]["b"]["lr_a_mean_median"] >
                     2 * verdict["pairs"][str(s)]["lr_aux"]["a"]["lr_a_mean_median"]
                     for s in TRAIN_SEEDS)
        if lr_sep:
            verdict["state"] = "FAIL_LOCAL_HYPOTHESIS"
            verdict["notes"].append("Mechanism separation observed but neither seed improved. MUST NOT upgrade to PHYSICAL_PLATEAU (E06 §5).")
        else:
            verdict["state"] = "INCONCLUSIVE_INTERVENTION"

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "verdict.json").write_text(json.dumps(verdict, indent=1))

    # ---- report.md ----
    L = [f"# T1 paired verdict (N={a.n}, g8={a.g8})", "", f"**State: `{verdict['state']}`**", ""]
    for note in verdict["notes"]:
        L += [f"> {note}", ""]
    L += ["| seed | arm A | arm B | G1 | G2 | G3 (start<0.810) | G4 (Δ≤-0.010) | G5 (CI hi<0) | G6 | perf |",
          "|------|-------|-------|----|----|------------------|----------------|--------------|----|----|"]
    for s in TRAIN_SEEDS:
        p = verdict["pairs"][str(s)]
        L.append(f"| {s} | {p['a_arm']} | {p['b_arm']} "
                 f"| {'P' if p['G1']['pass'] else 'F'} | {'P' if p['G2']['pass'] else 'F'} "
                 f"| {p['G3']['b_start_mean']:.4f} {'P' if p['G3']['pass'] else 'F'} "
                 f"| {p['G4']['delta_mean']:+.4f} {'P' if p['G4']['pass'] else 'F'} "
                 f"| {p['G5']['ci_hi']:+.4f} {'P' if p['G5']['pass'] else 'F'} "
                 f"| {'P' if p['G6']['pass'] else 'F'} | {'P' if p['perf_pass'] else 'F'} |")
    L += ["", "## G6 calibers (B vs A_j / sn3, tol 5 ms)", ""]
    for s in TRAIN_SEEDS:
        p = verdict["pairs"][str(s)]
        L.append(f"- seed {s}: B all32={p['G6']['b_caliber']['all32']:.4f} best16={p['G6']['b_caliber']['best16']:.4f} "
                 f"| A all32={p['G6']['a_caliber']['all32']:.4f} best16={p['G6']['a_caliber']['best16']:.4f} "
                 f"| sn3 all32={sn3_cal['all32']:.4f} best16={sn3_cal['best16']:.4f}")
    L += ["", "## Paired diffs (d = t_B - t_A, s)", ""]
    for s in TRAIN_SEEDS:
        p = verdict["pairs"][str(s)]
        L.append(f"- seed {s}: mean={p['G4']['delta_mean']:+.4f} sd={p['G5']['sd']:.4f} "
                 f"CI=[{p['G5']['ci_lo']:+.4f}, {p['G5']['ci_hi']:+.4f}]")
    (out / "report.md").write_text("\n".join(L) + "\n")
    print(f"[verdict] state={verdict['state']} -> {out/'verdict.json'} (+report.md)")
    return 0 if verdict["state"] != "G1_MISSING" else 2


if __name__ == "__main__":
    sys.exit(main())