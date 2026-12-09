"""DR-A: full-budget schedule simulation of the r37 theta-chain (GPT E1/E2 verdict 2026-12-08, Q4/DR-A).

Walks the REAL lab.spec.Move.weights()/stage() over the whole 75M env-step budget at the kit's 8192
steps/iteration (duck_rl/device.py BATCH_ENVS=128 x ROLLOUT_STEPS=64 default), replicating learn.py's
loop ordering (frac = total/steps checked at the top of the iteration; weights applied to that
iteration; total += 8192 after) WITHOUT running PPO. Asserts:

  1. self-stop: stopped_by="steps", total = 9156 x 8192 = 75,005,952, overshoot 5,952 <= 8192;
  2. every curriculum boundary (0.2/0.4/0.6/0.8N, the 20 lambda steps 0.800..0.895, washout 0.9N)
     is hit exactly once, within one iteration (8192 steps) of its exact fraction;
  3. weights at every iteration equal the cumulative stage update of cfg.CURRICULUM (exact floats);
  4. lambda endpoints: theta_305 = LAM at 0.8N; all theta weights 0 from 0.9N to the end;
  5. checkpoint cadence: launch 250k -> 300 ckpts, last = 75,005,952 (= total, so the kit's extra
     final-checkpoint block is skipped); DR-B preview 16384/200k -> 12 periodic + 1 final.

Run:  cd r37_wheel_theta && ../duck-rl/.venv/bin/python dr_a_schedule_sim.py
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
KIT = HERE.parent / "duck-rl"
sys.path.insert(0, str(KIT))
from lab.spec import Move  # the real weights()/stage() under test

CFG_PATH = KIT / "configs/wheel/theta_chain.py"
_spec = importlib.util.spec_from_file_location("theta_chain_cfg", CFG_PATH)
cfg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cfg)

N = cfg.CHAIN_STEPS
STEP = 128 * 64  # 8192 env steps / iteration
LAM = cfg.LAM
assert N == 75_000_000 and STEP == 8192 and LAM == 0.9913

# term keys exactly as train.py builds them (terms={n: "bonus" for n in names})
_s0 = dict(rim_speed=np.array([0.3]), rim_angle_deg=np.array([28.0]), dmetric=np.array([0.5]),
           finish_now=np.array([0.0]), finished=np.array([0.0]), t=np.array([5.0]),
           fell=np.array([0.0]), action=np.zeros((1, 13)), prev_action=np.zeros((1, 13)),
           y=np.array([0.0]))
names = list(cfg.reward(_s0, cfg.REWARD_PARAMS).keys())
assert names == ["rim", "angle", "metric", "finish", "time", "fall", "smooth", "lateral",
                 "theta_26", "theta_275", "theta_29", "theta_305"], names
theta_keys = [k for k in names if k.startswith("theta_")]

move = Move(path=CFG_PATH, slug="wheel-dr-a", warm_start=cfg.WARM_START,
            lo=np.zeros(13), hi=np.zeros(13), eval_cmd=np.zeros(13), episode_s=15.0,
            terminations={}, terms={n: "bonus" for n in names},
            curriculum=cfg.CURRICULUM, reward_terms=None)

CUR = cfg.CURRICULUM
STARTS = sorted(s for s, _ in CUR)


def expected_theta(frac):
    """Cumulative stage update, exactly the semantics of Move.weights (independent re-derivation)."""
    w = {k: 0.0 for k in theta_keys}
    for start, stage in CUR:
        if frac >= start:
            w.update({k: stage[k] for k in theta_keys})
    return w


def simulate(ckpt_every, budget_steps=None):
    """learn.py's loop, schedule-only: frac checked at the top, weights applied, total += STEP."""
    budget = budget_steps or N
    total, it, next_ckpt, stopped_by = 0, 0, ckpt_every, None
    ckpts, recs = [], []
    while True:
        frac = total / budget
        if frac >= 1.0:
            stopped_by = "steps"
            break
        w = move.weights(frac)
        recs.append(dict(it=it, total=total, frac=frac, stage=move.stage(frac),
                         theta={k: w[k] for k in theta_keys},
                         base_ones=all(w[k] == 1.0 for k in names if k not in theta_keys)))
        total += STEP
        if total >= next_ckpt:  # ckpt_from_start=True (train.py:2466): every boundary from the start
            ckpts.append(total)
            next_ckpt = (total // ckpt_every + 1) * ckpt_every
        it += 1
    return dict(iters=it, total=total, stopped_by=stopped_by, ckpts=ckpts, recs=recs)


fails = []


def check(cond, msg):
    print(("PASS  " if cond else "FAIL  ") + msg)
    if not cond:
        fails.append(msg)


# ---- 1. full-budget walk at the launch cadence ---------------------------------------------
r = simulate(250_000)
check(r["stopped_by"] == "steps", f"self-stop reason = steps (got {r['stopped_by']!r})")
check(r["iters"] == 9156, f"iterations = 9156 (got {r['iters']})")
check(r["total"] == 75_005_952, f"total steps = 9156 x 8192 = 75,005,952 (got {r['total']:,})")
check(0 <= r["total"] - N <= 8192, f"overshoot past N = {r['total'] - N:,} <= 8192")

# ---- 2. boundary hits: each curriculum start hit exactly once, within one iteration ---------
recs = r["recs"]
for b in STARTS:
    hits = [rc for rc in recs if rc["frac"] >= b]
    first = hits[0]
    prev_stage = sum(1 for s in STARTS if s < b)
    check(first["stage"] >= prev_stage + 1, f"boundary {b:.3f} (={b * N:,.0f} steps): first hit at "
          f"iter {first['it']} / {first['total']:,} steps (frac {first['frac']:.6f})")
    check(0 <= first["total"] - b * N < STEP,
          f"boundary {b:.3f}: overshoot {first['total'] - b * N:,} < 8192")
    # stage count is exactly the number of starts <= frac, for every iteration
    check(all(rc["stage"] == sum(1 for s in STARTS if rc["frac"] >= s) for rc in hits),
          f"boundary {b:.3f}: stage() = #starts <= frac on every iteration after the hit")

# ---- 3. weights exact at every iteration -----------------------------------------------------
check(all(rc["theta"] == expected_theta(rc["frac"]) for rc in recs),
      "theta weights == cumulative stage update of CURRICULUM at all 9156 iterations (exact floats)")
check(all(rc["base_ones"] for rc in recs), "the 8 base terms stay 1.0 everywhere (theta rides on CURRICULUM only)")

# ---- 4. lambda endpoints and washout ----------------------------------------------------------
rec_08 = next(rc for rc in recs if rc["frac"] >= 0.8)
check(rec_08["theta"]["theta_305"] == LAM, f"theta_305 = LAM = {LAM} at the first 0.8N iteration")
check(rec_08["theta"]["theta_26"] == 0.0 and rec_08["theta"]["theta_275"] == 0.0
      and rec_08["theta"]["theta_29"] == 0.0, "theta_26/275/29 = 0 at 0.8N (no leak)")
for i in range(20):
    b = (800 + 5 * i) / 1000
    rc = next(rc for rc in recs if rc["frac"] >= b)
    check(rc["theta"]["theta_305"] == LAM * (1.0 - i / 20),
          f"lambda step {i:2d} (start {b:.3f}): theta_305 = LAM x {1.0 - i / 20:.2f} = "
          f"{LAM * (1.0 - i / 20):.6f} exact")
rec_09 = next(rc for rc in recs if rc["frac"] >= 0.9)
check(all(v == 0.0 for v in rec_09["theta"].values()),
      f"washout: all theta weights 0 from the first 0.9N iteration (iter {rec_09['it']} / "
      f"{rec_09['total']:,} steps)")
check(all(all(v == 0.0 for v in rc["theta"].values()) for rc in recs if rc["frac"] >= 0.9),
      "washout holds for every iteration to the end (raw reward bit for bit)")

# ---- 5. checkpoint cadence ---------------------------------------------------------------------
ck = r["ckpts"]
check(len(ck) == 300, f"launch cadence 250k: 300 checkpoints (got {len(ck)})")
bands_ok = all((ck[k] // 250_000) == (k + 1) for k in range(len(ck)))
check(bands_ok, "every checkpoint lands in its own 250k band (boundary k x 250k hit once)")
check(ck[-1] == r["total"], f"last periodic ckpt = {ck[-1]:,} = total (kit's extra final-ckpt block skipped)")
check(all(0 <= c - (c // 250_000) * 250_000 < STEP for c in ck), "each ckpt overshoots its band by < 8192")

rb = simulate(16_384, budget_steps=200_000)  # DR-B preview
check(rb["iters"] == 25 and rb["total"] == 204_800 and rb["stopped_by"] == "steps",
      f"DR-B preview 200k: 25 iters / 204,800 steps / stopped_by=steps "
      f"(got {rb['iters']} / {rb['total']:,} / {rb['stopped_by']!r})")
check(rb["ckpts"] == [16_384 * k for k in range(1, 13)],
      f"DR-B preview: 12 periodic ckpts @16384..196608 (got {rb['ckpts']})")
check(max(rb["ckpts"]) < rb["total"],
      "DR-B preview: last periodic ckpt < total -> the kit writes the final ckpt/export at 204,800")

print()
if fails:
    print(f"DR-A FAIL: {len(fails)} assertion(s)")
    sys.exit(1)
print("DR-A PASS: schedule simulation over the full 75M budget (no PPO) — all assertions green")