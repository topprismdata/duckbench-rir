"""DG-1 `A2R` — finish-segment arm on the handoff distribution, with r48's OWN hinge recipe.

Pre-registered (docs/decisions/2026-12-11-sprint-post-A3-gates.md §DG-1, 2026-12-11; executed 2026-12-12):

  hypothesis      the ~49 ms accrued after 3.5 m belongs to the node r48 owns unchanged from
                  t=1.8 to the line; the target behaviour is "hold speed through 1.8 s → line",
                  not "retrain the node" in general (K70 measured: r48 decelerates 2.501→2.450 m/s
                  over 1.8→2.18 s while the leader holds 2.696→2.784 m/s).
  single variable the trained node (finish) and nothing else: same program, same handoff bank,
                  same r48 warm start, and the SAME reward as r48's own recipe
                  (configs/sprint/sn_chain_hinge.py: w_prog=3.0, forward clip 2.5, w_smooth=0.1,
                  w_fast=40, fast_q=2.35). The earlier A2 arm used the control reward with no
                  `fast` term and was killed by SIGTERM at 2.52 min; A2 is retracted as evidence.
  what a handoff costs   a handoff at t>=1.8 is free while one policy instance spans the
                  node (2026-12-12, K74 §1). An earlier claim that binding the finish node to
                  another INSTANCE costs ~38 ms even with bit-identical weights (K74 §1b) was
                  RETRACTED on 2026-12-12: that pair ran DIFFERENT weights (B = DG-11R, C = r48),
                  and matched-weight replays give 0 ms (R6 P0, experiments/sprint-r6-p0-2026-12-12/RESULTS.md).
                  The paired control is still the SAME structure (drive=r48 + finish=r48, two move
                  entries), so that any structural difference cancels in the gain instead of being
                  charged to the arm.
  why the handoff bank   a finish move has never seen a spawn start, so it must be trained on the
                  deployment state distribution (t=1.8, x≈3.2–3.37 m). A node entry at t>=0.3 costs
                  0.07 s / 12 seeds (experiments/sprint-a2-phasestructure C3); an entry at t>=1.8
                  measured free (variant B: one instance across the node; the two-entry assembly
                  later showed 0 ms with matched weights, R6 P0), re-verified 2026-12-12 with our own
                  best weight on the K74 §1 panel host (A single 2.229 s vs B same-weight
                  run->finish@1.8 2.231 s, 8/32 seeds
                  differing by 0.01 s rounding, falls 22 vs 19, 32/32 finished in both).
  what may NOT gate it   training-side `ret`/`success`/`metric@end` stay perfect while the deployed
                  assembly loses 0.8 s (K70 §5); only the official CLI's TS eval of the ASSEMBLED
                  strategy decides. Do not score the finish move single-node (in-loop eval of a
                  phase move measures the wrong thing — see tools/a2_assemble_eval.py).
  falsification     assembled drive(r48)->finish(A2R) on the check band must beat the
                  r48/r48 control assembly by >= 20 ms with the paired CI lower bound >= -20 ms
                  and the finish dwell (median finish_t - 1.8 s) shortened; otherwise the finish
                  segment is not reachable with this reward/initialiser and the remaining
                  candidate is a different donor/curriculum, not another node.
  budget            30 min training (train_s verified ~1800 s, MLX learner failures = 0) + TS.
  TS band           100-115 (the baseline recipe's band; disjoint from DG-14's 32-63 and
                   A2/A3's 456-471). NOT 8-39: it overlaps DG-14's selection band on 32-39.
                   NOT 456-471: that band was already the
                  in-loop selection set of A2/A3, so it cannot serve as a fresh measurement.
"""
import numpy as np

CHALLENGE = "sprint"
PROGRAM = "programs/sprint-a2-deploy.json"   # drive -> finish @t>=1.8 -> recover(BACK)
TRAINED_NODE = "finish"
BASE_STRATEGY = "submissions/a2_base_r48"    # drive runs r48 during training and in the export
WARM_START = "alpha_walking"
WARM_MLP = "../submissions/r48_sprint_hinge_long/policy.mlp.json"
INIT_STD = 0.1
LR = 1e-4
# r48's schedule, NOT fixed LR: DG-1 requires A2R to inherit all of r48's recipe (params AND
# DESIRED_KL) and vary only the node + the bank. The 2026-12-12 11:0x run used LR_FIXED=1e-4
# with no DESIRED_KL, i.e. it varied the actor LR schedule as well -- a two-variable arm whose
# reading cannot decide DG-1. That run is retracted as evidence
# (logs/dg1_a2r_hinge.lr-fixed-confound.log).
DESIRED_KL = 0.01
LR_FIXED = None

ENV = dict(start="handoff", bank="home/banks/a2-finish-handoff.json", handoff_share=1.0,
           fall="tilt45", end_on_finish=True, act_rand=False)
RACE_S = 30.0
# r48's own recipe, verbatim from configs/sprint/sn_chain_hinge.py
REWARD_PARAMS = dict(w_metric=2.0, w_prog=3.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, w_head=0.5,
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
    }


# 2026-12-12 correction: the first run selected checkpoints on 8-39, which OVERLAPS DG-14's
# selection band (32-63) on seeds 32-39. DG-1 says "TS_EVAL as the baseline recipe", and the
# baseline recipe (configs/sprint/sn_chain_hinge.py) uses 100-115 -- disjoint from DG-14 (32-63)
# and from A2/A3 (456-471). The arm is re-run with the clean band so checkpoint selection is not
# shared with another campaign's reads. The aborted 8-39 run is kept as logs/dg1_a2r_hinge.band8-39-aborted.log.
TS_EVAL = dict(enabled=True, seeds="100-115", every_s=30.0, nice=10, select="best", final=True)
