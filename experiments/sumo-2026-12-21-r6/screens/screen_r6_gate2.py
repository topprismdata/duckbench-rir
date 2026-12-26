#!/usr/bin/env python3
"""R6 gate screen round 2: gate_center + anchor combo, threshold sensitivity.

Round-1 findings (8-39, pts): gate_center 0.5078/0.5469 > base 0.4609/0.4688;
gate_both_crouch 0.5938/0.5078 < end_crouch14 0.6328/0.5391 => the touching clause poisons
the anchor combo. Round 2 isolates: gate_center alone + anchor, and the od threshold.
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
SPECS = {
    # (gate expr or None for base, anchor?)
    "gate_center_crouch": (f"{BASE_OUTWARD} or (od < 0.08 and cd > 0.1)", True),
    "gate_center_wide": (f"{BASE_OUTWARD} or (od < 0.12 and cd > 0.1)", False),
    "gate_center_wide_crouch": (f"{BASE_OUTWARD} or (od < 0.12 and cd > 0.1)", True),
}


def build_exports():
    EXPORTS.mkdir(parents=True, exist_ok=True)
    base_prog = json.loads((BA60 / "program.json").read_text())
    out = {}
    for cand, (gate, anchor) in SPECS.items():
        dst = EXPORTS / cand
        if dst.exists():
            out[cand] = dst
            continue
        shutil.copytree(BA60, dst)
        prog = json.loads(json.dumps(base_prog))
        sub = json.loads((BA60 / "submission.json").read_text())
        prog["let"]["outward"] = gate
        if anchor:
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
    results = {"format": "sumo-r6-gate-screen/2", "seeds": f"{SEED0}-{SEED1}",
               "note": "exploratory, out-of-pool; NOT a gate verdict", "candidates": {}}
    for cand, path in exports.items():
        for panel, opp in (("camper", str(CAMPER)), ("hard", "house:hard")):
            label = f"{cand}__{panel}"
            t0 = time.time()
            print(f"[gate2] {label} ...", flush=True)
            out = simulate(str(path / "submission.json"), opp, SEED0, SEED1,
                           str(RUNS / label), label)
            s = summarize(out["episodes"])
            s["run_path"] = out["run_path"]
            s["wall_s"] = out["wall_s"]
            results["candidates"][label] = s
            print(f"[gate2] {label}: hp={s['hp']}/{s['hp_max']} pts={s['pts']} "
                  f"w={s['w']} l={s['l']} d={s['d']} falls={s['falls']} ({time.time()-t0:.0f}s)",
                  flush=True)
    (HERE / "results_gate2_8_39.json").write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n")
    print("DONE", flush=True)


if __name__ == "__main__":
    main()