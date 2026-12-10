"""M0 physical loss decomposition (GPT review 2026-12-09, action M0): replay a submission's policy in the
training env (same MuJoCo physics as TS, full per-step telemetry) and print where the time goes.

Per episode it records: t, trunk x/y, up32, metric (TS UprightWindowMax mirror), dmetric, dist (raw
projected progress), fell, finish_t, atlim (leg servo current-limit saturation), copper (leg I2R loss, W),
mech (leg positive mechanical power, W). Aggregates over seeds:
  - split times at the four review zones (0-1 m start, 1-2 m accel, 2-3.5 m cruise, 3.5-bar m
    finish). The boundaries come from ZONES below and from zone_splits' bounds [1.0, 2.0, 3.5,
    bar]; the CODE is authoritative and this list used to say "2-4.5 m cruise, 4.5-bar m finish",
    which contradicted it and mislabelled a fall recorded at 3.589 m as cruise (it is finish).
  - mean vx per zone (dmetric/dt between zone boundaries)
  - fall events with t and position (F0 window extraction)
  - upright-window stall: metric progress lost while tilt >= 32 deg

    uv run python tools/m0_replay.py --submission submissions/r38_sprint_sn3 --config configs/sprint/sn_chain.py \
        --seeds 8-39 [--json out.json]

Python-env numbers (not the TS sim's): same physics, for localizing loss, not for scoring.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
import mujoco  # noqa: E402

import train  # noqa: E402
from duck_rl.duel import load_runner  # noqa: E402
from duck_rl.env import DT, columns, make_env  # noqa: E402
from lab.duck import LAYOUT  # noqa: E402

ZONES = [(0.0, 1.0), (1.0, 2.0), (2.0, 3.5), (3.5, None)]  # real track: torso_reach finish line = 4.5 m (info finish.metric_at_least); None = to the bar
ZONE_NAMES = ["start", "accel", "cruise", "finish"]


def zone_at(metric: float, zones=None) -> str:
    """Which zone a distance falls in, by this file's own axis (ZONES).

    Zone labels are NEVER assigned by proximity: the boundaries above decide the bucket, and a
    distance just past 3.5 m is 'finish', not 'cruise'. The last zone runs to the bar (None upper
    bound). A distance outside the axis is reported as 'unknown' rather than silently bucketed.
    """
    zones = ZONES if zones is None else zones
    for (lo, hi), name in zip(zones, ZONE_NAMES):
        if metric >= lo and (hi is None or metric < hi):
            return name
    return "unknown"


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


def replay_one(env_cfg, runner, cols, fell_i, seed: int, scale_cur: float = 1.0, *,
               on_transition=None, on_substep=None, action_filter=None) -> dict:
    """Replay one seed with full per-step telemetry. Optional read-only instrumentation hooks
    (design v2 Task 1 / BLK-03): on_transition(st, term, trunc) after every 50-Hz tick;
    on_substep(model, data) after every physics substep of the stock loop. A fused env hides
    substeps, so on_substep on one is refused (ValueError). Hooks must not mutate env state:
    the recorded fields are identical with or without them. action_filter(tick, raw_action) ->
    ndarray receives the zero-based tick and the current 14-vector policy action; its return is
    what gets stepped (frozen plan Task 1 interface; the caller copies raw only if retaining)."""
    env = make_env(env_cfg, seed)
    world = getattr(env, "world", env)  # DuelEnv: the inner world owns the substep loop; solo: env itself
    if on_substep is not None:
        if getattr(world, "_fused", None) is not None:
            raise ValueError("on_substep needs the stock substep loop; a fused env (duck_rl/fused.py) "
                             "hides the substeps — build it with fused=False")
        world._substep_hook = on_substep
    obs, _ = env.reset()
    if scale_cur != 1.0:
        # torque ablation: widen the firmware current limit P[5]. Must be applied AFTER reset — reset does
        # `P[:] = self._P0`. The plant recomputes span = R*max_cur/vin and tlim = kt*max_cur*0.999 every
        # substep, so no other cached state needs touching.
        env.duck.bam.P[5] *= scale_cur
    act = np.zeros(14, np.float32)
    rows = []
    k = 0
    while True:
        runner.run(obs, act)
        stepped = action_filter(k, act) if action_filter is not None else act
        obs, _, st, term, trunc = env.step(stepped.copy())
        k += 1
        if on_transition is not None:
            on_transition(st, term, trunc)
        rows.append((
            k * DT,
            float(st[cols["x"]]), float(st[cols["y"]]),
            float(st[cols["up32"]]),
            float(st[cols["metric"]]), float(st[cols["dmetric"]]),
            float(st[cols["dist"]]),
            float(st[fell_i]),
            float(st[cols["finish_t"]]) if "finish_t" in cols else float("nan"),
            float(st[cols["atlim"]]),
            float(st[cols["copper"]]),
            float(st[cols["mech"]]),
            float(st[LAYOUT["height"][0]]),
            float(st[LAYOUT["lin_vel"][0] + 2]),
            float(st[LAYOUT["lin_vel"][0] + 1]),
        ))
        if term or trunc:
            break
    a = np.array(rows)
    return {"seed": seed, "t": a[:, 0], "x": a[:, 1], "y": a[:, 2], "up32": a[:, 3],
            "metric": a[:, 4], "dmetric": a[:, 5], "dist": a[:, 6], "fell": a[:, 7],
            "finish_t": a[:, 8], "atlim": a[:, 9], "copper": a[:, 10], "mech": a[:, 11],
            "height": a[:, 12], "vz": a[:, 13], "vy": a[:, 14], "n": len(rows)}


def duck_contact_forces(model, data, duck_bodyids):
    """World-frame contact forces acting on the duck's bodies (design v2 Task 1 / R5 §5.1).

    One dict per external contact of a duck body: {duck_body, env_body, geom1, geom2, force, pos,
    frame}. `force` is the world-frame force ACTING ON THE DUCK BODY: mj_contactForce gives the
    contact-frame force f (result[:3]); with R = data.contact[i].frame.reshape(3, 3), R.T @ f is
    the world force on the geom2 body, and the geom1 body gets the negation (calibrated on
    MuJoCo 3.14.0: a resting ball's contact reads +m*g on the ball side; see
    tools/test_e09_launch_replay.py). Duck-duck internal self-contacts (both sides duck) and
    duck-free pairs are excluded; there is no geom-type filtering — every external contact of a
    duck body counts, non-foot contacts included.
    """
    duck_bodyids = {int(b) for b in duck_bodyids}
    out = []
    res = np.zeros(6)
    for i in range(data.ncon):
        c = data.contact[i]
        g1, g2 = int(c.geom1), int(c.geom2)
        b1, b2 = int(model.geom_bodyid[g1]), int(model.geom_bodyid[g2])
        duck_is_g2, duck_is_g1 = b2 in duck_bodyids, b1 in duck_bodyids
        if duck_is_g2 == duck_is_g1:  # both duck (internal self-contact) or neither (env-env)
            continue
        mujoco.mj_contactForce(model, data, i, res)
        f = np.asarray(c.frame).reshape(3, 3).T @ res[:3]
        if duck_is_g1:
            f = -f  # the pair force acts on geom2; the duck side gets the negation
        out.append({"duck_body": b2 if duck_is_g2 else b1,
                    "env_body": b1 if duck_is_g2 else b2,
                    "geom1": g1, "geom2": g2, "force": f,
                    "pos": np.asarray(c.pos).copy(),
                    "frame": np.asarray(c.frame).reshape(3, 3).copy()})
    return out


def first_meter_bracket(rec: dict, bar: float) -> dict:
    """The tick pair bracketing the first crossing of `bar` metres — the original first-meter
    criterion kept verbatim (design v2 Task 1). prev = the last tick below the bar, cross = the
    first tick at/above it; t_at = cross's time."""
    metric, t = rec["metric"], rec["t"]
    hit = metric >= bar
    if not hit.any():
        raise ValueError(f"metric never reached {bar} m in {rec['n']} ticks")
    i = int(np.argmax(hit))
    if i == 0:
        raise ValueError("metric already >= bar at the first tick: no crossing bracket in this episode")
    return {"i": i,
            "prev": {"metric": float(metric[i - 1]), "t": float(t[i - 1])},
            "cross": {"metric": float(metric[i]), "t": float(t[i])},
            "t_at": float(t[i])}


