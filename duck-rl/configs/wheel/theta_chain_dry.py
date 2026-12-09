"""Hamster wheel (`wheel`) — r37 θ-curriculum chain DRY RUN (DR-B; DESIGN-E1E2.md selection D').

⚠ IDENTICAL to configs/wheel/theta_chain.py except CHAIN_STEPS = 200_000 (DR-B's frozen 200k budget, GPT verdict
2026-12-08) and this docstring. Purpose: verify the wiring end to end (stage switches, ckpt_from_start periodic
checkpoints, washout weights, self-stop at frac ≥ 1, final artifacts) before the frozen 75M launch.

Same move / program / eval as configs/wheel/baseline.py (the wheel-uphill-runner-opus@1 lineage); the only change is
the reward. Four θ-target penalty terms are added (P0-FREEZE v0.2.4 §2):

    r_new = r_base − λ · min[ ((θ* − θ)₊ / 5°)² , 1 ],   θ = rim_angle_deg,  g ≡ 1

trained as ONE continuous chain 0 → CHAIN_STEPS (env-step budget, self-stop at frac ≥ 1):

    0.0 – 0.2 N   θ* = 26°    (E1-a)   λ fixed
    0.2 – 0.4 N   θ* = 27.5°  (E1-b)   λ fixed
    0.4 – 0.6 N   θ* = 29°    (E1-c)   λ fixed
    0.6 – 0.8 N   θ* = 30.5°  (E1-d)   λ fixed
    0.8 – 0.9 N   θ* = 30.5°,  λ → 0 linearly (K=20 steps; the kit curriculum is a step function)
    0.9 – 1.0 N   washout: θ terms present with weight 0 = the raw reward, bit for bit

The θ terms carry NO REWARD_PARAMS weight — the λ rides on the CURRICULUM weights (no double scaling). Every stage
lists all four θ keys explicitly: Move.weights updates cumulatively over the stages with start ≤ frac, so a stage
missing a key would leak the previous stage's value (lab/spec.py:43-49).
"""
import numpy as np

CHALLENGE = "wheel"
PROGRAM = "programs/wheel-run.json"
TRAINED_NODE = "run"
WARM_START = "alpha_walking"  # the stock graph (the actor's shape); the weights come from WARM_MLP
WARM_MLP = "wheel-uphill-runner-opus@1"  # its card: walk node `run`, vx 0.19
INIT_STD = 0.05
LR = 1e-4
LR_FIXED = None  # the adaptive LR
WARMUP_ITERS = 30

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, act_rand=False)
R = 0.475   # rim radius, m (info.props[0].geometry.radius)
MGR = 3.43  # duck weight torque at 90 deg, N m
FRIC = 0.12  # bearing frictionloss, N m (info.props[0].params)
DAMP = 0.9  # bearing damping, N m s / rad
RACE_S = 15.0  # the Challenge's duration = the result of a seed that never finishes (D-19)
REWARD_PARAMS = dict(w_rim=20.0, w_ang=8.0, w_metric=20.0, w_finish=5.0, w_time=0.5, fall_pen=6.0, w_smooth=0.05,
                     w_y=20.0, y_free=0.05)
LAM = 0.9913  # the frozen λ (P0-FREEZE §3.1): fixed per stage; only the 0.8–0.9N segment decays it


def _theta_pen(s, target_deg):
    """−min[((θ* − θ)₊ / 5°)², 1]; θ = rim_angle_deg (the goose-CoM lever angle on the rim). g ≡ 1; the λ rides on
    the CURRICULUM weights, so this term carries no REWARD_PARAMS weight."""
    d = np.maximum(0.0, target_deg - s["rim_angle_deg"]) / 5.0
    return -np.minimum(d * d, 1.0)


def reward(s, p):
    """Per-second rates over the state columns (duck_rl/env.py state_doc; the wheel's: prop_*/wheel_*, rim_speed,
    rim_angle_deg; wheel_turns': turns_live, finished, finish_now, finish_t). The eight baseline terms are verbatim;
    the four θ-target penalties are added (their magnitude is the CURRICULUM weight, not a p[] entry)."""
    rim = np.clip(s["rim_speed"], -0.2, 0.8)                         # forward rim speed, m/s
    th = np.radians(s["rim_angle_deg"])
    v_eq = np.clip(R * (MGR * np.sin(th) - FRIC) / DAMP, -0.2, 0.8)  # the rim speed the duck's lever arm would hold
    return {
        "rim": p["w_rim"] * rim,
        "angle": p["w_ang"] * v_eq,
        "metric": p["w_metric"] * s["dmetric"] / 0.02,                # sums to w_metric x the turns reached
        "finish": p["w_finish"] * s["finish_now"] / 0.02,             # one-off at the full turn
        "time": -p["w_time"] * (1.0 - s["finished"]),                 # every second before it costs
        "fall": -(p["fall_pen"] + p["w_time"] * np.maximum(0.0, RACE_S - s["t"])) * s["fell"] / 0.02,
        "smooth": -p["w_smooth"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
        "lateral": -p["w_y"] * np.maximum(0.0, np.abs(s["y"]) - p["y_free"]),
        "theta_26": _theta_pen(s, 26.0),
        "theta_275": _theta_pen(s, 27.5),
        "theta_29": _theta_pen(s, 29.0),
        "theta_305": _theta_pen(s, 30.5),
    }


CHAIN_STEPS = 200_000  # DR-B dry budget (verdict 2026-12-08); the frozen chain is 75_000_000 in theta_chain.py


def _stage(w26=0.0, w275=0.0, w29=0.0, w305=0.0):
    """Every stage lists all four θ weights explicitly (Move.weights updates cumulatively; a missing key would leak
    the previous stage's value — lab/spec.py:43-49)."""
    return {"theta_26": w26, "theta_275": w275, "theta_29": w29, "theta_305": w305}


CURRICULUM = [
    (0.0, _stage(w26=LAM)),    # E1-a  26°
    (0.2, _stage(w275=LAM)),   # E1-b  27.5°
    (0.4, _stage(w29=LAM)),    # E1-c  29°
    (0.6, _stage(w305=LAM)),   # E1-d  30.5°
]
# E2 λ decay 0.8–0.9N: K=20 steps (each 375k steps ≈ 20 s wall at 18.5k steps/s). Integer starts (800+5i)/1000 — no
# float drift; the kit curriculum is a step function, so the "linear" decay is this staircase (endpoint-exact: λ at
# 0.8N, 0 from 0.9N; deviation ≤ one step width 0.05λ).
_K = 20
for _i in range(_K):
    CURRICULUM.append(((800 + 5 * _i) / 1000, _stage(w305=LAM * (1.0 - _i / _K))))  # 1.00, 0.95, …, 0.05 × λ
CURRICULUM.append((0.9, _stage()))  # E2 washout: all θ weights 0 = the raw reward bit for bit (terms kept, zeroed —
                                    # the terms accumulator still logs them: the washout observation is free)

TS_EVAL = dict(enabled=True, seeds="100-115", every_s=50.0, nice=10, select="best", final=True)