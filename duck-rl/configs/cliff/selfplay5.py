"""Cliff self-play iteration 5 (final6): continue from the standing best (cliff-final5 select-best
ckpt-2007040, rating 2539 #1, 4x 6-0 sweeps incl quacker-yyc) with OPPONENT = that same policy's
strategy file. Template unchanged from final5 (w_up 0.2, w_smooth 0.05) — the only variable
advanced is the opponent. Acceptance: TS head-to-head > 50% (target 1.000), house tiers 32-0,
net summit time < 2.3 s (stop condition), falls <= final5 anchors (hard 13 / medium 16 / easy
14). Train with train.py --init <ckpt-2007040.pt>."""
from configs.cliff.baseline import *  # noqa: F401,F403
import os

REWARD_PARAMS = dict(w_win=10.0, w_loss=10.0, w_draw=0.0, w_unbound=3.0, w_climb=20.0, w_close=1.0,
                     w_up=0.2, w_smooth=0.05)

OPPONENT = os.path.join(os.path.dirname(__file__),
                        "../../candidates/cand-cliff-final5/submission.json")
