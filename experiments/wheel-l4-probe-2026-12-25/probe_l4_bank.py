#!/usr/bin/env python3
"""L4 prerequisite probe (zero-training): does the CURRENT champion policy (5.08 s, r37_wheel_chain_champ,
mv_d1c7ce1fb098) have any θ >= 26° quasi-steady state reachable from its own real trajectories — i.e. a
candidate 'high-angle bank' state whose zero-training free-run either holds the band or falls back?

Method == r37_wheel_theta/probe_high_angle.py, two changes:
  - policy = current champion weights (policy.mlp.json via load_runner), not the frozen r17 ckpt
  - capture uses the champion trajectory capture (duck-rl/home/wheel_gait/capture-champ.npz, seeds 8-39)
    is NOT enough (no qpos/qvel); so we re-capture QA/qvel/ctrl/bam fields with the same policy here.

Stages:
 1. capture N episodes (seeds 8-39 + extra seeds 1000-1063, pool fresh relative to the decision pools) recording
    full sim state per tick (qpos/qvel/prev_action/lag/head/ctrl/frictionloss/warmstart/bam 4-tuple/draws/tick).
 2. select per band (26.0,26.5,27.0,28.0,29.0,30.5) the quasi-steady candidate: θ in band±0.75, |rim - v_eq(θ)| minimal.
 3. fidelity gate: restore via bank_state, replay recorded actions, max|Δqpos|, max|Δqvel| <= 1e-6 (bit-exact).
 4. arm: restore + free policy run ARM_TICKS (500 = 10 s at 0.02 s/tick): HELD (θ stays >= band-0.75 for the
    full arm) / FELL_BACK (crosses band-0.75) / TIPPED / FINISHED.
Decision (L4 reopening clause: 'a bank at θ>=26° steady-state zero-training evidence'):
  PASS iff any band >= 26.0 has fidelity PASS and arm == HELD (or every band FELL_BACK => L4 stays closed:
  no zero-training bank state at θ>=26° exists).
"""
from __future__ import annotations
import argparse, hashlib, json, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KIT = ROOT / "duck-rl"
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))
import numpy as np
import torch
import duck_rl
import train as T
from duck_rl.env import columns, make_env
from duck_rl.duel import load_runner

