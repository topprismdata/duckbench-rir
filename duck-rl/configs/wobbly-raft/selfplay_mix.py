"""Wobbly Raft iteration 3 (wobbly-sp3): from wobbly-sp1's select-best ckpt-9256960 (TS head-to-head
0.656 vs A1; held-out 40-63 60%; house:hard slipped 47->44/48). OPPONENT = mixed [A1 strategy
(0.8), house:hard (0.2)] so training keeps the sp1 edge vs A1 while repairing the house:hard
regression guard. TS eval over both opponents; acceptance: A1 head-to-head > 50% (target 1.000),
house:hard >= 46/48, then submit if both pass; until #1 (quacker-yyc 1912). Train with
train.py --init <wobbly-sp1/ckpt-9256960.pt>."""
import numpy as np
import os

CHALLENGE = "wobbly-raft"
PROGRAM = "programs/wobbly-raft-a1.json"
TRAINED_NODE = ["hold", "seek", "left", "right"]
WARM_START = "alpha_walking"
WARM_MLP = "raft-holder@1"
HOST = "raw"
RAW_COMMAND = {"hold": {"vx": 0.0}, "seek": {"vx": 0.25, "wz": 0.05}, "left": {"vx": 0.25, "wz": 0.6}, "right": {"vx": 0.25, "wz": -0.6}}
INIT_STD = 0.1
LR = 1e-4
GAMMA = 0.995
STAGGER_START = True

_A1 = os.path.join(os.path.dirname(__file__),
                   "../../../experiments/wobbly-r60-night-2026-12-14/r65_variantA/submission.json")
OPPONENT = [(_A1, 0.8), ("house:hard", 0.2)]
EVAL_OPPONENTS = [_A1, "house:hard"]
UNBOUND = "end"

REWARD_PARAMS = dict(w_win=10.0, w_loss=3.0, w_unbound=5.0, w_centre=0.5, w_attack=1.0, w_up=0.1, w_smooth=0.05)


def reward(s, p):
    return {
        "win": p["w_win"] * s["won"] / 0.02,
        "loss": -p["w_loss"] * s["lost"] / 0.02,
        "unbound": -p["w_unbound"] * s["unbound"] / 0.02,
        "centre": -p["w_centre"] * s["d_self"],
        "attack": p["w_attack"] * np.clip(s["opp_out_speed"], -0.3, 0.3),
        "upright": p["w_up"] * s["upright_self"],
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
    }


TS_EVAL = dict(enabled=True, seeds="200-215", every_s=90.0, nice=10, select="best", final=True)
