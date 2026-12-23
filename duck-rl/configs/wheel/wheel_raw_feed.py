"""Hamster wheel (`wheel`) — W-RF (new command space): raw-host move trained with the public
phase-aware feed on programs/wheel-raw-feed.json.

Why: all same-basin reward reweightings failed (K09/K33b/K38/K41/K75/K102, signed5 12-21 FAIL), and
grafting the wz feed onto the walk-stand 5.08 weights was OOD (K102: three panels slower). The
remaining lever (K102 §4) is a NEW move trained in the feed/raw command space from a NEW
initialization (stock alpha_walking; the walk-stand uphill basin is not loaded).

Single variable vs the walk-stand baseline lineage:
  - WARM start: stock alpha_walking (no WARM_MLP) — new gait basin
  - HOST "raw" with RAW_COMMAND vx 0.4 (the raw slot value alpha_walking was trained with; same
    value walk_command_vx(0.19) maps to) plus the node's duck-program/2 feed (feed replaces wz and
    body_0..body_4 every 10 Hz program tick; body slots are only live on the raw host)
  - PROGRAM adds the feed + `set launch_heading` (public #1 duckscript structure, no weights copied)
  - reward = wheel baseline reward verbatim (no permanent posture/theta term)
Everything else (CHALLENGE, ENV, LR, actor 61 -> 14, TS eval select best) = baseline.

Pre-registration: experiments/wheel-raw-feed-2026-12-24/PREREG.md (frozen before launch).
"""
import numpy as np

CHALLENGE = "wheel"
PROGRAM = "programs/wheel-raw-feed.json"
TRAINED_NODE = "run"
WARM_START = "alpha_walking"  # stock graph; no WARM_MLP: new basin (stock 0/32 on check seeds)
HOST = "raw"
RAW_COMMAND = {"run": {"vx": 0.4}}  # raw policy units (alpha_walking's trained vx command for ~0.19 m/s)
INIT_STD = 0.12
LR = 1e-4
LR_FIXED = None  # the adaptive LR
WARMUP_ITERS = 20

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