DT = 0.02
FID_TOL = 1e-6
FID_MIN_TICKS = 50
BAND_WINDOW_DEG = 0.75
CAPTURE_SEEDS = list(range(8, 40)) + list(range(1000, 1064))  # 96 fresh-pool + decision pool


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bands", default="26.0,26.5,27.0,28.0,29.0,30.5")
    ap.add_argument("--arm-ticks", type=int, default=500)
    ap.add_argument("--episodes", type=int, default=48, help="capture episodes from CAPTURE_SEEDS[:episodes]")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    out_path = Path(a.out) if a.out else HERE / f"probe-l4-bank-{time.strftime('%Y%m%d-%H%M%S')}.json"

    cfg_path = KIT / "configs/wheel/baseline.py"
    cfg_mod = T.load_config(cfg_path)
    challenge = T.config_challenge(cfg_mod, cfg_path)
    info = duck_rl.load_info(challenge)
    compiled = T.compile_program(challenge, T.resolve(cfg_mod.PROGRAM), HERE / "probe-compiled.json")
    env_cfg = T.env_config(cfg_mod, challenge, compiled)
    env_cfg["end_on_finish"] = True
    ex = columns(info)
    ia, isr = ex["rim_angle_deg"], ex["rim_speed"]
    fin_i = ex["finished"]
    R_, MGR_, FRIC_, DAMP_ = cfg_mod.R, cfg_mod.MGR, cfg_mod.FRIC, cfg_mod.DAMP
    def v_eq(th):
        th = np.radians(np.asarray(th, float))
        return np.clip(R_ * (MGR_ * np.sin(th) - FRIC_) / DAMP_, -0.2, 0.8)

    sub = KIT / "submissions/r37_wheel_chain_champ"
    runner = load_runner((sub / "policy.mlp.json").resolve())
    champion_id = json.load(open(sub / "policy.mlp.json")).get("source_onnx_sha256", "?")
    print(f"[l4] champion policy: {sub}/policy.mlp.json  id={champion_id}", flush=True)

    def act_of(o):
        out = np.zeros(14, np.float32)
        runner.run(o, out)
        return out

    bands = [float(b) for b in a.bands.split(",")]
    # ---------- stage 1: capture ----------
    cap = []
    t0 = time.time()
    seeds = CAPTURE_SEEDS[: a.episodes]
    for i, s in enumerate(seeds):
        env = make_env(env_cfg, s)
        obs, _ = env.reset()
        o = obs[0] if isinstance(obs, tuple) else obs
        rec = dict(seed=s, qpos=[], qvel=[], prev_action=[], lag_joint_vel=[], head_ema=[], ctrl=[],
                   frictionloss=[], warmstart=[], bam_ring=[], bam_head=[], bam_prev_torque=[], bam_targets=[],
                   draws=None, was_moving=None, theta=[], rim=[], action=[], fell=[], tip=False, finished=False)
        for _ in range(int(round(cfg_mod.RACE_S / DT))):
            act = act_of(o)
            rec["qpos"].append(env.duck.data.qpos.copy())
            rec["qvel"].append(env.duck.data.qvel.copy())
            rec["prev_action"].append(env.duck.prev_action.copy())
            rec["lag_joint_vel"].append(np.asarray(env.duck.lag_joint_vel, float).copy())
            rec["head_ema"].append(np.asarray(env.duck.head_cmd, float).copy())
            rec["action"].append(act.copy())
            rec["ctrl"].append(env.duck.data.ctrl.copy())
            rec["frictionloss"].append(env.duck.model.dof_frictionloss.copy())
            rec["warmstart"].append(env.duck.data.qacc_warmstart.copy())
            rec["bam_ring"].append(np.asarray(env.duck.bam.ring, float).copy())
            rec["bam_head"].append(int(env.duck.bam.head))
            rec["bam_prev_torque"].append(np.asarray(env.duck.bam.prev_torque, float).copy())
            rec["bam_targets"].append(np.asarray(env.duck.bam.targets, float).copy())
            if rec["draws"] is None:
                rec["draws"] = {k: v for k, v in env.ep.items() if k != "pushes"}
                rec["draws"]["seed"] = s
                rec["was_moving"] = bool(getattr(env.ctrl, "was_moving", False))
            o, _r, st, term, tout = env.step(act)
            o = o[0] if isinstance(o, tuple) else o
            rec["theta"].append(float(st[ia]))
            rec["rim"].append(float(st[isr]))
            if float(st[fin_i]) > 0:
                rec["finished"] = True
            if term:
                rec["tip"] = bool(getattr(env, "end_reason", "") == "fall")
                break
            if tout:
                break
        cap.append(rec)
        if i % 8 == 0 or i == len(seeds) - 1:
            print(f"[l4] capture {i+1}/{len(seeds)} seed {s}: {len(rec['theta'])} ticks, θmax {max(rec['theta']):.1f}°, "
                  f"finished={rec['finished']} tip={rec['tip']} ({time.time()-t0:.1f}s)", flush=True)
    cap_s = time.time() - t0

    theta_all = np.concatenate([np.asarray(r["theta"]) for r in cap])
    print(f"[l4] capture done: {len(cap)} eps, theta p50 {np.percentile(theta_all,50):.2f}, p95 {np.percentile(theta_all,95):.2f}, "
          f"max {theta_all.max():.2f}; ticks θ>=26: {(theta_all>=26).mean()*100:.1f}%", flush=True)

    # ---------- stage 2: select quasi-steady candidate per band ----------
    selections = {}
    for b in bands:
        lo, hi = b - BAND_WINDOW_DEG, b + BAND_WINDOW_DEG
        cands = []
        for ei, r in enumerate(cap):
            th = np.asarray(r["theta"])
            mask = (th >= lo) & (th <= hi)
            for t in np.nonzero(mask)[0]:
                ve = float(v_eq(th[t]))
                err = abs(r["rim"][t] - ve)
                cands.append(dict(ep=ei, tick=int(t), theta=float(th[t]), rim=float(r["rim"][t]), v_eq=ve, speed_err=err))
        cands.sort(key=lambda c: (round(c["speed_err"], 3), -c["tick"]))
        selections[b] = dict(window=[lo, hi], n_candidates=len(cands), best=cands[0] if cands else None,
                             feasible=bool(cands))
        bs = selections[b]["best"]
        print(f"[l4] band {b}° [{lo:.2f},{hi:.2f}]: {len(cands)} cands, "
              + (f"best ep{bs['ep']} tick{bs['tick']} θ={bs['theta']:.2f}° rim={bs['rim']:.3f} "
                 f"(v_eq {bs['v_eq']:.3f}, err {bs['speed_err']:.3f})" if bs else "NOT_FEASIBLE"), flush=True)

    # ---------- stage 3+4: fidelity gate + free-run arm ----------
    def bank_entry(rec, tick):
        return dict(qpos=np.asarray(rec["qpos"][tick]), qvel=np.asarray(rec["qvel"][tick]),
                    prev_action=np.asarray(rec["prev_action"][tick]), lag_joint_vel=np.asarray(rec["lag_joint_vel"][tick]),
                    head_ema=np.asarray(rec["head_ema"][tick]), tick=tick,
                    draws=dict(rec["draws"]), was_moving=rec["was_moving"],
                    hidden=dict(ring=np.asarray(rec["bam_ring"][tick]), head=int(rec["bam_head"][tick]),
                                prev_torque=np.asarray(rec["bam_prev_torque"][tick]),
                                targets=np.asarray(rec["bam_targets"][tick]),
                                qacc_warmstart=np.asarray(rec["warmstart"][tick])),
                    act=dict(ctrl=np.asarray(rec["ctrl"][tick]), frictionloss=np.asarray(rec["frictionloss"][tick])))

    def restore(env, rec, tick):
        bank = bank_entry(rec, tick)
        obs, _ = env.reset(bank_state=bank)
        d, m = env.duck.data, env.duck.model
        env.duck.bam.ring[:] = bank["hidden"]["ring"]
        env.duck.bam.head = int(bank["hidden"]["head"])
        env.duck.bam.prev_torque[:] = bank["hidden"]["prev_torque"]
        env.duck.bam.targets[:] = bank["hidden"]["targets"]
        d.qacc_warmstart[:] = bank["hidden"]["qacc_warmstart"]
        d.ctrl[:] = bank["act"]["ctrl"]
        m.dof_frictionloss[:] = bank["act"]["frictionloss"]
        import mujoco
        mujoco.mj_forward(m, d)
        return obs[0] if isinstance(obs, tuple) else obs

    arms, fidelity = {}, {}
    for b in bands:
        sel = selections[b]
        if not sel["feasible"]:
            arms[b] = dict(status="NOT_FEASIBLE"); fidelity[b] = dict(status="SKIPPED"); continue
        bs = sel["best"]; rec = cap[bs["ep"]]; tick = bs["tick"]
        env = make_env(env_cfg, rec["seed"])
        o = restore(env, rec, tick)
        n_replay = min(FID_MIN_TICKS, len(rec["action"]) - tick)
        max_dq = max_dv = 0.0
        for j in range(n_replay):
            q0, v0 = np.asarray(rec["qpos"][tick + j]), np.asarray(rec["qvel"][tick + j])
            max_dq = max(max_dq, float(np.max(np.abs(env.duck.data.qpos - q0))))
            max_dv = max(max_dv, float(np.max(np.abs(env.duck.data.qvel - v0))))
            o, _r, _st, term, tout = env.step(rec["action"][tick + j])
            o = o[0] if isinstance(o, tuple) else o
            if term or tout:
                break
        fid_pass = bool(max_dq <= FID_TOL and max_dv <= FID_TOL and n_replay >= min(FID_MIN_TICKS, len(rec["action"]) - tick))
        fidelity[b] = dict(status="PASS" if fid_pass else "FAIL", n_replay=n_replay, max_dqpos=max_dq, max_dqvel=max_dv, tol=FID_TOL)
        print(f"[l4] band {b}° fidelity {'PASS' if fid_pass else 'FAIL'} ({n_replay} ticks, dq {max_dq:.1e}, dv {max_dv:.1e})", flush=True)
        if not fid_pass:
            arms[b] = dict(status="BLOCKED"); continue

        env = make_env(env_cfg, rec["seed"])
        o = restore(env, rec, tick)
        th_tr, rim_tr, t_ex = [], [], None
        status = "TIMED_OUT"
        for j in range(a.arm_ticks):
            act = act_of(o)
            o, _r, st, term, tout = env.step(act)
            o = o[0] if isinstance(o, tuple) else o
            th_tr.append(float(st[ia])); rim_tr.append(float(st[isr]))
            if getattr(env, "end_reason", "") == "fall":
                status = "TIPPED"; break
            if term or tout:
                status = "FINISHED"; break
            if float(st[ia]) < b - BAND_WINDOW_DEG:
                t_ex = (j + 1) * DT; status = "FELL_BACK"; break
        held = status == "TIMED_OUT" and (not th_tr or min(th_tr) >= b - BAND_WINDOW_DEG)
        arms[b] = dict(status=("HELD" if held else status),
                       from_info=dict(ep=bs["ep"], seed=rec["seed"], tick=tick, theta=bs["theta"], rim=bs["rim"],
                                      v_eq=bs["v_eq"], speed_err=bs["speed_err"]),
                       theta_trace=th_tr, rim_trace=rim_tr,
                       min_theta=float(min(th_tr)) if th_tr else None,
                       max_theta=float(max(th_tr)) if th_tr else None,
                       mean_theta_last2s=float(np.mean(th_tr[-100:])) if len(th_tr) >= 100 else None,
                       t_exit_s=t_ex, arm_ticks=a.arm_ticks)
        print(f"[l4] band {b}° arm: {arms[b]['status']} minθ {arms[b]['min_theta']:.2f}° t_exit {t_ex}", flush=True)

    # ---------- verdict ----------
    held_bands = [b for b in bands if arms[b].get("status") == "HELD"]
    result = dict(
        meta=dict(generated=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                  script_sha256=sha256_file(Path(__file__)),
                  policy=str(sub / "policy.mlp.json"), policy_id=champion_id,
                  config=str(cfg_path), config_sha256=sha256_file(cfg_path),
                  bands=bands, band_window_deg=BAND_WINDOW_DEG, arm_ticks=a.arm_ticks,
                  capture_seeds=seeds, capture_episodes=len(cap), capture_wall_s=round(cap_s, 1),
                  theta_capture=dict(mean=float(theta_all.mean()), p50=float(np.percentile(theta_all, 50)),
                                     p95=float(np.percentile(theta_all, 95)), max=float(theta_all.max())),
                  fidelity_tol=FID_TOL, pool="seeds 8-39 (decision pool) + 1000-1063 (fresh, zero-training replay only)"),
        selections=selections, fidelity=fidelity, arms=arms,
        verdict=dict(held_bands=held_bands,
                     l4_reopen_evidence=bool(any(b >= 26.0 for b in held_bands)),
                     note="PASS iff a band >= 26.0 has fidelity PASS and arm HELD; all FELL_BACK => L4 stays closed"))
    out_path.write_text(json.dumps(result, indent=2, default=float) + "\n")
    print(f"[l4] wrote {out_path}")
    print(f"[l4] held_bands={held_bands} l4_reopen_evidence={result['verdict']['l4_reopen_evidence']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
