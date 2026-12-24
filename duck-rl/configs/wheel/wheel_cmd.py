"""Hamster wheel (`wheel`) — L2: 5.08 champion warm start + wz feed + TRAINING-TIME command distribution
(K123/K124 falsified the "feed + warm start" pair as-is on two seeds; the frozen lever map
(docs/specs/2026-12-24-wheel-next-lever-literature-synthesis.md §4) orders L2 next: cover the command
distribution instead of single-point vx 0.19 — Cassie task-randomization / CHRL curricular principle).

Single variable vs `configs/wheel/wheel_wbf.py` (the W-B config, identical otherwise):
  - CMD_SCHEDULE = {"mode": "episode", "values": [0.10, 0.19]}: one draw per training episode
    (duck_rl/env.py reset: `rng.choice(vals)`), applied every tick as `ctrl.vx = cmd` (env.py step loop);
    eval (train=False) pins `vals[-1]` = 0.19, identical to the program's run-node params — so the
    official-program behaviour is unchanged and only the training distribution moves. No resampling
    mid-episode (mode "episode", same shape as configs/t2p/c1.py:18).

Pre-registration: experiments/wheel-cmd-2026-12-24/PREREG.md (frozen before launch).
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
CMD_SCHEDULE = {"mode": "episode", "values": [0.10, 0.19]}  # one draw per training episode (L2)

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
