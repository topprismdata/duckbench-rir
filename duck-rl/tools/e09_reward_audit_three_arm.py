"""Three-arm reward counterfactual audit (E09 plan Task 2 / BLK-04).

Runs the committed scorer (tools/e09_reward_probe.py) for the three historical sprint arms
(sn3, A1, B1) on one seed pool and reports BOTH levels:

  - per arm: the PRIMARY per-step reward-vs-speed alignment, the per-episode term totals, the
    fall-term shaping table, and the per-arm contrast (which has NO same-seed pairs by
    construction -- one policy yields one trajectory per seed);
  - across arms: the H-R1 / H-R2 same-seed ranking inversions over the MERGED trajectory list.
    Same-seed pairs only exist ACROSS arms, which is why the frozen plan pairs Task 2 with
    "sn3/A1/B1 on 8-15".

Zero training, no weights touched, no submission, no official scoring. Episode cost =
3 arms x len(seeds) (the plan's "historical three-arm replay <= 24" scope, dev pool 8-15);
those episode identities are the ones the E09 screen already replayed, re-derived here because
the reward audit needs the full per-transition state rows (plan line 62 permits re-running
historical episodes for missing rows).

    .venv/bin/python tools/e09_reward_audit_three_arm.py --seeds 8-15 \
        --json home/evals/e09-reward-audit/three-arm.json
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

import numpy as np  # noqa: E402

import train  # noqa: E402
from duck_rl.duel import load_runner  # noqa: E402
from duck_rl.env import DT, columns, make_unpack  # noqa: E402
from lab.duck import LAYOUT  # noqa: E402

import e09_reward_probe as probe  # noqa: E402
import m0_replay  # noqa: E402

ARMS = ("sn3", "a1", "b1")
# The reward function must be IDENTICAL across the arms or cross-arm scoring is invalid.
# sn_chain.py and sn_kl03.py differ only in DESIRED_KL / WARM_MLP (optimizer side).
ARM_CONFIG = {
    "sn3": "configs/sprint/sn_chain.py",
    "a1": "configs/sprint/sn_chain.py",
    "b1": "configs/sprint/sn_kl03.py",
}


def resolve_arm_policies():
    """Arm identity comes from ONE place: the screen's own locator (e09_launch_timing)."""
    from e09_launch_timing import resolve_policies
    return resolve_policies()


def reward_params_by_config(config_rels):
    """{config path: REWARD_PARAMS} for the arms' configs, loaded from the configs themselves."""
    out = {}
    for rel in sorted(set(config_rels)):
        cfg = train.load_config((HERE / rel).resolve())
        out[rel] = dict(getattr(cfg, "REWARD_PARAMS", {}))
    return out


def reward_params_identical(config_rels):
    """True iff every arm's config carries the same REWARD_PARAMS (the cross-arm invariant)."""
    sigs = reward_params_by_config(config_rels)
    return len({json.dumps(v, sort_keys=True) for v in sigs.values()}) == 1


def build_setup(config_rel, policy_json):
    """Mirror e09_reward_probe.main()'s replay setup, parameterised by config + policy."""
    cfg_path = (HERE / config_rel).resolve()
    cfg_mod = train.load_config(cfg_path)
    if callable(getattr(cfg_mod, "after_set", None)):
        cfg_mod.after_set()
    challenge = train.config_challenge(cfg_mod, cfg_path)
    prog_path = train.resolve(cfg_mod.PROGRAM)
    compiled = train.compile_program(challenge, prog_path,
                                     HERE / "home" / "m0_replay" / f"compiled-{Path(prog_path).stem}.json")
    env_cfg = train.env_config(cfg_mod, challenge, compiled)
    runner = load_runner(Path(policy_json).resolve())
    return cfg_mod, env_cfg, runner


