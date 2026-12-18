#!/usr/bin/env python3.12
"""NC tests for scripts/kb/governance_hours.py (F5 P3 ledger estimator).

Every test builds a throwaway sessions directory and runs the real CLI.  The
tests are negative controls for the estimator's known failure modes:

  * cross-midnight splitting must use the local timezone, not UTC;
  * overlapping sessions must be unioned, never double counted;
  * the 5-minute gap threshold must be frozen with 3/10 sensitivity reported;
  * records with a missing/broken timestamp must be excluded and disclosed;
  * governance attribution must come from toolCall paths (not cwd), and a
    segment mixing governance and business tool calls must land in MIXED so
    the category sum never exceeds total active time;
  * a large file must be processed by streaming without losing counts;
  * ``model_usage`` cross-check excludes background purposes by name.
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


def _msg(ts: datetime | None, role: str, tools: list[tuple[str, str]] | None = None) -> dict:
    content = []
    for name, arg in tools or []:
        content.append({"type": "toolCall", "name": name, "arguments": {"path": arg, "i": arg}})
    rec = {"type": "message", "message": {"role": role, "content": content}}
    if ts is not None:
        rec["timestamp"] = _iso(ts)
    return rec


def _usage(ts: datetime, purpose: str, duration_ms: float) -> dict:
    return {"type": "model_usage", "timestamp": _iso(ts), "purpose": purpose, "duration": duration_ms}


def _write_session(root: Path, project: str, name: str, records: list[dict | str]) -> None:
    d = root / project
    d.mkdir(parents=True, exist_ok=True)
    with (d / name).open("w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(rec if isinstance(rec, str) else json.dumps(rec, ensure_ascii=False))
            fh.write("\n")


def _run(root: Path, extra: list[str] | None = None) -> dict:
    with tempfile.TemporaryDirectory() as outtmp:
        out = Path(outtmp) / "ledger.json"
        cmd = [sys.executable, str(SCRIPT), "--sessions", str(root), "--out", str(out),
               "--tz", "Asia/Shanghai", "--min-messages", "1"]
        cmd += extra or []
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if r.returncode != 0:
            raise AssertionError(f"CLI failed rc={r.returncode}\nstdout={r.stdout}\nstderr={r.stderr}")
        return json.loads(out.read_text(encoding="utf-8"))


def _gov(ts: datetime, name: str = "read", path: str = "/r/scripts/kb/decide.py") -> dict:
    return _msg(ts, "assistant", [(name, path)])


def _raw_msg(ts: datetime, name: str, args: dict) -> dict:
    return {"type": "message", "timestamp": _iso(ts), "message": {
        "role": "assistant",
        "content": [{"type": "toolCall", "name": name, "arguments": args}]}}


def _biz(ts: datetime) -> dict:
    return _msg(ts, "assistant", [("read", "/tmp/unrelated_file.py")])


class GovernanceHoursTests(unittest.TestCase):
    def test_gap_break_and_sensitivity(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj", "s.jsonl", [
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
            _write_session(root, "proj", "s.jsonl", [_gov(a), _gov(b)])
            led = _run(root)
            daily = {d["date"]: d["active_minutes"] for d in led["daily"]}
            self.assertAlmostEqual(daily["2026-12-01"], 2.0, places=3)
            self.assertAlmostEqual(daily["2026-12-02"], 2.0, places=3)
            self.assertAlmostEqual(led["totals"]["active_minutes"], 4.0, places=3)

    def test_overlapping_sessions_are_unioned(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj", "a.jsonl", [_gov(base), _gov(base + timedelta(minutes=5))])
            _write_session(root, "proj", "b.jsonl", [_gov(base + timedelta(minutes=2)),
                                                     _gov(base + timedelta(minutes=7))])
            led = _run(root)
            self.assertAlmostEqual(led["totals"]["active_minutes"], 7.0, places=3)

    def test_missing_timestamp_and_bad_line_disclosed(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj", "s.jsonl", [
                _gov(base),
                _msg(None, "assistant", [("read", "/r/scripts/kb/decide.py")]),
                "{not json",
                _gov(base + timedelta(minutes=3)),
            ])
            led = _run(root)
            cov = led["coverage"]
            self.assertEqual(cov["lines_parse_failed"], 1)
            self.assertEqual(cov["missing_timestamp"], 1)
            self.assertAlmostEqual(led["totals"]["active_minutes"], 3.0, places=3)

    def test_governance_attribution_and_mixed_partition(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj", "s.jsonl", [
                # pure governance maintenance segment: 10:00..10:05
                _gov(base), _gov(base + timedelta(minutes=5)),
                # break >5m
                # mixed segment: 10:20 gov + biz, 10:25 both
                _msg(base + timedelta(minutes=20), "assistant",
                     [("read", "/r/scripts/kb/decide.py"), ("read", "/tmp/x.py")]),
                _biz(base + timedelta(minutes=25)),
                # business-only segment 11:00..11:03
                _biz(base + timedelta(minutes=60)),
                _biz(base + timedelta(minutes=63)),
            ])
            led = _run(root)
            cats = led["totals"]["by_category"]
            self.assertAlmostEqual(cats.get("GOV_MAINTENANCE", 0), 5.0, places=3)
            self.assertAlmostEqual(cats.get("MIXED", 0), 5.0, places=3)
            self.assertAlmostEqual(cats.get("BUSINESS_OR_UNKNOWN", 0), 3.0, places=3)
            total = led["totals"]["active_minutes"]
            self.assertAlmostEqual(sum(cats.values()), total, places=3)
            self.assertLessEqual(sum(cats.values()), total + 1e-6)

    def test_fault_repair_and_development_classification(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj", "s.jsonl", [
                _msg(base, "assistant", [("edit", "/r/scripts/kb/decide.py: 修复 bug")]),
                _msg(base + timedelta(minutes=3), "assistant", [("edit", "/r/scripts/kb/new_gate.py")]),
                _msg(base + timedelta(minutes=20), "assistant",
                     [("write", "/r/scripts/kb/governance_hours.py")]),
                _msg(base + timedelta(minutes=23), "assistant",
                     [("read", "/r/scripts/kb/governance_hours.py")]),
            ])
            led = _run(root)
            cats = led["totals"]["by_category"]
            self.assertAlmostEqual(cats.get("GOV_FAULT_REPAIR", 0), 3.0, places=3)
            self.assertAlmostEqual(cats.get("GOV_DEVELOPMENT", 0), 3.0, places=3)

    def test_dev_write_with_bug_word_in_content_is_not_fault_repair(self) -> None:
        # regression: the pre-fix matcher scanned the whole serialized toolCall
        # (including document content) for repair words, so a governance script
        # write whose body mentions "bug" was mislabeled FAULT_REPAIR and
        # GOV_DEVELOPMENT collapsed to minutes.  Content is not the label.
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj", "s.jsonl", [
                _raw_msg(base, "write", {"path": "/r/scripts/kb/governance_hours.py",
                                         "i": "Add the P3 ledger estimator",
                                         "content": "this gate finds a bug and fixes it"}),
                _raw_msg(base + timedelta(minutes=4), "read", {"path": "/r/scripts/kb/x.py"}),
            ])
            led = _run(root)
            cats = led["totals"]["by_category"]
            self.assertAlmostEqual(cats.get("GOV_DEVELOPMENT", 0), 4.0, places=3)
            self.assertAlmostEqual(cats.get("GOV_FAULT_REPAIR", 0), 0.0, places=3)

    def test_repair_intent_on_dev_path_is_fault_repair(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj", "s.jsonl", [
                _raw_msg(base, "edit", {"i": "fix the broken gate in scripts/kb",
                                        "path": "/r/scripts/kb/decide.py"}),
                _raw_msg(base + timedelta(minutes=4), "read", {"path": "/r/scripts/kb/x.py"}),
            ])
            led = _run(root)
            cats = led["totals"]["by_category"]
            self.assertAlmostEqual(cats.get("GOV_FAULT_REPAIR", 0), 4.0, places=3)

    def test_large_file_streams_all_messages(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        recs = []
        # 1500 messages, 30s apart -> continuous, last at +749.5 min = 12.49h
        for i in range(1500):
            recs.append(_gov(base + timedelta(seconds=30 * i)))
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj", "big.jsonl", recs)
            led = _run(root)
            self.assertEqual(led["coverage"]["user_assistant_messages"], 1500)
            self.assertAlmostEqual(led["totals"]["active_minutes"], 1499 * 0.5, places=2)
            for d in led["daily"]:
                self.assertLessEqual(d["active_minutes"], 1440.0)
                self.assertTrue(d["assertion_le_24h"])

    def test_model_usage_crosscheck_filters_background(self) -> None:
        base = datetime(2026, 12, 2, 10, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_session(root, "proj", "s.jsonl", [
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
