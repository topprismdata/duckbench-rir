#!/usr/bin/env python3.12
"""Tests for the decision freezer and the scoped permission check (SDD Task 3).

Covers the task-3 acceptance criteria:

* ``test_recheck``  -- the freezer and the permission check refuse a decision
  that omits the strongest counter-evidence, carries an empty impact, has an
  edge set that does not match its citations, edits a pre-launch record to
  masquerade as a frozen one, trusts a hand-written PASS, ignores new
  counter-evidence or a changed configuration -- while writing the decision
  itself or an unrelated record does not invalidate it.
* ``test_pilot``   -- R8-P: the nine preflight fields, the 15-minute boundary,
  the over-budget case, the split-numbering dodge, an expired approval, a
  self-approval, a substituted signature principal, a missing key and a
  cross-purpose signature.
* ``test_publish`` -- the transactional write: a reader meets an unfinished
  transaction and refuses, and the recovery validates the old and the new
  digests.

Run:  python3.12 scripts/kb/test_decide.py
"""
from __future__ import annotations

import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import approval  # noqa: E402
import decide  # noqa: E402

TASK = "TASK:duckbench:sprint:v1"
OBS = "OBS:sprint:clean"
EXC = "EXC:sprint:eval-noise"
LEGACY_DEC = "DEC:legacy:sprint:old"
PLAN = "PLAN:sprint:v1"
HYPOTHESIS = "HYP:sprint:m1"

CLEAN_DOC = b"# clean measurement\n\nthe observation this record points at\n"
CLEAN_SHA = decide.sha256_bytes(CLEAN_DOC)

R8P_PURPOSE = "R8-P-EXCEPTION"


def _ent(eid, etype, label, recorded, data, refs=None):
    return {
        "id": eid,
        "type": etype,
        "schema_version": "0.2.0",
        "label": label,
        "recorded_at": recorded,
        "created_by": "test",
        "origin": "NATIVE",
        "source_refs": refs if refs is not None else [],
        "data": data,
    }


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat()


class Fixture:
    """A hermetic repository root with one task, one observation, one exclusion."""

    def __init__(self, tmp: Path):
        self.root = tmp
        (tmp / "kb" / "data").mkdir(parents=True)
        (tmp / "kb" / "decision-policy").mkdir(parents=True)
        (tmp / "kb" / "docs").mkdir(parents=True)
        (tmp / "sop-package" / "rules").mkdir(parents=True)
        (tmp / "kb" / "docs" / "clean.md").write_bytes(CLEAN_DOC)

        (tmp / "sop-package" / "manifest.yaml").write_text(
            "methodology:\n  id: constrained-agent-engineering\n", encoding="utf-8")
        for rule in ("R-graph-decisions.yaml", "R8P-screening-pilot.yaml"):
            shutil.copyfile(REPO / "sop-package" / "rules" / rule,
                            tmp / "sop-package" / "rules" / rule)

        (tmp / "kb" / "decision-policy" / "reviews.jsonl").write_text("", encoding="utf-8")
        (tmp / "kb" / "decision-policy" / "time-corrections.json").write_text(
            json.dumps({"convention": "test", "entries": []}), encoding="utf-8")

        domain = [
            _ent(TASK, "Task", "sprint v1", "2026-12-01T00:00:00Z",
                 {"challenge_key": "sprint", "task_version": "v1",
                  "objective": "measure the sprint mechanism", "task_mode": "TRAIN"}),
            _ent("SCP:sprint:v1", "Scope", "sprint scope", "2026-12-01T00:00:00Z",
                 {"task_ref": TASK, "conditions": {"world": "sprint"}}),
            _ent(LEGACY_DEC, "Decision", "a pre-launch decision", "2026-11-20T00:00:00Z",
                 {"statement": "old record", "decided_at": "2026-11-20T00:00:00Z",
                  "authority": "gpt"}),
        ]
        knowledge = [
            _ent(OBS, "Observation", "clean measurement", "2026-12-01T00:00:00Z",
                 {"task_ref": TASK, "observed_at": "2026-12-01T00:00:00Z", "value": 1.23,
                  "statement": "the p90 of the reference run",
                  "source_refs": [{"kind": "REPOSITORY_FILE", "path": "kb/docs/clean.md",
                                   "sha256": CLEAN_SHA, "verification": "VERIFIED"}]},
                 [{"kind": "REPOSITORY_FILE", "path": "kb/docs/clean.md",
                   "sha256": CLEAN_SHA, "verification": "VERIFIED"}]),
            _ent(EXC, "Exclusion", "eval noise", "2026-12-01T00:00:00Z",
                 {"task_ref": TASK, "route": "m1", "reason_ref": OBS,
                  "reopen_condition": "a noise floor below 0.01 s is measured",
                  "statement": "the evaluation noise hides the effect"}),
        ]
        self._write("domain", domain)
        for name in ("assets", "experiments", "evaluations", "learning"):
            self._write(name, [])
        self._write("knowledge", knowledge)
        self._write("relations", [])
        # the pre-launch registry: the fixture's legacy decision is frozen here
        decide._legacy_write(tmp)

    def _write(self, name, rows):
        path = self.root / "kb" / "data" / f"{name}.jsonl"
        path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                        encoding="utf-8")

    def append(self, name, rows):
        path = self.root / "kb" / "data" / f"{name}.jsonl"
        with open(path, "a", encoding="utf-8") as fh:
            for row in rows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    def read(self, name):
        path = self.root / "kb" / "data" / f"{name}.jsonl"
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
                if line.strip()]

    def snapshot_id(self):
        return decide.snapshot(self.root)["snapshot_id"]


def owner_plan_state(root: Path, plans: dict) -> Path:
    """the OWNER-side plan registry (plan-budgets.json in the owner state dir)."""
    state = root / "owner-state"
    state.mkdir(parents=True, exist_ok=True)
    (state / "plan-budgets.json").write_text(
        json.dumps({"plans": plans}, indent=2) + "\n", encoding="utf-8")
    return state


