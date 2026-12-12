#!/usr/bin/env python3.12
"""Tests for R-graph-decisions evidence eligibility (SDD Task 2).

Covers: task-2-brief.md acceptance criteria — point-in-time eligibility
buckets (eligible / adverse / unresolved), chain closure, type/time/refs/
binding/R7/review/I3/exclusion checks, reject-all global gates, partition
exactness, dependency digests, shipped rules file, and a real-graph smoke.

All tests are hermetic except test_real_graph_smoke, which reads the
checked-in graph read-only.
"""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]  # repo root
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from eligibility import assess, canonical_sha256  # noqa: E402

AT = "2026-12-12T12:00:00+08:00"
CUTOFF = "2026-12-12T00:00:00+08:00"  # == 2026-12-11T16:00:00Z
OLD = "2026-11-01T00:00:00Z"
NEW = "2026-12-11T12:00:00Z"  # <= cutoff, <= at
TASK = "TASK:duckbench:hurdles:v4"

RULES = {
    "rule": "R-graph-decisions",
    "version": "1.0.0",
    "description": "Point-in-time evidence eligibility. JSON subset of YAML.",
    "positive_types": ["Observation", "MetricResult", "Claim"],
    "performance_types": ["LeaderboardSnapshot"],
    "theory_types": ["LiteratureSource"],
    "exclusion_type": "Exclusion",
    "adverse_types": ["Counterexample", "Exclusion"],
    "chain_relations_out": ["DEPENDS_ON", "CONSUMES_KNOWLEDGE"],
    "chain_relations_in": ["SUPPORTS"],
    "invalidating_epistemic_statuses": ["REFUTED", "RETRACTED", "SUPERSEDED", "WITHDRAWN"],
    "positive_epistemic_statuses": ["SUPPORTED"],
    "invalidating_evidence_levels": ["FALSIFIED"],
    "metric_verification_status": "VERIFIED",
    "required_occurrence_fields": {"Observation": ["observed_at"], "LeaderboardSnapshot": ["observed_at"]},
    "context_relations": {"out": ["EVALUATED_ON", "DERIVES_FROM"], "in": ["PRODUCES"]},
    # A Claim carries its own epistemic status and must record one; a measured
    # Observation / MetricResult carries no such field -- its usability is
    # expressed by observed_at, verification_status and a verifiable source.
    "status_required_types": ["Claim"],
    "r7": {
        "verification_events_file": "kb/r7/verification-events.jsonl",
        "replay_events_file": "kb/r7/replay-events.jsonl",
        "correction_plan_file": "kb/r7/correction-plan.json",
    },
    "policy": {
        "reviews_file": "kb/decision-policy/reviews.jsonl",
        "time_corrections_file": "kb/decision-policy/time-corrections.json",
    },
}
RULES_BYTES = json.dumps(RULES, ensure_ascii=False).encode("utf-8")

CLEAN_CONTENT = b"clean source content\n"
CLEAN_SHA = hashlib.sha256(CLEAN_CONTENT).hexdigest()
DRIFT_SHA = hashlib.sha256(b"different content\n").hexdigest()

CLEAN_REF = {
    "kind": "REPOSITORY_FILE",
    "path": "kb/docs/clean.md",
    "sha256": CLEAN_SHA,
    "verification": "VERIFIED",
}


def ref(path, sha, verification="VERIFIED", kind="REPOSITORY_FILE"):
    return {"kind": kind, "path": path, "sha256": sha, "verification": verification}


def ent(eid, etype, recorded=OLD, data=None, refs=None):
    return {
        "id": eid,
        "type": etype,
        "recorded_at": recorded,
        "data": data if data is not None else {},
        "source_refs": refs if refs is not None else [],
    }


def edge(src, relation, dst):
    return {"from": src, "relation": relation, "to": dst}


def proposal(refs=None, purpose="TRAIN", decision="RUN", invocation=None):
    return {
        "task_id": TASK,
        "purpose": purpose,
        "decision": decision,
        "evidence_refs": list(refs if refs is not None else ["CLM:ok"]),
        "invocation": invocation if invocation is not None else {"mechanism": "m1", "control": "c1"},
    }


def report(**over):
    r = {
        "query_status": "OK",
        "complete": True,
        "truncated": False,
        "scope_match": "MATCH",
        "blockers": [],
        "snapshot_id": "snap-fixture",
        "task_id": TASK,
        "cutoff": CUTOFF,
    }
    r.update(over)
    return r


