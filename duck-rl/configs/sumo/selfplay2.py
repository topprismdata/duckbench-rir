"""Sumo self-play 2: same opponent field as selfplay1, plus one reward term for the loss mode the
board replays show: at 20 s the opponent was nearer the ring centre (red zone shrinks to 0.30 m from
15 s). Reward being nearer the centre than the opponent during the last 5 s.

Single variable vs selfplay1: + "endgame" term, w_endgame=2.0 (clip +-0.5 m, per-second rate).
All other terms, OPPONENT, TS_EVAL unchanged.

s["t"] is a lab column of the duel state (lab.duck.LAYOUT incl. "t"; make_unpack merges it).
"""
import numpy as np

from configs.sumo.selfplay1 import *  # noqa: F401,F403
from configs.sumo import board_aligned as _ba

REWARD_PARAMS = dict(_ba.REWARD_PARAMS, w_endgame=2.0)


def reward(s, p):
    r = _ba.reward(s, p)
    late = (s["t"] >= 15.0)
    r["endgame"] = p["w_endgame"] * late * np.clip(s["d_opp"] - s["d_self"], -0.5, 0.5)
    return r
