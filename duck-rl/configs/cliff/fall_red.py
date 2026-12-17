"""Cliff fall-reduction continuation: --init from cliff-hard20's select-best (ckpt-9003008:
32-0 vs all three house tiers; falls 4/32 rounds vs hard, 12/32 vs medium and easy). The
fall -> stock get_up -> BACK recovery is the time leak that loses rated rounds vs community
agents (attempt e2eeroyaxin3 went 1-5 and 0-6). Reward re-weighted toward staying upright and
smooth actions (w_up 0.1->0.3, w_smooth 0.05->0.15); climb/close/win untouched so summit speed
and the win behavior keep their pressure. Train with train.py --init <ckpt-9003008.pt>."""
from configs.cliff.baseline import *  # noqa: F401,F403

REWARD_PARAMS = dict(w_win=10.0, w_loss=10.0, w_draw=0.0, w_unbound=3.0, w_climb=20.0, w_close=1.0,
                     w_up=0.3, w_smooth=0.15)
