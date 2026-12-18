#!/usr/bin/env python3.12
"""NC tests for scripts/kb/governance_hours.py (F5 P3 ledger estimator).

Every test builds a throwaway sessions directory and runs the real CLI.  The
tests are negative controls for the estimator's known failure modes:

  * cross-midnight splitting must use the local timezone, not UTC;
  * overlapping sessions must be unioned, never double counted;
  * the 5-minute gap threshold must be frozen with 3/10 sensitivity reported;
  * records with a missing/broken timestamp must be excluded and disclosed;
  * nested (third-level) session files must be scanned;
  * attribution comes only from the paths/commands a toolCall targets -- never
    from content it writes -- and session bookkeeping tools are neutral;
  * governance development / fault repair are told apart by intent, with word
    boundaries, so "prefix"/"fixture"/a "bug" in a document body cannot turn a
    development write into FAULT_REPAIR;
  * edit toolCalls carry their path in several shapes (``path``, the
    ``[path#TAG]`` header of ``input``, ``@@:open``) and a continuation edit
    inherits the file it continues;
  * a segment mixing governance and business targets lands in MIXED so the
    category sum equals total active time;
  * ``model_usage`` cross-check excludes background purposes by name, and the
    model-busy union of overlapping calls is not summed.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "governance_hours.py"
TZ = timezone(timedelta(hours=8))


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def _call(name: str, args: dict) -> dict:
    return {"type": "toolCall", "name": name, "arguments": args}


def _msg(ts: datetime | None, role: str, calls: list[dict] | None = None,
         duration_ms: float | None = None) -> dict:
    message = {"role": role, "content": list(calls or [])}
    if duration_ms is not None:
        message["duration"] = duration_ms
    rec = {"type": "message", "message": message}
    if ts is not None:
        rec["timestamp"] = _iso(ts)
    return rec


def _usage(ts: datetime, purpose: str, duration_ms: float) -> dict:
    return {"type": "model_usage", "timestamp": _iso(ts), "purpose": purpose, "duration": duration_ms}


def _write_session(root: Path, rel: str, records: list) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(rec if isinstance(rec, str) else json.dumps(rec, ensure_ascii=False))
            fh.write("\n")


def _run(root: Path, extra: list[str] | None = None) -> dict:
    with tempfile.TemporaryDirectory() as outtmp:
        out = Path(outtmp) / "ledger.json"
        cmd = [sys.executable, str(SCRIPT), "--sessions", str(root), "--out", str(out),
               "--tz", "Asia/Shanghai", "--min-messages", "1"]
        cmd += extra or []
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            raise AssertionError(f"CLI failed rc={r.returncode}\nstdout={r.stdout}\nstderr={r.stderr}")
        return json.loads(out.read_text(encoding="utf-8"))


def _gov(ts: datetime, path: str = "/r/scripts/kb/decide.py") -> dict:
    return _msg(ts, "assistant", [_call("read", {"path": path, "i": "Read " + path})])


def _biz(ts: datetime) -> dict:
    return _msg(ts, "assistant", [_call("read", {"path": "/tmp/unrelated_file.py", "i": "Read tmp"})])


class GovernanceHoursTests(unittest.TestCase):
    def test_gap_break_and_sensitivity(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/s.jsonl", [
                _gov(base), _gov(base + timedelta(minutes=4)),
                _gov(base + timedelta(minutes=14)),
            ])
            led = _run(root)
            self.assertAlmostEqual(led["totals"]["active_minutes"], 4.0, places=3)
            self.assertAlmostEqual(led["sensitivity"]["3"]["active_minutes"], 0.0, places=3)
            self.assertAlmostEqual(led["sensitivity"]["10"]["active_minutes"], 14.0, places=3)

    def test_cross_midnight_uses_local_timezone(self) -> None:
        # 23:58 and 00:02 local (+08:00) => 2026-12-01T15:58Z and 2026-12-01T16:02Z.
        a = datetime(2026, 12, 1, 15, 58, tzinfo=timezone.utc)
        b = datetime(2026, 12, 1, 16, 2, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/s.jsonl", [_gov(a), _gov(b)])
            led = _run(root)
            daily = {d["date"]: d["active_minutes"] for d in led["daily"]}
            self.assertAlmostEqual(daily["2026-12-01"], 2.0, places=3)
            self.assertAlmostEqual(daily["2026-12-02"], 2.0, places=3)
            self.assertAlmostEqual(led["totals"]["active_minutes"], 4.0, places=3)

    def test_overlapping_sessions_are_unioned(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/a.jsonl", [_gov(base), _gov(base + timedelta(minutes=5))])
            _write_session(root, "proj/b.jsonl", [_gov(base + timedelta(minutes=2)),
                                                  _gov(base + timedelta(minutes=7))])
            led = _run(root)
            self.assertAlmostEqual(led["totals"]["active_minutes"], 7.0, places=3)

    def test_nested_session_files_are_scanned(self) -> None:
        # subagent sessions live one level deeper: sessions/<project>/<parent>/<name>.jsonl
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/parent-session.jsonl", [_gov(base), _gov(base + timedelta(minutes=3))])
            _write_session(root, "proj/parent-session/f4b-replica.jsonl",
                           [_gov(base + timedelta(minutes=60)), _gov(base + timedelta(minutes=64))])
            led = _run(root)
            self.assertEqual(led["coverage"]["files_reported"], 2)
            self.assertEqual(led["coverage"]["user_assistant_messages"], 4)
            self.assertAlmostEqual(led["totals"]["active_minutes"], 7.0, places=3)

    def test_missing_timestamp_and_bad_line_disclosed(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/s.jsonl", [
                _gov(base),
                _msg(None, "assistant", [_call("read", {"path": "/r/scripts/kb/decide.py"})]),
                "{not json",
                _gov(base + timedelta(minutes=3)),
            ])
            led = _run(root)
            cov = led["coverage"]
            self.assertEqual(cov["lines_parse_failed"], 1)
            self.assertEqual(cov["missing_timestamp"], 1)
            self.assertAlmostEqual(led["totals"]["active_minutes"], 3.0, places=3)

    def test_only_target_fields_attribute_governance(self) -> None:
        # a /tmp report that quotes a kb/K87 link is not governance work; the
        # link sits in the content the agent wrote, not in a path it touched.
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/s.jsonl", [
                _msg(base, "assistant", [_call("write", {
                    "path": "/tmp/report.md", "i": "Write report",
                    "content": "see [K87](https://github.com/x/y/blob/main/kb/K87-f5.md) and scripts/kb/decide.py"})]),
                _biz(base + timedelta(minutes=4)),
            ])
            led = _run(root)
            cats = led["totals"]["by_category"]
            self.assertAlmostEqual(cats.get("BUSINESS", 0), 4.0, places=3)
            self.assertEqual(cats.get("GOV_MAINTENANCE", 0) + cats.get("MIXED", 0), 0.0)

    def test_bookkeeping_tools_are_neutral(self) -> None:
        # "edit scripts/kb + todo" is one governance action plus bookkeeping,
        # not a mix of governance and business; a todo-only turn has no path
        # evidence and lands in UNKNOWN.
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/s.jsonl", [
                _msg(base, "assistant", [
                    _call("edit", {"i": "Add gate", "path": "/r/scripts/kb/new_gate.py",
                                   "old_string": "a", "new_string": "b"}),
                    _call("todo", {"i": "Plan", "op": "init", "list": [{"items": ["scripts/kb/x"]}]})]),
                _msg(base + timedelta(minutes=3), "assistant", [
                    _call("context_notes", {"i": "Save", "text": "kb/K87 notes"})]),
                _msg(base + timedelta(minutes=6), "assistant", [
                    _call("wait", {"i": "Wait"})]),
            ])
            led = _run(root)
            cats = led["totals"]["by_category"]
            self.assertAlmostEqual(cats.get("GOV_DEVELOPMENT", 0), 3.0, places=3)
            self.assertAlmostEqual(cats.get("UNKNOWN", 0), 3.0, places=3)
            self.assertAlmostEqual(cats.get("MIXED", 0), 0.0, places=3)

    def test_governance_attribution_and_mixed_partition(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/s.jsonl", [
                # pure governance maintenance segment: 10:00..10:05
                _gov(base), _gov(base + timedelta(minutes=5)),
                # mixed message: one governance target + one business target
                _msg(base + timedelta(minutes=20), "assistant", [
                    _call("read", {"path": "/r/scripts/kb/decide.py", "i": "Read decide"}),
                    _call("read", {"path": "/tmp/x.py", "i": "Read tmp"})]),
                _biz(base + timedelta(minutes=25)),
                # business-only segment 11:00..11:03
                _biz(base + timedelta(minutes=60)),
                _biz(base + timedelta(minutes=63)),
            ])
            led = _run(root)
            cats = led["totals"]["by_category"]
            self.assertAlmostEqual(cats.get("GOV_MAINTENANCE", 0), 5.0, places=3)
            self.assertAlmostEqual(cats.get("MIXED", 0), 5.0, places=3)
            self.assertAlmostEqual(cats.get("BUSINESS", 0), 3.0, places=3)
            total = led["totals"]["active_minutes"]
            self.assertAlmostEqual(sum(cats.values()), total, places=3)
            self.assertLessEqual(sum(cats.values()), total + 1e-6)

    def test_unknown_overlap_does_not_outvote_governance(self) -> None:
        # a concurrent session that leaves no path evidence (pure text /
        # bookkeeping only) must not turn governance wall clock into MIXED;
        # only business evidence does.
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/gov.jsonl", [_gov(base), _gov(base + timedelta(minutes=5))])
            _write_session(root, "proj/unknown.jsonl", [
                _msg(base + timedelta(minutes=1), "assistant", [_call("todo", {"i": "Plan", "op": "init"})]),
                _msg(base + timedelta(minutes=4), "assistant", [_call("context_notes", {"i": "Save", "text": "x"})])])
            # control: business evidence over the same clock does make MIXED
            _write_session(root, "proj/biz.jsonl", [
                _biz(base + timedelta(minutes=10)), _biz(base + timedelta(minutes=13))])
            led = _run(root)
            cats = led["totals"]["by_category"]
            self.assertAlmostEqual(cats.get("GOV_MAINTENANCE", 0), 5.0, places=3)
            self.assertAlmostEqual(cats.get("UNKNOWN", 0), 0.0, places=3)
            # the control sits on its own clock, so it is plain BUSINESS
            self.assertAlmostEqual(cats.get("BUSINESS", 0), 3.0, places=3)
            self.assertAlmostEqual(cats.get("MIXED", 0), 0.0, places=3)

    def test_fault_repair_and_development_classification(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/s.jsonl", [
                _msg(base, "assistant", [_call("edit", {
                    "i": "fix the broken gate", "path": "/r/scripts/kb/decide.py",
                    "old_string": "a", "new_string": "b"})]),
                _msg(base + timedelta(minutes=3), "assistant", [_call("edit", {
                    "i": "Add new gate", "path": "/r/scripts/kb/new_gate.py",
                    "old_string": "a", "new_string": "b"})]),
                _msg(base + timedelta(minutes=20), "assistant", [_call("write", {
                    "i": "Write estimator", "path": "/r/scripts/kb/governance_hours.py", "content": "x"})]),
                _gov(base + timedelta(minutes=23)),
            ])
            led = _run(root)
            cats = led["totals"]["by_category"]
            self.assertAlmostEqual(cats.get("GOV_FAULT_REPAIR", 0), 3.0, places=3)
            self.assertAlmostEqual(cats.get("GOV_DEVELOPMENT", 0), 3.0, places=3)

    def test_dev_write_with_bug_word_in_content_is_not_fault_repair(self) -> None:
        # the content is what the agent wrote, not the activity label
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/s.jsonl", [
                _msg(base, "assistant", [_call("write", {
                    "path": "/r/scripts/kb/governance_hours.py", "i": "Add the P3 ledger estimator",
                    "content": "this gate finds a bug and fixes it"})]),
                _gov(base + timedelta(minutes=4)),
            ])
            led = _run(root)
            cats = led["totals"]["by_category"]
            self.assertAlmostEqual(cats.get("GOV_DEVELOPMENT", 0), 4.0, places=3)
            self.assertAlmostEqual(cats.get("GOV_FAULT_REPAIR", 0), 0.0, places=3)

    def test_substring_repair_traps_do_not_fire(self) -> None:
        # "prefix" contains fix, "fixture" contains fix; word boundaries keep a
        # development write a development write even when the path or intent
        # mentions fixtures or prefixes.
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/s.jsonl", [
                _msg(base, "assistant", [_call("write", {
                    "i": "Add fixture for prefix handling", "path": "/r/scripts/kb/test_fixture_prefix.py",
                    "content": "def test_prefix_fixture(): ..."})]),
                _gov(base + timedelta(minutes=4)),
            ])
            led = _run(root)
            cats = led["totals"]["by_category"]
            self.assertAlmostEqual(cats.get("GOV_DEVELOPMENT", 0), 4.0, places=3)
            self.assertAlmostEqual(cats.get("GOV_FAULT_REPAIR", 0), 0.0, places=3)

    def test_edit_input_header_paths_are_parsed(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/s.jsonl", [
                # [path#TAG] header with the ~/ abbreviation
                _msg(base, "assistant", [_call("edit", {
                    "i": "Update validate", "input": "[~/r/scripts/kb/validate.py#68FE]\nPUT 1.=1:\n+x"})]),
                # continuation edit: no path of its own, inherits the file above
                _msg(base + timedelta(minutes=3), "assistant", [_call("edit", {
                    "i": "Continue", "input": "PUT >9:\n+y"})]),
                # @@:open header
                _msg(base + timedelta(minutes=6), "assistant", [_call("edit", {
                    "i": "Update rule", "input": "@@:open /r/sop-package/rules/R8.yaml\n@@:find\na\n@@:rep\nb"})]),
                _gov(base + timedelta(minutes=9)),
            ])
            led = _run(root)
            self.assertAlmostEqual(led["totals"]["by_category"].get("GOV_DEVELOPMENT", 0), 9.0, places=3)

    def test_bash_write_to_governance_code_is_development(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/s.jsonl", [
                _msg(base, "assistant", [_call("bash", {
                    "i": "Create script", "command": "cat > /r/scripts/kb/new.py <<'EOF'\nprint(1)\nEOF"})]),
                # a redirect whose target is /tmp is maintenance, not development
                _msg(base + timedelta(minutes=3), "assistant", [_call("bash", {
                    "i": "Run validate", "command": "cd /r && python3 scripts/kb/validate.py > /tmp/out.txt"})]),
                _gov(base + timedelta(minutes=6)),
            ])
            led = _run(root)
            cats = led["totals"]["by_category"]
            self.assertAlmostEqual(cats.get("GOV_DEVELOPMENT", 0), 3.0, places=3)
            self.assertAlmostEqual(cats.get("GOV_MAINTENANCE", 0), 3.0, places=3)

    def test_large_file_streams_all_messages(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        recs = [_gov(base + timedelta(seconds=30 * i)) for i in range(1500)]
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/big.jsonl", recs)
            led = _run(root)
            self.assertEqual(led["coverage"]["user_assistant_messages"], 1500)
            self.assertAlmostEqual(led["totals"]["active_minutes"], 1499 * 0.5, places=2)
            for d in led["daily"]:
                self.assertLessEqual(d["active_minutes"], 1440.0)
                self.assertTrue(d["assertion_le_24h"])

    def test_model_busy_union_is_not_summed(self) -> None:
        # two concurrent 10-minute model calls cover the same wall clock: the
        # busy union is 10 minutes, not 20; a long call before the first
        # counted message is invisible to the gap proxy but visible here.
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/a.jsonl", [_msg(base + timedelta(minutes=10), "assistant", [], 600_000)])
            _write_session(root, "proj/b.jsonl", [_msg(base + timedelta(minutes=10), "assistant", [], 600_000)])
            led = _run(root)
            self.assertAlmostEqual(led["totals"]["active_minutes"], 0.0, places=3)
            self.assertAlmostEqual(led["model_busy_union_minutes"], 10.0, places=3)
            self.assertAlmostEqual(sum(led["session_attributed_minutes"].values()), 0.0, places=3)

    def test_model_usage_crosscheck_filters_background(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj/s.jsonl", [
                _gov(base),
                _usage(base, "title", 60_000),
                _usage(base, "memory", 120_000),
                _usage(base, "completion", 180_000),
            ])
            led = _run(root)
            mu = led["model_usage_crosscheck"]
            self.assertAlmostEqual(mu["included_minutes"], 3.0, places=3)
            self.assertEqual(mu["purposes"]["title"]["count"], 1)
            self.assertIn("title", mu["background_purposes"])
            self.assertIn("memory", mu["background_purposes"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
