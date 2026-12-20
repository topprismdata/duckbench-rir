#!/usr/bin/env python3
"""Sumo HE R5 existing-artifact offline diagnostics (SUMO-R5-CLOSE-1 section 5.2).

Read-only over existing SELECTION panel JSON, official run trajectories (DUCKTRJ2),
official challenge JSON, and teaching-run curve summaries. No training, no simulation,
no submission, no pool consumption. Deterministic (fixed bootstrap seed); writes
R5-offline-diagnostics.json and R5-offline-diagnostics.md next to this script.
"""
import glob
import hashlib
import json
import os
import struct
from collections import Counter, defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(EXP, "..", ".."))
SELDIR = os.path.join(EXP, "panel_runs", "selection")
SELRUNDIR = os.path.join(SELDIR, "runs")
CHALLENGE = os.path.join(HERE, "sumo_challenge_v3_official.json")
CLI_BUNDLE = ("/Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/"
              "duckbench/dist/chunk-A3CEHNGJ.js")
BOOT_SEED = 20261220
BOOT_N = 10000
PANELS = ("camper", "hard", "h2h")
OWN_SIDE = "a"  # all selection records: own.side == 'a'


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def outcome(e):
    if e.get("invalid"):
        return "I"
    w = e.get("winner")
    return "W" if w == OWN_SIDE else ("D" if w not in ("a", "b") else "L")


def read_run(panel, arm):
    rps = glob.glob(os.path.join(SELRUNDIR, panel, arm, "*", "run.json"))
    assert len(rps) == 1, (panel, arm, rps)
    run = json.load(open(rps[0]))
    return run, os.path.dirname(rps[0])


def load_traj(run_dir, episode):
    b = open(os.path.join(run_dir, episode["traj_file"]), "rb").read()
    nq, nframes, extra = struct.unpack("<III", b[8:20])
    assert len(b) == 20 + 4 * nframes * (nq + extra)
    arr = np.frombuffer(b[20:], dtype="<f4").reshape(nframes, nq + extra)
    return arr, nq, nframes, extra


def round2(x):
    return None if x is None else round(float(x), 4)


def anomalies_in(selection):
    found = []
    for arm, rec in sorted(selection["records"].items()):
        own = (rec.get("own") or {}).get("side", "a")
        for e in rec["episodes"]:
            end = e["end"]
            reason, t = end["reason"], float(end["t"])
            if reason not in ("timeout", "fell_off", "down", "red_zone"):
                why = "unknown end.reason"
            elif reason == "timeout" and t < 19.5:
                why = "timeout before 19.5s"
            elif reason != "timeout" and t >= 19.5:
                why = "non-timeout at t>=19.5 (negative control bucket)"
            else:
                continue
            found.append({
                "panel": selection["panel"], "arm": arm, "own_side": own,
                "ordinal": e["ordinal"], "actual_seed": e["seed"], "swapped": e["swapped"],
                "winner": e["winner"], "reason": reason, "end_t": t,
                "lost_by": e.get("lost_by"), "points": e.get("points"),
                "invalid": e.get("invalid"), "why": why,
            })
    return found


def arm_buckets(selection, arm):
    eps = selection["records"][arm]["episodes"]
    reasons = Counter()
    own_losses = Counter()
    wins = losses = draws = 0
    falls = 0
    for e in eps:
        reasons[e["end"]["reason"]] += 1
        lb = (e.get("lost_by") or {}).get(OWN_SIDE)
        if lb in ("timeout", "red_zone", "fell_off", "down"):
            own_losses[lb] += 1
        o = outcome(e)
        wins += o == "W"
        losses += o == "L"
        draws += o == "D"
        falls += int((e.get("fell_count") or {}).get(OWN_SIDE, 0))
    return {
        "rounds": len(eps),
        "w-l-d": [wins, losses, draws],
        "hp": 2 * wins + draws,
        "end_reasons_all": {k: reasons.get(k, 0) for k in ("timeout", "red_zone", "fell_off", "down")},
        "own_losses_by_reason": {k: own_losses.get(k, 0) for k in ("timeout", "red_zone", "fell_off", "down")},
        "own_falls": falls,
        "penetration_flag_episodes": sum(
            1 for e in eps if any(f.get("kind") == "penetration" for f in ((e.get("flags") or {}).get(OWN_SIDE) or []))),
    }


