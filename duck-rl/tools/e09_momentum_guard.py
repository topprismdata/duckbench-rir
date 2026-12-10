"""E09 BLK-03 whole-body momentum guard + per-sole impulse telemetry on the real sn3 replay.

Frozen scope: docs/plans/2026-12-10-e09-sprint-launch.md Task 1 (Implement bullet) and
docs/specs/2026-12-10-e09-sprint-launch-design.md §Task 1 (R5 §5.1).

Replays a submission's policy with the stock (non-fused) loop and collects, per physics
substep: the whole-duck CoM x (data.subtree_com[duck_root] — the mass-weighted CoM of the whole
duck subtree, NOT trunk mass and NOT a sum of body frame origins) and the world-frame x-force of
every external duck contact (duck_contact_forces; duck-duck internal self-contacts excluded).
Per-sole attribution uses the model's foot geoms (left_foot_collision / right_foot_collision).

Momentum closure per window (launch = up to the first-meter crossing; fixed 0.40 s comparison
window = ticks 0..19; full episode):

    dp_x = M * (v_CoM,x_end - v_CoM,x_start)   (M = model.body_subtreemass[duck_root];
                                                velocities: central differences of CoM x)
    J_x  = sum_k F_ext,x,k * dt_sub            (contacts only: env.py sets no qfrc_applied on
                                                the solo duck and gravity has no x component)
    eps  = dp_x - J_x,   gate |eps| <= max(0.02, 0.10*|dp_x|) N*s   (dt = model.opt.timestep)

Reports per window: absolute/relative residual, total mass, aggregate and per-sole positive/
negative impulse magnitudes, and whether the 0.02 N*s absolute floor dominates 0.10*|dp_x| — if
it does, passing the gate does NOT support fine impulse-mechanism attribution. Never infer a
friction (slip) mechanism if momentum closure is bad, and never claim slip from force ratio alone
(plan Task 1).

first_positive_impulse_030_tick: the first 20-ms (one 50-Hz tick) interval in which the summed
positive sole impulse / mass reaches 0.30 m/s (~25% of the 1.22 m/s first-meter mean); null if
absent (plan Task 1).

Support-phase telemetry (reported separately from policy findings): per-foot touchdown/liftoff
(contact-presence timeline; liftoff = an absence run of >= 4 substeps after touchdown, to reject
solver flicker), first support transition (earliest liftoff), CoM velocity at that transition.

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

LIFTOFF_GAP_SUBSTEPS = 4  # an absence run of >= 4 substeps (20 ms) counts as liftoff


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
            "J_pos": jp, "J_neg": jn, "floor_dominant": bool(0.02 > 0.10 * abs(dp)),
            "v_start": v0, "v_end": v1}


def sole_split(fx, a0, a1, dt_sub):
    seg = fx[a0:a1]
    return {"J_pos": float(np.sum(np.maximum(seg, 0.0))) * dt_sub,
            "J_neg": float(np.sum(np.minimum(seg, 0.0))) * dt_sub}


def support_events(present, decimation):
    """Touchdown = first contact-presence substep; liftoff = first absence run of >=
    LIFTOFF_GAP_SUBSTEPS substeps after touchdown (None: never left). Tick = substep // decimation."""
    first = int(np.argmax(present)) if present.any() else None
    if first is None:
        return {"touchdown_tick": None, "liftoff_tick": None}
    liftoff = None
    run = 0
    for k in range(first, len(present)):
        if present[k]:
            run = 0
        else:
            run += 1
            if run >= LIFTOFF_GAP_SUBSTEPS:
                liftoff = k - run + 1  # last substep still in contact
                break
    td = first // decimation
    lo = (liftoff // decimation) if liftoff is not None else None
    return {"touchdown_tick": td, "liftoff_tick": lo}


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
    duck_bodies = sorted(int(b) for b in np.where(model.body_rootid == duck_root)[0])
    M = float(model.body_subtreemass[duck_root])  # whole-duck subtree mass (plan: not trunk mass)
    dt_sub = float(model.opt.timestep)            # plan: use model.opt.timestep
    assert abs(dt_sub - DT / decimation) < 1e-12, (dt_sub, DT, decimation)
    foot_geoms = {}
    for g in range(model.ngeom):
        name = model.geom(g).name
        if "foot" in name:
            side = "left" if "left" in name else ("right" if "right" in name else name)
            foot_geoms[g] = side
    if not foot_geoms:
        raise SystemExit("no foot geoms found in the duck model (expected left/right_foot_collision)")
    del probe

    seeds = [int(s) for s in a.seeds.split(",") if s.strip()]
    ok = True
    for seed in seeds:
        com, fx = [], []
        fx_sole = {"left": [], "right": []}
        present = {"left": [], "right": []}
        metric_hist = []

        def on_substep(m, d, _com=com, _fx=fx, _sole=fx_sole, _pres=present):
            _com.append(float(d.subtree_com[duck_root][0]))
            recs = duck_contact_forces(m, d, duck_bodies)
            _fx.append(sum(float(r["force"][0]) for r in recs))
            per = {"left": 0.0, "right": 0.0}
            seen = {"left": False, "right": False}
            for r in recs:
                side = foot_geoms.get(r["geom1"]) or foot_geoms.get(r["geom2"])
                if side is not None:
                    per[side] += float(r["force"][0])
                    seen[side] = True
            for side in per:
                _sole[side].append(per[side])
                _pres[side].append(seen[side])

        def on_transition(st, term, trunc, _mh=metric_hist):
            _mh.append(float(st[cols["metric"]]))

        rec = replay_one(env_cfg, runner, cols, fell_i, seed,
                         on_transition=on_transition, on_substep=on_substep)
        n_sub = rec["n"] * decimation
        assert len(com) == n_sub and len(fx) == n_sub, (len(com), len(fx), n_sub)
        com_a = np.asarray(com)
        fx_a = np.asarray(fx)
        hit = np.asarray(metric_hist) >= a.bar
        i1_tick = int(np.argmax(hit)) if hit.any() else rec["n"]
        windows = {"launch": (2, max(3, i1_tick * decimation - 1)),
                   "0.40s": (2, min(79, n_sub - 2)),
                   "full": (2, n_sub - 2)}
        print(f"seed {seed}: M={M:.4f} kg (subtree), {rec['n']} ticks, first-meter tick {i1_tick}, "
              f"bar {a.bar} m, dt_sub={dt_sub}")
        for name, (a0, a1) in windows.items():
            g = guard_window(com_a, fx_a, a0, a1, dt_sub, M)
            ok &= g["pass"]
            print(f"  [{name:6s}] dp_x={g['dp_x']:+.4f}  J_x={g['J_x']:+.4f}  eps={g['eps']:+.5f} "
                  f"gate={g['gate']:.4f}  {'PASS' if g['pass'] else 'FAIL'}  rel={g['rel']:.2e}  "
                  f"J+={g['J_pos']:.3f}  J-={g['J_neg']:.3f}  floor_dominant={g['floor_dominant']}")
            for side in ("left", "right"):
                sp = sole_split(np.asarray(fx_sole[side]), a0, a1, dt_sub)
                print(f"           sole-{side:5s} J+={sp['J_pos']:.3f}  J-={sp['J_neg']:.3f}")
        # first_positive_impulse_030_tick: first 20-ms tick whose summed positive sole impulse /
        # mass reaches 0.30 m/s (both feet combined); null if absent
        sole_l = np.asarray(fx_sole["left"])
        sole_r = np.asarray(fx_sole["right"])
        fp = None
        max_dv = 0.0
        for k in range(rec["n"]):
            seg = np.concatenate([sole_l[k * decimation:(k + 1) * decimation],
                                  sole_r[k * decimation:(k + 1) * decimation]])
            dv = float(np.sum(np.maximum(seg, 0.0))) * dt_sub / M
            max_dv = max(max_dv, dv)
            if dv >= 0.30:
                fp = {"tick": k, "t": k * DT, "dv": dv}
                break
        print("  first_positive_impulse_030_tick: "
              + (f"{fp['tick']} (t={fp['t']:.3f} s, dv={fp['dv']:.3f} m/s)" if fp
                 else f"null (max per-tick dv={max_dv:.3f} m/s < 0.30)"))
        sup = {side: support_events(np.asarray(present[side], bool), decimation)
               for side in ("left", "right")}
        transitions = [s["liftoff_tick"] for s in sup.values() if s["liftoff_tick"] is not None]
        first_trans = min(transitions) if transitions else None
        for side, s in sup.items():
            print(f"  support {side:5s}: touchdown tick {s['touchdown_tick']}  "
                  f"liftoff tick {s['liftoff_tick']}")
        if first_trans is not None:
            idx = min(max(first_trans * decimation, 1), n_sub - 2)
            v_tr = (com_a[idx + 1] - com_a[idx - 1]) / (2 * dt_sub)
            print(f"  first support transition: tick {first_trans} (CoM vx ~{v_tr:+.3f} m/s)")
        else:
            print("  first support transition: none within the episode")
        print("  note: no slip claim from force ratio alone (plan Task 1); static/zero-action "
              "checks live in tools/test_e09_launch_replay.py, kept separate from policy findings")
    print("MOMENTUM GUARD:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())