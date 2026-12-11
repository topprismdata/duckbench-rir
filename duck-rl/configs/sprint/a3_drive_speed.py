"""A3 · replace only r48's drive move in the fixed drive→finish strategy.

Warm-start drive from r48 with A2's reward, rates, and optimizer settings.
Keep r48 on finish, the existing t=1.8 handoff and recovery, and no wz input.
The handoff bank captures drive's entry at t=0, not mid-stride states.
With RUN_PROGRAM off, training runs the drive move for the whole episode;
the t=1.8 swap applies in TS evaluation and deployment, not PPO rollouts.

Scope actually run (recorded 2026-12-11, after the pre-registration review):
 - the bank holds drive's ENTRY state, which for this program is t=0 (256/256), so
   start="handoff" here is functionally start="spawn": the move is trained over the whole
   0..finish episode, NOT over 0.3..1.8 s. RUN_PROGRAM stays off (sprint has program_runtime
   but no runtime block, K65: program mode raises ValueError), so the t>=1.8 -> finish swap
   exists in TS evaluation and deployment only.
 - reward is the A2/control recipe (no `fast` hinge; w_prog=1.0, forward clip 1.0, w_smooth=0.2),
   i.e. a continuation of r48's basin under a reward that does not pay sub-2.35 s finishes.
 - measured ceiling (archive trace pair quacker_s8/ours_s8, official torso_reach): the gap is
   +38 ms at 3.2 m but +75 ms at 4.5 m, and at t=1.8 the two are within 6 cm and 0.002 m/s.
   ~49 ms accrues AFTER 3.5 m -- the finish node's territory. So a better drive cannot alone
   close the deficit; this arm tests only the pre-1.8 s part.

Acceptance: select on 456-471 (the in-loop sensor). 456-471 are INSIDE the 72-455 panel set,
so the frozen candidate must be confirmed on fresh panels outside both -- seeds 472-855,
16 x 24, paired best-12, improvement 95% CI lower bound > 20 ms, with full-distribution,
finish-rate and newly-lost/newly-rescued-seed reporting. 72-455 (minus 456-471) stays
baseline characterisation only and is never used to pick.
"""
import numpy as np

CHALLENGE = "sprint"
PROGRAM = "programs/sprint-a2-deploy.json"
TRAINED_NODE = "drive"
BASE_STRATEGY = "programs/sprint-a2-deploy-strat.json"  # drop drive; preserve r48 on finish
WARM_START = "alpha_walking"
WARM_MLP = "../submissions/r48_sprint_hinge_long/policy.mlp.json"
INIT_STD = 0.1
LR = 1e-4
LR_FIXED = 1e-4

ENV = dict(start="handoff", bank="banks/a3-drive-entry.json", handoff_share=1.0,
           fall="tilt45", end_on_finish=True, act_rand=False)
RACE_S = 30.0
REWARD_PARAMS = dict(w_metric=2.0, w_prog=1.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, w_head=0.5, w_smooth=0.2)


def reward(s, p):
    up = s["up32"]
    fwd = (s["disp"][:, 0] - s["prev_disp"][:, 0]) / 0.02
    return {
        "metric": p["w_metric"] * s["dmetric"] / 0.02,
        "progress": p["w_prog"] * up * np.clip(fwd, -0.5, 1.0),
        "finish": p["w_finish"] * s["finish_now"] / 0.02,
        "time": -p["w_time"] * (1.0 - s["finished"]),
        "fall": -(p["fall_pen"] + p["w_time"] * np.maximum(0.0, RACE_S - s["t"])) * s["fell"] / 0.02,
        "heading": -p["w_head"] * (1.0 - np.cos(s["hdg"])),
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
    }


TS_EVAL = dict(enabled=True, seeds="456-471", every_s=30.0, nice=10, select="best", final=True)
