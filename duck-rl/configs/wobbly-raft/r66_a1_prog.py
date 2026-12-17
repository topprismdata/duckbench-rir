"""r66 WOBBLY: complete the sigterm-truncated dose ON the live A1 program shape.

Single variable vs r63 (selfplay_from_r35.py): the PROGRAM the policy trains in is the A1 shape
(hold entered at hill_dist<0.15 on all three walk nodes instead of 0.12; seek command wz 0.15 -> 0.05),
the exact edits already live on the ladder (entry er10ycl5woty, 5-1-1). Weights continue from r63's own
last.pt -- r63's stats.json says stopped=sigterm at 950 s charged of the 40-min plan, so its full dose
never happened; this run delivers it. OPPONENT (house:hard), reward, seeds policy, TS_EVAL unchanged.
Pre-registered expectation: vs r35 pusher proxy on unseen 8-31, paired vs the r63 assembly must not
degrade, and vs house:hard must stay >= 47/48; the readout of interest is rated-ladder behavior.
"""

import numpy as np

CHALLENGE = "wobbly-raft"
PROGRAM = "programs/wobbly-raft-a1.json"
TRAINED_NODE = ["hold", "seek", "left", "right"]  # every walk and stand node (`up` = get_up stays stock)
WARM_START = "alpha_walking"  # the stock graph (the actor's shape); the weights come from WARM_MLP
WARM_MLP = "raft-holder@1"  # a raw card (knobs vx, wz): the hard Arena bot's move
HOST = "raw"
RAW_COMMAND = {"hold": {"vx": 0.0}, "seek": {"vx": 0.25, "wz": 0.05}, "left": {"vx": 0.25, "wz": 0.6}, "right": {"vx": 0.25, "wz": -0.6}}
INIT_STD = 0.1
LR = 1e-4
GAMMA = 0.995  # ~4 s ahead at 50 Hz
STAGGER_START = True  # a match is up to 1500 ticks: spread the envs over its seconds

OPPONENT = "house:hard"  # or "house:easy", "house:hard", "stand", a file, "submissions/<label>"; a list; weights
EVAL_OPPONENTS = ["house:hard", "submissions/r35_wobbly_raft_hard"]  # None: OPPONENT's
UNBOUND = "end"

REWARD_PARAMS = dict(w_win=10.0, w_loss=3.0, w_unbound=5.0, w_centre=0.5, w_attack=1.0, w_up=0.1, w_smooth=0.05)


def reward(s, p):
    """Per-second rates over the state columns (duck_rl/challenges/wobbly_raft.py: Sumo's columns plus raft_tilt)."""
    return {
        "win": p["w_win"] * s["won"] / 0.02,                       # one-off on the decision row
        "loss": -p["w_loss"] * s["lost"] / 0.02,                   # a loss, or both aboard at 30 s
        "unbound": -p["w_unbound"] * s["unbound"] / 0.02,          # a fall: the duckscript went to get_up
        "centre": -p["w_centre"] * s["d_self"],                    # m from the raft's centre
        "attack": p["w_attack"] * np.clip(s["opp_out_speed"], -0.3, 0.3),  # m/s the rival slides outward
        "upright": p["w_up"] * s["upright_self"],
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
    }


TS_EVAL = dict(enabled=True, seeds="200-215", every_s=90.0, nice=10, select="best", final=True)
