#!/usr/bin/env python3
"""R6 rival-sensing screen (2026-12-21). Zero training, single-variable program surgery on ba60.

Hypothesis (notebook F1/F2, K76): ba60's outward gate `od > cd + 0.03` is semantically dead when
the rival camps the ring centre (od~0 < cd => no push in-edge => stalemate => timeout loss).
The kit gives free clean omnidirectional rival torso sensing (rival_bearing/rival_dist, no noise,
opt-in via program.py RIVAL_SIGNALS); ba60 has never used it (estimates come from touch/target).

Variants (single-variable ladder over ba60):
  rival1        : ox/oy/ob/od upgraded to rival torso position; gate semantics UNCHANGED
  rival2        : rival1 + gate fix: outward = (od < 0.06 and rival_dist < 0.25) or (cd < od - 0.03)
                  (rival at centre AND engaged => drive-through converts; else we must be centre-side)
  rival2_crouch : rival2 + endgame anchor @ t>=14 (base-crouch@2, exit cd>0.15) = L1+L2 combo
Panels: camper + house-hard, seeds 8-39 (confirm set). EXPLORATORY: not a gate verdict.
Reference (confirm 8-39): base_ba60 camper 0.4609 hard 0.4688; end_crouch14 0.6328/0.5391.
"""
import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from screen_r6_anchor import (ANCHOR_NODE, anchor_edge, CROUCH, BA60, EXPORTS, RUNS,
                              simulate, summarize, CAMPER)  # noqa: E402

SEED0, SEED1 = 8, 39


def rival_lets(prog):
    prog = json.loads(json.dumps(prog))
    L = prog["let"]
    L["ox"] = "wx + rival_dist * cos(heading + rival_bearing)"
    L["oy"] = "wy + rival_dist * sin(heading + rival_bearing)"
    return prog


def gate_fix(prog):
    prog["let"]["outward"] = "(od < 0.06 and rival_dist < 0.25) or (cd < od - 0.03)"
    return prog


def add_anchor(prog, sub, t_start=14.0):
    for node in ("home", "face"):
        until = prog["nodes"][node]["until"]
        assert until[0].get("if") == "fallen", f"{node} until[0] is not the fallen edge"
        until.insert(1, anchor_edge(t_start))
    prog["nodes"]["anchor"] = json.loads(json.dumps(ANCHOR_NODE))
    sub["moves"].append({"nodes": ["anchor"], "move": CROUCH["move"], "pin": CROUCH["pin"],
                         "host": "raw", "command": {"anchor": {}}})
    return prog, sub


def build_exports():
    EXPORTS.mkdir(parents=True, exist_ok=True)
    specs = {"rival1": (False, False), "rival2": (True, False), "rival2_crouch": (True, True)}
    out = {}
    base_prog = json.loads((BA60 / "program.json").read_text())
    for cand, (gate, anchor) in specs.items():
        dst = EXPORTS / cand
        if dst.exists():
            out[cand] = dst
            continue
        shutil.copytree(BA60, dst)
        prog = rival_lets(base_prog)
        if gate:
            prog = gate_fix(prog)
        sub = json.loads((BA60 / "submission.json").read_text())
        if anchor:
            prog, sub = add_anchor(prog, sub)
        (dst / "program.json").write_text(json.dumps(prog, indent=1, ensure_ascii=False))
        (dst / "submission.json").write_text(json.dumps(sub, indent=1, ensure_ascii=False))
        out[cand] = dst
    return out


def main():
    exports = build_exports()
    RUNS.mkdir(parents=True, exist_ok=True)
    results = {"format": "sumo-r6-rival-screen/1", "seeds": f"{SEED0}-{SEED1}",
               "note": "exploratory, out-of-pool; NOT a gate verdict", "candidates": {}}
    for cand, path in exports.items():
        for panel, opp in (("camper", str(CAMPER)), ("hard", "house:hard")):
            label = f"{cand}__{panel}"
            t0 = time.time()
            print(f"[rival] {label} ...", flush=True)
            out = simulate(str(path / "submission.json"), opp, SEED0, SEED1,
                           str(RUNS / label), label)
            s = summarize(out["episodes"])
            s["run_path"] = out["run_path"]
            s["wall_s"] = out["wall_s"]
            results["candidates"][label] = s
            print(f"[rival] {label}: hp={s['hp']}/{s['hp_max']} pts={s['pts']} "
                  f"w={s['w']} l={s['l']} d={s['d']} falls={s['falls']} ({time.time()-t0:.0f}s)",
                  flush=True)
    (HERE / "results_rival_8_39.json").write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n")
    print("DONE", flush=True)


if __name__ == "__main__":
    main()