#!/usr/bin/env python3
"""Pure-function tests for the r37 θ-curriculum chain (DESIGN-E1E2.md §8.1).

No training, no env, no concurrent runs — safe during E0 (§6.3 bans concurrent training/eval, not pure functions).

Run:  duck-rl/.venv/bin/python r37_wheel_theta/test_theta_chain.py
"""
import ast
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

RIR = Path(__file__).resolve().parents[1]
KIT = RIR / "duck-rl"
sys.path.insert(0, str(KIT))

from lab.spec import Move  # noqa: E402

LAM = 0.9913
K = 20
FAILS = []


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


theta = load("theta_chain", KIT / "configs/wheel/theta_chain.py")
base = load("wheel_baseline", KIT / "configs/wheel/baseline.py")


def check(name, cond, detail=""):
    if cond:
        print(f"  ok   {name}")
    else:
        FAILS.append(name)
        print(f"  FAIL {name}  {detail}")


def zeros_state(rim_angle_deg=30.0, n=1):
    return dict(rim_speed=np.zeros(n), rim_angle_deg=np.full(n, rim_angle_deg, dtype=np.float64),
                dmetric=np.zeros(n), finish_now=np.zeros(n), finished=np.zeros(n), t=np.zeros(n), fell=np.zeros(n),
                action=np.zeros((n, 14)), prev_action=np.zeros((n, 14)), y=np.zeros(n))


def random_state(n=4, seed=7):
    rng = np.random.default_rng(seed)
    return dict(rim_speed=rng.uniform(-0.2, 0.8, n), rim_angle_deg=rng.uniform(0.0, 40.0, n),
                dmetric=rng.uniform(0.0, 1.0, n), finish_now=rng.integers(0, 2, n).astype(float),
                finished=rng.integers(0, 2, n).astype(float), t=rng.uniform(0.0, 15.0, n),
                fell=rng.integers(0, 2, n).astype(float), action=rng.normal(size=(n, 14)),
                prev_action=rng.normal(size=(n, 14)), y=rng.uniform(-0.3, 0.3, n))


def weights(mod, frac):
    terms = {k: "bonus" for k in sorted(mod.reward(zeros_state(), mod.REWARD_PARAMS))}
    return Move.weights(SimpleNamespace(terms=terms, curriculum=getattr(mod, "CURRICULUM", [])), frac)


def close(a, b):
    return bool(np.all(np.isclose(a, b, rtol=1e-12, atol=1e-15)))


# --- 1. config constants -------------------------------------------------------------
print("1. config constants")
check("LAM == 0.9913", theta.LAM == LAM, theta.LAM)
check("CHAIN_STEPS == 75_000_000", theta.CHAIN_STEPS == 75_000_000, theta.CHAIN_STEPS)
check("25 curriculum stages (4 + 20 + washout)", len(theta.CURRICULUM) == 25, len(theta.CURRICULUM))
want_starts = [0.0, 0.2, 0.4, 0.6] + [(800 + 5 * i) / 1000 for i in range(K)] + [0.9]
got_starts = [s for s, _ in theta.CURRICULUM]
check("stage starts exact (integer ladder)", got_starts == want_starts,
      f"{[s for s in got_starts if s not in want_starts]}")

# --- 2. term structure ---------------------------------------------------------------
print("2. term structure")
tt = sorted(theta.reward(zeros_state(), theta.REWARD_PARAMS))
bt = sorted(base.reward(zeros_state(), base.REWARD_PARAMS))
check("baseline has 8 terms", len(bt) == 8, bt)
check("theta has 12 terms", len(tt) == 12, tt)
check("theta terms sorted order pinned", tt == sorted(["angle", "fall", "finish", "lateral", "metric", "rim", "smooth",
                                                      "time", "theta_26", "theta_275", "theta_29", "theta_305"]), tt)
check("REWARD_PARAMS identical to baseline", theta.REWARD_PARAMS == base.REWARD_PARAMS)

# --- 3. weights(frac) boundaries -----------------------------------------------------
print("3. weights(frac) boundaries")
TH = ("theta_26", "theta_275", "theta_29", "theta_305")


def expect(w26=0.0, w275=0.0, w29=0.0, w305=0.0):
    return dict(zip(TH, (w26, w275, w29, w305)))


cases = [
    (0.0, expect(w26=LAM)),
    (0.1999, expect(w26=LAM)),
    (0.2, expect(w275=LAM)),
    (0.3999, expect(w275=LAM)),
    (0.4, expect(w29=LAM)),
    (0.45, expect(w29=LAM)),          # mid-stage-c: previous targets zeroed, next not yet on
    (0.6, expect(w305=LAM)),
    (0.7999, expect(w305=LAM)),
    ((800 + 5 * 0) / 1000, expect(w305=LAM * (1.0 - 0 / K))),
    ((800 + 5 * 1) / 1000, expect(w305=LAM * (1.0 - 1 / K))),
    ((800 + 5 * 10) / 1000, expect(w305=LAM * (1.0 - 10 / K))),
    ((800 + 5 * 19) / 1000, expect(w305=LAM * (1.0 - 19 / K))),
    (0.899, expect(w305=LAM * (1.0 - 19 / K))),
    (0.9, expect()),                  # washout
    (1.0, expect()),
]
for frac, want in cases:
    w = weights(theta, frac)
    got = {k: w[k] for k in TH}
    check(f"weights({frac!r})", got == want, f"got {got} want {want}")
    base_ok = all(w[k] == 1.0 for k in bt)
    check(f"weights({frac!r}) base terms all 1.0", base_ok)

