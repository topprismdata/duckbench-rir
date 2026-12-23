"""Mama's Brood (`mamas-brood`, a duel), RL from the v6 program: the two walk nodes `seek` and `home` run the
policy (EXTERNAL) warm-started from `steer-walk@1` (WARM_MLP, mv_515d077e9b30 — the gait seesaw's and egg-run's
submitted entries bind raw). HOST "raw" + RAW_COMMAND give the nodes their obs command block {vx 0.18, wz 0,
vy 0}; the program's feeds steer it every program tick (seek: clamp(3 * stray_bearing), home: clamp(3 *
nest_bearing)), so the policy learns the gait that follows a bearing command, not the steering itself. `settle`
(stand in the nest) and `recover` (get_up after a fall) stay stock. programs/mamas-brood.json is mamas-brood-v6
verbatim. The judge (duck_rl/challenges/mamas_brood.py): the to_win-th delivery wins ("ate_three"), else the
larger count at the 60-s time-out.
Training plays OPPONENT from either side (swap 0.5). The reward pays the outcome (+10 a win, -10 a loss), each
delivery, carrying a line, closing on the nest while carrying, being upright, smooth actions. Everything here is
yours to change (train.py --help lists the knobs).
"""
import numpy as np

CHALLENGE = "mamas-brood"
PROGRAM = "programs/mamas-brood-train3.json"  # carry 3, home only on brood>=3 or (brood>=1 and stray_dist>4)
TRAINED_NODE = ["seek", "home"]  # settle / recover keep their stock skills
WARM_START = "alpha_walking"  # the stock graph (the actor's shape); the weights come from WARM_MLP
WARM_MLP = "steer-walk@1"  # mv_515d077e9b30: the gait the race entries bind raw
HOST = "raw"  # the trained nodes' obs command = the move's own raw block; the feeds steer it per tick
RAW_COMMAND = {"seek": {"vx": 0.18, "wz": 0.0, "vy": 0.0}, "home": {"vx": 0.18, "wz": 0.0, "vy": 0.0}}
INIT_STD = 0.1
LR = 1e-4
GAMMA = 0.995  # ~4 s ahead at 50 Hz
STAGGER_START = True  # a match is up to 60 s: spread the envs over its seconds

OPPONENT = ["house:easy", "house:medium"]  # formal run (owner 2026-12-23): probe2b held easy 31-1, medium 9-7
EVAL_OPPONENTS = None  # None: OPPONENT's
UNBOUND = "skip"  # settle / recover run in-world; a fall (recover = get_up) still ends the episode

REWARD_PARAMS = dict(w_win=10.0, w_loss=10.0, w_draw=0.0, w_unbound=5.0, w_deliver=8.0, w_brood=0.8, w_nest=1.0,
                     w_up=0.1, w_smooth=0.05)


def reward(s, p):
    """Per-second rates over the state columns (duck_rl/challenges/mamas_brood.py: Sumo's plus the brood's)."""
    return {
        "win": p["w_win"] * s["won"] / 0.02,                       # one-off on the decision row
        "loss": -p["w_loss"] * s["lost"] / 0.02,
        "draw": p["w_draw"] * s["draw"] / 0.02,
        "unbound": -p["w_unbound"] * s["unbound"] / 0.02,          # a fall: the duckscript went to recover
        "deliver": p["w_deliver"] * s["delivered_self"] / 0.02,   # one-off on the delivery row
        "brood": p["w_brood"] * s["brood_self"],                   # ducklings in the learner's line
        "nest": -p["w_nest"] * np.where(s["brood_self"] > 0, np.clip(s["nest_dist"], 0.0, 2.0), 0.0),
        "upright": p["w_up"] * s["upright_self"],
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
    }


TS_EVAL = dict(enabled=True, seeds="200-215", every_s=90.0, nice=10, select="best", final=True)
