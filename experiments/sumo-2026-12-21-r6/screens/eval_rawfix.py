#!/usr/bin/env python3
"""Evaluate the sumo-rawfix export (raw host FIXED program/feeds) on fresh pool 924-955.

Paired vs ba60 (and vs CTRL.final). Correct scoring (K110): winner == 'a' = own win.
Preregistered criteria (K113 §5):
  G-camper: rawfix camper pts >= ba60 same pool and paired delta P(>0) >= 0.95
  G-hard:   rawfix hard pts >= ba60 same pool and delta >= -0.03 (not significantly negative)
Run: python3 eval_rawfix.py
"""
import glob
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from screen_r6_anchor import RUNS, simulate, summarize, CAMPER  # noqa: E402
from screen_r6_promote import paired_bootstrap, hp_of  # noqa: E402

ROOT = HERE.parent.parent.parent
BA60 = ROOT / "duck-rl/submissions/sumo-ba60"
CTRL = ROOT / "experiments/sumo-2026-12-20/exports/CTRL.final"
RAW = Path(os.environ.get("RAW_DIR", str(ROOT / "duck-rl/submissions/sumo-rawfix")))
SEED0, SEED1 = 924, 955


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
        print(f"[run] {label}: pts={s['pts']} w={s['w']} l={s['l']} d={s['d']} falls={s['falls']}", flush=True)
    return eps


def main():
    sub = RAW if (RAW / "submission.json").exists() else None
    if sub is None:
        print(f"no export at {RAW}")
        return 1
    res = {}
    e_raw = run_one("rawfix", sub)
    e_base = run_one("base_ba60", BA60)
    e_ctrl = run_one("CTRL.final", CTRL)
    for panel in ("camper", "hard"):
        for nm, e in (("rawfix", e_raw), ("CTRL.final", e_ctrl)):
            p = paired_bootstrap(e[panel], e_base[panel])
            res[f"paired_{nm}_vs_ba60__{panel}"] = p
            print(f"PAIRED {nm} vs ba60 [{panel}]: {p}", flush=True)
        p2 = paired_bootstrap(e_raw[panel], e_ctrl[panel])
        res[f"paired_rawfix_vs_CTRL__{panel}"] = p2
        print(f"PAIRED rawfix vs CTRL [{panel}]: {p2}", flush=True)
    (HERE / "results_rawfix_924_955.json").write_text(json.dumps(res, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
