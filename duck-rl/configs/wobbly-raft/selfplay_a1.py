"""Wobbly Raft self-play iteration 1 vs the standing best: the A1 program (r65_variantA, entry
er10ycl5woty, rating 1799 #2) used as OPPONENT so training and the in-loop TS gate race the real
bar instead of house bots (the house gate saturates; the leader is @quacker-yyc 1912). Same
template as the cliff self-play ladder: --init the standing best's ckpt, OPPONENT = its strategy
file, TS seeds 200-215 select best. Acceptance: TS head-to-head vs A1 > 50% (target 1.000),
house:hard >= 47/48, unbound/falls not rising, then submit if gates pass. Train with
train.py --init <r65_variantA/ckpt.pt>."""
import numpy as np
import os

CHALLENGE = "wobbly-raft"
PROGRAM = "programs/wobbly-raft-a1.json"
TRAINED_NODE = ["hold", "seek", "left", "right"]  # every walk and stand node (`up` = get_up stays stock)
WARM_START = "alpha_walking"  # the stock graph (the actor's shape); the weights come from WARM_MLP
WARM_MLP = "raft-holder@1"  # a raw card (knobs vx, wz): the hard Arena bot's move
HOST = "raw"
RAW_COMMAND = {"hold": {"vx": 0.0}, "seek": {"vx": 0.25, "wz": 0.05}, "left": {"vx": 0.25, "wz": 0.6}, "right": {"vx": 0.25, "wz": -0.6}}
INIT_STD = 0.1
LR = 1e-4
GAMMA = 0.995  # ~4 s ahead at 50 Hz
STAGGER_START = True  # a match is up to 1500 ticks: spread the envs over its seconds

_STANDING = os.path.join(os.path.dirname(__file__),
                         "../../../experiments/wobbly-r60-night-2026-12-14/r65_variantA/submission.json")
OPPONENT = _STANDING
EVAL_OPPONENTS = None  # TS gate = the same A1 strategy file (head-to-head)
UNBOUND = "end"

REWARD_PARAMS = dict(w_win=10.0, w_loss=3.0, w_unbound=5.0, w_centre=0.5, w_attack=1.0, w_up=0.1, w_smooth=0.05)


def reward(s, p):
    """Per-second rates over the state columns (duck_rl/challenges/wobbly_raft.py: Sumo's columns plus raft_tilt)."""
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
