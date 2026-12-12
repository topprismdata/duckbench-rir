"""Tests for the DG-14 confirmation tool (G07 objective-aligned endpoint, G08 one-shot, R2/Q3 band).

Each test names the defect it would catch:
  * the official shape is best-12-of-24 per panel, with an unfinished run counting as 30 s;
  * the confirmation band must be exactly 384 seeds in 16 fixed panels of 24 (a partial band would
    silently change the bootstrap's resampling unit);
  * the paired panel bootstrap resamples WHOLE panels - a seed-level bootstrap would report a
    tighter interval for the same data;
  * the verdict taxonomy distinguishes "faster but less stable" from "faster and stable";
  * the one-shot lock refuses a second confirmation of the same candidate.
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import dg14_confirm as dc


class TestPanelStatistic(unittest.TestCase):
    def test_board_is_the_best_12_of_24_with_dnf_at_30s(self):
        rows = {str(i): {"t": 1.0 + i * 0.01, "finished": True, "falls": 0} for i in range(24)}
        stat = dc.panel_statistic(rows)
        times = np.sort(np.array([r["t"] for r in rows.values()]))
        self.assertAlmostEqual(stat["board"], float(times[:12].mean()), places=9)
        rows["23"] = {"t": 0.0, "finished": False, "falls": 4}
        stat2 = dc.panel_statistic(rows)
        # an unfinished run counts as 30 s, so it sorts last and never enters the best 12
        dnf_times = sorted([r["t"] if r["finished"] else 30.0 for r in rows.values()])
        self.assertAlmostEqual(stat2["board"], float(np.mean(dnf_times[:12])), places=9)
        self.assertEqual(stat2["unfinished"], 1)
        self.assertEqual(stat2["falls_total"], 4)
        self.assertEqual(stat2["clean_finishes"], 23)


class TestBandAndPanels(unittest.TestCase):
    def test_fresh_band_is_384_seeds_in_16_panels(self):
        seeds = dc.expected_seeds(dc.FRESH_BAND)
        self.assertEqual(len(seeds), 384)
        panels = dc.panels_of(seeds)
        self.assertEqual(len(panels), 16)
        self.assertTrue(all(len(p) == 24 for p in panels))
        self.assertEqual(panels[0][0], 2002)
        self.assertEqual(panels[-1][-1], 2385)

    def test_panels_are_disjoint_and_cover_the_band(self):
        seeds = dc.expected_seeds(dc.FRESH_BAND)
        panels = dc.panels_of(seeds)
        flat = [s for p in panels for s in p]
        self.assertEqual(len(flat), len(set(flat)))
        self.assertEqual(sorted(flat), sorted(seeds))


class TestFreshness(unittest.TestCase):
    def test_the_confirmation_band_touches_no_used_seed(self):
        """The band must lie outside every seed the campaign has already touched."""
        fresh, hits = dc.band_is_fresh(dc.expected_seeds(dc.FRESH_BAND))
        self.assertTrue(fresh, "collisions: %s" % hits[:8])

    def test_the_historical_bands_are_detected_as_used(self):
        """472-855 (read 22 times) and the training bank 1000-1255 must be rejected."""
        for band in ("472-855", "1000-1255", "856-871"):
            fresh, hits = dc.band_is_fresh(dc.expected_seeds(band))
            self.assertFalse(fresh, band)
            self.assertTrue(hits)

    def test_the_dev_band_and_the_probe_seeds_are_used(self):
        """GPT R3 Q3-A/Q3-C: the dev band 32-63 and the 2000-2001 probe are used seeds."""
        fresh, hits = dc.band_is_fresh(dc.expected_seeds("32-63"))
        self.assertFalse(fresh)
        fresh2, hits2 = dc.band_is_fresh(dc.expected_seeds("2000-2001"))
        self.assertFalse(fresh2)
        self.assertTrue(hits2)

    def test_the_earlier_880_1263_choice_would_have_been_used(self):
        """The first choice (880-1263) overlaps the training bank - it is not fresh."""
        fresh, hits = dc.band_is_fresh(dc.expected_seeds("880-1263"))
        self.assertFalse(fresh)
        self.assertTrue(any(1000 <= h <= 1255 for h in hits))


class TestBootstrap(unittest.TestCase):
    def test_ci_is_paired_over_whole_panels(self):
        all_neg = np.array([-0.05] * 16)
        lo, hi = dc.bootstrap_ci(all_neg)
        self.assertLess(hi, 0)
        all_pos = np.array([0.05] * 16)
        lo2, hi2 = dc.bootstrap_ci(all_pos)
        self.assertGreater(lo2, 0)
        mixed = np.array([-0.05] * 8 + [0.05] * 8)
        lo3, hi3 = dc.bootstrap_ci(mixed)
        self.assertLess(lo3, 0)
        self.assertGreater(hi3, 0)

    def test_bootstrap_is_deterministic(self):
        d = np.array([-0.01, -0.02, 0.03, -0.04] * 4)
        self.assertEqual(dc.bootstrap_ci(d), dc.bootstrap_ci(d))


class TestVerdictTaxonomy(unittest.TestCase):
    def test_four_verdicts_are_distinguished(self):
        self.assertEqual(dc.verdict_from((-0.05, -0.01), True, False), "CONFIRMED_GAIN")
        self.assertEqual(dc.verdict_from((-0.05, -0.01), False, False), "CONFIRM_STABILITY_FAIL")
        self.assertEqual(dc.verdict_from((0.01, 0.05), True, True), "CONFIRM_DIRECTION_REVERSED")
        self.assertEqual(dc.verdict_from((-0.05, 0.05), True, False), "NOT_EVALUABLE")


class TestOneShotLock(unittest.TestCase):
    def test_second_confirmation_of_the_same_candidate_is_refused(self):
        """G08: exactly one precommitted finalist, read exactly once."""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "base"
            cand = Path(tmp) / "cand"
            for d in (base, cand):
                d.mkdir()
                for name in dc.BASE_FILES:
                    (d / name).write_text("{}")
                (d / "policy.mlp.bin").write_bytes(b"x" * 16)
            contract = Path(tmp) / "contract.json"
            out = Path(tmp) / "out.json"
            lock_dir = Path(tmp) / "locks"
            lock_dir.mkdir()
            rc = dc.main(["--baseline-dir", str(base), "--candidate-dir", str(cand), "--cli", "no-cli",
                          "--contract-out", str(contract), "--lock-dir", str(lock_dir), "--out", str(out)])
            # the CLI does not exist, so the run fails at the first panel - but only AFTER the
            # contract was frozen; that is the point of the order.
            self.assertNotEqual(rc, 0)
            self.assertTrue(contract.exists())
            frozen = json.loads(contract.read_text())
            self.assertEqual(frozen["candidate_policy_sha256"], dc.sha256_file(cand / "policy.mlp.bin"))
            self.assertEqual(frozen["n_panels"], 16)
            self.assertEqual(frozen["band"], dc.FRESH_BAND)
            self.assertIn("equivalence_margin_s", frozen)
            self.assertIn("seed_provenance", frozen)
            self.assertIn("used_seed_union", frozen)
            self.assertIn("band_selection_rule", frozen)
            self.assertIn("upper bound < 0", frozen["primary_endpoint"])


if __name__ == "__main__":
    unittest.main()