def transition_matrix(selection_a, arm_a, selection_b, arm_b):
    ma = {(e["seed"], e["swapped"]): e for e in selection_a["records"][arm_a]["episodes"]}
    mb = {(e["seed"], e["swapped"]): e for e in selection_b["records"][arm_b]["episodes"]}
    assert set(ma) == set(mb) and len(ma) == 72
    cats = ("W", "D", "L")
    mat = {x: {y: 0 for y in cats} for x in cats}
    for k in ma:
        mat[outcome(ma[k])][outcome(mb[k])] += 1
    deltas = {}
    for x in cats:
        row = mat[x]
        deltas[x] = {y: row[y] for y in cats}
    # hp identity: hp = 2W + D
    def hp(mat, pick_col):
        w = sum(mat[x]["W"] for x in cats) if pick_col is None else mat["W"][pick_col]
        d = sum(mat[x]["D"] for x in cats) if pick_col is None else mat["D"][pick_col]
        return 2 * w + d
    ha = 2 * (mat["W"]["W"] + mat["W"]["D"] + mat["W"]["L"]) + (mat["D"]["W"] + mat["D"]["D"] + mat["D"]["L"])
    hb = 2 * (mat["W"]["W"] + mat["D"]["W"] + mat["L"]["W"]) + (mat["W"]["D"] + mat["D"]["D"] + mat["L"]["D"])
    return {
        "pair_key": "seed x swapped (72 rounds = 36 seeds x 2 sides)",
        "rows": f"{arm_a} outcome", "cols": f"{arm_b} outcome",
        "matrix": mat, "hp_a_from_matrix": ha, "hp_b_from_matrix": hb,
        "delta_hp_b_minus_a": hb - ha,
        "delta_from_totals": {
            "dW": (mat["W"]["W"] + mat["D"]["W"] + mat["L"]["W"]) - (mat["W"]["W"] + mat["W"]["D"] + mat["W"]["L"]),
            "dD": (mat["W"]["D"] + mat["D"]["D"] + mat["L"]["D"]) - (mat["D"]["W"] + mat["D"]["D"] + mat["D"]["L"]),
            "identity_2dW_plus_dD": 2 * ((mat["W"]["W"] + mat["D"]["W"] + mat["L"]["W"]) - (mat["W"]["W"] + mat["W"]["D"] + mat["W"]["L"]))
                                  + ((mat["W"]["D"] + mat["D"]["D"] + mat["L"]["D"]) - (mat["D"]["W"] + mat["D"]["D"] + mat["D"]["L"])),
        },
    }


def traj_stats(selection, arm, panel):
    run, rdir = read_run(panel, arm)
    frames_spec = run["match"]["frames"]
    nq = frames_spec["nq"]
    adr = frames_spec["duck_qpos_adr"]
    own_msgs = []
    for e in selection["records"][arm]["episodes"]:
        arr, nq2, nframes, extra = load_traj(rdir, e)
        assert nq2 == nq and extra == frames_spec["extra"]
        end_row = min(nframes - 1, int(round(float(e["end"]["t"]) * 50.0)))
        swapped = bool(e["swapped"])
        slot = {OWN_SIDE: 1 if swapped else 0, "b": 0 if swapped else 1}
        rec = {"ordinal": e["ordinal"], "seed": e["seed"], "swapped": swapped,
               "outcome": outcome(e), "reason": e["end"]["reason"], "end_t": float(e["end"]["t"])}
        for side in (OWN_SIDE, "b"):
            s = slot[side]
            base = adr[s]
            x = arr[: end_row + 1, base].astype(np.float64)
            y = arr[: end_row + 1, base + 1].astype(np.float64)
            z = arr[: end_row + 1, base + 2].astype(np.float64)
            d = np.hypot(x, y)
            node_ids = arr[: end_row + 1, nq + 1 + 2 * s].astype(int)
            order = run["match"]["sides"][side]["node_order"]
            counts = Counter(int(v) for v in node_ids)
            push_frames = sum(c for nid, c in counts.items() if nid < len(order) and order[nid] == "push")
            home_frames = sum(c for nid, c in counts.items() if nid < len(order) and order[nid] == "home")
            rec[side] = {
                "end_d_centre": round(float(d[-1]), 4),
                "mean_d_centre": round(float(d.mean()), 4),
                "zzz_end_z": round(float(z[-1]), 4),
                "push_seconds": round(push_frames / 50.0, 2),
                "home_seconds": round(home_frames / 50.0, 2),
                "ring_radius_end": None,
            }
        rec[OWN_SIDE]["ring_radius_end"] = round(float(arr[end_row, nq]), 4)
        rec["delta_d_own_minus_opp_end"] = round(rec[OWN_SIDE]["end_d_centre"] - rec["b"]["end_d_centre"], 4)
        evs = e.get("events") or {}
        for side in (OWN_SIDE, "b"):
            side_evs = evs.get(side) or []
            enters = [v for v in side_evs if v.get("type") == "node_enter"]
            rec[side]["node_enter_count"] = len(enters)
            rec[side]["push_entries"] = sum(1 for v in enters if v.get("node") == "push")
            rec[side]["home_entries"] = sum(1 for v in enters if v.get("node") == "home")
            rec[side]["contact_seen_nodes"] = sum(1 for v in enters if (v.get("saw") or {}).get("touching"))
            rec[side]["falls_events"] = sum(1 for v in side_evs if v.get("type") == "fall")
        own_msgs.append(rec)
    agg = {}
    for side in (OWN_SIDE, "b"):
        agg[side] = {
            "mean_end_d_centre": round(float(np.mean([r[side]["end_d_centre"] for r in own_msgs])), 4),
            "mean_mean_d_centre": round(float(np.mean([r[side]["mean_d_centre"] for r in own_msgs])), 4),
            "mean_push_seconds": round(float(np.mean([r[side]["push_seconds"] for r in own_msgs])), 2),
            "mean_home_seconds": round(float(np.mean([r[side]["home_seconds"] for r in own_msgs])), 2),
            "mean_push_entries": round(float(np.mean([r[side]["push_entries"] for r in own_msgs])), 2),
            "mean_home_entries": round(float(np.mean([r[side]["home_entries"] for r in own_msgs])), 2),
            "episodes_with_contact_seen": sum(1 for r in own_msgs if r[side]["contact_seen_nodes"] > 0),
            "contact_seen_nodes_total": sum(r[side]["contact_seen_nodes"] for r in own_msgs),
            "falls_events_total": sum(r[side]["falls_events"] for r in own_msgs),
        }
    agg["delta_d_own_minus_opp_end_mean"] = round(float(np.mean([r["delta_d_own_minus_opp_end"] for r in own_msgs])), 4)
    by_outcome = {}
    for oc in ("W", "D", "L"):
        rs = [r for r in own_msgs if r["outcome"] == oc]
        if rs:
            by_outcome[oc] = {
                "n": len(rs),
                "mean_delta_d_own_minus_opp_end": round(float(np.mean([r["delta_d_own_minus_opp_end"] for r in rs])), 4),
                "mean_own_end_d_centre": round(float(np.mean([r[OWN_SIDE]["end_d_centre"] for r in rs])), 4),
                "mean_own_push_seconds": round(float(np.mean([r[OWN_SIDE]["push_seconds"] for r in rs])), 2),
                "mean_own_home_seconds": round(float(np.mean([r[OWN_SIDE]["home_seconds"] for r in rs])), 2),
            }
    return {"n_episodes": len(own_msgs), "aggregate": agg, "by_outcome": by_outcome,
            "episodes": own_msgs}


