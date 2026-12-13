"""R7 Phase A screen tests (review findings 1 and 2).

1. The headline must be the CLI's own `result` — the house rule in
   `duck-rl/tools/a2r_assembly_verdict.py` is explicit that recomputing it from
   the 2-dp `finish_t` measures something the board does not.
2. A seed that fails decoding/reconciliation, or that never finishes, must be
   excluded from the paired statistics rather than crash the screen or pollute
   the medians. Finding 2 also covers the fall-timing readers: they indexed
   `segs[arm][seed]["t_finish"]` directly, so a REJECTed seed that also fell
   raised TypeError after segments.tsv was written but before the verdict.
"""
from __future__ import annotations

import importlib.util
import math
import statistics
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
W = HERE.parents[1]
sys.path.insert(0, str(HERE))
SCRIPT = W / "experiments" / "sprint-r7-donor-2026-12-13" / "phase_a_screen.py"

spec = importlib.util.spec_from_file_location("phase_a_screen", SCRIPT)
screen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(screen)  # must not run main()


class HeadlineTest(unittest.TestCase):
    def test_headline_is_the_cli_result_not_a_recomputation(self):
        panel = {"result": 2.236, "seeds": [{"seed": 8, "finish_t": 2.26, "finished": True}]}
        self.assertEqual(screen.headline(panel), 2.236)

    def test_headline_keeps_the_cli_number_even_when_it_looks_rounded(self):
        panel = {"result": 2.27, "seeds": [{"seed": 8, "finish_t": 2.2557, "finished": True}]}
        self.assertEqual(screen.headline(panel), 2.27)


class PairCommonTest(unittest.TestCase):
    OK = {"t_finish": 2.0}

    def test_excludes_a_rejected_seed(self):
        a = {8: self.OK, 9: None, 10: self.OK}
        b = {8: self.OK, 9: self.OK, 10: self.OK}
        self.assertEqual(screen.pair_common(a, b), [8, 10])

    def test_excludes_a_seed_that_never_reached_the_line(self):
        a = {8: self.OK, 9: {"t_finish": None}}
        b = {8: self.OK, 9: self.OK}
        self.assertEqual(screen.pair_common(a, b), [8])

    def test_keeps_only_seeds_present_in_both(self):
        self.assertEqual(screen.pair_common({8: self.OK, 9: self.OK}, {9: self.OK}), [9])


class DecideTest(unittest.TestCase):
    """The prereg's HOLD clause: any DNF or any seed lost to a REJECT means no verdict."""

    SEG_FAST = {"seg_start": -1.0, "seg_mid": -2.0, "seg_finish": -21.0, "t_finish": -37.0}
    SEG_SLOW = {"seg_start": 3.0, "seg_mid": 3.5, "seg_finish": 2.6, "t_finish": 7.9}

    def test_exploit_when_headline_passes_and_total_median_is_negative(self):
        self.assertEqual(screen.decide(34.0, self.SEG_FAST, dnf=0, n_paired=32), "EXPLOIT+EXPLORE")

    def test_explore_when_only_a_segment_is_fast(self):
        self.assertEqual(screen.decide(2.0, self.SEG_FAST, dnf=0, n_paired=32), "EXPLORE")

    def test_hold_when_the_total_is_slower(self):
        self.assertEqual(screen.decide(-28.0, self.SEG_SLOW, dnf=0, n_paired=32), "HOLD")

    def test_hold_when_any_seed_was_lost(self):
        self.assertEqual(screen.decide(34.0, self.SEG_FAST, dnf=0, n_paired=31), "HOLD")

    def test_hold_when_any_seed_did_not_finish(self):
        self.assertEqual(screen.decide(34.0, self.SEG_FAST, dnf=1, n_paired=32), "HOLD")


class MedianCiTest(unittest.TestCase):
    def test_ci_does_not_depend_on_call_order(self):
        diffs = [-41.0, -35.0, -30.0, -50.0, -20.0, -33.0, -44.0, -28.0]
        first = screen.median_ci(diffs)
        screen.median_ci([5.0, 6.0, 7.0, 8.0])
        self.assertEqual(first, screen.median_ci(diffs))

    def test_an_empty_comparison_is_what_would_raise(self):
        # Documents the hazard the caller guards: statistics.median([]) is a hard
        # error, so the empty case must be intercepted before it gets here.
        with self.assertRaises(statistics.StatisticsError):
            screen.median_ci([])


class SegmentMediansTest(unittest.TestCase):
    KEY = ("seg_start", "seg_mid", "seg_finish", "t_finish")

    def segs(self, *finishes):
        return {8 + i: {k: t for k, t in zip(self.KEY, (0.5, 1.0, 0.7, f))}
                for i, f in enumerate(finishes)}

    def test_an_arm_with_no_paired_seeds_reports_nan_instead_of_raising(self):
        # An arm whose 32 seeds are ALL rejected leaves `common` empty. The verdict
        # loop used to call statistics.median([]) here and die with StatisticsError
        # before writing a single verdict.
        seg_med, lines = screen.segment_medians(self.segs(2.0), self.segs(2.1), [])
        for key in self.KEY:
            self.assertTrue(key in seg_med, key)
            self.assertTrue(math.isnan(seg_med[key]), key)
        self.assertEqual(len(lines), 4)
        self.assertIn("no paired seeds (n=0)", lines[0])

    def test_paired_seeds_reproduce_median_ci(self):
        a, b = self.segs(2.0, 2.1), self.segs(2.2, 2.3)
        seg_med, lines = screen.segment_medians(a, b, [8, 9])
        # (2.0 - 2.2) s and (2.1 - 2.3) s, in ms: constant -200.0, so the CI collapses.
        expect, lo, hi = screen.median_ci([-200.0, -200.0])
        self.assertAlmostEqual(seg_med["t_finish"], expect, places=9)
        self.assertEqual((lo, hi), (-200.0, -200.0))
        self.assertIn("n=2", lines[3])

    def test_a_lost_arm_holds_even_with_nan_in_place_of_medians(self):
        # The lost-seed clause must fire before any NaN can reach the EXPLOIT/EXPLORE
        # comparison, so a rejected arm can never be promoted by an unpaired median.
        seg_med, _ = screen.segment_medians(self.segs(2.0), self.segs(2.1), [])
        self.assertEqual(screen.decide(-37.0, seg_med, 0, 0), "HOLD")


