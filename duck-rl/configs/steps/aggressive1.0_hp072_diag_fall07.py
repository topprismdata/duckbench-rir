"""Ducky Steps (`steps`): aggressive1.0_hp090 with a diagonal-gait reward flip (path B).

Diagnosis: kb/K46-steps-leader-diagonal-gait-and-substep-forensics.md. The leader's
reference solution climbs the riser with a diagonal/sideslip gait: body yaw hdg ~= 56
deg (0.977 rad) while the world-frame motion direction is only ~= 5 deg; y drifts
0 -> 0.34 over the episode. The base aggressive1.0_hp090 rewards straight climbing
(heading rewards hdg ~= 0, lateral rewards y ~= 0), which mildly fights that gait.

This config (from-memory rewrite was WRONG; this matches aggressive1.0_hp090.py's
reward(s, p) structure exactly):
  - flips the heading term to reward hdg ~= hdg_target (0.977 rad ~= 56 deg),
  - reduces the lateral term (0.1 -> 0.02) so the policy is free to crab-walk
    (y drifts +y, so we do NOT flip lateral to reward y = 0.34).
Warm-started from the current incumbent ckpt-100507648 (4.694 s / 31-32 on 8-39).
"""
import numpy as np

CHALLENGE = "steps"
PROGRAM = "programs/steps_hp072.json"  # A6-2 single variable: head_pitch 0.72 (fall07 used 0.9); everything else identical
TRAINED_NODE = "run"
WARM_START = "alpha_walking"        # the actor's shape; the weights come from WARM_MLP
WARM_MLP = "home/runs/steps_train_v8/ts_eval/ckpt-100507648/policy.mlp.json"   # current incumbent (4.694 s)
INIT_STD = 0.1
LR = 1e-4  # the kit defaults
TARGETS = [14.25, 12.01]  # the board's medium and hard rows

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, end_s=20.0, term_at_end=False, act_rand=False)
REWARD_PARAMS = dict(progress=7.0, vx_min=-0.3, vx_max=1.2, lag=0.4, lag_sigma=0.15, v_ref=0.19, x_ref_max=4.09,
                     lateral=0.02, lat_sigma=0.15, heading=0.1, hdg_sigma=0.3, hdg_target=0.977, fall_s=0.7, success_b0_s=3.0,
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
        "heading": p["heading"] * keep * np.exp(-((hdg - p["hdg_target"]) / p["hdg_sigma"]) ** 2),  # FLIP: reward hdg ~= 56 deg
        "fall": -(p["fall_s"] * G / 0.02) * s["fell"],
        "finish": (p["success_b0_s"] + p["success_per_s"] * np.maximum(p["episode_s"] - s["t"], 0.0)) * G / 0.02
                  * s["finish_now"],
        "smooth": -p["action_rate"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=50.0, nice=10, select="best", final=True)
