"""Sprint R10 formative probe, arm B (candidate): clip ceiling 2.8 from minute one.

R10 contract (experiments/sprint-r10-facechange-2026-12-15/PROPOSAL-draft.md v4 + PREREG-PATCH.md):
formative restart on the STOCK walker (the lineage's own origin, Q1-approved), hinge recipe
verbatim from the r9 arms (w_smooth=0.05, w_fast=40, fast_q=2.35), single variable vs r10_clip28f.py:
the `progress` term's fwd clip upper bound (2.8 here, 2.5 in the A arm). No converged-lineage
weights: warm start = hurdles-fast-walker@1 (mv_f37c68365a05), fresh optimizer state, fresh seed.

Anti-drift self-check: the warm card's sha256 must be the stock walker's, and the clip upper
bound in this file's source must be 2.8. Training-time exposure instrumentation is gated by
DUCK_R10_EXPOSURE=1 (train.py); the exposure gates live in the prereg patch, not here.
"""
import numpy as np

CHALLENGE = "sprint"
PROGRAM = "programs/sprint-fast.json"
TRAINED_NODE = "run"
WARM_START = "alpha_walking"
WARM_MLP = "hurdles-fast-walker@1"
INIT_STD = 0.1
LR = 1e-4
DESIRED_KL = 0.01
LR_FIXED = None

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, act_rand=False)
RACE_S = 30.0
REWARD_PARAMS = dict(w_metric=2.0, w_prog=3.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, w_head=0.5,
                     w_smooth=0.05, w_fast=40.0, fast_q=2.35)


def reward(s, p):
    up = s["up32"]
    fwd = (s["disp"][:, 0] - s["prev_disp"][:, 0]) / 0.02
    return {
        "metric": p["w_metric"] * s["dmetric"] / 0.02,
        "progress": p["w_prog"] * up * np.clip(fwd, -0.5, 2.8),
        "finish": p["w_finish"] * s["finish_now"] / 0.02,
        "time": -p["w_time"] * (1.0 - s["finished"]),
        "fall": -(p["fall_pen"] + p["w_time"] * np.maximum(0.0, RACE_S - s["t"])) * s["fell"] / 0.02,
        "heading": -p["w_head"] * (1.0 - np.cos(s["hdg"])),
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
        "fast": p["w_fast"] * np.maximum(0.0, p["fast_q"] - s["finish_t"]) * s["finish_now"] / 0.02,
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=30.0, nice=10, select="best", final=True)

EXPECTED_WARM_SHA = "65074cfb255366eda825540931ae0e7c874aa311d6152dc012c8b9835a395d88"
EXPECTED_CLIP_UPPER = 2.8


def _self_check() -> None:
    import hashlib
    from pathlib import Path
    from duck_rl import moves
    warm = moves.resolve_move(WARM_MLP)
    got = hashlib.sha256(Path(warm["json"]).read_bytes()).hexdigest()
    if got != EXPECTED_WARM_SHA:
        raise SystemExit(f"WARM_MLP {WARM_MLP}: sha256={got} != stock walker 65074cfb "
                         f"({warm['json']}): the warm start is not the R10-approved origin")
    src = Path(__file__).read_text()
    if f"np.clip(fwd, -0.5, {EXPECTED_CLIP_UPPER})" not in src:
        raise SystemExit(f"progress clip upper bound is not {EXPECTED_CLIP_UPPER}")


_self_check()
