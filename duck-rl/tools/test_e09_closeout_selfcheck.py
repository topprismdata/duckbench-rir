#!/usr/bin/env python3
"""Tests for the P7 closeout self-check.

The self-check is a gate: if it is vacuous, the closeout record can drift silently. These tests
run it against the real repository state and then against deliberately mutated documents, to
prove it actually rejects a wrong claim.
"""
import contextlib
import io
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import e09_closeout_selfcheck as sc  # noqa: E402


class TestCloseoutSelfcheck(unittest.TestCase):
    def test_the_real_closeout_passes_every_check(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = sc.main()
        self.assertEqual(rc, 0, buf.getvalue())
        self.assertIn("checks passed", buf.getvalue())

    def test_a_wrong_claim_value_is_rejected(self):
        doc = (sc.ROOT / sc.DOC_REL).read_text(encoding="utf-8")
        mutated = doc.replace("| episodes_screen | 88 |", "| episodes_screen | 99 |")
        self.assertNotEqual(mutated, doc, "the mutation did not apply")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = sc.main(mutated)
        self.assertEqual(rc, 1)
        self.assertIn("every claim matches closeout.json", buf.getvalue())

    def test_a_cited_unarchived_telemetry_is_rejected(self):
        doc = (sc.ROOT / sc.DOC_REL).read_text(encoding="utf-8")
        mutated = doc.replace("## 1. 终态", "## 1. 终态\n\nup32 1->0，直立计数佐证。", 1)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = sc.main(mutated)
        self.assertEqual(rc, 1)
        self.assertIn("does not cite 'up32'", buf.getvalue())

    def test_a_dropped_claim_id_is_rejected(self):
        doc = (sc.ROOT / sc.DOC_REL).read_text(encoding="utf-8")
        mutated = "\n".join(line for line in doc.splitlines()
                            if not line.startswith("| episodes_confirm |"))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = sc.main(mutated)
        self.assertEqual(rc, 1)
        self.assertIn("every required claim id is in the table", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
