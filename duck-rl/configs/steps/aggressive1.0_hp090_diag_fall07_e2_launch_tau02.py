"""Ducky Steps (`steps`): fall07 + E2a-short launch-weighted progress (launch_tau=0.2; single variable vs E2a tau=0.6).

Champion lever (analysis-2026-12-05.md sec 2): the 0.22 s gap to quacker-yyc (4.11 s) is ALL
speed, split launch (t 0-0.5 s at 0.56-0.62 m/s, ~0.15 s recoverable) + dip (x 0.3-1.7 m at
0.90-0.94 m/s, ~0.05 s). Top speed 1.13 already > champ avg 0.976, so the cap (E1) is not the
lever. E2a boosts the progress term with a time-decay launch weight w(t)=1+launch_gain*exp(-t/launch_tau)
so early-episode velocity is worth launch_gain+1 x more, decaying to ~1.0 by t>=2 s (cruise/dip
reward unchanged). Rationale: fall penalty is ~50x the progress rate (~64.75 vs ~1.3 per s), so a
cautious launch is currently rational; the launch weight must out-price that fall aversion.
Design doc: home/runs/steps_fall07_b0r1/pstack/e2-launch-design-2026-12-06.md.
Single variable vs E2a: ONLY launch_tau 0.6->0.2 (shorter launch-boost window; launch_gain=4.0 and all else frozen).
Chain-init from fall07 best ckpt (same as E1/A6). Gate v2.1 before any submit."""
import numpy as np

CHALLENGE = "steps"
PROGRAM = "programs/steps_hp090.json"  # `run` walks at vx 0.19, head_pitch 0.9 (frozen)
TRAINED_NODE = "run"
WARM_START = "alpha_walking"        # the actor's shape; the weights come from WARM_MLP
WARM_MLP = "home/runs/steps_train_v8/ts_eval/ckpt-100507648/policy.mlp.json"   # current incumbent (4.694 s)
INIT_STD = 0.1
LR = 1e-4  # the kit defaults
TARGETS = [14.25, 12.01]  # the board's medium and hard rows

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, end_s=20.0, term_at_end=False, act_rand=False)
REWARD_PARAMS = dict(progress=7.0, vx_min=-0.3, vx_max=1.2, lag=0.4, lag_sigma=0.15, v_ref=0.19, x_ref_max=4.09,
                     lateral=0.02, lat_sigma=0.15, heading=0.1, hdg_sigma=0.3, hdg_target=0.977, fall_s=0.7, success_b0_s=3.0,
                     success_per_s=1.0, episode_s=20.0, action_rate=0.2, launch_gain=4.0, launch_tau=0.2)


def reward(s, p):
    """Per-second rates over the state columns (duck_rl/env.py state_doc; torso_reach's: dist, finished, finish_now,
    finish_t)."""
    G = p["progress"] * p["v_ref"] + p["lag"] + p["lateral"] + p["heading"]   # the good-step rate (alive = 0)
    vx = (s["disp"][:, 0] - s["prev_disp"][:, 0]) / 0.02                       # along the lane, m/s
    x = s["disp"][:, 0]
    keep = np.exp(-(np.maximum(0.0, np.minimum(p["v_ref"] * s["t"], p["x_ref_max"]) - x) / p["lag_sigma"]) ** 2)
    hdg = (s["hdg"] + np.pi) % (2 * np.pi) - np.pi
    launch_w = 1.0 + p["launch_gain"] * np.exp(-s["t"] / p["launch_tau"])
    return {
        "progress": p["progress"] * launch_w * np.clip(s["upright"], 0.0, 1.0) ** 2 * np.clip(vx, p["vx_min"], p["vx_max"]),
        "lag": p["lag"] * keep,
        "lateral": p["lateral"] * keep * np.exp(-(s["y"] / p["lat_sigma"]) ** 2),
        "heading": p["heading"] * keep * np.exp(-((hdg - p["hdg_target"]) / p["hdg_sigma"]) ** 2),  # FLIP: reward hdg ~= 56 deg
        "fall": -(p["fall_s"] * G / 0.02) * s["fell"],
        "finish": (p["success_b0_s"] + p["success_per_s"] * np.maximum(p["episode_s"] - s["t"], 0.0)) * G / 0.02
                  * s["finish_now"],
        "smooth": -p["action_rate"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=50.0, nice=10, select="best", final=True)
