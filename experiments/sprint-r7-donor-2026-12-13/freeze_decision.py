#!/usr/bin/env python3
"""Freeze the R7 dg11r RUN decision into the real KB (Task 5).

Runs the exact proposal shape proven on the /tmp fixture. Prints the DEC id.
Idempotent in effect: a re-run recomputes the same fingerprint -> same DEC id.
"""
import sys
from pathlib import Path

ROOT = Path("/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch")
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import decide  # noqa: E402

OBS = "OBS:sprint:r7-donor-dg11r-exploit-explore"

proposal = {
    "task_id": "TASK:duckbench:sprint:v6",
    "purpose": "TRAIN",
    "decision": "RUN",
    "evidence_refs": [OBS],
    "invocation": {
        "command": "train",
        "plan_id": "r7-donor",
        "hypothesis_id": "HYP:sprint:finish-phase-speed-hold",
        "effective": {
            "version": 1, "command": "train",
            "config_sha256": "872874c2a27203434eaceec676308f2387d6bde69cd8dbc70079ef816466bb76",
            "config_effective_sha256": "103242f94e2d1fd30d8f5d4128db7a8f699c0f5f6a31659a71fe51a54d3f02e7",
            "program_sha256": "61543689a3d3a168321119085ab639f51fbd25053df1fc416cd34e057c03aa64",
            "plan_id": "r7-donor", "hypothesis_id": "HYP:sprint:finish-phase-speed-hold",
            "challenge": "sprint", "eval_challenge": "sprint", "overrides": {},
            "init_kind": "none", "init_sha256": None, "init_opt_sha256": None,
            "warm_ref": "../submissions/dg11r_sc60/policy.mlp.json",
            "warm_sha256": "dd1af460e71a0f877a5a593357634b8f11c774f71c10fd982b88fe2ccf498b81",
            "seed": 1207, "ts_select": "best", "ts_seeds": "100-115",
            "learner": "mlx", "device": "M1 Max MacBook Pro", "minutes": 30.0,
            "prior_best_sha256": None, "kit_version": "1.31.2",
        },
    },
    "statement": "train dg11r's finish node on its own handoff distribution for 30 min (single change: DONOR_ARM)",
    "hypothesis": "dg11r's drive distribution hands off to a finish node trainable to hold the last 1.8 s faster than r48's",
    "expected_observation": "the assembled drive(dg11r)->finish(r7) beats the donor(finish) control on band 8-39",
    "disconfirming_condition": "at full dose the assembled gain is < 20 ms with the finish dwell unchanged",
    "alternatives": ["hold the current r48 arm and spend no budget"],
    "stop_condition": "stop after 30 minutes or at the first clean evaluation",
    "budget": {"minutes": 30},
    "risk_checks": ["the bank's policies[0].id is the donor pin and nodes==['drive'] before launch"],
    "owner": "guohongbin",
    "control": "donor(finish)=r48",
    "scope": "TASK:duckbench:sprint:v6",
    "evidence_dispositions": [
        {"id": OBS,
         "impact": "sets the donor choice: dg11r is the only EXPLOIT+EXPLORE arm, worth the 30 min",
         "disposition": "ACCEPTED"},
    ],
    "round_plan": {
        "hypothesis": "dg11r's finish node, trained on its own handoff distribution, holds speed to the line",
        "control": "the same program with the donor's own finish weights (donor->donor)",
        "expected_observation": "assembled candidate beats donor(finish) control on band 8-39",
        "disconfirming_condition": "gain < 20 ms with an unchanged finish dwell at full dose",
        "stop_condition": "stop after 30 minutes or at the first clean evaluation",
        "baseline_ref": OBS,
        "baseline": 2.236,
        "metric": "best_k_s",
        "direction": "lower",
        "min_gain": 0.010,
        "best_k": 16,
        "dnf_s": 30.0,
        "confirm_seeds": list(range(8, 40)),
        "change": {"DONOR_ARM": ["submissions/r48_sprint_hinge_long", "submissions/dg11r_sc60"]},
    },
}

dec = decide.freeze(ROOT, proposal)
print(f"FROZE {dec}")
auth = decide.verify(ROOT, dec, proposal["invocation"])
print(f"VERIFY authorized={auth['authorized']} budget={auth.get('budget')} "
      f"plan_budget_minutes={auth.get('budget', {}).get('plan_budget_minutes')}")
