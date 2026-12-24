"""Egg Run R1 arm (pre-registered 2026-12-23, CTRL+R1 pair per the sumo-R5 pattern).

The ONE variable vs configs/egg-run/baseline.py (CTRL): the trained node's raw command speed cap
RAW_COMMAND go vx 0.3 -> 0.45. Mechanism: the house:medium bots cross the 2.3 m line in ~5.7 s
(~0.40 m/s effective); a vx 0.3 gait cap cannot outrun medium even with a perfectly kept egg, so
the curriculum cannot close the gap (egg-p0: medium 0.031). R1 tests the speed ceiling hypothesis
at the same 60 min dose, same seed, fresh from the same warm start (mv_515d077e9b30). The egg
penalty (w_egg) is unchanged: the policy must learn speed WITH egg care, which is the challenge.

NOTE (2026-12-24 K126/E0): R1's RAW_COMMAND vx 0.45 never reached the policy (go.feed.vx="0.3" overrides the raw
host block every program tick; SkillLayer.feed, duck_rl/program.py). R1 is an INVALID_INTERVENTION, not a speed test.
Gate (pre-registered, same seeds 200-215, TS eval vs house:easy + house:medium):
  R1 vs medium >= CTRL vs medium + 0.15 pts/round, and R1 vs easy >= CTRL vs easy - 0.20.
  Pass -> present numbers + entry-swap consequence to the owner; submission needs explicit owner
  approval (C9 gate: direction is not authorization; replacement is not rollback-guaranteed).
  Fail -> the speed-ceiling hypothesis is refuted at this dose; record and stop this ladder.
"""
import numpy as np

CHALLENGE = "egg-run"
PROGRAM = "programs/egg-run.json"
TRAINED_NODE = ["go"]
WARM_START = "alpha_walking"
WARM_MLP = "steer-walk@1"
HOST = "raw"
RAW_COMMAND = {"go": {"vx": 0.45, "wz": 0.0, "vy": 0.0}}  # R1 raw command (does not reach the policy: go.feed.vx pins obs[48])
# E0-1 input contract: go.feed.vx is the only speed source; RAW_COMMAND vx is pinned (historical R1 value 0.45)
SPEED_INPUT_CONTRACT = {"mode": "FEED_AUTHORITATIVE", "variable": "feed.vx", "command_vx_pinned": 0.45}
INIT_STD = 0.1
LR = 1e-4
GAMMA = 0.995
STAGGER_START = True

OPPONENT = ["house:easy", "house:medium"]
EVAL_OPPONENTS = ["house:easy", "house:medium", "house:hard"]  # explicit (E0 contract); house:hard diagnostic only
UNBOUND = "skip"

REWARD_PARAMS = dict(w_win=10.0, w_loss=10.0, w_draw=0.0, w_unbound=5.0, w_prog=1.5, w_lane=0.5, w_up=0.1,
                     w_smooth=0.05, w_egg=1.0)


def reward(s, p):
    off = np.maximum(0.0, np.abs(s["lane_self"]) - 0.4)
    return {
        "win": p["w_win"] * s["won"] / 0.02,
        "loss": -p["w_loss"] * s["lost"] / 0.02,
        "draw": p["w_draw"] * s["draw"] / 0.02,
        "unbound": -p["w_unbound"] * s["unbound"] / 0.02,
        "prog": p["w_prog"] * np.clip(s["fin_rate_self"], -0.6, 0.6),
        "lane": -p["w_lane"] * off,
        "upright": p["w_up"] * s["upright_self"],
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
        "egg": -p["w_egg"] * np.clip(s["egg_off_self"] - 0.6, 0.0, 1.5),
    }


TS_EVAL = dict(enabled=True, seeds="200-215", every_s=90.0, nice=10, select="best", final=True)
