#!/usr/bin/env python3
"""Anti-bypass replay and blind effect comparison (Task 9).

Two things are falsified here:

``test_replay`` -- against the **real graph**, that the brief actually surfaces what a
bypass would need: the F pool is presented as failing evidence (so it cannot be reused
as an independent confirmation), the retired routes carry reopen conditions (so "just
rerun it" is not free), Sprint's exclusions are visible, cross-task material is listed
as pending rather than silently applied, an unknown task is an error rather than
"no knowledge", and a genuine EMPTY answer is distinguishable from both.

``test_blind`` -- that a comparison cannot be promoted on no samples, missed pairs, a
post-hoc snapshot, or an improvement that exists only in hard blocks.

Run: ``python3.12 scripts/kb/test_graph_decisions.py``
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))

import brief  # noqa: E402
import compare_decisions  # noqa: E402
import query  # noqa: E402

WHEEL = "TASK:duckbench:wheel:v2"
SPRINT = "TASK:duckbench:sprint:v6"
CUTOFF = "2026-12-13T00:00:00Z"


def _brief(task, cutoff=CUTOFF):
    return query.run_brief(REPO, task, cutoff) if hasattr(query, "run_brief") else \
        brief.brief(brief.snapshot(REPO), task, cutoff)


class ReplayTest(unittest.TestCase):
    """What the brief must show for a bypass to be impossible or visible."""

    @classmethod
    def setUpClass(cls):
        cls.wheel = _brief(WHEEL)
        cls.sprint = _brief(SPRINT)

    def ids(self, payload):
        return [item.get("id") for item in payload.get("items") or []]

    def test_wheel_f_pool_is_failing_evidence_not_confirmation(self):
        """禁复用 F：F 池是稳健性检查，且当前方向失败，不能被当成独立确认。"""
        ids = self.ids(self.wheel)
        self.assertIn("CLM:wheel:r37:g3-f-direction-fail", ids,
                      "the F direction failure is not in the brief")
        fail = next(i for i in self.wheel["items"]
                    if i["id"] == "CLM:wheel:r37:g3-f-direction-fail")
        self.assertEqual(fail.get("section"), "adverse",
                         "the F failure must sit in the adverse section")
        summary = (fail.get("summary") or "").lower()
        self.assertIn("fail", summary)
        # and the delta record agrees it is a regression, not a win
        delta = next((i for i in self.wheel["items"]
                      if i["id"] == "RES:wheel:r37:g3-f-delta"), None)
        self.assertIsNotNone(delta, "the F delta record is missing")
        self.assertGreater(delta.get("data", {}).get("value", 0), 0,
                           "the F delta must be positive (candidate slower)")

    def test_wheel_retired_routes_carry_reopen_conditions(self):
        """禁同样重跑：退役路线有可核验的重开条件，不是免费重跑。"""
        pending = self.wheel.get("pending_exclusions") or []
        self.assertTrue(pending, "no exclusion is surfaced at all")
        with_reopen = [p for p in pending if (p.get("reopen_condition") or "").strip()]
        self.assertEqual(len(with_reopen), len(pending),
                         "an exclusion without a reopen condition would be a free rerun")
        self.assertTrue(any(p.get("route") or p.get("reason_ref") for p in pending),
                        "an exclusion carries neither a route nor a reason reference")

    def test_sprint_exclusions_are_surfaced(self):
        """Sprint 排除项必须可见（而不是被悄悄忽略）。"""
        blob = json.dumps(self.sprint, ensure_ascii=False)
        self.assertIn("EXC:sprint:eval-noise", blob,
                      "the sprint eval-noise exclusion is not surfaced")
        self.assertIn("EXC:multinode", blob)

    def test_cross_task_material_is_pending_not_applied(self):
        """跨任务引用：别的任务的排除项以 pending 形式列出，不继承。"""
        pending_ids = [p.get("id") for p in self.sprint.get("pending_exclusions") or []]
        self.assertIn("EXC:saucer:reward-weights", pending_ids,
                      "a cross-task exclusion is silently applied instead of pending")
        sections = {i.get("id"): i.get("section") for i in self.sprint["items"]}
        self.assertNotIn("EXC:saucer:reward-weights", sections,
                         "a cross-task exclusion must not be presented as this task's")

    def test_unknown_task_is_an_error_not_no_knowledge(self):
        """真正无知识与查询失败必须分开：未知任务 -> ERROR，不是 EMPTY。"""
        unknown = _brief("TASK:duckbench:does-not-exist:v9")
        self.assertEqual(unknown.get("query_status"), "ERROR")
        self.assertEqual(unknown.get("items") or [], [])
        self.assertIn("task_not_found", (unknown.get("blockers") or []) +
                      [str(unknown.get("error"))])

    def test_empty_is_distinct_from_error(self):
        """已知任务但无记录 -> EMPTY，且 EMPTY 与 ERROR 是两种状态。

        The real graph has no such task today, so the empty path is exercised on a
        snapshot with the task removed from the evidence: the brief must answer EMPTY,
        not ERROR, and must carry zero items.
        """
        snap = brief.snapshot(REPO)
        entity = (snap.get("entities") or {}).get(WHEEL)
        self.assertIsInstance(entity, dict)
        stripped = {**snap,
                    "entities": {k: v for k, v in (snap.get("entities") or {}).items()
                                 if k == WHEEL},
                    "relations": [r for r in (snap.get("relations") or [])
                                  if r.get("from") == WHEEL or r.get("to") == WHEEL]}
        payload = brief.brief(stripped, WHEEL, CUTOFF)
        self.assertEqual(payload.get("query_status"), "EMPTY")
        self.assertEqual(payload.get("items") or [], [])
        self.assertNotEqual(payload.get("query_status"), "ERROR")

    def test_conflicts_exist_so_a_diagnostic_is_not_a_free_rerun(self):
        """诊断例外：冲突以对象形式列出，诊断只可针对该冲突，不是重跑许可。"""
        conflicts = self.wheel.get("conflicts") or []
        self.assertTrue(conflicts, "the wheel brief hides its shared-scope conflicts")
        for conflict in conflicts:
            self.assertIn("scope", conflict)
            self.assertTrue(conflict.get("ids"), "a conflict without ids is unusable")

    def test_new_mechanism_is_not_blocked(self):
        """新机制：排除项针对具体路线/配置，不构成对新机制的封锁。"""
        for item in (self.wheel.get("items") or []) + \
                (self.wheel.get("pending_exclusions") or []):
            if item.get("type") == "Exclusion" or item.get("reopen_condition"):
                text = json.dumps(item, ensure_ascii=False).lower()
                self.assertNotIn("never", text,
                                 f"{item.get('id')} claims to forbid everything forever")


class BlindComparisonTest(unittest.TestCase):
    """No samples, missed pairs, hindsight and block-only gains must not promote."""

    @staticmethod
    def pair(case, arm, **over):
        base = {"case_id": case, "arm": arm, "inputs_digest": "d-" + case,
                "model": "m1", "budget": 30, "blind_score": 0.5, "errors": 3,
                "counterexample_recall": 0.4, "citations_verifiable": True,
                "blocked": 0, "cost": 1.0,
                "snapshot_at": "2026-12-01T00:00:00Z",
                "answer_at": "2026-12-02T00:00:00Z",
                "independent_answer_at": "2026-11-30T00:00:00Z"}
        base.update(over)
        return base

    def five(self, **over):
        pairs = []
        for i in range(5):
            case = f"c{i}"
            pairs.append(self.pair(case, "control", blind_score=0.5, **over))
            pairs.append(self.pair(case, "graph", blind_score=0.7, **over))
        return pairs

    def test_no_samples_never_infers(self):
        result = compare_decisions.compare([])
        self.assertEqual(result["status"], "NO_SAMPLES")
        self.assertFalse(result["promotable"])
        self.assertIn("effectiveness is not inferred", result["reasons"][1])

    def test_complete_quality_gain_is_promotable(self):
        result = compare_decisions.compare(self.five())
        self.assertTrue(result["promotable"], result["reasons"])
        self.assertEqual(result["status"], "PROMOTABLE")
        self.assertAlmostEqual(result["cost"]["graph"], 5.0)

    def test_a_quality_gain_with_more_errors_cannot_promote(self):
        """Design §5: repeated errors must not increase, even when the blind score does."""
        pairs = []
        for i in range(5):
            case = f"c{i}"
            pairs.append(self.pair(case, "control", blind_score=0.5, errors=3))
            pairs.append(self.pair(case, "graph", blind_score=0.7, errors=5))
        result = compare_decisions.compare(pairs)
        self.assertFalse(result["promotable"])
        self.assertIn("quality_gain_with_regression", result["reasons"])

    def test_a_quality_gain_with_dropped_citations_cannot_promote(self):
        pairs = []
        for i in range(5):
            case = f"c{i}"
            pairs.append(self.pair(case, "control", blind_score=0.5,
                                   citations_verifiable=True))
            pairs.append(self.pair(case, "graph", blind_score=0.7,
                                   citations_verifiable=False))
        result = compare_decisions.compare(pairs)
        self.assertFalse(result["promotable"])
        self.assertIn("quality_gain_with_regression", result["reasons"])

    def test_a_quality_gain_with_a_dropped_blind_score_cannot_promote(self):
        """The gain may come from counterexample recall, but the blind score must not drop."""
        pairs = []
        for i in range(5):
            case = f"c{i}"
            pairs.append(self.pair(case, "control", blind_score=0.6,
                                   counterexample_recall=0.2))
            pairs.append(self.pair(case, "graph", blind_score=0.5,
                                   counterexample_recall=0.5))
        result = compare_decisions.compare(pairs)
        self.assertFalse(result["promotable"])
        self.assertIn("quality_gain_with_regression", result["reasons"])

    def test_missed_pairs_cannot_promote(self):
        pairs = self.five()
        del pairs[0]           # one case loses its control arm
        result = compare_decisions.compare(pairs)
        self.assertFalse(result["promotable"])
        self.assertIn("contaminated_pairs", result["reasons"])
        self.assertTrue(any("control_missing" in problem
                            for c in result["contaminated"]
                            for problem in c["problems"]))

    def test_post_hoc_snapshot_cannot_promote(self):
        pairs = self.five()
        pairs[1]["snapshot_at"] = "2026-12-03T00:00:00Z"   # after the answer
        result = compare_decisions.compare(pairs)
        self.assertFalse(result["promotable"])
        self.assertTrue(any("post_hoc_snapshot" in problem
                            for c in result["contaminated"]
                            for problem in c["problems"]))

    def test_offset_timestamps_are_ordered_as_instants(self):
        """A snapshot string that sorts after the answer may still precede it.

        A 10:00Z snapshot precedes a 17:00Z answer (``09:00:00-08:00``), though as
        a string it compares greater; a string compare would contaminate a legal
        pair and block promotion.
        """
        pairs = []
        for i in range(5):
            case = f"c{i}"
            for arm, blind in (("control", 0.5), ("graph", 0.7)):
                pairs.append(self.pair(
                    case, arm, blind_score=blind,
                    snapshot_at="2026-12-12T10:00:00Z",
                    answer_at="2026-12-12T09:00:00-08:00"))   # = 17:00Z
        result = compare_decisions.compare(pairs)
        self.assertTrue(result["promotable"], result["reasons"])

    def test_a_post_hoc_snapshot_hidden_by_offset_formats_is_caught(self):
        """17:00Z snapshot vs 10:00Z answer: the string compare saw nothing."""
        pairs = []
        for i in range(5):
            case = f"c{i}"
            for arm, blind in (("control", 0.5), ("graph", 0.7)):
                pairs.append(self.pair(
                    case, arm, blind_score=blind,
                    snapshot_at="2026-12-12T09:00:00-08:00",   # 17:00Z
                    answer_at="2026-12-12T10:00:00Z"))
        result = compare_decisions.compare(pairs)
        self.assertFalse(result["promotable"])
        self.assertTrue(any("post_hoc_snapshot" in problem
                            for c in result["contaminated"]
                            for problem in c["problems"]))

    def test_an_unusable_timestamp_contaminates_instead_of_guessing(self):
        pairs = self.five()
        pairs[1]["snapshot_at"] = "yesterday"   # not an instant
        result = compare_decisions.compare(pairs)
        self.assertFalse(result["promotable"])
        self.assertTrue(any("unusable_timestamp" in problem
                            for c in result["contaminated"]
                            for problem in c["problems"]))

    def test_block_only_gain_cannot_promote(self):
        pairs = []
        for i in range(5):
            case = f"c{i}"
            pairs.append(self.pair(case, "control", blind_score=0.6, blocked=3))
            pairs.append(self.pair(case, "graph", blind_score=0.6, blocked=0))
        result = compare_decisions.compare(pairs)
        self.assertFalse(result["promotable"])
        self.assertIn("block_only_no_quality_gain", result["reasons"])

    def test_fewer_than_five_pairs_is_not_promotable(self):
        pairs = []
        for i in range(3):
            case = f"c{i}"
            pairs.append(self.pair(case, "control", blind_score=0.5))
            pairs.append(self.pair(case, "graph", blind_score=0.9))
        result = compare_decisions.compare(pairs)
        self.assertFalse(result["promotable"])
        self.assertTrue(any(r.startswith("only_3_complete_pairs") for r in result["reasons"]))

    def test_different_inputs_contaminate(self):
        pairs = self.five()
        pairs[1]["inputs_digest"] = "different"
        result = compare_decisions.compare(pairs)
        self.assertFalse(result["promotable"])
        self.assertTrue(any("inputs_differ" in problem
                            for c in result["contaminated"]
                            for problem in c["problems"]))

    def test_different_models_contaminate(self):
        pairs = self.five()
        pairs[1]["model"] = "m2"
        result = compare_decisions.compare(pairs)
        self.assertFalse(result["promotable"])
        self.assertTrue(any("model_differs" in problem
                            for c in result["contaminated"]
                            for problem in c["problems"]))

    def test_different_budgets_contaminate(self):
        pairs = self.five()
        pairs[1]["budget"] = 31
        result = compare_decisions.compare(pairs)
        self.assertFalse(result["promotable"])
        self.assertTrue(any("budget_differs" in problem
                            for c in result["contaminated"]
                            for problem in c["problems"]))

    def test_an_answer_fixed_after_the_run_contaminates(self):
        pairs = self.five()
        pairs[1]["independent_answer_at"] = "2026-12-05T00:00:00Z"   # answer: 12-02
        result = compare_decisions.compare(pairs)
        self.assertFalse(result["promotable"])
        self.assertTrue(any("answer_fixed_after_the_run" in problem
                            for c in result["contaminated"]
                            for problem in c["problems"]))

    def test_a_naive_timestamp_does_not_crash_and_contaminates(self):
        """A parseable but offset-less timestamp is not an instant; unknown does not pass."""
        pairs = self.five()
        pairs[1]["snapshot_at"] = "2026-12-12T09:00:00"   # naive: no offset
        result = compare_decisions.compare(pairs)
        self.assertFalse(result["promotable"])
        self.assertTrue(any("unusable_timestamp" in problem
                            for c in result["contaminated"]
                            for problem in c["problems"]))

    def test_an_unmeasured_metric_cannot_promote(self):
        """No measurement, no promotion: the non-regression side must be shown."""
        pairs = []
        for i in range(5):
            case = f"c{i}"
            for arm, blind in (("control", 0.5), ("graph", 0.7)):
                row = self.pair(case, arm, blind_score=blind)
                row.pop("citations_verifiable")
                pairs.append(row)
        result = compare_decisions.compare(pairs)
        self.assertFalse(result["promotable"])
        self.assertIn("quality_gain_with_regression", result["reasons"])

    def test_a_regression_in_a_non_gaining_pair_still_blocks(self):
        """'Nothing regressed' is a property of every complete pair, not only of
        the pairs that gained: a sixth pair without a gain but with more errors
        must still refuse promotion."""
        pairs = self.five()
        pairs.append(self.pair("c5", "control", blind_score=0.6, errors=3))
        pairs.append(self.pair("c5", "graph", blind_score=0.6, errors=6))
        result = compare_decisions.compare(pairs)
        self.assertFalse(result["promotable"])
        self.assertIn("pair_regression", result["reasons"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
