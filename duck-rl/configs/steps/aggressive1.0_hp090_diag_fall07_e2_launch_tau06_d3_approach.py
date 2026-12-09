"""Ducky Steps (`steps`): E2a tau0.6 + D3 approach-region windowed yaw-rate penalty (H_B fix).

D3 = D2* (windowed yaw-rate penalty) with the window extended DOWN to cover the
pre-window (approach) region, fixing root cause H_B:

H_B (diagnosed on the d2yaw candidate): the d2yaw window [0.4, 1.7] suppressed the
in-window yaw rate (rate_win_rms 1.935 -> 1.712; paired mean -0.216, 88/100 seeds improved; corrected
2026-12-06: an earlier revision cited y_win_rms 0.144 -> 0.090, but y_win_rms is the lateral-position
RMS (diag_d2yaw.py:111), not a yaw metric) but the total yaw drift got WORSE
(0.209 -> 0.274). The yaw error migrated to the unpenalized pre-window region: free
spin at x < 0.4 added +0.276 rad of drift (p = 1.6e-30). The post-step region x > 1.7
is flat (p = 0.089), not a drift driver. So the fix extends the window down toward the
spawn to cover the approach spin, keeping it BOUNDED (GPT R4 rejected the open-ended
x > 0.4 form).

    R_yaw = -w_yaw * 1{0.0 < x < 1.7} * yaw_rate_euler^2

Window rationale (verified against home/scenes/steps.xml): step_1 spans x in
[0.50, 0.64] and steps 1..7 end at x=1.70, so the upper bound stays at 1.70 (the
step-contact zone end); the lower bound 0.0 covers the whole approach (pre-window)
where the d2yaw free-spin migrated. Bounded [0.0, 1.7], not open-ended.

Recalibration (home/runs/steps_r4_d2/pstack/calib_yaw_wide.{py,json}, base = fall07
finishers n=118): extending the lower bound 0.4 -> 0.0 barely moves the base-finisher
in-window yaw energy (e_y2 1.515 -> 1.633, +8%), so holding the rho = 5% contract only
requires w_yaw 0.0964 -> 0.0894 (e_pr_full = 2.920 unchanged). This does NOT
over-punish good trajectories; failure groups keep 2.2-3.1x the base in-window yaw
energy (fail_e1 3.11x, fail_e2a 2.23x, e2a_short 2.53x). The [0.0, 3.99] arm nearly
doubles e_y2 to 2.84 and is over-extension; x > 1.7 is flat, so the upper bound stays.

Single variable vs d2yaw: ONLY the yaw-window lower bound (0.4 -> 0.0) plus the w_yaw
recalibration forced by it (0.0964 -> 0.0894, holds rho = 5%). Chain-init from the E2a
tau0.6 best ckpt (steps_e2a_launch/ckpt-87007232.pt). Gate v2.1 before any submit."""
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
                     w_yaw=0.0894, yaw_x_lo=0.0, yaw_x_hi=1.7)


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
        "yaw_pen": -p["w_yaw"] * yaw_win * yaw_rate_euler ** 2,  # D3: windowed Euler yaw-rate penalty over approach+steps (H_B fix)
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=50.0, nice=10, select="best", final=True)