def base_entities():
    e = {}

    def add(x):
        e[x["id"]] = x

    add(ent(TASK, "Task"))
    add(ent("SCP:hurdles:v4", "Scope", data={"task_ref": TASK}))
    # Positive claims / observations
    add(ent("CLM:ok", "Claim", data={"epistemic_status": "SUPPORTED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("CLM:proposed", "Claim", data={"epistemic_status": "PROPOSED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("CLM:retracted", "Claim", data={"epistemic_status": "RETRACTED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("CLM:falsified", "Claim", data={"epistemic_status": "SUPPORTED", "evidence_level": "FALSIFIED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("CLM:unknown-status", "Claim", data={"epistemic_status": "NOT_ESTABLISHED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("OBS:ok", "Observation", data={"observed_at": OLD, "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("OBS:naive", "Observation", recorded="2026-11-01T00:00:00", data={"observed_at": OLD, "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("OBS:nofile", "Observation", data={"observed_at": OLD, "scope": "SCP:hurdles:v4"},
            refs=[ref("kb/docs/missing.md", CLEAN_SHA)]))
    add(ent("OBS:drift", "Observation", data={"observed_at": OLD, "scope": "SCP:hurdles:v4"},
            refs=[ref("kb/docs/drift.md", DRIFT_SHA)]))
    add(ent("OBS:unverified", "Observation", data={"observed_at": OLD, "scope": "SCP:hurdles:v4"},
            refs=[ref("kb/docs/clean.md", CLEAN_SHA, verification="UNVERIFIED")]))
    add(ent("OBS:strref", "Observation", data={"observed_at": OLD, "scope": "SCP:hurdles:v4",
                                               "source_refs": ["kb/docs/clean.md"]}, refs=[]))
    add(ent("OBS:urlref", "Observation", data={"observed_at": OLD, "scope": "SCP:hurdles:v4"},
            refs=[ref("https://example.org/x", "x" * 64, kind="URL")]))
    add(ent("OBS:late-recorded", "Observation", recorded="2026-12-11T17:00:00Z",
            data={"observed_at": OLD, "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("OBS:late-observed", "Observation", data={"observed_at": "2026-12-11T18:00:00Z", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("CLM:later-recorded", "Claim", recorded="2026-12-11T17:00:00Z",
            data={"epistemic_status": "SUPPORTED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    # Metric results
    add(ent("MR:ok", "MetricResult", data={"verification_status": "VERIFIED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("MR:unverified", "MetricResult", data={"verification_status": "UNVERIFIED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("MR:ctx", "MetricResult", data={"verification_status": "VERIFIED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("PROTO:bad", "EvaluationProtocol", data={}, refs=[ref("kb/docs/drift.md", DRIFT_SHA)]))
    # Refutation / supersession targets
    for cid in ("CLM:target", "CLM:target2", "CLM:target3", "CLM:sup", "CLM:sup2"):
        add(ent(cid, "Claim", data={"epistemic_status": "SUPPORTED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("CE:qualified", "Counterexample", data={"note": "qualified refutation"}, refs=[CLEAN_REF]))
    add(ent("CE:naive", "Counterexample", recorded="2026-11-01T00:00:00", data={"note": "unknown time"}, refs=[CLEAN_REF]))
    add(ent("CE:cited", "Counterexample", data={"note": "cited directly"}, refs=[CLEAN_REF]))
    add(ent("NEW:superseder", "Observation", recorded=NEW, data={"observed_at": NEW}, refs=[CLEAN_REF]))
    add(ent("NEW:superseder2", "Observation", recorded="2026-11-01T00:00:00", data={"observed_at": "2026-11-01T00:00:00"}, refs=[CLEAN_REF]))
    # Exclusions
    add(ent("EXC:match", "Exclusion", data={"route": "m1", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("EXC:unbound", "Exclusion", data={"route": "m1"}, refs=[CLEAN_REF]))
    add(ent("EXC:other", "Exclusion", data={"route": "some-other-route"}, refs=[CLEAN_REF]))
    # Theory
    add(ent("LIT:good", "LiteratureSource", data={"published_at": OLD, "citation_revision_hash": "rev-A"}, refs=[CLEAN_REF]))
    add(ent("LIT:revised", "LiteratureSource", data={"published_at": OLD, "citation_revision_hash": "rev-A"}, refs=[CLEAN_REF]))
    add(ent("LIT:rejected", "LiteratureSource", data={"published_at": OLD, "citation_revision_hash": "rev-A"}, refs=[CLEAN_REF]))
    add(ent("LIT:replay", "LiteratureSource", data={"published_at": OLD}, refs=[CLEAN_REF]))
    # Performance
    add(ent("LB:ok", "LeaderboardSnapshot", data={"observed_at": OLD, "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    # Unknown type
    add(ent("HYP:H1", "Hypothesis", data={"scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    # Cycle / dangling chain / I3
    add(ent("CLM:cyc-a", "Claim", data={"epistemic_status": "SUPPORTED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("CLM:cyc-b", "Claim", data={"epistemic_status": "SUPPORTED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("CLM:cyc-clean", "Claim", data={"epistemic_status": "SUPPORTED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("CLM:dangling", "Claim", data={"epistemic_status": "SUPPORTED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("CLM:i3", "Claim", data={"epistemic_status": "SUPPORTED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("CLM:i3b", "Claim", data={"epistemic_status": "SUPPORTED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    add(ent("CLM:i3c", "Claim", data={"epistemic_status": "SUPPORTED", "scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF]))
    # Review-bound observation (no task binding of its own)
    add(ent("OBS:review", "Observation", data={"observed_at": OLD}, refs=[CLEAN_REF]))
    add(ent("OBS:review-bad", "Observation", data={"observed_at": OLD}, refs=[CLEAN_REF]))
    add(ent("OBS:review-late", "Observation", data={"observed_at": OLD}, refs=[CLEAN_REF]))
    return e


BASE_RELATIONS = [
    edge("CE:qualified", "REFUTES", "CLM:target"),
    edge("CE:naive", "REFUTES", "CLM:target2"),
    edge("GHOST:refuter", "REFUTES", "CLM:target3"),
    edge("NEW:superseder", "SUPERSEDES", "CLM:sup"),
    edge("NEW:superseder2", "SUPERSEDES", "CLM:sup2"),
    edge("MR:ctx", "EVALUATED_ON", "PROTO:bad"),
    edge("CLM:cyc-a", "DEPENDS_ON", "CLM:cyc-b"),
    edge("CLM:cyc-b", "SUPPORTS", "CLM:cyc-a"),
    edge("CLM:dangling", "DEPENDS_ON", "GHOST:chain"),
]

DEFAULT_R7_VERIFICATION = [
    {"event_id": "E1", "subject_id": "LIT:good", "citation_revision_hash": "rev-A",
     "decision_eligible": True, "retracted": False,
     "verified_at": "2026-11-10T00:00:00Z", "checked_at": "2026-11-10T00:00:00Z"},
    {"event_id": "E4", "subject_id": "LIT:revised", "citation_revision_hash": "rev-Z",
     "decision_eligible": True, "retracted": False,
     "verified_at": "2026-11-10T00:00:00Z", "checked_at": "2026-11-10T00:00:00Z"},
    {"event_id": "E5", "subject_id": "LIT:rejected", "citation_revision_hash": "rev-A",
     "decision_eligible": True, "retracted": False,
     "verified_at": "2026-11-10T00:00:00Z", "checked_at": "2026-11-10T00:00:00Z"},
    {"event_id": "E6", "subject_id": "LIT:rejected", "citation_revision_hash": "rev-A",
     "decision_eligible": False, "retracted": True,
     "verified_at": "2026-11-20T00:00:00Z", "checked_at": "2026-11-20T00:00:00Z"},
]
DEFAULT_R7_REPLAY = [
    {"event_id": "RE1", "subject_id": "LIT:replay", "decision_eligible": True,
     "verified_at": "2026-11-10T00:00:00Z", "checked_at": "2026-11-10T00:00:00Z"},
]
DEFAULT_PLAN = {"meta": {"status": "PROPOSED_NOT_APPLIED"},
                "transactions": [{"id": "T01", "target": "k26-demillo1978"}]}


def jsonl(rows):
    return "\n".join(json.dumps(r, ensure_ascii=False) for r in rows).encode("utf-8") + b"\n"


class SnapBuilder:
    """Builds a hermetic snapshot under a temp root with fixture files."""

    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="elig-test-")
        self.root = Path(self._tmp.name)
        (self.root / "kb" / "docs").mkdir(parents=True)
        (self.root / "kb" / "docs" / "clean.md").write_bytes(CLEAN_CONTENT)
        (self.root / "kb" / "docs" / "drift.md").write_bytes(b"original content\n")
        self.files = {
            "sop-package/rules/R-graph-decisions.yaml": RULES_BYTES,
            "kb/r7/verification-events.jsonl": jsonl(DEFAULT_R7_VERIFICATION),
            "kb/r7/replay-events.jsonl": jsonl(DEFAULT_R7_REPLAY),
            "kb/r7/correction-plan.json": json.dumps(DEFAULT_PLAN).encode("utf-8"),
            "kb/decision-policy/reviews.jsonl": b"",
            "kb/decision-policy/time-corrections.json": json.dumps(
                {"schema_version": "1.0.0", "convention": "test", "entries": []}).encode("utf-8"),
        }

    def write_file(self, rel, content: bytes):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content)

    def snap(self, entities=None, relations=None, snapshot_id="snap-fixture", root=None):
        return {
            "root": root if root is not None else self.root,
            "entities": entities if entities is not None else base_entities(),
            "relations": relations if relations is not None else list(BASE_RELATIONS),
            "snapshot_id": snapshot_id,
            "files": dict(self.files),
        }

    def cleanup(self):
        self._tmp.cleanup()


def run_assess(sb, refs=None, purpose="TRAIN", decision="RUN", rep=None, at=AT,
               plan=None, reviews=None, corrections=None, entities=None,
               relations=None, rules_bytes=None, snap_id="snap-fixture"):
    if plan is not None:
        sb.files["kb/r7/correction-plan.json"] = json.dumps(plan).encode("utf-8")
    if reviews is not None:
        sb.files["kb/decision-policy/reviews.jsonl"] = reviews
    if corrections is not None:
        sb.files["kb/decision-policy/time-corrections.json"] = corrections
    if rules_bytes is not None:
        sb.files["sop-package/rules/R-graph-decisions.yaml"] = rules_bytes
    snap = sb.snap(entities=entities, relations=relations, snapshot_id=snap_id)
    return assess(snap, rep if rep is not None else report(snapshot_id=snap_id),
                  proposal(refs=refs, purpose=purpose, decision=decision), at)


def review_row(eid, ent_raw, **over):
    row = {
        "id": eid,
        "sha256": canonical_sha256(ent_raw),
        "task_id": TASK,
        "conditions": {"mechanism": "m1"},
        "reviewed_at": "2026-12-01T00:00:00+08:00",
        "reviewer": "reviewer-1",
        "source_refs": [dict(CLEAN_REF)],
    }
    row.update(over)
    return row


class EligibilityTest(unittest.TestCase):
    def setUp(self):
        self.sb = SnapBuilder()
        self.addCleanup(self.sb.cleanup)

    # -- happy paths -----------------------------------------------------
    def test_supported_claim_eligible(self):
        res = run_assess(self.sb, refs=["CLM:ok"])
        self.assertEqual(res["eligible"], ["CLM:ok"])
        # discovered route-matching exclusions legitimately populate `adverse`;
        # the cited item itself must stay out of adverse/unresolved.
        self.assertNotIn("CLM:ok", res["adverse"])
        self.assertNotIn("CLM:ok", res["unresolved"])
        self.assertEqual(res["blockers"], [])

    def test_observation_eligible(self):
        res = run_assess(self.sb, refs=["OBS:ok"])
        self.assertEqual(res["eligible"], ["OBS:ok"])

    def test_metric_result_eligible(self):
        res = run_assess(self.sb, refs=["MR:ok"])
        self.assertEqual(res["eligible"], ["MR:ok"])

    def test_review_bound_observation_eligible(self):
        raw = base_entities()["OBS:review"]
        row = json.dumps(review_row("OBS:review", raw)).encode("utf-8") + b"\n"
        res = run_assess(self.sb, refs=["OBS:review"], reviews=row)
        self.assertEqual(res["eligible"], ["OBS:review"])

    # -- status gates -----------------------------------------------------
    def test_proposed_claim_unresolved(self):
        res = run_assess(self.sb, refs=["CLM:proposed"])
        self.assertIn("CLM:proposed", res["unresolved"])
        self.assertTrue(any("PROPOSED" in r for r in res["reasons"]["CLM:proposed"]))

    def test_retracted_claim_adverse(self):
        res = run_assess(self.sb, refs=["CLM:retracted"])
        self.assertIn("CLM:retracted", res["adverse"])
        self.assertNotIn("CLM:retracted", res["eligible"])

    def test_falsified_evidence_level_adverse(self):
        res = run_assess(self.sb, refs=["CLM:falsified"])
        self.assertIn("CLM:falsified", res["adverse"])

    def test_unknown_epistemic_status_unresolved(self):
        res = run_assess(self.sb, refs=["CLM:unknown-status"])
        self.assertIn("CLM:unknown-status", res["unresolved"])

    # -- fail-closed on absent fields ---------------------------------------
    def test_claim_without_epistemic_status_unresolved(self):
        """a Claim must record its status: an absent status is unknown, not usable"""
        entities = base_entities()
        entities["CLM:no-status"] = ent("CLM:no-status", "Claim",
                                        data={"scope": "SCP:hurdles:v4"}, refs=[CLEAN_REF])
        res = run_assess(self.sb, refs=["CLM:no-status"], entities=entities)
        self.assertIn("CLM:no-status", res["unresolved"])
        self.assertTrue(any("epistemic status" in r for r in res["reasons"]["CLM:no-status"]),
                        str(res["reasons"]["CLM:no-status"]))

    def test_observation_without_status_still_eligible(self):
        """a measured Observation has no epistemic_status field; its usability is
        expressed by observed_at, provenance and binding"""
        res = run_assess(self.sb, refs=["OBS:ok"])
        self.assertEqual(res["eligible"], ["OBS:ok"])

    def test_positive_type_without_verifiable_source_unresolved(self):
        entities = base_entities()
        entities["OBS:norefs"] = ent("OBS:norefs", "Observation",
                                     data={"observed_at": OLD, "scope": "SCP:hurdles:v4"},
                                     refs=[])
        res = run_assess(self.sb, refs=["OBS:norefs"], entities=entities)
        self.assertIn("OBS:norefs", res["unresolved"])
        self.assertTrue(any("verifiable" in r for r in res["reasons"]["OBS:norefs"]),
                        str(res["reasons"]["OBS:norefs"]))

    # -- point-in-time boundary (plan review focus: 时间恰在截止点) ------------
    def test_recorded_at_exactly_at_cutoff_is_available(self):
        entities = base_entities()
        entities["OBS:at-cutoff"] = ent("OBS:at-cutoff", "Observation",
                                        recorded=CUTOFF,
                                        data={"observed_at": OLD, "scope": "SCP:hurdles:v4"},
                                        refs=[CLEAN_REF])
        res = run_assess(self.sb, refs=["OBS:at-cutoff"], entities=entities)
        self.assertEqual(res["eligible"], ["OBS:at-cutoff"],
                         str(res["reasons"]["OBS:at-cutoff"]))

    def test_same_instant_in_another_offset_is_available(self):
        """2026-12-12T00:00:00+08:00 == 2026-12-11T16:00:00Z"""
        entities = base_entities()
        entities["OBS:tz-equivalent"] = ent("OBS:tz-equivalent", "Observation",
                                            recorded="2026-12-11T16:00:00Z",
                                            data={"observed_at": OLD, "scope": "SCP:hurdles:v4"},
                                            refs=[CLEAN_REF])
        res = run_assess(self.sb, refs=["OBS:tz-equivalent"], entities=entities)
        self.assertEqual(res["eligible"], ["OBS:tz-equivalent"],
                         str(res["reasons"]["OBS:tz-equivalent"]))

    def test_review_row_exactly_at_cutoff_is_valid(self):
        raw = base_entities()["OBS:review"]
        row = json.dumps(review_row("OBS:review", raw,
                                    reviewed_at="2026-12-11T16:00:00Z")).encode("utf-8") + b"\n"
        res = run_assess(self.sb, refs=["OBS:review"], reviews=row)
        self.assertEqual(res["eligible"], ["OBS:review"],
                         str(res["reasons"]["OBS:review"]))

    def test_one_second_after_cutoff_is_not_available(self):
        entities = base_entities()
        entities["OBS:after-cutoff"] = ent("OBS:after-cutoff", "Observation",
                                           recorded="2026-12-11T16:00:01Z",
                                           data={"observed_at": OLD, "scope": "SCP:hurdles:v4"},
                                           refs=[CLEAN_REF])
        res = run_assess(self.sb, refs=["OBS:after-cutoff"], entities=entities)
        self.assertIn("OBS:after-cutoff", res["unresolved"])

    # -- corrections are not retroactive -------------------------------------
    def test_correction_reviewed_after_cutoff_does_not_apply(self):
        self.sb.write_file("kb/corrections/naive-fix.md", b"correction source\n")
        sha = hashlib.sha256(b"correction source\n").hexdigest()
        entry = {
            "entity_id": "OBS:naive", "field": "recorded_at", "value": "2026-11-01T00:00:00Z",
            "reviewed_at": "2026-12-12T00:00:01Z",   # one second after the cutoff
            "reviewer": "owner",
            "source_refs": [{"kind": "REPOSITORY_FILE", "path": "kb/corrections/naive-fix.md",
                             "sha256": sha, "verification": "VERIFIED"}],
        }
        corr = json.dumps({"entries": [entry]}).encode("utf-8")
        res = run_assess(self.sb, refs=["OBS:naive"], corrections=corr)
        self.assertIn("OBS:naive", res["unresolved"])
        self.assertNotIn("OBS:naive", res["eligible"])

    def test_correction_reviewed_exactly_at_cutoff_applies(self):
        self.sb.write_file("kb/corrections/naive-fix.md", b"correction source\n")
        sha = hashlib.sha256(b"correction source\n").hexdigest()
        entry = {
            "entity_id": "OBS:naive", "field": "recorded_at", "value": "2026-11-01T00:00:00Z",
            "reviewed_at": "2026-12-11T16:00:00Z",   # == cutoff
            "reviewer": "owner",
            "source_refs": [{"kind": "REPOSITORY_FILE", "path": "kb/corrections/naive-fix.md",
                             "sha256": sha, "verification": "VERIFIED"}],
        }
        corr = json.dumps({"entries": [entry]}).encode("utf-8")
        res = run_assess(self.sb, refs=["OBS:naive"], corrections=corr)
        self.assertEqual(res["eligible"], ["OBS:naive"],
                         str(res["reasons"]["OBS:naive"]))

    # -- exclusions are task- and time-scoped --------------------------------
    def test_unbound_exclusion_is_pending_not_adverse(self):
        res = run_assess(self.sb, refs=["CLM:ok"])
        self.assertNotIn("EXC:unbound", res["adverse"])
        self.assertIn("EXC:unbound", res["pending_exclusions"])

    def test_task_bound_exclusion_is_adverse(self):
        res = run_assess(self.sb, refs=["CLM:ok"])
        self.assertIn("EXC:match", res["adverse"])

    def test_exclusion_recorded_after_cutoff_is_pending(self):
        entities = base_entities()
        entities["EXC:match"] = ent("EXC:match", "Exclusion",
                                    recorded="2026-12-11T17:00:00Z",
                                    data={"route": "m1", "scope": "SCP:hurdles:v4"},
                                    refs=[CLEAN_REF])
        res = run_assess(self.sb, refs=["CLM:ok"], entities=entities)
        self.assertNotIn("EXC:match", res["adverse"])
        self.assertIn("EXC:match", res["pending_exclusions"])

    # -- correction plan semantics ------------------------------------------
    def test_plan_transaction_without_impact_is_pending_review(self):
        plan = {"meta": {"status": "PROPOSED_NOT_APPLIED"},
                "transactions": [{"id": "T97", "target": "CLM:i3c"}]}
        res = run_assess(self.sb, refs=["CLM:i3c"], plan=plan)
        self.assertIn("CLM:i3c", res["unresolved"])
        self.assertIn("CLM:i3c", res["needs_review"])

    def test_unmatched_plan_transaction_is_reported(self):
        plan = {"meta": {"status": "PROPOSED_NOT_APPLIED"},
                "transactions": [{"id": "T01", "target": "no-such-entity-in-the-graph"}]}
        res = run_assess(self.sb, refs=["CLM:ok"], plan=plan)
        self.assertTrue(res["plan_unmatched_transactions"],
                        str(res["plan_unmatched_transactions"]))

    # -- review file hygiene -------------------------------------------------
    def test_malformed_review_row_is_counted_and_record_stays_pending(self):
        raw = base_entities()["OBS:review"]
        rows = json.dumps(review_row("OBS:review", raw)).encode("utf-8") + b"\n"
        rows += b"{not json}\n"
        res = run_assess(self.sb, refs=["OBS:review"], reviews=rows)
        self.assertTrue(res["warnings"], str(res["warnings"]))
        self.assertIn("OBS:review", res["eligible"])   # the valid row still binds

    def test_multiple_failing_review_rows_report_all_problems(self):
        raw = base_entities()["OBS:review"]
        row1 = json.dumps(review_row("OBS:review", raw, reviewer="")).encode("utf-8") + b"\n"
        row2 = json.dumps(review_row("OBS:review", raw,
                                     reviewed_at="2026-12-12T00:00:01Z")).encode("utf-8") + b"\n"
        res = run_assess(self.sb, refs=["OBS:review"], reviews=row1 + row2)
        reasons = res["reasons"]["OBS:review"]
        self.assertTrue(any("reviewer" in r for r in reasons), str(reasons))
        self.assertTrue(any("after cutoff" in r for r in reasons), str(reasons))

    # -- time gates -------------------------------------------------------
    def test_naive_recorded_at_unresolved(self):
        res = run_assess(self.sb, refs=["OBS:naive"])
        self.assertIn("OBS:naive", res["unresolved"])

    def test_valid_correction_overrides_naive(self):
        self.sb.write_file("kb/corrections/naive-fix.md", b"correction source\n")
        sha = hashlib.sha256(b"correction source\n").hexdigest()
        entry = {
            "entity_id": "OBS:naive", "field": "recorded_at", "value": "2026-11-01T00:00:00Z",
            "reviewed_at": "2026-12-01T00:00:00+08:00", "reviewer": "owner",
            "source_refs": [{"kind": "REPOSITORY_FILE", "path": "kb/corrections/naive-fix.md",
                             "sha256": sha, "verification": "VERIFIED"}],
        }
        corr = json.dumps({"schema_version": "1.0.0", "entries": [entry]}).encode("utf-8")
        res = run_assess(self.sb, refs=["OBS:naive"], corrections=corr)
        self.assertEqual(res["eligible"], ["OBS:naive"])

    def test_invalid_correction_ignored(self):
        entry = {"entity_id": "OBS:naive", "field": "recorded_at",
                 "value": "2026-11-01T00:00:00Z", "reviewed_at": "2026-12-01T00:00:00+08:00",
                 "reviewer": "owner", "source_refs": []}
        corr = json.dumps({"entries": [entry]}).encode("utf-8")
        res = run_assess(self.sb, refs=["OBS:naive"], corrections=corr)
        self.assertIn("OBS:naive", res["unresolved"])

    def test_recorded_at_after_cutoff_unresolved(self):
        res = run_assess(self.sb, refs=["OBS:late-recorded", "CLM:later-recorded"])
        self.assertEqual(res["eligible"], [])
        self.assertIn("OBS:late-recorded", res["unresolved"])
        self.assertIn("CLM:later-recorded", res["unresolved"])

    def test_observed_at_after_cutoff_unresolved(self):
        res = run_assess(self.sb, refs=["OBS:late-observed"])
        self.assertIn("OBS:late-observed", res["unresolved"])

    # -- ref gates --------------------------------------------------------
    def test_ref_drift_unresolved(self):
        res = run_assess(self.sb, refs=["OBS:drift"])
        self.assertIn("OBS:drift", res["unresolved"])
        self.assertTrue(any("drift" in r for r in res["reasons"]["OBS:drift"]))

    def test_ref_unreachable_unresolved(self):
        res = run_assess(self.sb, refs=["OBS:nofile"])
        self.assertIn("OBS:nofile", res["unresolved"])
        self.assertTrue(any("unreachable" in r for r in res["reasons"]["OBS:nofile"]))

    def test_ref_unverified_unresolved(self):
        res = run_assess(self.sb, refs=["OBS:unverified"])
        self.assertIn("OBS:unverified", res["unresolved"])

    def test_string_ref_disqualifies(self):
        res = run_assess(self.sb, refs=["OBS:strref"])
        self.assertIn("OBS:strref", res["unresolved"])

    def test_url_ref_disqualifies(self):
        res = run_assess(self.sb, refs=["OBS:urlref"])
        self.assertIn("OBS:urlref", res["unresolved"])

    def test_context_ref_problem_unresolved(self):
        res = run_assess(self.sb, refs=["MR:ctx"])
        self.assertIn("MR:ctx", res["unresolved"])
        self.assertTrue(any("PROTO:bad" in r for r in res["reasons"]["MR:ctx"]))

    # -- binding ----------------------------------------------------------
    def test_metric_result_unverified_status_unresolved(self):
        res = run_assess(self.sb, refs=["MR:unverified"])
        self.assertIn("MR:unverified", res["unresolved"])

    def test_task_mismatch_unresolved(self):
        ents = base_entities()
        ents["CLM:ok"]["data"]["scope"] = "SCP:other"
        ents["SCP:other"] = ent("SCP:other", "Scope", data={"task_ref": "TASK:other"})
        ents["TASK:other"] = ent("TASK:other", "Task")
        res = run_assess(self.sb, refs=["CLM:ok"], entities=ents)
        self.assertIn("CLM:ok", res["unresolved"])
        self.assertTrue(any("TASK:other" in r for r in res["reasons"]["CLM:ok"]))

    def test_dangling_task_ref_unresolved(self):
        ents = base_entities()
        ents["CLM:ok"]["data"]["task_ref"] = "GHOST:task"
        res = run_assess(self.sb, refs=["CLM:ok"], entities=ents)
        self.assertIn("CLM:ok", res["unresolved"])

    def test_review_digest_mismatch_unresolved(self):
        raw = base_entities()["OBS:review-bad"]
        row = json.dumps(review_row("OBS:review-bad", raw, sha256="0" * 64)).encode("utf-8") + b"\n"
        res = run_assess(self.sb, refs=["OBS:review-bad"], reviews=row)
        self.assertIn("OBS:review-bad", res["unresolved"])

    def test_review_after_cutoff_unresolved(self):
        raw = base_entities()["OBS:review-late"]
        row = json.dumps(review_row("OBS:review-late", raw,
                                    reviewed_at="2026-12-12T00:00:01+08:00")).encode("utf-8") + b"\n"
        res = run_assess(self.sb, refs=["OBS:review-late"], reviews=row)
        self.assertIn("OBS:review-late", res["unresolved"])

    def test_review_uncovered_condition_unresolved(self):
        raw = base_entities()["OBS:review"]
        row = json.dumps(review_row("OBS:review", raw, conditions={"mechanism": "other"})).encode("utf-8") + b"\n"
        res = run_assess(self.sb, refs=["OBS:review"], reviews=row)
        self.assertIn("OBS:review", res["unresolved"])

    # -- R7 / theory ------------------------------------------------------
    def test_theory_never_eligible(self):
        res = run_assess(self.sb, refs=["LIT:good"])
        self.assertNotIn("LIT:good", res["eligible"])
        self.assertIn("LIT:good", res["unresolved"])
        self.assertTrue(any("theory" in r for r in res["reasons"]["LIT:good"]))

    def test_r7_revision_mismatch_unresolved(self):
        res = run_assess(self.sb, refs=["LIT:revised"])
        self.assertIn("LIT:revised", res["unresolved"])
        self.assertTrue(any("revision" in r for r in res["reasons"]["LIT:revised"]))

    def test_r7_later_retraction_governs(self):
        res = run_assess(self.sb, refs=["LIT:rejected"])
        self.assertIn("LIT:rejected", res["unresolved"])
        reasons = " ".join(res["reasons"]["LIT:rejected"])
        self.assertTrue("retract" in reasons or "not decision-eligible" in reasons)

    def test_r7_replay_never_qualifies(self):
        res = run_assess(self.sb, refs=["LIT:replay"])
        self.assertIn("LIT:replay", res["unresolved"])
        self.assertTrue(any("replay" in r for r in res["reasons"]["LIT:replay"]))

    # -- chain / cycle / I3 ------------------------------------------------
    def test_cycle_members_unresolved_and_locality(self):
        res = run_assess(self.sb, refs=["CLM:cyc-a", "CLM:cyc-b", "CLM:cyc-clean"])
        self.assertIn("CLM:cyc-a", res["unresolved"])
        self.assertIn("CLM:cyc-b", res["unresolved"])
        self.assertEqual(res["eligible"], ["CLM:cyc-clean"])

    def test_dangling_chain_target_unresolved(self):
        res = run_assess(self.sb, refs=["CLM:dangling"])
        self.assertIn("CLM:dangling", res["unresolved"])
        self.assertTrue(any("GHOST:chain" in r for r in res["reasons"]["CLM:dangling"]))

    def test_i3_suspension(self):
        plan = {"meta": {"status": "PROPOSED_NOT_APPLIED"}, "transactions": [
            {"id": "T99", "target": "CLM:i3", "impact": "I3", "action": "x"},
            {"id": "T98", "target": "CLM:i3b", "impact": "I2", "action": "x"},
            {"id": "T97", "target": "CLM:i3c", "action": "x"},
        ]}
        res = run_assess(self.sb, refs=["CLM:i3", "CLM:i3b", "CLM:i3c"], plan=plan)
        self.assertIn("CLM:i3", res["unresolved"])
        self.assertIn("CLM:i3c", res["unresolved"])
        self.assertEqual(res["eligible"], ["CLM:i3b"])

    def test_plan_not_proposed_no_suspension(self):
        plan = {"meta": {"status": "APPLIED"}, "transactions": [
            {"id": "T99", "target": "CLM:i3", "impact": "I3", "action": "x"}]}
        res = run_assess(self.sb, refs=["CLM:i3"], plan=plan)
        self.assertEqual(res["eligible"], ["CLM:i3"])

    # -- negative scan ------------------------------------------------------
    def test_qualified_refutation_adverse(self):
        res = run_assess(self.sb, refs=["CLM:target"])
        self.assertIn("CLM:target", res["adverse"])
        self.assertIn("CE:qualified", res["adverse"])

    def test_unqualified_refutation_target_unresolved(self):
        res = run_assess(self.sb, refs=["CLM:target2"])
        self.assertIn("CLM:target2", res["unresolved"])
        self.assertIn("CE:naive", res["adverse"])

    def test_dangling_refuter_unresolved(self):
        res = run_assess(self.sb, refs=["CLM:target3"])
        self.assertIn("CLM:target3", res["unresolved"])

    def test_superseded_known_time_adverse(self):
        res = run_assess(self.sb, refs=["CLM:sup"])
        self.assertIn("CLM:sup", res["adverse"])
        self.assertNotIn("NEW:superseder", res["adverse"])

    def test_supersede_unknown_time_unresolved(self):
        res = run_assess(self.sb, refs=["CLM:sup2"])
        self.assertIn("CLM:sup2", res["unresolved"])

    def test_cited_counterexample_adverse(self):
        res = run_assess(self.sb, refs=["CE:cited"])
        self.assertIn("CE:cited", res["adverse"])

    # -- exclusions ---------------------------------------------------------
    def test_exclusion_route_match_adverse(self):
        res = run_assess(self.sb, refs=[])
        self.assertIn("EXC:match", res["adverse"])
        self.assertNotIn("EXC:other", res["adverse"])
        self.assertNotIn("EXC:other", res["unresolved"])

    # -- purpose / performance ----------------------------------------------
    def test_leaderboard_submit_eligible(self):
        res = run_assess(self.sb, refs=["LB:ok"], purpose="SUBMIT", decision="RUN")
        self.assertEqual(res["eligible"], ["LB:ok"])

    def test_leaderboard_train_unresolved(self):
        res = run_assess(self.sb, refs=["LB:ok"], purpose="TRAIN")
        self.assertIn("LB:ok", res["unresolved"])

    def test_unknown_type_unresolved(self):
        res = run_assess(self.sb, refs=["HYP:H1"])
        self.assertIn("HYP:H1", res["unresolved"])

    # -- partition -----------------------------------------------------------
    def test_partition_exact_once(self):
        refs = ["CLM:ok", "CLM:retracted", "OBS:naive", "EXC:match", "CLM:proposed"]
        res = run_assess(self.sb, refs=refs)
        universe = set(refs) | {"EXC:match"}
        buckets = [res["eligible"], res["adverse"], res["unresolved"]]
        flat = [x for b in buckets for x in b]
        self.assertEqual(len(flat), len(set(flat)), "bucket overlap")
        self.assertEqual(set(flat), universe)
        for b in buckets:
            self.assertEqual(b, sorted(b))
        self.assertEqual(set(res["reasons"].keys()), universe)

    # -- dependencies ---------------------------------------------------------
    def test_dependencies_digest(self):
        res = run_assess(self.sb, refs=["CLM:ok"])
        d = res["dependencies"]["CLM:ok"]
        self.assertRegex(d, r"^[0-9a-f]{64}$")
        res2 = run_assess(self.sb, refs=["CLM:ok"])
        self.assertEqual(res["dependencies"], res2["dependencies"])
        ents = base_entities()
        ents["CLM:ok"]["data"]["note"] = "changed"
        res3 = run_assess(self.sb, refs=["CLM:ok"], entities=ents)
        self.assertNotEqual(res["dependencies"]["CLM:ok"], res3["dependencies"]["CLM:ok"])

    # -- global gates (reject-all) ----------------------------------------------
    def assert_reject_all(self, res, refs, needle):
        self.assertEqual(res["eligible"], [])
        self.assertEqual(res["adverse"], [])
        self.assertEqual(res["unresolved"], sorted(refs))
        self.assertTrue(res["blockers"], "expected blockers")
        joined = " ".join(res["blockers"])
        self.assertIn(needle, joined)
        for r in refs:
            self.assertTrue(res["reasons"][r])

    def test_stale_report_rejects_all(self):
        res = run_assess(self.sb, refs=["CLM:ok"], rep=report(snapshot_id="snap-other"))
        self.assert_reject_all(res, ["CLM:ok"], "snapshot_id")

    def test_blockers_report_rejects_all(self):
        res = run_assess(self.sb, refs=["CLM:ok"], rep=report(blockers=["graph drift detected"]))
        self.assert_reject_all(res, ["CLM:ok"], "blockers")

    def test_truncated_report_rejects_all(self):
        res = run_assess(self.sb, refs=["CLM:ok"], rep=report(truncated=True))
        self.assert_reject_all(res, ["CLM:ok"], "truncated")

    def test_cutoff_after_at_rejects_all(self):
        res = run_assess(self.sb, refs=["CLM:ok"], rep=report(cutoff="2026-12-13T00:00:00Z"))
        self.assert_reject_all(res, ["CLM:ok"], "cutoff")

    def test_naive_cutoff_rejects_all(self):
        res = run_assess(self.sb, refs=["CLM:ok"], rep=report(cutoff="2026-12-12T00:00:00"))
        self.assert_reject_all(res, ["CLM:ok"], "cutoff")

    def test_missing_rules_file_rejects_all(self):
        sb_files_backup = self.sb.files.pop("sop-package/rules/R-graph-decisions.yaml")
        try:
            res = run_assess(self.sb, refs=["CLM:ok"])
        finally:
            self.sb.files["sop-package/rules/R-graph-decisions.yaml"] = sb_files_backup
        self.assert_reject_all(res, ["CLM:ok"], "rule file")

    def test_unparseable_rules_reject_all(self):
        res = run_assess(self.sb, refs=["CLM:ok"], rules_bytes=b"{not json")
        self.assert_reject_all(res, ["CLM:ok"], "unparseable")

    def test_rules_missing_keys_reject_all(self):
        rules = dict(RULES)
        del rules["chain_relations_out"]
        res = run_assess(self.sb, refs=["CLM:ok"], rules_bytes=json.dumps(rules).encode())
        self.assert_reject_all(res, ["CLM:ok"], "missing required keys")

    def test_snapshot_structurally_invalid_rejects_all(self):
        snap = self.sb.snap()
        del snap["entities"]
        res = assess(snap, report(), proposal(), AT)
        self.assert_reject_all(res, ["CLM:ok"], "snapshot")

    # -- caller contract errors -------------------------------------------------
    def test_naive_at_raises(self):
        with self.assertRaises(ValueError):
            assess(self.sb.snap(), report(), proposal(), "2026-12-12T12:00:00")

    def test_missing_proposal_key_raises(self):
        p = proposal()
        del p["invocation"]
        with self.assertRaises(ValueError):
            assess(self.sb.snap(), report(), p, AT)

    def test_bad_purpose_raises(self):
        with self.assertRaises(ValueError):
            assess(self.sb.snap(), report(), proposal(purpose="EVAL"), AT)

    def test_bad_decision_raises(self):
        with self.assertRaises(ValueError):
            assess(self.sb.snap(), report(), proposal(decision="GO"), AT)


class ShippedRulesTest(unittest.TestCase):
    """The shipped rule file must be a parseable JSON subset with required keys."""

    def test_shipped_rules_file(self):
        path = ROOT / "sop-package" / "rules" / "R-graph-decisions.yaml"
        self.assertTrue(path.is_file(), f"missing shipped rules file: {path}")
        rules = json.loads(path.read_text(encoding="utf-8"))
        for key in ("rule", "version", "positive_types", "performance_types", "theory_types",
                    "chain_relations_out", "chain_relations_in", "adverse_types",
                    "invalidating_epistemic_statuses", "positive_epistemic_statuses",
                    "invalidating_evidence_levels", "r7", "policy"):
            self.assertIn(key, rules, f"shipped rules missing {key}")
        # The shipped rules must certify the fixture positive.
        sb = SnapBuilder()
        self.addCleanup(sb.cleanup)
        snap = sb.snap(entities=base_entities())
        snap["files"]["sop-package/rules/R-graph-decisions.yaml"] = path.read_bytes()
        res = assess(snap, report(), proposal(refs=["OBS:ok"]), AT)
        self.assertEqual(res["eligible"], ["OBS:ok"])


class RealGraphSmokeTest(unittest.TestCase):
    """Read-only smoke against the checked-in real graph (no network)."""

    @classmethod
    def setUpClass(cls):
        cls.entities = {}
        for p in sorted((ROOT / "kb" / "data").glob("*.jsonl")):
            if p.name == "relations.jsonl":
                continue
            for line in p.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                try:
                    e = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(e, dict) and "id" in e:
                    cls.entities[e["id"]] = e
        rel_path = ROOT / "kb" / "data" / "relations.jsonl"
        cls.relations = [json.loads(l) for l in rel_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        files = {}
        for rel in ("kb/r7/verification-events.jsonl", "kb/r7/replay-events.jsonl",
                    "kb/r7/correction-plan.json",
                    "sop-package/rules/R-graph-decisions.yaml",
                    "kb/decision-policy/reviews.jsonl",
                    "kb/decision-policy/time-corrections.json",
                    "sop-package/manifest.yaml"):
            p = ROOT / rel
            files[rel] = p.read_bytes() if p.exists() else b""
        cls.snap = {
            "root": ROOT,
            "entities": cls.entities,
            "relations": cls.relations,
            "snapshot_id": "real-graph-smoke",
            "files": files,
        }

    def _report(self):
        return report(snapshot_id="real-graph-smoke", cutoff=CUTOFF)

    def test_real_correction_plan_is_not_inert(self):
        """the real kb/r7/correction-plan.json names works by inventory key and
        declares no per-transaction impact: the records it touches must be bound
        and flagged for review, not silently ignored and not suspended."""
        inventory = (ROOT / "kb" / "r7" / "citation-inventory.jsonl")
        snap = dict(self.snap)
        snap["files"] = dict(self.snap["files"])
        snap["files"]["kb/r7/citation-inventory.jsonl"] = (
            inventory.read_bytes() if inventory.exists() else b"")
        res = assess(snap, self._report(), proposal(refs=["CLM:K17:01"]), AT)
        self.assertTrue(res["needs_review"],
                        "the real correction plan must bind records for review")
        self.assertEqual(res["eligible"], ["CLM:K17:01"],
                         str(res["reasons"].get("CLM:K17:01")))
        # no transaction declares an impact level, so nothing may be suspended
        plan = json.loads((ROOT / "kb" / "r7" / "correction-plan.json").read_text(encoding="utf-8"))
        declared = [t for t in plan.get("transactions", [])
                    if isinstance(t, dict) and t.get("impact") == "I3"]
        if not declared:
            self.assertTrue(res["plan_unmatched_transactions"],
                            "transactions that name no graph record must be reported")

    def test_clean_positive_certified(self):
        res = assess(self.snap, self._report(),
                     proposal(refs=["CLM:K17:01"]), AT)
        self.assertIn("CLM:K17:01", res["eligible"],
                      f"expected CLM:K17:01 eligible; unresolved reasons: {res['reasons'].get('CLM:K17:01')}")
        self.assertIn("CLM:K17:01", res["dependencies"])

    def test_zero_qualified_literature_contrast(self):
        lits = sorted(eid for eid, e in self.entities.items() if e.get("type") == "LiteratureSource")
        self.assertTrue(lits, "expected LiteratureSource entities in the real graph")
        res = assess(self.snap, self._report(), proposal(refs=lits), AT)
        self.assertEqual([x for x in res["eligible"] if x in set(lits)], [])
        # Contrast: the real R7 verification table has zero decision-eligible events.
        events = [json.loads(l) for l in
                  (ROOT / "kb" / "r7" / "verification-events.jsonl")
                  .read_text(encoding="utf-8").splitlines() if l.strip()]
        self.assertEqual(sum(1 for e in events if e.get("decision_eligible") is True), 0,
                         "expected zero decision-eligible verification events in the real R7 table")


if __name__ == "__main__":
    unittest.main(verbosity=2)