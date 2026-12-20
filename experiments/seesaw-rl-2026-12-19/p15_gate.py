#!/usr/bin/env python3
"""p15 deployment gate (frozen in RESULTS.md 2026-12-20, before p15 training finished).

Paired per-seed comparison of the candidate assembly vs the deployed p14 assembly on a panel:
  - delta mean (cand - base) in ms
  - paired t
  - best-half bootstrap 95% CI (resample seeds with replacement, re-sort each arm, best half
    mean, difference) — the official ranking metric's local analogue
  - win/loss counts, DNF counts
Usage:
  p15_gate.py <cand_eval.json> <base_eval.json> <label>
Both evals are official `kit eval` outputs (per_seed: [{seed, result, finished, ...}]).
"""
import json
import sys

import numpy as np

UNFINISHED = 30.0
BOOT = 20000
SEED = 1201


def load(path):
    d = json.load(open(path))
    ps = d["per_seed"]
    return d, {int(e["seed"]): float(e["result"]) for e in ps}


def besthalf(arr):
    s = np.sort(np.asarray(arr, float))
    return float(s[: len(s) // 2].mean())


def main():
    cand, base, label = sys.argv[1], sys.argv[2], sys.argv[3]
    cd, cm = load(cand)
    bd, bm = load(base)
    ks = sorted(set(cm) & set(bm))
    c = np.array([cm[k] for k in ks])
    b = np.array([bm[k] for k in ks])
    d = c - b
    n = len(ks)
    mean_ms = d.mean() * 1000
    se = d.std(ddof=1) / np.sqrt(n) * 1000
    t = mean_ms / se if se else 0.0
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, n, size=(BOOT, n))
    boot = np.array([besthalf(c[i]) - besthalf(b[i]) for i in idx]) * 1000
    lo, hi = np.percentile(boot, [2.5, 97.5])
    wins = int((d < 0).sum())
    cdnf = sum(1 for v in c if v >= UNFINISHED)
    bdnf = sum(1 for v in b if v >= UNFINISHED)
    cbh, bbh = besthalf(c), besthalf(b)
    passed = hi < 0 and cdnf == 0
    out = {
        "label": label, "n": n,
        "cand_result": cd.get("result"), "base_result": bd.get("result"),
        "cand_besthalf": cbh, "base_besthalf": bbh,
        "paired_mean_ms": mean_ms, "paired_se": se, "paired_t": t,
        "boot_ci_ms": [lo, hi],
        "wins": wins, "losses": n - wins,
        "cand_dnf": cdnf, "base_dnf": bdnf,
        "verdict": "PASS" if passed else "FAIL",
        "per_seed_delta_ms": {str(k): (cm[k] - bm[k]) * 1000 for k in ks},
    }
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
