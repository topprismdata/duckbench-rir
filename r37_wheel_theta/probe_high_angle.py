#!/usr/bin/env python3
"""P0 §8.1 high-angle state probe for the wheel θ-curriculum (r37_wheel_theta/P0-FREEZE.md §8.1).

Causal diagnosis before any E-launch: can the FROZEN policy (r17_w741 ckpt.pt) hold / reach / recover from
high rim angles, and is the ~25° steady state an attractor?

Design (all states are REAL captured trajectory states — never hand-constructed, P0-FREEZE §8.1):
  capture   N episodes of the frozen policy in the training env (seed namespace 741·10⁵+i, disjoint from the
            decision seeds 8-39), recording per tick: qpos/qvel, prev_action, lag_joint_vel, head_ema, tick,
            episode draws, and the action taken (for the fidelity replay).
  select    per angle band (P0-C stable ~25°, P0-A 27°, P0-B 29°, P0-D 30.5°) pick the quasi-steady candidate
            (rim_speed closest to the gravity-friction equilibrium v_eq) inside the band window.
            A band with no candidate => NOT_FEASIBLE for that band (reported, not guessed).
  fidelity  GATE: restore a candidate via bank_state and replay its recorded action sequence; the joint
            trajectory must match the original tick-by-tick. FAIL => probe aborted, no A/B/D interpretation
            (a failed restore is an env/tooling issue, never attributed to the policy).
  arms      restore + free policy run for ARM_TICKS: HELD (stays in band) / FELL-BACK (drops below band,
            no tip) / TIPPED (fall termination) / TIMED-OUT. P0-C control arm verifies the stable basin.

Decision tree (P0-FREEZE §8.1): hold + speed rise => bottleneck is the entry path; fall back to ~25° without
a fall => the 25° attractor is confirmed; fast destabilisation => check initial-state validity (the fidelity
gate already did), and if valid => the policy lacks high-angle control. A fall-back does NOT prove the action
space has no other high-angle stable solutions.

    python probe_high_angle.py [--episodes 8] [--bands 25.5,27,29,30.5] [--arm-ticks 500]
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "duck-rl"
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))

import argparse  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402
import mujoco  # noqa: E402

FROZEN_CKPT_SHA256 = "23a4c10448064c954c5b6c793ee522dba49f0fd36e1aac9912d0abff16dc411c"
POOL_SEED = 741  # the frozen P0 namespace (P0-FREEZE.md §3/§6): env seeds = 741·10⁵ + i
BAND_WINDOW_DEG = 0.75  # ± window around each band target when selecting candidates
FID_TOL = 1e-6  # max |Δqpos|, |Δqvel| allowed between original and restored replay (fidelity gate)
FID_MIN_TICKS = 50  # the fidelity replay must cover at least this many ticks
PUSH_OFF_FIRST_S = 1e9  # wheel training has no pushes; the bank restore path uses the same (empty) pushes


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description="P0 §8.1 high-angle state probe (see the module docstring).")
    ap.add_argument("--init", default=str(KIT / "submissions/r17_w741/ckpt.pt"), help="the frozen policy ckpt")
    ap.add_argument("--config", default=str(KIT / "configs/wheel/baseline.py"), help="the baseline wheel config")
    ap.add_argument("--episodes", type=int, default=8, help="capture episodes (env seeds 741·10⁵+i)")
    ap.add_argument("--bands", default="25.5,27.0,29.0,30.5", help="comma-separated band targets (deg)")
    ap.add_argument("--arm-ticks", type=int, default=500, help="free-run ticks per intervention arm (0.02 s each)")
    ap.add_argument("--out", default=None, help="JSON output (default: calibration/probe-high-angle-<ts>.json)")
    a = ap.parse_args()

    import torch
    import duck_rl
    import train as T
    import lab.learn as L
    from duck_rl.env import columns, make_env, make_unpack

    init, config = Path(a.init).resolve(), Path(a.config).resolve()

    # G0-1: the init checkpoint is the frozen r17_w741 select-best ckpt
    ckpt_sha = sha256_file(init)
    if ckpt_sha != FROZEN_CKPT_SHA256:
        raise SystemExit(f"G0-1 FAIL: init ckpt sha256 {ckpt_sha} != frozen {FROZEN_CKPT_SHA256} ({init})")

    cfg_mod = T.load_config(config)
    challenge = T.config_challenge(cfg_mod, config)
    info = duck_rl.load_info(challenge)
    out_path = Path(a.out).resolve() if a.out else HERE / "calibration" / f"probe-high-angle-{time.strftime('%Y%m%d-%H%M%S')}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    compiled = T.compile_program(challenge, T.resolve(cfg_mod.PROGRAM), out_path.parent / "probe-compiled.json")
    env_cfg = T.env_config(cfg_mod, challenge, compiled)

    ex = columns(info)
    for col in ("rim_angle_deg", "rim_speed"):
        if col not in ex:
            raise SystemExit(f"G0 FAIL: wheel state column {col!r} missing from {sorted(ex)}")
    ia, isr = ex["rim_angle_deg"], ex["rim_speed"]

    R_, MGR_, FRIC_, DAMP_ = cfg_mod.R, cfg_mod.MGR, cfg_mod.FRIC, cfg_mod.DAMP
    DT = 0.02
    ticks_cap = int(round(cfg_mod.RACE_S / DT))
    bands = [float(b) for b in a.bands.split(",") if b.strip()]
    bands.sort()
    if bands[0] < 20.0 or bands[-1] > 35.0:
        raise SystemExit(f"band targets {bands} outside the plausible rim-angle range [20, 35]")

    actor = L.load_plain(init)
    unpack = make_unpack(info)

    def v_eq(theta_deg: np.ndarray) -> np.ndarray:
        th = np.radians(np.asarray(theta_deg, float))
        return np.clip(R_ * (MGR_ * np.sin(th) - FRIC_) / DAMP_, -0.2, 0.8)

    # ---- capture: real trajectory states from the frozen policy ----
    cap = []  # one dict per episode
    t0 = time.time()
    for i in range(a.episodes):
        env = make_env(env_cfg, POOL_SEED * 100_000 + i)
        obs, _priv = env.reset()
        o = obs[0] if isinstance(obs, tuple) else obs
        rec = dict(seed=POOL_SEED * 100_000 + i, qpos=[], qvel=[], prev_action=[], lag_joint_vel=[], head_ema=[],
                   ctrl=[], frictionloss=[], warmstart=[], bam_ring=[], bam_head=[], bam_prev_torque=[], bam_targets=[],
                   draws=None, was_moving=None, metric_tail=None, theta=[], rim=[], action=[], fell=[], tip=False)
        ended = False
        for _ in range(ticks_cap):
            with torch.no_grad():
                act = actor(torch.from_numpy(o.astype(np.float32))).numpy().astype(np.float32).reshape(14)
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
                rec["draws"]["seed"] = rec["seed"]
                rec["was_moving"] = bool(getattr(env.ctrl, "was_moving", False))
            o, _r, st, term, tout = env.step(act)
            o = o[0] if isinstance(o, tuple) else o
            rec["theta"].append(float(st[ia]))
            rec["rim"].append(float(st[isr]))
            rec["fell"].append(bool(st[ex["lost"]]) if "lost" in ex else False)
            if term:
                rec["tip"] = bool(env.end_reason == "fall")
                ended = True
                break
        rec["t_end"] = env.k * DT
        rec["truncated"] = not ended
        cap.append(rec)
        print(f"[probe] capture ep {i}: seed {rec['seed']}, {env.k} ticks, t_end {rec['t_end']:.2f} s, "
              f"θ max {max(rec['theta']):.2f}°, tip={rec['tip']}", flush=True)
    cap_s = time.time() - t0

    theta_all = np.concatenate([np.asarray(r["theta"]) for r in cap])
    rim_all = np.concatenate([np.asarray(r["rim"]) for r in cap])

    # ---- select: quasi-steady candidate per band ----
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
                cands.append(dict(ep=ei, tick=int(t), theta=float(th[t]), rim=float(r["rim"][t]),
                                  v_eq=ve, speed_err=err))
        # prefer quasi-steady (rim_speed at the equilibrium), tie-break: latest tick (post-transient)
        cands.sort(key=lambda c: (round(c["speed_err"], 3), -c["tick"]))
        selections[b] = dict(window=[lo, hi], n_candidates=len(cands),
                             best=cands[0] if cands else None,
                             feasible=bool(cands))
        bs = selections[b]["best"]
        print(f"[probe] band {b}° [{lo:.2f},{hi:.2f}]: {len(cands)} candidates, "
              + (f"best ep{bs['ep']} tick{bs['tick']} θ={bs['theta']:.2f}° rim={bs['rim']:.3f} m/s "
                 f"(v_eq {bs['v_eq']:.3f}, err {bs['speed_err']:.3f})" if bs else "NOT_FEASIBLE (no captured state)"),
              flush=True)

    # ---- fidelity gate + arms ----
    def bank_entry(rec: dict, tick: int) -> dict:
        b = dict(qpos=np.asarray(rec["qpos"][tick]), qvel=np.asarray(rec["qvel"][tick]),
                 prev_action=np.asarray(rec["prev_action"][tick]), lag_joint_vel=np.asarray(rec["lag_joint_vel"][tick]),
                 head_ema=np.asarray(rec["head_ema"][tick]), tick=tick,
                 draws=dict(rec["draws"]), was_moving=rec["was_moving"])
        b["hidden"] = dict(ring=np.asarray(rec["bam_ring"][tick]), head=int(rec["bam_head"][tick]),
                           prev_torque=np.asarray(rec["bam_prev_torque"][tick]),
                           targets=np.asarray(rec["bam_targets"][tick]),
                           qacc_warmstart=np.asarray(rec["warmstart"][tick]))
        b["act"] = dict(ctrl=np.asarray(rec["ctrl"][tick]), frictionloss=np.asarray(rec["frictionloss"][tick]))
        return b

    def restore(env, rec: dict, tick: int):
        bank = bank_entry(rec, tick)
        obs, _priv = env.reset(bank_state=bank)
        # Fidelity fix (P0-FREEZE §8.1): the kit's bank restore zeroes ctrl (-> qfrc_actuator ~0 -> wrong
        # friction_budget) and resets bam.ring/head/prev_torque/targets to uniform defaults. Restore the
        # captured actuation + bam state, then rebuild derived quantities with mj_forward. Validated in
        # fidelity_experiment.py: bam 4-tuple + ctrl + dof_frictionloss + qacc_warmstart + mj_forward = bit-exact.
        d, m = env.duck.data, env.duck.model
        env.duck.bam.ring[:] = bank["hidden"]["ring"]
        env.duck.bam.head = int(bank["hidden"]["head"])
        env.duck.bam.prev_torque[:] = bank["hidden"]["prev_torque"]
        env.duck.bam.targets[:] = bank["hidden"]["targets"]
        d.qacc_warmstart[:] = bank["hidden"]["qacc_warmstart"]
        d.ctrl[:] = bank["act"]["ctrl"]
        m.dof_frictionloss[:] = bank["act"]["frictionloss"]
        mujoco.mj_forward(m, d)
        return obs[0] if isinstance(obs, tuple) else obs

    arms = {}
    fidelity = {}
    for b in bands:
        sel = selections[b]
        if not sel["feasible"]:
            arms[b] = dict(status="NOT_FEASIBLE")
            fidelity[b] = dict(status="SKIPPED (no candidate)")
            continue
        bs = sel["best"]
        rec = cap[bs["ep"]]
        tick = bs["tick"]

        # fidelity gate: restore + replay the recorded actions, compare trajectories
        env = make_env(env_cfg, POOL_SEED * 100_000 + bs["ep"])
        o = restore(env, rec, tick)
        n_replay = min(FID_MIN_TICKS, len(rec["action"]) - tick)
        max_dq, max_dv = 0.0, 0.0
        for j in range(n_replay):
            q0, v0 = np.asarray(rec["qpos"][tick + j]), np.asarray(rec["qvel"][tick + j])
            max_dq = max(max_dq, float(np.max(np.abs(env.duck.data.qpos - q0))))
            max_dv = max(max_dv, float(np.max(np.abs(env.duck.data.qvel - v0))))
            o, _r, _st, term, tout = env.step(rec["action"][tick + j])
            o = o[0] if isinstance(o, tuple) else o
            if term or tout:
                break
        fid_pass = bool(max_dq <= FID_TOL and max_dv <= FID_TOL and n_replay >= min(FID_MIN_TICKS, len(rec["action"]) - tick))
        fidelity[b] = dict(status="PASS" if fid_pass else "FAIL", n_replay=n_replay,
                           max_dqpos=max_dq, max_dqvel=max_dv, tol=FID_TOL)
        print(f"[probe] band {b}° fidelity: {'PASS' if fid_pass else 'FAIL'} "
              f"({n_replay} ticks, max|Δqpos| {max_dq:.2e}, max|Δqvel| {max_dv:.2e})", flush=True)
        if not fid_pass:
            arms[b] = dict(status="BLOCKED (fidelity gate failed — do not interpret)")
            continue

        # intervention arm: restore + free policy run
        env = make_env(env_cfg, POOL_SEED * 100_000 + bs["ep"])
        o = restore(env, rec, tick)
        th_tr, rim_tr, t_ex = [], [], None
        status = "TIMED_OUT"
        for j in range(a.arm_ticks):
            with torch.no_grad():
                act = actor(torch.from_numpy(o.astype(np.float32))).numpy().astype(np.float32).reshape(14)
            o, _r, st, term, tout = env.step(act)
            o = o[0] if isinstance(o, tuple) else o
            th_tr.append(float(st[ia]))
            rim_tr.append(float(st[isr]))
            if env.end_reason == "fall":
                status = "TIPPED"
                break
            if term or tout:
                status = "FINISHED"  # raced to the line: the arm ran its course
                break
            if float(st[ia]) < b - BAND_WINDOW_DEG:
                t_ex = (j + 1) * DT
                status = "FELL_BACK"
                break
        held = status == "TIMED_OUT" and (not th_tr or min(th_tr) >= b - BAND_WINDOW_DEG)
        arms[b] = dict(
            status=("HELD" if held else status),
            from_info=dict(ep=bs["ep"], tick=tick, theta=bs["theta"], rim=bs["rim"]),
            theta_trace=th_tr, rim_trace=rim_tr,
            min_theta=float(min(th_tr)) if th_tr else None,
            max_theta=float(max(th_tr)) if th_tr else None,
            mean_theta_last2s=float(np.mean(th_tr[-100:])) if len(th_tr) >= 100 else None,
            t_exit_s=t_ex, arm_ticks=a.arm_ticks,
        )
        print(f"[probe] band {b}° arm: {arms[b]['status']} (min θ {arms[b]['min_theta']:.2f}°, "
              f"t_exit {t_ex if t_ex is not None else '—'} s)", flush=True)

    # ---- decision summary (§8.1 tree) ----
    verdict = []
    for b in bands[1:]:  # the first band is the stable-basin control
        st = arms[b].get("status")
        if st == "NOT_FEASIBLE":
            verdict.append(f"{b}°: NOT_FEASIBLE — no captured state in the band; the frozen policy never visits "
                           f"this angle (extend capture or widen the window before concluding anything)")
        elif st == "BLOCKED (fidelity gate failed — do not interpret)":
            verdict.append(f"{b}°: BLOCKED — the bank_state restore is not bit-faithful; fix the tooling first "
                           f"(a failed restore is never a policy finding)")
        elif st == "HELD":
            verdict.append(f"{b}°: HELD — the policy sustains this angle: the bottleneck is the ENTRY path "
                           f"(getting there), not high-angle control")
        elif st == "FELL_BACK":
            verdict.append(f"{b}°: FELL BACK to the ~{bands[0]:.0f}° basin without tipping (t_exit "
                           f"{arms[b]['t_exit_s']} s): the {bands[0]:.0f}° attractor is confirmed; this says "
                           f"nothing about other high-angle solutions in the action space")
        elif st == "TIPPED":
            verdict.append(f"{b}°: TIPPED — the initial state was fidelity-verified, so the policy cannot "
                           f"stabilise at this angle: high-angle control is insufficient here")
        else:
            verdict.append(f"{b}°: {st} — inconclusive, inspect the trace")
    ctl = arms.get(bands[0], {})
    verdict.insert(0, f"control {bands[0]:.1f}°: {ctl.get('status', '?')} "
                      f"(min θ {ctl.get('min_theta', float('nan')):.2f}°)" if ctl else "control band missing")

    result = dict(
        meta=dict(generated=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                  script=dict(path=str(Path(__file__).resolve()), sha256=sha256_file(Path(__file__))),
                  init=dict(path=str(init), sha256=ckpt_sha), config=dict(path=str(config), sha256=sha256_file(config)),
                  challenge=challenge, challenge_version=info["challenge"]["version"],
                  pool_seed=POOL_SEED, env_seed_formula=f"{POOL_SEED}·10⁵+i", episodes=a.episodes,
                  bands=bands, band_window_deg=BAND_WINDOW_DEG, arm_ticks=a.arm_ticks, dt=DT,
                  policy="PlainActor deterministic mean (the eval-time actor)",
                  capture_wall_s=round(cap_s, 1),
                  theta_capture=dict(mean=float(theta_all.mean()), p5=float(np.percentile(theta_all, 5)),
                                     p50=float(np.percentile(theta_all, 50)), p95=float(np.percentile(theta_all, 95)),
                                     max=float(theta_all.max())),
                  python=sys.version.split()[0], numpy=np.__version__, torch=torch.__version__,
                  mujoco=__import__("mujoco").__version__),
        selections=selections, fidelity=fidelity, arms=arms, verdict=verdict,
    )
    out_path.write_text(json.dumps(result, indent=2, default=float) + "\n")

    md = ["## §8.1 高角状态 probe 结果", "",
          f"- 策略：r17_w741 ckpt（sha256 `{ckpt_sha[:12]}…`），capture {a.episodes} eps（seeds "
          f"{POOL_SEED}·10⁵+i），θ capture 分布 p5/p50/p95/max = "
          f"{result['meta']['theta_capture']['p5']:.2f}/{result['meta']['theta_capture']['p50']:.2f}/"
          f"{result['meta']['theta_capture']['p95']:.2f}/{result['meta']['theta_capture']['max']:.2f}°",
          f"- 保真门（bank_state 恢复 + 原动作 replay，容差 {FID_TOL:g}）："
          + "；".join(f"{b}° {fidelity[b]['status']}" for b in bands), ""]
    for line in verdict:
        md.append(f"- {line}")
    md += ["", f"- 产物：{out_path}", ""]
    print("\n" + "\n".join(md), flush=True)
    print(f"\n[probe] wrote {out_path}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
