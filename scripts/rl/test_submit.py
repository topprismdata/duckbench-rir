#!/usr/bin/env python3.12
"""Tests for the independent panel evaluation and the controlled submission.

Task 6 of ``docs/plans/2026-12-12-graph-decisions.md``.

What is tested
--------------
``test_f_leg``
    The F leg of the r37 wheel campaign is recomputed **from the raw official-CLI
    panel JSONs** (never from a stored summary) with a second, independent
    implementation, and every published number is asserted:

    * 64 paired seeds,
    * the all-64 paired mean delta (candidate - reference) = **+0.24625**,
    * the best-32-of-64 metric delta (the panel's own headline metric) = **-0.0875**,
    * the paired mean delta over the first 32 seeds by sorted seed order = **+0.09**,
    * the direction gate **FAIL**,
    * the R-tail disclosure of both groups (n, mean, median, p90, p95, max, failure
      rate) and the DNF seed sets.

``test_provenance``
    Every negative case of the provenance of a panel: both sides missing the same
    seed, one side missing a seed, a duplicated seed, a replaced binary, a wrong pin, a
    contaminated pool, an unknown scoring rule, a wrong challenge version, a control
    that is not independent, a wrong DNF value -- and the refusal of a PILOT.

``test_receipt``
    The pre-flight makes **zero** external calls (an isolated recorder counts them),
    a publication without the owner's approval is refused, an unknown receipt locks the
    action and is never retried, and a timeout looks the receipt up instead of
    submitting again.

``test_checks_are_load_bearing``
    Each negative case is killed by the check it claims to exercise: the check is
    removed from the registry and the case is then no longer refused by it.

Test doubles
------------
``decide`` and ``action_store`` are **stand-ins** here (the frozen interfaces are
``decide.verify(root, decision_id, invocation) -> dict`` and
``action_store.reserve/record/events``).  The suite therefore does not depend on
whether those two modules have been rewritten yet; the real cross-task integration is
re-run by the controller at join.  ``brief.snapshot`` and ``panel_evidence`` are the
real modules.

Nothing in this file submits, uploads or reaches the network: the official CLI is
always the isolated recorder.

Run:  python3.12 scripts/rl/test_submit.py
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import math
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))

import panel_evidence as PE  # noqa: E402
import submit as S  # noqa: E402

PANEL_DIR = REPO / "r37_wheel_theta" / "g3-panels"
FREEZE_DOC = REPO / "r37_wheel_theta" / "P0-FREEZE.md"

#: The two F legs of the campaign: leg directory -> (candidate file, reference file).
F_LEGS = {
    "leg-f-e0": ("candidate-e2_endpoint.json", "reference-e0_orig.json"),
    "leg-f-e0r": ("candidate-e2_endpoint.json", "reference-e0_rebuild.json"),
}

#: The frozen scoring rule of the F pool (the text the panel must carry).
F_RANKED_BY = ("average finish time of the best 32 of 64 runs (a run that never "
               "finishes counts as 15 s); ties: the earlier submission")
F_METRIC = "wheel_turns (turns, higher is better)"

#: The frozen pins of the two arms of the F leg.
F_CANDIDATE_PIN = "mv_00d88cc78b80"
F_REFERENCE_PIN = "mv_2d9a15ba7eef"

#: The frozen truth of the F leg (recomputed independently by the controller).
F_TRUTH = {
    "pairs": 64,
    "mean_delta": 0.24625,
    "best_k_delta": -0.0875,
    "first_k_delta": 0.09,
    "cand_mean": 5.96406,
    "cand_median": 5.46,
    "cand_p90": 6.6,
    "cand_p95": 9.28,
    "cand_max": 15.0,
    "cand_dnf": 2,
    "cand_fail_rate": 0.03125,
    "ref_mean": 5.71781,
    "ref_median": 5.51,
    "ref_p90": 5.92,
    "ref_p95": 6.12,
    "ref_max": 15.0,
    "ref_dnf": 1,
    "ref_fail_rate": 0.015625,
}
F_CANDIDATE_DNF_SEEDS = [287, 309]
F_REFERENCE_DNF_SEEDS = [262]


# --------------------------------------------------------------------------- helpers
def _sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _read_panel(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _frozen_protocol(expected_pins=None) -> dict:
    """The frozen F-pool protocol (seed universe, DNF, role, version, pins, gate)."""
    pins = expected_pins or {"candidate": F_CANDIDATE_PIN, "reference": F_REFERENCE_PIN}
    return {
        "protocol_id": "wheel-r37-g3-F",
        "source": "r37_wheel_theta/P0-FREEZE.md",
        "challenge": {"id": "wheel", "version": 2},
        "pool": {"name": "F", "seeds": list(range(256, 320))},
        "dnf_s": 15.0,
        "best_k": 32,
        "metric": {"ranked_by": F_RANKED_BY, "metric": F_METRIC},
        "roles": {
            "candidate": {"role": "candidate", "expected_pin": pins["candidate"]},
            "reference": {"role": "reference", "expected_pin": pins["reference"],
                          "control_of": "candidate"},
        },
        "gate": {"kind": "direction", "rule": "mean delta < 0", "threshold_s": 0.084},
        "disclosure": list(PE.REQUIRED_DISCLOSURE),
    }


def _recompute_leg(candidate: dict, reference: dict) -> dict:
    """An independent recompute of the paired statistics of one leg.

    Deliberately written without the module under test: it sorts and averages by hand
    so that a bug in ``panel_evidence`` cannot hide behind itself.
    """
    dnf = 15.0

    def values(panel):
        out = {}
        dnf_seeds = []
        for entry in panel["seeds"]:
            if entry["finished"]:
                out[entry["seed"]] = float(entry["result"])
            else:
                out[entry["seed"]] = dnf
                dnf_seeds.append(entry["seed"])
        return out, sorted(dnf_seeds)

    cand, cand_dnf = values(candidate)
    ref, ref_dnf = values(reference)
    seeds = sorted(set(cand) & set(ref))
    deltas = [cand[s] - ref[s] for s in seeds]

    def summarize(vals, dnf_seeds):
        ordered = sorted(vals.values())
        n = len(ordered)

        def rank_value(p):
            # nearest rank: the value at the 1-based rank ceil(p * n)
            index = math.ceil(p * n)
            return float(ordered[max(1, min(n, index)) - 1])

        median = (float(ordered[n // 2]) if n % 2
                  else (ordered[n // 2 - 1] + ordered[n // 2]) / 2.0)
        return {
            "n": n,
            "mean": sum(ordered) / n,
            "median": median,
            "p90": rank_value(0.90),
            "p95": rank_value(0.95),
            "max": float(ordered[-1]),
            "fail_rate": len(dnf_seeds) / n,
            "dnf_seeds": list(dnf_seeds),
        }

    best_k = 32
    cand_best = sum(sorted(cand.values())[:best_k]) / best_k
    ref_best = sum(sorted(ref.values())[:best_k]) / best_k
    first32 = seeds[:best_k]
    return {
        "pairs": len(seeds),
        "cand_only": sorted(set(cand) - set(ref)),
        "ref_only": sorted(set(ref) - set(cand)),
        "mean_delta": sum(deltas) / len(deltas),
        "best_k_delta": cand_best - ref_best,
        "first_k_delta": sum(cand[s] - ref[s] for s in first32) / len(first32),
        "candidate": summarize(cand, cand_dnf),
        "reference": summarize(ref, ref_dnf),
        "direction_pass": (sum(deltas) / len(deltas)) < 0,
    }


def _panel_pair(leg: str):
    cand_name, ref_name = F_LEGS[leg]
    candidate = _read_panel(PANEL_DIR / leg / cand_name)
    reference = _read_panel(PANEL_DIR / leg / ref_name)
    return candidate, reference


# --------------------------------------------------------------------------- doubles
class FakeDecide:
    """Stand-in for ``scripts/kb/decide.py`` (the frozen interface only)."""

    class DecisionDenied(Exception):
        def __init__(self, reason="denied", detail=""):
            super().__init__(reason if not detail else f"{reason}: {detail}")
            self.reason = reason
            self.detail = detail

    def __init__(self, authorization=None, deny=None):
        self.authorization = authorization
        self.deny = deny
        self.calls = []

    def verify(self, root, decision_id, invocation):
        self.calls.append((decision_id, invocation))
        if self.deny:
            raise self.DecisionDenied(self.deny, "the frozen decision refuses")
        if self.authorization is None:
            raise self.DecisionDenied("not_a_frozen_decision", decision_id)
        return {
            "decision_id": decision_id,
            "decision": self.authorization["decision"],
            "purpose": self.authorization["purpose"],
            "task_id": self.authorization["task_id"],
            "authorized": True,
            "authorization": dict(self.authorization),
        }


class FakeStore:
    """Stand-in for ``scripts/rl/action_store.py`` (the frozen interface only)."""

    def __init__(self, events=None, domain=None):
        self._events = list(events or [])
        self.domain = Path(domain) if domain else None
        self.reserved = []
        self.transitions = []

    def events(self, root):
        return [dict(event) for event in self._events]

    def reserve(self, root, decision_id, invocation, **kwargs):
        self.reserved.append((decision_id, invocation))
        action_id = f"ACT-fixture-{len(self.reserved)}"
        self._events.append({
            "seq": len(self._events) + 1,
            "at": "2026-12-13T12:00:00+08:00",
            "action_id": action_id,
            "decision_id": decision_id,
            "kind": "RESERVED",
            "state": "RESERVED",
            "detail": {"decision": "RUN", "usage": "SUBMIT", "task_id": "TASK:wheel"},
        })
        return action_id

    def record(self, action, state, details):
        self.transitions.append((action, state, details))
        self._events.append({
            "seq": len(self._events) + 1,
            "at": "2026-12-13T12:00:01+08:00",
            "action_id": action,
            "decision_id": None,
            "kind": "STATE",
            "state": state,
            "detail": dict(details),
        })

    def authorization_dir(self):
        return self.domain


class CliRecorder:
    """The isolated recorder that replaces the official CLI.

    It counts every call, so a test can assert that the pre-flight calls nothing.
    """

    def __init__(self, outcomes=None):
        self.outcomes = list(outcomes or [])
        self.calls = []

    def __call__(self, argv, timeout, cwd):
        self.calls.append(list(argv))
        outcome = {"returncode": 0, "stdout": "", "stderr": ""}
        if self.outcomes:
            outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    @property
    def submit_calls(self):
        return [call for call in self.calls if "submit" in call]


def _patched(**kwargs):
    """Temporarily replace module level seams of ``submit``; returns the saved ones."""
    saved = {name: getattr(S, name) for name in kwargs}
    for name, value in kwargs.items():
        setattr(S, name, value)
    return saved


# --------------------------------------------------------------------------- fixtures
def _build_fixture(tmp: Path, *, panels=None, visibility="private", publish_weights=False,
                   decision="RUN", purpose="SUBMIT", policy=None, panels_for="f-leg",
                   events=None, binary_bytes=b"fixture-policy-binary",
                   submission_challenge=("wheel", 2)):
    """Build an isolated repository with a frozen SUBMIT decision.

    Returns a dict with the root, the doubles and the pieces the tests mutate.
    """
    root = tmp / "repo"
    (root / "kb" / "data").mkdir(parents=True, exist_ok=True)
    for name in ("knowledge", "domain", "assets", "evaluations", "experiments", "learning",
                 "relations"):
        (root / "kb" / "data" / f"{name}.jsonl").write_text("", encoding="utf-8")

    label = "fixture_label"
    submission_dir = root / "duck-rl" / "submissions" / label
    submission_dir.mkdir(parents=True, exist_ok=True)
    binary = submission_dir / "policy.mlp.bin"
    binary.write_bytes(binary_bytes)
    (submission_dir / "policy.mlp.json").write_text('{"format":"duck-mlp/1"}', encoding="utf-8")
    (submission_dir / "program.json").write_text(
        json.dumps({"format": "duck-program/2", "start": "run"}, indent=1), encoding="utf-8")
    digest = _sha256(binary_bytes)
    pin = "mv_" + digest[:12]
    reference_pin = "mv_" + _sha256(b"fixture-reference-binary")[:12]
    submission = {
        "format": "duck-strategy/1",
        "challenge": {"id": submission_challenge[0], "version": submission_challenge[1]},
        "program": "program.json",
        "moves": [{"nodes": ["run"], "move": "policy.mlp.json", "pin": pin}],
        "notes": "fixture",
    }
    submission_path = submission_dir / "submission.json"
    submission_path.write_text(json.dumps(submission, indent=1), encoding="utf-8")

    (root / "duck-rl" / "duckbench-kit.json").write_text(json.dumps({
        "format": "duckbench-kit/1",
        "cli": ["/nonexistent/node", "/nonexistent/duckbench/main.js"],
        "cli_version": "0.0.0",
        "kit_version": "0.0.0",
    }, indent=1), encoding="utf-8")

    # the panels
    panel_dir = root / "r37_wheel_theta" / "g3-panels" / "fixture"
    panel_dir.mkdir(parents=True, exist_ok=True)
    if panels is None:
        panels = _fixture_panels(root, panel_dir, pin, reference_pin, panels_for)
    protocol = _frozen_protocol({"candidate": pin, "reference": reference_pin})

    invocation = {
        "challenge": "wheel",
        "challenge_version": 2,
        "submission": {
            "path": str(submission_path.relative_to(root)),
            "sha256": _sha256(submission_path.read_bytes()),
        },
        "program": {
            "path": "duck-rl/submissions/%s/program.json" % label,
            "sha256": _sha256((submission_dir / "program.json").read_bytes()),
        },
        "moves": [{
            "nodes": ["run"],
            "file": "duck-rl/submissions/%s/policy.mlp.json" % label,
            "sha256": _sha256((submission_dir / "policy.mlp.json").read_bytes()),
            "binary": "duck-rl/submissions/%s/policy.mlp.bin" % label,
            "binary_sha256": digest,
            "pin": pin,
        }],
        "evaluation": {
            "protocol": protocol,
            "protocol_sha256": _sha256(json.dumps(protocol, sort_keys=True,
                                                  separators=(",", ":"),
                                                  ensure_ascii=False).encode("utf-8")),
            "panels": [
                {"role": role, "path": path,
                 "sha256": _sha256((root / path).read_bytes())}
                for role, path in panels
            ],
        },
        "basis": {"action_id": "ACT-training", "decision_id": "DEC:wheel:r37:train"},
        "visibility": visibility,
        "publish_weights": publish_weights,
    }

    decision_id = "DEC:wheel:r37:submit-fixture"
    entity = {
        "id": decision_id,
        "type": "Decision",
        "label": "fixture submission decision",
        "recorded_at": "2026-12-13T09:00:00+08:00",
        "created_by": "owner",
        "origin": "fixture",
        "source_refs": [],
        "data": {
            "scheme": "graph-decisions/v1",
            "decision": decision,
            "purpose": purpose,
            "task_id": "TASK:duckbench:wheel:v2",
            "invocation": invocation,
        },
    }
    (root / "kb" / "data" / "knowledge.jsonl").write_text(
        json.dumps(entity, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")

    owner = tmp / "owner-state"
    owner.mkdir(parents=True, exist_ok=True)
    owner_policy = {"daily_submit_limit": 20, "approvals": {}}
    if policy:
        owner_policy.update(policy)
    (owner / "submission-policy.json").write_text(json.dumps(owner_policy, indent=1),
                                                  encoding="utf-8")

    if events is None:
        events = [{
            "seq": 1,
            "at": "2026-12-12T20:00:00+08:00",
            "action_id": "ACT-training",
            "decision_id": "DEC:wheel:r37:train",
            "kind": "RESERVED",
            "state": "RESERVED",
            "detail": {"decision": "RUN", "usage": "TRAIN", "task_id": "TASK:duckbench:wheel:v2",
                       "round_plan": {"metric": "best_k_s", "direction": "lower",
                                      "best_k": 32, "dnf_s": 15, "min_gain": 0.01,
                                      "control": reference_pin, "confirm_seeds": list(range(256, 320))}},
        }, {
            "seq": 2,
            "at": "2026-12-12T21:00:00+08:00",
            "action_id": "ACT-training",
            "decision_id": "DEC:wheel:r37:train",
            "kind": "STATE",
            "state": "SETTLED",
            "detail": {"result": "trained"},
        }]
    store = FakeStore(events=events, domain=owner)
    authorization = {
        "decision_id": decision_id,
        "decision": decision,
        "purpose": purpose,
        "task_id": "TASK:duckbench:wheel:v2",
        "hypothesis_id": "H:wheel:r37",
        "plan_id": "PLAN:wheel:r37",
        "budget_minutes": 10.0,
        "plan_budget_minutes": 120.0,
    }
    decide = FakeDecide(authorization=authorization)
    return {
        "root": root,
        "store": store,
        "decide": decide,
        "invocation": invocation,
        "decision_id": decision_id,
        "protocol": protocol,
        "pin": pin,
        "reference_pin": reference_pin,
        "submission_path": submission_path,
        "binary_path": binary,
        "panels": panels,
    }


def _fixture_panels(root: Path, panel_dir: Path, candidate_pin: str, reference_pin: str,
                    kind: str):
    """Write the two panels of the fixture.

    ``kind == "f-leg"`` copies the **real** F-leg seed records (only the executed pin
    is rewritten, so that the fixture's own binary matches its pin -- the statistics
    are untouched).  ``kind == "passing"`` builds a synthetic pair whose candidate is
    faster than the reference, so the frozen direction gate passes.

    Returns a list of ``(role, repository relative path)``.
    """
    written = []
    if kind == "f-leg":
        candidate, reference = _panel_pair("leg-f-e0")
        candidate = json.loads(json.dumps(candidate))
        reference = json.loads(json.dumps(reference))
        candidate["moves"] = ["run ← " + candidate_pin]
        reference["moves"] = ["run ← " + reference_pin]
    else:
        candidate = _synthetic_panel(candidate_pin, faster=True)
        reference = _synthetic_panel(reference_pin, faster=False)
    for role, panel in (("candidate", candidate), ("reference", reference)):
        path = panel_dir / f"{role}.json"
        path.write_text(json.dumps(panel, indent=1, sort_keys=True), encoding="utf-8")
        written.append((role, str(path.relative_to(root))))
    return written


def _synthetic_panel(pin: str, faster: bool) -> dict:
    seeds = []
    for index in range(64):
        seed = 256 + index
        value = 5.0 + index * 0.01
        if faster:
            value -= 0.2
        seeds.append({
            "seed": seed,
            "result": round(value, 2),
            "finished": True,
            "finish_t": round(value, 2),
            "metric": 1.0,
            "falls": 0,
            "flags": [],
        })
    values = sorted(entry["result"] for entry in seeds)
    best32 = sum(values[:32]) / 32
    return {
        "run_id": "fixture-" + ("cand" if faster else "ref"),
        "challenge": "wheel v2",
        "valid": True,
        "moves": ["run ← " + pin],
        "result": round(best32, 3),
        "result_text": "%.2f s" % best32,
        "ranked_by": F_RANKED_BY,
        "finished": "64/64 (finish: wheel_turns >= 1 turns)",
        "metric": F_METRIC,
        "seed_set": "64 seeds beyond the 8 practice seeds (a robustness check), "
                    "so not a local record",
        "worst_result": values[-1],
        "worst_seed": {"seed": 319, "result": values[-1]},
        "flags": [],
        "seeds": seeds,
    }


# --------------------------------------------------------------------------- the tests
class FLegTest(unittest.TestCase):
    """``test_f_leg``: the F leg recomputed from the raw panel JSONs."""

    def test_f_leg(self):
        for leg in sorted(F_LEGS):
            with self.subTest(leg=leg):
                candidate, reference = _panel_pair(leg)
                truth = _recompute_leg(candidate, reference)

                # the pairing itself
                self.assertEqual(truth["pairs"], F_TRUTH["pairs"])
                self.assertEqual(truth["cand_only"], [])
                self.assertEqual(truth["ref_only"], [])

                # the three published deltas
                self.assertAlmostEqual(truth["mean_delta"], F_TRUTH["mean_delta"], places=5)
                self.assertAlmostEqual(truth["best_k_delta"], F_TRUTH["best_k_delta"], places=5)
                self.assertAlmostEqual(truth["first_k_delta"], F_TRUTH["first_k_delta"], places=5)

                # the direction gate fails (the candidate is slower on the full pair)
                self.assertFalse(truth["direction_pass"])

                # the R-tail disclosure of both groups
                cand, ref = truth["candidate"], truth["reference"]
                self.assertEqual(cand["n"], 64)
                self.assertAlmostEqual(cand["mean"], F_TRUTH["cand_mean"], places=5)
                self.assertAlmostEqual(cand["median"], F_TRUTH["cand_median"], places=5)
                self.assertAlmostEqual(cand["p90"], F_TRUTH["cand_p90"], places=5)
                self.assertAlmostEqual(cand["p95"], F_TRUTH["cand_p95"], places=5)
                self.assertAlmostEqual(cand["max"], F_TRUTH["cand_max"], places=5)
                self.assertEqual(cand["dnf_seeds"], F_CANDIDATE_DNF_SEEDS)
                self.assertEqual(cand["fail_rate"], F_TRUTH["cand_fail_rate"])
                self.assertEqual(round(cand["fail_rate"], 4), 0.0312)
                self.assertEqual(cand["dnf_seeds"].__len__(), F_TRUTH["cand_dnf"])

                self.assertEqual(ref["n"], 64)
                self.assertAlmostEqual(ref["mean"], F_TRUTH["ref_mean"], places=5)
                self.assertAlmostEqual(ref["median"], F_TRUTH["ref_median"], places=5)
                self.assertAlmostEqual(ref["p90"], F_TRUTH["ref_p90"], places=5)
                self.assertAlmostEqual(ref["p95"], F_TRUTH["ref_p95"], places=5)
                self.assertAlmostEqual(ref["max"], F_TRUTH["ref_max"], places=5)
                self.assertEqual(ref["dnf_seeds"], F_REFERENCE_DNF_SEEDS)
                self.assertEqual(ref["fail_rate"], F_TRUTH["ref_fail_rate"])
                self.assertEqual(round(ref["fail_rate"], 4), 0.0156)
                self.assertEqual(ref["dnf_seeds"].__len__(), F_TRUTH["ref_dnf"])

                # the module under test agrees with the independent recompute
                report = PE.evaluate_panels(_frozen_protocol(), [
                    dict(candidate, role="candidate"), dict(reference, role="reference")])
                self.assertEqual(report["status"], "OK", report["refusals"])
                self.assertEqual(report["verdict"], "FAIL")
                self.assertEqual(report["pairs"], F_TRUTH["pairs"])
                self.assertAlmostEqual(report["mean_delta"], F_TRUTH["mean_delta"], places=5)
                self.assertAlmostEqual(report["best_k_delta"], F_TRUTH["best_k_delta"], places=5)
                self.assertAlmostEqual(report["first_k_delta"], F_TRUTH["first_k_delta"], places=5)
                for role, expected in (("candidate", cand), ("reference", ref)):
                    group = report["groups"][role]
                    self.assertEqual(group["n"], expected["n"])
                    self.assertAlmostEqual(group["mean"], expected["mean"], places=9)
                    self.assertAlmostEqual(group["median"], expected["median"], places=9)
                    self.assertAlmostEqual(group["p90"], expected["p90"], places=9)
                    self.assertAlmostEqual(group["p95"], expected["p95"], places=9)
                    self.assertAlmostEqual(group["max"], expected["max"], places=9)
                    self.assertEqual(group["fail_rate"], expected["fail_rate"])
                    self.assertEqual(group["dnf_seeds"], expected["dnf_seeds"])

    def test_f_leg_uses_the_per_seed_records_and_not_the_panel_headline(self):
        """The numbers come from the per-seed records, not from the panel's headline."""
        candidate, reference = _panel_pair("leg-f-e0")
        truth = _recompute_leg(candidate, reference)
        self.assertAlmostEqual(truth["mean_delta"], F_TRUTH["mean_delta"], places=5)

        # a falsified headline does not move the recomputed numbers ...
        broken = json.loads(json.dumps(candidate))
        broken["result"] = 1.0
        falsified = _recompute_leg(broken, reference)
        self.assertAlmostEqual(falsified["mean_delta"], F_TRUTH["mean_delta"], places=5)

        # ... but the re-evaluation notices that the panel and the protocol disagree
        report = PE.evaluate_panels(_frozen_protocol(), [
            dict(broken, role="candidate"), dict(reference, role="reference")])
        self.assertEqual(report["status"], "REFUSED")
        self.assertIn("panel_metric_mismatch",
                      {item["code"] for item in report["refusals"]})


