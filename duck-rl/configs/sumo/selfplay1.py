"""Sumo self-play 1: continue from sumo-ba60 (the standing entry, rating 1576 #5) against the board's
actual failure modes.

Board replays (m_9ao1zf8ep9, m_1fsgd33o1h, m_mxgd6ri1gn, m_iczbh5mwt5) show the loss mode: the
opponent camps the ring centre and at 20 s it is nearer the centre (edge trace: opponent d ~0.02-0.04 m
from the centre, us ~0.10-0.13 m); house bots never reproduce this.

OPPONENT = mixed: ba60 itself (0.5, self-play), a camper duckscript (0.25, the centre-camping
gate), house:hard (0.25, strength guard). Single variable vs board_aligned: OPPONENT + --init.

Train with: train.py --config configs/sumo/selfplay1.py --label sumo-sp1 --minutes 20 --seed 1201 \
  --init submissions/sumo-ba60/ckpt.pt
"""
import os

from configs.sumo.board_aligned import *  # noqa: F401,F403

_BA60 = os.path.join(os.path.dirname(__file__), "../../submissions/sumo-ba60/submission.json")
_CAMPER = os.path.join(os.path.dirname(__file__), "../../../experiments/sumo-2026-12-16/camper.json")

OPPONENT = [(_BA60, 0.5), (_CAMPER, 0.25), ("house:hard", 0.25)]
EVAL_OPPONENTS = [_BA60, _CAMPER, "house:hard"]
# 16 seeds x 2 sides x 3 opponents = 96 rounds per eval (the 128-round eval took ~79 s)
TS_EVAL = dict(enabled=True, seeds="100-115", every_s=60.0, nice=10, select="best", final=True)
