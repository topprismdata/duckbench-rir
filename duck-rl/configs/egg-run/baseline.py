"""Egg Run (`egg-run`, a duel), RL from the race playbook (configs/seesaw-race/baseline.py): the trained node `go`
runs the policy (EXTERNAL) warm-started from `steer-walk@1` (WARM_MLP, mv_515d077e9b30 — the same weights seesaw's
submitted entry binds raw). HOST "raw" + RAW_COMMAND reproduce that move's own obs command block {vx 0.3, wz 0,
vy 0}; the go feed in the program is ACTIVE on a raw move: SkillLayer.feed (duck_rl/program.py) overwrites the raw host's
command block every program tick, so `go.feed.vx` is the speed actually observed by the policy (obs[48]); the raw
command's vx is only the pinned base block. `init` (0.1 s stand) and `up` (get_up after a fall) stay stock.
programs/egg-run.json's go feed aims at the fence gap (course_y > 0: y +0.17, else -0.17) and sets vx = "0.3".
The egg: a cracked egg is an out ("cracked", metrics.py rules.egg, latched at out_at 1.3 dish radii or world z
below drop_z 0.08) — the reward pays the egg sense (keep egg_off_self under the 0.6 rim-share) and the outcome
(+10 a win, -10 a loss), the pace toward the line (fin_rate_self), staying off the course walls, being upright,
smooth actions.
Training plays OPPONENT from either side (swap 0.5). Everything here is yours to change (train.py --help lists the
knobs).
"""
import numpy as np

CHALLENGE = "egg-run"
PROGRAM = "programs/egg-run.json"
TRAINED_NODE = ["go"]  # init / up keep their stock skills
WARM_START = "alpha_walking"  # the stock graph (the actor's shape); the weights come from WARM_MLP
WARM_MLP = "steer-walk@1"  # mv_515d077e9b30: seesaw's submitted move (the same gait, seen the same obs command)
HOST = "raw"  # the trained node's obs command = the move's own raw block
RAW_COMMAND = {"go": {"vx": 0.3, "wz": 0.0, "vy": 0.0}}
# E0-1 input contract: go.feed.vx is the only speed source; RAW_COMMAND vx is pinned and not an experimental arm
SPEED_INPUT_CONTRACT = {"mode": "FEED_AUTHORITATIVE", "variable": "feed.vx", "command_vx_pinned": 0.3}
INIT_STD = 0.1
LR = 1e-4
GAMMA = 0.995  # ~4 s ahead at 50 Hz
STAGGER_START = True  # a match is up to 25 s: spread the envs over its seconds

OPPONENT = ["house:easy", "house:medium"]  # add "house:hard" once the probe holds medium
EVAL_OPPONENTS = ["house:easy", "house:medium", "house:hard"]  # explicit (E0 contract); house:hard diagnostic only
UNBOUND = "skip"  # init runs in-world before the first trained tick; a fall (up = get_up) still ends the episode

REWARD_PARAMS = dict(w_win=10.0, w_loss=10.0, w_draw=0.0, w_unbound=5.0, w_prog=1.5, w_lane=0.5, w_up=0.1,
                     w_smooth=0.05, w_egg=1.0)


def reward(s, p):
    """Per-second rates over the state columns (duck_rl/challenges/egg_run.py: Sumo's plus the race's and the egg's)."""
    off = np.maximum(0.0, np.abs(s["lane_self"]) - 0.4)  # the course walls sit at y +/-0.62; soft margin 0.4
    return {
        "win": p["w_win"] * s["won"] / 0.02,                       # one-off on the decision row
        "loss": -p["w_loss"] * s["lost"] / 0.02,
        "draw": p["w_draw"] * s["draw"] / 0.02,
        "unbound": -p["w_unbound"] * s["unbound"] / 0.02,          # a fall: the duckscript went to get_up
        "prog": p["w_prog"] * np.clip(s["fin_rate_self"], -0.6, 0.6),  # m/s toward the finish line
        "lane": -p["w_lane"] * off,                                 # m past the soft course margin
        "upright": p["w_up"] * s["upright_self"],
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
        "egg": -p["w_egg"] * np.clip(s["egg_off_self"] - 0.6, 0.0, 1.5),  # keep the egg centred (0.6 = on the rim)
    }


TS_EVAL = dict(enabled=True, seeds="200-215", every_s=90.0, nice=10, select="best", final=True)
