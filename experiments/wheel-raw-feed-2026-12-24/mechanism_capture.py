"""W-RF mechanism read: Python-env replay of a submission's policy on seeds 320-351 (S2),
same capture method as experiments/wheel-gait-2026-12-23/capture_gait.py (step 1).

Checks whether the candidate reaches the pre-registered mechanism prediction:
steady rim_angle_deg (2 s -> finish) >= 28 deg and rim_speed >= 0.78 m/s.
Usage: .venv/bin/python ../experiments/wheel-raw-feed-2026-12-24/mechanism_capture.py \
         --sub submissions/wheel-rf1 --seeds 320-351 --out ../experiments/wheel-raw-feed-2026-12-24/mechanism-cand.json
"""
import argparse
import json
import os
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / "duck-rl"
if not KIT.exists():
    KIT = Path("/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/duck-rl")
os.chdir(KIT)
sys.path.insert(0, str(KIT))
import numpy as np
import duck_rl
import train as T
from duck_rl.env import make_env, columns
from duck_rl.duel import load_runner


def parse_seeds(s):
    out = []
    for part in str(s).split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sub", required=True, help="submission dir with policy.mlp.json")
    ap.add_argument("--config", default="configs/wheel/wheel_raw_feed.py")
    ap.add_argument("--seeds", default="320-351")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    cfg_path = KIT / a.config
    cfg_mod = T.load_config(cfg_path)
    ch = T.config_challenge(cfg_mod, cfg_path)
    out_dir = Path("/tmp/wheel_rf_mech"); out_dir.mkdir(exist_ok=True)
    compiled = T.compile_program(ch, T.resolve(cfg_mod.PROGRAM), out_dir / "compiled.json")
    env_cfg = T.env_config(cfg_mod, ch, compiled)
    env_cfg["end_on_finish"] = True
    runner = load_runner((KIT / a.sub / "policy.mlp.json").resolve())
    probe = make_env(env_cfg, 0); cols = columns(probe.info); theta_i = cols["rim_angle_deg"]; rim_i = cols["rim_speed"]
    fin_i = cols["finished"]
    del probe
    res = {}
    for s in parse_seeds(a.seeds):
        env = make_env(env_cfg, s); obs, _ = env.reset(); act = np.zeros(14, np.float32)
        ths, rims, ts = [], [], []
        finished = False
        while True:
            runner.run(obs, act)
            obs, _, st, term, trunc = env.step(act.copy())
            ts.append(env.k * 0.02); ths.append(float(st[theta_i])); rims.append(float(st[rim_i]))
            if float(st[fin_i]) > 0:
                finished = True
            if term or trunc:
                break
        ts = np.array(ts); ths = np.array(ths); rims = np.array(rims)
        # finish = the Challenge bar (1 full turn) was met; a fall/early term is NOT a finish
        fin_t = float(ts[-1]) if finished else 15.0
        if finished:
            mask = (ts >= 2.0) & (ts <= fin_t)
        else:
            mask = (ts >= 2.0)
        res[s] = dict(finish_t=fin_t, finished=finished,
                      steady_theta=float(ths[mask].mean()) if mask.any() else None,
                      steady_theta_std=float(ths[mask].std()) if mask.any() else None,
                      steady_rim=float(rims[mask].mean()) if mask.any() else None,
                      theta_max=float(ths.max()), rim_max=float(rims.max()))
    vals = [v for v in res.values() if v["finished"] and v["steady_theta"] is not None]
    summary = dict(seeds=len(res), finished=len(vals),
                   finish_mean=float(np.mean([res[k]["finish_t"] for k in res])),
                   steady_theta_mean=float(np.mean([v["steady_theta"] for v in vals])) if vals else None,
                   steady_rim_mean=float(np.mean([v["steady_rim"] for v in vals])) if vals else None,
                   steady_theta_range=[float(min(v["steady_theta"] for v in vals)), float(max(v["steady_theta"] for v in vals))] if vals else None)
    Path(a.out).write_text(json.dumps(dict(summary=summary, per_seed=res), indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
