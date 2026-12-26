"""Ducky Steps (`steps`): A7 combine — hp072 posture + E2a launch weight + post-window heading hold.

Three levers, each with its own gate-v2.1 evidence (candidate map, 2026-12-05/06):

  1. PROGRAM = programs/steps_hp072.json (A6-2 robustness lever): head_pitch 0.72 vs
     fall07's 0.9. Gate: finish 122/124, DNF 2 (baseline 118/6), rescues the hard
     DNF queue; best12 4.320 vs baseline 4.342; G1/G1b/G2a/G2b/G3 PASS, FAILS only
     G4 (drift_med 0.331, drift tail 7 -> 66 seeds).
  2. launch_gain=4.0, launch_tau=0.6 (E2a speed lever): progress time-weight
     w(t)=1+4*exp(-t/0.6). Gate: best12 4.112 (champion band, leader ~4.11),
     but DNF 14 and drift tail 38 -> FAIL G2a+G4.
  3. heading_hold v2 (NEW, mechanism-backed + calibrated): the region-decomposed
     drift diagnosis (diag_regions_hp072.json, home/runs/steps_r4_d2yaw/pstack/,
     2026-12-06) shows hp072's excess drift is a SYSTEMATIC positive bias in the
     POST window (x >= 1.7): drift_post diff +0.249 rad (med +0.307, 90/116
     worse), while the pre-window cancellation is PRESERVED (drift_pre diff
     -0.069, worse 1/116) and the win window is neutral (-0.006). The heading
     probe (diag_heading_probe_hp072.json, both_finish n=116) then FALSIFIED the
     v1 design (hold target 0.977): the policies' actual post-window yaw is
     ~ +0.07 rad (hp072) / +0.035 (fall07) -- ~0.9 rad AWAY from 0.977 -- so
     BOTH the existing heading term (hdg_target 0.977, factor exp(-9) ~ 1e-4)
     and the v1 hold (factor exp(-36.5) ~ 1e-16 at the median post yaw;
     measured E[old hold] = 1.38e-05/tick vs E[progress] 8.115 -> ratio 1.7e-6)
     are dead terms for
     straight-walking policies. v2 RETARGETS the hold to 0.0 (straight-walk
     reference; env heading() == attitude() yaw, formula-identical, frame-
     verified) and recalibrates via the d2yaw rho=5% contract on TRUNCATED
     (pre-finish) windows -- calib_hold.py, hp072 finisher pool n=122:
         heading_hold = 1.08 * 1{x >= 1.7} * exp(-(hdg / 0.25)^2)
     sigma 0.25 keeps a monotone gradient across the observed drift range
     (post p90 +0.287, truncated-window max +0.47); gain 1.08 gives rho =
     1.08 * E[term*mask] 0.3756 / E[pr_full] 8.115 = 5.0% (d2yaw precedent used
     the exact calibrated dose, w_yaw=0.0964). The d2yaw rate^2 penalty route
     stays rejected (empirical: drift_med 0.508 vs its own base 0.193, gate
     FAIL -- blunt, flips the natural pre-window cancellation). Additive bonus,
     OUTSIDE G (no fall-penalty / finish-bonus side effect), pre/win untouched
     by construction, not a rate penalty.

Uncertainty (stated for GPT review):
  - Hold dose CALIBRATED (rho=5%, hp072 pool, truncated windows) but the rho
    denominator DEVIATES from the d2yaw precedent: calib_yaw.py's E[pr_full]
    2.920 included post-finish ticks (dilution artifact; end_on_finish=True
    means training only ever sees pre-finish ticks), here E[pr_full] = 8.115
    is the training-relevant pre-finish rate. If the review prefers the
    literal diluted contract, the equivalent gain is ~0.39 -- flagged for the
    review round, not silently changed.
  - If the post-window gait legitimately requires heading change, a fixed-
    target hold fights it; reward() is stateless (no per-episode hdg-at-entry
    memory), so a fixed target is the only option in the config vocabulary.
  - Lever interaction UNTESTED: hp072 tail 66 + e2a tail 38 are orthogonal
    mechanisms; the combination's drift tail is the main G4 risk (allowance:
    tail <= 12). If the hold term fails, fallbacks: A7-plain (levers 1+2 only,
    G4 FAIL predicted), or a drift-mechanism redesign (Alt-A).
  - Init: hp072 best ckpt-70254592.pt (ts_eval mean 4.416 on the TS_EVAL 16-seed
    pool, run 20261205-124736-d19650) — posture adaptation already absorbed;
    both new levers are reward-side. Alternative: fall07 best init (clean slate,
    but must re-learn the hp072 posture as A6 did).

Chain-init: home/runs/steps_a6_2_hp072/ckpt-70254592.pt (WARM_MLP is the shape
template only). Gate v2.1 before any submit. Design + review:
home/runs/steps_fall07_b0r1/pstack/gpt-a7-review-package-2026-12-06.md."""
import numpy as np

