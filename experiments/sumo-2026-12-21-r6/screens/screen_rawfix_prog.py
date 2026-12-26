#!/usr/bin/env python3
"""Rawfix program-level home/push vx screen on fresh pool 956-987 (K113 §8).

Rawfix has an anomalous home-node fall rate (21/64 vs 7/64 for ba60/CTRL). Hypothesis: the raw
home feed vx=0.4 (raw command slot, ~0.19 m/s) may be too aggressive for its gait. Single-variable
feed sweep, paired vs rawfix base, same pool 956-987 (fresh).
"""
import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from screen_r6_anchor import EXPORTS, RUNS, simulate, summarize, CAMPER  # noqa: E402
from screen_r6_promote import hp_of, paired_bootstrap  # noqa: E402

ROOT = HERE.parent.parent.parent
RAW = ROOT / "duck-rl/submissions/sumo-rawfix"
SEED0, SEED1 = 956, 987
PANELS = (("camper", str(CAMPER)), ("hard", "house:hard"))

VARIANTS = {
    "rawfix_base": None,
    "rawfix_home_vx30": ("home", "abs(cb) < 0.8, 0.4,", "abs(cb) < 0.8, 0.3,"),
    "rawfix_home_vx25": ("home", "abs(cb) < 0.8, 0.4,", "abs(cb) < 0.8, 0.25,"),
    "rawfix_home_vx20": ("home", "abs(cb) < 0.8, 0.4,", "abs(cb) < 0.8, 0.2,"),
    "rawfix_push_vx30": ("push", "0.4", "0.3"),
}


def build_export(name):
    dst = EXPORTS / name
    if dst.exists():
        return dst
    shutil.copytree(RAW, dst)
    spec = VARIANTS[name]
    if spec is not None:
        node, old, new = spec
        prog = json.loads((RAW / "program.json").read_text())
        feed = prog["nodes"][node]["feed"]
        assert old in feed["vx"], f"{node} vx is {feed['vx']!r}, expected to contain {old!r}"
        feed["vx"] = feed["vx"].replace(old, new, 1)
        (dst / "program.json").write_text(json.dumps(prog, indent=1, ensure_ascii=False))
    return dst


def main():
    RUNS.mkdir(parents=True, exist_ok=True)
    results = {"format": "sumo-r6-rawfix-prog-screen/1", "seeds": f"{SEED0}-{SEED1}",
               "note": "fresh pool 956-987; single-variable feed sweep over rawfix; exploratory",
               "candidates": {}, "paired": {}}
    eps_store = {}
    for cand in VARIANTS:
        path = build_export(cand)
        for panel, opp in PANELS:
            label = f"{cand}__{panel}"
            t0 = time.time()
            print(f"[rfx] {label} ...", flush=True)
            out = simulate(str(path / "submission.json"), opp, SEED0, SEED1,
                           str(RUNS / label), label)
            eps_store[label] = out["episodes"]
            s = summarize(out["episodes"])
            s["run_path"] = out["run_path"]
            s["wall_s"] = out["wall_s"]
            results["candidates"][label] = s
            print(f"[rfx] {label}: pts={s['pts']} w={s['w']} l={s['l']} d={s['d']} "
                  f"falls={s['falls']} ({time.time()-t0:.0f}s)", flush=True)
    for panel, _ in PANELS:
        for cand in VARIANTS:
            if cand == "rawfix_base":
                continue
            key = f"{cand}__{panel}"
            results["paired"][key] = paired_bootstrap(
                eps_store[key], eps_store[f"rawfix_base__{panel}"])
            p = results["paired"][key]
            print(f"[rfx] paired {key}: d={p['point_pts_delta']:+.4f} "
                  f"CI{p['ci95']} P(>0)={p['p_delta_gt_0']}", flush=True)
    (HERE / "results_rawfix_prog_956_987.json").write_text(
        json.dumps(results, indent=1, ensure_ascii=False) + "\n")
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
