#!/usr/bin/env python3
"""Freeze the R7 dg11r RUN decision into the real KB (Task 5).

Runs the exact proposal shape proven on the /tmp fixture. Prints the DEC id.

Fixed 2026-12-14 (owner-approved) so the round_plan is internally consistent:
  * the single factor is FINISH_ARM (the finish node's weights — what this RUN trains),
    not DONOR_ARM (which framed a donor swap against a donor baseline, a mismatch);
  * baseline = 2.2376 s, the STRUCTURALLY ALIGNED control donor->donor assembly
    (drive=dg11r + finish=dg11r original), prereg §5 (never the single-node solo panel);
  * min_gain = 0.020 s, matching the disconfirming condition (< 20 ms) and A2R's frozen
    >= 20 ms gate, so 10-20 ms can no longer be both a pass and a disconfirm.
"""
import sys
from pathlib import Path

ROOT = Path("/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch")
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import decide  # noqa: E402

SEL = "OBS:sprint:r7-donor-dg11r-exploit-explore"      # the Phase A donor screen
CTRL = "OBS:sprint:r7-donor-donor-assembly-8-39"      # the aligned assembly baseline
BASELINE = 2.2376497067292096
CONTROL_PHRASE = ("drive(dg11r) + finish(dg11r original weights), two-instance "
                  "assembly over the same deploy program")
CHANGE = {"FINISH_ARM": ["dg11r finish (donor original weights, 2.2376 s control)",
                         "r7 dg11r finish (trained this round)"]}

proposal = {
    "task_id": "TASK:duckbench:sprint:v6",
    "purpose": "TRAIN",
    "decision": "RUN",
    "evidence_refs": [SEL, CTRL],
    "invocation": {
        "command": "train",
        "plan_id": "r7-donor",
        "hypothesis_id": "HYP:sprint:finish-phase-speed-hold",
        "effective": {
            "version": 1, "command": "train",
            "config_sha256": "70db670757750ccf17960d5fc8b8f2e24f2ee4cd88eafb2b0c7c00494ccac611",
            "config_effective_sha256": "5428cd07ad3158b348cdb588c172631f0f49efa88afd95301787c1e14bed54c6",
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
    "statement": "train dg11r's finish node on its own handoff distribution for 30 min (single change: FINISH_ARM)",
    "hypothesis": "dg11r's drive distribution hands off to a finish node trainable to hold the last 1.8 s faster than the donor's own finish",
    "expected_observation": "the assembled drive(dg11r)->finish(r7 trained) beats the donor->donor control by >= 20 ms on band 8-39",
    "disconfirming_condition": "the assembled gain is < 20 ms (or the finish dwell is unchanged) at full dose",
    "alternatives": ["hold the current r48 arm and spend no budget"],
    "stop_condition": "stop after 30 minutes or at the first clean evaluation",
    "budget": {"minutes": 30},
    "risk_checks": [
        "the bank's policies[0].id is the donor pin and nodes==['drive'] before launch",
        "the baseline is the two-instance donor->donor assembly (2.2376 s), never the single-node solo panel",
    ],
    "owner": "guohongbin",
    "control": CONTROL_PHRASE,
    "scope": "TASK:duckbench:sprint:v6",
    "evidence_dispositions": [
        {"id": SEL,
         "impact": "sets the donor choice: dg11r is the only EXPLOIT+EXPLORE arm, worth the 30 min",
         "disposition": "ACCEPTED"},
        {"id": CTRL,
         "impact": "the structurally aligned baseline the trained finish must beat; fixes the earlier single-node/assembly mismatch",
         "disposition": "ACCEPTED"},
    ],
    "round_plan": {
        "hypothesis": "dg11r's finish node, trained on its own handoff distribution, holds speed to the line faster than the donor's own finish",
        "control": CONTROL_PHRASE,
        "expected_observation": "the assembled drive(dg11r)->finish(r7 trained) beats the donor->donor control (2.2376 s) by >= 20 ms on band 8-39",
        "disconfirming_condition": "the assembled gain is < 20 ms (or the finish dwell is unchanged) at full dose",
        "stop_condition": "stop after 30 minutes or at the first clean evaluation",
        "baseline_ref": CTRL,
        "baseline": BASELINE,
        "metric": "best_k_s",
        "direction": "lower",
        "min_gain": 0.020,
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