def zone_splits(rec: dict, bar: float) -> dict:
    """Split time at each zone boundary (first t whose metric >= boundary; metric = scored progress)."""
    t, metric = rec["t"], rec["metric"]
    bounds = [1.0, 2.0, 3.5, bar]
    out = {}
    prev_t = 0.0
    for name, b in zip(ZONE_NAMES, bounds):
        idx = np.argmax(metric >= b) if (metric >= b).any() else len(t) - 1
        tt = float(t[idx]) if (metric >= b).any() else float("nan")
        out[name] = {"boundary_m": b, "t_at": tt, "zone_s": tt - prev_t if tt == tt else float("nan")}
        prev_t = tt if tt == tt else prev_t
    out["total_t"] = float(t[-1])
    ft = float(rec["finish_t"][-1])  # last row: finish time once finished, else the miss value (30 s)
    out["finished"] = bool(ft < 29.9)
    return out


def zone_mean(rec: dict, bar: float, key: str) -> dict:
    """Mean of a per-tick telemetry column (key: atlim/copper/mech) inside each zone."""
    metric, col = rec["metric"], rec[key]
    bounds = [1.0, 2.0, 3.5, bar]
    out = {}
    prev_idx = 0
    for name, b in zip(ZONE_NAMES, bounds):
        hit = metric >= b
        idx = int(np.argmax(hit)) if hit.any() else len(metric) - 1
        out[name] = float(np.mean(col[prev_idx:idx + 1])) if idx >= prev_idx else float("nan")
        prev_idx = idx + 1
    return out


