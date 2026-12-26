"""Ducky Steps (`steps`): v7's config (progress 7.0, vx_max 1.2) but the PROGRAM trains at head_pitch 0.9.

v7 (aggressive1.0.py) reached 4.90 s TS eval / 4.836 s on the check seeds with head_pitch 0.9 as a
*post-hoc* program knob -- but the policy itself was trained at head_pitch 0.72 (programs/steps.json),
so 0.9 was off-distribution for it. The probe said 0.9 beats 0.72 by ~0.15 s on check seeds 8-39 and
~0.05 s on independent seeds 40-71, but an off-distribution knob is a fragile win.

This config trains the policy at head_pitch 0.9 (programs/steps_hp090.json) so the posture the policy
learns is the posture it is evaluated in. Warm-started from v7's best (4.90 s) so it starts at the
current frontier instead of from scratch.

Reward is identical to v7: progress 7.0, vx_max 1.2 (the v2 lineage's stable values).
"""
import numpy as np

CHALLENGE = "steps"
PROGRAM = "programs/steps_hp090.json"  # `run` walks at vx 0.19, head_pitch 0.9 (tuned on the check seeds)
TRAINED_NODE = "run"
WARM_START = "alpha_walking"        # the actor's shape; the weights come from WARM_MLP
WARM_MLP = "home/runs/steps_train_v7/ts_eval/ckpt-72007680/policy.mlp.json"   # v7's best (4.90 s)
INIT_STD = 0.1
LR = 1e-4  # the kit defaults
TARGETS = [14.25, 12.01]  # the board's medium and hard rows

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, end_s=20.0, term_at_end=False, act_rand=False)
REWARD_PARAMS = dict(progress=7.0, vx_min=-0.3, vx_max=1.2, lag=0.4, lag_sigma=0.15, v_ref=0.19, x_ref_max=4.09,
                     lateral=0.1, lat_sigma=0.15, heading=0.1, hdg_sigma=0.3, fall_s=0.5, success_b0_s=3.0,
                     success_per_s=1.0, episode_s=20.0, action_rate=0.2)


def reward(s, p):
    """Per-second rates over the state columns (duck_rl/env.py state_doc; torso_reach's: dist, finished, finish_now,
    finish_t)."""
    G = p["progress"] * p["v_ref"] + p["lag"] + p["lateral"] + p["heading"]   # the good-step rate (alive = 0)
    vx = (s["disp"][:, 0] - s["prev_disp"][:, 0]) / 0.02                       # along the lane, m/s
    x = s["disp"][:, 0]
    keep = np.exp(-(np.maximum(0.0, np.minimum(p["v_ref"] * s["t"], p["x_ref_max"]) - x) / p["lag_sigma"]) ** 2)
    hdg = (s["hdg"] + np.pi) % (2 * np.pi) - np.pi
    return {
        "progress": p["progress"] * np.clip(s["upright"], 0.0, 1.0) ** 2 * np.clip(vx, p["vx_min"], p["vx_max"]),
        "lag": p["lag"] * keep,
        "lateral": p["lateral"] * keep * np.exp(-(s["y"] / p["lat_sigma"]) ** 2),
        "heading": p["heading"] * keep * np.exp(-(hdg / p["hdg_sigma"]) ** 2),
        "fall": -(p["fall_s"] * G / 0.02) * s["fell"],
        "finish": (p["success_b0_s"] + p["success_per_s"] * np.maximum(p["episode_s"] - s["t"], 0.0)) * G / 0.02
                  * s["finish_now"],
        "smooth": -p["action_rate"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=50.0, nice=10, select="best", final=True)
