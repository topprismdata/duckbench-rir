"""E09-P2 torque-knob validation (GPT advisory, 2026-12-10): does widening the firmware current
limit P[5] actually raise DELIVERED torque (bam.prev_torque)?

_bam_substep clamps duty to +/-max_pwm AFTER the current-limit window, so widening P[5] can be
capped by max_pwm; and atlim's denominator tlim = kt*P[5]*0.999 scales with the knob, so a flat
atlim / start_t is confounded. If delivered tau does not rise with scale_cur, the earlier
"extra torque -> no speedup" ablation is VACUOUS w.r.t. torque and says nothing about slip.
Only if delivered tau rises AND speed does not is friction-cone saturation the decisive test.

    uv run python tools/e09_torque_probe.py --submission submissions/r38_sprint_sn3 \
        --config configs/sprint/sn_chain.py --seeds 8-15 --steps 40 --scales 1.0,2.0,3.0
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import train  # noqa: E402
from duck_rl.duel import load_runner  # noqa: E402
from duck_rl.env import make_env  # noqa: E402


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


def tau_window(env_cfg, runner, seed: int, scale_cur: float, n_steps: int) -> np.ndarray:
    env = make_env(env_cfg, seed)
    obs, _ = env.reset()
    if scale_cur != 1.0:
        env.duck.bam.P[5] *= scale_cur  # AFTER reset (reset does P[:] = self._P0)
    act = np.zeros(14, np.float32)
    taus = []
    for _ in range(n_steps):
        runner.run(obs, act)
        obs, _, _st, term, trunc = env.step(act.copy())
        taus.append(np.array(env.duck.bam.prev_torque, dtype=np.float64))
        if term or trunc:
            break
    return np.asarray(taus, dtype=np.float64)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--submission", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--seeds", default="8-15")
    ap.add_argument("--steps", type=int, default=40)
    ap.add_argument("--scales", default="1.0,2.0,3.0")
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

    seeds = parse_seeds(a.seeds)
    scales = [float(s) for s in a.scales.split(",")]
    print(f"submission={a.submission}  config={a.config}  seeds={seeds}  steps={a.steps}")
    base = None
    for scale in scales:
        T = np.concatenate([tau_window(env_cfg, runner, s, scale, a.steps) for s in seeds], axis=0)
        per_joint = np.abs(T).mean(axis=0)
        overall = float(np.abs(T).mean())
        if base is None:
            base = overall
        print(f"scale_cur={scale:>4.1f}  mean|tau| {overall:8.4f}  (x{overall / base:5.3f} vs base)  "
              f"max|tau| {np.abs(T).max():8.4f}")
        print(f"              per-joint mean|tau|: {np.round(per_joint, 3)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())