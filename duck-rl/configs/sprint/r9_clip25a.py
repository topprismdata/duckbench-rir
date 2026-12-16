"""R9 · FORWARD-CLIP CEILING 2.5 -> 2.8 — release the cruise-segment gradient.

Pre-registered 2026-12-14 after the r8-dg12 closeout (HOLD: w_smooth ladder 0.2/0.1/0.05/0.0
fully measured and all four points >= the 0.05 incumbent) and the zero-training attempt
reverse-engineering of the Sprint leader @quacker-yyc (2.169155 s, attempt 4k2cu6fd2ukn)
together with the #2 @bonuck (2.170867 s, attempt 4evrui8rkyk4).

WHERE THE TIME IS (measured 2026-12-14, 24 published replays, 50 Hz, linear interpolation)
  Per-seed segment durations, median (ours - champion), n=23 common finishes:
    0.5->1.0 m  +5.3 ms   (1/23 ours faster)
    1.0->2.0 m  +16.4 ms  (0/23)
    2.0->3.0 m  +9.5 ms   (2/23)
    3.0->4.0 m  +14.8 ms  (2/23)
    4.0->4.5 m  +2.3 ms   (9/23)
  segment medians sum to 48.3 ms = the board gap (2.217350 - 2.169155 = 48.195 ms).
  => the deficit is the CRUISE segment (1.0-4.0 m), not the last half-metre; at the 1.8 s
     handoff we are already 5.81 cm behind (leading on only 3/24 seeds).
  Distribution of the torso forward speed over 1.0-1.8 s (n=960 samples per side):
    ours   mean 2.418  p50 2.441  p95 2.716  max 2.945 ; >2.5 = 39.6 % of which [2.5,2.8) = 39.0 %
    champ  mean 2.460  p50 2.517  p95 2.800  max 2.927 ; >2.5 = 52.2 % of which [2.5,2.8) = 47.0 %, >2.8 = 5.2 %
  Under `clip(fwd, -0.5, 2.5)` the progress term is CONSTANT on 39 % of the cruise samples:
  the policy earns nothing for the fastest part of its own gait. Raising the ceiling to 2.8
  restores a rising gradient exactly there. 2.8 is NOT the terminal answer (the leader still
  exceeds it on 5.2 % of samples); it is the next single step on the same ladder.

WHY NOT THE OTHER CANDIDATES (each refuted with data, recorded so a null is not re-read)
  * HANDOFF TIME: swept t>=1.6/1.7/1.8/1.9 zero-training on seeds 0-31 (official CLI).
    1.6 -> 17/32 finished 3.30 s; 1.7 -> 19/32 2.66 s; 1.8 -> 32/32 2.22 s; 1.9 -> 32/32 2.22 s.
    Earlier handoffs break the finish move's entry state distribution. The knob is closed.
  * SMOOTH LADDER: 0.2/0.1/0.05/0.0 all measured; r8-dg12 (0.0) settled FALSIFY, paired
    median +44.5 ms, 31/32 seeds worse. The brake is NOT the binding constraint.
  * FAST HINGE (w_fast=40 @ fast_q=2.35): continuous, NOT saturated. At the incumbent median
    finish_t 2.232 the term still pays 40*(2.35-2.232)=4.72 and its slope is nonzero, so lowering
    fast_q would push the incumbent into a ZERO-reward region: measured on the 24 official seeds
    only 1/24 finish below 2.20 s (23/24 ABOVE it), so fast_q=2.20 zeroes the term for 23/24 seeds
    while paying nothing to the one seed that is already faster. It stays at 2.35.
  * HOST / STRUCTURE: @bonuck (2.170867, 1.7 ms behind the leader) runs THREE walk-stand moves
    with ZERO feed and ZERO raw nodes. A raw host + lean ramp is therefore NOT required to reach
    the 2.17 tier; the deficit is in the walk-stand move weights. No host change in this arm.
  * FALLS: the 38 fall transitions the probe reports on `drive` are post-finish wall contacts
    (upright dips below 0.3 occur 0 times in the first 2.2 s of all 24 of our replays).
    Cosmetic; not a lever.

SINGLE VARIABLE: this is `dg11_smooth_cut.py` (the arm that produced `dg11r_sc60`, which
supplies the live `drive` weights) with ONE byte changed: the progress clip upper bound
2.5 -> 2.8. w_smooth stays 0.05, w_prog 3.0, fast hinge 40 @ 2.35, DESIRED_KL 0.01, LR 1e-4,
ENV, PROGRAM and TS_EVAL are byte-for-byte the donor recipe.

WARM START IS THE INCUMBENT'S OWN WEIGHTS, NOT r48. `WARM_MLP` = `submissions/dg11r_sc60/
policy.mlp.json`, byte-identical (sha256 dd1af460e71a0f877a5a593357634b8f11c774f71c10fd982b88fe2ccf498b81)
to the deployed `drive` move `r7_dg11r_finish/base-0.mlp.json`. Continuing from r48's 22b448ec
instead would confound the clip change with warm-start lineage AND dose (r48 is the pre-donor arm),
so neither a win nor a null would be attributable to 2.5 -> 2.8. The self-check at the bottom of
this file refuses to train on any other policy.

CONTROL ARM A IS THIS FILE: the identical recipe at clip 2.5 from the same dd1af460 warm start
and the same step budget as `r9_clip28.py` (the B arm). It exists so "clip 2.8 beat the
incumbent" can be separated from "30 more minutes on dd1af460 helped" — the measured failure mode
in this project (A3: a warm-started policy continued under a different reward degraded monotonically
from the first checkpoint) makes that ambiguity likely, not hypothetical.

VERDICT RULE (pre-registered): the clip ladder 2.5 -> 2.8 is credited ONLY to arm B when
B - A < 0 on the per-seed paired median over band 8-39. A vs the incumbent (zero training) is
the continuation-cost control: if A alone already beats the incumbent, the change is dose, not clip.

READOUT (registered before the run)
  * CLOCK: official CLI panel, pre-registered band 8-39, vs the structurally aligned control
    `submissions/r7_dg11r_finish` (assembled drive+finish, 2.217350 on the official board).
    Deterministic sim verified 2026-12-14 (same strategy, two runs, per-seed max diff 0.0),
    so the paired per-seed median is an exact reading, not an estimate:
      EXPLOIT  iff the paired per-seed median (r9 - control) < 0 AND the headline does not worsen.
      EXPLORE  iff at least one 1.0-4.0 m segment median improves >= 10 ms with no total degradation.
      HOLD     otherwise. CI machinery is unnecessary but falls_per_1k must still be reported.
  * MECHANISM: the fraction of 1.0-1.8 s samples above 2.5 must DROP (gradient released);
    if it stays at ~39 % while finish_t worsens, the term is not the constraint and the next
    lever must be the leader's own cruise speed, not this clip.
  * CONFIRMATION: the sim is deterministic, so the accept decision is on band 8-39 alone; a
    fresh segment (3000-3200) is used ONLY to check that the gain is not a seed-distribution
    artefact. Selection uses 8-39; confirmation seeds are never used for selection.
  * TRAP: training-side ret/success/metric are not gates. Only the assembled strategy's
    official CLI eval decides (same rule that killed r48's A3 continuation).
"""
import numpy as np

