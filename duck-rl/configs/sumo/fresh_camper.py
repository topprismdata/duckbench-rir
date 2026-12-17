"""Sumo fresh arm (sumo-fc1): re-run the recipe that produced the standing entry (fresh from stock,
60 min, board_aligned field) with two board-relevant additions:

- OPPONENT adds the camper gate (0.2): the board's dominant loss mode is a centred opponent we
  fail to dislodge (11/11 timeout losses end with d_self > d_opp; the camper gate reproduces it).
- reward adds the endgame term (w_endgame 2.0, t>=15, d_opp - d_self) and w_up 0.2 (stability;
  home-node self-falls cost 10-13 lost rounds per 112 on the camper gate).

Not an --init arm: sp1/sp2 (20 min, --init ba60, self-play fields) peaked near init and drifted.
Fresh from stock is the regime that demonstrably works (ba60: TS 0.789 -> 0.9297 over 60 min).
Train: train.py --config configs/sumo/fresh_camper.py --label sumo-fc1 --minutes 60 --seed 1201
"""
import os

import numpy as np

from configs.sumo.board_aligned import *  # noqa: F401,F403
from configs.sumo import board_aligned as _ba

_CAMPER = os.path.join(os.path.dirname(__file__), "../../../experiments/sumo-2026-12-16/camper.json")

OPPONENT = [("house:medium", 0.4), ("house:hard", 0.4), (_CAMPER, 0.2)]
EVAL_OPPONENTS = ["house:medium", "house:hard", _CAMPER]
TS_EVAL = dict(enabled=True, seeds="100-115", every_s=60.0, nice=10, select="best", final=True)

REWARD_PARAMS = dict(w_win=10.0, w_loss=10.0, w_draw=0.0, w_unbound=10.0, w_push=2.0, push_gap=0.25,
                     w_centre=0.5, w_up=0.2, w_smooth=0.05, w_endgame=2.0)


def reward(s, p):
    r = _ba.reward(s, p)
    late = (s["t"] >= 15.0)
    r["endgame"] = p["w_endgame"] * late * np.clip(s["d_opp"] - s["d_self"], -0.5, 0.5)
    return r
