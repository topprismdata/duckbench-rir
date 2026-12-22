"""Sumo board_aligned + endgame relative-distance reward (R6, single variable vs CTRL recipe).

Rationale (K113 §3/§9): rated losses vs top-4 are overwhelmingly "further from the centre at the
time-out" (rosclaw 7/12, quacker 8/12, lenant 10/12, shpq 9/12 of recent losses). Replays of our
v13 losses show the last 5 s (t=15-20, red zone 0.5->0.3) push us from d~0.13 to 0.30-0.37.
board_aligned's reward has no term for the relative centre distance that decides a timeout.
AutomataLeague's principle: whole-episode terms must pay for the terminal criterion.

Single variable vs board_aligned: + w_endgame=2.0 on t>=15, clip(d_opp - d_self, -0.5, 0.5)
per-second rate (max 2*0.5*5 = 5 < w_win 10; balanced). Everything else identical.

Train: train.py --config configs/sumo/ctrl_endgame.py --label sumo-eg1 --minutes 60 --seed 1204
"""
import numpy as np

from configs.sumo.board_aligned import *  # noqa: F401,F403
from configs.sumo import board_aligned as _ba

REWARD_PARAMS = dict(_ba.REWARD_PARAMS, w_endgame=2.0)


def reward(s, p):
    r = _ba.reward(s, p)
    late = (s["t"] >= 15.0)
    r["endgame"] = p["w_endgame"] * late * np.clip(s["d_opp"] - s["d_self"], -0.5, 0.5)
    return r
