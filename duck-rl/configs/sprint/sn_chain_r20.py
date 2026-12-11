"""Sprint control: the EXACT t1-a1 recipe (no fast term), re-run on this machine.

Why re-run the control instead of reusing t1-a1's numbers: t1-a1 ran on 2026-12-10 at ~16.1k
steps/s (19.3M steps in 1201.5 s); today's machine does ~21-27k steps/s, so a 20-min budget now
yields ~24M steps. The wall-clock budget is the same but the STEP count differs => comparing
today's arms against t1-a1 mixes the reward change with a training-amount change. Re-running the
control right after the arm on the same machine state makes both the steps and the throughput
comparable, and doubles as a reproducibility check of the champion recipe.
"""
"""Sprint (`sprint`): S-N1 probe — halve the action-rate penalty (smooth) term from 0.2 to 0.1.
Same as configs/e4/sprint_w30.py except w_smooth=0.1. Single-variable ablation: the dense
progress reward and the smooth penalty are the only things that change.
"""
import numpy as np

CHALLENGE = "sprint"
PROGRAM = "programs/sprint-fast.json"
TRAINED_NODE = "run"
WARM_START = "alpha_walking"
WARM_MLP = "submissions/r20_sprintf80/policy.mlp.json"  # t1-a1 warm-start card (move mv_a2a4fcdaa5dd)
INIT_STD = 0.1
LR = 1e-4
DESIRED_KL = 0.01
LR_FIXED = None

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, act_rand=False)
RACE_S = 30.0
REWARD_PARAMS = dict(w_metric=2.0, w_prog=3.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, w_head=0.5, w_smooth=0.1)


def reward(s, p):
    up = s["up32"]
    fwd = (s["disp"][:, 0] - s["prev_disp"][:, 0]) / 0.02
    return {
        "metric": p["w_metric"] * s["dmetric"] / 0.02,
        "progress": p["w_prog"] * up * np.clip(fwd, -0.5, 2.5),
        "finish": p["w_finish"] * s["finish_now"] / 0.02,
        "time": -p["w_time"] * (1.0 - s["finished"]),
        "fall": -(p["fall_pen"] + p["w_time"] * np.maximum(0.0, RACE_S - s["t"])) * s["fell"] / 0.02,
        "heading": -p["w_head"] * (1.0 - np.cos(s["hdg"])),
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=30.0, nice=10, select="best", final=True)
