"""E09-P2 friction-cone slip test (GPT advisory): is the foot SLIPPING at launch peak/push-off?

For each sole contact: f = mj_contactForce; sliding iff sqrt(f[1]^2+f[2]^2) ~ mu_eff*f[0]
(f[0]=normal, mu_eff = data.contact.friction[i,0]). Targets the peak/push-off instants (high leg
tau), not the bulk. Compares scale_cur=1.0 (current-limit-bound peak tau 0.64) vs 2.0 (max_pwm-bound
peak tau 0.84). If the ratio -> 1 at the higher-torque scale, the extra torque is lost to slip
(contact/friction-cone saturation); if it stays low, the launch is not slip-bound (gait/policy).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
import mujoco  # noqa: E402
import train  # noqa: E402
from duck_rl.duel import load_runner  # noqa: E402
from duck_rl.env import DT, make_env  # noqa: E402


def parse_seeds(text: str) -> list[int]:
    out = []
    for part in text.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            out.extend(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def slip_window(env_cfg, runner, seed: int, scale_cur: float, n_steps: int) -> list[tuple]:
    env = make_env(env_cfg, seed)
    obs, _ = env.reset()
    if scale_cur != 1.0:
        env.duck.bam.P[5] *= scale_cur  # AFTER reset
    duck = env.duck
    model, data = duck.model, duck.data
    soles = frozenset(duck.soles)
    act = np.zeros(14, np.float32)
    rows = []
    f6 = np.zeros(6)
    for k in range(n_steps):
        runner.run(obs, act)
        obs, _, _st, term, trunc = env.step(act.copy())
        tau_max = float(np.abs(duck.bam.prev_torque).max())
        n_sole = 0
        n_slide = 0
        sum_n = 0.0
        max_r = 0.0
        for i in range(data.ncon):
            g1, g2 = data.contact.geom[i]
            if g1 in soles or g2 in soles:
                mujoco.mj_contactForce(model, data, i, f6)
                f_n = abs(float(f6[0]))
                f_t = float(np.hypot(f6[1], f6[2]))
                mu = float(data.contact.friction[i, 0])
                r = f_t / (mu * f_n) if f_n > 1e-9 else 0.0
                n_sole += 1
                n_slide += int(r >= 0.98)
                sum_n += f_n
                max_r = max(max_r, r)
        rows.append((k * DT, tau_max, n_sole, n_slide, sum_n, max_r))
        if term or trunc:
            break
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--submission", default="submissions/r38_sprint_sn3")
    ap.add_argument("--config", default="configs/sprint/sn_chain.py")
    ap.add_argument("--seeds", default="8-15")
    ap.add_argument("--steps", type=int, default=40)
    ap.add_argument("--scales", default="1.0,2.0")
    a = ap.parse_args()

    cfg_path = Path(a.config).resolve()
    cfg_mod = train.load_config(cfg_path)
    if callable(getattr(cfg_mod, "after_set", None)):
        cfg_mod.after_set()
    challenge = train.config_challenge(cfg_mod, cfg_path)
    prog_path = train.resolve(cfg_mod.PROGRAM)
    compiled = train.compile_program(challenge, prog_path,
                                     HERE / "home" / "m0_replay" / f"compiled-{Path(prog_path).stem}.json")
    env_cfg = train.env_config(cfg_mod, challenge, compiled)
    runner = load_runner((Path(a.submission) / "policy.mlp.json").resolve())

    env0 = make_env(env_cfg, 8)
    print(f"duck.soles = {sorted(env0.duck.soles)}  base_mass = {env0.duck.base_mass:.4f} kg  "
          f"base_mass*g = {env0.duck.base_mass * 9.81:.3f} N")
    del env0

    seeds = parse_seeds(a.seeds)
    scales = [float(s) for s in a.scales.split(",")]
    for scale in scales:
        rows = []
        for s in seeds:
            rows.extend(slip_window(env_cfg, runner, s, scale, a.steps))
        R = np.asarray(rows, dtype=np.float64)  # t, tau_max, n_sole, n_slide, sum_n, max_r
        sole = R[R[:, 2] > 0]
        if len(sole) == 0:
            print(f"scale_cur={scale}: NO sole contacts found in window!")
            continue
        n_slide = int(sole[:, 3].sum())
        n_sole_s = int(sole[:, 2].sum())
        max_r = float(sole[:, 5].max())
        tau_at_max = float(sole[sole[:, 5].argmax(), 1])
        tau_thr = float(np.quantile(sole[:, 1], 0.75))
        peak = sole[sole[:, 1] >= tau_thr]
        print(f"scale_cur={scale}: sole-contact steps {len(sole)}/{len(R)} (instances {n_sole_s}), "
              f"sliding {n_slide} ({n_slide / max(n_sole_s, 1):.1%})")
        print(f"   max friction-cone ratio {max_r:.3f} at tau_max {tau_at_max:.3f} | "
              f"push-off (top-quartile tau>={tau_thr:.3f}): mean ratio {peak[:, 5].mean():.3f}, max {peak[:, 5].max():.3f}")
        print(f"   mean normal per step {sole[:, 4].mean():.2f} N (sum over that step's sole contacts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())