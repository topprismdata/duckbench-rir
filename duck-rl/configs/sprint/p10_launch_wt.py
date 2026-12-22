"""P10 launch-reward arm (single change vs p9: explicit early-speed term) — train the drive gait to accelerate harder (the sprint breakthrough lever).

Evidence base (2026-12-19, RESULTS.md 多赛事复勘 + sprint 参数扫描):
  - phase profile (seeds 8-10, signals): speed 0 -> 1.51 (t=0.5) -> 2.24 (t=1.0) -> 2.39 -> 2.55;
    the acceleration ramp IS the bottleneck (first 0.5 s averages ~0.75 m/s).
  - zero-training falsification: finish gait from standstill = 0/3 finish (it is a take-over gait);
    base-0 alone on both nodes = 2.23 s ~ current 2.22 s (the finish switch adds nothing net).
  - vx clamp is documented (walk feed clamped at 0.19); faster must come from a raw trained gait.

Design (single change vs the r7 donor recipe, configs/sprint/r7_dg11r_finish.py):
  TRAINED_NODE drive (not finish); start from SPAWN (no handoff bank - the launch gait owns the race start);
  WARM_MLP = the incumbent drive gait itself (submissions/r7_dg11r_finish/base-0.mlp.json, mv_1eb43cdeffba);
  reward/TS_EVAL budget style verbatim from the r7 recipe (w_fast=40 fast_q=2.35, select=best, band 100-115);
  budget 45 min (the r48/r7 ancestors ran 30; more room for the squeeze, first long-budget test on this line).
Deployment gate (frozen before launch): the assembled single-node strategy (trained move on drive+finish,
  submissions/p9_base0_single.json shape) must beat the base-0 single-node baseline (2.23 local mean,
  seeds 8-39 paired) with direction confirmation on 40-71 before any submission; else no submit.
"""
import numpy as np

CHALLENGE = "sprint"
PROGRAM = "../experiments/sprint-r7-donor-2026-12-13/program_sprint-a2-deploy.json"
TRAINED_NODE = "drive"
BASE_STRATEGY = "submissions/p9_base0_single.json"
WARM_START = "alpha_walking"
WARM_MLP = "submissions/r7_dg11r_finish/base-0.mlp.json"
INIT_STD = 0.1
LR = 1e-4
DESIRED_KL = 0.01
LR_FIXED = None

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, act_rand=False)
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
