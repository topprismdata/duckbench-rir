"""Cliff vs house:hard probe: baseline.py with OPPONENT house:hard (medium is saturated:
warm start cliff-climber@1 wins 100% — 32-0 start_eval + 9/9 in-loop TS evals at 1.00 pts/round).
1-minute run: start_eval gives the untrained win rate vs hard; final eval gives the trained one."""
from configs.cliff.baseline import *  # noqa: F401,F403

OPPONENT = "house:hard"
