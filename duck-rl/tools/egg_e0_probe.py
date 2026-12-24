#!/usr/bin/env python3
"""Egg Run E0-3 effective-input probe (zero training): what speed the policy actually observes.

Training path (DuelEnv, learner = EXTERNAL policy from the frozen feed038 weights, opponent house:hard):
  for each arm program (fixed vx 0.30 / 0.38 / 0.45 and dyn) and seed, run <=1 episode; record obs[48] (vx), obs[50] (wz)
  and the program command at every learner tick; compare to the design vx (fixed) or clamp(0.60 - 0.5*egg_off, 0.28, 0.60)
  using the judge's egg_off at each tick.

Evaluation path: reads saved TS trajectories via tools/egg_e1_metrics.py's replay; the caller (run_e0.sh) invokes
egg_e1_metrics.py on the E0 TS runs and checks that the replayed effective_vx equals the design value.

Output JSON: {arms:{name:{seeds:[{seed,slot,n_ticks,effective_vx:{min,max,mean,p50,distinct},design_vx,max_abs_err,
within_tol,...}]}}}
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import train  # noqa: E402
from duck_rl.duel_env import DuelEnv  # noqa: E402
from duckref.mlp import DuckMlp  # noqa: E402

ARMS = {
    "vx030": ("0.30", 0.30),
    "vx038": ("0.38", 0.38),
    "vx045": ("0.45", 0.45),
    "dyn": ("clamp(0.60 - 0.5 * egg_off, 0.28, 0.60)", None),
}


def design_value(name: str, egg_off: float) -> float:
    if name == "dyn":
        return min(max(0.60 - 0.5 * egg_off, 0.28), 0.60)
    return ARMS[name][1]


def run_probe(arm: str, seeds: list[int], slots: tuple[int, ...], tol: float = 1e-6) -> dict:
    base = HERE.parent / "experiments" / "egg-run-e0-e2-2026-12-24"
    arm_dir = base / "arms" / arm
    if not arm_dir.exists():
        arm_dir = base / "E0" / f"probe-{arm}"
    cfg_mod = train.load_config(HERE / "configs" / "egg-run" / "baseline.py")
    cfg_mod.PROGRAM = str(arm_dir / "program.json")
    cfg_mod.RAW_COMMAND = {"go": {"vx": 0.45, "wz": 0.0, "vy": 0.0}}
    cfg_mod.OPPONENT = ["house:hard"]
    cfg_mod.EVAL_OPPONENTS = ["house:easy", "house:medium", "house:hard"]
    cfg = train.duel_config(cfg_mod, "egg-run")
    cfg["duel"]["opponents"] = [o for o in cfg["duel"]["opponents"] if o["ref"] == "house:hard"]
    env = DuelEnv(cfg, seeds[0] if seeds else 200)
    mlp = DuckMlp(str(arm_dir / "policy.mlp.json"))
    ex = env.ex
    out_seeds = []
    for seed in seeds:
        for slot_req in slots:
            env.rng = np.random.default_rng(seed)
            env.swap = 1.0 if slot_req == 1 else 0.0
            env.cur = -1
            # force the house:hard opponent (single-opponent list after filtering picks by cumulative offset)
            obs, priv = env.reset()
            ticks = []
            vx_list, wz_list = [], []
            while True:
                out = env.step(mlp(obs[None])[0].astype(np.float32))
                obs, priv, st, term, tout = out[0], out[1], out[2], out[3], out[4]
                vx = float(obs[48]); wz = float(obs[50])
                k = int(env.k)
                slot_a = env.world.slot_of[0]
                node = env.world.programs[slot_a].node_name
                egg = float(env.world.judge.egg_sense[slot_a][2])
                # program tick every 5 rows: obs[48] at row k is the feed computed at row k if k % 5 == 0; between
                # program ticks the feed persists (v2 feed only evaluated at program ticks). Only the go node ticks
                # carry the contract's speed (init is a 0.1 s stand with command 0).
                if node == "go" and k % 5 == 0:
                    vx_list.append(vx); wz_list.append(wz)
                    ticks.append((vx, wz, egg, float(env.world.programs[slot_a].command[0])))
                if term or tout:
                    break
            arr = np.array(vx_list)
            des = np.array([design_value(arm, t[2]) for t in ticks])
            err = np.abs(arr - des)
            out_seeds.append({
                "seed": seed, "slot": int(slot_req), "n_ticks": int(len(arr)),
                "end_reason": env.end_reason, "match_reason": env.row.reason,
                "effective_vx": {"min": float(arr.min()), "max": float(arr.max()), "mean": float(arr.mean()),
                                 "p50": float(np.percentile(arr, 50)),
                                 "distinct": sorted(set(round(float(v), 6) for v in arr))[:12]},
                "wz_mean": float(np.mean(wz_list)),
                "design_vx": ("dyn" if arm == "dyn" else ARMS[arm][1]),
                "max_abs_err": float(err.max()),
                "within_tol": bool(err.max() <= tol),
                "first_go_cmd": float(ticks[0][3]) if ticks else None,
            })
    return {"arm": arm, "rows": out_seeds}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--arms", default="vx030,vx038,vx045,dyn")
    ap.add_argument("--seeds", default="200,201,202,203")
    ap.add_argument("--slots", default="0,1")
    args = ap.parse_args()
    seeds = [int(x) for x in args.seeds.split(",")]
    slots = tuple(int(x) for x in args.slots.split(","))
    out = {"arms": {}}
    ok = True
    for arm in args.arms.split(","):
        r = run_probe(arm, seeds, slots)
        out["arms"][arm] = r
        for row in r["rows"]:
            if not row["within_tol"]:
                ok = False
        print(f"{arm}: {len(r['rows'])} runs; "
              f"max_err={max(x['max_abs_err'] for x in r['rows']):.3g}; "
              f"vx_mean={np.mean([x['effective_vx']['mean'] for x in r['rows']]):.4f}; "
              f"within_tol={all(x['within_tol'] for x in r['rows'])}")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