# --- 4. reward analytic values --------------------------------------------------------
print("4. reward analytic values (theta_305)")
ang = [32.0, 30.5, 29.0, 27.5, 25.5, 24.9]
raw305 = [0.0, 0.0, -0.09, -0.36, -1.0, -1.0]   # ((30.5-θ)₊/5)², capped at 1
eff305 = [LAM * v for v in raw305]              # λ = stage-d weight on theta_305
for a, raw, eff in zip(ang, raw305, eff305):
    r = theta.reward(zeros_state(rim_angle_deg=a), theta.REWARD_PARAMS)["theta_305"]
    check(f"θ={a}: raw == {raw}", close(r, raw), r)
    check(f"θ={a}: eff(λ·raw) == {eff:.6f}", close(LAM * r, eff), LAM * r)
# cross-target values at θ=25.5 and θ=27.5
r = theta.reward(zeros_state(rim_angle_deg=25.5), theta.REWARD_PARAMS)
check("θ=25.5: theta_26 == -0.01", close(r["theta_26"], -0.01), r["theta_26"])
check("θ=25.5: theta_275 == -0.16", close(r["theta_275"], -0.16), r["theta_275"])
check("θ=25.5: theta_29 == -0.49", close(r["theta_29"], -0.49), r["theta_29"])
r = theta.reward(zeros_state(rim_angle_deg=27.5), theta.REWARD_PARAMS)
check("θ=27.5: theta_29 == -0.09", close(r["theta_29"], -0.09), r["theta_29"])
check("θ=27.5: theta_26 == 0", close(r["theta_26"], 0.0), r["theta_26"])
# saturation: below 20° every target is capped at -1
r = theta.reward(zeros_state(rim_angle_deg=19.0), theta.REWARD_PARAMS)
check("θ=19: all four capped at -1", all(close(r[k], -1.0) for k in TH), {k: r[k] for k in TH})

# --- 5. leak assertions (corrected: DESIGN §8.1.4 typo — theta_29 is λ at 0.45) ------
print("5. curriculum leak assertions")
w = weights(theta, 0.45)
check("weights(0.45): theta_26 == 0", w["theta_26"] == 0.0, w["theta_26"])
check("weights(0.45): theta_275 == 0", w["theta_275"] == 0.0, w["theta_275"])
check("weights(0.45): theta_305 == 0", w["theta_305"] == 0.0, w["theta_305"])
check("weights(0.45): theta_29 == λ", w["theta_29"] == LAM, w["theta_29"])
w = weights(theta, 0.85)  # ladder i=10
check("weights(0.85): only theta_305 == 0.5λ", w["theta_305"] == LAM * (1.0 - 10 / K) and
      all(w[k] == 0.0 for k in ("theta_26", "theta_275", "theta_29")), {k: w[k] for k in TH})
w = weights(theta, 0.95)  # washout
check("weights(0.95): all θ == 0 (washout)", all(w[k] == 0.0 for k in TH), {k: w[k] for k in TH})

# --- 6. baseline terms verbatim --------------------------------------------------------
print("6. baseline terms verbatim vs baseline.py")
s = random_state()
rt, rb = theta.reward(s, theta.REWARD_PARAMS), base.reward(s, base.REWARD_PARAMS)
check("8 baseline terms bit-identical", all(np.array_equal(rt[k], rb[k]) for k in rb))

# --- 7. default path unchanged (baseline config -> train.py getattr defaults) ----------
print("7. default path unchanged")
check("baseline has no CURRICULUM", not hasattr(base, "CURRICULUM"))
check("baseline has no CHAIN_STEPS", not hasattr(base, "CHAIN_STEPS"))
curriculum = getattr(base, "CURRICULUM", [])
steps = getattr(base, "CHAIN_STEPS", None)
check("curriculum default == []", curriculum == [])
check("steps default is None", steps is None)
check("final_curriculum = not [] == True", (not curriculum) is True)
check("ckpt_from_start = bool([]) == False", bool(curriculum) is False)
check("baseline weights constant 1.0 at any frac",
      all(weights(base, f)[k] == 1.0 for f in (0.0, 0.5, 1.0) for k in bt))

# --- 8. patch integrity (static: AST + source) -----------------------------------------
print("8. patch integrity (learn.py / train.py)")
learn_src = (KIT / "lab/learn.py").read_text()
train_src = (KIT / "train.py").read_text()
tree = ast.parse(learn_src)
fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "train")
args = fn.args.args
defaults = fn.args.defaults
sig = {a.arg: d for a, d in zip(args[len(args) - len(defaults):], defaults)}
check("train() has ckpt_from_start param", "ckpt_from_start" in sig, list(sig))
check("ckpt_from_start default False", isinstance(sig.get("ckpt_from_start"), ast.Constant)
      and sig["ckpt_from_start"].value is False)
check("learn.py gate patched", "if ckpt_from_start or (final_from is not None and trained >= final_from):" in learn_src)
check("learn.py ckpt_from_start is LAST param (PATCH-01/D'-05)", args[-1].arg == "ckpt_from_start", args[-1].arg)
check('train.py curriculum wired', 'curriculum=getattr(cfg_mod, "CURRICULUM", []),' in train_src)
check("train.py final_curriculum wired", "final_curriculum=not move.curriculum," in train_src)
check("train.py steps/ckpt_from_start wired",
      'steps=getattr(cfg_mod, "CHAIN_STEPS", None), ckpt_from_start=bool(move.curriculum),' in train_src)

# --- summary ---------------------------------------------------------------------------
print()
if FAILS:
    print(f"{len(FAILS)} FAILED: {FAILS}")
    sys.exit(1)
print("ALL PASS")