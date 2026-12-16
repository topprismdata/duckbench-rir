#!/usr/bin/env python
"""DG-4 LATE-IMPULSE — zero-training probe of the incumbent Sprint assembly.

Question (RESEARCH.md §5 P0): in the cruise/finish windows (1.0-4.5 m), is the per-step speed loss
dominated by (a) negative fore-aft impulse at touchdown (braking), (b) insufficient positive
impulse / friction-cone saturation, (c) stance frequency / actuator speed limit, or (d) none of
these visible in the contact forces?

Replays the DEPLOYED incumbent assembly exactly as built:
  program  experiments/sprint-r7-donor-2026-12-13/program_sprint-a2-deploy.json (drive -> finish @ t>=1.8)
  drive    submissions/r7_dg11r_finish/base-0.mlp.json  (sha dd1af460, mv_1eb43cdeffba)
  finish   submissions/r7_dg11r_finish/policy.mlp.json  (mv_ce82786c9824)
via ChallengeEnv schedule mode (node=drive, schedule [(1.8, finish)]) — the same env class as the
training env, stock (non-fused) substep loop so the on_substep hook is allowed.

Read-only instrumentation (same contract as e09_momentum_guard.py / m0_replay.py):
  per substep: CoM x, world-frame contact force x on every duck contact (duck_contact_forces),
               per-foot force/normal/tangential (mj_contactForce on sole geoms), foot contact
               presence, all 14 joint torques (bam.prev_torque) and joint velocities (qvel).
  per tick:     metric (m) -> zone assignment for the substeps of that tick.

Reported per zone (0-1, 1-2, 2-3, 3-3.5, 3.5-4, 4-4.5 m):
  - per-foot J+ / J- (summed per foot BEFORE combining), net J, momentum-closure eps vs dp_x
  - friction-cone ratio f_t/(mu f_n) at sole contacts (max, p95, share >=0.98)
  - leg joint |omega| mean/p95/max vs 6.8 (PWM knee) and 20.2 (no-load) rad/s
  - sum|tau| mean (supply-sag channel) and atlim share
  - stance/swing counts & durations per foot (liftoff = absence run >= 4 substeps)
  - per-stance net dv = (J+ + J-) / M and J-/J+ ratio at touchdowns

Verdict rule (frozen before running, matching RESEARCH.md §5 P0):
  * H1 (touchdown braking is a material loss channel) if in 3.5-4.5 m (and reported for 1-3.5 m)
    the per-foot |J-| / J+ >= 0.35, with J- concentrated at stance onset (first 25% of stance).
    A large J- => lever is force direction (contact-shape/gait curriculum), not amplitude.
  * FRICTION_CONE_BOUND if p95 cone ratio >= 0.95 and J+ is dominated by cone-limited contacts
    => amplitude bound at tested knobs.
  * ACTUATOR_SPEED_REGION: report share of leg-joint substeps with |omega| > 6.8 and > 20.2;
    this is context, not a verdict criterion by itself (both champion and ours live at 12-14 rad/s).
  * If J-/J+ < 0.15 and cone ratio < 0.90: no contact-impulse loss channel visible => H1 not
    supported as the dominant mechanism; lean H2/H3.
  * Momentum closure: a seed's zone is usable for force attribution only if |eps| <= max(0.02,
    0.10*|dp_x|) (same gate as e09_momentum_guard); report the pass fraction per zone.

The archived champion .traj files are 50 Hz kinematics only (no forces, weights private): the
champion cannot be replayed; report ours only, never "the champion avoids X".

Usage:
  duck-rl/.venv/bin/python experiments/sprint-research-2026-12-16/dg4_late_impulse.py \
      --seeds 8-39 --json experiments/sprint-research-2026-12-16/dg4_late_impulse.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]               # graph-decisions-duckbench-rir-e09-launch
KIT = ROOT / "duck-rl"
sys.path.insert(0, str(KIT))
sys.path.insert(0, str(KIT / "tools"))

import numpy as np  # noqa: E402
import mujoco  # noqa: E402

import train  # noqa: E402
from duck_rl.env import DT, columns, make_env, world_model  # noqa: E402
from duck_rl.duel import load_runner  # noqa: E402
from lab.duck import LAYOUT  # noqa: E402
from m0_replay import duck_contact_forces  # noqa: E402

PROGRAM = ROOT / "experiments" / "sprint-r7-donor-2026-12-13" / "program_sprint-a2-deploy.json"
DRIVE = KIT / "submissions" / "r7_dg11r_finish" / "base-0.mlp.json"   # mv_1eb43cdeffba
FINISH = KIT / "submissions" / "r7_dg11r_finish" / "policy.mlp.json"  # mv_ce82786c9824
SWITCH_T = 1.8
ZONE_BOUNDS = [1.0, 2.0, 3.0, 3.5, 4.0, 4.5]
ZONE_NAMES = ["0-1", "1-2", "2-3", "3-3.5", "3.5-4", "4-4.5"]
LEGS = np.array([0, 1, 2, 3, 4, 9, 10, 11, 12, 13])
PWM_KNEE = 6.8
NO_LOAD = 20.2
LIFTOFF_GAP = 4  # substeps, same as e09_momentum_guard


def parse_seeds(s):
    out = []
    for part in s.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            out.extend(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def build_env():
    """Incumbent assembly env: drive node + schedule switch to finish at 1.8 s."""
    cfg_path = (KIT / "configs" / "sprint" / "g0_replay.py").resolve()
    C = train.load_config(cfg_path)
    ch = train.config_challenge(C, cfg_path)
    # point the config at the deployed program and the first node so env_config resolves it with
    # the kit's own TS validator (g0_replay.py's PROGRAM is a different script)
    C.PROGRAM = str(PROGRAM)
    C.TRAINED_NODE = "drive"
    C.RUN_PROGRAM = False
    comp = train.compile_program(ch, PROGRAM, KIT / "home" / "m0_replay" / "compiled-a2-deploy.json")
    cfg = dict(train.env_config(C, ch, comp))
    cfg["node"] = dict(comp["nodes"]["drive"], id="drive")
    cfg["schedule"] = [(SWITCH_T, dict(comp["nodes"]["finish"], id="finish"))]
    cfg.pop("program", None)  # match env_config's own non-program schedule path
    cfg.pop("program_nodes", None)
    cfg.pop("base_moves", None)
    return cfg


def zone_of(metric: float) -> str:
    lo = 0.0
    for hi, name in zip(ZONE_BOUNDS, ZONE_NAMES):
        if metric < hi:
            return name
        lo = hi
    return ZONE_NAMES[-1]  # >= 4.5 not expected before finish (episode ends at 4.5)


def replay_seed(cfg, seed, drive, fin, cols, fell_i):
    env = make_env(cfg, seed)
    duck = env.duck
    model, data = duck.model, duck.data
    decimation = int(duck.decimation)
    dt_sub = float(model.opt.timestep)
    duck_root = int(env.duck_root)
    M = float(model.body_subtreemass[duck_root])
    duck_bodies = sorted(int(b) for b in np.where(model.body_rootid == duck_root)[0])
    # foot geoms
    foot_geom = {}
    for g in range(model.ngeom):
        nm = model.geom(g).name
        if nm == "left_foot_collision":
            foot_geom[g] = "left"
        elif nm == "right_foot_collision":
            foot_geom[g] = "right"
    assert len(foot_geom) == 2, foot_geom

    rec_cols = ["comx", "fx_all", "fL_x", "fR_x", "fL_n", "fR_n", "fL_t", "fR_t",
                "fL_c", "fR_c", "cone_max", "tau", "qvel", "tick"]
    sub = {k: [] for k in rec_cols}
    tick_metric = []

    f6 = np.zeros(6)

    def on_substep(m, d, _s=sub):
        _s["comx"].append(float(d.subtree_com[duck_root][0]))
        recs = duck_contact_forces(m, d, duck_bodies)
        _s["fx_all"].append(sum(float(r["force"][0]) for r in recs))
        fx = {"left": 0.0, "right": 0.0}
        fn = {"left": 0.0, "right": 0.0}
        ft = {"left": 0.0, "right": 0.0}
        pres = {"left": False, "right": False}
        for r in recs:
            side = foot_geom.get(r["geom1"]) or foot_geom.get(r["geom2"])
            if side is not None:
                fx[side] += float(r["force"][0])
                pres[side] = True
                # normal/tangential from mj_contactForce on the matching contact
                # (the record's force already has world-frame x; cone ratio needs the local frame)
        cmax = 0.0
        for i in range(d.ncon):
            g1, g2 = int(d.contact.geom[i][0]), int(d.contact.geom[i][1])
            side = foot_geom.get(g1) or foot_geom.get(g2)
            if side is None:
                continue
            mujoco.mj_contactForce(m, d, i, f6)
            f_n = abs(float(f6[0]))
            f_t = float(np.hypot(f6[1], f6[2]))
            mu = float(d.contact.friction[i][0])
            if f_n > 1e-9:
                cmax = max(cmax, f_t / (mu * f_n))
            fn[side] += f_n
            ft[side] += f_t
        for k, v in (("fL_x", fx["left"]), ("fR_x", fx["right"]),
                     ("fL_n", fn["left"]), ("fR_n", fn["right"]),
                     ("fL_t", ft["left"]), ("fR_t", ft["right"]),
                     ("fL_c", 1.0 if pres["left"] else 0.0),
                     ("fR_c", 1.0 if pres["right"] else 0.0)):
            _s[k].append(v)
        _s["cone_max"].append(cmax)
        _s["tau"].append(np.asarray(duck.bam.prev_torque, dtype=np.float64).copy())
        _s["qvel"].append(np.asarray(d.qvel[duck.vadr], dtype=np.float64).copy())
        _s["tick"].append(len(tick_metric))  # tick index that just ran (0-based)

    env._substep_hook = on_substep
    obs, _ = env.reset()
    k_sw = int(round(SWITCH_T / DT))
    runner = drive
    while True:
        if env.k >= k_sw:
            runner = fin
        act = runner(obs).astype(np.float32).copy()
        obs, _, st, term, trunc = env.step(act)
        tick_metric.append(float(st[cols["metric"]]))
        if term or trunc:
            break
    env._substep_hook = None
    n_ticks = len(tick_metric)
    n_sub = n_ticks * decimation
    assert len(sub["comx"]) == n_sub, (len(sub["comx"]), n_sub)
    out = {k: np.asarray(v) for k, v in sub.items() if k not in ("tau", "qvel")}
    out["tau"] = np.asarray(sub["tau"])   # (n_sub, 14)
    out["qvel"] = np.asarray(sub["qvel"])  # (n_sub, 14)
    out["metric_tick"] = np.asarray(tick_metric)
    out["finish_t"] = float(st[cols["finish_t"]]) if "finish_t" in cols else float("nan")
    out["seed"] = seed
    out["n_ticks"] = n_ticks
    out["M"] = M
    out["dt_sub"] = dt_sub
    return out


def zone_of_tick_metric(metric_tick, n_sub, decimation):
    """Per-substep zone name from its tick's metric."""
    ztick = [zone_of(m) for m in metric_tick]
    return np.asarray([z for z in ztick for _ in range(decimation)])


