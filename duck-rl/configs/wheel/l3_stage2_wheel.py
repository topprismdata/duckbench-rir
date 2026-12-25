"""Hamster wheel (`wheel`) — L3 stage 2 (raw host two-phase, PREREG_L3.md frozen 2026-12-25):
raw-host FLAT pre-train (stage 1, configs/base/move.py BASE_MOVE=walk_forward on sprint flat floor)
→ this stage 2 enters the wheel with HOST raw + the public phase feed, initialized from the stage-1
raw-host-native flat gait (WARM_MLP) instead of stock alpha_walking.

Single variable vs K122 arm A (wheel_raw_feed.py): the warm start. Arm A: stock alpha_walking (no
raw-host locomotion, OOD obs mask had to be learned inside the wheel task; 60 min → 6.72 s, steady
θ 19.18°). Arm B: walk-stand move (sol@1) → OOD, 0/32 (0.34 s fall: obs mask 55/56 + no yaw loop).
Stage 2 prediction: warm from a raw-host-native flat gait, the run reaches finishes faster than arm
A (~25 min) and the steady θ basin lifts above arm A's 19.18° toward the champion's 23.4°+.

Everything else identical to configs/wheel/wheel_raw_feed.py (program, HOST raw, RAW_COMMAND vx 0.4,
baseline wheel reward verbatim, INIT_STD 0.12, LR 1e-4 adaptive, WARMUP 20, TS eval 100-115
select best). Launch: --label wheel-l3-s2-wheel --minutes 60 --seed 1221 --init? no: WARM_MLP only.
"""
import numpy as np

CHALLENGE = "wheel"
PROGRAM = "programs/wheel-raw-feed.json"
TRAINED_NODE = "run"
WARM_START = "alpha_walking"
WARM_MLP = "submissions/wheel-l3-s1-flat/policy.mlp.json"  # stage-1 raw-host flat gait (L3 phase 1)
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