def paired_traj_delta(ctrl_stats, r1_stats):
    c = {(r["seed"], r["swapped"]): r for r in ctrl_stats["episodes"]}
    r = {(x["seed"], x["swapped"]): x for x in r1_stats["episodes"]}
    keys = sorted(set(c) & set(r))
    out = {}
    for field, side in (("push_seconds", OWN_SIDE), ("home_seconds", OWN_SIDE),
                        ("end_d_centre", OWN_SIDE), ("delta_d_own_minus_opp_end", None)):
        if side is None:
            a = np.array([c[k][field] for k in keys])
            b = np.array([r[k][field] for k in keys])
        else:
            a = np.array([c[k][side][field] for k in keys])
            b = np.array([r[k][side][field] for k in keys])
        out[field] = {"n": len(keys), "ctrl_mean": round(float(a.mean()), 4),
                      "r1_mean": round(float(b.mean()), 4),
                      "r1_minus_ctrl_mean": round(float((b - a).mean()), 4),
                      "n_rounds_r1_gt_ctrl": int((b > a).sum())}
    return out


def curve_stats():
    res = {}
    pts_all = {}
    for key, name in (("CTRL", "sumo-ctrl"), ("R1", "sumo-r1")):
        s = json.load(open(os.path.join(ROOT, "duck-rl", "home", "runs", name, "summary.json")))
        c = s["curve"]
        pts = c["points"]
        pts_all[key] = pts
        best = max(pts, key=lambda p: p[2])
        res[key] = {
            "summary_path": f"duck-rl/home/runs/{name}/summary.json",
            "steps": s["steps"], "train_s": s["train_s"], "iters": s["iters"],
            "curve_n_points": len(pts), "first_pt": pts[0], "best_pt": best,
            "final_pt": pts[-1], "start": c["start"], "best_steps": c["best_steps"],
            "best_train_s": c["best_train_s"], "best_frac": c["best_frac"],
            "last_third": c["last_third"],
        }
    res["common_time_grid"] = {}
    res["common_step_grid"] = {}
    for t in (300, 600, 1200, 1800, 2400, 3000, 3600):
        res["common_time_grid"][str(t)] = {
            k: round(float(np.interp(t, [p[1] for p in pts_all[k]], [p[2] for p in pts_all[k]]).item()), 4)
            for k in ("CTRL", "R1") if t <= res[k]["train_s"]}
    for st in (5_000_000, 10_000_000, 15_000_000, 20_000_000, 24_076_288):
        res["common_step_grid"][str(st)] = {
            k: round(float(np.interp(st, [p[0] for p in pts_all[k]], [p[2] for p in pts_all[k]]).item()), 4)
            for k in ("CTRL", "R1") if st <= res[k]["steps"]}
    res["note"] = ("interpolated linearly between logged checkpoint evals; descriptive only; "
                   "CTRL 56 pts / R1 42 pts, curves are training-time eval metric, not SELECTION hp")
    return res


