"""Sumo arm push_up: from sumo-ba60 (standing entry, 1582 #5), raise the push & stability levers that
cliff's winning arms used (w_up 0.1->0.2) plus a stronger push signal (w_push 2.0->4.0) to address
the board loss mode: at 20 s we were further from the centre than the opponent (replays:
m_9ao1zf8ep9, m_1fsgd33o1h, m_mxgd6ri1gn; our 11 timeout losses in the camper gate all end with
d_self > d_opp). Training field stays board_aligned's [medium 0.5, hard 0.5] so the board-ish
distribution is kept; camper is NOT in OPPONENT (self-play fields made sp1/sp2 drift).
Single variable vs board_aligned: reward params w_up 0.2, w_push 4.0; --init ba60 ckpt."""
from configs.sumo.board_aligned import *  # noqa: F401,F403
import numpy as np

REWARD_PARAMS = dict(w_win=10.0, w_loss=10.0, w_draw=0.0, w_unbound=10.0, w_push=4.0, push_gap=0.25,
                     w_centre=0.5, w_up=0.2, w_smooth=0.05)
