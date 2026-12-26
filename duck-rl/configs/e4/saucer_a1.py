"""Saucer (`saucer`): A-N1 probe — remove the redundant current-rate spin term; keep peak-increment only.
Same as configs/e4/saucer_gentle.py except w_spin=0.0 (down from 0.3). The Challenge metric is the disc's
peak rpm; the "peak" term (dpeak, summed) is already the peak-increment reward. The "spin" term (current
clockwise rate, cw) is a bad proxy for the peak goal and is removed. Single-variable ablation.
"""
import numpy as np

CHALLENGE = "saucer"
PROGRAM = "programs/saucer-clever.json"
TRAINED_NODE = "run"
WARM_START = "alpha_walking"
WARM_MLP = "saucer-spinner@1"
INIT_STD = 0.05
LR = 1e-4
LR_FIXED = 5e-5
WARMUP_ITERS = 10

ENV = dict(start="spawn", fall="tilt45", act_rand=False, end_on_stop=True)
TERM_AT_END = True
R_DISC = 0.7125
REWARD_PARAMS = dict(w_peak=0.3, w_spin=0.0, mass_k=0.75, m_ref=2.5, w_drive=1.0, y_lo=-0.2, y_hi=0.5,
                     w_alive=0.2, fall_pen=1.0, w_edge=10.0, r_safe=R_DISC - 0.12, w_smooth=0.05)


def reward(s, p):
    y = s["r"] * np.sin(s["phi"])
    mw = (s["disc_mass"] / p["m_ref"]) ** p["mass_k"]
    on = 1.0 - s["out"]
    return {
        "peak": p["w_peak"] * mw * s["dpeak"] / 0.02,
        "spin": p["w_spin"] * mw * s["cw"],
        "drive": p["w_drive"] * np.clip(y, p["y_lo"], p["y_hi"]) * on,
        "alive": p["w_alive"] * s["up32"] * (1.0 - s["fell"]) * on,
        "fall": -p["fall_pen"] * s["fell"] / 0.02 * on,
        "edge": -p["w_edge"] * np.maximum(0.0, s["r"] - p["r_safe"]) * on,
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=50.0, nice=10, select="best", final=True)