def seed_bootstrap(selection, arms, n_boot=BOOT_N, seed=BOOT_SEED):
    hp_seed = {}
    seeds = None
    for arm in arms:
        d = defaultdict(float)
        for e in selection["records"][arm]["episodes"]:
            d[e["seed"]] += 2 * e["points"][OWN_SIDE]
        hp_seed[arm] = d
        seeds = sorted(hp_seed[arm]) if seeds is None else seeds
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(seeds), size=(n_boot, len(seeds)))
    out = {}
    pairs = [(arms[0], arms[1])] if len(arms) == 2 else []
    if len(arms) == 3:
        pairs = [(arms[1], arms[0]), (arms[0], arms[2]), (arms[1], arms[2])]
    for a, b in pairs:
        diff = np.array([hp_seed[a][s] - hp_seed[b][s] for s in seeds], dtype=float)
        obs = float(diff.sum())
        boot = diff[idx].sum(axis=1)
        lo, hi = np.percentile(boot, [2.5, 97.5])
        out[f"{a}_minus_{b}"] = {
            "observed_hp_diff": obs, "bootstrap_mean": round(float(boot.mean()), 3),
            "bootstrap_ci95_percentile": [round(float(lo), 3), round(float(hi), 3)],
            "share_resamples_opposite_direction_or_zero": round(float((boot <= 0).mean() if obs < 0 else (boot >= 0).mean()), 4),
            "n_seeds": len(seeds), "n_boot": n_boot, "rng_seed": seed,
        }
    out["unit"] = "half-points (hp) summed per seed over both swapped sides; cluster bootstrap over 36 seeds"
    return out


def official_semantics():
    ch = json.load(open(CHALLENGE))
    rule_text = ch.get("what_counts")
    ring_formula = (ch.get("example") or {}).get("let", {}).get("ring")
    lines = open(CLI_BUNDLE, encoding="utf-8", errors="replace").read().splitlines()
    def find(sub):
        return [i + 1 for i, l in enumerate(lines) if sub in l]
    return {
        "challenge_json_path": "experiments/sumo-2026-12-20/diagnostics/sumo_challenge_v3_official.json",
        "challenge_json_sha256": sha_file(CHALLENGE),
        "challenge_id": ch["id"], "challenge_version": ch["version"],
        "what_counts": rule_text,
        "example_ring_formula": ring_formula,
        "duration_s": ch.get("duration_s"),
        "cli_bundle": CLI_BUNDLE,
        "cli_bundle_sha256": sha_file(CLI_BUNDLE),
        "cli_line_numbers": {
            "ringRadiusAt": find("function ringRadiusAt(rules, t)"),
            "redFrom": find("const redFrom = rules.out === \"fell_off\""),
            "red_zone_condition": find("t > redFrom && dist[i] > radius ? \"red_zone\""),
            "TICKS_PER_S": find("var TICKS_PER_S = 50;"),
        },
        "cli_snippets": {
            "ringRadiusAt": "function ringRadiusAt(rules, t) { const { radius, shrink } = rules.ring; if (shrink === void 0 || t <= shrink.from_s) return radius; if (t >= shrink.to_s) return shrink.radius_end; return radius + (shrink.radius_end - radius) * (t - shrink.from_s) / (shrink.to_s - shrink.from_s); }",
            "red_zone_condition": "t > redFrom && dist[i] > radius ? \"red_zone\" : null",
        },
        "semantics": ("official rules: red zone creeps in from t=15 s; safe circle radius shrinks linearly "
                      "0.5 m (t<=15) -> 0.3 m (t=20); a duck whose body centre is outside the current radius "
                      "loses by red_zone immediately at any t in (15, 20]. Hence red_zone with end.t in "
                      "[19.5, 20] is a legitimate official end (e.g. it can be observed at t=20.0 exactly). "
                      "The frozen parser rule 'reason != timeout and t >= 19.5 -> anomaly' is an over-strict "
                      "reverse implication (t>=19.5 => timeout); it is not implied by the official rules. "
                      "Per SUMO-R5-CLOSE-1 / OPEN-02 the frozen verdict stays NOT_EVALUABLE; this entry only "
                      "records the semantic finding, without deleting anomalies or re-signing the round."),
    }