def proposal(**over):
    base = {
        "task_id": TASK,
        "purpose": "TRAIN",
        "decision": "RUN",
        "evidence_refs": [OBS],
        "invocation": {"mechanism": "m1", "control": "c1", "seed": 202,
                       "plan_id": PLAN, "hypothesis_id": HYPOTHESIS},
        "statement": "run the m1 mechanism on the sprint task",
        "hypothesis": "the m1 mechanism still helps after the noise floor",
        "expected_observation": "the p90 improves by more than the noise floor",
        "round_plan": {"baseline_ref": OBS, "baseline": 1.23, "metric": "p90_s",
                       "direction": "lower", "min_gain": 0.01, "confirm_seeds": [5, 6],
                       "change": {"m1": ["off", "on"]}},
        "disconfirming_condition": "the p90 does not move beyond the noise floor",
        "alternatives": ["hold the current recipe and spend no budget"],
        "stop_condition": "stop after 30 minutes or at the first clean evaluation",
        "budget": {"minutes": 30, "plan_budget_minutes": 120},
        "risk_checks": ["the noise floor is re-measured before the comparison"],
        "owner": "agent-1",
        "control": "c1",
        "scope": "SCP:sprint:v1",
        "evidence_dispositions": [
            {"id": OBS,
             "impact": "sets the mechanism choice: the measurement is the baseline "
                       "the new arm has to beat",
             "disposition": "ACCEPTED"},
            {"id": EXC,
             "impact": "the noise floor is re-measured first, so a difference below "
                       "0.01 s is not read as an effect",
             "disposition": "CONDITIONAL"},
        ],
        "strongest_counter": EXC,
    }
    base.update(over)
    return base


def prospective(decision: str = "RUN", arm: str = "framework", **over) -> dict:
    """a well-formed F1b prospective audit block (decision-time record)."""
    base = {
        "arm": arm,
        "task_environment": "sprint / duck-rl kit, seeds 8-39, TS gate v2.1",
        "retrieval": {"query_status": "OK", "cutoff": "2026-12-18T00:00:00+08:00",
                      "snapshot_id": "sha256:abc", "conflicts": [], "evidence_gaps": [],
                      "pending_exclusions": [], "reopen_conditions": []},
        "sop_version": "methodology-sop 2026-12-18" if arm == "framework" else None,
        "decision": decision,
        "alternatives": ["hold the current recipe and spend no budget"],
        "expected": "the p90 improves by more than the noise floor",
        "uncertainties": ["the noise floor rests on 16 seeds"],
        "budget": {"minutes": 30},
        "stop_condition": "stop after 30 minutes or at the first clean evaluation",
    }
    base.update(over)
    return base


class DecisionTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.fx = Fixture(self.root)
        self.state = owner_plan_state(self.root, {PLAN: {"budget_minutes": 120}})
        self._orig_state_dir = approval.state_dir
        approval.state_dir = lambda: self.state
        self.addCleanup(self._restore)

    def _restore(self):
        approval.state_dir = self._orig_state_dir

    def tearDown(self):
        self._tmp.cleanup()

    # -- helpers ----------------------------------------------------------
    def freeze_ok(self, **over):
        return decide.freeze(self.root, proposal(**over))

    def assertDenied(self, reason, fn, *args, **kwargs):
        with self.assertRaises(decide.DecisionDenied) as ctx:
            fn(*args, **kwargs)
        self.assertEqual(ctx.exception.reason, reason,
                         f"expected {reason}, got {ctx.exception.reason}: {ctx.exception}")
        return ctx.exception

    def test_freeze_writes_decision_edges_and_brief(self):
        dec_id = self.freeze_ok()
        self.assertTrue(dec_id.startswith("DEC:graph:"))
        decisions = [e for e in self.fx.read("knowledge") if e["type"] == "Decision"]
        frozen = [e for e in decisions if e["id"] == dec_id]
        self.assertEqual(len(frozen), 1)
        data = frozen[0]["data"]
        self.assertEqual(data["scheme"], decide.SCHEME)
        self.assertTrue(data["authorized"])
        self.assertEqual(data["positive_refs"], [OBS])
        self.assertEqual(sorted(data["counter_refs"]), [EXC])
        self.assertTrue(data["brief_snapshot"]["digest"])
        self.assertTrue(data["fingerprint"]["value"])
        edges = [e for e in self.fx.read("relations")
                 if e["from"] == dec_id and e["relation"] == "DEPENDS_ON"]
        self.assertEqual([e["to"] for e in edges], [OBS])

    def test_verify_authorizes_the_frozen_decision(self):
        dec_id = self.freeze_ok()
        auth = decide.verify(self.root, dec_id, proposal()["invocation"])
        self.assertTrue(auth["authorized"])
        self.assertEqual(auth["decision_id"], dec_id)
        self.assertEqual(auth["evidence"], [OBS])
        self.assertEqual(sorted(auth["counter"]), [EXC])

    def test_round_plan_must_make_a_falsifiable_paired_comparison(self):
        plan = proposal()["round_plan"]
        for fault in (None, {}, {"baseline_ref": EXC}, {"baseline": 99}, {"min_gain": 0},
                      {"min_gain": True}, {"baseline": float("nan")}, {"metric": " "},
                      {"direction": "either"}, {"confirm_seeds": []},
                      {"confirm_seeds": [5, 5]}, {"confirm_seeds": [False]},
                      {"change": {"a": [1, 2], "b": [2, 3]}}, {"change": {"a": [1, 1]}}):
            with self.subTest(fault=fault):
                self.assertDenied("round_plan_invalid", self.freeze_ok,
                                  round_plan=(dict(plan, **fault) if fault else fault))
        self.assertFalse(any(e["type"] == "Decision" for e in self.fx.read("knowledge")))

    def test_training_seed_selection_must_not_touch_confirmation(self):
        for seeds in ("3-5", "1,6", "unknown", "6-3"):
            with self.subTest(seeds=seeds):
                inv = dict(proposal()["invocation"], effective={"ts_seeds": seeds})
                self.assertDenied("round_plan_invalid", self.freeze_ok, invocation=inv)

    def test_training_cannot_use_another_tasks_evidence(self):
        inv = dict(proposal()["invocation"], effective={"eval_challenge": "wheel"})
        self.assertDenied("round_plan_invalid", self.freeze_ok, invocation=inv)

    def test_higher_is_better_screening_metric(self):
        plan = dict(proposal()["round_plan"], metric="speed_m_s", direction="higher")
        dec_id = self.freeze_ok(round_plan=plan)
        result = decide.verify(self.root, dec_id, proposal()["invocation"])
        self.assertEqual(result["round_plan"], dict(plan, control="c1"))

    def test_round_plan_cannot_be_relaxed_after_freeze(self):
        dec_id = self.freeze_ok()
        rows = self.fx.read("knowledge")
        next(e for e in rows if e["id"] == dec_id)["data"]["round_plan"]["min_gain"] = 0.001
        self.fx._write("knowledge", rows)
        self.assertDenied("fingerprint_mismatch", decide.verify, self.root, dec_id,
                          proposal()["invocation"])

    # -- test_recheck -----------------------------------------------------
    def test_recheck(self):
        # 1. the strongest counter-evidence may not be left out
        dec_id = self.freeze_ok()
        without = proposal()
        without["evidence_dispositions"] = [
            d for d in without["evidence_dispositions"] if d["id"] != EXC]
        self.assertDenied("counter_evidence_not_disposed", decide.freeze, self.root, without)
        unnamed = proposal()
        unnamed.pop("strongest_counter")
        self.assertDenied("strongest_counter_missing", decide.freeze, self.root, unnamed)

        # 2. an id without a concrete impact is not a disposition
        empty = proposal()
        empty["evidence_dispositions"] = [
            {"id": OBS, "impact": "   ", "disposition": "ACCEPTED"},
            {"id": EXC, "impact": "handled", "disposition": "CONDITIONAL"}]
        self.assertDenied("disposition_without_impact", decide.freeze, self.root, empty)

        # 3. the positive edge set must equal the certified citations
        rel = self.fx.read("relations")
        rel.append({"from": dec_id, "relation": "DEPENDS_ON", "to": EXC})
        self.fx._write("relations", rel)
        self.assertDenied("positive_edge_set_mismatch", decide.verify, self.root, dec_id,
                          proposal()["invocation"])
        rel = [e for e in rel if e.get("to") != EXC]
        self.fx._write("relations", rel)

        # 4. a pre-launch record may not be edited to masquerade as a frozen one
        self.assertDenied("legacy_decision_never_authorizes", decide.verify, self.root,
                          LEGACY_DEC, proposal()["invocation"])
        domain = self.fx.read("domain")
        for row in domain:
            if row["id"] == LEGACY_DEC:
                row["data"]["scheme"] = decide.SCHEME
                row["data"]["authorized"] = True
        self.fx._write("domain", domain)
        self.assertDenied("legacy_record_modified", decide.verify, self.root, LEGACY_DEC,
                          proposal()["invocation"])

        # 5. a hand-written PASS is never taken as evidence
        lying = proposal(eligibility_verdict="PASS")
        lying["evidence_refs"] = [EXC]
        lying["evidence_dispositions"] = [
            {"id": EXC, "impact": "claimed to be positive", "disposition": "ACCEPTED"}]
        self.assertDenied("hand_written_eligibility_contradicted", decide.freeze,
                          self.root, lying)

        # 6. new counter-evidence invalidates the frozen decision
        cex = _ent("CEX:sprint:new", "Counterexample", "late counterexample",
                   _iso(datetime.now(timezone.utc)),
                   {"task_ref": TASK, "observed_at": _iso(datetime.now(timezone.utc)),
                    "statement": "the effect disappears under the noise floor",
                    "refutes": OBS})
        decide.publish(self.root, self.fx.snapshot_id(), [cex],
                       [{"from": "CEX:sprint:new", "relation": "REFUTES", "to": OBS}])
        self.assertDenied("evidence_set_changed", decide.verify, self.root, dec_id,
                          proposal()["invocation"])

    def test_new_counter_evidence_invalidates_the_decision(self):
        # a new exclusion on the same route: the certified evidence is
        # unchanged, but the decision no longer covers every counter-evidence
        dec_id = self.freeze_ok()
        exclusion = _ent("EXC:sprint:later", "Exclusion", "a later exclusion",
                         _iso(datetime.now(timezone.utc)),
                         {"task_ref": TASK, "route": "m1", "reason_ref": OBS,
                          "statement": "a later exclusion of the same route",
                          "reopen_condition": "a noise floor below 0.005 s is measured"})
        decide.publish(self.root, self.fx.snapshot_id(), [exclusion], [])
        self.assertDenied("counter_evidence_changed", decide.verify, self.root, dec_id,
                          proposal()["invocation"])

    def test_recheck_refuses_a_changed_configuration(self):
        dec_id = self.freeze_ok()
        changed = dict(proposal()["invocation"])
        changed["seed"] = 999
        self.assertDenied("configuration_drift", decide.verify, self.root, dec_id, changed)

    def test_a_changed_rule_file_invalidates_the_decision(self):
        # the rule version is part of the fingerprint: a rule that moved under
        # the decision needs a new decision
        dec_id = self.freeze_ok()
        rules = self.root / "sop-package" / "rules" / "R-graph-decisions.yaml"
        doc = json.loads(rules.read_text(encoding="utf-8"))
        doc["description"] = doc["description"] + " (edited after the freeze)"
        rules.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        self.assertDenied("fingerprint_mismatch", decide.verify, self.root, dec_id,
                          proposal()["invocation"])

    def test_an_edited_frozen_record_invalidates_the_decision(self):
        dec_id = self.freeze_ok()
        knowledge = self.fx.read("knowledge")
        for row in knowledge:
            if row["id"] == dec_id:
                row["data"]["hypothesis"] = "an edited hypothesis"
        self.fx._write("knowledge", knowledge)
        self.assertDenied("fingerprint_mismatch", decide.verify, self.root, dec_id,
                          proposal()["invocation"])

    def test_writing_itself_and_unrelated_records_do_not_invalidate(self):
        dec_id = self.freeze_ok()
        # the decision itself is already in the graph: the permission holds
        self.assertTrue(decide.verify(self.root, dec_id, proposal()["invocation"])["authorized"])
        # an unrelated record (another measurement of the same task) does not
        unrelated = _ent("OBS:sprint:other", "Observation", "another measurement",
                         "2026-12-02T00:00:00Z",
                         {"task_ref": TASK, "observed_at": "2026-12-02T00:00:00Z", "value": 2.0,
                          "statement": "another measurement of the same task",
                          "source_refs": [{"kind": "REPOSITORY_FILE", "path": "kb/docs/clean.md",
                                           "sha256": CLEAN_SHA, "verification": "VERIFIED"}]},
                         [{"kind": "REPOSITORY_FILE", "path": "kb/docs/clean.md",
                           "sha256": CLEAN_SHA, "verification": "VERIFIED"}])
        decide.publish(self.root, self.fx.snapshot_id(), [unrelated], [])
        self.assertTrue(decide.verify(self.root, dec_id, proposal()["invocation"])["authorized"])

    def test_defer_and_reject_do_not_authorize(self):
        dec_id = self.freeze_ok(decision="DEFER")
        self.assertDenied("decision_authorizes_nothing", decide.verify, self.root, dec_id,
                          proposal()["invocation"])

    # -- the write path ---------------------------------------------------
    def test_publish_refuses_a_moved_graph(self):
        self.assertDenied("snapshot_mismatch", decide.publish, self.root, "not-the-snapshot",
                          [], [])

    def test_reader_refuses_an_unfinished_transaction(self):
        dec_id = self.freeze_ok()
        marker = self.root / ".runtime" / "graph-publishing"
        marker.write_text(json.dumps({"txid": "x", "staged_dir": "staging/x", "files": {}}),
                          encoding="utf-8")
        self.assertDenied("graph_publish_in_progress", decide.verify, self.root, dec_id,
                          proposal()["invocation"])

    def test_recovery_finishes_an_unfinished_transaction(self):
        # simulate a crash between the marker and the replacement
        record = _ent("OBS:sprint:crashed", "Observation", "crashed write",
                      "2026-12-02T00:00:00Z",
                      {"task_ref": TASK, "observed_at": "2026-12-02T00:00:00Z"})
        staged = self.root / ".runtime" / "staging" / "tx1" / "kb" / "data" / "knowledge.jsonl"
        staged.parent.mkdir(parents=True, exist_ok=True)
        old = (self.root / "kb" / "data" / "knowledge.jsonl").read_bytes()
        new = old + (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8")
        staged.write_bytes(new)
        (self.root / ".runtime" / "graph-publishing").write_text(
            json.dumps({"txid": "tx1", "staged_dir": ".runtime/staging/tx1",
                        "files": {"kb/data/knowledge.jsonl": {
                            "old_sha256": decide.sha256_bytes(old),
                            "new_sha256": decide.sha256_bytes(new)}}}), encoding="utf-8")
        decide.publish(self.root, "", [], [])
        self.assertIsNone(decide.pending_transaction(self.root))
        self.assertIn("OBS:sprint:crashed", [e["id"] for e in self.fx.read("knowledge")])

    def test_publish_writes_several_records_at_once(self):
        records = [
            _ent("OBS:sprint:one", "Observation", "first", "2026-12-02T00:00:00Z",
                 {"task_ref": TASK, "observed_at": "2026-12-02T00:00:00Z"}),
            _ent("OBS:sprint:two", "Observation", "second", "2026-12-02T00:00:00Z",
                 {"task_ref": TASK, "observed_at": "2026-12-02T00:00:00Z"}),
        ]
        edges = [{"from": "OBS:sprint:one", "relation": "DEPENDS_ON", "to": "OBS:sprint:two"}]
        decide.publish(self.root, self.fx.snapshot_id(), records, edges)
        ids = [e["id"] for e in self.fx.read("knowledge")]
        self.assertIn("OBS:sprint:one", ids)
        self.assertIn("OBS:sprint:two", ids)
        self.assertEqual(len(ids), len(set(ids)), "a record was written twice")
        self.assertEqual([e["from"] for e in self.fx.read("relations")], ["OBS:sprint:one"])

    def test_publish_refuses_to_rewrite_a_frozen_record(self):
        dec_id = self.freeze_ok()
        entity = [e for e in self.fx.read("knowledge") if e["id"] == dec_id][0]
        entity["data"]["statement"] = "rewritten"
        self.assertDenied("immutable_record", decide.publish, self.root,
                          self.fx.snapshot_id(), [entity], [])

    # -- the frozen permit binding (Task 4 consumes it verbatim) ----------
    def frozen_record(self, dec_id):
        return [e for e in self.fx.read("knowledge") if e["id"] == dec_id][0]

    def test_verify_returns_the_frozen_authorization_block(self):
        dec_id = self.freeze_ok()
        auth = decide.verify(self.root, dec_id, proposal()["invocation"])
        self.assertEqual(auth["authorization"], {
            "decision_id": dec_id,
            "decision": "RUN",
            "purpose": "TRAIN",
            "task_id": TASK,
            "hypothesis_id": HYPOTHESIS,
            "plan_id": PLAN,
            "budget_minutes": 30.0,
            "plan_budget_minutes": 120.0,
        })

    def test_verify_refuses_a_record_without_the_authorization_block(self):
        dec_id = self.freeze_ok()
        record = copy.deepcopy(self.frozen_record(dec_id))
        record["id"] = "DEC:graph:hand-written"
        del record["data"]["invocation"]["plan_id"]
        self.fx.append("knowledge", [record])
        self.assertDenied("authorization_incomplete", decide.verify, self.root,
                          "DEC:graph:hand-written", proposal()["invocation"])

    def test_a_run_without_a_plan_id_is_refused_at_freeze(self):
        invocation = dict(proposal()["invocation"])
        del invocation["plan_id"]
        self.assertDenied("authorization_incomplete", decide.freeze, self.root,
                          proposal(invocation=invocation))

    def test_a_run_without_a_hypothesis_id_is_refused_at_freeze(self):
        invocation = dict(proposal()["invocation"])
        del invocation["hypothesis_id"]
        self.assertDenied("authorization_incomplete", decide.freeze, self.root,
                          proposal(invocation=invocation))

    def test_the_plan_ceiling_is_the_owner_number_not_the_request_number(self):
        self.assertDenied(
            "plan_budget_mismatch", decide.freeze, self.root,
            proposal(budget={"minutes": 30, "plan_budget_minutes": 90}))

    def test_a_plan_the_owner_never_registered_is_refused(self):
        invocation = dict(proposal()["invocation"], plan_id="PLAN:unregistered")
        self.assertDenied("plan_budget_unknown", decide.freeze, self.root,
                          proposal(invocation=invocation))

    def test_the_frozen_record_marks_asserted_and_computed_fields(self):
        dec_id = self.freeze_ok()
        provenance = self.frozen_record(dec_id)["data"]["provenance"]
        self.assertEqual(provenance["asserted_by"], "proposer")
        self.assertIsNone(provenance["independent_review"])
        self.assertIn("hypothesis", provenance["asserted_fields"])
        self.assertIn("fingerprint", provenance["computed_fields"])
        self.assertNotIn("hypothesis", provenance["computed_fields"])
        self.assertNotIn("fingerprint", provenance["asserted_fields"])

    def test_a_claimed_independent_review_is_refused(self):
        self.assertDenied("independent_review_unverifiable", decide.freeze,
                          self.root, proposal(independent_review="gpt-5"))

    def test_overhead_minutes_is_optional_and_excluded_from_fingerprint(self):
        # recording cost never changes what the decision authorizes: an
        # annotated proposal and a plain one hash to the same decision id,
        # and a plain record carries no annotation field at all.
        plain = self.freeze_ok()
        self.assertNotIn("overhead_minutes", self.frozen_record(plain)["data"])
        with tempfile.TemporaryDirectory() as other_tmp:
            other_root = Path(other_tmp)
            fx = Fixture(other_root)
            state = owner_plan_state(other_root, {PLAN: {"budget_minutes": 120}})
            approval.state_dir = lambda: state
            try:
                annotated = decide.freeze(other_root,
                                          proposal(overhead_minutes={"agent_reasoning": 4.0,
                                                                     "human_review": 2.0,
                                                                     "verification": 1.5,
                                                                     "waiting": 0.5}))
                self.assertEqual(annotated, plain)
                rec = [e for e in fx.read("knowledge") if e["id"] == annotated][0]
                self.assertEqual(rec["data"]["overhead_minutes"],
                                 {"agent_reasoning": 4.0, "human_review": 2.0,
                                  "verification": 1.5, "waiting": 0.5, "total": 8.0})
                # self-reported cost is an assertion, never a computed fact
                self.assertIn("overhead_minutes",
                              rec["data"]["provenance"]["asserted_fields"])
                self.assertNotIn("overhead_minutes",
                                 rec["data"]["provenance"]["computed_fields"])
                self.assertTrue(decide.verify(other_root, annotated,
                                              proposal()["invocation"])["authorized"])
            finally:
                approval.state_dir = lambda: self.state

    def test_overhead_minutes_scalar_is_recorded_as_total(self):
        dec_id = self.freeze_ok(overhead_minutes=12)
        self.assertEqual(self.frozen_record(dec_id)["data"]["overhead_minutes"],
                         {"total": 12.0})

    def test_overhead_minutes_baseline_yields_net_incremental(self):
        # P2's second half: deduct the overhead that would have happened anyway
        dec_id = self.freeze_ok(overhead_minutes={
            "agent_reasoning": 3.0, "human_review": 1.0, "verification": 1.0,
            "waiting": 1.0, "no_framework_baseline_minutes": 2.0})
        ov = self.frozen_record(dec_id)["data"]["overhead_minutes"]
        self.assertEqual(ov["total"], 6.0)
        self.assertEqual(ov["no_framework_baseline_minutes"], 2.0)
        self.assertEqual(ov["net_incremental_minutes"], 4.0)

    def test_overhead_minutes_refuses_a_total_contradicting_the_category_sum(self):
        self.assertDenied("overhead_total_mismatch", self.freeze_ok,
                          overhead_minutes={"agent_reasoning": 3.0, "waiting": 1.0,
                                            "total": 9.0})

    def test_overhead_minutes_refuses_malformed_values(self):
        for bad in (True, -1, float("nan"), float("inf"), "12", [1],
                    {"unknown": 1}, {"agent_reasoning": -1}, {"verification": "x"},
                    {"total": -5}, {"waiting": True},
                    {"no_framework_baseline_minutes": -1},
                    {"no_framework_baseline_minutes": "x"},
                    {"no_framework_baseline_minutes": True}):
            with self.subTest(bad=bad):
                self.assertDenied("overhead_minutes_invalid", self.freeze_ok,
                                  overhead_minutes=bad)
                self.assertFalse(any(e["type"] == "Decision" for e in self.fx.read("knowledge")))

    def test_prospective_is_optional_asserted_and_excluded_from_fingerprint(self):
        # F1b harness: the decision-time record is optional, lands in
        # data.prospective, is labelled as an assertion, and never changes the
        # decision id (the audit trail cannot alter what is authorized).
        plain = self.freeze_ok()
        self.assertNotIn("prospective", self.frozen_record(plain)["data"])
        with tempfile.TemporaryDirectory() as other_tmp:
            other_root = Path(other_tmp)
            fx = Fixture(other_root)
            state = owner_plan_state(other_root, {PLAN: {"budget_minutes": 120}})
            approval.state_dir = lambda: state
            try:
                annotated = decide.freeze(other_root, proposal(prospective=prospective()))
                self.assertEqual(annotated, plain)
                rec = [e for e in fx.read("knowledge") if e["id"] == annotated][0]
                self.assertEqual(rec["data"]["prospective"], prospective())
                self.assertIn("prospective", rec["data"]["provenance"]["asserted_fields"])
                self.assertNotIn("prospective", rec["data"]["provenance"]["computed_fields"])
                self.assertTrue(decide.verify(other_root, annotated,
                                              proposal()["invocation"])["authorized"])
            finally:
                approval.state_dir = lambda: self.state

    def test_prospective_no_framework_arm_carries_no_sop_version(self):
        dec_id = self.freeze_ok(prospective=prospective(arm="no_framework"))
        rec = self.frozen_record(dec_id)["data"]["prospective"]
        self.assertEqual(rec["arm"], "no_framework")
        self.assertIsNone(rec["sop_version"])

    def test_prospective_refuses_arm_contradictions(self):
        # a framework-arm record must name the SOP it followed; a no-framework
        # arm must not claim one.  Either way the block contradicts its arm.
        self.assertDenied("prospective_arm_contradiction", self.freeze_ok,
                          prospective=prospective(sop_version=None))
        self.assertDenied("prospective_arm_contradiction", self.freeze_ok,
                          prospective=prospective(arm="no_framework",
                                                  sop_version="methodology-sop 2026-12-18"))
        self.assertFalse(any(e["type"] == "Decision" for e in self.fx.read("knowledge")))

    def test_prospective_refuses_a_decision_that_contradicts_the_record(self):
        self.assertDenied("prospective_decision_mismatch", self.freeze_ok,
                          prospective=prospective(decision="DEFER"))
        self.assertFalse(any(e["type"] == "Decision" for e in self.fx.read("knowledge")))

    def test_prospective_refuses_malformed_values(self):
        good = prospective()
        retrieval = good["retrieval"]
        no_query = dict(retrieval)
        del no_query["query_status"]
        bad_blocks = [
            None, True, "x", [], {},
            {k: v for k, v in good.items() if k != "arm"},
            dict(good, extra=1),
            dict(good, arm="shadow"),
            dict(good, task_environment=" "),
            dict(good, retrieval="x"),
            dict(good, retrieval=no_query),
            dict(good, retrieval=dict(retrieval, extra=1)),
            dict(good, retrieval=dict(retrieval, conflicts="none")),
            dict(good, retrieval=dict(retrieval, query_status="")),
            dict(good, retrieval=dict(retrieval, cutoff=None)),
            dict(good, retrieval=dict(retrieval, snapshot_id=5)),
            dict(good, alternatives=[]),
            dict(good, alternatives="hold"),
            dict(good, alternatives=[" "]),
            dict(good, expected=""),
            dict(good, uncertainties="none"),
            dict(good, uncertainties=[1]),
            dict(good, stop_condition=" "),
            dict(good, budget=-1),
            dict(good, budget="30"),
            dict(good, budget=True),
            dict(good, budget=float("nan")),
            dict(good, budget={}),
            dict(good, budget={"minutes": -1}),
            dict(good, budget={"minutes": "x"}),
            dict(good, budget={"minutes": True}),
        ]
        for bad in bad_blocks:
            with self.subTest(bad=bad):
                self.assertDenied("prospective_invalid", self.freeze_ok, prospective=bad)
                self.assertFalse(any(e["type"] == "Decision" for e in self.fx.read("knowledge")))

    def test_verify_refuses_a_record_that_claims_an_independent_review(self):
        dec_id = self.freeze_ok()
        record = copy.deepcopy(self.frozen_record(dec_id))
        record["id"] = "DEC:graph:review-claim"
        record["data"]["provenance"]["independent_review"] = "owner"
        self.fx.append("knowledge", [record])
        self.assertDenied("independent_review_without_evidence", decide.verify,
                          self.root, "DEC:graph:review-claim",
                          proposal()["invocation"])

    def test_the_frozen_brief_retains_the_item_bodies(self):
        dec_id = self.freeze_ok()
        snapshot = self.frozen_record(dec_id)["data"]["brief_snapshot"]
        self.assertTrue(snapshot["items"])
        for item in snapshot["items"]:
            self.assertIn("data", item)
            self.assertIn("source_refs", item)
        cited = [i for i in snapshot["items"] if i.get("id") == OBS]
        self.assertTrue(cited, "the cited observation is missing from the brief")
        self.assertEqual(cited[0]["source_refs"][0]["sha256"], CLEAN_SHA)

    def test_a_future_freeze_strips_a_nested_brief_snapshot(self):
        """A Decision cited as evidence must not carry its own giant brief snapshot into
        the new record; identity fields survive, the nested item bodies are omitted."""
        report = {"snapshot_id": "snap-inner", "task_id": TASK, "cutoff": "2026-12-01T00:00:00+00:00",
                  "counts": {"entities": 1, "relations": 0},
                  "items": [{"id": OBS, "type": "Observation", "source_refs": [],
                             "data": {"statement": "x",
                                      "brief_snapshot": {"digest": "a" * 64,
                                                         "snapshot_id": "snap-old",
                                                         "task_id": TASK,
                                                         "items": [{"id": "X", "data": {"raw": "body"}}]}}}]}
        brief = decide._frozen_brief(report)
        item = brief["items"][0]
        self.assertTrue(item["data"]["statement"])
        stub = item["data"]["brief_snapshot"]
        self.assertEqual(stub["digest"], "a" * 64)
        self.assertEqual(stub["snapshot_id"], "snap-old")
        self.assertNotIn("items", stub)
        self.assertIn("_omitted", stub)
        self.assertTrue(brief["digest"])
        # the retained record is independently verifiable: dropping both digest fields
        # and re-hashing must reproduce digest_retained
        retained = {k: v for k, v in brief.items() if k not in ("digest", "digest_retained")}
        self.assertEqual(brief["digest_retained"], decide.canonical_sha256(retained))

    # -- the append-only anchor and the legacy registry -------------------
    def test_the_anchor_catches_a_fingerprint_rewritten_with_the_record(self):
        dec_id = self.freeze_ok()
        # the record is untouched: its stored fingerprint still matches the
        # recomputation.  Only the append-only anchor is rewritten, which is
        # exactly what an editor of the record cannot do undetected.
        (self.root / "kb" / "decision-policy" / "registry.jsonl").write_text(
            json.dumps({"decision_id": dec_id, "fingerprint": "0" * 64}) + "\n",
            encoding="utf-8")
        self.assertDenied("fingerprint_anchor_mismatch", decide.verify, self.root,
                          dec_id, proposal()["invocation"])

    def test_a_post_launch_record_without_an_anchor_is_refused(self):
        dec_id = self.freeze_ok()
        (self.root / "kb" / "decision-policy" / "registry.jsonl").write_text(
            "", encoding="utf-8")
        self.assertDenied("decision_not_anchored", decide.verify, self.root, dec_id,
                          proposal()["invocation"])

    def test_legacy_write_never_demotes_a_frozen_decision(self):
        dec_id = self.freeze_ok()
        doc = decide._legacy_write(self.root, force=True)
        self.assertNotIn(dec_id, doc["pre_launch_ids"])
        self.assertIn(dec_id, doc["post_launch_excluded"])

    def test_legacy_write_refuses_an_overwrite_after_the_first_freeze(self):
        self.assertDenied("legacy_registry_frozen", decide._legacy_write, self.root)


class PilotTest(unittest.TestCase):
    """R8-P: the controlled screening pilot."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.fx = Fixture(self.root)
        self.state = self.root / "owner-state"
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
            "plan-sprint-r6": {"budget_minutes": 60},
        }}), encoding="utf-8")
        self._orig_state_dir = approval.state_dir
        approval.state_dir = lambda: self.state
        self.addCleanup(self._restore)

    def _restore(self):
        approval.state_dir = self._orig_state_dir

    # -- helpers ----------------------------------------------------------
    def pilot_block(self, **over):
        pilot = {
            "hypothesis_id": "H-R2",
            "canonical_hypothesis_id": "H-R2",
            "plan_id": "plan-sprint-r6",
            "mechanism": "m1",
            "task": TASK,
            "control": "c1",
            "pilot_objective": "measure the noise floor of the first metre",
            "expected_observation": "the noise floor is below 0.01 s",
            "stop_condition": "stop after 15 minutes",
            "maximum_wallclock": 15,
            "allocated_budget": 15,
            "baseline_reference": OBS,
            "decision_owner": "agent-1",
            "independent_approver": "owner",
            "plan_budget_minutes": 60,
            "valid_until": _iso(datetime.now(timezone.utc) + timedelta(hours=2)),
        }
        pilot.update(over)
        return pilot

    def sign(self, pilot, namespace=R8P_PURPOSE, key=None):
        payload = decide.pilot_approval_payload(pilot, namespace)
        raw = self.root / "pilot-payload.json"
        raw.write_bytes(payload)
        key = key or self.key
        sig = raw.with_suffix(".json.sig")
        if sig.exists():
            sig.unlink()
        subprocess.run(["ssh-keygen", "-Y", "sign", "-f", str(key), "-n", namespace,
                        str(raw)], check=True, capture_output=True)
        return sig

    def pilot_base(self, pilot):
        """the frozen 3 -> 4 contract: one decision, one plan."""
        base = proposal(decision="PILOT", pilot=pilot)
        base["invocation"] = dict(base["invocation"],
                                  plan_id=pilot["plan_id"],
                                  hypothesis_id=pilot["canonical_hypothesis_id"])
        # the plan ceiling is owner state: a PILOT does not declare one in the
        # proposal budget at all (the pilot block mirrors the owner number)
        base["budget"] = {"minutes": 30}
        base["evidence_refs"] = []
        base["evidence_dispositions"] = [
            {"id": EXC,
             "impact": "the pilot measures the noise floor the exclusion names",
             "disposition": "CONDITIONAL"}]
        base["strongest_counter"] = EXC
        return base

    def pilot_proposal(self, **over):
        pilot = self.pilot_block(**over)
        pilot["approval_signer"] = pilot.get("independent_approver")
        pilot["request_digest"] = decide.pilot_request_digest(pilot)
        pilot["approval_signature"] = str(self.sign(pilot))
        return self.pilot_base(pilot)

    def assertDenied(self, reason, fn, *args, **kwargs):
        with self.assertRaises(decide.DecisionDenied) as ctx:
            fn(*args, **kwargs)
        self.assertEqual(ctx.exception.reason, reason,
                         f"expected {reason}, got {ctx.exception.reason}: {ctx.exception}")
        return ctx.exception

    # -- the nine preflight fields ---------------------------------------
    def test_pilot_requires_the_nine_preflight_fields(self):
        for field in ("hypothesis_id", "pilot_objective", "expected_observation",
                      "stop_condition", "maximum_wallclock", "allocated_budget",
                      "baseline_reference", "decision_owner", "independent_approver"):
            with self.subTest(field=field):
                pilot = self.pilot_block()
                pilot[field] = ""
                pilot["approval_signer"] = pilot.get("independent_approver")
                pilot["request_digest"] = decide.pilot_request_digest(pilot)
                base = self.pilot_base(pilot)
                self.assertDenied("pilot_preflight_incomplete", decide.freeze, self.root, base)

    def test_pilot_boundary(self):
        # 15 minutes exactly is inside the cap
        pilot = self.pilot_block(maximum_wallclock=15, allocated_budget=15)
        pilot["approval_signer"] = pilot["independent_approver"]
        pilot["request_digest"] = decide.pilot_request_digest(pilot)
        pilot["approval_signature"] = str(self.sign(pilot))
        base = self.pilot_base(pilot)
        decide.freeze(self.root, base)
        # 16 minutes is not
        over = self.pilot_block(maximum_wallclock=16, allocated_budget=20)
        over["approval_signer"] = over["independent_approver"]
        over["request_digest"] = decide.pilot_request_digest(over)
        over["approval_signature"] = str(self.sign(over))
        base = self.pilot_base(over)
        self.assertDenied("pilot_over_cap", decide.freeze, self.root, base)

    def test_pilot_over_budget(self):
        other = self.pilot_block(mechanism="m2")
        approval.record_pilot_consumption({
            "identity": approval.pilot_identity(other),
            "plan_id": "plan-sprint-r6",
            "allocated_minutes": 50,
        }, state=self.state)
        base = self.pilot_proposal(plan_budget_minutes=60)
        self.assertDenied("pilot_over_budget", decide.freeze, self.root, base)

    def test_pilot_quota_survives_renumbering(self):
        approval.record_pilot_consumption({
            "identity": approval.pilot_identity(self.pilot_block()),
            "plan_id": "plan-sprint-r6",
            "allocated_minutes": 15,
        }, state=self.state)
        # the second pilot renumbers itself but keeps the canonical identity
        base = self.pilot_proposal(hypothesis_id="H-R2 pilot 2")
        self.assertDenied("pilot_quota_exhausted", decide.freeze, self.root, base)

    def test_pilot_expired_approval(self):
        base = self.pilot_proposal(
            valid_until=_iso(datetime.now(timezone.utc) - timedelta(hours=1)))
        self.assertDenied("pilot_approval_rejected", decide.freeze, self.root, base)

    def test_pilot_self_approval(self):
        base = self.pilot_proposal(independent_approver="agent-1")
        self.assertDenied("pilot_self_approved", decide.freeze, self.root, base)

    def test_pilot_substituted_signature_principal(self):
        other = self.state / "keys" / "other"
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "other",
                        "-f", str(other)], check=True, capture_output=True)
        pilot = self.pilot_block()
        pilot["approval_signer"] = "owner"
        pilot["request_digest"] = decide.pilot_request_digest(pilot)
        pilot["approval_signature"] = str(self.sign(pilot, key=other))
        base = self.pilot_base(pilot)
        self.assertDenied("pilot_approval_rejected", decide.freeze, self.root, base)

    def test_pilot_without_a_trusted_key(self):
        (self.state / "keys" / "owner.pub").unlink()
        base = self.pilot_proposal()
        self.assertDenied("pilot_approval_rejected", decide.freeze, self.root, base)

    def test_pilot_without_the_owner_state(self):
        approval.state_dir = lambda: self.root / "no-such-state"
        base = self.pilot_proposal()
        self.assertDenied("pilot_state_unavailable", decide.freeze, self.root, base)

    def test_pilot_signature_from_another_purpose(self):
        pilot = self.pilot_block()
        pilot["approval_signer"] = "owner"
        pilot["request_digest"] = decide.pilot_request_digest(pilot)
        pilot["approval_signature"] = str(self.sign(pilot, namespace="SUBMIT"))
        base = self.pilot_base(pilot)
        self.assertDenied("pilot_approval_rejected", decide.freeze, self.root, base)

    def test_pilot_may_not_authorize_a_submission(self):
        base = self.pilot_proposal()
        base["purpose"] = "SUBMIT"
        self.assertDenied("pilot_purpose_invalid", decide.freeze, self.root, base)

    # -- the verified principal, the owner ceiling, the frozen permit ------
    def add_reviewer(self):
        """a second trusted principal, so a signature can come from someone else."""
        reviewer = self.state / "keys" / "reviewer"
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "reviewer",
                        "-f", str(reviewer)], check=True, capture_output=True)
        doc = json.loads((self.state / "trusted-signers.json").read_text(encoding="utf-8"))
        doc["signers"]["reviewer"] = {"public_key_file": "keys/reviewer.pub",
                                      "purposes": [R8P_PURPOSE]}
        (self.state / "trusted-signers.json").write_text(json.dumps(doc), encoding="utf-8")
        return reviewer

    def test_the_declared_approver_must_be_the_verified_principal(self):
        # the request names `owner`; the signature is the reviewer's.  Both are
        # trusted signers, so verification succeeds and the MISMATCH is the fact.
        reviewer = self.add_reviewer()
        pilot = self.pilot_block()          # independent_approver == "owner"
        pilot["request_digest"] = decide.pilot_request_digest(pilot)
        pilot["approval_signature"] = str(self.sign(pilot, key=reviewer))
        self.assertDenied("pilot_approval_subject_mismatch", decide.freeze,
                          self.root, self.pilot_base(pilot))

    def test_self_approval_is_judged_on_the_verified_principal(self):
        # declared approver is the reviewer, but the OWNER signed: the verified
        # principal -- not the declared name -- decides self-approval.
        self.add_reviewer()
        pilot = self.pilot_block(independent_approver="reviewer",
                                 decision_owner="owner")
        pilot["request_digest"] = decide.pilot_request_digest(pilot)
        pilot["approval_signature"] = str(self.sign(pilot, key=self.key))
        self.assertDenied("pilot_self_approved", decide.freeze, self.root,
                          self.pilot_base(pilot))

    def test_the_approval_validity_window_is_capped_by_the_rule(self):
        # the rule's max_validity_minutes is EXECUTED: a two-hour approval
        # under a one-hour ceiling is refused, not merely documented.
        path = self.root / "sop-package" / "rules" / "R8P-screening-pilot.yaml"
        doc = json.loads(path.read_text(encoding="utf-8"))
        doc["approval"]["max_validity_minutes"] = 60
        path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        self.assertDenied("pilot_approval_rejected", decide.freeze, self.root,
                          self.pilot_proposal())

    def test_the_pilot_ceiling_is_the_owner_number(self):
        base = self.pilot_proposal(plan_budget_minutes=90)
        self.assertDenied("pilot_plan_budget_mismatch", decide.freeze, self.root, base)

    def test_a_second_freeze_of_the_same_pilot_is_refused(self):
        decide.freeze(self.root, self.pilot_proposal())
        self.assertDenied("pilot_quota_exhausted", decide.freeze, self.root,
                          self.pilot_proposal(hypothesis_id="H-R2 renumbered"))

    def test_verify_returns_the_pilot_authorization_block(self):
        base = self.pilot_proposal()
        dec_id = decide.freeze(self.root, base)
        auth = decide.verify(self.root, dec_id, base["invocation"])
        self.assertEqual(auth["authorization"], {
            "decision_id": dec_id,
            "decision": "PILOT",
            "purpose": "TRAIN",
            "task_id": TASK,
            "hypothesis_id": "H-R2",          # the CANONICAL id, not the label
            "plan_id": "plan-sprint-r6",
            "budget_minutes": 15.0,
            "plan_budget_minutes": 60.0,
        })


if __name__ == "__main__":
    unittest.main(verbosity=2)