def zone_bob(rec: dict, bar: float) -> dict:
    """Trunk height oscillation and vertical/lateral speed per zone: mechanical energy spent bouncing or
    swerving instead of going forward (a forward-only gait keeps h_std and vz_rms small)."""
    metric = rec["metric"]
    bounds = [1.0, 2.0, 3.5, bar]
    out = {}
    prev_idx = 0
    for name, b in zip(ZONE_NAMES, bounds):
        hit = metric >= b
        idx = int(np.argmax(hit)) if hit.any() else len(metric) - 1
        sl = slice(prev_idx, idx + 1)
        h, vz, vy = rec["height"][sl], rec["vz"][sl], rec["vy"][sl]
        out[name] = {"h_mean": float(np.mean(h)) if len(h) else float("nan"),
                     "h_std": float(np.std(h)) if len(h) else float("nan"),
                     "vz_rms": float(np.sqrt(np.mean(vz * vz))) if len(vz) else float("nan"),
                     "vy_rms": float(np.sqrt(np.mean(vy * vy))) if len(vy) else float("nan")}
        prev_idx = idx + 1
    return out


def zone_speeds(rec: dict, bar: float) -> dict:
    """Mean vx (dmetric/dt) inside each zone, by metric level."""
    t, metric = rec["t"], rec["metric"]
    bounds = [0.0, 1.0, 2.0, 3.5, bar]
    out = {}
    for name, (lo, hi) in zip(ZONE_NAMES, zip(bounds[:-1], bounds[1:])):
        m = (metric >= lo) & (metric < hi)
        if m.sum() < 2:
            out[name] = float("nan")
            continue
        # speed = distance covered / time spent in zone
        dt = t[m][-1] - t[m][0]
        out[name] = float((hi - lo) / dt) if dt > 0 else float("nan")
    return out


def stall_stats(rec: dict) -> dict:
    """Metric progress lost to non-upright windows: sum of dmetric that did NOT count because up32=0 rows
    break the 25-row upright window. Approximation: metric growth rate while up32=1 vs up32=0."""
    t, metric, up = rec["t"], rec["metric"], rec["up32"]
    grew = metric[1:] - metric[:-1]
    up_now = up[1:] > 0.5
    return {
        "t_not_upright_s": float(t[up <= 0.5].sum() * DT) if len(t) else 0.0,
        "share_not_upright": float((up <= 0.5).mean()),
        "dmetric_rate_upright": float(grew[up_now].mean() / DT) if (up_now & (grew != 0)).any() else 0.0,
        "dmetric_rate_notupright": float(grew[~up_now].mean() / DT) if (~up_now & (grew != 0)).any() else 0.0,
    }


