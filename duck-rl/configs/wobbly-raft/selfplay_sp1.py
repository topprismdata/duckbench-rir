"""Wobbly Raft self-play iteration 2 (wobbly-sp2): continue from wobbly-sp1's select-best
(ckpt-9256960, TS head-to-head 0.656 vs A1, independent 30-18 on seeds 8-31, but house:hard
slipped 47->44/48 so sp1 was not submitted) with OPPONENT = sp1's own strategy file. Same
template as selfplay_a1.py; the only variable advanced is the opponent. Acceptance: TS
head-to-head vs sp1 > 50% (target 1.000), house:hard >= 47/48 (regression guard), then submit
if gates pass; until #1 (quacker-yyc 1912). Train with train.py --init <cliff-...ckpt-9256960.pt>."""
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

_SP1 = os.path.join(os.path.dirname(__file__), "../../submissions/wobbly-sp1/submission.json")
OPPONENT = _SP1
EVAL_OPPONENTS = None  # TS gate = head-to-head vs sp1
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
