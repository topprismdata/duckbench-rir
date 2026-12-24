"""Hamster wheel (`wheel`) — L1: 5.08 champion warm start trained WITH the quacker wz heading-hold
feed on the walk-stand host, plus a Kickstarting KL anchor to the frozen champion (Wolczyk et al. 2024;
W-B without the anchor FAILED the fresh S3 gate: 5.2538 vs 5.1362, K123).

Single variable vs `configs/wheel/wheel_wbf.py` (the W-B config, identical otherwise):
  - KS_COEF = 1.0, KS_DECAY_UPDATES = 2000: the MLX learner anchors the actor to a frozen snapshot of its
    initial policy with `ks_coef * E[D_KL(pi_teacher || pi_current)]`, decaying linearly to 0 over the first
    2000 updates (~16M steps). Critic untouched; the anchor only binds early training.
  - PROGRAM programs/wheel-run-wzfeed.json, WARM_MLP = the 5.08 board weights (mv_d1c7ce1fb098), host
    walk-stand, baseline reward verbatim, INIT_STD 0.05, LR 1e-4 adaptive, WARMUP_ITERS 30, TS eval 100-115.

Pre-registration: experiments/wheel-ks-2026-12-24/PREREG.md (frozen before launch).
"""
import numpy as np

CHALLENGE = "wheel"
PROGRAM = "programs/wheel-run-wzfeed.json"
TRAINED_NODE = "run"
WARM_START = "alpha_walking"  # the stock graph (the actor's shape)
WARM_MLP = "submissions/r37_wheel_chain_champ/policy.mlp.json"  # 5.08 board weights (mv_d1c7ce1fb098, ckpt-44007424, K102)
INIT_STD = 0.05
LR = 1e-4
LR_FIXED = None  # the adaptive LR
WARMUP_ITERS = 30
KS_COEF = 1.0
KS_DECAY_UPDATES = 2000

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, act_rand=False)
R = 0.475   # rim radius, m (info.props[0].geometry.radius)
MGR = 3.43  # duck weight torque at 90 deg, N m
FRIC = 0.12  # bearing frictionloss, N m (info.props[0].params)
DAMP = 0.9  # bearing damping, N m s / rad
RACE_S = 15.0  # the Challenge's duration = the result of a seed that never finishes (D-19)
REWARD_PARAMS = dict(w_rim=20.0, w_ang=8.0, w_metric=20.0, w_finish=5.0, w_time=0.5, fall_pen=6.0, w_smooth=0.05,
                     w_y=20.0, y_free=0.05)


def reward(s, p):
    """Per-second rates over the state columns (duck_rl/env.py state_doc; verbatim baseline wheel reward)."""
    rim = np.clip(s["rim_speed"], -0.2, 0.8)                         # forward rim speed, m/s
    th = np.radians(s["rim_angle_deg"])
    v_eq = np.clip(R * (MGR * np.sin(th) - FRIC) / DAMP, -0.2, 0.8)  # the rim speed the duck's lever arm would hold
    return {
        "rim": p["w_rim"] * rim,
        "angle": p["w_ang"] * v_eq,
        "metric": p["w_metric"] * s["dmetric"] / 0.02,                # sums to w_metric x the turns reached
        "finish": p["w_finish"] * s["finish_now"] / 0.02,             # one-off at the full turn
        "time": -p["w_time"] * (1.0 - s["finished"]),                 # every second before it costs
        "fall": -(p["fall_pen"] + p["w_time"] * np.maximum(0.0, RACE_S - s["t"])) * s["fell"] / 0.02,
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
        "lateral": -p["w_y"] * np.maximum(0.0, np.abs(s["y"]) - p["y_free"]),
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=50.0, nice=10, select="best", final=True)
