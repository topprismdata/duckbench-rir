"""Sprint (`sprint`): T1 probe — the trust region, not the reward (2026-12-09).

Evidence that motivated it (tools/m0_replay.py + home/runs/r38_sprint_sn3/dare_log.jsonl):
  * 98 % of the time deficit vs a constant-cruise ideal is in the first metre (start zone 0.820 s of 2.322 s,
    1.28 m/s); the start is torque-saturated (atlim 0.602) but relieving the saturation does NOT buy speed:
    at x1.5 current limit the same policy is 0.085 s SLOWER (paired, 27/32 seeds, every zone), 5/32 fall.
  * the optimizer is frozen: kl_mb 0.013-0.022 against DESIRED_KL 0.01, so the adaptive rule
    (lr = max(1e-5, lr/1.5) when kl > 2*desired) pins the actor LR at its 1e-5 floor; the last third of the
    r38 run improved 0.00 s.

Single-variable against sn_chain.py: DESIRED_KL 0.01 -> 0.03 (the kit 1.8 default). Everything else identical.
Run it with `--init submissions/r38_sprint_sn3/last.pt` (a FRESH optimizer: with `--resume` the LR resumes at
the 1e-5 floor and this probe is a no-op). Counterfactual arm: the same --init with configs/sprint/sn_chain.py.
"""
import numpy as np

CHALLENGE = "sprint"
PROGRAM = "programs/sprint-fast.json"
TRAINED_NODE = "run"
WARM_START = "alpha_walking"
WARM_MLP = "submissions/r38_sprint_sn3/policy.mlp.json"
INIT_STD = 0.1
LR = 1e-4
DESIRED_KL = 0.03
LR_FIXED = None

ENV = dict(start="spawn", fall="tilt45", end_on_finish=True, act_rand=False)
RACE_S = 30.0
REWARD_PARAMS = dict(w_metric=2.0, w_prog=3.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, w_head=0.5, w_smooth=0.1)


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
    }


TS_EVAL = dict(enabled=True, seeds="100-115", every_s=30.0, nice=10, select="best", final=True)