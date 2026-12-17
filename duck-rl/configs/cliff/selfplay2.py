"""Cliff self-play iteration 2 (final3): continue from the standing best (cliff-final2 select-best
ckpt-8503296, the policy that rated 2001→2057 and narrowed quacker-yyc to 2½-3½) with OPPONENT =
that same policy's strategy file. Same template as final2: training and the TS gate race the real
bar; house tiers stay as regression guards only. Acceptance: TS head-to-head > 50% (target 1.000),
house tiers 32-0, aggregate falls <= final2's anchors (hard 7 / medium 9 / easy 9). Train with
train.py --init <ckpt-8503296.pt>."""
from configs.cliff.baseline import *  # noqa: F401,F403
import os

OPPONENT = os.path.join(os.path.dirname(__file__),
                        "../../candidates/cand-cliff-final2/submission.json")
