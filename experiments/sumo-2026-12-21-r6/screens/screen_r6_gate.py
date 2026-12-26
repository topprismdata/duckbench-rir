#!/usr/bin/env python3
"""R6 push-gate semantics screen (2026-12-21). Zero training, single-variable surgery on ba60.

CORRECTION (K109): rival_bearing/rival_dist do NOT exist in the official sumo CLI (0 hits in
duckbench dist/main.js; compiler rejects them). The notebook L2 lever as written is dead.
Official opponent sensing = target_* (head cam: noise, FOV, LOS) + touching/touch_bearing.

Diagnosis stands (K76): ba60's outward gate `od > cd + 0.03` is dead vs a centre-camper
(od~0 < cd => no push edge => orbit => timeout loss). Fix = gate semantics, not new sensors:

Variants (single-variable ladder over ba60; ox/oy/ob/od untouched):
  gate_touch : outward += (touching and cd > 0.05)        [physics-clean: contact => drive-through]
  gate_center: outward += (od < 0.08 and cd > 0.1)        [rival est. at centre => convert]
  gate_both  : both clauses
  gate_both_crouch : gate_both + endgame anchor @ t>=14 (L1 combo)
Panels: camper + house-hard, seeds 8-39. EXPLORATORY: not a gate verdict.
Reference (8-39): base_ba60 camper 0.4609 hard 0.4688; end_crouch14 0.6328/0.5391.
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

BASE_OUTWARD = "od > cd + 0.03"
GATES = {
    "gate_touch": f"{BASE_OUTWARD} or (touching and cd > 0.05)",
    "gate_center": f"{BASE_OUTWARD} or (od < 0.08 and cd > 0.1)",
    "gate_both": f"{BASE_OUTWARD} or (touching and cd > 0.05) or (od < 0.08 and cd > 0.1)",
    "gate_both_crouch": None,  # gate_both + anchor surgery
}


def build_exports():
    EXPORTS.mkdir(parents=True, exist_ok=True)
    base_prog = json.loads((BA60 / "program.json").read_text())
    out = {}
    for cand, gate in GATES.items():
        dst = EXPORTS / cand
        if dst.exists():
            out[cand] = dst
            continue
        shutil.copytree(BA60, dst)
        prog = json.loads(json.dumps(base_prog))
        sub = json.loads((BA60 / "submission.json").read_text())
        if gate is not None:
            prog["let"]["outward"] = gate
        else:  # gate_both_crouch
            prog["let"]["outward"] = GATES["gate_both"]
            for node in ("home", "face"):
                until = prog["nodes"][node]["until"]
                assert until[0].get("if") == "fallen", f"{node} until[0] is not the fallen edge"
                until.insert(1, anchor_edge(14.0))
            prog["nodes"]["anchor"] = json.loads(json.dumps(ANCHOR_NODE))
            sub["moves"].append({"nodes": ["anchor"], "move": CROUCH["move"], "pin": CROUCH["pin"],
                                 "host": "raw", "command": {"anchor": {}}})
        (dst / "program.json").write_text(json.dumps(prog, indent=1, ensure_ascii=False))
        (dst / "submission.json").write_text(json.dumps(sub, indent=1, ensure_ascii=False))
        out[cand] = dst
    return out


def main():
    exports = build_exports()
    RUNS.mkdir(parents=True, exist_ok=True)
    results = {"format": "sumo-r6-gate-screen/1", "seeds": f"{SEED0}-{SEED1}",
               "note": "exploratory, out-of-pool; NOT a gate verdict. rival_* unavailable in official CLI (K109)",
               "candidates": {}}
    for cand, path in exports.items():
        for panel, opp in (("camper", str(CAMPER)), ("hard", "house:hard")):
            label = f"{cand}__{panel}"
            t0 = time.time()
            print(f"[gate] {label} ...", flush=True)
            out = simulate(str(path / "submission.json"), opp, SEED0, SEED1,
                           str(RUNS / label), label)
            s = summarize(out["episodes"])
            s["run_path"] = out["run_path"]
            s["wall_s"] = out["wall_s"]
            results["candidates"][label] = s
            print(f"[gate] {label}: hp={s['hp']}/{s['hp_max']} pts={s['pts']} "
                  f"w={s['w']} l={s['l']} d={s['d']} falls={s['falls']} ({time.time()-t0:.0f}s)",
                  flush=True)
    (HERE / "results_gate_8_39.json").write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n")
    print("DONE", flush=True)


if __name__ == "__main__":
    main()