"""Sprint C-arm: the sn_chain recipe + a fixed-threshold fast-finish hinge (GPT's arm C).

Single variable vs **`t1-a1` (the champion run, local best-8/16 2.2699)**: the SAME warm-start card
(`submissions/r20_sprintf80/policy.mlp.json`, move mv_a2a4fcdaa5dd — t1-a1's own warm start),
the SAME init (`--init submissions/r38_sprint_sn3/last.pt`), the SAME seed (1201), the SAME
recipe; ONLY the new `fast` term differs.

Why t1-a1 and not r44: t1-a1 is the only verified full-budget (train_s 1201.5 s, MLX alive)
Sprint run, it uses seed 1201 and its own warm-start card — so matching it exactly makes the
comparison single-variable AND keeps the arm directly submittable if it beats 2.2699.
(r44_sprint_seed1203 changed the seed *and* the warm-start card, so it cannot serve as the
control for this arm; it only measures that seed 1203 is a worse draw, ~2.29.)

Working point (why these numbers):
- the learner multiplies the summed terms by DT=0.02, so the `/0.02` keeps the payment in
  reward units: the episode pays `w_fast * max(fast_q - T, 0)` at the finish step.
- fast_q = 2.35 sits ABOVE the ~2.285 operating point on purpose: a q at/below the operating
  point (e.g. 2.28) would put the cliff ON the operating point, so most episodes get zero
  gradient (the sparse-cliff failure mode). Above it, nearly every episode gets a signal.
- w_fast = 40 => the working point pays 40*(2.35-2.285) = 2.6, i.e. the same order as
  finish=5.0 and ~1-2 reward units per 10 ms of improvement near the operating point.
  (GPT's table value q=2.35/beta=5 pays only 0.35 ~ 3% of finish: too weak to matter.)
- The hinge is one-sided: slower-than-q episodes pay no speed reward (no continuing penalty),
  which is what distinguishes it from simply raising w_time.
"""
import numpy as np

CHALLENGE = "sprint"
PROGRAM = "programs/sprint-fast.json"
TRAINED_NODE = "run"
WARM_START = "alpha_walking"
WARM_MLP = "submissions/r45_sprint_hinge/policy.mlp.json"  # t1-a1's own warm-start card (move mv_a2a4fcdaa5dd)
INIT_STD = 0.1
LR = 1e-4
DESIRED_KL = 0.01
LR_FIXED = None

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, act_rand=False)
RACE_S = 30.0
REWARD_PARAMS = dict(w_launch=2.5, w_metric=2.0, w_prog=3.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, w_head=0.5,
                     w_smooth=0.1, w_fast=40.0, fast_q=2.35)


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
        "fast": p["w_fast"] * np.maximum(0.0, p["fast_q"] - s["finish_t"]) * s["finish_now"] / 0.02,
        # launch-weighted progress: E11's bonus was never tried on the faster hinge baseline
        "launch": p["w_launch"] * up * np.clip(fwd, -0.5, 2.5) * (s["disp"][:, 0] < 1.0).astype(float),
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=30.0, nice=10, select="best", final=True)
