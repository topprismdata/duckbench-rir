"""Ducky Steps (`steps`): E2a tau0.6 + D2* windowed yaw-rate penalty (single variable).

R4 (GPT round-4 verdict, APPROVE WITH CONDITIONS, 2026-12-06):
home/runs/steps_e2a_short/pstack/gpt-round4-answer-2026-12-06.md.
D2* = add a windowed yaw-rate penalty on top of the E2a tau0.6 base:
    R_yaw = -w_yaw * 1{0.4 < x < 1.7} * yaw_rate_euler^2
Window rationale (verified against home/scenes/steps.xml): step_1 spans x in [0.50, 0.64]
and steps 1..7 end at x=1.70, so the window covers the entire step-contact zone; an
open-ended (x > 0.4) form would punish the whole episode (GPT correction, round 4).
Observable (GPT R3 option B): Euler yaw rate = (yaw_cum - prev_yaw_cum) / 0.02, the
Tracker's wrapped atan2-heading accumulation (lab/duck.py yaw_of) -- the identical
convention calib_yaw.py used to calibrate the frozen dose.

Calibration (home/runs/steps_r4_d2/pstack/calib_yaw.{py,json}, plots in same dir):
  base = fall07 finishers (n=118, full 124-seed pool): E[yaw_rate^2 * mask] = 1.515,
  E[progress_rate] = 2.920 -> rho = w * 1.515 / 2.920.
  w_yaw@5%  = 0.0964  (primary; median normal-trajectory impact 4.95%, P90 7.5%)
  w_yaw@10% = 0.1928  (cap arm; median 9.9%, P90 15.0%)
  Discrimination: failure-group window yaw energy is 2.5-3.8x baseline finishers
  (fail_e1/finisher 3.78x, fail_e2a/finisher 2.47x, e2a_short/finisher 2.78x),
  so the penalty hits failure modes harder than normal trajectories.

Single variable vs E2a tau0.6 base: ONLY the yaw_pen term. Chain-init from the E2a
tau0.6 best ckpt. Gate v2.1 before any submit."""
import numpy as np

CHALLENGE = "steps"
PROGRAM = "programs/steps_hp090.json"  # `run` walks at vx 0.19, head_pitch 0.9 (frozen)
TRAINED_NODE = "run"
WARM_START = "alpha_walking"        # the actor's shape; the weights come from WARM_MLP
WARM_MLP = "home/runs/steps_train_v8/ts_eval/ckpt-100507648/policy.mlp.json"   # current incumbent (4.694 s)
INIT_STD = 0.1
LR = 1e-4  # the kit defaults
TARGETS = [14.25, 12.01]  # the board's medium and hard rows

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, end_s=20.0, term_at_end=False, act_rand=False)
REWARD_PARAMS = dict(progress=7.0, vx_min=-0.3, vx_max=1.2, lag=0.4, lag_sigma=0.15, v_ref=0.19, x_ref_max=4.09,
                     lateral=0.02, lat_sigma=0.15, heading=0.1, hdg_sigma=0.3, hdg_target=0.977, fall_s=0.7, success_b0_s=3.0,
                     success_per_s=1.0, episode_s=20.0, action_rate=0.2, launch_gain=4.0, launch_tau=0.6,
                     w_yaw=0.0964, yaw_x_lo=0.4, yaw_x_hi=1.7)


def reward(s, p):
    """Per-second rates over the state columns (duck_rl/env.py state_doc; torso_reach's: dist, finished, finish_now,
    finish_t)."""
    G = p["progress"] * p["v_ref"] + p["lag"] + p["lateral"] + p["heading"]   # the good-step rate (alive = 0)
    vx = (s["disp"][:, 0] - s["prev_disp"][:, 0]) / 0.02                       # along the lane, m/s
    x = s["disp"][:, 0]
    keep = np.exp(-(np.maximum(0.0, np.minimum(p["v_ref"] * s["t"], p["x_ref_max"]) - x) / p["lag_sigma"]) ** 2)
    hdg = (s["hdg"] + np.pi) % (2 * np.pi) - np.pi
    launch_w = 1.0 + p["launch_gain"] * np.exp(-s["t"] / p["launch_tau"])
    yaw_win = ((x > p["yaw_x_lo"]) & (x < p["yaw_x_hi"])).astype(np.float64)
    yaw_rate_euler = (s["yaw_cum"] - s["prev_yaw_cum"]) / 0.02   # Euler-convention yaw rate, rad/s
    return {
        "progress": p["progress"] * launch_w * np.clip(s["upright"], 0.0, 1.0) ** 2 * np.clip(vx, p["vx_min"], p["vx_max"]),
        "lag": p["lag"] * keep,
        "lateral": p["lateral"] * keep * np.exp(-(s["y"] / p["lat_sigma"]) ** 2),
        "heading": p["heading"] * keep * np.exp(-((hdg - p["hdg_target"]) / p["hdg_sigma"]) ** 2),  # FLIP: reward hdg ~= 56 deg
        "fall": -(p["fall_s"] * G / 0.02) * s["fell"],
        "finish": (p["success_b0_s"] + p["success_per_s"] * np.maximum(p["episode_s"] - s["t"], 0.0)) * G / 0.02
                  * s["finish_now"],
        "smooth": -p["action_rate"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
        "yaw_pen": -p["w_yaw"] * yaw_win * yaw_rate_euler ** 2,  # D2*: windowed Euler yaw-rate penalty (GPT R3 option B)
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=50.0, nice=10, select="best", final=True)