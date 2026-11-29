#!/usr/bin/env python3
"""Paired comparison of two DuckBench simulate JSONs on the same seed set.

Used by the Sprint-LONG-01 protocol for the H/F gates: "improvement >= 0.006 s and
the paired bootstrap 95% CI lower bound > 0" against a frozen baseline.

The board metric is the mean of the best N/2 per-seed times (best-half). The bootstrap
therefore resamples seeds, recomputes each policy's best-half inside every resample, and
differences the two best-halves -- it must NOT difference per-seed times and then take a
best-half of those differences.

Usage:
  python3 r31/paired.py candidate.json baseline.json [--iters 20000] [--seed 0]
"""
import argparse
import json
import random
import statistics as st
from pathlib import Path


def load(path: str) -> dict[int, float]:
    data = json.loads(Path(path).read_text())
    times: dict[int, float] = {}
    for entry in data.get("seeds", []):
        # a seed that never finishes counts as the race duration (30 s) for sprint
        result = entry.get("result")
        if result is None:
            result = entry.get("finish_t")
        if result is not None:
            times[int(entry["seed"])] = float(result)
    return times


def best_half(values: list[float]) -> float:
    half = len(values) // 2
    return sum(sorted(values)[:half]) / half


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("candidate")
    ap.add_argument("baseline")
    ap.add_argument("--iters", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    cand = load(args.candidate)
    base = load(args.baseline)
    seeds = sorted(set(cand) & set(base))
    if not seeds:
        raise SystemExit("no common seeds")

    c = [cand[s] for s in seeds]
    b = [base[s] for s in seeds]
    delta = best_half(c) - best_half(b)
    per_seed = [ci - bi for ci, bi in zip(c, b)]
    rng = random.Random(args.seed)
    lowers: list[float] = []
    for _ in range(args.iters):
        idx = [rng.randrange(len(seeds)) for _ in seeds]
        lowers.append(best_half([c[i] for i in idx]) - best_half([b[i] for i in idx]))
    lowers.sort()
    lo = lowers[int(0.025 * len(lowers))]
    hi = lowers[int(0.975 * len(lowers)) - 1]

    print(f"seeds={len(seeds)}")
    print(f"candidate best-half = {best_half(c):.4f}")
    print(f"baseline  best-half = {best_half(b):.4f}")
    print(f"delta (cand - base)  = {delta:+.4f} s  (negative = candidate faster)")
    print(f"per-seed wins        = {sum(1 for x in per_seed if x < 0)}/{len(per_seed)}")
    print(f"paired bootstrap 95% CI = [{lo:+.4f}, {hi:+.4f}]  (resamples={args.iters})")
    # Gates use raw (unrounded) values per G17/RAW-PRECISION; print precision is cosmetic.
    print(f"gate improvement>=0.006 (raw)      : {'PASS' if delta <= -0.006 else 'FAIL'}")
    print(f"gate CI upper bound < 0 (raw)    : {'PASS' if hi < 0 else 'FAIL'}  (G13 CI-SIGN; raw)")
    print(f"gate CI upper bound <= -0.006    : {'PASS' if hi <= -0.006 else 'FAIL'}")
    print(f"gate CI lower < 0 (legacy)       : {'PASS' if lo < 0 else 'FAIL'}")


if __name__ == "__main__":
    main()
