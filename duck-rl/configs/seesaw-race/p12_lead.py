"""P12 lead arm - single change vs baseline.py: dense position-lead reward (frozen 2026-12-19, RESULTS.md)."""
"""Seesaw Race (`seesaw-race`, a duel), RL from the submitted strategy: the trained node `go` runs the policy
(EXTERNAL) warm-started from `steer-walk@1` (WARM_MLP, mv_515d077e9b30) — the same weights the submitted entry
(entry 7gvk9vozvijd, 2026-12-19) binds raw at vx 0.35. HOST "raw" + RAW_COMMAND reproduce that move's own obs command
block {vx 0.35, wz 0, vy 0} so the warm start sees what it was trained on; the go feed in the program is inert on a
raw move (the command block pins it): the gait keeps the lane itself. `init` (0.1 s stand, records lane) and `up`
(get_up after a fall) stay stock. programs/seesaw-race.json is the submitted program verbatim (minus the strategy
envelope). The untrained check: on seeds 8-39 x 2 sides this config's warm start = the submitted entry's local
scores (69% vs house:medium, 44% vs house:hard).
The planks: the match draws each hinge's extra damping per seed (rules.ninja.plank_damp [0, 25], the ":match"
stream; match.ts createNinja, ported in duck_rl/duel.py _begin) — some planks slam, some sink. Falls on a plank do
not lose (only the water does; down_loses_s 5): the TS bots get up and keep going; training ends the episode there
(UNBOUND, penalised) because the learner cannot train get_up.
Training plays OPPONENT from either side (swap 0.5). The reward pays the outcome (+10 a win, -10 a loss), the pace
toward the line (fin_rate_self), staying off the course walls, being upright, smooth actions.
Everything here is yours to change (train.py --help lists the knobs).
"""
import numpy as np

CHALLENGE = "seesaw-race"
PROGRAM = "programs/seesaw-race.json"
TRAINED_NODE = ["go"]  # init / up keep their stock skills
WARM_START = "alpha_walking"  # the stock graph (the actor's shape); the weights come from WARM_MLP
WARM_MLP = "steer-walk@1"  # mv_515d077e9b30: the submitted entry's move
HOST = "raw"  # the trained node's obs command = the move's own raw block (what steer-walk@1 was trained on)
RAW_COMMAND = {"go": {"vx": 0.35, "wz": 0.0, "vy": 0.0}}  # the submitted entry's command.go verbatim
INIT_STD = 0.1
LR = 1e-4
GAMMA = 0.995  # ~4 s ahead at 50 Hz
STAGGER_START = True  # a match is up to 2250 ticks: spread the envs over its seconds

OPPONENT = ["house:easy", "house:medium"]  # add "house:hard" once the probe holds medium
EVAL_OPPONENTS = None  # None: OPPONENT's
UNBOUND = "skip"  # init runs in-world before the first trained tick; a fall (up = get_up) still ends the episode

REWARD_PARAMS = dict(w_win=10.0, w_loss=10.0, w_draw=0.0, w_lead=0.05, w_unbound=5.0, w_prog=1.5, w_lane=0.5, w_up=0.1,
                     w_smooth=0.05)


def reward(s, p):
    """Per-second rates over the state columns (duck_rl/challenges/seesaw.py: Sumo's plus the race's)."""
    off = np.maximum(0.0, np.abs(s["lane_self"]) - 0.28)  # the course walls sit at y +/-0.475; soft margin 0.28
    return {
        "win": p["w_win"] * s["won"] / 0.02,                       # one-off on the decision row
        "loss": -p["w_loss"] * s["lost"] / 0.02,
        "draw": p["w_draw"] * s["draw"] / 0.02,
        "unbound": -p["w_unbound"] * s["unbound"] / 0.02,          # a fall: the duckscript went to get_up
        "prog": p["w_prog"] * np.clip(s["fin_rate_self"], -0.6, 0.6),  # m/s toward the finish line
        "lead": p["w_lead"] * np.clip(s["lead"], -2.0, 2.0) / 0.02,  # dense position-lead signal
        "lane": -p["w_lane"] * off,                                 # m past the soft course margin
        "upright": p["w_up"] * s["upright_self"],
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
    }


TS_EVAL = dict(enabled=True, seeds="200-215", every_s=90.0, nice=10, select="best", final=True)
