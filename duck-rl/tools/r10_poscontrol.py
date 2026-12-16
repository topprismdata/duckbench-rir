#!/usr/bin/env python
"""R10 instrument POSITIVE CONTROL (turns_ago=55 concern): roll the INCUMBENT fast policy (known to cruise
>2.5 m/s: 39.6% of its cruise samples per r9 prereg §1.2) through the R10 config's training episodes in the
real Python env, and verify the exposure instrument fires on real states (gt25/b25_28/ge28/sum_dr > 0).

This closes the ambiguity "instrument emits zeros" vs "instrument works": the synthetic unit test covers
the counting logic, this covers the real env-state -> fwd path. Not training, not a permit consumer;
budget-recorded as a probe like probe.py.

    DUCK_R10_EXPOSURE=1 DUCK_R10_PROG_COEF=3.0 python3 tools/r10_poscontrol.py
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

os.environ.setdefault("DUCK_R10_EXPOSURE", "1")
os.environ.setdefault("DUCK_R10_PROG_COEF", "3.0")  # R10 config's REWARD_PARAMS["w_prog"]

T0 = time.time()
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import duck_rl  # noqa: E402
from duck_rl import budget  # noqa: E402

budget.begin("probe", T0)

import numpy as np  # noqa: E402
from duck_rl.env import make_env, make_unpack  # noqa: E402
from duck_rl.simd_mlp import SimdMlp  # noqa: E402
from train import compile_program, config_challenge, env_config, load_config, resolve  # noqa: E402
from lab.learn import exp_step, DT  # noqa: E402

CFG = HERE / "configs" / "sprint" / "r10_clip25f.py"
POL = HERE / "submissions" / "r7_dg11r_finish" / "base-0.mlp.json"  # incumbent drive (mv_1eb43cdeffba)
N = 32

cfg_path = CFG.resolve()
C = load_config(cfg_path)
challenge = config_challenge(C, cfg_path)
compiled = compile_program(challenge, resolve(C.PROGRAM), duck_rl.HOME / "tmp" / "r10-pos-compiled.json")
cfg = env_config(C, challenge, compiled)
unpack = make_unpack(cfg["info"])
pol = SimdMlp(POL)

e = dict(steps=0, gt24=0, gt25=0, b25_28=0, ge28=0, sumd=0.0, sum_dr=0.0,
         step_idx=0, first_step=-1, eps_ended=0, eps_exposed=0)
flag = np.zeros(1, dtype=bool)  # single-row env: one episode at a time
fwd_all = []
up_all = []

with budget.charged("probe", "r10_poscontrol", start=T0):
    env = make_env(cfg, 7)
    for i in range(N):
        obs, _ = env.reset()
        S = []
        while True:
            act = np.asarray(pol(obs.astype(np.float32)), np.float32).reshape(14)
            obs, _, st, term, to = env.step(act)
            S.append(st)
            if term or to:
                break
        D = unpack(np.stack(S))
        fwd = np.diff(D["disp"][:, 0]) / DT  # real env-state -> fwd path (the one learn.py's step uses)
        fwd_all.append(fwd)
        up = np.asarray(D["up32"])[1:]  # align with diff length; REAL up32 values
        up_all.append(up)
        # drive exp_step per step (production shapes: one env row, one step at a time; curriculum weight 1.0)
        for j in range(len(fwd)):
            exp_step(e, fwd[j:j + 1], up[j:j + 1], 1.0, np.zeros(1, dtype=bool), flag)
        flag[:] = False

fwd_cat = np.concatenate(fwd_all)
# cross-check: direct computation on the real fwd series must match exp_step's accumulation.
# sumd tolerance 1e-4: exp_step sums per-step (naive sequential) while np.sum uses pairwise summation;
# over ~3.6k terms the order difference is ~2e-6 absolute on a ~53 sum — not an exp_step bug (the 4-episode
# run matched to 0.0 exactly, and gt25/sum_dr are exact). sum_dr is the GATE field, checked tightly.
direct_gt25 = int((fwd_cat > 2.5).sum())
direct_sumd = float((np.clip(fwd_cat, -0.5, 2.8) - np.clip(fwd_cat, -0.5, 2.5)).sum())
up_cat = np.concatenate(up_all)  # REAL up32 values (same ones exp_step consumed)
direct_sumdr = float((DT * 1.0 * 3.0 * up_cat * (np.clip(fwd_cat, -0.5, 2.8) - np.clip(fwd_cat, -0.5, 2.5))).sum())
print({
    "policy": str(POL), "n_episodes": N, "n_steps": len(fwd_cat),
    "fwd_mean": round(float(np.mean(fwd_cat)), 4), "fwd_max": round(float(np.max(fwd_cat)), 4),
    "gt25_count": e["gt25"], "b25_28_count": e["b25_28"], "ge28_count": e["ge28"],
    "frac_gt25": round(e["gt25"] / len(fwd_cat), 4),
    "sum_dr": round(e["sum_dr"], 5), "E_B": round(e["sum_dr"] / len(fwd_cat), 7),
    "crosscheck_direct_gt25": direct_gt25, "gt25_match": e["gt25"] == direct_gt25,
    "crosscheck_sumd": round(direct_sumd, 4), "sumd_match_1e-4": abs(e["sumd"] - direct_sumd) < 1e-4,
    "crosscheck_sumdr": round(direct_sumdr, 5), "sumdr_match": abs(e["sum_dr"] - direct_sumdr) < 1e-4,
    "POSITIVE_CONTROL": "PASS" if (e["gt25"] > 0 and e["gt25"] == direct_gt25 and abs(e["sum_dr"] - direct_sumdr) < 1e-4) else "FAIL",
})
sys.exit(0 if e["gt25"] > 0 else 1)
