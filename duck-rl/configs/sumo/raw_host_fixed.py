"""Sumo, raw host FIXED (R6): board_aligned with HOST "raw" and a raw-unit PROGRAM.

Why: R5's R1 arm (configs/sumo/raw_host.py) ran the program's walk-unit feeds ("0.19" m/s)
against the raw host's command slots (raw units: 0.4 = 0.19 m/s), and push's feed omitted
vx entirely (raw_command {} -> vx=0): the push node never advanced. So the raw host was
never fairly tested. This config binds RAW_COMMAND and uses programs/sumo-roles-raw.json
(home vx 0.4 / -0.3, push vx 0.4). Everything else = board_aligned (same field, reward,
warm start, LR, minutes).
"""
import numpy as np

from configs.sumo.board_aligned import *  # noqa: F401,F403

PROGRAM = "programs/sumo-roles-raw.json"
HOST = "raw"
RAW_COMMAND = {"home": {"vx": 0.4}, "face": {}, "push": {"vx": 0.4}, "find": {}}
