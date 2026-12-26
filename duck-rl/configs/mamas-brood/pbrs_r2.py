"""Mama's Brood RL-R2 (reopen + PBRS-adjacent shaping), owner 2026-12-26 '同意' launch.

Baseline: mamas-brood-formal1 (owner formal run 2026-12-23, 10.2M steps, board entry rating 1408;
prior RL lineage 1462/1533). brood-r1 program ceiling vs house:hard ~40% (r20 G4, K115/K118 —
evidence dirs still untracked, registration gap noted in K138-era consult ART:GEMINI-SUMO-DIR-R3).

Changes vs configs/mamas-brood/baseline.py (reward-side ONLY — no obs/program change, so the
formal1 warm start stays valid; the B2 tail-snatch risk enters through the existing rival_brood
column instead of new obs features):
  1. warm --init from formal1 ckpt-10002432.pt (train.py --init, new run semantics).
  2. OPPONENT adds house:hard (training-side coverage; K75 warned the old eval pool missed it).
  3. w_brood 0.8 -> 1.2: holding the line is worth more (anti-"dash home alone").
  4. nest term while carrying: clip 2.0 -> 5.0 and weight 1.0 -> 1.5 (carrying => go home).
  5. NEW rival term: -w_rival * rival_brood (per-second penalty on ducklings ending up in the
     opponent's line — acquisitions AND tail-snatches), w_rival 1.0.
Everything else is baseline.py verbatim (judge: to_win deliveries win, else larger count at 60 s).
PREREG: experiments/mamas-brood-rl2-2026-12-26/PREREG.md (frozen before launch; official-CLI gates).
"""
import numpy as np

CHALLENGE = "mamas-brood"
PROGRAM = "programs/mamas-brood-train3.json"
TRAINED_NODE = ["seek", "home"]
WARM_START = "alpha_walking"
WARM_MLP = "steer-walk@1"
HOST = "raw"
RAW_COMMAND = {"seek": {"vx": 0.18, "wz": 0.0, "vy": 0.0}, "home": {"vx": 0.18, "wz": 0.0, "vy": 0.0}}
INIT_STD = 0.1
LR = 1e-4
GAMMA = 0.995
STAGGER_START = True

OPPONENT = ["house:easy", "house:medium", "house:hard"]
EVAL_OPPONENTS = None
UNBOUND = "skip"

REWARD_PARAMS = dict(w_win=10.0, w_loss=10.0, w_draw=0.0, w_unbound=5.0, w_deliver=8.0, w_brood=1.2,
                     w_nest=1.5, w_nest_clip=5.0, w_rival=1.0, w_up=0.1, w_smooth=0.05)


def reward(s, p):
    return {
        "win": p["w_win"] * s["won"] / 0.02,
        "loss": -p["w_loss"] * s["lost"] / 0.02,
        "draw": p["w_draw"] * s["draw"] / 0.02,
        "unbound": -p["w_unbound"] * s["unbound"] / 0.02,
        "deliver": p["w_deliver"] * s["delivered_self"] / 0.02,
        "brood": p["w_brood"] * s["brood_self"],
        "nest": -p["w_nest"] * np.where(s["brood_self"] > 0, np.clip(s["nest_dist"], 0.0, p["w_nest_clip"]), 0.0),
        "rival": -p["w_rival"] * s["rival_brood"],
        "upright": p["w_up"] * s["upright_self"],
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
    }


TS_EVAL = dict(enabled=True, seeds="200-215", every_s=90.0, nice=10, select="best", final=True)
