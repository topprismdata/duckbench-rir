#!/usr/bin/env python3
"""R6 cam_duck sensing screen (L2', 2026-12-21). Single-variable surgery on ba60, FRESH pool.

Mechanism (K109 §5): ba60's rival estimate ox/oy comes from target_* (±3% dist noise, ±0.03 rad
bearing noise, 2 m range, ±40° cone) + last() hold. The outward gate margin is 0.03 m — the
SAME order as the estimate noise at contact range (~0.5 m: ±1.5 cm), so gate decisions are
noise-dominated. Official stack offers cam_duck_dist/bearing (head-cam raycast, trunk-to-trunk,
NO documented noise, 3 m) and cam_duck_seen.

Variants (ladder; everything else untouched, incl. outward/home/face/push logic):
  base_ba60        : reference
  camduck_est      : ox/oy from cam_duck_dist/bearing (hold on cam_duck_seen); felt/fresh STAY
                     on target_* (single variable: estimate source only)
  camduck_full     : camduck_est + felt/fresh switch to cam_duck_seen (consistency step)

Panels: camper + house-hard. Pool: 300-331 FRESH (untouched; K109 §6 next-pool register).
Paired bootstrap vs base, seed-level, 10k. EXPLORATORY: submission only if fresh-pool positive
on BOTH panels with P(>0) >= 0.9 (K109 §1 discipline).
"""
import json
import random
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from screen_r6_anchor import BA60, EXPORTS, RUNS, simulate, summarize, CAMPER  # noqa: E402
from screen_r6_promote import hp_of, paired_bootstrap  # noqa: E402

SEED0, SEED1 = 300, 331  # fresh pool (K109 §6)
CANDS = ("base_ba60", "camduck_est", "camduck_full")
PANELS = (("camper", str(CAMPER)), ("hard", "house:hard"))

OX_CAMDUCK = ("choose(felt, last(wx + 0.12 * cos(heading + touch_bearing), touching), "
              "last(wx + cam_duck_dist * cos(heading + cam_duck_bearing), cam_duck_seen))")
OY_CAMDUCK = ("choose(felt, last(wy + 0.12 * sin(heading + touch_bearing), touching), "
              "last(wy + cam_duck_dist * sin(heading + cam_duck_bearing), cam_duck_seen))")


def build_export(name):
    dst = EXPORTS / name
    if dst.exists():
        return dst
    shutil.copytree(BA60, dst)
    if name == "base_ba60":
        return dst
    prog = json.loads((BA60 / "program.json").read_text())
    prog["let"]["ox"] = OX_CAMDUCK
    prog["let"]["oy"] = OY_CAMDUCK
    if name == "camduck_full":
        prog["let"]["felt"] = "since(touching) < since(cam_duck_seen)"
        prog["let"]["fresh"] = "min(since(touching), since(cam_duck_seen))"
    (dst / "program.json").write_text(json.dumps(prog, indent=1, ensure_ascii=False))
    return dst


def main():
    RUNS.mkdir(parents=True, exist_ok=True)
    results = {"format": "sumo-r6-camduck/1", "seeds": f"{SEED0}-{SEED1}",
               "note": "fresh pool; L2' sensing surgery; exploratory, not a gate verdict",
               "candidates": {}, "paired": {}}
    eps_store = {}
    for cand in CANDS:
        path = build_export(cand)
        for panel, opp in PANELS:
            label = f"{cand}__{panel}"
            t0 = time.time()
            print(f"[camduck] {label} ...", flush=True)
            out = simulate(str(path / "submission.json"), opp, SEED0, SEED1,
                           str(RUNS / label), label)
            eps_store[label] = out["episodes"]
            s = summarize(out["episodes"])
            s["run_path"] = out["run_path"]
            s["wall_s"] = out["wall_s"]
            results["candidates"][label] = s
            print(f"[camduck] {label}: hp={s['hp']}/{s['hp_max']} pts={s['pts']} "
                  f"w={s['w']} l={s['l']} d={s['d']} falls={s['falls']} ({time.time()-t0:.0f}s)",
                  flush=True)
    for panel, _ in PANELS:
        for cand in CANDS[1:]:
            key = f"{cand}__{panel}"
            results["paired"][key] = paired_bootstrap(eps_store[key], eps_store[f"base_ba60__{panel}"])
            p = results["paired"][key]
            print(f"[camduck] paired {key}: d={p['point_pts_delta']:+.4f} "
                  f"CI{p['ci95']} P(>0)={p['p_delta_gt_0']}", flush=True)
    (HERE / "results_camduck_300_331.json").write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n")
    print("DONE", flush=True)


if __name__ == "__main__":
    main()