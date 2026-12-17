"""Cliff self-play iteration 4 (final5): continue from the standing best (cliff-final4 select-best
ckpt-7757824, rating 2339 #1) with OPPONENT = that same policy's strategy file. New template vs
final4's pure self-play: a modest upright-weight bump (w_up 0.1 -> 0.2; w_smooth left at 0.05,
since fall1's smooth rise was confounded and GPT flagged smooth as suppressing corrective
motions) to address the fall drift (final4 aggregate 54, head-to-head 21) that cost a round vs
quacker-yyc (5-1 vs final3's 6-0 x3). Acceptance: TS head-to-head > 50% (target 1.000), house
tiers 32-0, net summit time < 2.4 s (stop condition), falls <= final4 anchors (hard 17 / medium
18 / easy 19). Train with train.py --init <ckpt-7757824.pt>."""
from configs.cliff.baseline import *  # noqa: F401,F403
import os

REWARD_PARAMS = dict(w_win=10.0, w_loss=10.0, w_draw=0.0, w_unbound=3.0, w_climb=20.0, w_close=1.0,
                     w_up=0.2, w_smooth=0.05)

OPPONENT = os.path.join(os.path.dirname(__file__),
                        "../../candidates/cand-cliff-final4/submission.json")