def fall_events(rec: dict) -> list[dict]:
    idx = np.where(rec["fell"] > 0.5)[0]
    return [{"t": float(rec["t"][i]), "dist": float(rec["dist"][i]), "x": float(rec["x"][i]), "y": float(rec["y"][i])}
            for i in idx[:3]]  # first fall only (episode ends on fall)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--submission", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--seeds", default="8-39")
    ap.add_argument("--json", default=None)
    ap.add_argument("--scale-cur", type=float, default=1.0,
                    help="torque ablation: multiply the firmware current limit (max_cur, P[5]); 1.0 = as trained")
    ap.add_argument("--program", default=None,
                    help="override the config's PROGRAM (a duck-program/2 JSON path): the command the policy observes")
    a = ap.parse_args()

    cfg_path = Path(a.config).resolve()
    cfg_mod = train.load_config(cfg_path)
    if callable(getattr(cfg_mod, "after_set", None)):
        cfg_mod.after_set()
    challenge = train.config_challenge(cfg_mod, cfg_path)
    prog_path = train.resolve(a.program or cfg_mod.PROGRAM)
    compiled = train.compile_program(challenge, prog_path,
                                     HERE / "home" / "m0_replay" / f"compiled-{Path(prog_path).stem}.json")
    env_cfg = train.env_config(cfg_mod, challenge, compiled)
    runner = load_runner((Path(a.submission) / "policy.mlp.json").resolve())

    probe = make_env(env_cfg, 0)
    cols = columns(probe.info)
    fell_i = LAYOUT["fell"][0]
    bar = float((probe.info.get("finish") or probe.info.get("success") or {}).get("metric_at_least", float("nan")))
    del probe

    seeds = parse_seeds(a.seeds)
    recs = [replay_one(env_cfg, runner, cols, fell_i, s, a.scale_cur) for s in seeds]

    # aggregate
    splits = [zone_splits(r, bar) for r in recs]
    speeds = [zone_speeds(r, bar) for r in recs]
    stalls = [stall_stats(r) for r in recs]
    falls = [fall_events(r) for r in recs]
    atlims = [zone_mean(r, bar, "atlim") for r in recs]
    coppers = [zone_mean(r, bar, "copper") for r in recs]
    mechs = [zone_mean(r, bar, "mech") for r in recs]
    bobs = [zone_bob(r, bar) for r in recs]

    fin = [s for s in splits if s["finished"]]
    print(f"{a.submission}: {len(recs)} seeds, bar {bar:.2f} m, scale_cur {a.scale_cur:g}, finished {len(fin)}/{len(recs)}")
    hdr = f"{'zone':<8}{'bound':>7}{'t_at mean':>11}{'zone_s mean':>12}{'vx mean':>9}"
    print(hdr)
    for i, name in enumerate(ZONE_NAMES):
        ta = np.mean([s[name]["t_at"] for s in fin]) if fin else float("nan")
        zs = np.mean([s[name]["zone_s"] for s in fin]) if fin else float("nan")
        vx = np.nanmean([sp[name] for sp in speeds])
        b = ZONES[i][1] if ZONES[i][1] else bar
        print(f"{name:<8}{b:>7.2f}{ta:>11.3f}{zs:>12.3f}{vx:>9.3f}")
    tot = np.mean([s["total_t"] for s in fin]) if fin else float("nan")
    print(f"{'total':<8}{'':>7}{tot:>11.3f}")
    nf = sum(1 for f in falls if f)
    print(f"falls: {nf}/{len(recs)} seeds; share_not_upright mean {np.mean([s['share_not_upright'] for s in stalls]):.3f}")
    print(f"  dmetric rate upright {np.mean([s['dmetric_rate_upright'] for s in stalls]):.2f} m/s vs not-upright "
          f"{np.mean([s['dmetric_rate_notupright'] for s in stalls]):.2f} m/s")
    print("atlim / copper / mech by zone (leg servo saturation, I2R loss W, mech power W):")
    for name in ZONE_NAMES:
        al = np.nanmean([x[name] for x in atlims])
        cu = np.nanmean([x[name] for x in coppers])
        me = np.nanmean([x[name] for x in mechs])
        print(f"  {name:<8} atlim {al:.3f}  copper {cu:6.2f}  mech {me:6.2f}  mech/copper {me / cu if cu > 0 else float('nan'):.3f}")
    print("bob by zone (trunk height std m, |vz| rms m/s, |vy| rms m/s):")
    for name in ZONE_NAMES:
        hs = np.nanmean([x[name]["h_std"] for x in bobs])
        vz = np.nanmean([x[name]["vz_rms"] for x in bobs])
        vy = np.nanmean([x[name]["vy_rms"] for x in bobs])
        print(f"  {name:<8} h_std {hs:.4f}  vz_rms {vz:.3f}  vy_rms {vy:.3f}")

    if a.json:
        out = {"bar": bar, "seeds": seeds, "scale_cur": a.scale_cur,
               "episodes": [{"seed": r["seed"], "n": r["n"], "splits": s, "speeds": sp, "stall": st, "falls": f,
                             "atlim": al, "copper": cu, "mech": me, "bob": bo}
                            for r, s, sp, st, f, al, cu, me, bo in zip(recs, splits, speeds, stalls, falls,
                                                                       atlims, coppers, mechs, bobs)]}
        Path(a.json).write_text(json.dumps(out, indent=1))
        print(f"-> {a.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
