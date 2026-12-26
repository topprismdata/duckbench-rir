"""Hamster wheel (`wheel`) — P1: push-phase specialist (owner-authorized 2026-12-26, "授权 P1 发射").

The P0 forensics (experiments/wheel-p0-2026-12-26/) measured the whole 0.55 s gap to the
record in the PUSH segment: launch identical (0.213 vs 0.204 m/s), push 0.799 vs 0.646,
record still ramping at finish (+0.039 m/s/s) while our champion decays (0.577). The record
itself switches nodes run 1.2 s -> drive 0.5 s -> push (its meta: "the push gait ramps the
wheel faster"). P1 trains a specialist for the drive+push phases on the champion's REAL
drive-entry distribution (handoff bank recorded with the champion driving `run`).

Single new mechanism class vs the closed wheel axes (K125/K134/WANG/MIN reopening clause:
"officially valid program/gait representation change"): per-node specialization + handoff
entry distribution. Everything else = the K123 W-B conventions (champion warm start,
baseline reward verbatim, INIT_STD 0.05, LR 1e-4 adaptive, WARMUP_ITERS 30, TS 100-115
select=best).

Pre-registration: experiments/wheel-p1-push-2026-12-26/PREREG.md (frozen before launch).
"""
import numpy as np

CHALLENGE = "wheel"
PROGRAM = "programs/wheel-p1-drivepush.json"  # run(champion move) 1.2s -> drive 0.5s -> push; no feed
TRAINED_NODE = ["drive", "push"]              # the policy trains from the drive entry, bound to both in the export
SCHEDULE = [(0.5, "push")]                    # episode starts AT the drive entry (bank); push 0.5 s later
WARM_START = "alpha_walking"                  # the actor's shape; the weights come from WARM_MLP
WARM_MLP = "submissions/r37_wheel_chain_champ/policy.mlp.json"  # 5.08 board weights (mv_d1c7ce1fb098)
INIT_STD = 0.05
LR = 1e-4
LR_FIXED = None  # the adaptive LR
WARMUP_ITERS = 30

ENV = dict(start="handoff", bank="banks/wheel-p1-drive-entry-champ.json", handoff_share=1.0,
           fall="tilt45", end_on_finish=True, act_rand=False)
R = 0.475   # rim radius, m
MGR = 3.43  # duck weight torque at 90 deg, N m
FRIC = 0.12 # bearing frictionloss, N m
DAMP = 0.9  # bearing damping, N m s / rad
RACE_S = 15.0
REWARD_PARAMS = dict(w_rim=20.0, w_ang=8.0, w_metric=20.0, w_finish=5.0, w_time=0.5, fall_pen=6.0, w_smooth=0.05,
                     w_y=20.0, y_free=0.05)


def reward(s, p):
    """Per-second rates over the state columns; verbatim baseline wheel reward (K58 s5: no new reward terms)."""
    rim = np.clip(s["rim_speed"], -0.2, 0.8)
    th = np.radians(s["rim_angle_deg"])
    v_eq = np.clip(R * (MGR * np.sin(th) - FRIC) / DAMP, -0.2, 0.8)
    return {
        "rim": p["w_rim"] * rim,
        "angle": p["w_ang"] * v_eq,
        "metric": p["w_metric"] * s["dmetric"] / 0.02,
        "finish": p["w_finish"] * s["finish_now"] / 0.02,
        "time": -p["w_time"] * (1.0 - s["finished"]),
        "fall": -(p["fall_pen"] + p["w_time"] * np.maximum(0.0, RACE_S - s["t"])) * s["fell"] / 0.02,
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
        "lateral": -p["w_y"] * np.maximum(0.0, np.abs(s["y"]) - p["y_free"]),
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=50.0, nice=10, select="best", final=True)
