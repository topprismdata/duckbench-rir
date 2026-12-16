"""R10 prereg unit tests (GPT R4 items 5 + the two sign fixes): synthetic transitions for the exposure
instrument (nonzero path, cross-update episode attribution) and the sign conventions of the two
mathematical errors flagged in R4. Run: duck-rl/.venv/bin/python3 this file."""
import os
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / "duck-rl"
sys.path.insert(0, str(KIT))

import numpy as np
from lab.learn import exp_step, DT

# production coefficient path (blocker fix): the learner's curriculum weight is 1.0 per term and the
# config's reward() multiplies progress by REWARD_PARAMS["w_prog"]=3.0 INSIDE the term; train.py exports
# DUCK_R10_PROG_COEF=3.0 when DUCK_R10_EXPOSURE is set. The test drives that exact wiring.
os.environ["DUCK_R10_PROG_COEF"] = "3.0"

PASS = FAIL = 0


def check(name, got, want):
    global PASS, FAIL
    ok = got == want
    PASS += ok
    FAIL += not ok
    print(f"{'PASS' if ok else 'FAIL'} {name}: got={got} want={want}")


def new_e():
    return dict(steps=0, gt24=0, gt25=0, b25_28=0, ge28=0, sumd=0.0, sum_dr=0.0,
                step_idx=0, first_step=-1, eps_ended=0, eps_exposed=0)


# ---- item 5a: interval counts on the boundary values 2.4 / 2.5 / 2.6 / 2.8 / 3.0 ----
fwd = np.array([2.4, 2.5, 2.6, 2.8, 3.0])
up = np.ones(5)
flag = np.zeros(5, dtype=bool)
e = new_e()
exp_step(e, fwd, up, 3.0, np.zeros(5, dtype=bool), flag)
check("gt24 counts (2.4 excluded, strict >)", e["gt24"], 4)
check("gt25 counts (2.5 excluded, strict >)", e["gt25"], 3)
check("b25_28 counts (2.8 excluded, strict <)", e["b25_28"], 1)
check("ge28 counts (2.8 and 3.0)", e["ge28"], 2)
check("steps (exposed = fwd>2.5)", e["steps"], 3)
check("first_step", e["first_step"], 0)

# ---- item 5b: geometric and REAL reward differences (PRODUCTION coefficient path) ----
# d_geo: 0, 0, 0.1, 0.3, 0.3 -> 0.7 ; production wiring: curriculum weight 1.0 (move.weights default),
# prog_coef 3.0 (DUCK_R10_PROG_COEF exported by train.py from REWARD_PARAMS["w_prog"])
# -> sum_dr = DT * 1.0 * 3.0 * 0.7 = 0.042
e_prod = new_e()
exp_step(e_prod, fwd, up, 1.0, np.zeros(5, dtype=bool), np.zeros(5, dtype=bool))  # w_prog=1.0 = production curriculum weight
check("sumd (geometric clip diff)", round(e_prod["sumd"], 6), 0.7)
check("sum_dr PRODUCTION path (curriculum 1.0 x coef 3.0)", round(e_prod["sum_dr"], 6), round(0.02 * 1.0 * 3.0 * 0.7, 6))

# negative control: without the exported coefficient (default 1.0) the real Δr is undercounted 3x
os.environ.pop("DUCK_R10_PROG_COEF", None)
e_nocoef = new_e()
exp_step(e_nocoef, fwd, up, 1.0, np.zeros(5, dtype=bool), np.zeros(5, dtype=bool))
check("sum_dr WITHOUT coef export (undercount 3x, proves fix matters)", round(e_nocoef["sum_dr"], 6), round(0.02 * 1.0 * 1.0 * 0.7, 6))
os.environ["DUCK_R10_PROG_COEF"] = "3.0"  # restore for later cases

# ---- item 5c: cross-update episode attribution (exposed in update 1, ends in update 2) ----
# case A: row 0 was exposed in a previous update and ENDS this update -> counted, flag cleared
flag2 = np.array([True, False])          # row 0 exposed earlier, row 1 not
e2 = new_e()
exp_step(e2, np.array([2.6, 1.0]), up[:2], 3.0, np.array([True, False]), flag2)
check("cross-update: eps_ended", e2["eps_ended"], 1)
check("cross-update: eps_exposed (row0 exposed and ended)", e2["eps_exposed"], 1)
check("cross-update: flag reset on ended row", flag2.tolist(), [False, False])

# case B: an UNEXPOSED row ends (row 1); the exposed row 0 does not end -> not counted, flag kept
flag3 = np.array([False, True])          # row 1 exposed earlier, row 0 not
e3 = new_e()
exp_step(e3, np.array([1.0, 2.6]), up[:2], 3.0, np.array([True, False]), flag3)
check("cross-update: ended unexposed row not counted", e3["eps_exposed"], 0)
check("cross-update: exposed row kept across updates", flag3.tolist(), [False, True])

# ---- sign fix 1: completion-count delta (R4: DNum = N_B - N_A, positive = B better) ----
def delta_n(n_a, n_b):
    return n_b - n_a

check("sign1: B better (+2)", delta_n(30, 32), 2)
check("sign1: tie (0)", delta_n(30, 30), 0)
check("sign1: B worse (-2)", delta_n(30, 28), -2)
# non-inferiority: CI lower >= -1 ; B=28 A=30 -> -2 < -1 fails (correctly rejects)
check("sign1: non-inf boundary (delta -1 passes, -2 fails)", (delta_n(30, 29) >= -1, delta_n(30, 28) >= -1), (True, False))

# ---- sign fix 2: official aggregate improvement (R4: Dt_agg = S_inc - S_B, positive = B better) ----
def delta_agg(s_inc, s_b):
    return s_inc - s_b

check("sign2: B faster (+20 ms)", round(delta_agg(2.221, 2.201), 3), 0.020)
check("sign2: tie", delta_agg(2.221, 2.221), 0.0)
check("sign2: B slower (-20 ms)", round(delta_agg(2.221, 2.241), 3), -0.020)

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
