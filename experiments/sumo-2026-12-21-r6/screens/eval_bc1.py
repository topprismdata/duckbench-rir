#!/usr/bin/env python3
"""Evaluate the sumo-bc1 export (board_aligned + camper 0.2 field) on a fresh pool.

Paired vs ba60 and vs CTRL.final (both already have fresh-pool baselines from K110/K111).
Correct scoring (K110): winner == 'a' = own win.
Run: python3 eval_bc1.py  (after training finishes; reads EXPORT_DIR env or default)
"""
import glob
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from screen_r6_anchor import RUNS, simulate, summarize, CAMPER  # noqa: E402
from screen_r6_promote import paired_bootstrap, hp_of  # noqa: E402

ROOT = HERE.parent.parent.parent
BA60 = ROOT / "duck-rl/submissions/sumo-ba60"
CTRL = ROOT / "experiments/sumo-2026-12-20/exports/CTRL.final"
BC1 = Path(os.environ.get("BC1_DIR", str(ROOT / "duck-rl/submissions/sumo-bc1")))
SEED0, SEED1 = 524, 555


def load(label, s0, s1):
    for f in sorted(glob.glob(str(RUNS / label / "*" / "run.json"))):
        d = json.loads(open(f).read())
        eps = d.get("match", d).get("episodes") or []
        if eps and eps[0]["seed"] == s0 and eps[-1]["seed"] == s1:
            return eps
    return None


def run_one(name, sub_dir):
    eps = {}
    for panel, opp in (("camper", str(CAMPER)), ("hard", "house:hard")):
        label = f"{name}__{panel}"
        cached = load(label, SEED0, SEED1)
        if cached:
            eps[panel] = cached
            s = summarize(cached)
            print(f"[cached] {label}: pts={s['pts']} w={s['w']} l={s['l']} d={s['d']}", flush=True)
            continue
        r = simulate(str(Path(sub_dir) / "submission.json"), opp, SEED0, SEED1, str(RUNS / label), label)
        eps[panel] = r["episodes"]
        s = summarize(r["episodes"])
        print(f"[run] {label}: pts={s['pts']} w={s['w']} l={s['l']} d={s['d']}", flush=True)
    return eps


def main():
    sub = BC1 if (BC1 / "submission.json").exists() else None
    if sub is None:
        print(f"no export at {BC1}"); return 1
    res = {}
    e_bc1 = run_one("bc1", sub)
    e_base = run_one("base_ba60", BA60)
    e_ctrl = run_one("CTRL.final", CTRL)
    for panel in ("camper", "hard"):
        for nm, e in (("bc1", e_bc1), ("CTRL.final", e_ctrl)):
            p = paired_bootstrap(e[panel], e_base[panel])
            res[f"paired_{nm}_vs_ba60__{panel}"] = p
            print(f"PAIRED {nm} vs ba60 [{panel}]: {p}", flush=True)
        p2 = paired_bootstrap(e_bc1[panel], e_ctrl[panel])
        res[f"paired_bc1_vs_CTRL__{panel}"] = p2
        print(f"PAIRED bc1 vs CTRL [{panel}]: {p2}", flush=True)
    (HERE / "results_bc1_524_555.json").write_text(json.dumps(res, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())