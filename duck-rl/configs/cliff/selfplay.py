"""Cliff self-play iteration (final2): continue from the standing best (cliff-hard20 select-best
ckpt-9003008) with OPPONENT = that same policy's strategy file, so training and the TS gate race
the real bar instead of the saturated house tiers (house gate ties at 1.000 while fall rate drifts
3-4x — measured on hard20's own checkpoints). Reward unchanged; the only change vs hard20 is the
opponent. Acceptance: TS head-to-head win rate > 50%, house tiers stay 32-0, falls <= old anchors
(hard 4 / medium 12). Train with train.py --init <ckpt-9003008.pt>."""
from configs.cliff.baseline import *  # noqa: F401,F403
import os

OPPONENT = os.path.join(os.path.dirname(__file__),
                        "../../candidates/cand-cliff-base/submission.json")
