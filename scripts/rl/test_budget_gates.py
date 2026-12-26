#!/usr/bin/env python3
"""Mutation tests for the compute-contract gate: prove it actually blocks.

A gate that only passes is worthless. Each mutant below breaks the contract in exactly one of
the ways that actually happened in duckbench-rir (2026-11-28), and the test asserts that
validate_budget.py REJECTS it. The unmutated manifest must pass.

Mutants (8 manifest + 2 file):
  cold_start           warmup_dropped_minutes = 0        -> a cold machine's speed sizes a hot run
  tail_polluted        tail_dropped_events = []           -> the post-training tail is read as speed
  under_budget         wall_clock below the P90 arithmetic -> the stage cannot deliver its steps
  missing_init         init_from points at nothing       -> the chain cannot resume
  rate_lying           p90_sec_per_iter does not match the log -> the declared floor rate is invented
  loaded_sample        concurrent_load_verified = false   -> a rate measured under load is not a floor
  missing_purpose      purpose is empty                  -> the plan says what a stage is FOR
  starved_hypothesis   hypothesis gets less wall clock than the baseline reproduction ->
                       R8: on a slow machine, re-deriving an already-known baseline is how the
                       whole budget gets spent on nothing new (this mutant satisfies R5, so R8
                       is the only thing that can catch it)
  new_segment_over_cap a fresh segment the ledger cannot pay for
                       -> R11: every per-segment rule holds; the plan is simply unaffordable
                       (measured against the FROZEN 8400 cap fixture, not the live budget.json:
                        the owner removed the live cap on 2026-12-26 — a mutant pinned to a live
                        cap stops testing the gate the moment the cap moves, K131-ADDENDUM-1 precedent)
  cap_without_owner    a fixture budget.json declares 9000 min against the FROZEN owner cap 8400
                       -> R12: an agent raised the cap it is measured against

Usage: python test_budget_gates.py
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))

from validate_budget import validate  # noqa: E402

MANIFEST = HERE / "run_manifest.json"


def mutate_cold_start(m):
    for s in m["segments"]:
        s["rate_calibration"]["warmup_dropped_minutes"] = 0
    return "warmup_dropped_minutes=0 (cold-machine speed)"


def mutate_tail_polluted(m):
    for s in m["segments"]:
        s["rate_calibration"]["tail_dropped_events"] = []
    return "tail_dropped_events=[] (the export tail is sampled as speed)"


def mutate_under_budget(m):
    seg = m["segments"][2]  # s2b
    cal = seg["rate_calibration"]
    seg["wall_clock_minutes"] = round(seg["target_steps"] * cal["p90_sec_per_iter"] / 60.0 * 0.9, 1)
    return f"s2b wall_clock={seg['wall_clock_minutes']}min (below the P90 arithmetic)"


def mutate_missing_init(m):
    m["segments"][3]["init_from"] = "duck-rl/home/runs/does_not_exist/ckpt.pt"
    return "s2c init_from -> a checkpoint that does not exist"


def mutate_rate_lying(m):
    m["segments"][2]["rate_calibration"]["p90_sec_per_iter"] = 1.2
    return "s2b declares p90=1.2 while its source log yields 4.75"


def mutate_loaded_sample(m):
    m["segments"][2]["rate_calibration"]["concurrent_load_verified"] = False
    return "s2b rate measured while something else was running"


def mutate_starved_hypothesis(m):
    # the classic way to waste a slow machine: spend it re-deriving numbers you already know.
    # Every segment still satisfies R5 (more wall clock than the arithmetic needs), so the ONLY
    # thing wrong with this plan is that the hypothesis is starved -- that must be what catches it.
    for s in m["segments"]:
        if s.get("purpose") == "TEST_HYPOTHESIS":
            s["wall_clock_minutes"] = 450.0
        elif s.get("purpose") == "REPRODUCE_BASELINE":
            s["wall_clock_minutes"] = 900.0
    return "the hypothesis gets 450 min while the baseline reproduction gets 2700 (all of R5 still hold)"


def mutate_missing_purpose(m):
    for s in m["segments"]:
        s.pop("purpose", None)
    return "a segment does not declare whether it tests a hypothesis or re-derives a baseline"


# the cap-dependent mutants are measured against FROZEN fixtures so their verdicts do not flip
# when the live owner cap moves (2026-12-26: live cap 8400 -> 1,000,000 "不设预算").
FIX_BUDGET_8400 = str(HERE / "fixtures" / "frozen_cap_8400.json")
FIX_KB_8400 = str(HERE / "fixtures" / "kb_decisions_frozen_cap8400.jsonl")

def mutate_new_segment_over_cap(m):
    # Every per-segment rule still holds for this segment (rate from a real log, init "none",
    # purpose declared, R5 satisfied). The only thing wrong is that the shared ledger has no
    # room for it -- which is exactly what R1-R8 cannot see.
    m["segments"].append({
        "name": "s3",
        "run_label": "omp_st_s3_never_run",
        "target_steps": 100,
        "wall_clock_minutes": 60.0,
        "seed": 731,
        "init_from": "none",
        "gate_seed_set": "8-71 (select) + 8-39 (hold-out) + 0-7 (report only)",
        "purpose": "TEST_HYPOTHESIS",
        "rate_calibration": {
            "source_log": "scripts/rl/logs/steps_s2b_saturated.log",
            "warmup_dropped_minutes": 20,
            "tail_dropped_events": ["ts_eval", "final_export"],
            "sample_window_iters": 870,
            "p90_sec_per_iter": 4.75,
            "concurrent_load_verified": True,
        },
    })
    return "a new 60-min segment that every per-segment rule accepts and the ledger cannot pay for"


MUTANTS = [
    mutate_cold_start,
    mutate_tail_polluted,
    mutate_under_budget,
    mutate_missing_init,
    mutate_rate_lying,
    mutate_loaded_sample,
    mutate_starved_hypothesis,
    mutate_missing_purpose,
]


# File-level mutants: these break a FILE the gate reads, not the manifest. Each entry is
# (name, manifest-mutating fn or None, kwargs for validate(), why the gate must reject).
# Both cap mutants are pinned to the FROZEN 8400 fixtures (see FIX_BUDGET_8400 above): the
# live owner cap is now 1,000,000 ("不设预算"), against which neither 60 min nor 9000 is a breach.
FILE_MUTANTS = [
    ("new_segment_over_cap",
     mutate_new_segment_over_cap,
     {"budget_path": FIX_BUDGET_8400, "kb_path": FIX_KB_8400},
     "a fresh 60-min segment every per-segment rule accepts, against the frozen 8400 cap the ledger cannot pay for"),
    ("cap_without_owner",
     None,
     {"budget_path": str(HERE / "fixtures" / "budget_cap_9000.json"), "kb_path": FIX_KB_8400},
     "a fixture budget.json declares 9000 min against the frozen owner cap 8400"),
]


def main() -> int:
    base = json.loads(MANIFEST.read_text(encoding="utf-8"))

    errs = validate(base, REPO)
    if errs:
        print("FAIL: the legal manifest was rejected:")
        for e in errs:
            print("  - " + e)
        return 1
    print("ok   legal manifest accepted")

    caught = 0
    for fn in MUTANTS:
        m = copy.deepcopy(base)
        why = fn(m)
        errs = validate(m, REPO)
        if errs:
            caught += 1
            print(f"ok   mutant rejected [{fn.__name__}]: {why}")
            print(f"       -> {errs[0]}")
        else:
            print(f"FAIL mutant ACCEPTED [{fn.__name__}]: {why}")

    total = len(MUTANTS) + len(FILE_MUTANTS)
    print(f"\n{caught}/{total} mutants rejected")

    for name, fn, kwargs, why in FILE_MUTANTS:
        m = copy.deepcopy(base)
        if fn is not None:
            fn(m)
        errs = validate(m, REPO, **kwargs)
        if errs:
            caught += 1
            print(f"ok   mutant rejected [{name}]: {why}")
            print(f"       -> {errs[0]}")
        else:
            print(f"FAIL mutant ACCEPTED [{name}]: {why}")
    print(f"\n{caught}/{total} mutants rejected (final)")

    # regression fixture: the plan AS EXECUTED on 2026-11-28 must be rejected (it under-allocated s2b)
    fixture = HERE / "fixtures" / "plan_as_executed.json"
    if fixture.exists():
        f = json.loads(fixture.read_text(encoding="utf-8"))
        errs = validate(f, REPO)
        if errs:
            print(f"ok   regression: the plan as executed is rejected -> {errs[0]}")
        else:
            print("FAIL regression: the plan as executed was ACCEPTED (the real bug would pass the gate)")
            return 1
    else:
        print("FAIL regression fixture missing")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