def official_late_redzone_timing():
    """Measure, from existing trajectories, the first frame where the loser's qpos centre exceeds the
    official shrinking ring radius (column nq) - compare with end.t for late red_zone anomalies."""
    out = []
    for panel in ("camper", "hard"):
        d = json.load(open(os.path.join(SELDIR, f"selection_{panel}.json")))
        for arm in ("CTRL.final", "R1.final"):
            run, rdir = read_run(panel, arm)
            nq = run["match"]["frames"]["nq"]
            adr = run["match"]["frames"]["duck_qpos_adr"]
            for e in d["records"][arm]["episodes"]:
                if e["end"]["reason"] != "red_zone" or float(e["end"]["t"]) < 19.5:
                    continue
                arr, nq2, nframes, extra = load_traj(rdir, e)
                swapped = bool(e["swapped"])
                slot = {OWN_SIDE: 1 if swapped else 0, "b": 0 if swapped else 1}
                row = min(nframes - 1, int(round(float(e["end"]["t"]) * 50.0)))
                rec = {"panel": panel, "arm": arm, "ordinal": e["ordinal"], "actual_seed": e["seed"],
                       "swapped": swapped, "end_reason": e["end"]["reason"], "end_t": float(e["end"]["t"]),
                       "lost_by": e["lost_by"]}
                for side in (OWN_SIDE, "b"):
                    s = slot[side]
                    base = adr[s]
                    dvec = np.hypot(arr[: row + 1, base].astype(np.float64),
                                    arr[: row + 1, base + 1].astype(np.float64))
                    radius = arr[: row + 1, nq].astype(np.float64)
                    outside = dvec > radius
                    first = int(np.argmax(outside)) if bool(outside.any()) else None
                    rec[side] = {
                        "d_end": round(float(dvec[-1]), 4),
                        "official_ring_end": round(float(radius[-1]), 4),
                        "d_end_outside": bool(dvec[-1] > radius[-1]),
                        "first_frame_outside_t": None if first is None else round(first / 50.0, 2),
                        "first_frame_outside_d": None if first is None else round(float(dvec[first]), 4),
                        "first_frame_outside_radius": None if first is None else round(float(radius[first]), 4),
                    }
                out.append(rec)
    return out


