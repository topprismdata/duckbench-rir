#!/usr/bin/env python3
"""E12 paired best-half bootstrap for Sprint training arms.

Protocol (from GPT R3 consult, Q5.3): when comparing two arms, resample the
SAME seed IDs with replacement, then re-sort each arm's finish times and
recompute that arm's best-half before differencing.  Position-pairing the two
arms' independently-fastest seed sets is invalid: the fastest seed sets can
differ between arms.

Best-half statistic (best n/2 of n, unfinished = 30 s):

    B_n(pi) = (2/n) * sum_{j=1..n/2} T_(j)(pi)

Data sources (both local, no re-run):
  home/runs/<run>/summary.json            -> curve, run_card (best/last/sps)
  submissions/<run>/submission.json       -> train.run_best.rec.per_seed

Usage:
    python tools/e12_paired_bootstrap.py r47_sprint_control_long r48_sprint_hinge_long
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "home" / "runs"
SUBS = ROOT / "submissions"
UNFINISHED = 30.0
BOOTSTRAP = 20000
SEED = 1201


def load_summary(run: str) -> dict:
    path = RUNS / run / "summary.json"
    if not path.exists():
        raise SystemExit(f"missing run summary: {path}")
    return json.loads(path.read_text())


def load_best_eval(run: str) -> dict:
    """The kit's export carries the best-by-TS eval (with per-seed times)."""
    path = SUBS / run / "submission.json"
    if not path.exists():
        raise SystemExit(f"missing submission export: {path}")
    train = json.loads(path.read_text()).get("train", {})
    rec = (train.get("run_best") or {}).get("rec")
    if not rec or not rec.get("per_seed"):
        raise SystemExit(f"no per-seed data for the best checkpoint of {run}")
    return rec


def curve_points(summary: dict) -> list[tuple[int, float, float]]:
    return [(int(p[0]), float(p[1]), float(p[2])) for p in summary["curve"]["points"]]


def per_seed_map(rec: dict) -> dict[int, float]:
    pairs = [(int(seed), float(t)) for seed, t in rec["per_seed"]]
    seeds = [s for s, _ in pairs]
    if len(seeds) != len(set(seeds)):
        raise SystemExit("duplicate seed ids in per_seed data")
    # Unfinished runs count as 30 s under the official metric. The kit's TS
    # export already emits 30.0; make the conversion explicit so an upstream
    # change cannot silently slip an unfinished marker into the statistic.
    return {s: (UNFINISHED if not 0 < t < UNFINISHED else t) for s, t in pairs}


def best_half(times: list[float]) -> float:
    ordered = sorted(times)
    half = len(ordered) // 2
    return sum(ordered[:half]) / half


def paired_bootstrap(a: dict[int, float], b: dict[int, float], iters: int = BOOTSTRAP) -> dict:
    """Same-seed resampling; re-sort each arm; difference of best-half (b - a).

    Fail closed when the seed sets differ: a set intersection would silently
    drop seeds and change the statistic.
    """
    if set(a) != set(b):
        raise SystemExit(f"seed sets differ: only A={sorted(set(a)-set(b))}, only B={sorted(set(b)-set(a))}")
    seeds = sorted(a)
    if not seeds:
        raise SystemExit("no shared seeds between arms")
    n = len(seeds)
    half = n // 2
    rng = random.Random(SEED)
    diffs: list[float] = []
    for _ in range(iters):
        sample = [seeds[rng.randrange(n)] for _ in range(n)]
        ba = sum(sorted(a[s] for s in sample)[:half]) / half
        bb = sum(sorted(b[s] for s in sample)[:half]) / half
        diffs.append(bb - ba)
    diffs.sort()
    lo = diffs[int(0.025 * len(diffs))]
    hi = diffs[int(0.975 * len(diffs)) - 1]
    return {
        "n_seeds": n,
        "best_half_a": best_half([a[s] for s in seeds]),
        "best_half_b": best_half([b[s] for s in seeds]),
        "delta_b_minus_a": best_half([b[s] for s in seeds]) - best_half([a[s] for s in seeds]),
        "ci95": [lo, hi],
        "p_delta_negative": sum(1 for d in diffs if d < 0) / len(diffs),
    }


def platform_mean(points: list[tuple[int, float, float]]) -> dict:
    """Mean of the last third of the eval curve (plateau), plus its SD."""
    tail = points[-(len(points) // 3):]
    vals = [r for _, _, r in tail]
    mean = sum(vals) / len(vals)
    var = sum((v - mean) ** 2 for v in vals) / (len(vals) - 1) if len(vals) > 1 else 0.0
    return {"mean": mean, "sd": var ** 0.5, "n_evals": len(vals)}


def best_at_or_before(points, limit_steps=None, limit_s=None):
    best = None
    for st, t, r in points:
        if limit_steps is not None and st > limit_steps:
            continue
        if limit_s is not None and t > limit_s:
            continue
        if best is None or r < best["result"]:
            best = {"steps": st, "train_s": t, "result": r}
    return best


def report(run_a: str, run_b: str) -> dict:
    sa, sb = load_summary(run_a), load_summary(run_b)
    pa, pb = curve_points(sa), curve_points(sb)
    rec_a, rec_b = load_best_eval(run_a), load_best_eval(run_b)
    pm_a, pm_b = platform_mean(pa), platform_mean(pb)
    out = {
        "arms": {
            run_a: {
                "steps": sa["steps"],
                "train_s": sa["train_s"],
                "best": sa["run_card"]["best"],
                "last": sa["run_card"]["last"],
                "sps_median": sa["run_card"]["sps"]["median"],
                "best_checkpoint": rec_a["onnx"].rsplit("/", 1)[-1],
            },
            run_b: {
                "steps": sb["steps"],
                "train_s": sb["train_s"],
                "best": sb["run_card"]["best"],
                "last": sb["run_card"]["last"],
                "sps_median": sb["run_card"]["sps"]["median"],
                "best_checkpoint": rec_b["onnx"].rsplit("/", 1)[-1],
            },
        },
        "paired_best_half": paired_bootstrap(per_seed_map(rec_a), per_seed_map(rec_b)),
        "platform_mean_last_third": {run_a: pm_a, run_b: pm_b},
        "platform_mean_delta_b_minus_a": pm_b["mean"] - pm_a["mean"],
    }
    pooled = ((pm_a["sd"] ** 2 + pm_b["sd"] ** 2) / 2) ** 0.5
    out["platform_mean_delta_in_sd"] = (pm_b["mean"] - pm_a["mean"]) / pooled if pooled else None
    t_best_b = rec_b["train_elapsed_s"]
    out["matched_wall_clock"] = {
        "at_b_best_checkpoint_train_s": t_best_b,
        run_a: best_at_or_before(pa, limit_s=t_best_b),
        run_b: best_at_or_before(pb, limit_s=t_best_b),
    }
    s_best_b = rec_b["steps"]
    out["matched_step_count"] = {
        "at_b_best_checkpoint_steps": s_best_b,
        run_a: best_at_or_before(pa, limit_steps=s_best_b),
        run_b: best_at_or_before(pb, limit_steps=s_best_b),
    }
    return out


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    result = report(sys.argv[1], sys.argv[2])
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
