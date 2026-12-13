#!/usr/bin/env python3
"""The real-module chains the task reports deferred to join time (finding F6).

Task 5 §7 and task 6 §8 list the cross-task integration cases that the suites could
only run against doubles.  These tests run them with the real modules on an isolated
owner-state fixture, provisioned exactly as ``test_action_store.py`` does:

* ``train_gate.preflight`` → real ``decide.freeze``/``verify`` → real ``action_store``
  (the permit, the state transitions, the task debt, the plan-ceiling backstop);
* ``submit.submit`` → real ``brief``/``decide``/``action_store``/``panel_evidence``
  (a real frozen SUBMIT decision, a settled real basis, the owner policy).

Run: ``python3 scripts/rl/test_real_chains.py``
"""
from __future__ import annotations

import json
import os
import pwd
import shutil
import socket
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
KB_DIR = REPO / "scripts" / "kb"
for _path in (HERE, KB_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import action_store as A  # noqa: E402
import approval  # noqa: E402
import decide  # noqa: E402
import submit as S  # noqa: E402
import settle  # noqa: E402
import train_gate  # noqa: E402
import test_submit as TS  # noqa: E402  (the panel/submission fixture builder)

TASK = "TASK:duckbench:wheel:v2"
OBS = "OBS:wheel:clean"
EXC = "EXC:wheel:eval-noise"
CLEAN_DOC = b"# clean measurement\n\nthe observation this record points at\n"
PLAN = "PLAN:wheel:1"
HYP = "H:wheel:g3-01"
CEILING = 100.0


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


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                    encoding="utf-8")


class _OwnerPatch:
    """Patch the store's domain resolver AND the owner-side trust root."""

    def __init__(self, state_dir: Path):
        from unittest import mock
        self._store = mock.patch.object(A, "authorization_dir", lambda: state_dir)
        self._owner = mock.patch.object(approval, "state_dir", lambda: state_dir)

    def start(self):
        self._store.start()
        self._owner.start()
        return self

    def stop(self):
        self._owner.stop()
        self._store.stop()


