#!/usr/bin/env python3
"""Mutation tests for the compute-contract gate: prove it actually blocks.

A gate that only passes is worthless. Each mutant below breaks the contract in exactly one of
the ways that actually happened in duckbench-rir (2026-11-28), and the test asserts that
validate_budget.py REJECTS it. The unmutated manifest must pass.

Mutants (8):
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

Usage: python test_budget_gates.py
"""
from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "kb"))

import approval  # noqa: E402
import decide  # noqa: E402
from validate_budget import load_pilot_rules, validate, validate_pilot  # noqa: E402

MANIFEST = HERE / "run_manifest.json"
PILOT_RULES = REPO / "sop-package" / "rules" / "R8P-screening-pilot.yaml"
R8P_PURPOSE = "R8-P-EXCEPTION"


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


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# R8-P: the controlled screening pilot at the budget entry
# ---------------------------------------------------------------------------
class Pilot:
    """An isolated authorization state (the owner-provisioned trust root)."""

    def __init__(self, tmp: Path):
        self.root = tmp
        self.state = tmp / "owner-state"
        (self.state / "keys").mkdir(parents=True)
        self.key = self.state / "keys" / "owner"
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "owner",
                        "-f", str(self.key)], check=True, capture_output=True)
        (self.state / "trusted-signers.json").write_text(json.dumps({
            "version": "1",
            "signers": {"owner": {"public_key_file": "keys/owner.pub",
                                   "purposes": [R8P_PURPOSE]}},
        }), encoding="utf-8")
        (self.state / "plan-budgets.json").write_text(json.dumps({"plans": {
            "plan-sprint-r6": {"budget_minutes": 60}}}), encoding="utf-8")
        self._orig = approval.state_dir
        approval.state_dir = lambda: self.state

    def close(self):
        approval.state_dir = self._orig

    def request(self, **over):
        pilot = {
            "hypothesis_id": "H-R2",
            "canonical_hypothesis_id": "H-R2",
            "plan_id": "plan-sprint-r6",
            "mechanism": "m1",
            "task": "TASK:duckbench:sprint:v1",
            "control": "c1",
            "pilot_objective": "measure the noise floor of the first metre",
            "expected_observation": "the noise floor is below 0.01 s",
            "stop_condition": "stop after 15 minutes",
            "maximum_wallclock": 15,
            "allocated_budget": 15,
            "baseline_reference": "OBS:sprint:clean",
            "decision_owner": "agent-1",
            "independent_approver": "owner",
            "plan_budget_minutes": 60,
            "valid_until": _iso(datetime.now(timezone.utc) + timedelta(hours=2)),
        }
        pilot.update(over)
        pilot["approval_signer"] = pilot.get("independent_approver")
        pilot["request_digest"] = decide.pilot_request_digest(pilot)
        pilot["approval_signature"] = str(self.sign(pilot))
        return {"purpose": "TRAIN", "pilot": pilot}

    def sign(self, pilot, namespace=R8P_PURPOSE, key=None):
        payload = decide.pilot_approval_payload(pilot, namespace)
        raw = self.root / "pilot-payload.json"
        raw.write_bytes(payload)
        sig = raw.with_suffix(".json.sig")
        if sig.exists():
            sig.unlink()
        subprocess.run(["ssh-keygen", "-Y", "sign", "-f", str(key or self.key),
                        "-n", namespace, str(raw)], check=True, capture_output=True)
        return sig