def run_arm(arm, policy_json, config_rel, seeds, scale_cur: float = 1.0):
    """Replay + score one arm; returns (trajs, episodes, per_step, vels, meta).

    scale_cur != 1.0 scales the firmware current limit (m0_replay applies bam.P[5] *= scale_cur)
    => a MODIFIED-PHYSICS arm, which cannot serve as a same-physics paired comparison.
    """
    cfg_mod, env_cfg, runner = build_setup(config_rel, policy_json)
    info = env_cfg["info"]
    cols = columns(info)
    fell_i = LAYOUT["fell"][0]
    params = dict(getattr(cfg_mod, "REWARD_PARAMS", {}))
    unpack = make_unpack(info)
    gamma = float(getattr(cfg_mod, "GAMMA", 0.99))
    race_s = float(getattr(cfg_mod, "RACE_S", 30.0))
    comp = {"term": "fall", "w_time": params.get("w_time", 0.5), "race_s": race_s}

    episodes, per_steps, vels, trajs = [], [], [], []
    for s in seeds:
        S, total_t, ft, fell = probe.rollout(env_cfg, runner, cols, fell_i, s, scale_cur)
        rec, ps, v = probe.audit_episode(info, cfg_mod, params, S)
        rec.update(seed=s, total_t=total_t, finished=bool(ft < 29.9), fell=fell)
        episodes.append(rec)
        per_steps.append(ps)
        vels.append(v)
        duck = unpack(S)
        cross = np.where(duck["metric"] >= 1.0)[0]
        first_meter_s = float(duck["t"][cross[0]]) if len(cross) else None
        # Fall locality, derived from this repo's own zone axis (m0_replay.ZONES): the first tick
        # whose fell flag is set gives the fall time and the distance it happened at.
        fell_mask = np.asarray(duck["fell"], dtype=float) > 0.5
        if fell_mask.any():
            fi = int(np.argmax(fell_mask))
            fell_at_s = float(duck["t"][fi])
            fell_at_m = float(duck["metric"][fi])
            fell_zone = m0_replay.zone_at(fell_at_m)
        else:
            fell_at_s = fell_at_m = None
            fell_zone = None
        term_names = sorted(rec["terms"].keys())
        weights = probe.trainer_weights(cfg_mod, term_names)
        reward_terms = train.reward_fn(cfg_mod, params)
        sc = probe.score_reward(S, unpack, reward_terms, weights, dt=DT, gamma=gamma,
                                early_fall_component=comp)
        trajs.append({"score": sc, "seed": s, "first_meter_s": first_meter_s,
                      "finish_s": total_t if rec["finished"] else None,
                      "fell": fell, "finished": rec["finished"], "arm": arm,
                      "fell_at_s": fell_at_s, "fell_at_m": fell_at_m, "fell_zone": fell_zone})
    meta = {"params": params, "gamma": gamma, "race_s": race_s,
            "config": config_rel, "scale_cur": scale_cur,
            "policy_sha256": hashlib.sha256(Path(policy_json).read_bytes()).hexdigest()}
    return trajs, episodes, per_steps, vels, meta


def merge_arms(per_arm_trajs):
    """Flatten {arm: [traj]} into one list (same-seed pairs then exist across arms)."""
    out = []
    for arm in ARMS:
        out.extend(per_arm_trajs.get(arm, []))
    return out