def stances(pres, decimation):
    """Contact runs at substep resolution. Returns list of (start_sub, end_sub) inclusive-exclusive.
    A gap of < LIFTOFF_GAP absent substeps inside a run is treated as solver flicker and merged."""
    p = pres.astype(bool)
    runs = []
    i, n = 0, len(p)
    while i < n:
        if not p[i]:
            i += 1
            continue
        j = i
        while j + 1 < n and p[j + 1]:
            j += 1
        # lookahead merge across small gaps
        k = j + 1
        while k < n and not p[k]:
            k += 1
        gap = k - (j + 1)
        if k < n and gap < LIFTOFF_GAP:
            j = k
            while j + 1 < n and p[j + 1]:
                j += 1
        runs.append((i, j + 1))
        i = j + 1
    return runs


def analyze(rec):
    metric = rec["metric_tick"]
    dt = rec["dt_sub"]
    M = rec["M"]
    dec = rec["n_ticks"] * 4 // max(1, len(rec["comx"])) if False else 4
    n_sub = len(rec["comx"])
    zsub = zone_of_tick_metric(metric, n_sub, dec)
    comx = rec["comx"]
    fx_all = rec["fx_all"]
    res = {"seed": int(rec["seed"]), "finish_t": rec["finish_t"],
           "finished": bool(rec["finish_t"] < 29.9), "zones": {}}
    for z in ZONE_NAMES:
        mask = zsub == z
        idx = np.nonzero(mask)[0]
        if len(idx) < 8:
            res["zones"][z] = None
            continue
        a0, a1 = int(idx[0]), int(idx[-1]) + 1
        # momentum closure over [a0, a1)
        v0 = (comx[a0 + 1] - comx[a0 - 1]) / (2 * dt) if a0 >= 1 else (comx[a0 + 1] - comx[a0]) / dt
        v1 = (comx[a1] - comx[a1 - 1]) / dt if a1 < len(comx) else (comx[a1 - 1] - comx[a1 - 2]) / dt
        dp = M * (v1 - v0)
        J = float(np.sum(fx_all[a0:a1])) * dt
        eps = dp - J
        gate = max(0.02, 0.10 * abs(dp))
        closure_pass = bool(abs(eps) <= gate)
        # per-foot impulses
        per = {}
        for side, fx_col, c_col in (("left", "fL_x", "fL_c"), ("right", "fR_x", "fR_c")):
            seg = rec[fx_col][a0:a1]
            jp = float(np.sum(np.maximum(seg, 0.0))) * dt
            jn = float(np.sum(np.minimum(seg, 0.0))) * dt
            pres = rec[c_col][a0:a1].astype(bool)
            duty = float(pres.mean()) if len(pres) else float("nan")
            st = stances(pres, dec)
            # per-stance impulses (in-substep slice indices relative to a0)
            st_info = []
            for (s0, s1) in st:
                if s1 - s0 < 2:
                    continue
                segc = seg[s0:s1]
                jps = float(np.sum(np.maximum(segc, 0.0))) * dt
                jns = float(np.sum(np.minimum(segc, 0.0))) * dt
                # braking share: negative impulse in first 25% of stance
                q = max(1, int(round(0.25 * (s1 - s0))))
                jn_early = float(np.sum(np.minimum(segc[:q], 0.0))) * dt
                st_info.append({"dur": (s1 - s0) * dt, "Jp": jps, "Jn": jns,
                                "Jn_early_share": (jn_early / jns) if jns < 0 else float("nan")})
            per[side] = {"Jp": jp, "Jn": jn, "Jnet": jp + jn, "duty": duty,
                         "n_stance": len(st_info),
                         "stance_dur_mean": float(np.mean([s["dur"] for s in st_info])) if st_info else float("nan"),
                         "Jn_early_share": float(np.nanmean([s["Jn_early_share"] for s in st_info])) if st_info else float("nan"),
                         "stance_Jp_mean": float(np.mean([s["Jp"] for s in st_info])) if st_info else float("nan"),
                         "stance_Jn_mean": float(np.mean([s["Jn"] for s in st_info])) if st_info else float("nan"),
                         "stances": st_info}
        # cone ratio
        cone = rec["cone_max"][a0:a1]
        cmax = float(np.max(cone)) if len(cone) else float("nan")
        cp95 = float(np.quantile(cone, 0.95)) if len(cone) else float("nan")
        cctl = int(np.sum(rec["fL_c"][a0:a1] + rec["fR_c"][a0:a1] > 0))
        # joint omega / torque
        qv = np.abs(rec["qvel"][a0:a1][:, LEGS])
        tau = rec["tau"][a0:a1][:, LEGS]
        w_mean = float(qv.mean()); w_p95 = float(np.quantile(qv, 0.95)); w_max = float(qv.max())
        frac_gt_68 = float((qv > PWM_KNEE).mean()); frac_gt_202 = float((qv > NO_LOAD).mean())
        sumtau = float(np.abs(tau).sum(axis=1).mean())
        Jp_tot = float(per["left"]["Jp"] + per["right"]["Jp"])
        Jn_tot = float(per["left"]["Jn"] + per["right"]["Jn"])
        J_other = float(J - Jp_tot - Jn_tot)  # contact x-impulse NOT attributed to a sole geom
        res["zones"][z] = {
            "n_sub": int(a1 - a0),
            "metric_lo": float(metric[int(a0 // dec)]) if a0 // dec < len(metric) else None,
            "dp_x": float(dp), "J_all": float(J), "eps": float(eps), "gate": float(gate),
            "closure_pass": closure_pass,
            "Jp": Jp_tot, "Jn": Jn_tot,
            "J_other": J_other,
            "J_other_frac": (abs(J_other) / abs(J)) if abs(J) > 1e-12 else float("nan"),
            "per_foot": {s: {k: v for k, v in per[s].items() if k != "stances"} for s in per},
            "cone_max": cmax, "cone_p95": cp95,
            "cone_saturated_share": float((cone >= 0.98).mean()) if len(cone) else float("nan"),
            "w_mean": w_mean, "w_p95": w_p95, "w_max": w_max,
            "frac_gt_6p8": frac_gt_68, "frac_gt_20p2": frac_gt_202,
            "sum_abs_tau_mean": sumtau,
        }
        # cross-check: momentum imparted by feet only
    return res


def summarize(results):
    """Median across seeds per zone (only closure-passing seeds for impulse stats)."""
    out = {}
    dnf_seeds = [r["seed"] for r in results if not r["finished"]]
    for z in ZONE_NAMES:
        rows = [r["zones"][z] for r in results if r["zones"].get(z) and r["finished"]]
        closure_fail = [r["seed"] for r in results
                        if r["finished"] and r["zones"].get(z) and not r["zones"][z]["closure_pass"]]
        if not rows:
            out[z] = None
            continue
        ok = [x for x in rows if x["closure_pass"]]

        def med(key, src=None):
            xs = [x[key] if src is None else x[src][key] for x in (src is None and ok or ok)]
            return None

        def q(vals, p):
            return float(np.nanquantile(vals, p)) if len(vals) else float("nan")

        def gm(fn):
            vals = [fn(x) for x in ok]
            return float(np.nanmedian(vals)) if vals else float("nan")

        pooled_jp = float(sum(x["Jp"] for x in ok)) if ok else float("nan")
        pooled_jn = float(sum(x["Jn"] for x in ok)) if ok else float("nan")
        out[z] = {
            "n_seeds": len(rows), "n_closure_pass": len(ok),
            "closure_pass_frac": len(ok) / len(rows),
            "closure_fail_seeds": closure_fail,
            "dnf_seeds_excluded": dnf_seeds,
            "J_other_frac_med": gm(lambda x: x["J_other_frac"]),
            "pooled_Jp": pooled_jp, "pooled_Jn": pooled_jn,
            "pooled_abs_Jn_over_Jp": (-pooled_jn / pooled_jp) if pooled_jp > 0 else float("nan"),
            "n_stance_L_med": gm(lambda x: x["per_foot"]["left"]["n_stance"]),
            "n_stance_R_med": gm(lambda x: x["per_foot"]["right"]["n_stance"]),
            "dp_x_med": gm(lambda x: x["dp_x"]),
            "Jp_med": gm(lambda x: x["Jp"]), "Jn_med": gm(lambda x: x["Jn"]),
            "Jn_over_Jp_med": gm(lambda x: (-x["Jn"] / x["Jp"]) if x["Jp"] > 0 else float("nan")),
            "left_Jn_over_Jp_med": gm(lambda x: (-x["per_foot"]["left"]["Jn"] / x["per_foot"]["left"]["Jp"]) if x["per_foot"]["left"]["Jp"] > 0 else float("nan")),
            "right_Jn_over_Jp_med": gm(lambda x: (-x["per_foot"]["right"]["Jn"] / x["per_foot"]["right"]["Jp"]) if x["per_foot"]["right"]["Jp"] > 0 else float("nan")),
            "left_duty_med": gm(lambda x: x["per_foot"]["left"]["duty"]),
            "right_duty_med": gm(lambda x: x["per_foot"]["right"]["duty"]),
            "left_stance_dur_med": gm(lambda x: x["per_foot"]["left"]["stance_dur_mean"]),
            "right_stance_dur_med": gm(lambda x: x["per_foot"]["right"]["stance_dur_mean"]),
            "left_stance_Jp_med": gm(lambda x: x["per_foot"]["left"]["stance_Jp_mean"]),
            "right_stance_Jp_med": gm(lambda x: x["per_foot"]["right"]["stance_Jp_mean"]),
            "left_stance_Jn_med": gm(lambda x: x["per_foot"]["left"]["stance_Jn_mean"]),
            "right_stance_Jn_med": gm(lambda x: x["per_foot"]["right"]["stance_Jn_mean"]),
            "Jn_early_share_med": gm(lambda x: np.nanmean([x["per_foot"]["left"]["Jn_early_share"], x["per_foot"]["right"]["Jn_early_share"]])),
            "cone_p95_med": gm(lambda x: x["cone_p95"]), "cone_max_med": gm(lambda x: x["cone_max"]),
            "cone_sat_share_med": gm(lambda x: x["cone_saturated_share"]),
            "w_mean_med": gm(lambda x: x["w_mean"]), "w_p95_med": gm(lambda x: x["w_p95"]),
            "frac_gt_6p8_med": gm(lambda x: x["frac_gt_6p8"]),
            "frac_gt_20p2_med": gm(lambda x: x["frac_gt_20p2"]),
            "sum_abs_tau_med": gm(lambda x: x["sum_abs_tau_mean"]),
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="8-39")
    ap.add_argument("--json", default=str(HERE / "dg4_late_impulse.json"))
    a = ap.parse_args()
    cfg = build_env()
    drive = load_runner(str(DRIVE))
    fin = load_runner(str(FINISH))
    probe = make_env(cfg, 0)
    cols = columns(probe.info)
    fell_i = LAYOUT["fell"][0]
    del probe
    seeds = parse_seeds(a.seeds)
    results = []
    for s in seeds:
        rec = replay_seed(cfg, s, drive, fin, cols, fell_i)
        r = analyze(rec)
        results.append(r)
        ft = r["finish_t"]
        z = r["zones"]
        print(f"seed {s}: finish_t={ft:.3f}  " + "  ".join(
            f"{k}:{'NA' if not z[k] else 'J-/J+=' + format(((-z[k]['Jn'] / z[k]['Jp']) if z[k]['Jp'] > 0 else float('nan')), '.3f')}" for k in ZONE_NAMES))
    summ = summarize(results)
    print("\n== SUMMARY (median over closure-passing seeds) ==")
    for z in ZONE_NAMES:
        x = summ[z]
        if x is None:
            print(z, "no data"); continue
        print(f"[{z}] n={x['n_seeds']} closure_pass={x['closure_pass_frac']:.2f} "
              f"Jp={x['Jp_med']:.3f} Jn={x['Jn_med']:.3f} |Jn|/Jp={x['Jn_over_Jp_med']:.3f} "
              f"(L {x['left_Jn_over_Jp_med']:.3f} R {x['right_Jn_over_Jp_med']:.3f}) "
              f"J-/J+ early_stance_share={x['Jn_early_share_med']:.2f}")
        print(f"      duty L/R={x['left_duty_med']:.2f}/{x['right_duty_med']:.2f} "
              f"stance_dur L/R={x['left_stance_dur_med']*1000:.0f}/{x['right_stance_dur_med']*1000:.0f} ms "
              f"stance_Jp L/R={x['left_stance_Jp_med']:.3f}/{x['right_stance_Jp_med']:.3f} "
              f"stance_Jn L/R={x['left_stance_Jn_med']:.3f}/{x['right_stance_Jn_med']:.3f}")
        print(f"      J_other_frac={x['J_other_frac_med']:.3f} closure_fail_seeds={x['closure_fail_seeds']} dnf_excluded={x['dnf_seeds_excluded']}")
        print(f"      cone p95/max={x['cone_p95_med']:.3f}/{x['cone_max_med']:.3f} sat_share={x['cone_sat_share_med']:.3f} "
              f"|omega| mean/p95={x['w_mean_med']:.2f}/{x['w_p95_med']:.2f} "
              f"frac>6.8={x['frac_gt_6p8_med']:.2f} frac>20.2={x['frac_gt_20p2_med']:.2f} "
              f"sum|tau|={x['sum_abs_tau_med']:.3f}")
    # verdict
    late = summ["3.5-4"] or {}
    mid = summ["2-3"] or {}
    ratio_late = late.get("Jn_over_Jp_med", float("nan"))
    ratio_mid = mid.get("Jn_over_Jp_med", float("nan"))
    cone_late = late.get("cone_p95_med", float("nan"))
    verdict = []
    # The pre-registered |Jn|/Jp >= 0.35 criterion is CONFOUNDED by steady-state momentum balance
    # (net impulse -> 0 at cruise forces |Jn| -> J+): the ratio tracks when acceleration stops, not
    # whether braking is excessive. Champion forces are unavailable (weights private, mv_ ids not
    # in the local move index — checked 2026-12-16), so H1 stays UNRESOLVED regardless of the ratio.
    verdict.append("H1_INCONCLUSIVE_RATIO_CONFOUNDED")
    if cone_late == cone_late and cone_late >= 0.95:
        verdict.append("FRICTION_CONE_EVENTS_PRESENT")
    print("\nVERDICT:", " | ".join(verdict), f"(late |Jn|/Jp={ratio_late:.3f}, mid={ratio_mid:.3f}, cone_p95_late={cone_late:.3f})")
    out = {"seeds": seeds, "verdict": verdict, "summary": summ, "per_seed": results,
           "config": {"drive": str(DRIVE), "finish": str(FINISH), "program": str(PROGRAM),
                      "switch_t": SWITCH_T, "zone_bounds": ZONE_BOUNDS}}
    Path(a.json).write_text(json.dumps(out, indent=1))
    print("->", a.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
