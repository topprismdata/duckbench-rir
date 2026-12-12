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


def proposal(**over):
    base = {
        "task_id": TASK,
        "purpose": "TRAIN",
        "decision": "RUN",
        "evidence_refs": [OBS],
        "invocation": {"mechanism": "m1", "control": "c1", "seed": 202},
        "statement": "run the m1 mechanism on the sprint task",
        "hypothesis": "the m1 mechanism still helps after the noise floor",
        "expected_observation": "the p90 improves by more than the noise floor",
        "disconfirming_condition": "the p90 does not move beyond the noise floor",
        "alternatives": ["hold the current recipe and spend no budget"],
        "stop_condition": "stop after 30 minutes or at the first clean evaluation",
        "budget": {"minutes": 30},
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


class DecisionTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.fx = Fixture(self.root)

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
                row["data"]["budget"] = {"minutes": 999}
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

    def pilot_proposal(self, **over):
        pilot = self.pilot_block(**over)
        pilot["approval_signer"] = pilot.get("independent_approver")
        pilot["request_digest"] = decide.pilot_request_digest(pilot)
        pilot["approval_signature"] = str(self.sign(pilot))
        base = proposal(decision="PILOT", pilot=pilot)
        base["evidence_refs"] = []
        base["evidence_dispositions"] = [
            {"id": EXC,
             "impact": "the pilot measures the noise floor the exclusion names",
             "disposition": "CONDITIONAL"}]
        base["strongest_counter"] = EXC
        return base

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
                base = proposal(decision="PILOT", pilot=pilot)
                base["evidence_refs"] = []
                base["evidence_dispositions"] = [
                    {"id": EXC, "impact": "measured by the pilot", "disposition": "CONDITIONAL"}]
                base["strongest_counter"] = EXC
                self.assertDenied("pilot_preflight_incomplete", decide.freeze, self.root, base)

    def test_pilot_boundary(self):
        # 15 minutes exactly is inside the cap
        pilot = self.pilot_block(maximum_wallclock=15, allocated_budget=15)
        pilot["approval_signer"] = pilot["independent_approver"]
        pilot["request_digest"] = decide.pilot_request_digest(pilot)
        pilot["approval_signature"] = str(self.sign(pilot))
        base = proposal(decision="PILOT", pilot=pilot)
        base["evidence_refs"] = []
        base["evidence_dispositions"] = [
            {"id": EXC, "impact": "measured by the pilot", "disposition": "CONDITIONAL"}]
        base["strongest_counter"] = EXC
        decide.freeze(self.root, base)
        # 16 minutes is not
        over = self.pilot_block(maximum_wallclock=16, allocated_budget=20)
        over["approval_signer"] = over["independent_approver"]
        over["request_digest"] = decide.pilot_request_digest(over)
        over["approval_signature"] = str(self.sign(over))
        base = proposal(decision="PILOT", pilot=over)
        base["evidence_refs"] = []
        base["evidence_dispositions"] = [
            {"id": EXC, "impact": "measured by the pilot", "disposition": "CONDITIONAL"}]
        base["strongest_counter"] = EXC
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
        base = proposal(decision="PILOT", pilot=pilot)
        base["evidence_refs"] = []
        base["evidence_dispositions"] = [
            {"id": EXC, "impact": "measured by the pilot", "disposition": "CONDITIONAL"}]
        base["strongest_counter"] = EXC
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
        base = proposal(decision="PILOT", pilot=pilot)
        base["evidence_refs"] = []
        base["evidence_dispositions"] = [
            {"id": EXC, "impact": "measured by the pilot", "disposition": "CONDITIONAL"}]
        base["strongest_counter"] = EXC
        self.assertDenied("pilot_approval_rejected", decide.freeze, self.root, base)

    def test_pilot_may_not_authorize_a_submission(self):
        base = self.pilot_proposal()
        base["purpose"] = "SUBMIT"
        self.assertDenied("pilot_purpose_invalid", decide.freeze, self.root, base)


if __name__ == "__main__":
    unittest.main(verbosity=2)
