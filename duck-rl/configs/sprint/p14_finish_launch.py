"""P14 finish arm — train the finish node on the p12s-drive handoff distribution,
warm-started from the r7 finish gait (mv_ce82786c9824). Single change vs p13 assembly:
the finish node's weights, retrained with the launch-aware reward (same as p10).

Evidence base (2026-12-19): p13 (drive=p12s mv_51ea583c3d02 + finish=r7 mv_ce82786c9824)
submitted 2.177s, 8.2ms behind #1 quacker 2.169 under best-12-of-24. Rank-aligned diff:
p13 slower on 11/12 top-12 seeds, top-12 spread 35.3ms vs quacker 26.1ms; best seed equal
(2.152 vs 2.1529). Gap is consistency in the finish segment (K70 §9: post-3.5m ~49ms).
The r7 finish was trained on the OLD dg11r drive bank; the p12s drive has a different
t=1.8 state distribution -> retrain finish on the p12s bank with the p10 launch reward.
"""
import numpy as np

CHALLENGE = "sprint"
PROGRAM = "submissions/p13-r7fin-combo/program.json"
TRAINED_NODE = "finish"
BASE_STRATEGY = "submissions/p13-r7fin-combo/submission.json"
WARM_START = "alpha_walking"
WARM_MLP = "submissions/r7_dg11r_finish/policy.mlp.json"
INIT_STD = 0.05
LR = 5e-5
DESIRED_KL = 0.01
LR_FIXED = None

BANK = "home/banks/p13-p12s-finish-handoff.json"
ENV = dict(start="handoff", bank=BANK, handoff_share=1.0,
           fall="tilt45", end_on_finish=True, act_rand=False)
RACE_S = 30.0
REWARD_PARAMS = dict(w_metric=2.0, w_prog=3.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, w_head=0.5,
                     w_smooth=0.1, w_fast=40.0, fast_q=2.35, w_launch=3.0)


def reward(s, p):
    up = s["up32"]
    fwd = (s["disp"][:, 0] - s["prev_disp"][:, 0]) / 0.02
    return {
        "metric": p["w_metric"] * s["dmetric"] / 0.02,
        "progress": p["w_prog"] * up * np.clip(fwd, -0.5, 2.5),
        "launch": p["w_launch"] * up * np.clip(fwd, 0.0, 3.0) * (s["t"] < 1.2) / 0.02,
        "finish": p["w_finish"] * s["finish_now"] / 0.02,
        "time": -p["w_time"] * (1.0 - s["finished"]),
        "fall": -(p["fall_pen"] + p["w_time"] * np.maximum(0.0, RACE_S - s["t"])) * s["fell"] / 0.02,
        "heading": -p["w_head"] * (1.0 - np.cos(s["hdg"])),
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
        "fast": p["w_fast"] * np.maximum(0.0, p["fast_q"] - s["finish_t"]) * s["finish_now"] / 0.02,
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=30.0, nice=10, select="best", final=True)
