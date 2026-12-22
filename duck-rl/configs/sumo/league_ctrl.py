"""Sumo, league: board_aligned field + our own best policy (CTRL.final/v13) as a training opponent (R6).

WHY (K113 §11, literature + top4 forensics):
  - Board meta: top4 (rosclaw/quacker/lenant/shpq) lose almost exclusively "further from the
    centre at the time-out", i.e. slow centre-holding push duels; our v13 losses are the same
    shape. The board field is camping/mirror-push, not rush.
  - Chang et al. (robot sumo): a league / self-play against stronger diverse opponents beats a
    fixed weak field; whole-episode terms must pay for the terminal criterion.
  - K112 §2: camper_fast (raw rush) LOSES to ba60 0.21 -> aggression is not the lever; facing a
    strong, stable, centre-holding opponent is.
  - eg1 lesson (K113 §10): reward shaping overfits house opponents and breaks on fresh; a
    stronger TRAINING field shrinks train-vs-board field gap without touching the reward.

Single variable vs board_aligned: OPPONENT gains ("submissions/sumo-ctrl", 0.3) — CTRL.final,
the v13 board submission (rank 5, our best). Weights 0.4/0.3/0.3 (medium/hard/ctrl).
EVAL_OPPONENTS unchanged (house:medium+hard) so fresh-pairing vs ba60+CTRL stays comparable.

Train: train.py --config configs/sumo/league_ctrl.py --label sumo-league1 --minutes 60 --seed 1205
Acceptance: fresh pool 1020-1051, paired vs ba60 and CTRL.final (K110 calibre).
"""
from configs.sumo.board_aligned import *  # noqa: F401,F403

OPPONENT = [("house:medium", 0.4), ("house:hard", 0.3), ("submissions/sumo-ctrl", 0.3)]