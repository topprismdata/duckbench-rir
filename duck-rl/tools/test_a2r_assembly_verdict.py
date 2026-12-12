#!/usr/bin/env python3
"""Behaviour tests for the A2R assembly verdict tool.

The tool is the authoritative implementation of DG-1's acceptance statistics, so the
tests pin the SIGNS and the SCALES of every gate: a genuine distribution-wide improvement
must PASS, a tail-only artifact must not, and an incomplete panel JSON must be refused
loudly instead of crashing or silently measuring something else.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "a2r_assembly_verdict.py"


def write_panel(path: Path, result: float, rows: list[dict]) -> None:
    path.write_text(json.dumps({"result": result, "seeds": rows}))


def uniform_rows(offset: float, n: int = 32) -> list[dict]:
    return [{"seed": s, "result": 2.274 + offset, "finish_t": 2.29 + offset,
             "falls": 0, "finished": True} for s in range(n)]


class Verdict(unittest.TestCase):
    def run_tool(self, cand: Path, ctrl: Path, label: str = "T") -> tuple[int, str]:
        r = subprocess.run([sys.executable, str(TOOL), str(cand), str(ctrl), label],
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def test_uniform_improvement_passes(self):
        """A candidate that is 24 ms faster on EVERY seed is the shape DG-1 accepts."""
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            write_panel(td / "c.json", 2.250, uniform_rows(-0.024))
            write_panel(td / "k.json", 2.274, uniform_rows(0.0))
            code, out = self.run_tool(td / "c.json", td / "k.json")
            self.assertEqual(code, 0, out)
            self.assertIn("=> PASS", out)
            self.assertIn("CI lower>=-20ms True", out)

    def test_uniform_regression_does_not_pass(self):
        """The same shape with the candidate slower must not pass."""
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            write_panel(td / "c.json", 2.298, uniform_rows(+0.024))
            write_panel(td / "k.json", 2.274, uniform_rows(0.0))
            code, out = self.run_tool(td / "c.json", td / "k.json")
            self.assertEqual(code, 0, out)
            self.assertIn("=> NOT CONFIRMED", out)

    def test_tail_only_artifact_is_flagged_and_does_not_pass(self):
        """Gain concentrated in the fast tail, median unmoved: DG-1 calls this a shape artifact."""
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            # 8 seeds 200 ms faster, 24 seeds unchanged -> best half gains a lot, median does not.
            rows_c = []
            rows_k = []
            for s in range(32):
                off = -0.200 if s < 8 else 0.0
                rows_c.append({"seed": s, "result": 2.274 + off, "finish_t": 2.29 + off,
                               "falls": 0, "finished": True})
                rows_k.append({"seed": s, "result": 2.274, "finish_t": 2.29,
                               "falls": 0, "finished": True})
            write_panel(td / "c.json", 2.274 - (8 / 32) * 0.200, rows_c)
            write_panel(td / "k.json", 2.274, rows_k)
            code, out = self.run_tool(td / "c.json", td / "k.json")
            self.assertEqual(code, 0, out)
            self.assertIn("=> NOT CONFIRMED", out)
            self.assertIn("SHAPE ARTIFACT WARNING", out)

    def test_missing_headline_is_refused(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            (td / "c.json").write_text(json.dumps({"seeds": uniform_rows(0.0)}))
            write_panel(td / "k.json", 2.274, uniform_rows(0.0))
            code, out = self.run_tool(td / "c.json", td / "k.json")
            self.assertNotEqual(code, 0)
            self.assertIn("no numeric 'result' headline", out)

    def test_different_seed_sets_are_refused(self):
        """Two panels on different seed bands cannot be paired: their headlines come from
        different populations. The tool must refuse, not intersect silently."""
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            write_panel(td / "c.json", 2.000, [
                {"seed": s, "result": 2.0, "finish_t": 2.0, "falls": 0, "finished": True}
                for s in range(8, 40)])
            write_panel(td / "k.json", 2.050, [
                {"seed": s, "result": 2.05, "finish_t": 2.05, "falls": 0, "finished": True}
                for s in range(32, 64)])
            code, out = self.run_tool(td / "c.json", td / "k.json")
            self.assertNotEqual(code, 0)
            self.assertIn("different seeds", out)
            self.assertNotIn("=> PASS", out)

    def test_boolean_headline_is_refused(self):
        """`True` is an int in Python; a boolean headline is not a measurement."""
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            (td / "c.json").write_text(json.dumps({"result": True, "seeds": uniform_rows(0.0)}))
            write_panel(td / "k.json", 2.274, uniform_rows(0.0))
            code, out = self.run_tool(td / "c.json", td / "k.json")
            self.assertNotEqual(code, 0)
            self.assertIn("no numeric 'result' headline", out)

    def test_empty_seed_rows_are_refused_not_crashed(self):
        """A truncated panel JSON must be refused loudly, not crash on an empty median."""
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            write_panel(td / "c.json", 2.25, [])
            write_panel(td / "k.json", 2.274, uniform_rows(0.0))
            code, out = self.run_tool(td / "c.json", td / "k.json")
            self.assertNotEqual(code, 0, out)
            self.assertNotIn("Traceback", out, "an incomplete panel must be refused, not crash")
            self.assertIn("no seed rows", out)


if __name__ == "__main__":
    unittest.main()
