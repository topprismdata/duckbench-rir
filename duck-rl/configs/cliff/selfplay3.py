"""Cliff self-play iteration 3 (final4): continue from the standing best (cliff-final3 select-best
ckpt-2752512, the 9-0 rating-2399 policy that swept quacker-yyc 6-0 x3) with OPPONENT = that same
policy's strategy file. Round-4 gate adds the recorded stop condition: net summit time MUST drop
below final3's 2.5 s line (house falls are expected to keep drifting up; time is the acceptance
metric). If time does not drop, the pure self-play template is retired per the drift ledger.
Train with train.py --init <ckpt-2752512.pt>."""
from configs.cliff.baseline import *  # noqa: F401,F403
import os

OPPONENT = os.path.join(os.path.dirname(__file__),
                        "../../candidates/cand-cliff-final3/submission.json")