CHALLENGE = "steps"
PROGRAM = "programs/steps_hp072.json"  # A7 lever 1: head_pitch 0.72 (A6-2 robustness posture); otherwise identical to fall07
TRAINED_NODE = "run"
WARM_START = "alpha_walking"        # the actor's shape; the weights come from WARM_MLP
WARM_MLP = "home/runs/steps_train_v8/ts_eval/ckpt-100507648/policy.mlp.json"   # shape template only; real init via --init
INIT_STD = 0.1
LR = 1e-4  # the kit defaults
TARGETS = [14.25, 12.01]  # the board's medium and hard rows

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, end_s=20.0, term_at_end=False, act_rand=False)
REWARD_PARAMS = dict(progress=7.0, vx_min=-0.3, vx_max=1.2, lag=0.4, lag_sigma=0.15, v_ref=0.19, x_ref_max=4.09,
                     lateral=0.02, lat_sigma=0.15, heading=0.1, hdg_sigma=0.3, hdg_target=0.977, fall_s=0.7, success_b0_s=3.0,
                     success_per_s=1.0, episode_s=20.0, action_rate=0.2,
                     launch_gain=4.0, launch_tau=0.6,
                     hold_x=1.7, hold_target=0.0, hold_gain=1.08, hold_sigma=0.25)


def reward(s, p):
    """Per-second rates over the state columns (duck_rl/env.py state_doc; torso_reach's: dist, finished, finish_now,
    finish_t)."""
    G = p["progress"] * p["v_ref"] + p["lag"] + p["lateral"] + p["heading"]   # good-step rate (alive = 0); heading_hold deliberately OUTSIDE G
    vx = (s["disp"][:, 0] - s["prev_disp"][:, 0]) / 0.02                       # along the lane, m/s
    x = s["disp"][:, 0]
    keep = np.exp(-(np.maximum(0.0, np.minimum(p["v_ref"] * s["t"], p["x_ref_max"]) - x) / p["lag_sigma"]) ** 2)
    hdg = (s["hdg"] + np.pi) % (2 * np.pi) - np.pi
    launch_w = 1.0 + p["launch_gain"] * np.exp(-s["t"] / p["launch_tau"])
    hold_w = (x >= p["hold_x"]).astype(np.float64)                             # A7 lever 3: post-window indicator (diag_regions_hp072.json boundary)
    return {
        "progress": p["progress"] * launch_w * np.clip(s["upright"], 0.0, 1.0) ** 2 * np.clip(vx, p["vx_min"], p["vx_max"]),
        "lag": p["lag"] * keep,
        "lateral": p["lateral"] * keep * np.exp(-(s["y"] / p["lat_sigma"]) ** 2),
        "heading": p["heading"] * keep * np.exp(-((hdg - p["hdg_target"]) / p["hdg_sigma"]) ** 2),  # FLIP: reward hdg ~= 56 deg
        "heading_hold": p["hold_gain"] * hold_w * np.exp(-((hdg - p["hold_target"]) / p["hold_sigma"]) ** 2),  # A7 lever 3 v2: post-window straight-walk hold, retarget 0.0 + rho=5% calibrated (calib_hold.py)
        "fall": -(p["fall_s"] * G / 0.02) * s["fell"],
        "finish": (p["success_b0_s"] + p["success_per_s"] * np.maximum(p["episode_s"] - s["t"], 0.0)) * G / 0.02
                  * s["finish_now"],
        "smooth": -p["action_rate"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=50.0, nice=10, select="best", final=True)