#!/usr/bin/env python3
"""Freeze the R8 dg12 RUN decision into the real KB — CPU-learner re-freeze.

ERRATUM (2026-12-14): the original freeze_decision_r8.py bound `"learner": "mlx"`
(built 2026-12-13). On this host MLX contends with oMLX.app for Metal and crashes;
the stable learner is `cpu` (r65 used cpu). This is a NEW freeze script (append-only,
the frozen mlx decision is not edited); its invocation facts were regenerated from
`scripts/rl/train_gate.py invocation ... --learner cpu` and differ from the mlx one
only in `"learner": "cpu"`. Launch must use `--learner cpu` to match.

Arm: w_smooth 0.05 -> 0.0, the last point of the smooth-brake dose-response ladder
(prereg experiments/sprint-r8-dg12-2026-12-14/prereg.md, frozen before any launch).

GOV-1: running this script DENIES unless the owner has landed the r8-dg12 entry in
~/.local/state/duckbench-rir/graph-decisions/plan-budgets.json. The agent never writes
that budget table; a deny here is the expected pre-owner state, not a bug.

The invocation facts below were produced by the read-only builder
`scripts/rl/train_gate.py invocation ...` on 2026-12-13T22:0xZ (seed 1208, 30 min,
TS 100-115/best, mlx). Runtime self-checks re-hash the three bound files so a drifted
config/program/warm cannot freeze under stale digests.
"""
import hashlib
import sys
from pathlib import Path

ROOT = Path("/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch")
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import decide  # noqa: E402

CFG = ROOT / "duck-rl/configs/sprint/dg12_smooth_zero.py"
PROGRAM = ROOT / "duck-rl/programs/sprint-fast.json"
WARM = ROOT / "duck-rl/submissions/r48_sprint_hinge_long/policy.mlp.json"

CONFIG_SHA = "a590be1b1b1e13d6694a34f6730ba1705d3bbbebbb4f68e7abf8aadc8d45ddf3"
CONFIG_EFFECTIVE_SHA = "1e650988437b43e735c1c80700f6c9a9825a1f198692704a4dced8b10b3954eb"
PROGRAM_SHA = "a929616a28c7abb50c4f18bc0a57242b4a93bed9febb8a7d2f53bfa449e7e7e4"
WARM_SHA = "22b448ec4b20b642fb0767ed3446a8ec6c0126608f4669fdc0f8bc532985412b"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# anti-drift: the baked digests must still describe the bytes on disk
assert sha(CFG) == CONFIG_SHA, f"config drifted: {sha(CFG)} != {CONFIG_SHA}"
assert sha(PROGRAM) == PROGRAM_SHA, f"program drifted: {sha(PROGRAM)} != {PROGRAM_SHA}"
assert sha(WARM) == WARM_SHA, f"warm policy drifted: {sha(WARM)} != {WARM_SHA}"

SEL = "OBS:sprint:r7-donor-dg11r-exploit-explore"  # the dg11r screen: baseline 2.236 s on 8-39
BASELINE = 2.236  # panels_record.json .arms.dg11r.result (3-dp record; OBS data.value absent)
CONTROL_PHRASE = ("dg11r single-`run` node (policy dd1af460e71a0f87, program 2693698d880ea272), "
                  "same r48 warm-start lineage, w_smooth=0.05")
CHANGE = {"w_smooth": [0.05, 0.0]}