def main():
    sel = {p: json.load(open(os.path.join(SELDIR, f"selection_{p}.json"))) for p in PANELS}
    inputs = {}
    for p in PANELS:
        f = os.path.join(SELDIR, f"selection_{p}.json")
        inputs[f"experiments/sumo-2026-12-20/panel_runs/selection/selection_{p}.json"] = sha_file(f)
    inputs["experiments/sumo-2026-12-20/diagnostics/sumo_challenge_v3_official.json"] = sha_file(CHALLENGE)
    for k in ("selection_derived.json", "selection_inputs_manifest.json", "selection_run_provenance.json"):
        f = os.path.join(SELDIR, k)
        inputs[f"experiments/sumo-2026-12-20/panel_runs/selection/{k}"] = sha_file(f)

    anomalies = []
    for p in PANELS:
        anomalies += anomalies_in(sel[p])
    anomaly_summary = {
        "rule": "score_panel.py: reason == 'timeout' and t < 19.5 OR reason != 'timeout' and t >= 19.5 -> panel anomaly -> pair INVALID -> NOT_EVALUABLE (G_research verdict_rules_frozen[0])",
        "all_panels_all_arms_occurrences": anomalies,
        "by_occurrence": {f"{a['panel']}:{a['arm']}": sum(1 for x in anomalies if x["panel"] == a["panel"] and x["arm"] == a["arm"])
                          for a in anomalies},
        "final_arm_hard_panel_focus": [x for x in anomalies if x["panel"] == "hard" and x["arm"] in ("CTRL.final", "R1.final")],
        "ordinal_vs_seed_note": ("In selection_outcome.json / selection_derived.json anomaly lists the items are episode "
                                 "ORDINALS (0..71). The actual SELECTION seeds are 146/151/152/156 for the four hard "
                                 "CTRL/R1 anomalies; all seeds lie inside the frozen 132-167 pool. OPEN-03 resolved: "
                                 "mislabel (ordinal called seed), not a pool-identity error."),
        "ordinals_in_selection_range": {
            "outcome_lists_are_ordinals": True,
            "ordinal_39_seed": anomaly_seed(sel, "hard", "CTRL.final", 39),
            "ordinal_41_seed": anomaly_seed(sel, "hard", "CTRL.final", 41),
            "ordinal_48_seed": anomaly_seed(sel, "hard", "CTRL.final", 48),
            "ordinal_28_seed": anomaly_seed(sel, "hard", "R1.final", 28),
            "all_anomaly_seeds_within_132_167": all(132 <= x["actual_seed"] <= 167 for x in anomalies),
        },
    }

    semantics = official_semantics()
    late_rz = official_late_redzone_timing()
    # red_zone temporal distribution across all selection panels
    rz_times = []
    for p in PANELS:
        for arm, rec in sel[p]["records"].items():
            for e in rec["episodes"]:
                if e["end"]["reason"] == "red_zone":
                    rz_times.append({"panel": p, "arm": arm, "ordinal": e["ordinal"],
                                     "seed": e["seed"], "t": float(e["end"]["t"])})
    semantics["corpus_red_zone_times"] = {
        "count_all_panels": len(rz_times), "min_t": min(x["t"] for x in rz_times),
        "max_t": max(x["t"] for x in rz_times),
        "count_t_ge_19_5": sum(1 for x in rz_times if x["t"] >= 19.5),
        "count_t_eq_20": sum(1 for x in rz_times if x["t"] == 20.0),
        "late_red_zone_trajectory_cross_check": late_rz,
    }

    buckets = {}
    for p in ("camper", "hard"):
        buckets[p] = {arm: arm_buckets(sel[p], arm) for arm in ("CTRL.final", "R1.final", "ba60")}

    transitions = transition_matrix(sel["camper"], "CTRL.final", sel["camper"], "R1.final")
    transitions_hard = transition_matrix(sel["hard"], "CTRL.final", sel["hard"], "R1.final")

    traj = {}
    traj_pair = {}
    for p in ("camper", "hard"):
        traj[p] = {}
        for arm in ("CTRL.final", "R1.final"):
            traj[p][arm] = traj_stats(sel[p], arm, p)
        traj_pair[p] = paired_traj_delta(traj[p]["CTRL.final"], traj[p]["R1.final"])

    curves = curve_stats()
    boot = seed_bootstrap(sel["camper"], ("CTRL.final", "R1.final", "ba60"))
    boot = {
        "panel": "camper (CTRL.final and R1.final have zero parser anomalies; ba60 camper has 2 red_zone anomalies per derived scores, disclosed)",
        "results": boot,
    }

    out = {
        "format": "sumo-r5-offline-diagnostics/1",
        "authority": "SUMO-R5-CLOSE-1 section 5.2 (existing-artifact offline diagnostics only)",
        "scope": "SUMOH HE R5 SELECTION panels (seeds 132-167) and teaching-run summaries; zero training/simulation/submission",
        "verdict_preserved": "NOT_EVALUABLE (frozen G_research rule); this file does not delete anomalies nor re-sign the round",
        "inputs_sha256": dict(sorted(inputs.items())),
        "P0_anomalies": anomaly_summary,
        "P0_official_red_zone_semantics": semantics,
        "P1_end_reason_buckets": buckets,
        "P1_camper_transition_CTRL_to_R1": transitions,
        "P1_hard_transition_CTRL_to_R1_descriptive_invalid_panel": transitions_hard,
        "P1_trajectory_diagnostics": {
            "decoder": "DUCKTRJ2: 20-byte header (magic,nq,nFrames,extra) + float32 frames[:-1]; frame row r corresponds to t=r/50 s; duck qpos addresses = run.match.frames.duck_qpos_adr; node id columns = nq+1+2*slot (slot 0 is side a if not swapped else side b); column nq is official ring radius; rows truncated at round(end.t*50)",
            "panels": {p: {"CTRL.final": traj[p]["CTRL.final"], "R1.final": traj[p]["R1.final"]} for p in ("camper", "hard")},
            "paired_R1_minus_CTRL": traj_pair,
        },
        "P2_training_curves_dual_axis": curves,
        "P2_camper_seed_paired_bootstrap": boot,
        "findings_for_closeout": {
            "OPEN-03": "hard CTRL.final anomalies ord 39/41/48 = seeds 151/152/156; R1.final ord 28 = seed 146; all within 132-167; mislabel only, no pool-identity error",
            "OPEN-02": "all four hard anomalies are red_zone at t 19.58-19.8; official rule allows red_zone for t in (15,20]; trajectory cross-check shows the loser's centre crosses the shrinking ring radius at exactly end.t; frozen parser reverse implication is over-strict, but verdict NOT_EVALUABLE is unchanged per closeout",
            "OPEN-04": "CTRL best 0.9336 at 21.25M steps / 2708.6 s; R1 best 0.8242 at 19.51M steps / 2834.3 s; R1 fewer steps (24.08M vs 28.52M, -15.57%); both runs' training metric differs (R1 lower throughout; at equal steps 24.08M CTRL 0.8698 vs R1 0.7422; at equal 3600s CTRL 0.9143 vs R1 0.7428)",
            "P1_camper": "CTRL->R1 transition: W->W 16, W->D 17, W->L 17, D->D 3, D->W 5, D->L 1, L->D 5, L->W 5, L->L 3; R1 wins 50->26, own losses 13->21 (own timeout losses 9->18, fell_off 2->3), total timeout ends 31->67/72, own fall events 13->6",
        },
    }
    json_path = os.path.join(HERE, "R5-offline-diagnostics.json")
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=False)
        fh.write("\n")
    md = render_md(out)
    md_path = os.path.join(HERE, "R5-offline-diagnostics.md")
    open(md_path, "w", encoding="utf-8").write(md)
    print("wrote", json_path, sha_file(json_path))
    print("wrote", md_path, sha_file(md_path))


def anomaly_seed(sel, panel, arm, ordinal):
    for e in sel[panel]["records"][arm]["episodes"]:
        if e["ordinal"] == ordinal:
            return {"ordinal": ordinal, "seed": e["seed"], "swapped": e["swapped"],
                    "reason": e["end"]["reason"], "t": e["end"]["t"]}
    return None


