"""Sumo, board-aligned: train the four role nodes against a mixed medium+hard field.

WHY THIS AND NOT house:hard
  The knowledge base records two house-bot arms that failed to transfer:
    - r35_sumo_hard_40: local gate hard 84% (54/64) -> board 1404, rank 8
    - r35_sumo_m1:      local hard 84% win rate  -> official 1391, rank 8 of 8
  and tonight's face-steps variant: local hard +10.3pp -> board 1-5, 1-5.
  The board faces opponents WEAKER than the hard bot (v6 won 57.7% on the board but
  only 26.3% vs hard), so training only on house:hard optimises the wrong field.
  This arm trains on medium+hard mixed and EVALS on both, so the medium (board-ish)
  side is watched, not just hard.

Single variable vs the kit baseline: OPPONENT (one list -> a mixed duel field),
EVAL_OPPONENTS explicit, minutes 60. Program, nodes, reward, LR unchanged.
"""
import numpy as np

CHALLENGE = "sumo"
PROGRAM = "programs/sumo-roles.json"
TRAINED_NODE = ["home", "face", "push", "find"]
WARM_START = "alpha_walking"
INIT_STD = 0.1
LR = 1e-4
LR_FIXED = 5e-5
WARMUP_ITERS = 10
GAMMA = 0.995
STAGGER_START = True

# the mixed field: medium half the episodes (the board's weaker half), hard the rest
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
