"""H-R2 fall-stratum probe: do real fall trajectories carry a valid finish time, and which zone
do the falls land in?

Answers the two questions pre-registered in DEC:e09:h-r2-p1-minimal:
  Q1  do fall trajectories carry a valid finish time (the `fall_finished` stratum)?
  Q2  which zone do the falls land in (start / accel / cruise / finish, by this repo's own axis)?

Replays ONE arm on a pre-frozen seed set in the reward-computable environment (the training env
that the scorer runs in) and reports the two answers plus the fall locality (time, distance,
zone) and the reward impact of each fall. Zero training, no weights touched, no submission, no
official scoring.

--scale-cur scales the firmware current limit (m0_replay applies bam.P[5] *= scale_cur). A
scale_cur != 1.0 arm is a **MODIFIED-PHYSICS** arm: it can supply fall trajectories and their
reward impact, but it CANNOT serve as a same-physics paired comparison (plan Task 2 D2 requires
the physics to be identical within a pair).

A single arm yields NO same-seed pairs (one policy gives one trajectory per seed), so this tool
does NOT report an H-R2 inversion count -- a partner arm at the SAME scale_cur is required for
that, which is a separate, separately-authorized run.

    .venv/bin/python tools/e09_hr2_fall_stratum.py --submission submissions/r38_sprint_sn3 \
        --config configs/sprint/sn_chain.py --seeds 8-15 --scale-cur 1.5 --json out.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tools"))

import e09_reward_audit_three_arm as audit  # noqa: E402
import e09_reward_probe as probe  # noqa: E402
import m0_replay  # noqa: E402


def q1_fall_has_valid_finish(trajs):
    """Q1: do the fall trajectories carry a valid finish time?

    A fall with no valid finish time is a DNF: it cannot enter the ranking pairing (plan Task 2:
    "never fabricate fall trajectories to fill H-R2", and a missing first-metre/finish time must
    not be filled with an arbitrary penalty). Both counts are reported together with the detail.
    """
    falls = [t for t in trajs if t.get("fell")]
    detail = []
    for t in falls:
        has_finish = bool(t.get("finished")) and t.get("finish_s") is not None
        detail.append({"seed": t.get("seed"), "fell_at_s": t.get("fell_at_s"),
                       "fell_at_m": t.get("fell_at_m"), "fell_zone": t.get("fell_zone"),
                       "finished": t.get("finished"), "finish_s": t.get("finish_s"),
                       "first_meter_s": t.get("first_meter_s"),
                       "has_valid_finish": has_finish,
                       "return_discounted": t["score"].get("return_discounted"),
                       "alternate_discounted": (t["score"].get("alternate") or {}).get("return_discounted"),
                       "score_verdict": t["score"].get("verdict")})
    return {"falls": len(falls),
            "fall_finished": sum(1 for d in detail if d["has_valid_finish"]),
            "fall_dnf": sum(1 for d in detail if not d["has_valid_finish"]),
            "detail": detail}


def q2_fall_zone_histogram(trajs):
    """Q2: which zone do the falls land in? Zone labels come from m0_replay.ZONES (the axis
    owner), never from proximity to a zone boundary."""
    hist = {name: 0 for name in m0_replay.ZONE_NAMES}
    hist["unknown"] = 0
    for t in trajs:
        if t.get("fell"):
            z = t.get("fell_zone") or "unknown"
            hist[z] = hist.get(z, 0) + 1
    return hist


def fall_penalty_context(trajs, params, race_s):
    """The per-step cost of each observed fall, from REWARD_PARAMS (derived, not measured).

    The probe's fall term is front-loaded in the reward's remaining-time sense, but RACE_S is the
    30 s budget while the sprint race lasts ~2.3 s => every in-race fall costs about the same.
    """
    fall_pen = float(params.get("fall_pen", 0.0))
    w_time = float(params.get("w_time", 0.0))
    out = []
    for t in trajs:
        if not t.get("fell") or t.get("fell_at_s") is None:
            continue
        tt = float(t["fell_at_s"])
        out.append({"seed": t.get("seed"), "fell_at_s": tt,
                    "cost_per_step_while_fell": -(fall_pen + w_time * max(0.0, race_s - tt)) / 0.02})
    return {"fall_pen": fall_pen, "w_time": w_time, "race_s": race_s,
            "per_fall": out,
            "note": "derived from REWARD_PARAMS; the /0.02 scale is the source term's own"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--submission", required=True, help="dir holding policy.mlp.json")
    ap.add_argument("--config", required=True, help="the CURRENT reward config (scoring)")
    ap.add_argument("--seeds", default="8-15")
    ap.add_argument("--scale-cur", type=float, default=1.0,
                    help="firmware current-limit scale (1.0 = unmodified physics)")
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    seeds = probe.parse_seeds(a.seeds)
    pol = Path(a.submission).resolve() / "policy.mlp.json"
    if not pol.exists():
        print(f"missing policy: {pol}", file=sys.stderr)
        return 2

    arm = "probe"
    trajs, episodes, per_steps, vels, meta = audit.run_arm(arm, str(pol), a.config, seeds, a.scale_cur)
    q1 = q1_fall_has_valid_finish(trajs)
    q2 = q2_fall_zone_histogram(trajs)
    pen = fall_penalty_context(trajs, meta["params"], meta["race_s"])
    al = probe.per_step_speed_alignment(per_steps, vels)

    print(f"== H-R2 fall stratum: {a.submission} | config {a.config} | scale_cur {a.scale_cur:g} ==")
    print(f"seeds {seeds[0]}-{seeds[-1]} ({len(seeds)} episodes) | modified_physics={a.scale_cur != 1.0}")
    print(f"per-step reward vs vx: r={al['pearson_r'] if al['pearson_r'] is None else round(al['pearson_r'], 3)} "
          f"-> {al['verdict']}")
    print(f"\nQ1 fall trajectories with a valid finish time: {q1['fall_finished']}/{q1['falls']} "
          f"(fall_finished) | {q1['fall_dnf']} DNF")
    for d in q1["detail"]:
        print(f"    seed {d['seed']:>3}: fell at t={d['fell_at_s']} s, dist={d['fell_at_m']} m, "
              f"zone={d['fell_zone']}, finished={d['finished']} (finish_s={d['finish_s']}), "
              f"first_meter={d['first_meter_s']}, return_disc={d['return_discounted']}")
    print(f"\nQ2 fall zone histogram: {json.dumps(q2)}")
    for p in pen["per_fall"]:
        print(f"    seed {p['seed']:>3}: fall costs {p['cost_per_step_while_fell']:.1f}/step while fell=1")
    if q1["falls"] == 0:
        print("\n=> NO FALL observed on this seed set: the fall stratum is EMPTY here "
              "(report the observed rate, do not hunt for seeds)")

    out = {"schema": "e09-hr2-fall-stratum/1",
           "arm": {"policy": str(pol), "policy_sha256": meta["policy_sha256"], "config": a.config,
                   "scale_cur": a.scale_cur, "modified_physics": a.scale_cur != 1.0,
                   "seeds": seeds, "reward_params": meta["params"], "gamma": meta["gamma"],
                   "race_s": meta["race_s"]},
           "episode_cost": {"per_arm": len(seeds), "total": len(seeds),
                            "scope": "DEC:e09:h-r2-p1-minimal minimal step (1 arm x pre-frozen seeds)"},
           "q1_fall_has_valid_finish": q1,
           "q2_fall_zone_histogram": q2,
           "fall_penalty_context": pen,
           "per_step_speed_alignment": al,
           "trajectories": [{"seed": t["seed"], "first_meter_s": t["first_meter_s"],
                             "finish_s": t["finish_s"], "fell": t["fell"], "finished": t["finished"],
                             "fell_at_s": t["fell_at_s"], "fell_at_m": t["fell_at_m"],
                             "fell_zone": t["fell_zone"],
                             "return_discounted": t["score"].get("return_discounted"),
                             "alternate_discounted": (t["score"].get("alternate") or {}).get("return_discounted"),
                             "score_verdict": t["score"].get("verdict")} for t in trajs],
           "h_r2_pairing": {"pairs": 0, "inversions": 0,
                            "note": "single arm => no same-seed pairs; a partner arm at the SAME scale_cur is required for a D2-compliant H-R2 pairing (separate authorization)"}}
    if a.json:
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"\n-> {a.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