def test_pilot():
    """the R8-P gate at the budget entry (nine preflight fields and friends)."""
    rules = load_pilot_rules(PILOT_RULES)
    failures = []

    def check(name, condition, detail=""):
        if condition:
            print(f"ok   {name}")
        else:
            print(f"FAIL {name}: {detail}")
            failures.append(name)

    with tempfile.TemporaryDirectory() as tmp:
        pilot = Pilot(Path(tmp))
        try:
            # the positive control: a complete, approved pilot passes
            errs = validate_pilot(pilot.request(), rules)
            check("a complete screening pilot passes the R8-P gate", not errs,
                  "; ".join(errs))

            # the nine preflight fields
            for field in ("hypothesis_id", "pilot_objective", "expected_observation",
                          "stop_condition", "maximum_wallclock", "allocated_budget",
                          "baseline_reference", "decision_owner", "independent_approver"):
                request = pilot.request()
                request["pilot"][field] = ""
                errs = validate_pilot(request, rules)
                check(f"R8-P refuses a request without {field}", bool(errs),
                      "no violation raised")

            # the 15-minute boundary
            request = pilot.request(maximum_wallclock=15, allocated_budget=15)
            errs = validate_pilot(request, rules)
            check("15 minutes of wall clock is inside the cap", not errs,
                  "; ".join(errs))
            request = pilot.request(maximum_wallclock=16, allocated_budget=20)
            errs = validate_pilot(request, rules)
            check("a pilot over the 15-minute cap is refused", bool(errs),
                  "no violation raised")

            # over budget
            other = pilot.request()
            other["pilot"]["mechanism"] = "m2"
            other["pilot"]["request_digest"] = decide.pilot_request_digest(other["pilot"])
            approval.record_pilot_consumption({
                "identity": approval.pilot_identity(other["pilot"]),
                "plan_id": "plan-sprint-r6",
                "allocated_minutes": 50,
            }, state=pilot.state)
            errs = validate_pilot(pilot.request(plan_budget_minutes=60), rules)
            check("a pilot that does not fit the plan budget is refused", bool(errs),
                  "no violation raised")

            # splitting one hypothesis into numbered pilots
            approval.record_pilot_consumption({
                "identity": approval.pilot_identity(pilot.request()["pilot"]),
                "plan_id": "plan-sprint-r6",
                "allocated_minutes": 15,
            }, state=pilot.state)
            errs = validate_pilot(pilot.request(hypothesis_id="H-R2 pilot 2"), rules)
            check("a renumbered pilot does not buy a second pilot", bool(errs),
                  "no violation raised")

            # an expired approval
            errs = validate_pilot(pilot.request(
                valid_until=_iso(datetime.now(timezone.utc) - timedelta(hours=1))), rules)
            check("an expired approval is refused", bool(errs), "no violation raised")

            # self-approval
            errs = validate_pilot(pilot.request(independent_approver="agent-1"), rules)
            check("an approver who is the decision owner is refused", bool(errs),
                  "no violation raised")

            # a substituted signature principal
            other_key = pilot.state / "keys" / "other"
            subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "other",
                            "-f", str(other_key)], check=True, capture_output=True)
            request = pilot.request()
            request["pilot"]["approval_signature"] = str(
                pilot.sign(request["pilot"], key=other_key))
            errs = validate_pilot(request, rules)
            check("a signature made by another key is refused", bool(errs),
                  "no violation raised")

            # a signature made for another purpose
            request = pilot.request()
            request["pilot"]["approval_signature"] = str(
                pilot.sign(request["pilot"], namespace="SUBMIT"))
            errs = validate_pilot(request, rules)
            check("a signature made for another purpose is refused", bool(errs),
                  "no violation raised")

            # no trusted key
            (pilot.state / "keys" / "owner.pub").unlink()
            errs = validate_pilot(pilot.request(), rules)
            check("a pilot without a trusted public key is refused", bool(errs),
                  "no violation raised")
            (pilot.state / "keys" / "owner.pub").write_text("", encoding="utf-8")

            # no owner state at all
            approval.state_dir = lambda: pilot.root / "no-such-state"
            errs = validate_pilot(pilot.request(), rules)
            check("a pilot without the owner-provisioned state is refused", bool(errs),
                  "no violation raised")
        finally:
            pilot.close()

    if failures:
        print(f"\n{len(failures)} R8-P check(s) failed")
        return False
    print("\nall R8-P checks behave as ruled")
    return True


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

    if not test_pilot():
        return 1
    if not test_manifest_pilot():
        return 1
    return 0


def test_manifest_pilot() -> bool:
    """R8-P binds to the manifest that admits the run: no operator flag needed."""
    failures = []

    def check(name, condition, detail=""):
        if condition:
            print(f"ok   {name}")
        else:
            print(f"FAIL {name}: {detail}")
            failures.append(name)

    def manifest(segments):
        return {"hardware_profile": "test-profile", "segments": segments}

    with tempfile.TemporaryDirectory() as tmp:
        pilot = Pilot(Path(tmp))
        try:
            pilot_seg = {"name": "pilot", "purpose": "SCREENING_ONLY",
                         "pilot": pilot.request()["pilot"]}
            errors = validate(manifest([pilot_seg]), REPO)
            check("a SCREENING_ONLY segment with an approved pilot passes the manifest gate",
                  not [e for e in errors if "[R8-P]" in e], "; ".join(errors))

            masquerade = {"name": "pilot", "purpose": "TEST_HYPOTHESIS",
                          "pilot": pilot.request()["pilot"]}
            errors = validate(manifest([masquerade]), REPO)
            check("a pilot labelled TEST_HYPOTHESIS is refused (it is not evidence)",
                  any("[R8-P]" in e for e in errors), "; ".join(errors))

            errors = validate(manifest([{"name": "pilot", "purpose": "SCREENING_ONLY"}]), REPO)
            check("a SCREENING_ONLY segment without its pilot block is refused",
                  any("must carry its pilot block" in e for e in errors), "; ".join(errors))

            broken = pilot.request()
            broken["pilot"]["allocated_budget"] = ""
            errors = validate(manifest([{"name": "pilot", "purpose": "SCREENING_ONLY",
                                         "pilot": broken["pilot"]}]), REPO)
            check("an incomplete pilot is refused by the manifest gate",
                  any("pilot_preflight_incomplete" in e for e in errors), "; ".join(errors))

            # the CLI itself: a piloted manifest is refused with NO --pilot flag
            path = Path(tmp) / "piloted-manifest.json"
            path.write_text(json.dumps(manifest([{
                "name": "pilot", "purpose": "SCREENING_ONLY",
                "pilot": {"hypothesis_id": "H-R2"}}])), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(HERE / "validate_budget.py"),
                 "--manifest", str(path), "--log-root", str(REPO)],
                capture_output=True, text=True)
            check("the CLI refuses a piloted manifest without --pilot",
                  proc.returncode != 0 and "[R8-P]" in proc.stdout,
                  f"exit={proc.returncode} out={proc.stdout[-300:]}")
        finally:
            pilot.close()
    return not failures


if __name__ == "__main__":
    sys.exit(main())
