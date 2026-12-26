#!/usr/bin/env python3
"""Wheel P1 mechanism replay (PREREG s3, separate adjudication from the score gate).

Replays the ASSEMBLED P1 program (run=champion move, drive+push=candidate policy) from the
spawn in the kit's Python env program mode — the same physics as TS — and computes, per seed:

  - push-window mean rim speed  (t >= 1.7 s -> finish)   [champion Py-env reference: 0.646]
  - rim slope at finish         (linear fit over the last 1.5 s before finish) [champion: +0.006]
  - steady theta (t in [2, finish])                      [champion: 23.18 deg]

Gate seeds (1360-1487) subset: every 4th seed (32 seeds) — zero training, local replay only.
Usage: .venv/bin/python mechanism_replay.py <candidate-submission-dir> [out.json]
"""
import json, os, sys
from pathlib import Path

KIT = Path("/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/duck-rl")
os.chdir(KIT); sys.path.insert(0, str(KIT))
import numpy as np
import duck_rl, train as T
from duck_rl.env import columns, make_env
from duck_rl.duel import load_runner

CAND = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent / "mechanism-replay.json"
SEEDS = list(range(1360, 1487, 4))  # 32 of the 128 gate seeds

cfg_path = KIT / "configs/wheel/p1_push.py"
cfg_mod = T.load_config(cfg_path)
challenge = T.config_challenge(cfg_mod, cfg_path)
out_dir = Path(KIT / "home" / "wheel_p1_replay"); out_dir.mkdir(parents=True, exist_ok=True)
compiled = T.compile_program(challenge, T.resolve(cfg_mod.PROGRAM), out_dir / "compiled.json")
env_cfg = T.env_config(cfg_mod, challenge, compiled)
# replay the assembled program from the spawn (not the handoff start): the run node is
# driven by its program node move via base_moves; drive+push by the candidate policy.
env_cfg = dict(env_cfg)
env_cfg["program"] = compiled
env_cfg["program_nodes"] = ["drive", "push"]
env_cfg.pop("schedule", None)
env_cfg.pop("bank", None); env_cfg.pop("handoff_share", None)
env_cfg["start"] = "spawn"
env_cfg["base_moves"] = [{"nodes": ["run"],
                          "move": str(KIT / "submissions/r37_wheel_chain_champ/policy.mlp.json"),
                          "pin": "mv_d1c7ce1fb098"}]

REF = dict(push_mean=0.646, finish_slope=0.006, theta_steady=23.18)  # P0 ours-phase-metrics (Py env, seeds 8-39)

cand_runner = load_runner((CAND / "policy.mlp.json").resolve())
probe = make_env(env_cfg, 0); cols = columns(probe.info)
theta_i, rim_i = cols["rim_angle_deg"], cols["rim_speed"]
del probe

rows = []
for s in SEEDS:
    env = make_env(env_cfg, s)
    obs, _ = env.reset()
    act = np.zeros(14, np.float32)
    t, rim, theta = [], [], []
    finished, fin_t = False, None
    while True:
        cand_runner.run(obs, act)
        obs, _, st, term, trunc = env.step(act.copy())
        t.append((env.k + 1) * 0.02)
        rim.append(float(st[rim_i])); theta.append(float(st[theta_i]))
        if st[cols["finished"]] > 0 and not finished:
            finished, fin_t = True, t[-1]
        if term or trunc:
            break
    t = np.array(t); rim = np.array(rim); theta = np.array(theta)
    fin = fin_t if fin_t else t[-1]
    mp = (t >= 1.7) & (t < fin)
    mf = (t >= max(0.0, fin - 1.5)) & (t < fin)
    push_mean = float(rim[mp].mean()) if mp.sum() else None
    slope = float(np.polyfit(t[mf], rim[mf], 1)[0]) if mf.sum() >= 10 else None
    steady = float(np.mean(theta[(t >= 2.0) & (t < fin)])) if fin > 2.5 else None
    rows.append(dict(seed=s, finish_t=round(float(fin), 3), finished=finished,
                     push_mean=round(push_mean, 3) if push_mean is not None else None,
                     finish_slope=round(slope, 4) if slope is not None else None,
                     theta_steady=round(steady, 2) if steady is not None else None))
    print(f"seed {s}: fin {rows[-1]['finish_t']} push {rows[-1]['push_mean']} slope {rows[-1]['finish_slope']} theta {rows[-1]['theta_steady']}", flush=True)

def agg(k):
    v = [r[k] for r in rows if r[k] is not None]
    return round(float(np.mean(v)), 4) if v else None

summary = dict(n=len(rows), seeds=SEEDS,
               push_mean=agg("push_mean"), finish_slope=agg("finish_slope"), theta_steady=agg("theta_steady"),
               finish_mean=agg("finish_t"), ref_champion_pyenv=REF,
               mechanism_pass=(agg("push_mean") or 0) > REF["push_mean"] and (agg("finish_slope") or 0) > 0)
OUT.write_text(json.dumps(dict(summary=summary, per_seed=rows), indent=1))
print("SUMMARY:", json.dumps(summary))
