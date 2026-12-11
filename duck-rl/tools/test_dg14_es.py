"""DG-14 search-tool tests: the invariants the GPT protocol review (round 1) pinned down.

Each test names the defect it would catch, because a test that cannot fail is worse than no test:

  * G04 the dev fitness must average the fastest 16 of 32 dev seeds (a "best16" that silently
    averaged 24 of them would read a different, more tail-optimised objective);
  * the official DNF rule: a run that never finishes counts as 30 s;
  * G06 stability: total fall events, seeds with a fall, clean finishes and DNF are four
    different quantities, and a candidate that is faster but less stable is infeasible;
  * the mutable byte interval: a mutation may only touch [784360, 791584) of the blob and a
    zero-mutation round trip must reproduce the baseline byte-for-byte;
  * the band guard: the search may never evaluate the confirm band or the reserved band;
  * the ES update must truncate by rank (an update that averaged the whole antithetic population
    has a mean equal to the centre and would apply a zero shift for ever);
  * the 1/5 rule must compare against the moving centre, not against the frozen base.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import dg14_es as dg

SPEC = {
    "format": "duck-mlp/1",
    "input_dim": 61,
    "output_dim": 14,
    "layers": [
        {"in": 61, "out": 512, "weight_offset": 122, "bias_offset": 31354},
        {"in": 512, "out": 256, "weight_offset": 31866, "bias_offset": 162938},
        {"in": 256, "out": 128, "weight_offset": 163194, "bias_offset": 195962},
        {"in": 128, "out": 14, "weight_offset": 196090, "bias_offset": 197882},
    ],
}


def rows_from_times(times, finished=None, falls=None):
    finished = finished if finished is not None else [True] * len(times)
    falls = falls if falls is not None else [0] * len(times)
    return {str(i): {"t": float(t), "finished": bool(finished[i]), "falls": int(falls[i])}
            for i, t in enumerate(times)}


class TestFitness(unittest.TestCase):
    def test_best16_averages_the_fastest_16_of_32(self):
        """The dev objective is the fastest half - 16 of the 32 dev seeds, not 24."""
        rows = rows_from_times(list(range(1, 33)))
        value, _ = dg.fitness(rows, "best16")
        self.assertAlmostEqual(value, np.mean(list(range(1, 17))))
        value12, _ = dg.fitness(rows, "best12")
        self.assertAlmostEqual(value12, np.mean(list(range(1, 13))))
        value_mean, _ = dg.fitness(rows, "mean")
        self.assertAlmostEqual(value_mean, np.mean(list(range(1, 33))))

    def test_unfinished_run_counts_as_thirty_seconds(self):
        """The official rule: a run that never finishes counts as 30 s."""
        rows = rows_from_times([1.0, 2.0], finished=[True, False])
        value, stats = dg.fitness(rows, "mean")
        self.assertAlmostEqual(value, (1.0 + 30.0) / 2)
        self.assertEqual(stats["unfinished"], 1)


class TestStability(unittest.TestCase):
    def test_four_stability_quantities_are_separate(self):
        rows = rows_from_times([1.0, 1.0, 1.0], falls=[0, 2, 1])
        stats = dg.stability_stats(rows)
        self.assertEqual(stats["falls_total"], 3)
        self.assertEqual(stats["seeds_with_fall"], 2)
        self.assertEqual(stats["clean_finishes"], 1)
        self.assertEqual(stats["unfinished"], 0)

    def test_faster_but_less_stable_is_infeasible(self):
        base = dg.stability_stats(rows_from_times([1.0] * 32, falls=[0] * 32))
        worse = dg.stability_stats(rows_from_times([1.0] * 32, falls=[1] + [0] * 31))
        ok, reasons = dg.is_feasible(worse, base)
        self.assertFalse(ok)
        self.assertTrue(any("falls_total" in r for r in reasons))
        dnf = dg.stability_stats(rows_from_times([1.0] * 32, finished=[False] + [True] * 31))
        ok2, reasons2 = dg.is_feasible(dnf, base)
        self.assertFalse(ok2)
        self.assertTrue(any("unfinished" in r for r in reasons2))
        ok3, _ = dg.is_feasible(base, base)
        self.assertTrue(ok3)


class TestBlobInvariants(unittest.TestCase):
    def test_last_layer_slices_and_mutable_byte_range(self):
        w, b = dg.last_layer_offsets(SPEC)
        self.assertEqual((w.start, w.stop), (196090, 196090 + 128 * 14))
        self.assertEqual((b.start, b.stop), (197882, 197882 + 14))
        lo, hi = dg.mutable_byte_range(SPEC)
        self.assertEqual((lo, hi), (784360, 791584))

    def test_mutation_touches_only_the_mutable_interval(self):
        blob = np.arange(197896, dtype="<f4")
        w, b = dg.last_layer_offsets(SPEC)
        theta = dg.theta_of(blob, w, b)
        mutated = dg.blob_with_theta(blob, w, b, theta + 1.0)
        base_b = blob.tobytes()
        mut_b = mutated.tobytes()
        lo, hi = dg.mutable_byte_range(SPEC)
        self.assertTrue(dg.bytes_outside_mutation(base_b, mut_b, SPEC))
        self.assertNotEqual(base_b[lo:hi], mut_b[lo:hi])

    def test_zero_mutation_round_trip_reproduces_the_baseline(self):
        blob = np.arange(197896, dtype="<f4")
        w, b = dg.last_layer_offsets(SPEC)
        again = dg.blob_with_theta(blob, w, b, dg.theta_of(blob, w, b))
        self.assertEqual(blob.tobytes(), again.tobytes())


class TestBandGuard(unittest.TestCase):
    def test_confirm_and_reserved_bands_are_refused(self):
        for seeds in ("472-855", "500-520", "856-879", "840-900"):
            with self.assertRaises(SystemExit):
                dg._guard_band(seeds)

    def test_dev_band_is_allowed(self):
        self.assertEqual(dg._guard_band("32-63"), (32, 63))


class TestES(unittest.TestCase):
    def test_antithetic_pairs_cancel(self):
        rng = np.random.default_rng(0)
        scale = np.ones(6)
        es = dg.ES(6, 0.5, scale, rng)
        sample = es.sample(3)
        self.assertEqual(sample.shape, (6, 6))
        np.testing.assert_allclose(sample[:3], -sample[3:], atol=0)

    def test_rank_truncated_update_moves_the_centre(self):
        """Averaging the whole antithetic population would give a zero shift for ever."""
        rng = np.random.default_rng(1)
        es = dg.ES(4, 1.0, np.ones(4), rng)
        thetas = np.array([[1.0, 0, 0, 0], [-1.0, 0, 0, 0], [2.0, 0, 0, 0], [-2.0, 0, 0, 0]])
        values = np.array([1.0, 3.0, 0.5, 4.0])  # lower is better
        es.update(thetas, values, keep=2)
        self.assertGreater(es.center[0], 0.0)
        # rank-weighted: the best candidate (+2) gets weight 2/3, the second (+1) gets 1/3
        self.assertAlmostEqual(es.center[0], 5.0 / 3.0, places=6)

    def test_adapt_reacts_to_the_success_rate(self):
        es = dg.ES(3, 1.0, np.ones(3), np.random.default_rng(0))
        es.adapt(0.5)
        self.assertGreater(es.sigma, 1.0)
        after_up = es.sigma
        es.adapt(0.0)
        self.assertLess(es.sigma, after_up)

    def test_candidates_preserve_the_trained_readout(self):
        """A candidate is the trained last layer plus a perturbation - never pure noise.

        `blob_with_theta` REPLACES the last layer, so a centre of zeros (or a bare delta) would
        wipe the trained readout and every candidate would be noise: the whole search would burn
        its budget on policies that cannot walk.
        """
        theta_base = np.random.default_rng(0).standard_normal(16) * 0.03
        scale = np.full(16, 0.03)
        cands = dg.make_candidates(theta_base, 2, 0.5, scale, np.random.default_rng(1))
        self.assertEqual(cands.shape, (4, 16))
        # the antithetic pair averages back to the centre, and the centre is the trained layer
        np.testing.assert_allclose(cands[0] + cands[2], 2 * theta_base, atol=1e-9)
        np.testing.assert_allclose(cands[1] + cands[3], 2 * theta_base, atol=1e-9)
        # every candidate stays in the neighbourhood of the trained readout
        for c in cands:
            self.assertLess(float(np.max(np.abs(c - theta_base))), 10 * 0.5 * 0.03)

    def test_generation_is_built_around_the_centre_not_around_twice_the_centre(self):
        """`ES.sample` already returns centre +/- delta; adding the centre again doubles the
        trained readout and every candidate would be a different policy than the one searched."""
        theta_base = np.random.default_rng(0).standard_normal(8) * 0.03
        scale = np.full(8, 0.03)
        es = dg.ES(8, 0.5, scale, np.random.default_rng(1), center=theta_base)
        cands = dg.build_generation(es, 2)
        np.testing.assert_allclose(cands[0] + cands[2], 2 * theta_base, atol=1e-9)
        np.testing.assert_allclose(cands[1] + cands[3], 2 * theta_base, atol=1e-9)

    def test_zero_sigma_candidate_is_byte_identical_to_the_base(self):
        """sigma=0 must materialise the base policy itself - the identity of the search."""
        blob = np.arange(197896, dtype="<f4")
        w, b = dg.last_layer_offsets(SPEC)
        theta_base = dg.theta_of(blob, w, b)
        scale = np.full(theta_base.size, 0.03)
        cands = dg.make_candidates(theta_base, 2, 0.0, scale, np.random.default_rng(0))
        for c in cands:
            self.assertEqual(dg.blob_with_theta(blob, w, b, c).tobytes(), blob.tobytes())

    def test_rank_truncation_keeps_half_of_the_feasible_candidates(self):
        """The update must truncate by rank; the whole antithetic set averages to the centre."""
        self.assertEqual(dg.rank_keep(32, 32), 16)
        self.assertEqual(dg.rank_keep(3, 32), 3)
        self.assertEqual(dg.rank_keep(0, 32), 1)

    def test_es_update_truncates_by_rank(self):
        """The search's own update path must keep half, not everything."""
        class Spy:
            def __init__(self):
                self.keeps = []
                self.center = np.zeros(2)

            def update(self, thetas, values, keep):
                self.keeps.append(keep)
                order = np.argsort(values)
                self.center = thetas[order[:keep]].mean(axis=0)

        es = Spy()
        thetas = np.array([[1.0, 0.0], [-1.0, 0.0], [2.0, 0.0], [-2.0, 0.0]])
        vals = np.array([1.0, 3.0, 0.5, 4.0])
        feas = np.array([True, True, True, True])
        best = dg.es_update(es, thetas, vals, feas, 4)
        self.assertEqual(es.keeps, [2])
        self.assertEqual(best, 2)
        self.assertGreater(es.center[0], 0.0)

    def test_each_candidate_gets_its_own_directory(self):
        """Concurrent evaluations must never share a writable candidate path."""
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            seen = []

            def spy(w, tag):
                p = dg._new_candidate_dir(w, tag)
                seen.append(p)
                return p

            base = Path(tmp) / "base"
            base.mkdir()
            blob = np.zeros(197896, dtype="<f4")
            for name in dg.BASE_FILES:
                (base / name).write_text("{}")
            (base / "policy.mlp.bin").write_bytes(blob.tobytes())
            res1 = dg.evaluate_candidate(base, work, blob, "no-such-cli", "32-33", "a", make_dir=spy)
            res2 = dg.evaluate_candidate(base, work, blob, "no-such-cli", "32-33", "b", make_dir=spy)
            self.assertFalse(res1["ok"] and res2["ok"])  # the CLI does not exist; that is fine
            # every directory handed out is distinct - no candidate ever reuses a writable path
            self.assertEqual(len(set(seen)), len(seen))
            self.assertNotEqual(seen[0], seen[1])


if __name__ == "__main__":
    unittest.main()
