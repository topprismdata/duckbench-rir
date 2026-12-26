"""Hamster wheel (`wheel`): W-N1 probe — single-weight ablation of the turns (signed angular-displacement) term.
Same as configs/e4/wheel_w30.py except w_metric=30.0 (up from 20.0). The metric term is already the
signed angular-displacement reward (dmetric sums to turns reached); this ablation varies only its weight.
"""
import numpy as np

CHALLENGE = "wheel"
PROGRAM = "programs/wheel-run.json"
TRAINED_NODE = "run"
WARM_START = "alpha_walking"
WARM_MLP = "submissions/r17_w741/policy.mlp.json"
INIT_STD = 0.05
LR = 1e-4
LR_FIXED = None
WARMUP_ITERS = 30

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, act_rand=False)
R = 0.475
MGR = 3.43
FRIC = 0.12
DAMP = 0.9
RACE_S = 15.0
REWARD_PARAMS = dict(w_rim=30.0, w_ang=8.0, w_metric=30.0, w_finish=5.0, w_time=0.5, fall_pen=6.0, w_smooth=0.05,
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