class RealFixture(unittest.TestCase):
    """An isolated project + owner state; the real modules, never a double."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="real-chain-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.state_dir = self.tmp / "state" / "graph-decisions"
        self.state_dir.mkdir(parents=True)
        self.root = self._build_root()
        (self.state_dir / "identity.json").write_text(json.dumps({
            "schema": 1,
            "project": A.project_key(self.root),
            "host": socket.gethostname(),
            "principal": pwd.getpwuid(os.getuid()).pw_name,
        }), encoding="utf-8")
        (self.state_dir / "plan-budgets.json").write_text(json.dumps(
            {"plans": {PLAN: {"budget_minutes": CEILING}}}), encoding="utf-8")
        (self.state_dir / "submission-policy.json").write_text(json.dumps(
            {"daily_submit_limit": 20, "approvals": {}}), encoding="utf-8")
        self._patch = _OwnerPatch(self.state_dir).start()
        self.addCleanup(self._patch.stop)
        # the gate resolves the repository from its own file location; point it at
        # the fixture so its reserve/verify run against the isolated project
        self._saved_gate = (train_gate.ROOT, train_gate.KIT)
        train_gate.ROOT = self.root
        train_gate.KIT = self.root / "duck-rl"
        self.addCleanup(self._restore_gate)

    def _restore_gate(self):
        train_gate.ROOT, train_gate.KIT = self._saved_gate

    # ------------------------------------------------------------------ fixture
    def _graph_dirs(self):
        for sub in ("kb/data", "kb/docs", "kb/decision-policy", "sop-package/rules"):
            (self.root / sub).mkdir(parents=True, exist_ok=True)
        (self.root / "kb" / "docs" / "clean.md").write_bytes(CLEAN_DOC)
        for rule in ("R-graph-decisions.yaml", "R8P-screening-pilot.yaml"):
            shutil.copyfile(REPO / "sop-package" / "rules" / rule,
                            self.root / "sop-package" / "rules" / rule)
        (self.root / "sop-package" / "manifest.yaml").write_text(
            "methodology:\n  id: constrained-agent-engineering\n", encoding="utf-8")
        (self.root / "kb" / "decision-policy" / "reviews.jsonl").write_text("", encoding="utf-8")
        (self.root / "kb" / "decision-policy" / "time-corrections.json").write_text(
            json.dumps({"convention": "test", "entries": []}), encoding="utf-8")

    def _write_graph(self):
        clean_sha = decide.sha256_bytes(CLEAN_DOC)
        ref = [{"kind": "REPOSITORY_FILE", "path": "kb/docs/clean.md",
                "sha256": clean_sha, "verification": "VERIFIED"}]
        _write_jsonl(self.root / "kb" / "data" / "domain.jsonl", [
            _ent(TASK, "Task", "wheel v2", "2026-12-01T00:00:00Z",
                 {"challenge_key": "wheel", "task_version": "v2",
                  "objective": "measure the wheel mechanism", "task_mode": "solo"}),
            _ent("SCP:wheel:v2", "Scope", "wheel scope", "2026-12-01T00:00:00Z",
                 {"task_ref": TASK, "conditions": {"world": "wheel"}}),
        ])
        _write_jsonl(self.root / "kb" / "data" / "knowledge.jsonl", [
            _ent(OBS, "Observation", "clean measurement", "2026-12-01T00:00:00Z",
                 {"task_ref": TASK, "observed_at": "2026-12-01T00:00:00Z", "value": 5.15,
                  "statement": "the best-half time of the reference run"}, ref),
            _ent(EXC, "Exclusion", "eval noise", "2026-12-01T00:00:00Z",
                 {"task_ref": TASK, "route": "m1", "reason_ref": OBS,
                  "reopen_condition": "a noise floor below 0.01 s is measured",
                  "statement": "the evaluation noise hides the effect"}),
        ])
        for name in ("assets", "experiments", "evaluations", "learning", "relations"):
            _write_jsonl(self.root / "kb" / "data" / f"{name}.jsonl", [])

    def proposal(self, invocation: dict, **over) -> dict:
        base = {
            "task_id": TASK,
            "purpose": "TRAIN",
            "decision": "RUN",
            "evidence_refs": [OBS],
            "invocation": invocation,
            "statement": "test the m1 mechanism on wheel",
            "hypothesis": "the m1 mechanism still helps after the noise floor",
            "expected_observation": "the best-half time decreases by at least 0.01 s",
            "disconfirming_condition": "the best-half time fails to decrease by 0.01 s",
            "round_plan": {"baseline_ref": OBS, "baseline": 5.15, "metric": "best_k_s",
                           "direction": "lower", "min_gain": 0.01,
                           "confirm_seeds": list(range(256, 320)), "best_k": 32, "dnf_s": 15,
                           "change": {"m1": ["off", "on"]}},
            "alternatives": ["hold the current recipe and spend no budget"],
            "stop_condition": "stop after 30 minutes or at the first clean evaluation",
            "budget": {"minutes": 20, "plan_budget_minutes": CEILING},
            "risk_checks": ["the noise floor is re-measured before the comparison"],
            "owner": "agent-1",
            "control": self.fixture["reference_pin"] if hasattr(self, "fixture") else "c1",
            "scope": "SCP:wheel:v2",
            "evidence_dispositions": [
                {"id": OBS, "impact": "sets the mechanism choice", "disposition": "ACCEPTED"},
                {"id": EXC, "impact": "the noise floor is re-measured first",
                 "disposition": "CONDITIONAL"},
            ],
        }
        base.update(over)
        return base

    def close_round(self, action, aborted=False):
        original = settle._ACTION_STORE
        settle._ACTION_STORE = A
        self.addCleanup(setattr, settle, "_ACTION_STORE", original)
        verdict = self.root / "kb/docs" / f"{action}.txt"
        verdict.write_text(f"{action}: review against the original target", encoding="utf-8")
        ref = f"ART:verdict:{action}"
        art = _ent(ref, "EvidenceArtifact", "GPT review", "2026-12-02T00:00:00Z",
                   {"action_id": action, "path": str(verdict.relative_to(self.root)),
                    "sha256": decide.sha256_bytes(verdict.read_bytes()), "verification": "VERIFIED"})
        art["origin"] = "EXTERNAL"
        protocol = _ent("EPR:paired", "EvaluationProtocol", "panel", "2026-12-01T00:00:00Z",
                        {"evaluator_version": "cli", "seed_role": "held-out",
                         "metric_set": ["best_k_s"], "selection_policy": "frozen"})
        folder = self.root / "kb/ontology"
        folder.mkdir(exist_ok=True)
        shutil.copy(REPO / "kb/ontology/ontology.json", folder)
        decide.publish(self.root, decide.snapshot(self.root)["snapshot_id"], [art, protocol], [])
        consultation = {"summary": "reviewed the independent comparison",
                        "disposition": "INCONCLUSIVE" if aborted else "CONFIRM", "verdict_ref": ref}
        if aborted:
            evidence = {"outcome": "VOID", "write_off": {"reason": "interrupted",
                                                         "evidence_ref": "kb/docs/clean.md"}}
        else:
            evidence = {"outcome": "SETTLED", "readings": [
                {"id": "RES:round:" + action, "kind": "RES", "statement": "paired improvement",
                 "value": 0.2, "unit": "s", "n_total": 64, "n_valid": 64,
                 "verification_status": "VERIFIED", "evaluated_on": "EPR:paired"}]}
        with self.assertRaisesRegex(settle.SettleDenied, "review"):
            settle.settle(self.root, action, evidence)
        evidence["consultation"] = consultation
        raw = verdict.read_bytes()
        verdict.write_text("substituted")
        with self.assertRaisesRegex(settle.SettleDenied, "review"):
            settle.settle(self.root, action, evidence)
        verdict.write_bytes(raw)
        return settle.settle(self.root, action, evidence)


class TrainGateChainTest(RealFixture):
    """Task 5 §7: train_gate ↔ real decide ↔ real action_store."""

    def _build_root(self) -> Path:
        root = self.tmp / "repo"
        root.mkdir()
        self.root = root
        self._graph_dirs()
        self._write_graph()
        return root

    def argv(self, hypothesis: str = HYP) -> list[str]:
        program = self.tmp / "program.json"
        program.write_text('{"nodes": {}}', encoding="utf-8")
        config = self.tmp / "config.py"
        config.write_text(
            'CHALLENGE = "wheel"\nPROGRAM = %r\nTRAINED_NODE = "walk"\n' % str(program),
            encoding="utf-8")
        return ["--config", str(config), "--label", "real-chain-1", "--seed", "7",
                "--learner", "cpu", "--minutes", "20", "--plan-id", PLAN,
                "--hypothesis-id", hypothesis]

    def _freeze(self, argv: list[str], **over) -> tuple[str, dict]:
        facts = train_gate.effective_facts(argv)
        invocation = train_gate.build_invocation(facts)
        decision_id = decide.freeze(self.root, self.proposal(invocation, **over))
        return decision_id, invocation

    def test_1_real_freeze_backs_the_gate_preflight(self):
        """§7.1+§7.3: the frozen invocation is the gate's, the permit is real."""
        argv = self.argv()
        decision_id, invocation = self._freeze(argv)
        answer = decide.verify(self.root, decision_id, invocation)
        self.assertTrue(answer["authorized"])

        action = train_gate.preflight(argv + ["--decision-id", decision_id])
        self.assertTrue(action.startswith("ACT-"))

        train_gate.record_state(action, "STARTED", {})
        train_gate.record_state(action, "PENDING_SETTLEMENT", {})
        states = [e["state"] for e in A.events(self.root)
                  if e["action_id"] == action and e["state"]]
        self.assertEqual(states, ["RESERVED", "STARTED", "PENDING_SETTLEMENT"])
        self.close_round(action)
        final = [e for e in A.events(self.root) if e["action_id"] == action][-1]
        self.assertEqual(final["state"], "SETTLED")

    def test_2_a_missing_decision_is_a_refusal_not_a_traceback(self):
        """§7.2: the gate translates the decision layer's refusal."""
        with self.assertRaises(train_gate.GateDenied) as caught:
            train_gate.preflight(self.argv() + ["--decision-id", "DEC:graph:missing"])
        self.assertIn("does not authorize", str(caught.exception))

    def test_3_real_task_debt_blocks_and_releases(self):
        """§7.5: the store's task debt, with real decisions on both sides."""
        first = self.argv()
        first_id, _ = self._freeze(first)
        action = train_gate.preflight(first + ["--decision-id", first_id])
        train_gate.record_state(action, "STARTED", {})

        second = self.argv(hypothesis="H:wheel:g3-02")
        second_id, _ = self._freeze(second)
        with self.assertRaises(train_gate.GateDenied):
            train_gate.preflight(second + ["--decision-id", second_id])

        train_gate.record_state(action, "PENDING_SETTLEMENT", {})
        with self.assertRaisesRegex(A.ActionDenied, "review"):
            A.record(action, "SETTLED", {"stage": "settle"}, root=self.root)
        self.close_round(action)
        again = train_gate.preflight(second + ["--decision-id", second_id])
        self.assertTrue(again.startswith("ACT-"))

    def test_prelearner_exit_routes_by_persisted_start_not_learning(self):
        argv = self.argv()
        decision_id, _ = self._freeze(argv)
        action = train_gate.preflight(argv + ["--decision-id", decision_id])
        train_gate.record_state(action, "STARTED", {})
        train_gate.record_exit(action, {"exit_code": 1, "learned": False})
        states = [e["state"] for e in A.events(self.root) if e["action_id"] == action and e["state"]]
        self.assertEqual(states, ["RESERVED", "STARTED", "PENDING_SETTLEMENT"])
        self.assertEqual(self.close_round(action, aborted=True)["outcome"], "VOID")

    def test_refusal_before_start_voids_reservation(self):
        argv = self.argv()
        decision_id, _ = self._freeze(argv)
        action = train_gate.preflight(argv + ["--decision-id", decision_id])
        train_gate.record_exit(action, {"exit_code": 3, "learned": False})
        states = [e["state"] for e in A.events(self.root) if e["action_id"] == action and e["state"]]
        self.assertEqual(states, ["RESERVED", "VOID"])

    def test_started_abort_cannot_skip_review_by_writing_void(self):
        argv = self.argv()
        decision_id, invocation = self._freeze(argv)
        action = A.reserve(self.root, decision_id, invocation)
        A.record(action, "STARTED", {})
        with self.assertRaisesRegex(A.ActionDenied, "review"):
            A.record(action, "VOID", {"reason": "interrupted"})
        self.assertEqual(self.close_round(action, aborted=True)["outcome"], "VOID")

    def test_4_the_frozen_plan_budget_is_owner_state(self):
        """§7.7 backstop: a declared plan budget at odds with the registry is refused
        by the freezer, before any gate runs."""
        argv = self.argv()
        facts = train_gate.effective_facts(argv)
        invocation = train_gate.build_invocation(facts)
        with self.assertRaises(decide.DecisionDenied) as caught:
            decide.freeze(self.root, self.proposal(
                invocation, budget={"minutes": 20, "plan_budget_minutes": 200}))
        self.assertEqual(caught.exception.reason, "plan_budget_mismatch")


