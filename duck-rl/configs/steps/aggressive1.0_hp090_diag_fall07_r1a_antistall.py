"""Ducky Steps (`steps`): R1a anti-stall fork of aggressive1.0_hp090_diag_fall07.

Single-variable experiment per the freeze rules (home/runs/steps_r4_d2yaw/pstack/p0_freeze_rules.md):
R1a = the fall07 reward + ONE isolated anti-stall term; every other line is verbatim fall07.

Anti-stall term (a per-second rate; the learner multiplies by DT):
    v̄x  = (x_t - x_{t-K}) / (K*DT),  K = 20, DT = 0.02   (mean along-lane speed over the last K ticks)
    L_s = [max(0, 1 - v̄x / v_min)]^2                     (stall loss; 0 once v̄x >= v_min)
    anti_stall = -anti_w * L_s                           (penalty; 0 during warmup and after the finish)
Dose anchor (GPT round1, line ~1106): a full 1 s stall costs anti_w = 2.0 > the max alive rate
G = progress*v_ref + lag + lateral + heading = 1.85 /s, so stalling is strictly worse than
advancing. v_min = 0.15 is the flat-region initial value (uniform; step-region calibration is
deferred to R2). The formal dose is re-audited by the P0 reward-replay stall-gain audit before
the P1 fork launches.

State: a module-level ring buffer (capacity K+1 per batch slot) tracks the last K+1 along-lane
positions. Push-first ring: write x_t at ptr; when a slot is full, the evicted oldest sample
(x_{t-K}) sits at (ptr+1) % C. Per-slot restart detection (t decreased) clears that slot's window
(finite warmup grace again); a batch-size change rebuilds the buffer. The term is 0 until the
K+1-sample window is full and at finish_now (approach terms are off after the finish; with
end_on_finish=True only the finishing step is affected).

TS_EVAL seeds = "200-215" per freeze rule §3.2 (disjoint from the 0-123 confirmation pool);
select-best, last.pt is never used.
"""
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
                     success_per_s=1.0, episode_s=20.0, action_rate=0.2,
                     anti_w=2.0, anti_vmin=0.15)   # R1a anti-stall dose (P0 replay stall-gain audit pending)

# --- R1a anti-stall ring buffer (module-level; the learner calls reward() once per tick on the full batch) ---
_A_K = 20          # window: mean speed over the last K control ticks (K*DT = 0.4 s)
_A_DT = 0.02       # control tick (lab/duck.py DT); the master config hardcodes the same constant
_A_C = _A_K + 1    # ring capacity: K+1 samples hold exactly the window x_{t-K}..x_t
_A = {"n": 0, "ptr": 0, "ring": None, "cnt": None, "prev_t": None}


def _abuf_rebuild(n):
    _A["n"] = n
    _A["ptr"] = 0
    _A["ring"] = np.zeros((n, _A_C), dtype=np.float64)
    _A["cnt"] = np.zeros(n, dtype=np.int64)
    _A["prev_t"] = np.full(n, -1.0)


def _abuf_push(x, t):
    """Push one tick of along-lane positions; return (vbar, full) per slot.

    Push-first ring: write x at ptr; a slot that was already full before the write has its evicted
    oldest sample (x_{t-K}) at (ptr+1) % C. Restart detection: a slot whose t decreased has reset,
    so clear its window (it warms up again over K+1 ticks). A batch-size change rebuilds everything.
    """
    n = len(x)
    if _A["ring"] is None or _A["n"] != n:
        _abuf_rebuild(n)
    ptr = _A["ptr"]
    ring, cnt, prev_t = _A["ring"], _A["cnt"], _A["prev_t"]
    reset = t < prev_t
    if reset.any():
        ring[reset] = 0.0
        cnt[reset] = 0
    ring[:, ptr] = x
    cnt += 1
    np.minimum(cnt, _A_C, out=cnt)
    prev_t[:] = t
    full = cnt == _A_C
    vbar = np.zeros(n)
    if full.any():
        oldest = ring[np.flatnonzero(full), (ptr + 1) % _A_C]
        vbar[full] = (x[full] - oldest) / (_A_K * _A_DT)
    _A["ptr"] = (ptr + 1) % _A_C
    return vbar, full


def reward(s, p):
    """Per-second rates over the state columns (duck_rl/env.py state_doc; torso_reach's: dist, finished, finish_now,
    finish_t)."""
    G = p["progress"] * p["v_ref"] + p["lag"] + p["lateral"] + p["heading"]   # the good-step rate (alive = 0)
    vx = (s["disp"][:, 0] - s["prev_disp"][:, 0]) / 0.02                       # along the lane, m/s
    x = s["disp"][:, 0]
    keep = np.exp(-(np.maximum(0.0, np.minimum(p["v_ref"] * s["t"], p["x_ref_max"]) - x) / p["lag_sigma"]) ** 2)
    hdg = (s["hdg"] + np.pi) % (2 * np.pi) - np.pi
    # R1a anti-stall: mean along-lane speed over the last K ticks (module-level ring buffer)
    vbar, full = _abuf_push(x, s["t"])
    anti = -p["anti_w"] * np.maximum(0.0, 1.0 - vbar / p["anti_vmin"]) ** 2
    anti[~full] = 0.0                          # warmup: window not yet K+1 samples
    anti[s["finish_now"] > 0] = 0.0            # finish line: approach terms off (end_on_finish=True)
    return {
        "progress": p["progress"] * np.clip(s["upright"], 0.0, 1.0) ** 2 * np.clip(vx, p["vx_min"], p["vx_max"]),
        "lag": p["lag"] * keep,
        "lateral": p["lateral"] * keep * np.exp(-(s["y"] / p["lat_sigma"]) ** 2),
        "heading": p["heading"] * keep * np.exp(-((hdg - p["hdg_target"]) / p["hdg_sigma"]) ** 2),  # FLIP: reward hdg ~= 56 deg
        "fall": -(p["fall_s"] * G / 0.02) * s["fell"],
        "finish": (p["success_b0_s"] + p["success_per_s"] * np.maximum(p["episode_s"] - s["t"], 0.0)) * G / 0.02
                  * s["finish_now"],
        "smooth": -p["action_rate"] * np.sum((s["action"] - s["prev_action"]) ** 2, axis=1),
        "anti_stall": anti,
    }


TS_EVAL = dict(enabled=True, seeds="200-215", every_s=50.0, nice=10, select="best", final=True)