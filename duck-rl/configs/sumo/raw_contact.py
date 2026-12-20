"""Sumo, raw contact gait (R2): train a RAW-host move on the contact nodes home+push,
ba60 frozen on face/find, library moves elsewhere. One delta family vs ba60: the host.

WHY
  Rated play (last 50 matches, 300 rounds, entry pvl1vjvewbyn ba60):
    timeout losses 103 + timeout draws 26 of 300 rounds; draws decided by <3 cm
    (draw_band_m 0.03). The 20-s game is an endgame distance contest.
  The walk-stand host steers the stock walk, vx ceiling 0.19 m/s, no posture control.
  Raw-host moves (kit 1.15.0 duels) learn posture and gait directly; the board's top
  entries bind raw-trained moves (rosclaw 7, quacker crouch+stand+2 raw).
  The duckscript's feed (vx/wz/head_pitch) still steers the raw move per tick, so the
  program semantics are unchanged; only the executed gait is learned fresh.

Training field and reward identical to board_aligned (medium 0.5 + hard 0.5,
w_win 10 / w_loss 10 / w_draw 0 / w_unbound 10 / w_push 2 / w_centre 0.5 / w_up 0.1 /
w_smooth 0.05). Warm start: ba60's own weights (submissions/sumo-ba60/policy.mlp.json).
"""
import numpy as np

CHALLENGE = "sumo"
PROGRAM = "programs/sumo-roles.json"
TRAINED_NODE = ["home", "push"]
BASE_STRATEGY = "submissions/sumo-ba60"
WARM_MLP = "submissions/sumo-ba60/policy.mlp.json"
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


TS_EVAL = dict(enabled=True, seeds="100-131", every_s=60.0, nice=10, select="best", final=True)
