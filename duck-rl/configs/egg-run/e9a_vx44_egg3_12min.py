"""Egg Run E9 arm A (pre-registered 2026-12-25, PREREG_E9.md): vx44 + w_egg 3.0 SHORT DOSE (12 min).

vs E8's config the ONLY change: w_egg 4.0 -> 3.0 (E7's dose) and the run is capped at 12 min
(shallow-dose region: E7's 1-min exposure showed -228 ms crossing with crack +0.78 pp point but
failed on CI width; the question is whether a real 12-min dose keeps pace AND crack <= ceiling).
Program egg-run-vx44.json (feed.vx 0.44), threshold 0.5, resume E5 last.pt, seed 1204 (fresh).
Export: candidate = FINAL checkpoint of the run (--ts-select last), frozen in PREREG_E9.md.
Screen: stand-still pool 7100-7227 (128 seeds) vs E5 export; winner -> confirm 7228-7483.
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
