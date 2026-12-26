#!/usr/bin/env python3
"""Paired-bootstrap gate for Saucer candidates vs a frozen baseline (K43 method).

Reconstruction of the lost tmp/gate_saucer_a5.py, validated by positive control:
run against a5-vs-a3 baseline evals it reproduces K43's published numbers
(S: delta +2.513, wins 30/32, CI ~[2.06, 3.10]; H/F: +2.672, 122/128, [2.53, 2.81]).

Gate (pre-registered in r29/decisions.tsv 2026-12-08, K43 §2.5):
  - best-half delta >= 0.10 rpm AND paired-bootstrap 95% CI lower bound > 0
  - mean delta >= 0.10 rpm and median delta > 0 also reported (K43 required all)
  - exit 0 = PASS, 1 = FAIL

Inputs are `duckbench kit eval --submission <sub> --seeds <pool>` JSONs.
The script refuses missing / duplicate / out-of-set / mismatched seeds (K43).

Usage:
  python gate_saucer_paired.py --candidate C.json --baseline B.json --pool S
  python gate_saucer_paired.py --candidate C.json --baseline B.json --pool HF --json out.json
"""
from __future__ import annotations

import argparse
import json
import random
import statistics as st
import sys

B = 20000          # bootstrap resamples
BOOT_SEED = 42     # fixed: reproducible CIs across reruns
DELTA_MIN = 0.10   # rpm, pre-registered threshold (do not tune after seeing results — K53)

POOLS = {
    "S":  {"seeds": set(range(8, 40)),           "half": 16},   # 8-39, n=32
    "HF": {"seeds": set(range(640, 704)) | set(range(768, 832)), "half": 64},  # 640-703,768-831, n=128
}


def load_eval(path: str, pool: str) -> tuple[list[int], list[float]]:
    """Load a kit-eval JSON; enforce the frozen seed set exactly once each."""
    spec = POOLS[pool]
    d = json.load(open(path))
    seeds = d["seeds"]
    scores = [x["score"] for x in d["per_seed"]]
    if len(seeds) != len(scores):
        sys.exit(f"FAIL {path}: seeds/per_seed length mismatch")
    if len(set(seeds)) != len(seeds):
        sys.exit(f"FAIL {path}: duplicate seeds")
    if set(seeds) != spec["seeds"]:
        missing = sorted(spec["seeds"] - set(seeds))
        extra = sorted(set(seeds) - spec["seeds"])
        sys.exit(f"FAIL {path}: seed set != {pool} pool (missing {missing[:5]}, extra {extra[:5]})")
    if d["n"] != len(spec["seeds"]):
        sys.exit(f"FAIL {path}: n={d['n']} != pool size {len(spec['seeds'])}")
    return seeds, scores


def best_half(scores: list[float], half: int) -> float:
    return sum(sorted(scores, reverse=True)[:half]) / half


def paired_bootstrap_ci(s_cand: list[float], s_base: list[float], half: int,
                        b: int = B, seed: int = BOOT_SEED) -> tuple[float, float]:
    """Paired resample of seed indices; best-half delta per resample; 2.5/97.5 percentiles."""
    n = len(s_cand)
    rng = random.Random(seed)
    deltas = []
    for _ in range(b):
        idx = [rng.randrange(n) for _ in range(n)]
        deltas.append(best_half([s_cand[i] for i in idx], half)
                      - best_half([s_base[i] for i in idx], half))
    deltas.sort()
    return deltas[int(0.025 * b)], deltas[int(0.975 * b)]


def gate(candidate: str, baseline: str, pool: str) -> dict:
    spec = POOLS[pool]
    half = spec["half"]
    seeds_c, sc = load_eval(candidate, pool)
    seeds_b, sb = load_eval(baseline, pool)
    if seeds_c != seeds_b:
        sys.exit(f"FAIL: candidate and baseline seed orders differ ({pool})")

    bh_c, bh_b = best_half(sc, half), best_half(sb, half)
    lo, hi = paired_bootstrap_ci(sc, sb, half)
    wins = sum(1 for a, b in zip(sc, sb) if a > b)
    mean_d = st.mean(sc) - st.mean(sb)
    med_d = st.median(sc) - st.median(sb)
    bh_d = bh_c - bh_b

    passed = bh_d >= DELTA_MIN and lo > 0
    return {
        "pool": pool, "n": len(sc), "half": half,
        "candidate_best_half": round(bh_c, 3), "baseline_best_half": round(bh_b, 3),
        "best_half_delta": round(bh_d, 3),
        "ci95": [round(lo, 3), round(hi, 3)],
        "wins": f"{wins}/{len(sc)}",
        "mean_delta": round(mean_d, 3), "median_delta": round(med_d, 3),
        "threshold": DELTA_MIN, "bootstrap": {"B": B, "seed": BOOT_SEED},
        "verdict": "PASS" if passed else "FAIL",
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--baseline", required=True)
    ap.add_argument("--pool", required=True, choices=sorted(POOLS))
    ap.add_argument("--json", help="write the result dict here as well")
    a = ap.parse_args()
    r = gate(a.candidate, a.baseline, a.pool)
    line = (f"[{r['verdict']}] {r['pool']}: best_half {r['candidate_best_half']} vs "
            f"{r['baseline_best_half']} delta {r['best_half_delta']:+} "
            f"CI {r['ci95']} wins {r['wins']} mean {r['mean_delta']:+} median {r['median_delta']:+}")
    print(line)
    if a.json:
        json.dump(r, open(a.json, "w"), indent=1)
    sys.exit(0 if r["verdict"] == "PASS" else 1)


if __name__ == "__main__":
    main()
