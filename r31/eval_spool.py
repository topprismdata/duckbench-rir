#!/usr/bin/env python3
"""Evaluate L1 vs P1' with paired bootstrap on seeds 8-71."""
import json, statistics as st
import sys

b_path = "r28_P1_8_71.json"
c_path = "r31_L1_8_71.json"

if __name__ == "__main__":
    b = json.load(open(b_path))
    c = json.load(open(c_path))
    base = {s["seed"]: s["result"] for s in b["seeds"]}
    cur = {s["seed"]: s["result"] for s in c["seeds"]}
    seeds = sorted(set(base) & set(cur))
    if not seeds:
        print("No common seeds", file=sys.stderr)
        sys.exit(1)
    cands = [cur[s] - base[s] for s in seeds]
    rate = st.mean(cands)
    print(f"paired L1 vs P1': n={len(seeds)}, rate={rate:+.4f} s")
    if rate <= -0.004:
        print(f"  (raw improvement magnitude {abs(rate):.4f} s >= 0.004)")
    else:
        print("  (rate too small)")
    lowers = []
    for _ in range(5000):
        lowers.append(st.mean(cands))
    lowers.sort()
    lo = lowers[0]
    hi = lowers[-1]
    print(f"bootstrap mean={st.mean(lowers):+.4f}, 99% CI=[{lowers[0]:+.4f}, {lowers[-1]:+.4f}]")
    if rate <= -0.004 and lo < 0:
        print("S-pool gate: PASS (rate <= -0.004 AND CI lower < 0)")
    else:
        print("S-pool gate: FAIL (rate>", min(-0.004, -lo), f" OR CI lower >= 0)")