CHALLENGE = "sprint"
PROGRAM = "programs/sprint-fast.json"
TRAINED_NODE = "run"
WARM_START = "alpha_walking"
# THE INCUMBENT'S OWN WEIGHTS: sha256 dd1af460 == the deployed `drive` move (r7_dg11r_finish/base-0).
# NOT r48 (22b448ec): that would confound the clip ceiling with warm-start lineage + dose.
WARM_MLP = "submissions/dg11r_sc60/policy.mlp.json"
INIT_STD = 0.1
LR = 1e-4
DESIRED_KL = 0.01
LR_FIXED = None

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, act_rand=False)
RACE_S = 30.0
# donor recipe verbatim, EXCEPT nothing: the clip ceiling lives in reward(), not here
REWARD_PARAMS = dict(w_metric=2.0, w_prog=3.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, w_head=0.5,
                     w_smooth=0.05, w_fast=40.0, fast_q=2.35)


def reward(s, p):
    up = s["up32"]
    fwd = (s["disp"][:, 0] - s["prev_disp"][:, 0]) / 0.02
    return {
        "metric": p["w_metric"] * s["dmetric"] / 0.02,
        # SINGLE VARIABLE: 2.5 -> 2.8 (donor dg11_smooth_cut.py had 2.5)
        "progress": p["w_prog"] * up * np.clip(fwd, -0.5, 2.5),
        "finish": p["w_finish"] * s["finish_now"] / 0.02,
        "time": -p["w_time"] * (1.0 - s["finished"]),
        "fall": -(p["fall_pen"] + p["w_time"] * np.maximum(0.0, RACE_S - s["t"])) * s["fell"] / 0.02,
        "heading": -p["w_head"] * (1.0 - np.cos(s["hdg"])),
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
        "fast": p["w_fast"] * np.maximum(0.0, p["fast_q"] - s["finish_t"]) * s["finish_now"] / 0.02,
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=30.0, nice=10, select="best", final=True)

# anti-drift: the warm start MUST be the incumbent's own drive weights (dd1af460 = the deployed
# `drive` move). A different policy makes the clip change unattributable.
EXPECTED_WARM_SHA = "dd1af460e71a0f877a5a593357634b8f11c774f71c10fd982b88fe2ccf498b81"
EXPECTED_CLIP_UPPER = 2.5


def _self_check() -> None:
    import hashlib
    from pathlib import Path
    kit = Path(__file__).resolve().parents[2]
    warm = Path(WARM_MLP)
    if not warm.is_absolute():
        for base in (kit, kit / "home"):
            if (base / warm).exists():
                warm = base / warm
                break
    got = hashlib.sha256(warm.read_bytes()).hexdigest()
    if got != EXPECTED_WARM_SHA:
        raise SystemExit(
            f"{WARM_MLP}: sha256={got} != incumbent dd1af460 (this arm would confound the "
            f"clip ceiling with warm-start lineage)")
    src = Path(__file__).read_text()
    if f"np.clip(fwd, -0.5, {EXPECTED_CLIP_UPPER})" not in src:
        raise SystemExit(f"progress clip upper bound is not {EXPECTED_CLIP_UPPER}")


_self_check()