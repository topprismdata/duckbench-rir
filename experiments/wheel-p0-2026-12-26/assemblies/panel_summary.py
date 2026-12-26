#!/usr/bin/env python3
"""P0-B assembly panel summary — the archived readout script for the panel-*.json
files (campaign convention: Δ = candidate − reference, negative = faster, paired
by seed ordinal). Practice 0-7 (8 seeds) and diagnostic 2000-2031 (32 fresh seeds,
unused by any prior wheel pool). Zero training / zero upload / zero official quota.

Usage: python3 panel_summary.py [--dir assemblies]
"""
import argparse, json, statistics
from pathlib import Path


def load_panel(path: Path):
    d = json.loads(path.read_text())
    seeds = d["seeds"]
    if isinstance(seeds, dict):
        rows = [{"ordinal": int(k), "result": (v["result"] if isinstance(v, dict) else v)}
                for k, v in seeds.items()]
    else:
        rows = [{"ordinal": (p.get("seed", p.get("ordinal", i)) if isinstance(p, dict) else i),
                 "result": (p["result"] if isinstance(p, dict) else p)}
                for i, p in enumerate(seeds)]
    return {"result": d.get("result"), "by_ordinal": {r["ordinal"]: r["result"] for r in rows}}


def bh(xs):
    s = sorted(xs)
    return statistics.mean(s[: len(s) // 2])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(Path(__file__).resolve().parent))
    ap.add_argument("--seeds", default="2000-2031")
    args = ap.parse_args()
    base = Path(args.dir)
    tag = args.seeds
    arms = {}
    for p in sorted(base.glob(f"panel-*-s{tag}.json")):
        try:
            arms[p.name[len("panel-"):-len(f"-s{tag}.json")]] = load_panel(p)
        except ValueError:  # a failed run left an empty .json (its .err is the record)
            print(f"  (skipping unreadable {p.name} -- see .err)")
    ref = arms.get("ctl")
    if ref is None:
        raise SystemExit("no ctl panel as reference")
    ordinals = sorted(ref["by_ordinal"])
    print(f"panel tag {tag}, n={len(ordinals)} | convention: Δ = candidate − reference (negative = faster)")
    for name, arm in arms.items():
        xs = [arm["by_ordinal"][o] for o in ordinals if o in arm["by_ordinal"]]
        row = f"{name:5s} result={arm['result']} bh={bh(xs):.4f} mean={statistics.mean(xs):.3f} " \
              f"DNF={sum(1 for x in xs if x >= 15)}"
        if name != "ctl":
            d = [arm["by_ordinal"][o] - ref["by_ordinal"][o] for o in ordinals if o in arm["by_ordinal"]]
            row += f" | paired Δ mean={statistics.mean(d):+.3f} faster {sum(1 for x in d if x < 0)}/{len(d)}"
        print(row)


if __name__ == "__main__":
    main()