def hr1_objective_inversions(trajs):
    """The plan's H-R1 reading, computed independently of the alternate reward.

    probe.analyze_contrast counts an inversion when the CURRENT and the ALTERNATE reward order a
    same-seed clean pair oppositely. The alternate (fall remaining-time removed) differs from the
    current reward ONLY where fell > 0, so on the clean_finish stratum current == alternate and
    the tool's own H-R1 is structurally 0 -- it cannot detect the objective misalignment the plan
    asks about ("same-seed ranking inversions among trajectories with earlier first meter AND
    earlier overall finish").

    This function computes that predicate directly: over same-seed pairs with a consistent
    objective-speed ordering, count the pairs where the current discounted return prefers the
    SLOWER trajectory. Reported ALONGSIDE the tool's H-R1/H-R2, never in place of them.
    """
    clean = [t for t in trajs if t["finished"] and not t["fell"]]
    by_seed = {}
    for t in clean:
        by_seed.setdefault(t["seed"], []).append(t)
    pairs = inv = 0
    for ts in by_seed.values():
        for i in range(len(ts)):
            for j in range(i + 1, len(ts)):
                a, b = ts[i], ts[j]
                if None in (a["first_meter_s"], b["first_meter_s"], a["finish_s"], b["finish_s"]):
                    continue
                a_faster = a["first_meter_s"] < b["first_meter_s"] and a["finish_s"] < b["finish_s"]
                b_faster = b["first_meter_s"] < a["first_meter_s"] and b["finish_s"] < a["finish_s"]
                if not (a_faster or b_faster):
                    continue
                pairs += 1
                fast, slow = (a, b) if a_faster else (b, a)
                if fast["score"]["return_discounted"] < slow["score"]["return_discounted"]:
                    inv += 1
    return {"pairs": pairs, "inversions": inv, "resolvable": pairs > 0}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--seeds", default="8-15")
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    seeds = probe.parse_seeds(a.seeds)

    config_rels = [ARM_CONFIG[arm] for arm in ARMS]
    if not reward_params_identical(config_rels):
        print("FAIL-CLOSED: the arms' configs do NOT share one REWARD_PARAMS; "
              "cross-arm reward scoring would be invalid.", file=sys.stderr)
        print(json.dumps(reward_params_by_config(config_rels), indent=1), file=sys.stderr)
        return 2

    policies = resolve_arm_policies()
    per_arm_trajs, per_arm_episodes, report = {}, {}, {}
    for arm in ARMS:
        pol = policies[arm]
        trajs, episodes, per_steps, vels, meta = run_arm(arm, pol, ARM_CONFIG[arm], seeds)
        per_arm_trajs[arm] = trajs
        per_arm_episodes[arm] = episodes
        al = probe.per_step_speed_alignment(per_steps, vels)
        contrast = probe.analyze_contrast(trajs)
        obj = hr1_objective_inversions(trajs)
        fin = sum(1 for e in episodes if e["finished"])
        nfall = sum(1 for e in episodes if e["fell"])
        report[arm] = {"policy": str(pol), "policy_sha256": meta["policy_sha256"],
                       "config": meta["config"], "reward_params": meta["params"],
                       "gamma": meta["gamma"], "race_s": meta["race_s"],
                       "episodes": len(episodes), "finished": fin, "falls": nfall,
                       "per_step_speed_alignment": al,
                       "per_arm_contrast": contrast,
                       "hr1_objective_inversions": obj,
                       "trajectories": [{"seed": t["seed"], "first_meter_s": t["first_meter_s"],
                                         "finish_s": t["finish_s"], "fell": t["fell"],
                                         "finished": t["finished"],
                                         "return_discounted": t["score"]["return_discounted"],
                                         "alternate_discounted": (t["score"]["alternate"] or {}).get("return_discounted"),
                                         "score_verdict": t["score"]["verdict"]} for t in trajs]}
        print(f"[audit] arm {arm}: {len(episodes)} episodes, finished {fin}, falls {nfall} | "
              f"per-step reward-vs-vx r={al['pearson_r'] if al['pearson_r'] is None else round(al['pearson_r'], 3)} "
              f"-> {al['verdict']}")
        print(f"[audit] arm {arm}: per-arm H-R1 {contrast['hr1']['inversions']}/{contrast['hr1']['pairs']} pairs "
              f"(one policy yields one trajectory per seed => no same-seed pairs within an arm)")

    merged = merge_arms(per_arm_trajs)
    cross = probe.analyze_contrast(merged)
    cross_obj = hr1_objective_inversions(merged)
    print(f"\n[audit] CROSS-ARM (merged {len(merged)} trajectories over {len(ARMS)} arms):")
    print(f"[audit]   H-R1 (tool: current-vs-alternate disagreement): {cross['hr1']['inversions']} inversions / "
          f"{cross['hr1']['pairs']} pairs (resolvable {cross['hr1']['resolvable']})")
    print(f"[audit]   H-R1-OBJECTIVE (plan wording: faster clean-finish earns LESS return): "
          f"{cross_obj['inversions']} inversions / {cross_obj['pairs']} pairs (resolvable {cross_obj['resolvable']})")
    print(f"[audit]   H-R2 (fall stratum): {cross['hr2']['inversions']} inversions / {cross['hr2']['pairs']} pairs "
          f"(resolvable {cross['hr2']['resolvable']})")
    print(f"[audit]   verdict: {cross['verdict']}  (DNF excluded from H-R1: {cross['excluded_dnf_from_hr1']})")
    print(f"[audit]   strata: {json.dumps(cross['strata'])}")
    print(f"[audit]   episode cost: {len(ARMS)} arms x {len(seeds)} seeds = {len(ARMS) * len(seeds)} replays")

    out = {"schema": "e09-reward-audit-three-arm/1",
           "seeds": seeds,
           "arms": report,
           "cross_arm": cross,
           "cross_arm_hr1_objective": cross_obj,
           "episode_cost": {"arms": list(ARMS), "per_arm": len(seeds), "total": len(ARMS) * len(seeds),
                            "scope": "plan Task 2/3 historical three-arm replay (<=24, dev pool 8-15)"},
           "reward_params_by_config": reward_params_by_config(config_rels),
           "reward_params_identical": True}
    if a.json:
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps(out, indent=1))
        print(f"\n-> {a.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