class PanelPreflightTest(unittest.TestCase):
    def _panel(self, **over):
        base = {
            "valid": True,
            "on_site": "no",
            "seeds": [{"seed": s} for s in range(8, 40)],
        }
        base.update(over)
        return base

    def test_rejects_a_wrong_seed_band(self):
        p = self._panel(seeds=[{"seed": s} for s in range(100, 116)])
        with self.assertRaises(AssertionError):
            screen.preflight_panel(p, "dg11r")

    def test_rejects_a_wrong_seed_count(self):
        p = self._panel(seeds=[{"seed": s} for s in range(8, 39)])
        with self.assertRaises(AssertionError):
            screen.preflight_panel(p, "dg11r")

    def test_rejects_an_invalid_or_on_site_panel(self):
        with self.assertRaises(AssertionError):
            screen.preflight_panel(self._panel(valid=False), "dg11r")
        with self.assertRaises(AssertionError):
            screen.preflight_panel(self._panel(on_site="yes"), "dg11r")


class PairCommonStatusTest(unittest.TestCase):
    def test_excludes_a_seed_whose_reconciliation_failed(self):
        """A seed that decodes but misses milestones.finish_t by >1 frame must not pair."""
        ok = {"t_finish": 2.0, "status": "OK"}
        bad = {"t_finish": 2.0, "status": "REJECT"}
        self.assertEqual(screen.pair_common({8: ok, 9: bad}, {8: ok, 9: ok}), [8])

    def test_a_seed_without_a_status_key_is_accepted(self):
        ok = {"t_finish": 2.0}
        self.assertEqual(screen.pair_common({8: ok}, {8: ok}), [8])


class ExtractTrajsTest(unittest.TestCase):
    def test_gunzips_and_verifies_against_the_digest(self):
        import gzip
        import hashlib
        import tempfile

        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            payload = b"DUCKTRJ1" + b"\x00" * 40
            gzdir = td / "gz"
            gzdir.mkdir()
            (gzdir / "seed-8.traj.gz").write_bytes(gzip.compress(payload))
            expected = {"seed-8.traj": hashlib.sha256(payload).hexdigest()}
            out = screen.extract_trajs(gzdir, expected, td / "out")
            self.assertEqual((out / "seed-8.traj").read_bytes(), payload)

    def test_rejects_a_digest_mismatch(self):
        import gzip
        import tempfile

        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            gzdir = td / "gz"
            gzdir.mkdir()
            (gzdir / "seed-8.traj.gz").write_bytes(gzip.compress(b"not the pinned bytes"))
            with self.assertRaises(ValueError):
                screen.extract_trajs(gzdir, {"seed-8.traj": "0" * 64}, td / "out")


class FallTimingRejectTest(unittest.TestCase):
    """The fall readers must tolerate a REJECTed seed (stored as None)."""

    # seed 8 fell at 2.80 s and finished at 3.00 s -> before the line.
    # seed 9 fell at 5.00 s and finished at 4.00 s -> after the line.
    # seed 10 was REJECTed: no fall info in its panel row, None in segs.
    PANEL = {
        "seeds": [
            {"seed": 8, "falls": True, "first_fall_t": 2.80},
            {"seed": 9, "falls": True, "first_fall_t": 5.00},
            {"seed": 10, "falls": False, "first_fall_t": None},
        ]
    }
    SEGS = {8: {"t_finish": 3.00}, 9: {"t_finish": 4.00}, 10: None}

    def test_a_rejected_seed_that_fell_does_not_raise(self):
        panel = {"seeds": [{"seed": 10, "falls": True, "first_fall_t": 1.00}]}
        self.assertEqual(screen.fall_before_line(panel, {10: None}), [])

    def test_counts_only_falls_that_precede_the_finish(self):
        self.assertEqual(screen.fall_before_line(self.PANEL, self.SEGS), [8])

    def test_seg_t_is_none_for_a_missing_or_rejected_seed(self):
        self.assertIsNone(screen.seg_t(self.SEGS, 10))
        self.assertIsNone(screen.seg_t(self.SEGS, 99))
        self.assertEqual(screen.seg_t(self.SEGS, 8), 3.00)

    def test_first_fall_range_handles_an_arm_that_never_falls(self):
        self.assertEqual(screen.first_fall_range(self.PANEL), (2.80, 5.00))
        self.assertIsNone(screen.first_fall_range({"seeds": [{"seed": 8, "first_fall_t": None}]}))


class BestHalfUnroundedTest(unittest.TestCase):
    def test_uses_the_unrounded_milestone_when_present(self):
        seeds = [
            {"finished": True, "finish_t": 2.26, "milestones": {"finish_t": 2.2595856216437378}},
            {"finished": True, "finish_t": 2.28, "milestones": {"finish_t": 2.2790120633198976}},
        ]
        self.assertAlmostEqual(screen.best_half(seeds), 2.2595856216437378, places=9)


if __name__ == "__main__":
    unittest.main()
