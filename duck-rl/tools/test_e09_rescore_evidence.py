#!/usr/bin/env python3
"""Tests for the archived E09 DNF re-score generator (and its own mutation sensitivity).

The generator owns the penalised screen evidence; these tests pin that it reproduces the
archived bytes exactly, that the proof it writes is self-consistent, and that the DNF penalty
is load-bearing (a mutation that removes it must change the product - otherwise the test would
be vacuous).
"""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import e09_launch_timing as elt  # noqa: E402
import e09_rescore_evidence as gen  # noqa: E402

PACKAGE = HERE.parent / "kb" / "evidence" / "e09-launch-timing-2026-12-10"


class TestRescoreGenerator(unittest.TestCase):
    def setUp(self):
        self.raw_path = PACKAGE / gen.RAW_NAME
        self.scored_path = PACKAGE / gen.SCORED_NAME
        self.reproof_path = PACKAGE / gen.REPROOF_NAME
        self.raw = json.loads(self.raw_path.read_text(encoding="utf-8"))
        self.archived = self.scored_path.read_bytes()

    def _recompute(self):
        return gen.canonical(gen.build_scored(
            self.raw, gen._sha256_file(self.raw_path),
            gen._sha256_file(HERE / "e09_launch_timing.py"),
            gen._sha256_file(HERE / "e09_rescore_evidence.py")))

    def test_recomputes_the_archived_product_byte_for_byte(self):
        self.assertEqual(self._recompute(), self.archived)

    def test_emitting_into_a_fresh_package_reproduces_the_archived_bytes(self):
        with tempfile.TemporaryDirectory() as td:
            pkg = Path(td) / "pkg"
            pkg.mkdir()
            shutil.copyfile(self.raw_path, pkg / gen.RAW_NAME)
            gen.main(["--package", str(pkg), "--emit"])
            self.assertEqual((pkg / gen.SCORED_NAME).read_bytes(), self.archived)

    def test_emit_refuses_to_overwrite_a_different_product(self):
        with tempfile.TemporaryDirectory() as td:
            pkg = Path(td) / "pkg"
            pkg.mkdir()
            shutil.copyfile(self.raw_path, pkg / gen.RAW_NAME)
            (pkg / gen.SCORED_NAME).write_bytes(b'{"bogus": true}\n')
            with self.assertRaises(SystemExit):
                gen.main(["--package", str(pkg), "--emit"])
            self.assertEqual((pkg / gen.SCORED_NAME).read_bytes(), b'{"bogus": true}\n')

    def test_reproof_is_self_consistent(self):
        reproof = json.loads(self.reproof_path.read_text(encoding="utf-8"))
        self.assertTrue(reproof["byte_identical"])
        self.assertEqual(reproof["result"], "PASS")
        self.assertEqual(reproof["episodes_consumed"], 0)
        self.assertEqual(reproof["input"]["sha256"], gen._sha256_file(self.raw_path))
        self.assertEqual(reproof["product"]["sha256"], gen._sha256_file(self.scored_path))
        self.assertEqual(reproof["recomputed_sha256"], reproof["product"]["sha256"])
        self.assertEqual(reproof["code"]["sha256"],
                         gen._sha256_file(HERE / "e09_launch_timing.py"))

    def test_the_dnf_penalty_is_in_the_product(self):
        scored = json.loads(self.archived)
        penalised = [row for s in scored["schedules"] for row in s["per_seed"]
                     if row["dnf_penalised"]]
        self.assertTrue(penalised, "the screen had DNF seeds; none were penalised")
        for row in penalised:
            self.assertEqual(row["scored"]["total"], elt.DNF_TOTAL_S)
            first_meter = row["scored"]["first_meter"]
            tail = row["scored"]["tail"]
            if first_meter is None:
                # the duck never reached 1 m: the tail is undefined (null in the archived JSON)
                # and the gate fails closed
                self.assertIsNone(tail)
            else:
                self.assertAlmostEqual(tail, elt.DNF_TOTAL_S - first_meter)

    def test_terminal_verdict_is_no_signal_in_grid(self):
        scored = json.loads(self.archived)
        self.assertEqual(scored["summary"]["qualifying_schedules"], 0)
        self.assertEqual(scored["summary"]["terminal_verdict"], "NO_SIGNAL_IN_GRID")
        self.assertEqual(scored["summary"]["episodes"]["screen"], 88)
        self.assertEqual(scored["summary"]["episodes"]["cap"], 136)
        self.assertEqual(scored["summary"]["episodes_consumed_by_this_rescore"], 0)

    # --- mutation sensitivity: a regressed penalty must change the bytes ------------------
    def test_mutation_removing_the_dnf_penalty_changes_the_product(self):
        def unpenalised(row):
            return (float(row["first_meter"]), float(row["tail"]), float(row["total"]))

        with mock.patch.object(elt, "_scored", unpenalised):
            mutated = self._recompute()
        self.assertNotEqual(mutated, self.archived,
                            "the test would be vacuous: removing the penalty left the bytes equal")

    # --- the falls branch needs its own fixture -------------------------------------------
    # The archived screen data cannot exercise the `falls > 0` branch on its own: every
    # recorded fall is also a non-finish, so dropping the branch would leave these bytes
    # equal. The branch is therefore pinned on a synthetic row - a record that claims a
    # finish but whose forensics show a fall - and the archive proves the penalty as a
    # whole is load-bearing.
    _FALL_ROW = {"seed": 0, "finished": True, "falls": 1, "first_meter": 1.0,
                 "tail": 0.96, "total": 1.96, "n": 118, "forensics": {}}

    def test_the_falls_branch_penalises_a_record_that_claims_a_finish(self):
        scored = gen._scored_rows([dict(self._FALL_ROW)])[0]
        self.assertTrue(scored["dnf_penalised"])
        self.assertEqual(scored["scored"]["total"], elt.DNF_TOTAL_S)

    def test_mutation_dropping_the_falls_branch_changes_that_scoring(self):
        def only_unfinished(row):
            return not row["finished"]

        with mock.patch.object(elt, "is_dnf", only_unfinished):
            mutated = gen._scored_rows([dict(self._FALL_ROW)])[0]
        self.assertFalse(mutated["dnf_penalised"])
        self.assertNotEqual(mutated["scored"]["total"], elt.DNF_TOTAL_S)


if __name__ == "__main__":
    unittest.main()