class SubmitChainTest(RealFixture):
    """Task 6 §8: submit ↔ real brief/decide/action_store/panel_evidence."""

    def _build_root(self) -> Path:
        fixture = TS._build_fixture(self.tmp, panels_for="passing")
        self.fixture = fixture
        root = fixture["root"]
        self.root = root
        self._graph_dirs()
        self._write_graph()   # replaces the hand-written decision entity
        return root

    def _settle_a_basis(self, minutes: float = 10.0) -> dict:
        invocation = {"command": "train", "plan_id": PLAN, "hypothesis_id": HYP,
                      "effective": {"minutes": minutes}}
        proposal = self.proposal(invocation, budget={"minutes": minutes,
                                                     "plan_budget_minutes": CEILING})
        basis_id = decide.freeze(self.root, proposal)
        action = A.reserve(self.root, basis_id, invocation)
        A.record(action, "STARTED", {})
        A.record(action, "PENDING_SETTLEMENT", {})
        self.close_round(action)
        return {"decision_id": basis_id, "action": action}

    def _freeze_submit(self, basis: dict, minutes: float = 20.0) -> tuple[str, dict]:
        invocation = dict(self.fixture["invocation"])
        invocation["plan_id"] = PLAN
        invocation["hypothesis_id"] = HYP
        invocation["basis"] = {"action_id": basis["action"],
                               "decision_id": basis["decision_id"]}
        proposal = self.proposal(invocation, purpose="SUBMIT",
                                 budget={"minutes": minutes,
                                         "plan_budget_minutes": CEILING})
        return decide.freeze(self.root, proposal), invocation

    def test_1_a_frozen_submit_verifies_and_preflights(self):
        """§8.1+§8.3+§8.4+§8.6: real verify, real basis folding, real panels."""
        basis = self._settle_a_basis()
        decision_id, invocation = self._freeze_submit(basis)

        answer = decide.verify(self.root, decision_id, invocation)
        self.assertTrue(answer["authorized"])
        block = answer["authorization"]
        self.assertEqual(block["decision"], "RUN")
        self.assertEqual(block["purpose"], "SUBMIT")
        self.assertEqual(block["plan_id"], PLAN)
        self.assertEqual(block["budget_minutes"], 20.0)

        report = S.submit(self.root, decision_id, execute=False)
        self.assertEqual(report["status"], "PRECHECK_OK", report["refusals"])
        self.assertEqual(report["external_calls"], 0)

    def test_2_a_real_submit_permit_after_a_settled_run(self):
        """§8.7: the F3 shape under the real authorization block.

        The settled run spent 90 of the 100-minute plan; the SUBMIT decision repeats
        those 90 minutes.  Only the TRAIN ledger counts, so the permit is granted --
        and a further 20-minute training still does not fit (90 + 20 > 100).
        """
        basis = self._settle_a_basis(minutes=90.0)
        decision_id, invocation = self._freeze_submit(basis, minutes=90.0)

        action = A.reserve(self.root, decision_id, invocation)
        row = [e for e in A.events(self.root) if e["action_id"] == action][0]
        self.assertEqual(row["detail"]["usage"], "SUBMIT")
        # the probe never executes: VOID closes the task debt the permit opened
        A.record(action, "VOID", {"reason": "probe: never executed"})

        second = {"command": "train", "plan_id": PLAN, "hypothesis_id": "H:wheel:g3-02",
                  "effective": {"minutes": 20.0}}
        second_id = decide.freeze(self.root, self.proposal(
            second, budget={"minutes": 20.0, "plan_budget_minutes": CEILING}))
        with self.assertRaises(A.ActionDenied) as caught:
            A.reserve(self.root, second_id, second)
        self.assertIn("minutes used", str(caught.exception))

    def test_3_a_missing_owner_policy_refuses_the_preflight(self):
        """§8.5: the policy is read from the real owner path; absent means refuse."""
        basis = self._settle_a_basis()
        decision_id, _ = self._freeze_submit(basis)
        (self.state_dir / "submission-policy.json").unlink()
        report = S.submit(self.root, decision_id, execute=False)
        self.assertEqual(report["status"], "REFUSED")
        codes = {item["code"] for item in report["refusals"]}
        self.assertIn("quota_limit_missing", codes)
        self.assertNotIn("decision_denied", codes)


if __name__ == "__main__":
    unittest.main(verbosity=2)
