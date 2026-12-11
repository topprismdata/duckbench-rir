#!/usr/bin/env python3
"""Board statistics for the 384-seed panel, with the statistic made explicit.

Two different numbers can be called "the board":

* **shaped** (official-shaped): mean over the 16 panels of that panel's best-12-of-24 mean.
  This is the estimator of the official metric (one submission = 24 hidden seeds, score =
  mean of the best 12). USE THIS for any local->official comparison.
* **pooled** (pooled best-12-of-384): the mean of the 12 fastest of all 384 seeds.
  It is NOT the official metric and it is NOT comparable to an official score: it
  cherry-picks 12 seeds out of 384, so it reads fast and it compresses a partial shift.

Usage:
  python3 tools/boardstats.py base_472_855.json dg11r_58753024=./dg11r_58753024.map.json
"""
import json
import sys

import numpy as np

CHUNK = 24


def load(path):
    d = json.load(open(path))
    return {int(k): v for k, v in d.items()}


def panels(m):
    """seed -> chunk index (chunks are 24 consecutive seeds, counted positionally)."""
    return {s: i // CHUNK for i, s in enumerate(sorted(m))}


def shaped(m):
    """mean over panels of that panel's best-12-of-24 mean (official-shaped)."""
    by = {}
    pid = panels(m)
    for s, v in m.items():
        by.setdefault(pid[s], []).append(float(v["t"]))
    return float(np.mean([np.mean(sorted(v)[:12]) for v in by.values()]))


def pooled(m):
    """mean of the 12 fastest of all seeds (NOT the official metric)."""
    return float(np.mean(sorted(float(v["t"]) for v in m.values())[:12]))


def per_panel_delta(cand, base):
    pc, pb = panels(cand), panels(base)
    out = []
    for i in sorted(set(pc.values()) & set(pb.values())):
        c = [cand[s]["t"] for s in sorted(cand) if pc[s] == i]
        b = [base[s]["t"] for s in sorted(base) if pb[s] == i]
        out.append(np.mean(sorted(c)[:12]) - np.mean(sorted(b)[:12]))
    return np.array(out)


def main():
    base = load(sys.argv[1])
    print(f"reference: {sys.argv[1]}  n={len(base)}")
    print(f"  shaped board (official-shaped) {shaped(base):.4f}   pooled best-12-of-384 {pooled(base):.4f}")
    for arg in sys.argv[2:]:
        label, path = arg.split("=", 1)
        cand = load(path)
        common = sorted(set(cand) & set(base))
        d = per_panel_delta(cand, base)
        sd = np.array([cand[s]["t"] - base[s]["t"] for s in common])
        rng = np.random.default_rng(0)
        bs = [rng.choice(d, len(d), replace=True).mean() for _ in range(10000)]
        lo, hi = np.percentile(bs, [2.5, 97.5])
        print(f"  {label}")
        print(f"    shaped board {shaped(cand):.4f}  (ref {shaped(base):.4f})  "
              f"delta {np.mean(d)*1000:+.1f} ms (median per-panel {np.median(d)*1000:+.1f})")
        print(f"    bootstrap 95% CI over 16 panels [{lo*1000:+.1f}, {hi*1000:+.1f}] ms   "
              f"panels better {(d < 0).sum()}/16")
        print(f"    paired per-seed: median {np.median(sd)*1000:+.1f} ms  mean {sd.mean()*1000:+.1f} ms  "
              f"IQR [{np.percentile(sd, 25)*1000:+.1f}, {np.percentile(sd, 75)*1000:+.1f}]  "
              f"better {(sd < 0).sum()}/{len(sd)}")
        print(f"    pooled best-12-of-384 {pooled(cand):.4f} (ref {pooled(base):.4f})  "
              f"<- NOT the official metric; do not use for local->official conversion")
        print(f"    falls {sum(cand[s].get('falls', 0) for s in common)} "
              f"(ref {sum(base[s].get('falls', 0) for s in common)})   "
              f"unfinished {sum(1 for s in common if not cand[s].get('fin', True))}")


if __name__ == "__main__":
    main()
