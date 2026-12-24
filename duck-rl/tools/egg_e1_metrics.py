#!/usr/bin/env python3
"""Egg Run offline telemetry from saved TS match runs (duckbench simulate --opponent <file>).

Zero training: reads a TS run dir (run.json + episode-N.traj), replays the episode's qpos rows through the Python
DuelWorld (the same judge/program runtime as tools/egg_parity.py), and computes per-episode telemetry for the learner
(side A = the submission):
  effective_vx        per-row policy command vx (obs[48] = program feed if present, else raw command)
  actual_forward_vx   per-row trunk dx/dt (mean over the learner's active go/walk rows)
  t_25/t_50/t_75      first row reaching 25/50/75% of the course (x0 -> finish_x), null = censored
  t_finish            learner line-cross time only when TS decided finished_first with side a winning; else null
  finish_by_deadline  t_finish != null and not cracked (censored = null finish, never imputed)
  egg_off_p50/p95/max per-episode distribution of judge egg_off at program ticks up to the decision row
  crack_time/position egg crack row t / learner x,y and distance_remaining
  rival_finish_learner_distance_remaining  (house opponents) learner finish_x - x at rival's finish decision row

CLI:
  python tools/egg_e1_metrics.py RUN_DIR [RUN_DIR...] --out OUT.json [--label NAME]
Aggregate metrics are computed by summarize_runs (used by E1/E2 drivers).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tools"))
import duck_rl  # noqa: E402
from duck_rl.duel import DuelWorld  # noqa: E402
from duck_rl.duel_env import opponent_spec  # noqa: E402
from egg_parity import TRAJ_HEADER, read_traj  # noqa: E402

TAUS = [4.80, 4.65, 4.55, 4.45, 4.30]


def _pct(vals, q):
    v = np.asarray(vals, float)
    if v.size == 0:
        return None
    return float(np.percentile(v, q))


def replay_episode(run: dict, run_dir: Path, ep: dict, record_signals: bool = False) -> dict:
    """Replay one saved episode; returns learner-side telemetry from the Python judge/program runtime."""
    frames = read_traj(run_dir / ep["traj_file"])
    fm = run["match"]["frames"]
    nq, extra = int(fm["nq"]), int(fm["extra"])
    assert frames.shape[1] == nq + extra, (frames.shape, nq, extra)
    rows = [r[:nq].astype(np.float64) for r in frames]
    duck_adr = [int(a) for a in fm["duck_qpos_adr"]]
    w = DuelWorld(challenge=run["challenge"]["id"])
    for side in (0, 1):
        f = Path(run["match"]["sides"]["ab"[side]]["file"])
        w.set_side(side, opponent_spec(f, run["challenge"]["id"]))
    key = duck_rl.load_info(run["challenge"]["id"])["challenge"]
    from duck_rl.prng import rng_key
    label = f"{rng_key(key)}:{int(run['challenge']['version'])}:{int(ep['seed'])}"
    swapped = bool(ep["swapped"])
    w._begin(label, swapped, True)
    d, row = w.d, w.row
    judge = w.judge
    slot_a = w.slot_of[0]
    p_a = w.programs[slot_a]
    finish_x = float(judge.finish_x)
    x0 = float(rows[0][duck_adr[slot_a]])
    t_dec = float(ep["end"]["t"])
    k_dec = max(0, min(len(rows) - 1, int(round(t_dec * 50))))
    rec = []
    for r, q in enumerate(rows):
        d.qpos[:] = q
        d.qvel[:] = 0.0
        w.k = r
        w.rec_qpos[r:] = [d.qpos.copy()]
        row = w._observe()
        xa, ya = float(q[duck_adr[slot_a]]), float(q[duck_adr[slot_a] + 1])
        raw = {
            "k": r, "t": r / 50.0, "x": xa, "y": ya,
            "node": p_a.node_name, "skill": p_a.layer.running,
            "cmd_vx": float(p_a.command[0]), "cmd_wz": float(p_a.command[2]),
            "egg_off": float(judge.egg_sense[slot_a][2]),
            "egg_dx": float(judge.egg_sense[slot_a][0]),
            "egg_dy": float(judge.egg_sense[slot_a][1]),
            "egg_spilled": bool(judge.egg_spilled[slot_a]),
            "signal_tick": bool(p_a.signals is not None and r % 5 == 0),
            "reason": row.reason, "decided": bool(row.decided),
        }
        if record_signals:
            raw["signals"] = dict(p_a.signals) if p_a.signals is not None else None
        rec.append(raw)
        if row.stopped:
            break
    # limit to decision row (the tail rows after a decision are not part of the race)
    rec_race = [z for z in rec if z["k"] <= k_dec]
    if not rec_race:
        rec_race = rec

    xs = np.array([z["x"] for z in rec_race])
    ts = np.array([z["t"] for z in rec_race])
    active = [z for z in rec_race if z["t"] > 0.1 and z["node"] == "go" and not z["decided"]]
    if not active:
        active = [z for z in rec_race if z["t"] > 0.1 and not z["decided"]] or rec_race
    cmd = np.array([z["cmd_vx"] for z in active])
    # actual forward velocity from rows (dx/dt), only rows where the learner walked (after init; t>0.1)
    dx = np.diff(xs) / np.diff(ts) if len(xs) > 1 else np.array([])
    go_mask = ts[1:] > 0.1 if len(ts) > 1 else np.array([], bool)
    act_vx = dx[go_mask] if len(dx) else dx
    egg = np.array([z["egg_off"] for z in rec_race])
    egg_sig = np.array([z["egg_off"] for z in rec_race if z["signal_tick"]]) if any(z["signal_tick"] for z in rec_race) else egg
    # phase progress
    denom = finish_x - x0
    frac = (xs - x0) / denom if denom != 0 else np.zeros_like(xs)
    phases = {}
    for name, lvl in (("t_25", 0.25), ("t_50", 0.50), ("t_75", 0.75)):
        hit = np.nonzero(frac >= lvl)[0]
        phases[name] = None if len(hit) == 0 else float(ts[hit[0]])
    ts_reason = ep["end"]["reason"]
    ts_winner = ep.get("winner")
    is_finished_first = ts_reason == "finished_first" and ts_winner == "a"
    is_cracked = ts_reason == "cracked" or "cracked" in str(ts_reason)
    # the learner cracked even if the opponent won by rival finishing? judge egg_spilled tells
    learner_cracked = bool(judge.egg_spilled[slot_a]) or (is_cracked and ts_winner == "a")
    t_finish = float(t_dec) if is_finished_first else None
    finish_by_deadline = bool(t_finish is not None and t_finish <= 25.0 and not learner_cracked)
    crack_time = None
    crack_pos = None
    if learner_cracked:
        if is_cracked:
            crack_time = float(t_dec)
        else:
            # crack latched at some row <= decision; find first row egg_spilled
            hit = [z for z in rec_race if z["egg_spilled"]]
            if hit:
                crack_time = float(hit[0]["t"])
        zc = [z for z in rec_race if crack_time is not None and abs(z["t"] - crack_time) <= 0.011]
        if zc:
            crack_pos = {"x": zc[0]["x"], "y": zc[0]["y"], "distance_remaining": finish_x - zc[0]["x"]}
        else:
            crack_pos = {"x": rec_race[-1]["x"], "y": rec_race[-1]["y"],
                         "distance_remaining": finish_x - rec_race[-1]["x"]}
    rival_finish_dist = None
    if ts_reason == "finished_first" and ts_winner == "b":
        rival_finish_dist = float(finish_x - rec_race[-1]["x"])
    # egg_off peak in 0.25 s before crack
    egg_peak_pre_crack = None
    if crack_time is not None:
        pre = [z["egg_off"] for z in rec_race if crack_time - 0.25 <= z["t"] < crack_time - 1e-9]
        egg_peak_pre_crack = float(max(pre)) if pre else None

    return {
        "seed": int(ep["seed"]), "ordinal": int(ep["ordinal"]), "swapped": swapped,
        "termination_reason": ts_reason, "winner": ts_winner, "t_end": float(t_dec),
        "finish_x": finish_x, "x0": x0,
        "effective_vx": {"min": float(cmd.min()), "max": float(cmd.max()), "mean": float(cmd.mean()),
                         "n_ticks": int(len(cmd)),
                         "distinct": sorted(set(round(float(v), 6) for v in cmd))[:12]},
        "actual_forward_velocity_mean": float(np.mean(act_vx)) if len(act_vx) else None,
        "t_25": phases["t_25"], "t_50": phases["t_50"], "t_75": phases["t_75"],
        "t_finish": t_finish, "finish_by_deadline": finish_by_deadline,
        "censored_finish": t_finish is None,
        "cracked": learner_cracked, "crack_time": crack_time, "crack_position": crack_pos,
        "egg_off": {"p50": _pct(egg_sig, 50), "p95": _pct(egg_sig, 95), "max": float(np.max(egg_sig)),
                    "pre_crack_peak": egg_peak_pre_crack},
        "egg_spilled_at_end": bool(judge.egg_spilled[slot_a]),
        "distance_remaining_at_end": float(finish_x - rec_race[-1]["x"]),
        "distance_remaining_at_rival_finish": rival_finish_dist,
        "rows_replayed": len(rec),
        "signals": ([z["signals"] for z in rec_race] if record_signals else None),
        "row_trace": ([{k: z[k] for k in ("k", "t", "x", "y", "node", "skill", "cmd_vx", "cmd_wz", "egg_off",
                                          "egg_dx", "egg_dy", "egg_spilled", "signal_tick", "decided", "reason")}
                         for z in rec_race]
                      if record_signals else []),
    }


def load_run(run_dir: Path) -> tuple[dict, list[dict]]:
    run = json.loads((run_dir / "run.json").read_text())
    return run, run["match"]["episodes"]


def seed_side_means(ep_metrics: list[dict], key_fn) -> dict[int, float]:
    by_seed: dict[int, list[float]] = {}
    for e in ep_metrics:
        by_seed.setdefault(e["seed"], []).append(float(key_fn(e)))
    return {s: float(np.mean(v)) for s, v in by_seed.items()}


def summarize(ep_metrics: list[dict]) -> dict:
    n = len(ep_metrics)
    seeds = sorted({e["seed"] for e in ep_metrics})
    fin = [e for e in ep_metrics if e["t_finish"] is not None]
    crack = sum(1 for e in ep_metrics if e["cracked"])
    fbd = sum(1 for e in ep_metrics if e["finish_by_deadline"])
    out = {
        "n_episodes": n, "n_seeds": len(seeds),
        "finish_by_deadline_rate": fbd / n if n else None,
        "egg_crack_rate": crack / n if n else None,
        "n_finished_first": len(fin), "n_censored_finish": n - len(fin),
        "t_finish_median": _pct([e["t_finish"] for e in fin], 50),
        "t_finish_p75": _pct([e["t_finish"] for e in fin], 75),
        "t_finish_min": min([e["t_finish"] for e in fin]) if fin else None,
        "termination_reasons": {},
        "S_tau": {},
        "effective_vx_mean": float(np.mean([e["effective_vx"]["mean"] for e in ep_metrics])) if n else None,
        "actual_forward_velocity_mean": float(np.nanmean([e["actual_forward_velocity_mean"] for e in ep_metrics
                                                          if e["actual_forward_velocity_mean"] is not None])) if n else None,
        "egg_off_p50_mean": float(np.mean([e["egg_off"]["p50"] for e in ep_metrics])) if n else None,
        "egg_off_p95_mean": float(np.mean([e["egg_off"]["p95"] for e in ep_metrics])) if n else None,
        "egg_off_max": float(np.max([e["egg_off"]["max"] for e in ep_metrics])) if n else None,
        "t_25_median": _pct([e["t_25"] for e in ep_metrics if e["t_25"] is not None], 50),
        "t_50_median": _pct([e["t_50"] for e in ep_metrics if e["t_50"] is not None], 50),
        "t_75_median": _pct([e["t_75"] for e in ep_metrics if e["t_75"] is not None], 50),
        "crack_position_mean_distance_remaining": (
            float(np.mean([e["crack_position"]["distance_remaining"] for e in ep_metrics
                           if e["crack_position"] is not None])) if crack else None),
        "rival_finish_dist_mean": (float(np.mean([e["distance_remaining_at_rival_finish"] for e in ep_metrics
                                                   if e["distance_remaining_at_rival_finish"] is not None]))
                                   if any(e["distance_remaining_at_rival_finish"] is not None for e in ep_metrics) else None),
        "pre_crack_peak_mean": (float(np.mean([e["egg_off"]["pre_crack_peak"] for e in ep_metrics
                                               if e["egg_off"]["pre_crack_peak"] is not None]))
                                if any(e["egg_off"]["pre_crack_peak"] is not None for e in ep_metrics) else None),
    }
    for e in ep_metrics:
        r = e["termination_reason"]
        out["termination_reasons"][r] = out["termination_reasons"].get(r, 0) + 1
    for tau in TAUS:
        out["S_tau"][str(tau)] = sum(1 for e in ep_metrics
                                     if e["t_finish"] is not None and e["t_finish"] <= tau and not e["cracked"]) / n if n else None
    return out


def compute_run_dir(run_dir: Path, record_signals: bool = False) -> dict:
    run, eps = load_run(run_dir)
    ep_metrics = [replay_episode(run, run_dir, e, record_signals=record_signals) for e in eps]
    if not record_signals:
        for e in ep_metrics:
            e.pop("signals", None)
            e.pop("row_trace", None)
    return {
        "run_dir": str(run_dir),
        "run_id": run.get("run_id"),
        "challenge": run["challenge"],
        "opponent": run["match"]["sides"]["b"].get("ref") or run["match"]["sides"]["b"].get("name"),
        "summary": summarize(ep_metrics),
        "episodes": ep_metrics,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dirs", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--signals", action="store_true")
    args = ap.parse_args()
    out = {"runs": []}
    for rd in args.run_dirs:
        out["runs"].append(compute_run_dir(rd, record_signals=args.signals))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=1))
    for r in out["runs"]:
        s = r["summary"]
        print(f"{r['run_dir']}: n={s['n_episodes']} fbd={s['finish_by_deadline_rate']} crack={s['egg_crack_rate']} "
              f"tfin_med={s['t_finish_median']} S={s['S_tau']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
