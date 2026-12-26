#!/usr/bin/env python3
"""Paired per-seed analysis across R6 gate/anchor screen runs (seeds 8-39).

Reads every screens/runs/<label>/<run>/run.json, extracts per (seed,side) pts,
pairs each variant against base_ba60, reports mean delta + sign test.
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"


SEEDS = set(range(8, 40))


def load(label):
    """label -> {(seed, side): pts}; newest run whose episodes cover seeds 8-39 x {a,b}."""
    d = RUNS / label
    for rp in sorted(d.glob("*/run.json"), reverse=True):
        run = json.loads(rp.read_text())
        eps = run.get("match", run).get("episodes", [])
        seeds = {e["seed"] for e in eps}
        if not seeds or not seeds <= SEEDS:
            continue
        out = {}
        for e in eps:
            side = "b" if e["swapped"] else "a"
            win = e["winner"]
            pts = 1.0 if win == side else (0.5 if win is None else 0.0)
            out[(e["seed"], side)] = pts
        return out
    return None


def sign_test(deltas):
    """two-sided binomial sign test on non-zero deltas"""
    pos = sum(1 for d in deltas if d > 0)
    neg = sum(1 for d in deltas if d < 0)
    n = pos + neg
    if n == 0:
        return 1.0, pos, neg
    k = min(pos, neg)
    # exact two-sided binomial p
    p = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n * 2
    return min(p, 1.0), pos, neg


def main():
    base = load("base_ba60__camper"), load("base_ba60__hard")
    panels = {"camper": base[0], "hard": base[1]}
    labels = sorted(p.parent.parent.name for p in RUNS.glob("*/*/run.json"))
    labels = sorted({l.rsplit("__", 1)[0] for l in labels} - {"base_ba60"})
    print(f"{'variant':26s} {'panel':7s} {'meanΔ':>8s} {'pts':>7s} {'base':>7s} {'w/l':>7s} {'p':>8s}")
    for cand in labels:
        for panel in ("camper", "hard"):
            b = panels[panel]
            c = load(f"{cand}__{panel}")
            if not c or not b:
                continue
            keys = sorted(set(b) & set(c))
            deltas = [c[k] - b[k] for k in keys]
            mean_d = sum(deltas) / len(deltas)
            p, pos, neg = sign_test(deltas)
            print(f"{cand:26s} {panel:7s} {mean_d:+8.4f} {sum(c[k] for k in keys)/len(keys):7.4f} "
                  f"{sum(b[k] for k in keys)/len(keys):7.4f} {pos:3d}/{neg:<3d} {p:8.4f}")


if __name__ == "__main__":
    main()