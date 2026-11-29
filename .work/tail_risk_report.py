#!/usr/bin/env python3
"""tail_risk_report.py -- the tail, measured instead of assumed.

Why this exists: the Steps v4 submission scored 5.234 s on the hidden 24 seeds and
ranked #1, but one hidden seed ran to 29.27 s. The best-half metric (the one the
leaderboard uses) hides that. So "the policy is fast" and "the policy occasionally
collapses" were both true, and only the first was being reported.

A ranking metric is not a risk metric. This tool reports the whole distribution of a
gate run -- mean, median, P90, P95, max, failure rate -- and it never selects the
best half. Two runs are only compared when they cover the same seed set; otherwise
the comparison is refused rather than silently made.

Usage:
  python .work/tail_risk_report.py .work/gate_omp_st_s2c_8_71.json [more.json ...]
  python .work/tail_risk_report.py --compare a.json b.json
"""
from __future__ import annotations

import json
import pathlib
import statistics
import sys

FAIL_THRESHOLD = 30.0      # a seed that does not finish (the CLI's own cap)
SLOW_THRESHOLD = 10.0      # "finished but very slow" -- the shape of the hidden tail


def load(path: str) -> dict:
    d = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    seeds = d.get("seeds") or []
    rows = []
    for s in seeds:
        finished = bool(s.get("finished"))
        res = s.get("result")
        rows.append({
            "seed": s.get("seed"),
            "result": res,
            "finished": finished,
            # an unfinished seed is worse than any recorded number -> the CLI's cap
            "effective": float(res) if (finished and res is not None) else FAIL_THRESHOLD,
            "falls": s.get("falls"),
        })
    return {
        "path": path,
        "run_id": d.get("run_id"),
        "seed_set": d.get("seed_set"),
        "metric": d.get("metric"),
        "rows": rows,
        "leaderboard_best_half": d.get("result"),
        "leaderboard_worst": d.get("worst_result"),
    }


def pct(vals: list[float], p: float) -> float:
    """empirical percentile (nearest-rank); the sample size is reported alongside"""
    if not vals:
        return float("nan")
    s = sorted(vals)
    k = max(1, min(len(s), int(round(p / 100.0 * len(s) + 0.5))))
    return s[k - 1]


def summarize(run: dict) -> dict:
    rows = run["rows"]
    eff = [r["effective"] for r in rows]
    fin = [r["effective"] for r in rows if r["finished"]]
    fails = [r for r in rows if not r["finished"]]
    slow = [r for r in rows if r["finished"] and r["effective"] > SLOW_THRESHOLD]
    return {
        "run_id": run["run_id"],
        "seed_set": run["seed_set"],
        "n_total": len(rows),
        "n_finished": len(fin),
        "n_failed": len(fails),
        "failure_rate": round(len(fails) / len(rows), 4) if rows else None,
        "mean": round(statistics.fmean(eff), 4) if eff else None,
        "median": round(statistics.median(eff), 4) if eff else None,
        "p90": round(pct(eff, 90), 4) if eff else None,
        "p95": round(pct(eff, 95), 4) if eff else None,
        "max": round(max(eff), 4) if eff else None,
        "slow_count_over_10s": len(slow),
        "slow_seeds": [r["seed"] for r in slow][:10],
        "worst_seeds": sorted(
            [{"seed": r["seed"], "effective": r["effective"], "finished": r["finished"]} for r in rows],
            key=lambda r: -r["effective"])[:5],
        "leaderboard_best_half": run["leaderboard_best_half"],
        "leaderboard_worst": run["leaderboard_worst"],
        "limits": [
            "P95/CVaR on a few dozen seeds is a sample statistic, not an estimate of the true "
            "tail probability",
            "the best-half leaderboard metric deliberately discards the worst half",
        ],
    }


def main(argv: list[str]) -> int:
    compare = "--compare" in argv
    paths = [a for a in argv if not a.startswith("--") and a.endswith(".json")]
    if not paths:
        print(__doc__)
        return 1
    runs = [load(p) for p in paths]
    if compare and len(runs) == 2:
        a, b = runs
        if a["seed_set"] != b["seed_set"] or {r["seed"] for r in a["rows"]} != {r["seed"] for r in b["rows"]}:
            print("REFUSING to compare: the two runs do not cover the same seed set.")
            print(f"  {a['path']}: {a['seed_set']} n={len(a['rows'])}")
            print(f"  {b['path']}: {b['seed_set']} n={len(b['rows'])}")
            return 2
        am = {r["seed"]: r["effective"] for r in a["rows"]}
        bm = {r["seed"]: r["effective"] for r in b["rows"]}
        deltas = [bm[s] - am[s] for s in am]
        print(f"  paired over {len(deltas)} seeds: mean delta {statistics.fmean(deltas):+.4f} s, "
              f"median {statistics.median(deltas):+.4f} s, worst {max(deltas):+.4f} s")
    out = []
    for r in runs:
        s = summarize(r)
        out.append(s)
        print(f"\n=== {s['run_id']}  ({s['seed_set']})")
        print(f"  n={s['n_total']}  finished={s['n_finished']}  failed={s['n_failed']} "
              f"({(s['failure_rate'] or 0) * 100:.1f}%)")
        print(f"  mean={s['mean']}  median={s['median']}  p90={s['p90']}  p95={s['p95']}  max={s['max']}")
        print(f"  slow(>10s)={s['slow_count_over_10s']} seeds={s['slow_seeds']}")
        print(f"  worst: {s['worst_seeds']}")
        print(f"  leaderboard best-half={s['leaderboard_best_half']}  (the number the board shows)")
    if len(out) == 1:
        pathlib.Path(".work/tail_risk_report.json").write_text(
            json.dumps(out[0], ensure_ascii=False, indent=1), encoding="utf-8")
        print("\n  -> .work/tail_risk_report.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
