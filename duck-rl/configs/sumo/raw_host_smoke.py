"""SUMO R1 SMOKE CONFIG — authorized by DUCKBENCH-SUMO-HE-SMOKE-01 ONLY.

Limits: label sumo-r1-smoke, max 1 minute, ONE launch, seeds 0-7 only,
TS_EVAL disabled (no DEV access), checkpoint never reused as a training start,
never touches SELECTION (132-167) or FINAL (232-263).
Purpose: EXPORT_RELOAD_COMMAND_FEED_VERIFICATION.

Original R1 config: raw_host.py — raw host replication (R1): board_aligned with ONE delta — HOST "raw".

Same recipe that produced ba60 (medium 0.5 + hard 0.5 field, board_aligned reward,
60 min, alpha_walking warm start), but the trained move on [home, face, push, find]
is a raw-host move: the 14 outputs drive the body directly (no stock-walk velocity
ceiling, posture controllable), still steered per tick by the duckscript's feed.

Hypothesis H-E (2026-12-20): the walk-stand command host caps contact gait quality;
rated play loses the 20-s distance contest (103 timeout round-losses / 300 rounds
plus 26 timeout draws, draw_band_m 0.03) and falls 0.6/round under contact.
"""
import numpy as np

CHALLENGE = "sumo"
PROGRAM = "programs/sumo-roles.json"
TRAINED_NODE = ["home", "face", "push", "find"]
WARM_START = "alpha_walking"
HOST = "raw"
INIT_STD = 0.1
LR = 1e-4
LR_FIXED = 5e-5
WARMUP_ITERS = 10
GAMMA = 0.995
STAGGER_START = True

OPPONENT = [("house:medium", 0.5), ("house:hard", 0.5)]
EVAL_OPPONENTS = ["house:medium", "house:hard"]
UNBOUND = "skip"

REWARD_PARAMS = dict(w_win=10.0, w_loss=10.0, w_draw=0.0, w_unbound=10.0, w_push=2.0, push_gap=0.25, w_centre=0.5,
                     w_up=0.1, w_smooth=0.05)


def reward(s, p):
    near = s["gap"] < p["push_gap"]
    return {
        "win": p["w_win"] * s["won"] / 0.02,
        "loss": -p["w_loss"] * s["lost"] / 0.02,
        "draw": p["w_draw"] * s["draw"] / 0.02,
        "unbound": -p["w_unbound"] * s["unbound"] / 0.02,
        "push": p["w_push"] * near * np.clip(s["opp_out_speed"], -0.5, 0.5),
        "centre": -p["w_centre"] * s["d_self"],
        "upright": p["w_up"] * s["upright_self"],
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
    }


TS_EVAL = dict(enabled=False)  # SMOKE-01: no DEV pool access
