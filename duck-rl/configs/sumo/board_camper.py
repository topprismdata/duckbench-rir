"""Sumo board_camper: single-variable arm over the CTRL recipe (board_aligned).

CTRL (`configs/sumo/board_aligned.py`, R5) trained on [medium 0.5, hard 0.5] - its weights
show a fresh-pool camper gain (pooled +0.062, P=0.91 across 3 pools) but a timeout-distance
weakness vs strong opponents (K110/K111). K76 hypothesis 1: contact-distribution layer -
adding the centre-holding camper to the field teaches the press to convert a static anchor.

Single variable vs CTRL: OPPONENT adds the camper gate (0.2, weight on top, medium/hard
weights untouched); EVAL_OPPONENTS add camper; reward, program, nodes, warm start, LR,
minutes, seed all unchanged from board_aligned. (fc1 added w_up/w_endgame at the same time
and was rejected for imbalance - this arm does not.)
"""
import os

from configs.sumo.board_aligned import *  # noqa: F401,F403

_CAMPER = os.path.join(os.path.dirname(__file__), "../../../experiments/sumo-2026-12-16/camper.json")

OPPONENT = [("house:medium", 0.5), ("house:hard", 0.5), (_CAMPER, 0.2)]
EVAL_OPPONENTS = ["house:medium", "house:hard", _CAMPER]
