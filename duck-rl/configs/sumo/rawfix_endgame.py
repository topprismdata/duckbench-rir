"""Sumo rawfix + endgame-distance reward (planned next arm if rawfix gate fails on timeout-distance).

Single variable vs raw_host_fixed: + w_endgame=2.0 on t>=15 (d_opp - d_self), clipped +-0.5 (per-second rate).
Rationale: rated losses vs top4 are overwhelmingly "further from the centre at the time-out" (K113 §3);
AutomataLeague rewards are whole-episode (terminal distance aligned); board_aligned's terms are all
pre-endgame. Init from sumo-rawfix ckpt (--init), 30 min.

Train: train.py --config configs/sumo/rawfix_endgame.py --label sumo-rfix-end --minutes 30 --seed 1204 \
  --init submissions/sumo-rawfix/ckpt.pt
"""
import numpy as np

from configs.sumo.raw_host_fixed import *  # noqa: F401,F403
from configs.sumo import board_aligned as _ba

REWARD_PARAMS = dict(_ba.REWARD_PARAMS, w_endgame=2.0)


def reward(s, p):
    r = _ba.reward(s, p)
    late = (s["t"] >= 15.0)
    r["endgame"] = p["w_endgame"] * late * np.clip(s["d_opp"] - s["d_self"], -0.5, 0.5)
    return r
