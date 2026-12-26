#!/usr/bin/env python3
"""R6 camduck_est confirmation screen (2026-12-21). Second fresh pool 332-363.

Context (K110): after fixing the summarize() side bug (winner 'a' is always the submission),
camduck_est showed camper +0.117 (CI [-0.016, 0.25], P=0.949) / hard -0.039 on fresh pool
300-331; gate_touch showed hard +0.070 on 8-39 (biased pool). Both single-panel. This screen
re-tests on a second untouched pool to check reproducibility, same paired-bootstrap protocol.

Candidates: base_ba60 (paired reference), camduck_est, gate_touch, camduck_touch (combo).
Correct scoring: winner == "a" = own win (K110 contract).
"""
import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from screen_r6_anchor import BA60, EXPORTS, RUNS, simulate, summarize, CAMPER  # noqa: E402
from screen_r6_promote import hp_of, paired_bootstrap  # noqa: E402
from screen_r6_camduck import OX_CAMDUCK, OY_CAMDUCK  # noqa: E402

SEED0, SEED1 = 332, 363  # fresh pool (K110 §5.1)
CANDS = ("base_ba60", "camduck_est", "gate_touch", "camduck_touch")
PANELS = (("camper", str(CAMPER)), ("hard", "house:hard"))
BASE_OUTWARD = "od > cd + 0.03"
GATE_TOUCH = f"{BASE_OUTWARD} or (touching and cd > 0.05)"


def build_export(name):
    dst = EXPORTS / name
    if dst.exists():
        return dst
    shutil.copytree(BA60, dst)
    if name == "base_ba60":
        return dst
    prog = json.loads((BA60 / "program.json").read_text())
    if name in ("camduck_est", "camduck_touch"):
        prog["let"]["ox"] = OX_CAMDUCK
        prog["let"]["oy"] = OY_CAMDUCK
    if name in ("gate_touch", "camduck_touch"):
        prog["let"]["outward"] = GATE_TOUCH
    (dst / "program.json").write_text(json.dumps(prog, indent=1, ensure_ascii=False))
    return dst


def main():
    RUNS.mkdir(parents=True, exist_ok=True)
    results = {"format": "sumo-r6-camduck-confirm/1", "seeds": f"{SEED0}-{SEED1}",
               "note": "second fresh pool; K110 corrected scoring; exploratory",
               "candidates": {}, "paired": {}}
    eps_store = {}
    for cand in CANDS:
        path = build_export(cand)
        for panel, opp in PANELS:
            label = f"{cand}__{panel}"
            t0 = time.time()
            print(f"[confirm] {label} ...", flush=True)
            out = simulate(str(path / "submission.json"), opp, SEED0, SEED1,
                           str(RUNS / label), label)
            eps_store[label] = out["episodes"]
            s = summarize(out["episodes"])
            s["run_path"] = out["run_path"]
            s["wall_s"] = out["wall_s"]
            results["candidates"][label] = s
            print(f"[confirm] {label}: pts={s['pts']} w={s['w']} l={s['l']} d={s['d']} "
                  f"falls={s['falls']} ({time.time()-t0:.0f}s)", flush=True)
    for panel, _ in PANELS:
        for cand in CANDS[1:]:
            key = f"{cand}__{panel}"
            results["paired"][key] = paired_bootstrap(eps_store[key], eps_store[f"base_ba60__{panel}"])
            p = results["paired"][key]
            print(f"[confirm] paired {key}: d={p['point_pts_delta']:+.4f} "
                  f"CI{p['ci95']} P(>0)={p['p_delta_gt_0']}", flush=True)
    (HERE / "results_camduck_confirm_332_363.json").write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n")
    print("DONE", flush=True)


if __name__ == "__main__":
    main()