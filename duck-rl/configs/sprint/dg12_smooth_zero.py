"""DG-11Z · SMOOTH REMOVED (dose-response third point) — remove the brake that the live telemetry says is the biggest one.

Pre-registered 2026-12-11 after DG-10's mid-run audit (same seeds, same panel, log.jsonl means):

| term | it 20 | it 2670 |
|---|---|---|
| metric | +3.63 | +3.84 |
| progress | +5.44 | +5.76 |
| smooth | -0.62 | **-0.57** |
| lateral (DG-10's new term) | -0.49 | -0.14 |
| slip (DG-10's new term) | -0.22 | -0.21 |

`smooth` = -w_smooth * sum((action - prev_action)**2) is the ONLY term that penalises how FAST the
joints may move, and at -0.57 it pays 1.6x the two leak terms DG-10 added COMBINED. So if cycling
rate is what separates us from @quacker, this brake is the thing to loosen -- and loosening it needs
no new reward surface.

WHY NOT "REWARD CADENCE" (the idea this replaced, recorded so a null cannot be re-read as it)
  Measured on the champion's own trajectories (experiments/sprint-champion-compare + /tmp/stride):
  BOTH runners complete the SAME number of gait cycles to the line (7.3 vs 7.3), and his cycle
  FREQUENCY is +6.3 % (3.37 Hz vs 3.17 Hz, trunk-attitude fundamental, three channels agreeing).
  Cadence therefore IS 1/time here: a direct cadence bonus would not identify a mechanism, it would
  just pay for finishing sooner and invites padding tiny extra steps. Cutting the existing action-rate
  brake reaches the same mechanism without that hack surface.

SINGLE VARIABLE: r48's own recipe, warm start `submissions/r48_sprint_hinge_long/policy.mlp.json`,
one node, DESIRED_KL adaptive, w_prog 3.0, forward clip 2.5, fast hinge 40 @ 2.35 -- identical to
`sn_chain_hinge.py` except `w_smooth`, which goes 0.1 -> 0.0 (NOT 0.05: dg11 already landed 0.05;
NOT 0.2: 0.2 is `configs/sprint/baseline.py`'s stock value; the r48 lineage already lives at 0.1,
landed by arm S-N1, which measured -0.009 s paired with CI [-0.0199, -0.0036], 24/32 seeds
improved). So this arm continues a direction that already moved, instead of opening a new one.
  Expected live share at 0.0: the smooth term pays exactly 0 -- the largest single brake is removed
  outright (dose-response ladder: 0.2 baseline -> 0.1 S-N1 -> 0.05 dg11 -> 0.0 this arm).

READOUT (registered before the run)
  * MECHANISM: trunk-attitude dominant frequency on the exported move's replay, measured exactly as
    the champion's was (qpos[3:7] -> roll, FFT over 0.4 s..finish, 1-12 Hz): 3.17 Hz -> **>= 3.30 Hz**,
    with steps-to-line unchanged (if steps drop while time improves, the gait changed, the arm is not
    answering this question).
  * CLOCK: official-panel paired deltas on seeds 472-855 (16 x 24 seeds, same machine for baseline and
    candidate), full 24-rank pairing + per-seed median difference. best-12 alone is not a verdict.
  * RISK to watch: action-rate is also what keeps the policy stable. falls_per_1k rose from ~0 is the
    failure mode; the leaders already tolerate 24-39 falls over 24 seeds, so a small rise is acceptable
    but must be reported, not hidden.
  * CI crossing zero = NO EVIDENCE, not mechanism refuted.
"""
import numpy as np

CHALLENGE = "sprint"
PROGRAM = "programs/sprint-fast.json"
TRAINED_NODE = "run"
WARM_START = "alpha_walking"
WARM_MLP = "submissions/r48_sprint_hinge_long/policy.mlp.json"   # continue the incumbent (its it=0 start eval = the control)
INIT_STD = 0.1
LR = 1e-4
DESIRED_KL = 0.01
LR_FIXED = None

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, act_rand=False)
RACE_S = 30.0
REWARD_PARAMS = dict(w_metric=2.0, w_prog=3.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, w_head=0.5,
                     w_smooth=0.0, w_fast=40.0, fast_q=2.35)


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


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=30.0, nice=10, select="best", final=True)
