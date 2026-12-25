"""Egg Run E7 arm (pre-registered 2026-12-25, PREREG_E7.md): vx44 + w_egg 3.0, resumed from the E5 export.

vs E6 (K130) the ONLY change: w_egg 2.0 -> 3.0 (egg penalty dose; E6 failed the crack ceiling at
w_egg 2.0). Program egg-run-vx44.json (feed.vx 0.44), threshold 0.5, resume via
--resume submissions/egg-e5-vx42-egg2/last.pt (same init as E6), seed 1203 (E6's seed: clean pair).
Warm steer-walk@1 (mv_515d077e9b30), HOST raw, RAW_COMMAND go vx 0.45 pinned (FEED_AUTHORITATIVE).
Gate: fresh stand-still pool 6639-6702 vs E5 export (descriptive vs E6, seed-confound addendum) — see PREREG_E7.md.
"""
import numpy as np

CHALLENGE = "egg-run"
PROGRAM = "programs/egg-run-vx44.json"
TRAINED_NODE = ["go"]
WARM_START = "alpha_walking"
WARM_MLP = "steer-walk@1"
HOST = "raw"
RAW_COMMAND = {"go": {"vx": 0.45, "wz": 0.0, "vy": 0.0}}
SPEED_INPUT_CONTRACT = {"mode": "FEED_AUTHORITATIVE", "variable": "feed.vx", "command_vx_pinned": 0.45}
INIT_STD = 0.1
LR = 1e-4
GAMMA = 0.995
STAGGER_START = True

OPPONENT = ["house:easy", "house:medium"]
EVAL_OPPONENTS = ["house:easy", "house:medium", "house:hard"]
UNBOUND = "skip"

REWARD_PARAMS = dict(w_win=10.0, w_loss=10.0, w_draw=0.0, w_unbound=5.0, w_prog=1.5, w_lane=0.5, w_up=0.1,
                     w_smooth=0.05, w_egg=3.0)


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
        "egg": -p["w_egg"] * np.clip(s["egg_off_self"] - 0.5, 0.0, 1.5),
    }


TS_EVAL = dict(enabled=True, seeds="200-215", every_s=90.0, nice=10, select="best", final=True)
