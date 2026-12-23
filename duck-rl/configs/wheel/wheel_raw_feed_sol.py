"""Hamster wheel (`wheel`) — W-RF-B (arm B): same raw-host + feed command space as
wheel_raw_feed.py, but warm-started from the library's `wheel-runner-sol@1` (mv_6a60a772a618,
a walk-stand uphill move that already turns a wheel ~6.7 s) instead of stock alpha_walking.

Purpose: the from-stock arm A learns slowly (a new wheel gait from nothing); arm B tests the
same new command space (raw host + public phase feed) with a working wheel gait in the
initialization, so a 60-min run can show whether the feed/raw command space raises the steady
rim angle basin (gate: S2 seeds 320-351 paired vs 5.08 champion).

Only WARM_MLP differs from wheel_raw_feed.py (single variable).
"""
import numpy as np

CHALLENGE = "wheel"
PROGRAM = "programs/wheel-raw-feed.json"
TRAINED_NODE = "run"
WARM_START = "alpha_walking"
WARM_MLP = "wheel-runner-sol@1"  # mv_6a60a772a618 (walk-stand card), raw host overrides via HOST
HOST = "raw"
RAW_COMMAND = {"run": {"vx": 0.4}}
INIT_STD = 0.12
LR = 1e-4
LR_FIXED = None
WARMUP_ITERS = 20

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, act_rand=False)
R = 0.475
MGR = 3.43
FRIC = 0.12
DAMP = 0.9
RACE_S = 15.0
REWARD_PARAMS = dict(w_rim=20.0, w_ang=8.0, w_metric=20.0, w_finish=5.0, w_time=0.5, fall_pen=6.0, w_smooth=0.05,
                     w_y=20.0, y_free=0.05)


def reward(s, p):
    rim = np.clip(s["rim_speed"], -0.2, 0.8)
    th = np.radians(s["rim_angle_deg"])
    v_eq = np.clip(R * (MGR * np.sin(th) - FRIC) / DAMP, -0.2, 0.8)
    return {
        "rim": p["w_rim"] * rim,
        "angle": p["w_ang"] * v_eq,
        "metric": p["w_metric"] * s["dmetric"] / 0.02,
        "finish": p["w_finish"] * s["finish_now"] / 0.02,
        "time": -p["w_time"] * (1.0 - s["finished"]),
        "fall": -(p["fall_pen"] + p["w_time"] * np.maximum(0.0, RACE_S - s["t"])) * s["fell"] / 0.02,
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
        "lateral": -p["w_y"] * np.maximum(0.0, np.abs(s["y"]) - p["y_free"]),
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=50.0, nice=10, select="best", final=True)
