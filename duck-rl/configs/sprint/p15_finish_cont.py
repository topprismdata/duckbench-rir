"""P15 finish continuation arm — continue the p14 finish node (--resume from p14 last.pt + opt.pt)
with every reward/env/TS knob byte-identical to p14. Single change vs p14: more training steps
(45 min budget) under the same recipe.

Evidence base (2026-12-20): p14 (finish retrained 30 min on the p12s-drive handoff bank, warm start
r7 finish mv_ce82786c9824, launch-aware reward) submitted 2.17021 s (wdio7jqumw0d), #2, 1.05 ms
behind #1 quacker 2.16916. p14's TS curve was still improving at the deadline: best ckpt
ckpt-23003136 (2.1638, 28:56 = 96 % of the run), final 2.1641; 90 % of the gain arrived at
20.25M/1545 s. Rank-aligned vs quacker the top-2 are already faster (-8.6/-5.3 ms) and ranks
3-6 are 2.4-7.5 ms slower -> consistency in the finish segment, i.e. same recipe needs more steps.

Design (single change vs p14): --resume submissions/p14-finish/last.pt (kit 1.31.2 restores
weights, std, critic, Adam moments from opt.pt, no critic warm-up; --init-pure restart was the
p1-p3 negative route in the seesaw line, not this one). config values copied verbatim from
p14_finish_launch.py: same bank p13-p12s-finish-handoff.json, same reward with w_launch=3.0,
INIT_STD 0.05, LR 5e-5, DESIRED_KL 0.01, TS band 100-115. Budget 45 min.

Pre-registered deployment gate (frozen before launch, RESULTS.md 2026-12-20):
  control = deployed p14 assembly (drive=p12s mv_51ea583c3d02, finish=p14 mv_6fb2781976cc,
            attempt wdio7jqumw0d, 2.170207 s);
  candidate = assembled official `kit eval --submission submissions/p15-finish-cont`
            (drive=p12s + finish=p15 export);
  panels 8-39 and 40-71 (both reused, disclosed); per-seed paired delta; each panel's
  best-half bootstrap 95 % CI must exclude zero in the faster direction, directions consistent,
  DNF counted honestly; both panels must pass -> submit; else no submission.
  Note: the kit export keeps the whole-run best (p14's ckpt if p15 never beats it on TS 100-115),
  which structurally prevents exporting a regression.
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
