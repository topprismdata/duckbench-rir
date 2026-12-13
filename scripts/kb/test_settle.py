#!/usr/bin/env python3
"""Tests for ``scripts/kb/settle.py`` (Task 8).

The four plan-mandated scenarios are here by name: ``test_idempotent``, ``test_crash``,
``test_review_debt`` and ``test_denominator``.  Each negative is load-bearing: remove
the check it pins and the test fails.

Run: ``python3.12 scripts/kb/test_settle.py``
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))

import brief  # noqa: E402
import decide  # noqa: E402
import settle  # noqa: E402

ACTION = "ACT-" + "a" * 32
DECISION = "DEC:graph:" + "b" * 16


def _event(kind, state=None, action=ACTION, detail=None, seq=1):
    return {"seq": seq, "at": "2026-12-12T00:00:00+08:00", "action_id": action,
            "decision_id": DECISION, "kind": kind, "state": state,
            "detail": detail or {}}


def _events(*extra, state_events=True):
    base = [_event("RESERVED", "RESERVED", seq=1)]
    if state_events:
        base.append(_event("STARTED", "STARTED", seq=2))
    base.extend(extra)
    return base


def _reading(rid="RES:t8:1", kind="RES", **over):
    base = {"id": rid, "kind": kind, "statement": "the p90 improved by 0.31 s",
            "value": 0.31, "unit": "s", "source_refs": [
                {"kind": "REPOSITORY_FILE", "path": "r37/res.json",
                 "sha256": "0" * 64, "verification": "VERIFIED"}]}
    base.update(over)
    return base


def _evidence(**over):
    base = {"outcome": "SETTLED", "readings": [_reading()],
            "note": "the round settled cleanly"}
    base.update(over)
    return base


class SettleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="settle-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.root = self.tmp / "repo"
        for sub in ("kb/data", "kb/decision-policy", "kb/r7", "sop-package/rules"):
            (self.root / sub).mkdir(parents=True)
        task = {"id": "TASK:duckbench:sprint:v6", "type": "Task", "schema_version": "0.2.0",
                "label": "sprint v6", "recorded_at": "2026-12-01T00:00:00Z",
                "created_by": "fixture", "origin": "NATIVE", "source_refs": [],
                "data": {"challenge_key": "sprint", "task_version": "v6"}}
        decision = {"id": DECISION, "type": "Decision", "schema_version": "0.2.0",
                    "label": "a frozen decision", "recorded_at": "2026-12-02T00:00:00Z",
                    "created_by": "fixture", "origin": "NATIVE", "source_refs": [],
                    "data": {"task_id": "TASK:duckbench:sprint:v6",
                             "decision": "RUN", "purpose": "TRAIN"}}
        self._write("domain", [task, decision])
        for name in ("knowledge", "experiments", "evaluations", "assets", "learning"):
            self._write(name, [])
        self._write("relations", [])
        (self.root / "sop-package" / "manifest.yaml").write_text(
            "methodology:\n  id: constrained-agent-engineering\n", encoding="utf-8")
        self.recorded = []
        self.record_raises = False

    def _write(self, name, rows):
        path = self.root / "kb" / "data" / f"{name}.jsonl"
        path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                        encoding="utf-8")

    def _reader(self, events):
        return lambda root: list(events)

    def _recorder(self, action, state, details, root):
        if self.record_raises:
            self.record_raises = False
            raise RuntimeError("simulated crash between publish and record")
        self.recorded.append((action, state, details))

    def settle(self, evidence, events=None, **kw):
        return settle.settle(self.root, ACTION, evidence,
                             events_reader=self._reader(events or _events()),
                             recorder=self._recorder, **kw)

    def lines(self, name):
        path = self.root / "kb" / "data" / f"{name}.jsonl"
        return [l for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]

    def all_ids(self):
        """Every entity id in the fact layer (a Settlement lands in evaluations)."""
        out = []
        for name in ("domain", "assets", "experiments", "evaluations", "knowledge",
                     "learning"):
            for line in self.lines(name):
                out.append(json.loads(line)["id"])
        return out

    def reading_ids(self):
        return [i for i in self.all_ids() if i.startswith(("RES:", "EV:", "EXP:", "RUN:",
                                                           "CLM:", "CEX:"))]

    # ---------------------------------------------------------------- idempotency
    def test_idempotent(self):
        """The same receipt twice adds no second edge; different content is refused."""
        evidence = _evidence()
        first = self.settle(evidence)
        self.assertEqual(first["status"], "SETTLED")
        knowledge = self.lines("knowledge")
        relations = self.lines("relations")
        readings = self.reading_ids()

        second = self.settle(evidence)
        self.assertEqual(second["status"], "ALREADY_SETTLED")
        self.assertEqual(self.lines("knowledge"), knowledge, "a retry added an entity")
        self.assertEqual(self.lines("relations"), relations, "a retry added an edge")
        self.assertEqual(self.reading_ids(), readings, "a retry added a reading")

        changed = _evidence(note="a different story")
        with self.assertRaises(settle.SettleDenied) as caught:
            self.settle(changed)
        self.assertEqual(caught.exception.reason, "settlement_conflict")

    def test_unknown_action_is_refused(self):
        with self.assertRaises(settle.SettleDenied) as caught:
            settle.settle(self.root, "ACT-missing", _evidence(),
                          events_reader=self._reader(_events()),
                          recorder=self._recorder)
        self.assertEqual(caught.exception.reason, "action_not_found")

    # -------------------------------------------------------------------- crash
    def test_crash(self):
        """A crash after the graph write and before the state write recovers."""
        self.record_raises = True
        with self.assertRaises(RuntimeError):
            self.settle(_evidence())
        # the graph write happened, the state did not
        self.assertIn(settle._settlement_id(ACTION), self.all_ids())
        self.assertEqual(self.recorded, [])

        retry = self.settle(_evidence())
        self.assertEqual(retry["status"], "ALREADY_SETTLED")
        self.assertTrue(retry["recovered"])
        self.assertEqual(len(self.recorded), 1, "the retry must complete the transition")
        self.assertEqual(self.recorded[0][1], "SETTLED")
        # and it must not have published a second time
        self.assertEqual(self.all_ids().count(settle._settlement_id(ACTION)), 1)

    # --------------------------------------------------------------- review debt
    def test_review_debt(self):
        """Standing debt stays open; a voided round without its transcript stays locked;
        a reading-less preparation failure is written off without a fabricated reading."""
        # (a) the standing instance exists in the real graph and settlement never touches it
        real = REPO / "kb" / "data" / "knowledge.jsonl"
        if real.is_file():
            debt = ("DEC:wheel:r37:gpt-round-debt" in real.read_text(encoding="utf-8"))
            if debt:
                before = real.read_bytes()
                self.settle(_evidence())
                self.assertEqual(real.read_bytes(), before,
                                 "settling an unrelated action rewrote the real graph")

        # (b) a voided round whose transcript was never captured stays locked
        void_action = "ACT-" + "9" * 32
        before = self.lines("knowledge")
        blocked = _evidence(outcome="VOID", readings=[],
                            write_off={"reason": "the round was abandoned",
                                       "evidence_ref": "kb/docs/abort.log"},
                            review_debt={"ref": "DEC:wheel:r37:gpt-round-debt",
                                         "pending": True})
        with self.assertRaises(settle.SettleDenied) as caught:
            settle.settle(self.root, void_action, blocked,
                          events_reader=self._reader(
                              [_event("RESERVED", "RESERVED", action=void_action)]),
                          recorder=self._recorder)
        self.assertEqual(caught.exception.reason, "review_debt_locked")
        self.assertEqual(self.lines("knowledge"), before, "a locked round wrote something")

        # supplying the transcript unlocks it
        unlocked = dict(blocked, transcript="the original GPT reply text")
        self.assertEqual(
            settle.settle(self.root, void_action, unlocked,
                          events_reader=self._reader(
                              [_event("RESERVED", "RESERVED", action=void_action)]),
                          recorder=self._recorder)["status"], "SETTLED")

        # (c) a pure preparation failure needs a write-off with evidence and creates
        #     no reading entity
        fresh = "ACT-" + "c" * 32
        evals_before = self.reading_ids()
        failure = {"outcome": "FAILED",
                   "write_off": {"reason": "the environment did not come up",
                                 "evidence_ref": "kb/docs/host.log"}}
        result = settle.settle(self.root, fresh, failure,
                               events_reader=self._reader(
                                   [_event("RESERVED", "RESERVED", action=fresh)]),
                               recorder=self._recorder)
        self.assertEqual(result["outcome"], "FAILED")
        self.assertEqual(result["readings"], [])
        self.assertEqual(self.reading_ids(), evals_before,
                         "a failure fabricated a reading")

        # a failure without a write-off is refused
        with self.assertRaises(settle.SettleDenied) as caught:
            settle.settle(self.root, "ACT-" + "d" * 32, {"outcome": "FAILED"},
                          events_reader=self._reader(
                              [_event("RESERVED", "RESERVED", action="ACT-" + "d" * 32)]),
                          recorder=self._recorder)
        self.assertEqual(caught.exception.reason, "write_off_without_evidence")

    def test_settled_requires_a_reading(self):
        with self.assertRaises(settle.SettleDenied) as caught:
            self.settle(_evidence(readings=[]))
        self.assertEqual(caught.exception.reason, "no_reading_on_settlement")

    def test_unknown_reading_kind_is_refused(self):
        with self.assertRaises(settle.SettleDenied) as caught:
            self.settle(_evidence(readings=[_reading(kind="WAT")]))
        self.assertEqual(caught.exception.reason, "reading_kind_unknown")

    def test_external_advice_needs_r9a(self):
        with self.assertRaises(settle.SettleDenied) as caught:
            self.settle(_evidence(consultation={"summary": "asked GPT",
                                                "disposition": "adopted",
                                                "external_advice": True}))
        self.assertEqual(caught.exception.reason, "r9a_unavailable")
        # with the machine rules present the advice is registered
        (self.root / "sop-package" / "rules" / "R9A-external-advice.yaml").write_text(
            json.dumps({"version": "1.0.0"}), encoding="utf-8")
        self.assertEqual(self.settle(_evidence(consultation={
            "summary": "asked GPT", "disposition": "adopted",
            "external_advice": True}))["status"], "SETTLED")

    # ------------------------------------------------------------------ negative
    def test_negative_results_are_preserved(self):
        evidence = _evidence(readings=[
            _reading(),
            _reading(rid="CEX:t8:1", kind="CEX", statement="the m1 route regressed",
                     negative=True),
        ])
        result = self.settle(evidence)
        self.assertEqual(result["status"], "SETTLED")
        self.assertIn("CEX:t8:1", result["readings"])
        rels = [json.loads(l) for l in self.lines("relations")]
        self.assertTrue(any(r["relation"] == "RECORDED_NEGATIVE" and r["to"] == "CEX:t8:1"
                            for r in rels), "the negative result lost its edge")

    def test_supersession_keeps_the_old_record(self):
        self._write("knowledge", [
            {"id": "CLM:t8:old", "type": "Claim", "schema_version": "0.2.0",
             "label": "an earlier claim", "recorded_at": "2026-11-01T00:00:00Z",
             "created_by": "fixture", "origin": "NATIVE", "source_refs": [],
             "data": {"statement": "the earlier claim"}}])
        evidence = _evidence(readings=[
            _reading(rid="CLM:t8:new", kind="CLM", statement="the claim, corrected",
                     supersedes="CLM:t8:old")])
        self.assertEqual(self.settle(evidence)["status"], "SETTLED")
        ids = [json.loads(l)["id"] for l in self.lines("knowledge")]
        self.assertIn("CLM:t8:old", ids, "supersession deleted the earlier claim")
        self.assertIn("CLM:t8:new", ids)
        rels = [json.loads(l) for l in self.lines("relations")]
        self.assertTrue(any(r["relation"] == "SUPERSEDES" and r["from"] == "CLM:t8:new"
                            and r["to"] == "CLM:t8:old" for r in rels))

    # --------------------------------------------------------------- denominator
    def test_denominator(self):
        """Rejects, unsettled, failed and zero-sample are distinguishable, never merged."""
        other = "ACT-" + "e" * 32
        events = _events() + [
            _event("REJECTED", None, action=None, detail={"reason": "no permit"}, seq=3),
            _event("RESERVED", "RESERVED", action=other, seq=4),
        ]
        self.settle(_evidence(), events=events)
        settle.settle(self.root, "ACT-" + "f" * 32,
                      {"outcome": "FAILED", "write_off": {"reason": "host down",
                                                          "evidence_ref": "kb/docs/host.log"}},
                      events_reader=self._reader(
                          [_event("RESERVED", "RESERVED", action="ACT-" + "f" * 32)]),
                      recorder=self._recorder)

        cov = settle.coverage(self.root, events_reader=self._reader(events))
        self.assertEqual(cov["stages"]["REQUESTED"], 2)
        self.assertEqual(cov["stages"]["REAL_STARTED"], 1)
        self.assertEqual(cov["stages"]["SETTLED"], 2)
        self.assertEqual(cov["buckets"]["rejected"], 1)
        self.assertEqual(cov["buckets"]["unsettled"], 1)
        self.assertEqual(cov["buckets"]["failed"], 1)
        self.assertEqual(cov["buckets"]["zero_sample"], 1)
        # the buckets are exclusive by kind; none of them is folded into SETTLED
        self.assertIn(other, cov["detail"]["unsettled_actions"])
        self.assertIn("ACT-" + "f" * 32, cov["detail"]["zero_sample_actions"])
        self.assertIn("success rate", cov["note"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
