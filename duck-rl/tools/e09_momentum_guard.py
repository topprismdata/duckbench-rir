"""E09 BLK-03 whole-body momentum guard on the real sn3 replay (design v2 Task 1).

Replays a submission's policy with the stock (non-fused) loop and collects, per physics
substep: the duck's mass-weighted CoM x and the world-frame x-force of every external duck
contact (duck_contact_forces; duck-duck internal self-contacts excluded). Checks world-frame
momentum closure over the launch window (up to the first-meter crossing) and the whole episode:

    dp_x = M * (v_CoM,x_end - v_CoM,x_start)   (velocities: central differences of CoM x)
    J_x  = sum_k F_ext,x,k * dt_sub            (contacts only: env.py sets no qfrc_applied on
                                                the solo duck and gravity has no x component)
    eps  = dp_x - J_x,   gate |eps| <= max(0.02, 0.10*|dp_x|) N*s

Reports per window: absolute residual, relative residual, total mass, positive/negative
impulse magnitudes, and whether the 0.02 N*s absolute floor dominates 0.10*|dp_x| — if it
does, passing the gate does NOT support fine impulse-mechanism attribution (design v2 Task 1).

uv run python tools/e09_momentum_guard.py --submission submissions/r38_sprint_sn3 \
    --config configs/sprint/sn_chain.py --seeds 8,9 [--bar 1.0]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tools"))

import numpy as np  # noqa: E402

import train  # noqa: E402
from duck_rl.duel import load_runner  # noqa: E402
from duck_rl.env import DT, columns, make_env  # noqa: E402
from lab.duck import LAYOUT  # noqa: E402
from m0_replay import duck_contact_forces, replay_one  # noqa: E402


def guard_window(com, fx, a0, a1, dt_sub, M):
    """Momentum closure over the CoM-record window [a0, a1): endpoint velocities from central
    differences; J = sum of contact x-impulses of the transitions the endpoints bracket."""
    v0 = (com[a0 + 1] - com[a0 - 1]) / (2 * dt_sub)
    v1 = (com[a1 + 1] - com[a1 - 1]) / (2 * dt_sub)
    dp = M * (v1 - v0)
    j = float(np.sum(fx[a0:a1])) * dt_sub
    jp = float(np.sum(np.maximum(fx[a0:a1], 0.0))) * dt_sub
    jn = float(np.sum(np.minimum(fx[a0:a1], 0.0))) * dt_sub
    eps = dp - j
    gate = max(0.02, 0.10 * abs(dp))
    return {"dp_x": dp, "J_x": j, "eps": eps, "gate": gate, "pass": bool(abs(eps) <= gate),
            "rel": abs(eps) / abs(dp) if abs(dp) > 1e-9 else float("inf"),
            "J_pos": jp, "J_neg": jn, "floor_dominant": bool(0.02 > 0.10 * abs(dp))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--submission", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--seeds", default="8,9")
    ap.add_argument("--bar", type=float, default=1.0,
                    help="launch-window end: the first tick whose metric (m) reaches this bar")
    a = ap.parse_args()

    cfg_path = Path(a.config).resolve()
    cfg_mod = train.load_config(cfg_path)
    if callable(getattr(cfg_mod, "after_set", None)):
        cfg_mod.after_set()
    challenge = train.config_challenge(cfg_mod, cfg_path)
    prog_path = train.resolve(cfg_mod.PROGRAM)
    compiled = train.compile_program(challenge, prog_path,
                                     HERE / "home" / "m0_replay" / f"compiled-{prog_path.stem}.json")
    env_cfg = train.env_config(cfg_mod, challenge, compiled)
    runner = load_runner((Path(a.submission) / "policy.mlp.json").resolve())
    probe = make_env(env_cfg, 0)
    cols = columns(probe.info)
    fell_i = LAYOUT["fell"][0]
    decimation = int(probe.duck.decimation)
    duck_root = int(probe.duck_root)
    model = probe.duck.model
    duck_list = sorted(int(b) for b in np.where(model.body_rootid == duck_root)[0])
    masses = model.body_mass[duck_list]
    M = float(masses.sum())
    dt_sub = DT / decimation
    del probe

    seeds = [int(s) for s in a.seeds.split(",") if s.strip()]
    ok = True
    for seed in seeds:
        com, fx = [], []
        metric_hist = []

        def on_substep(m, d, _com=com, _fx=fx):
            pos = d.xpos[duck_list]  # (n_bodies, 3) world positions
            _com.append(float(np.dot(pos[:, 0], masses) / M))
            _fx.append(sum(float(r["force"][0]) for r in duck_contact_forces(m, d, duck_list)))

        def on_transition(st, term, trunc, _mh=metric_hist):
            _mh.append(float(st[cols["metric"]]))

        rec = replay_one(env_cfg, runner, cols, fell_i, seed,
                         on_transition=on_transition, on_substep=on_substep)
        n_sub = rec["n"] * decimation
        assert len(com) == n_sub and len(fx) == n_sub, (len(com), len(fx), n_sub)
        hit = np.asarray(metric_hist) >= a.bar
        i1_tick = int(np.argmax(hit)) if hit.any() else rec["n"]
        windows = {"launch": (2, max(3, i1_tick * decimation - 1)),
                   "full": (2, n_sub - 2)}
        print(f"seed {seed}: M={M:.3f} kg, {rec['n']} ticks, first-meter tick {i1_tick}, "
              f"bar {a.bar} m")
        for name, (a0, a1) in windows.items():
            g = guard_window(np.asarray(com), np.asarray(fx), a0, a1, dt_sub, M)
            ok &= g["pass"]
            print(f"  [{name:6s}] dp_x={g['dp_x']:+.4f}  J_x={g['J_x']:+.4f}  eps={g['eps']:+.5f} "
                  f"gate={g['gate']:.4f}  {'PASS' if g['pass'] else 'FAIL'}  rel={g['rel']:.2e}  "
                  f"J+={g['J_pos']:.3f}  J-={g['J_neg']:.3f}  floor_dominant={g['floor_dominant']}")
    print("MOMENTUM GUARD:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())