proposal = {
    "task_id": "TASK:duckbench:sprint:v6",
    "purpose": "TRAIN",
    "decision": "RUN",
    "evidence_refs": [SEL],
    "invocation": {
        "command": "train",
        "plan_id": "r8-dg12",
        "hypothesis_id": "HYP:sprint:smooth-brake-zero",
        "effective": {
            "version": 1, "command": "train",
            "config_sha256": CONFIG_SHA,
            "config_effective_sha256": CONFIG_EFFECTIVE_SHA,
            "program_sha256": PROGRAM_SHA,
            "plan_id": "r8-dg12", "hypothesis_id": "HYP:sprint:smooth-brake-zero",
            "challenge": "sprint", "eval_challenge": "sprint", "overrides": {},
            "init_kind": "none", "init_sha256": None, "init_opt_sha256": None,
            "warm_ref": "submissions/r48_sprint_hinge_long/policy.mlp.json",
            "warm_sha256": WARM_SHA,
            "seed": 1208, "ts_select": "best", "ts_seeds": "100-115",
            "learner": "cpu", "device": "M1 Max MacBook Pro", "minutes": 30.0,
            "prior_best_sha256": None, "kit_version": "1.31.2",
        },
    },
    "statement": ("train the dg12 arm (w_smooth=0.0) for 30 min from the r48 warm policy; "
                  "single change: w_smooth 0.05 -> 0.0"),
    "hypothesis": ("removing the smooth brake entirely lets the policy hold more speed to the line "
                   "than the 0.05 dose, continuing the measured 0.2->0.1->0.05 dose-response ladder"),
    "expected_observation": ("dg12 beats the dg11r control (2.236 s) by >= 10 ms on the CLI headline "
                             "with a per-seed paired median < 0 on band 8-39 (EXPLOIT), or a segment "
                             "median <= -15 ms with no total-time regression and 32/32 finishes (EXPLORE)"),
    "disconfirming_condition": ("full dose (30 min, zero DNF) yields neither EXPLOIT nor EXPLORE => HOLD; "
                                "any DNF => HOLD outright; CI crossing zero => NO EVIDENCE, not refuted"),
    "alternatives": ["hold the dg11r arm and spend no budget", "switch face: reward-surface redesign or A2R assembly confirmation (>= 20 ms gate)"],
    "stop_condition": "stop after 30 minutes or at the first clean evaluation",
    "budget": {"minutes": 30},
    "risk_checks": [
        "w_smooth=0.0 removes the stability term: falls_per_1k must be reported, never hidden",
        "baseline is the dg11r single-node screen (2.236 s); never mix with the two-instance panel_control_r48r48_8-39.json pool (prereg §3)",
        "confirm band 2002-2385 stays SEALED; measurement band is 8-39 only",
        "mechanism readout required when EXPLOIT: trunk-attitude dominant frequency 3.17 Hz -> >= 3.30 Hz with steps-to-line unchanged",
    ],
    "owner": "guohongbin",
    "control": CONTROL_PHRASE,
    "scope": "TASK:duckbench:sprint:v6",
    "evidence_dispositions": [
        {"id": SEL,
         "impact": ("establishes the rung this arm continues (dg11r at 0.05 scored 2.236 s, "
                    "EXPLOIT+EXPLORE vs r48solo 2.270) and fixes the baseline the trained arm is "
                    "measured against"),
         "disposition": "ACCEPTED"},
    ],
    "round_plan": {
        "hypothesis": ("zeroing the smooth brake continues the dose-response ladder: more speed held "
                       "to the line than the 0.05 dose, at an acceptable fall cost"),
        "control": CONTROL_PHRASE,
        "expected_observation": ("dg12 beats the dg11r control (2.236 s) by >= 10 ms on the CLI headline "
                                 "with paired median < 0, or a segment median <= -15 ms with no total-time "
                                 "regression and 32/32 finishes, on band 8-39"),
        "disconfirming_condition": ("full dose (30 min, zero DNF) yields neither EXPLOIT nor EXPLORE => HOLD; "
                                    "any DNF => HOLD; CI crossing zero => NO EVIDENCE"),
        "stop_condition": "stop after 30 minutes or at the first clean evaluation",
        "baseline_ref": SEL,
        "baseline": BASELINE,
        "metric": "best_k_s",
        "direction": "lower",
        "min_gain": 0.010,
        "best_k": 16,
        "dnf_s": 30.0,
        "confirm_seeds": list(range(8, 40)),
        "change": CHANGE,
    },
}

dec = decide.freeze(ROOT, proposal)
print(f"FROZE {dec}")
auth = decide.verify(ROOT, dec, proposal["invocation"])
print(f"VERIFY authorized={auth['authorized']} budget={auth.get('budget')} "
      f"plan_budget_minutes={auth.get('budget', {}).get('plan_budget_minutes')}")