class ProvenanceTest(unittest.TestCase):
    """``test_provenance``: every way a panel can lie about its origin."""

    def _panels(self):
        candidate, reference = _panel_pair("leg-f-e0")
        return json.loads(json.dumps(candidate)), json.loads(json.dumps(reference))

    def _evaluate(self, candidate, reference, protocol=None):
        return PE.evaluate_panels(protocol or _frozen_protocol(),
                                   [dict(candidate, role="candidate"),
                                    dict(reference, role="reference")])

    def _codes(self, report):
        return {item["code"] for item in report["refusals"]}

    def test_provenance(self):
        # 1. both sides miss the same seed -> no intersection-only verdict
        candidate, reference = self._panels()
        for panel in (candidate, reference):
            panel["seeds"] = [entry for entry in panel["seeds"] if entry["seed"] != 300]
        report = self._evaluate(candidate, reference)
        self.assertEqual(report["status"], "REFUSED")
        self.assertIn("seed_missing", self._codes(report))

        # 2. one side misses a seed -> the denominator may not shrink
        candidate, reference = self._panels()
        candidate["seeds"] = [entry for entry in candidate["seeds"] if entry["seed"] != 300]
        report = self._evaluate(candidate, reference)
        self.assertEqual(report["status"], "REFUSED")
        self.assertIn("seed_missing", self._codes(report))

        # 3. a duplicated seed
        candidate, reference = self._panels()
        candidate["seeds"].append(dict(candidate["seeds"][0]))
        report = self._evaluate(candidate, reference)
        self.assertEqual(report["status"], "REFUSED")
        self.assertIn("duplicate_seed", self._codes(report))

        # 4. a wrong pin (the panel executed another arm)
        candidate, reference = self._panels()
        candidate["moves"] = ["run ← mv_deadbeefcafe"]
        report = self._evaluate(candidate, reference)
        self.assertEqual(report["status"], "REFUSED")
        self.assertIn("pin_mismatch", self._codes(report))

        # 5. a contaminated pool (a seed of another pool)
        candidate, reference = self._panels()
        candidate["seeds"].append({"seed": 100, "result": 5.0, "finished": True})
        report = self._evaluate(candidate, reference)
        self.assertEqual(report["status"], "REFUSED")
        self.assertIn("seed_out_of_pool", self._codes(report))

        # 6. an unknown scoring rule
        candidate, reference = self._panels()
        candidate["ranked_by"] = "average finish time of the best 16 of 64 runs"
        report = self._evaluate(candidate, reference)
        self.assertEqual(report["status"], "REFUSED")
        self.assertIn("unknown_scoring", self._codes(report))

        # 7. a wrong challenge version
        candidate, reference = self._panels()
        candidate["challenge"] = "wheel v1"
        report = self._evaluate(candidate, reference)
        self.assertEqual(report["status"], "REFUSED")
        self.assertIn("version_mismatch", self._codes(report))

        # 8. a control that is not independent
        candidate, reference = self._panels()
        reference["run_id"] = candidate["run_id"]
        report = self._evaluate(candidate, reference)
        self.assertEqual(report["status"], "REFUSED")
        self.assertIn("control_not_independent", self._codes(report))

        # 9. a DNF value the protocol does not freeze
        candidate, reference = self._panels()
        for entry in reference["seeds"]:
            if not entry["finished"]:
                entry["result"] = 20.0
        report = self._evaluate(candidate, reference)
        self.assertEqual(report["status"], "REFUSED")
        self.assertIn("dnf_value_mismatch", self._codes(report))

        # 10. a protocol that does not freeze the seed universe is refused
        protocol = _frozen_protocol()
        protocol["pool"]["seeds"] = protocol["pool"]["seeds"][:-1]
        candidate, reference = self._panels()
        report = self._evaluate(candidate, reference, protocol)
        self.assertEqual(report["status"], "REFUSED")
        self.assertIn("seed_out_of_pool", self._codes(report))

        # 11. a protocol that does not freeze the DNF value is refused
        protocol = _frozen_protocol()
        del protocol["dnf_s"]
        candidate, reference = self._panels()
        report = self._evaluate(candidate, reference, protocol)
        self.assertEqual(report["status"], "REFUSED")
        self.assertIn("protocol_incomplete", self._codes(report))

        # 12. a panel without a role is refused
        candidate, reference = self._panels()
        report = PE.evaluate_panels(_frozen_protocol(),
                                    [candidate, dict(reference, role="reference")])
        self.assertEqual(report["status"], "REFUSED")
        self.assertIn("role_missing", self._codes(report))

        # 13. two panels claiming the same role are refused
        candidate, reference = self._panels()
        report = PE.evaluate_panels(_frozen_protocol(),
                                    [dict(candidate, role="candidate"),
                                     dict(reference, role="candidate")])
        self.assertEqual(report["status"], "REFUSED")
        self.assertIn("role_duplicate", self._codes(report))

        # 14. an unknown role is refused
        candidate, reference = self._panels()
        report = PE.evaluate_panels(_frozen_protocol(),
                                    [dict(candidate, role="candidate"),
                                     dict(reference, role="challenger")])
        self.assertEqual(report["status"], "REFUSED")
        self.assertIn("role_unknown", self._codes(report))

    def test_passing_panels_cannot_replace_preregistered_comparison(self):
        for change in (None, {"min_gain": 0.3}, {"confirm_seeds": [1, 2]}, {"best_k": 16},
                       {"dnf_s": 10}, {"control": "other"}, {"metric": "rpm"}):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as tmp:
                fixture = _build_fixture(Path(tmp), panels_for="passing")
                reservation = fixture["store"]._events[0]["detail"]
                if change is None:
                    reservation.pop("round_plan")
                else:
                    reservation["round_plan"].update(change)
                recorder = CliRecorder()
                report = self._run(fixture, recorder, execute=True)
                self.assertEqual(report["evaluation"]["verdict"], "PASS")
                self.assertIn("round_plan_mismatch", self._codes(report))
                self.assertEqual(recorder.calls, [])

    def test_pilot_cannot_submit(self):
        """R8-P: a screening pilot may never submit."""
        with tempfile.TemporaryDirectory() as tmp:
            fixture = _build_fixture(Path(tmp), panels_for="passing", decision="PILOT")
            recorder = CliRecorder()
            report = self._run(fixture, recorder, execute=True)
            self.assertEqual(report["status"], "REFUSED")
            self.assertIn("pilot_cannot_submit", self._codes(report))
            self.assertEqual(recorder.calls, [])

    def test_submission_needs_the_submit_purpose(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = _build_fixture(Path(tmp), panels_for="passing", purpose="TRAIN")
            recorder = CliRecorder()
            report = self._run(fixture, recorder, execute=True)
            self.assertEqual(report["status"], "REFUSED")
            self.assertIn("purpose_not_submit", self._codes(report))
            self.assertEqual(recorder.calls, [])

    def test_swapped_binary_is_refused(self):
        """The weights next to the submission were replaced -> refuse."""
        with tempfile.TemporaryDirectory() as tmp:
            fixture = _build_fixture(Path(tmp), panels_for="passing")
            fixture["binary_path"].write_bytes(b"a different binary")
            recorder = CliRecorder()
            report = self._run(fixture, recorder, execute=True)
            self.assertEqual(report["status"], "REFUSED")
            self.assertIn("pin_mismatch", self._codes(report))
            self.assertEqual(recorder.calls, [])

    def test_failing_evaluation_blocks_the_submission(self):
        """The F leg fails its direction gate -> the candidate may not be submitted."""
        with tempfile.TemporaryDirectory() as tmp:
            fixture = _build_fixture(Path(tmp), panels_for="f-leg")
            recorder = CliRecorder()
            report = self._run(fixture, recorder, execute=True)
            self.assertEqual(report["status"], "REFUSED")
            self.assertIn("evaluation_not_passed", self._codes(report))
            self.assertEqual(recorder.calls, [])

    def test_unsettled_basis_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            events = [{
                "seq": 1, "at": "2026-12-12T20:00:00+08:00", "action_id": "ACT-training",
                "decision_id": "DEC:wheel:r37:train", "kind": "RESERVED", "state": "RESERVED",
                "detail": {"decision": "RUN", "usage": "TRAIN"},
            }, {
                "seq": 2, "at": "2026-12-12T21:00:00+08:00", "action_id": "ACT-training",
                "decision_id": "DEC:wheel:r37:train", "kind": "STATE", "state": "PENDING_SETTLEMENT",
                "detail": {"result": "trained"},
            }]
            fixture = _build_fixture(Path(tmp), panels_for="passing", events=events)
            recorder = CliRecorder()
            report = self._run(fixture, recorder, execute=True)
            self.assertEqual(report["status"], "REFUSED")
            self.assertIn("basis_not_settled", self._codes(report))
            self.assertEqual(recorder.calls, [])

    # -- helpers -------------------------------------------------------------
    def _codes(self, report):
        return {item["code"] for item in report["refusals"]}

    def _run(self, fixture, recorder, execute=False):
        saved = _patched(_load_decide=lambda: fixture["decide"],
                         _load_action_store=lambda: fixture["store"],
                         _run_cli=recorder)
        try:
            return S.submit(fixture["root"], fixture["decision_id"], execute)
        finally:
            for name, value in saved.items():
                setattr(S, name, value)


class ReceiptTest(unittest.TestCase):
    """``test_receipt``: zero pre-flight calls, publication, unknown receipts."""

    def test_receipt(self):
        # 1. the pre-flight calls nothing at all
        with tempfile.TemporaryDirectory() as tmp:
            fixture = _build_fixture(Path(tmp), panels_for="passing")
            recorder = CliRecorder()
            report = self._run(fixture, recorder, execute=False)
            self.assertEqual(report["status"], "PRECHECK_OK", report["refusals"])
            self.assertEqual(report["external_calls"], 0)
            self.assertEqual(recorder.calls, [])
            self.assertEqual(fixture["store"].reserved, [])

            # the planned argv is fixed
            argv = report["argv"]
            index = argv.index("submit")
            self.assertEqual(argv[index + 1], "wheel")
            self.assertTrue(argv[index + 2].endswith("submission.json"))
            self.assertIn("--private", argv)
            self.assertNotIn("--publish-weights", argv)

        # 2. the execute phase calls the CLI exactly once
        with tempfile.TemporaryDirectory() as tmp:
            fixture = _build_fixture(Path(tmp), panels_for="passing")
            recorder = CliRecorder([{"returncode": 0,
                                     "stdout": "attempt_id: atmp123456\n",
                                     "stderr": ""}])
            report = self._run(fixture, recorder, execute=True)
            self.assertEqual(report["status"], "SUBMITTED", report["refusals"])
            self.assertEqual(len(recorder.calls), 1)
            self.assertEqual(report["external_calls"], 1)
            self.assertEqual(report["receipt"]["attempt_id"], "atmp123456")
            self.assertEqual(report["action_id"], "ACT-fixture-1")

        # 3. an unknown receipt locks the action and is never retried
        with tempfile.TemporaryDirectory() as tmp:
            fixture = _build_fixture(Path(tmp), panels_for="passing")
            recorder = CliRecorder([{"returncode": 0, "stdout": "queued\n", "stderr": ""}])
            report = self._run(fixture, recorder, execute=True)
            self.assertEqual(report["status"], "RECEIPT_UNKNOWN")
            self.assertEqual(report["receipt"]["status"], "UNKNOWN")
            self.assertEqual(len(recorder.submit_calls), 1)
            self.assertEqual(fixture["store"].transitions[-1][1], "PENDING_VERIFY")

            # the locked action blocks a second attempt of the same decision
            recorder.outcomes = []
            report = self._run(fixture, recorder, execute=True)
            self.assertEqual(report["status"], "REFUSED")
            self.assertIn("receipt_locked", {item["code"] for item in report["refusals"]})
            self.assertEqual(len(recorder.submit_calls), 1)

    def test_timeout_looks_the_receipt_up_and_does_not_submit_again(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = _build_fixture(Path(tmp), panels_for="passing")
            recorder = CliRecorder([
                subprocess.TimeoutExpired(cmd=["duckbench"], timeout=1.0,
                                         output="attempt_id: atmp654321\n"),
                {"returncode": 0, "stdout": "{\"attempt_id\": \"atmp654321\", \"rank\": 3}",
                 "stderr": ""},
            ])
            report = self._run(fixture, recorder, execute=True)
            self.assertEqual(report["status"], "RECEIPT_UNKNOWN")
            self.assertEqual(report["receipt"]["status"], "UNKNOWN_TIMEOUT")
            self.assertEqual(report["receipt"]["attempt_id"], "atmp654321")
            # one submit and one receipt lookup -- never a second submit
            self.assertEqual(len(recorder.submit_calls), 1)
            self.assertEqual(len(recorder.calls), 2)
            self.assertIn("result", recorder.calls[1])
            self.assertEqual(fixture["store"].transitions[-1][1], "PENDING_VERIFY")

    def test_publication_needs_the_owner_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            # a public duckscript without the owner's approval is refused
            fixture = _build_fixture(Path(tmp), panels_for="passing", visibility="public")
            recorder = CliRecorder()
            report = self._run(fixture, recorder, execute=True)
            self.assertEqual(report["status"], "REFUSED")
            self.assertIn("publication_not_approved",
                          {item["code"] for item in report["refusals"]})
            self.assertEqual(recorder.calls, [])

            # publishing the weights needs its own approval
            fixture = _build_fixture(Path(tmp), panels_for="passing", publish_weights=True)
            recorder = CliRecorder()
            report = self._run(fixture, recorder, execute=True)
            self.assertEqual(report["status"], "REFUSED")
            self.assertIn("publication_not_approved",
                          {item["code"] for item in report["refusals"]})
            self.assertEqual(recorder.calls, [])

            # with the approval the argv carries the flag and nothing else
            fixture = _build_fixture(Path(tmp), panels_for="passing", publish_weights=True,
                                     policy={"approvals": {
                                         "DEC:wheel:r37:submit-fixture": {
                                             "publish_weights": True, "by": "owner",
                                             "at": "2026-12-13T09:00:00+08:00"}}})
            recorder = CliRecorder([{"returncode": 0, "stdout": "attempt_id: atmp999\n"}])
            report = self._run(fixture, recorder, execute=True)
            self.assertEqual(report["status"], "SUBMITTED", report["refusals"])
            self.assertIn("--publish-weights", report["argv"])

    def test_quota_and_in_flight(self):
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with tempfile.TemporaryDirectory() as tmp:
            # the quota is exhausted
            fixture = _build_fixture(Path(tmp), panels_for="passing",
                                     policy={"daily_submit_limit": 1})
            fixture["store"]._events.append({
                "seq": 9, "at": now, "action_id": "ACT-old",
                "decision_id": "DEC:other", "kind": "STATE", "state": "SETTLED",
                "detail": {"decision": "RUN", "usage": "SUBMIT"},
            })
            recorder = CliRecorder()
            report = self._run(fixture, recorder, execute=True)
            self.assertEqual(report["status"], "REFUSED")
            self.assertIn("quota_exhausted", {item["code"] for item in report["refusals"]})
            self.assertEqual(recorder.calls, [])

            # another submission is in flight
            fixture = _build_fixture(Path(tmp), panels_for="passing")
            fixture["store"]._events.append({
                "seq": 9, "at": now, "action_id": "ACT-busy",
                "decision_id": "DEC:other", "kind": "STATE", "state": "STARTED",
                "detail": {"decision": "RUN", "usage": "SUBMIT"},
            })
            recorder = CliRecorder()
            report = self._run(fixture, recorder, execute=True)
            self.assertEqual(report["status"], "REFUSED")
            self.assertIn("submission_in_flight",
                          {item["code"] for item in report["refusals"]})
            self.assertEqual(recorder.calls, [])

    def test_the_entry_point_takes_no_free_flags(self):
        """Only --decision-id, --execute and --report exist; nothing is passed through."""
        for argv in (["--decision-id", "DEC:x", "--publish-weights"],
                     ["--decision-id", "DEC:x", "--extra-flag", "value"],
                     ["--decision-id", "DEC:x", "--", "--publish-weights"]):
            with self.subTest(argv=argv):
                noise = io.StringIO()
                with contextlib.redirect_stderr(noise):
                    with self.assertRaises(SystemExit) as caught:
                        S.main(argv)
                self.assertEqual(caught.exception.code, 2)

    # -- helpers -------------------------------------------------------------
    def _run(self, fixture, recorder, execute=False):
        saved = _patched(_load_decide=lambda: fixture["decide"],
                         _load_action_store=lambda: fixture["store"],
                         _run_cli=recorder)
        try:
            return S.submit(fixture["root"], fixture["decision_id"], execute)
        finally:
            for name, value in saved.items():
                setattr(S, name, value)


class LoadBearingTest(unittest.TestCase):
    """Every negative case must be killed by the check it claims to exercise."""

    def _without(self, module, name):
        saved = module.CHECKS[name]
        module.CHECKS[name] = lambda ctx: []
        self.addCleanup(module.CHECKS.__setitem__, name, saved)

    def test_panel_checks_are_load_bearing(self):
        candidate, reference = _panel_pair("leg-f-e0")
        protocol = _frozen_protocol()

        cases = [
            ("seed_missing", "both_sides_miss"),
            ("duplicate_seed", "duplicate"),
            ("seed_out_of_pool", "contaminated"),
            ("pin", "wrong_pin"),
            ("unknown_scoring", "unknown_scoring"),
            ("challenge_version", "wrong_version"),
            ("control_independence", "not_independent"),
            ("dnf_value", "wrong_dnf"),
            ("roles", "wrong_role"),
        ]
        for check, mutation in cases:
            with self.subTest(check=check):
                cand = json.loads(json.dumps(candidate))
                ref = json.loads(json.dumps(reference))
                if mutation == "both_sides_miss":
                    for panel in (cand, ref):
                        panel["seeds"] = [e for e in panel["seeds"] if e["seed"] != 300]
                elif mutation == "duplicate":
                    cand["seeds"].append(dict(cand["seeds"][0]))
                elif mutation == "contaminated":
                    cand["seeds"].append({"seed": 100, "result": 5.0, "finished": True})
                elif mutation == "wrong_pin":
                    cand["moves"] = ["run ← mv_deadbeefcafe"]
                elif mutation == "unknown_scoring":
                    cand["ranked_by"] = "average finish time of the best 16 of 64 runs"
                elif mutation == "wrong_version":
                    cand["challenge"] = "wheel v1"
                elif mutation == "not_independent":
                    ref["run_id"] = cand["run_id"]
                elif mutation == "wrong_dnf":
                    for entry in ref["seeds"]:
                        if not entry["finished"]:
                            entry["result"] = 20.0
                elif mutation == "wrong_role":
                    # the protocol demands a role that no panel carries
                    protocol = json.loads(json.dumps(protocol))
                    protocol["roles"]["challenger"] = {
                        "role": "challenger", "expected_pin": "mv_000000000000"}
                report = PE.evaluate_panels(protocol, [dict(cand, role="candidate"),
                                                       dict(ref, role="reference")])
                codes = {item["code"] for item in report["refusals"]}
                self.assertNotEqual(codes, set(), f"{check}: the case is not refused")
                self._without(PE, check)
                report = PE.evaluate_panels(protocol, [dict(cand, role="candidate"),
                                                       dict(ref, role="reference")])
                codes = {item["code"] for item in report["refusals"]}
                self.assertNotIn(check, codes,
                                 f"removing {check} did not change the verdict")

    def test_submit_checks_are_load_bearing(self):
        """Each refusal of the controlled entry point is killed by its own check."""
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        cases = [
            # (check name, the refusal it produces, fixture kwargs, mutation)
            ("not_a_pilot", "pilot_cannot_submit",
             {"decision": "PILOT"}, None),
            ("purpose_is_submit", "purpose_not_submit",
             {"purpose": "TRAIN"}, None),
            ("artifact_digests", "artifact_digest_mismatch",
             {}, "program"),
            ("submission_binding", "submission_binding_mismatch",
             {"submission_challenge": ("wheel", 1)}, None),
            ("move_binary_digest", "pin_mismatch",
             {}, "binary"),
            ("evaluation", "evaluation_not_passed",
             {"panels_for": "f-leg"}, None),
            ("basis_settled", "basis_not_settled",
             {}, "unsettled"),
            ("quota", "quota_exhausted",
             {"policy": {"daily_submit_limit": 1}}, "quota"),
            ("publication_approval", "publication_not_approved",
             {"visibility": "public"}, None),
            ("submission_in_flight", "submission_in_flight",
             {}, "in_flight"),
            ("no_prior_attempt", "receipt_locked",
             {}, "prior_attempt"),
        ]
        for check, expected, kwargs, mutation in cases:
            with self.subTest(check=check):
                with tempfile.TemporaryDirectory() as tmp:
                    options = {"panels_for": "passing"}
                    options.update(kwargs)
                    fixture = _build_fixture(Path(tmp), **options)
                    if mutation == "program":
                        program = fixture["root"] / "duck-rl" / "submissions" / \
                            "fixture_label" / "program.json"
                        program.write_text('{"format": "duck-program/2", "start": "run", '
                                           '"changed": true}', encoding="utf-8")
                    elif mutation == "binary":
                        fixture["binary_path"].write_bytes(b"a different binary")
                    elif mutation == "unsettled":
                        fixture["store"]._events[-1]["state"] = "PENDING_SETTLEMENT"
                    elif mutation == "quota":
                        fixture["store"]._events.append({
                            "seq": 9, "at": now, "action_id": "ACT-old",
                            "decision_id": "DEC:other", "kind": "STATE", "state": "SETTLED",
                            "detail": {"decision": "RUN", "usage": "SUBMIT"},
                        })
                    elif mutation == "in_flight":
                        fixture["store"]._events.append({
                            "seq": 9, "at": now, "action_id": "ACT-busy",
                            "decision_id": "DEC:other", "kind": "STATE", "state": "STARTED",
                            "detail": {"decision": "RUN", "usage": "SUBMIT"},
                        })
                    elif mutation == "prior_attempt":
                        fixture["store"]._events.append({
                            "seq": 9, "at": now, "action_id": "ACT-locked",
                            "decision_id": "DEC:wheel:r37:submit-fixture",
                            "kind": "STATE", "state": "PENDING_VERIFY",
                            "detail": {"decision": "RUN", "usage": "SUBMIT"},
                        })
                    codes = self._codes_of(fixture)
                    self.assertIn(expected, codes,
                                  f"{check}: the case is not refused by {expected}")
                    self._without(S, check)
                    codes = self._codes_of(fixture)
                    self.assertNotIn(expected, codes,
                                     f"removing {check} did not change the verdict")

    def _codes_of(self, fixture):
        recorder = CliRecorder()
        saved = _patched(_load_decide=lambda: fixture["decide"],
                         _load_action_store=lambda: fixture["store"],
                         _run_cli=recorder)
        try:
            report = S.submit(fixture["root"], fixture["decision_id"], True)
        finally:
            for name, value in saved.items():
                setattr(S, name, value)
        return {item["code"] for item in report["refusals"]}


class CliSmokeTest(unittest.TestCase):
    """The CLI hands ``submit()`` the repository root, not ``scripts/``.

    Regression pin: with the old ``parents[1]`` the snapshot ran against
    ``scripts/`` and refused ``snapshot_error``/``kb_missing``; with the root
    fixed the refusal happens at the decision layer (the id is simply absent).
    """

    def test_submit_cli_default_root_reaches_the_decision_layer(self):
        proc = subprocess.run(
            [sys.executable, str(HERE / "submit.py"),
             "--decision-id", "DEC:cli-smoke"],
            capture_output=True, text=True, timeout=120)
        self.assertEqual(proc.returncode, 1, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(report["status"], "REFUSED")
        codes = [item["code"] for item in report["refusals"]]
        self.assertEqual(codes, ["decision_not_found"])
        self.assertNotIn("kb_missing", proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
