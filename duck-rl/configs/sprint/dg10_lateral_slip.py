"""DG-10 · LATERAL+SLIP — the last Sprint arm, pinned to the two leaks we actually measured.

Pre-registered 2026-12-11 (contract: docs/decisions/2026-12-11-sprint-post-A3-gates.md).
Run ONLY with the user's go-ahead: it spends 30 min of training budget.

WHY THESE TWO TERMS AND NOT "ANTI-BRAKE" GENERICALLY
  Measured leaks (same traces, official definitions; K71 §11, experiments/sprint-dg-screens):
    - finish zone vy_rms = 0.404 m/s and vz_rms = 0.303 — the WORST of the whole race — while the
      reward only penalises heading ANGLE (1 − cos hdg). Lateral VELOCITY has never been penalised.
    - all three runners share 3.33 Hz cadence and 12–14 rad/s peak joint rates; our hip swing is the
      LARGEST (1.44 vs 1.25 rad) and our step length the SHORTEST (0.78 vs 0.82–0.84 m) ⇒ the loss is
      at the contact interface (loaded foot slipping), not in cycling.
  DROPPED, with reason: a negative-Fx (braking shear) term. lab/duck.py FIELDS carries NO foot shear
  force (lin_vel, ang_vel, gyro, gravity, height, tilt, pitch, roll, joint_pos, joint_vel, head,
  head_z, feet_contact, feet_z, action, prev_action, command, t, phase, disp) — Fx exists only in
  tools/m0_replay.py's contact-force post-processing. Adding a state column changes the env, which is
  not a single-variable arm. Fx stays a measurement, not a term.

RECIPE: r48's OWN, entirely — that is the point after A3, which differed from r48 in reward, LR
schedule AND reset distribution (CEX:sprint:a3-single-cause-overclaim). Single node, spawn start,
DESIRED_KL adaptive, w_prog 3.0, forward clip 2.5, w_smooth 0.1, fast hinge 40 @ 2.35. Compared with
`sn_chain_hinge.py` the ONLY change is the two added penalty terms.

MAGNITUDES, MEASURED on a shape-corrected fixture (4096 samples of r48-like state: |vy| ≤ 0.5 m/s,
|q̇_leg| ≤ 14 rad/s, both feet cycling; continuous positives metric +4.51/s, progress +7.01/s =
11.49/s, existing smooth brake −0.933/s = 8.1 %):

| weights | lateral | slip | combined | share of positives |
|---|---|---|---|---|
| `w_lat 2.0, w_slip 0.5` (first draft) | −0.057 | −0.212 | **−0.269/s** | **2.3 %** (3.5× weaker than smooth) |
| `w_lat 6.0, w_slip 2.0` (shipped) | −0.170 | −0.849 | **−1.019/s** | **8.9 %** ≈ smooth's 8.1 % |

So the first draft would have measured almost nothing; the shipped weights put both terms in the same
order as the existing smooth brake without dominating it. (An even earlier reading of these numbers
came from a fixture with a shape bug — 2-D draws were `(N,2)` instead of `(N,14)/(N,2)/(N,3)` — the
table above is the corrected run.)
AUDIT before believing the arm: at it≈20 read `terms` in
home/runs/<label>/log.jsonl and confirm both new terms are non-zero and < 10 % of metric — if either
is ~0 the weight is mis-scaled and the arm measures nothing.

DECISION RULE (registered so a null cannot be over-read)
  · PRIMARY readout = mechanism, not clock: finish-zone vx (3.5→4.5 m via m0_replay on the exported
    move) 2.483 → ≥2.60, and finish-zone vy_rms below 0.404.
  · acceptance = assembled single-node move on fresh seeds 472-855, 16 × 24 panels (16 separate calls:
    simulate caps one call at 64 seeds), reporting paired best-12 AND per-rank deltas across all 24
    ranks AND the median per-seed delta (K70 §10: the deficit is a distribution-wide shift, so
    best-12 alone is inadmissible). PASS = improvement CI lower bound > 20 ms.
  · a CI crossing zero means NO EVIDENCE, not "the mechanism is wrong": a tens-of-ms effect sits AT
    the 20 ms MDE by construction. Only a significantly worse result refutes the direction.
  · validity gate: train_s ≈ 1800 s and `MLX learner failed` count == 0, else INVALID (a2_fin/A3).
  · if this arm is flat, Sprint closes for this budget cycle and the rotation goes to Wheel.
"""
import numpy as np

CHALLENGE = "sprint"
PROGRAM = "programs/sprint-fast.json"     # single node: no ~70 ms phase tariff to pay (gate rule 2)
TRAINED_NODE = "run"
WARM_START = "alpha_walking"
WARM_MLP = "submissions/r48_sprint_hinge_long/policy.mlp.json"   # continue the incumbent itself
INIT_STD = 0.1
LR = 1e-4
DESIRED_KL = 0.01
LR_FIXED = None                            # r48's schedule, NOT fixed LR (A3's third confound)

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, act_rand=False)
RACE_S = 30.0
LEGS = (slice(0, 5), slice(9, 14))         # left leg joints 0-4, right leg 9-13 (env.py LEGS)

REWARD_PARAMS = dict(w_metric=2.0, w_prog=3.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, w_head=0.5,
                     w_smooth=0.1, w_fast=40.0, fast_q=2.35,
                     w_lat=6.0, lat_dead=0.15, w_slip=2.0, slip_scale=1000.0)


def reward(s, p):
    up = s["up32"]
    fwd = (s["disp"][:, 0] - s["prev_disp"][:, 0]) / 0.02
    c = np.asarray(s["feet_contact"], np.float64)              # (N,2) per-foot contact
    lv = np.abs(np.asarray(s["lin_vel"], np.float64)[:, 1])    # body-frame lateral velocity = vy
    jv = np.asarray(s["joint_vel"], np.float64)
    slip = np.zeros(c.shape[0])
    for k in range(2):                                         # legged-gym foot_slip idiom
        slip += np.clip((jv[:, LEGS[k]] ** 2).sum(axis=1), 0.0, 600.0) * (c[:, k] > 0.5)
    return {
        "metric": p["w_metric"] * s["dmetric"] / 0.02,
        "progress": p["w_prog"] * up * np.clip(fwd, -0.5, 2.5),
        "finish": p["w_finish"] * s["finish_now"] / 0.02,
        "time": -p["w_time"] * (1.0 - s["finished"]),
        "fall": -(p["fall_pen"] + p["w_time"] * np.maximum(0.0, RACE_S - s["t"])) * s["fell"] / 0.02,
        "heading": -p["w_head"] * (1.0 - np.cos(s["hdg"])),
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
        "fast": p["w_fast"] * np.maximum(0.0, p["fast_q"] - s["finish_t"]) * s["finish_now"] / 0.02,
        # ---- the two measured leaks ----
        "lateral": -p["w_lat"] * np.clip(lv - p["lat_dead"], 0.0, 1.0) ** 2,
        "slip": -p["w_slip"] * slip / p["slip_scale"],
    }


TS_EVAL = dict(enabled=True, seeds="856-871", every_s=30.0, nice=10, select="best", final=True)
