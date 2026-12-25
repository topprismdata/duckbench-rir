"""Hamster wheel — WANG probe (PREREG_PROBE_WANG.md): permanent climb-incentive shift on the champion lineage.

Single variable vs the champion chain's FINAL (washout) reward (theta_chain.py raw 8 terms): w_ang 8.0 → 20.0.
No curriculum (flat), continuation from champion weights (INIT_STD 0.05). The r37 chain paid for high θ only
TRANSIENTLY (θ*-target penalty, λ→0 washout over the last 20% of training) — its shipped policy is the raw-reward
attractor (steady θ 23.4°, strict attractor per K134). This probe trains a policy whose OWN reward keeps paying
the climb: a different attractor question, never tested. Budget 20 min, seed 1230; GO rule frozen in the prereg:
steady θ lift ≥ +1.0° vs champion same-harness (tools/theta_replay.py, seeds 900-903).
"""
import numpy as np

CHALLENGE = "wheel"
PROGRAM = "programs/wheel-run.json"
TRAINED_NODE = "run"
WARM_START = "alpha_walking"
WARM_MLP = "submissions/r37_wheel_chain_champ/policy.mlp.json"  # champion weights (continuation)
INIT_STD = 0.05
LR = 1e-4
LR_FIXED = None
WARMUP_ITERS = 10

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, act_rand=False)
R = 0.475
MGR = 3.43
FRIC = 0.12
DAMP = 0.9
RACE_S = 15.0
REWARD_PARAMS = dict(w_rim=20.0, w_ang=20.0, w_metric=20.0, w_finish=5.0, w_time=0.5, fall_pen=6.0, w_smooth=0.05,
                     w_y=20.0, y_free=0.05)  # single variable: w_ang 8→20; everything else = champion raw reward


def reward(s, p):
    """theta_chain.py's raw 8 terms verbatim (its washout reward), w_ang raised."""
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
