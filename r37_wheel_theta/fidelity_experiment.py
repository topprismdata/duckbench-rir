#!/usr/bin/env python3
"""Empirical fidelity curve for the bank_state restore path (Python->Python).

Capture one frozen-policy wheel episode, pick a quasi-steady tick near 25.5 deg,
restore via bank_state, replay the recorded actions, and print max|dqpos|/max|dqvel|
per tick. Tells us whether the probe's FID_TOL=1e-6 / 50-tick gate is achievable
(float-rounding-level agreement that grows chaotically) or whether a qualitative
state is missing (large delta at tick 1).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "duck-rl"
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))

import argparse
import numpy as np
import torch
import duck_rl
import train as T
import lab.learn as L
from duck_rl.env import columns, make_env, PUSH_OFF
from lab.duck import draw_episode

FROZEN_CKPT_SHA256 = "23a4c10448064c954c5b6c793ee522dba49f0fd36e1aac9912d0abff16dc411c"
POOL_SEED = 741
import hashlib


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--capture-mode", choices=["train", "deterministic"], default="deterministic",
                    help="train = reset() with train-mode DR (joint noise 0.03 on model); "
                         "deterministic = reset(ep=draws), the kit's Challenge reset (no noise, nominal props)")
    ap.add_argument("--bam", action="store_true",
                    help="after bank restore, also overwrite bam.ring / bam.head / bam.prev_torque / bam.targets "
                         "with the captured values (the kit's reset sets them to a uniform default)")
    ap.add_argument("--warmstart", action="store_true",
                    help="after bank restore, also overwrite qacc_warmstart with the captured value")
    ap.add_argument("--act", choices=["none", "forward", "direct"], default="none",
                    help="actuation restore (independent of --bam/--warmstart): forward = overwrite ctrl+dof_frictionloss then "
                         "mj_forward; direct = overwrite qfrc_actuator; none = leave as the kit's bank restore (ctrl=0)")
    args = ap.parse_args()

    init = KIT / "submissions/r17_w741/ckpt.pt"
    config = KIT / "configs/wheel/baseline.py"
    assert sha256_file(init) == FROZEN_CKPT_SHA256, "init ckpt mismatch"

    cfg_mod = T.load_config(config)
    challenge = T.config_challenge(cfg_mod, config)
    info = duck_rl.load_info(challenge)
    compiled = T.compile_program(challenge, T.resolve(cfg_mod.PROGRAM), HERE / "calibration" / "fid-compiled.json")
    env_cfg = T.env_config(cfg_mod, challenge, compiled)
    ex = columns(info)
    ia, isr = ex["rim_angle_deg"], ex["rim_speed"]
    actor = L.load_plain(init)
    DT = 0.02

    # ---- capture ----
    env = make_env(env_cfg, POOL_SEED * 100_000 + 0)
    if args.capture_mode == "deterministic":
        rng = np.random.default_rng(POOL_SEED)
        draws0 = draw_episode(rng, env.end_s, PUSH_OFF)
        draws0["seed"] = POOL_SEED * 100_000 + 0
        obs, _ = env.reset(ep=draws0)
        print("capture mode: deterministic (reset(ep=...), noise 0, nominal props)")
    else:
        obs, _ = env.reset()
        print(f"capture mode: train (reset(), joint noise {env.noise} on model)")
    o = obs[0] if isinstance(obs, tuple) else obs
    qpos_l, qvel_l, prev_a_l, lag_l, head_l, act_l = [], [], [], [], [], []
    ws_l, ring_l, bamhead_l, pt_l, tgt_l = [], [], [], [], []
    ctrl_l, fl_l, qfrc_l = [], [], []
    theta_l, rim_l = [], []
    draws = None
    was_moving = None
    for _ in range(300):
        with torch.no_grad():
            act = actor(torch.from_numpy(o.astype(np.float32))).numpy().astype(np.float32).reshape(14)
        qpos_l.append(env.duck.data.qpos.copy())
        qvel_l.append(env.duck.data.qvel.copy())
        prev_a_l.append(env.duck.prev_action.copy())
        lag_l.append(np.asarray(env.duck.lag_joint_vel, float).copy())
        head_l.append(np.asarray(env.duck.head_cmd, float).copy())
        act_l.append(act.copy())
        ws_l.append(env.duck.data.qacc_warmstart.copy())
        ring_l.append(np.asarray(env.duck.bam.ring, float).copy())
        bamhead_l.append(int(env.duck.bam.head))
        pt_l.append(np.asarray(env.duck.bam.prev_torque, float).copy())
        tgt_l.append(np.asarray(env.duck.bam.targets, float).copy())
        ctrl_l.append(env.duck.data.ctrl.copy())
        fl_l.append(env.duck.model.dof_frictionloss.copy())
        qfrc_l.append(env.duck.data.qfrc_actuator.copy())
        if draws is None:
            draws = {k: v for k, v in env.ep.items() if k != "pushes"}
            draws["seed"] = POOL_SEED * 100_000 + 0
            was_moving = bool(getattr(env.ctrl, "was_moving", False))
        o, _r, st, term, tout = env.step(act)
        o = o[0] if isinstance(o, tuple) else o
        theta_l.append(float(st[ia]))
        rim_l.append(float(st[isr]))
        if term or tout:
            break
    n = len(act_l)
    print(f"capture: {n} ticks, t_end {n * DT:.2f} s, theta max {max(theta_l):.2f} deg")

    # pick the first tick whose theta (state AFTER action[t], i.e. state at tick t+1) enters [25.0, 26.5]
    tick = None
    for t in range(n - 1):
        if 25.0 <= theta_l[t] <= 26.5:
            tick = t + 1  # the state whose angle is theta_l[t] is qpos_l[tick] = state after action[t]... 
            break
    if tick is None:
        print("no tick in band; using mid-episode tick")
        tick = n // 2
    # state at `tick` is qpos_l[tick] (recorded BEFORE action[tick]); its angle is theta_l[tick-1]
    print(f"selected tick {tick}, theta(state) ~ {theta_l[tick-1]:.2f} deg, rim {rim_l[tick-1]:.3f}")

    # ---- restore + replay ----
    env2 = make_env(env_cfg, POOL_SEED * 100_000 + 0)
    bank = dict(qpos=np.asarray(qpos_l[tick]), qvel=np.asarray(qvel_l[tick]),
                prev_action=np.asarray(prev_a_l[tick]), lag_joint_vel=np.asarray(lag_l[tick]),
                head_ema=np.asarray(head_l[tick]), tick=tick, draws=draws, was_moving=was_moving)
    if args.bam or args.warmstart:
        bank["hidden"] = {}
        if args.bam:
            bank["hidden"].update(ring=np.asarray(ring_l[tick]), head=bamhead_l[tick],
                                  prev_torque=np.asarray(pt_l[tick]), targets=np.asarray(tgt_l[tick]))
        if args.warmstart:
            bank["hidden"]["qacc_warmstart"] = np.asarray(ws_l[tick])
    if args.act != "none":
        bank["act"] = dict(ctrl=np.asarray(ctrl_l[tick]), frictionloss=np.asarray(fl_l[tick]),
                           qfrc_actuator=np.asarray(qfrc_l[tick]))
    obs, _ = env2.reset(bank_state=bank)
    o = obs[0] if isinstance(obs, tuple) else obs
    d2 = env2.duck.data
    m2 = env2.duck.model
    if args.bam:
        env2.duck.bam.ring[:] = bank["hidden"]["ring"]
        env2.duck.bam.head = int(bank["hidden"]["head"])
        env2.duck.bam.prev_torque[:] = bank["hidden"]["prev_torque"]
        env2.duck.bam.targets[:] = bank["hidden"]["targets"]
        print("bam state overwritten: ring/head/prev_torque/targets")
    if args.warmstart:
        d2.qacc_warmstart[:] = bank["hidden"]["qacc_warmstart"]
        print("qacc_warmstart overwritten")
    if args.act != "none":
        a = bank["act"]
        d2.ctrl[:] = a["ctrl"]
        m2.dof_frictionloss[:] = a["frictionloss"]
        if args.act == "forward":
            import mujoco
            mujoco.mj_forward(m2, d2)
        else:
            d2.qfrc_actuator[:] = a["qfrc_actuator"]
        print(f"actuation overwritten: ctrl, dof_frictionloss; recon={args.act}")
    # sanity: restored state vs recorded
    dq0 = float(np.max(np.abs(env2.duck.data.qpos - np.asarray(qpos_l[tick]))))
    dv0 = float(np.max(np.abs(env2.duck.data.qvel - np.asarray(qvel_l[tick]))))
    print(f"restore check: max|dqpos| {dq0:.3e}, max|dqvel| {dv0:.3e}")
    rows = []
    for j in range(80):
        t = tick + j
        if t >= n:
            break
        dq = float(np.max(np.abs(env2.duck.data.qpos - np.asarray(qpos_l[t]))))
        dv = float(np.max(np.abs(env2.duck.data.qvel - np.asarray(qvel_l[t]))))
        rows.append((j, dq, dv))
        if j < 12 or j % 10 == 0:
            print(f"  +{j:3d} tick(s): max|dqpos| {dq:.3e}  max|dqvel| {dv:.3e}")
        o, _r, st, term, tout = env2.step(act_l[t])
        o = o[0] if isinstance(o, tuple) else o
        if term or tout:
            print(f"  replay ended at +{j} ticks (term={term}, trunc={tout})")
            break
    if rows:
        print(f"summary: first-tick dq {rows[0][1]:.3e}, max-over-replay dq {max(r[1] for r in rows):.3e}")


if __name__ == "__main__":
    main()