def render_md(out):
    a = out["P0_anomalies"]
    sem = out["P0_official_red_zone_semantics"]
    tr = out["P1_camper_transition_CTRL_to_R1"]
    bk = out["P1_end_reason_buckets"]
    cur = out["P2_training_curves_dual_axis"]
    bo = out["P2_camper_seed_paired_bootstrap"]["results"]
    tp = out["P1_trajectory_diagnostics"]["paired_R1_minus_CTRL"]
    L = []
    L.append("# Sumo HE R5 · 存量工件离线诊断（SUMO-R5-CLOSE-1 §5.2）")
    L.append("")
    L.append("> 依 `SUMO-R5-CLOSE-1` §5.2：仅使用已有工件（SELECTION 面板 JSON / 官方轨迹 / 训练 summary）；零训练、零模拟、零提交。")
    L.append("> 冻结裁决 **NOT_EVALUABLE 不变**；本篇不删除 anomalies、不重签本轮研究结论（OPEN-02/03 只做语义与编号更正）。")
    L.append("")
    L.append("## P0 — anomalies 实际 seed/ordinal 与官方末段 red_zone 语义")
    L.append("")
    L.append("### P0-1 anomaly 编号核实（OPEN-03）")
    L.append("")
    L.append("`selection_outcome.json` / `selection_derived.json` 报的 39/41/48/28 是 **episode ordinal（0..71）**，不是 seed。实际：")
    L.append("")
    L.append("| 面板·臂 | ordinal | actual_seed | swapped | reason | end.t | lost_by |")
    L.append("|---|---:|---:|---|---|---:|---|")
    for x in a["final_arm_hard_panel_focus"]:
        L.append(f"| {x['panel']}:{x['arm']} | {x['ordinal']} | {x['actual_seed']} | {x['swapped']} | {x['reason']} | {x['end_t']} | {x['lost_by']} |")
    L.append("")
    L.append("- 全部 4 条 hard anomaly 的实际 seed ∈ 132–167（frozen SELECTION 池）；所有面板所有臂的 anomaly 实际 seed 均 ∈ 132–167。")
    L.append("- 归属：hard CTRL.final 3 条、R1.final 1 条（与 verdict OPEN-02 更正一致）。")
    L.append("")
    L.append("### P0-2 官方末段 red_zone 终局语义（OPEN-02）")
    L.append("")
    L.append("- 官方 challenge JSON（sumo v3，sha `" + sem["challenge_json_sha256"][:12] + "…`）`what_counts`：" + str(sem["what_counts"]))
    L.append("- 官方示例 ring 公式：`" + str(sem["example_ring_formula"]) + "`（0.5 m → 0.3 m，15 s → 20 s 线性）")
    L.append("- 官方 CLI bundle `" + os.path.basename(sem["cli_bundle"]) + "`（sha `" + sem["cli_bundle_sha256"][:12] + "…`）行号：" + json.dumps(sem["cli_line_numbers"]))
    L.append("- 判定条件：`t > redFrom && dist[i] > radius ? \"red_zone\"`（redFrom = 15 s）。因此 **t∈(15,20] 的 red_zone 是合法终局**；冻结 parser 的 `reason != timeout && t >= 19.5 → anomaly` 是过强的反向蕴含（`t≥19.5 ⇒ timeout` 不成立）。")
    L.append("- 语料实测：全 SELECTION 面板 red_zone 结束共 " + str(sem["corpus_red_zone_times"]["count_all_panels"]) + " 轮，t 范围 " + str(sem["corpus_red_zone_times"]["min_t"]) + "–" + str(sem["corpus_red_zone_times"]["max_t"]) + " s，其中 t≥19.5 共 " + str(sem["corpus_red_zone_times"]["count_t_ge_19_5"]) + " 轮（含 t=20.0 的 " + str(sem["corpus_red_zone_times"]["count_t_eq_20"]) + " 轮）。")
    L.append("- 轨迹交叉核验（4 条 hard anomaly）：失分方身体中心越过官方收缩半径的首帧时间 == 记录 `end.t`（见 JSON `late_red_zone_trajectory_cross_check`）。")
    L.append("- 处置：**仍按冻结规则记 anomalies ⇒ pair INVALID ⇒ NOT_EVALUABLE**；不得删异常重签。OPEN-02 记录为「验证合同过严」的语义发现。")
    L.append("")
    L.append("## P1 — 终局分桶、W/L/D 转移矩阵、轨迹机制")
    L.append("")
    L.append("### P1-1 camper 同 seed × side 转移矩阵（CTRL.final → R1.final）")
    L.append("")
    L.append("| CTRL ↓ / R1 → | W | D | L |")
    L.append("|---|---:|---:|---:|")
    for x in ("W", "D", "L"):
        L.append(f"| {x} | {tr['matrix'][x]['W']} | {tr['matrix'][x]['D']} | {tr['matrix'][x]['L']} |")
    L.append("")
    L.append(f"hp from matrix: CTRL {tr['hp_a_from_matrix']}, R1 {tr['hp_b_from_matrix']}, Δ(R1−CTRL) = {tr['delta_hp_b_minus_a']}；按行合计：W→ {sum(tr['matrix']['W'].values())}, D→ {sum(tr['matrix']['D'].values())}, L→ {sum(tr['matrix']['L'].values())}。")
    L.append("")
    L.append("### P1-2 终局分桶（SELECTION 臂，72 轮/面板）")
    L.append("")
    L.append("| 面板·臂 | W-L-D | hp | ends timeout/red_zone/fell_off/down | own losses timeout/red_zone/fell_off/down | own falls | penetration-flag eps |")
    L.append("|---|---|---:|---|---|---:|---:|")
    for p in ("camper", "hard"):
        for arm in ("CTRL.final", "R1.final", "ba60"):
            b = bk[p][arm]
            L.append("| " + f"{p}:{arm} | " + f"{b['w-l-d'][0]}-{b['w-l-d'][1]}-{b['w-l-d'][2]} | {b['hp']} | " +
                     "/".join(str(b["end_reasons_all"][k]) for k in ("timeout", "red_zone", "fell_off", "down")) + " | " +
                     "/".join(str(b["own_losses_by_reason"][k]) for k in ("timeout", "red_zone", "fell_off", "down")) + " | " +
                     f"{b['own_falls']} | {b['penetration_flag_episodes']} |")
    L.append("")
    L.append("### P1-3 轨迹机制统计（camper/hard，CTRL.final 与 R1.final，按同 seed×side 配对）")
    L.append("")
    L.append("| 指标（own side a） | camper CTRL | camper R1 | camper Δ(R1−CTRL) | hard CTRL | hard R1 | hard Δ(R1−CTRL) |")
    L.append("|---|---:|---:|---:|---:|---:|---:|")
    for field, label in (("push_seconds", "push 节点秒数"), ("home_seconds", "home 节点秒数"),
                         ("end_d_centre", "末帧离中心距离 m"), ("delta_d_own_minus_opp_end", "末帧 Δd = d_own − d_opp")):
        row = []
        for p in ("camper", "hard"):
            q = tp[p][field]
            row += [q["ctrl_mean"], q["r1_mean"], q["r1_minus_ctrl_mean"]]
        L.append(f"| {label} | " + " | ".join(str(x) for x in row) + " |")
    L.append("")
    L.append("- 接触/推送/回中统计与按结果分组见 JSON `P1_trajectory_diagnostics.panels.*.aggregate/by_outcome`。")
    L.append(self_note() if False else "")
    L.append("## P2 — 训练曲线双轴比较 + camper 有效面板 seed 配对 bootstrap")
    L.append("")
    L.append("| 量 | CTRL | R1 |")
    L.append("|---|---:|---:|")
    for k in ("steps", "train_s", "curve_n_points"):
        L.append(f"| {k} | {cur['CTRL'][k]} | {cur['R1'][k]} |")
    L.append(f"| best training metric | {cur['CTRL']['best_pt'][2]} @ {cur['CTRL']['best_steps']} steps / {cur['CTRL']['best_train_s']} s | {cur['R1']['best_pt'][2]} @ {cur['R1']['best_steps']} steps / {cur['R1']['best_train_s']} s |")
    L.append(f"| final training metric | {cur['CTRL']['final_pt'][2]} @ {cur['CTRL']['steps']} steps / {cur['CTRL']['train_s']} s | {cur['R1']['final_pt'][2]} @ {cur['R1']['steps']} steps / {cur['R1']['train_s']} s |")
    L.append("")
    L.append("等步数网格（线性插值，描述性）：`" + json.dumps(cur["common_step_grid"], ensure_ascii=False) + "`")
    L.append("")
    L.append("等墙钟网格（线性插值，描述性）：`" + json.dumps(cur["common_time_grid"], ensure_ascii=False) + "`")
    L.append("")
    L.append("camper 有效面板 seed 配对 bootstrap（10,000 次，按 36 个 seed 聚类重采样，rng seed 20261220）：")
    L.append("")
    L.append("| 对比 | 观测 hp 差 | bootstrap 均值 | 95% percentile CI |")
    L.append("|---|---:|---:|---|")
    for k, v in bo.items():
        if not isinstance(v, dict) or "observed_hp_diff" not in v:
            continue
        L.append(f"| {k} | {v['observed_hp_diff']} | {v['bootstrap_mean']} | [{v['bootstrap_ci95_percentile'][0]}, {v['bootstrap_ci95_percentile'][1]}] |")
    L.append("")
    L.append("- camper CTRL.final/R1.final 无 parser anomaly；ba60 camper 有 2 条 red_zone anomaly（ord 39/71），ba60 对比为描述性。")
    L.append("- 上述区间仅描述评估 seed 波动（单训练 seed、单次评估），不是统计非劣证明，也不改变 NOT_EVALUABLE。")
    L.append("")
    L.append("## 边界")
    L.append("")
    L.append("- 全部为离线存量分析；未开始任何训练/模拟/提交；FINAL 保持 UNOPENED；R5 授权不滚动继承。")
    L.append("- R6 重开仍需新机制假设 + 新预注册 + 新授权（§5.3）。")
    L.append("")
    return "\n".join(L)


def self_note():
    return ""


if __name__ == "__main__":
    main()
