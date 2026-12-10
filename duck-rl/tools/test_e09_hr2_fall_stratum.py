"""H-R2 fall-stratum probe tests.

Frozen semantics: docs/plans/2026-12-10-e09-sprint-launch.md Task 2 (BLK-04) + the two
questions pre-registered in DEC:e09:h-r2-p1-minimal.

  Q1  do fall trajectories carry a valid finish time (the `fall_finished` stratum)?
  Q2  which zone do the falls land in?

Zone labels are assigned by this repo's own axis (m0_replay.ZONES / zone_at), never by proximity:
a distance just past 3.5 m is 'finish', not 'cruise'. A fall without a valid finish time is a
DNF and must never be counted as a pairable trajectory.
"""
from __future__ import annotations

import inspect
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tools"))

import e09_hr2_fall_stratum as strat
import e09_reward_audit_three_arm as audit
import e09_reward_probe as probe
import m0_replay


def _traj(seed=8, fell=False, finished=True, finish_s=2.3, first_meter_s=0.82,
         fell_at_s=None, fell_at_m=None, fell_zone=None, ret=10.0, alt=None):
    score = {"return_discounted": ret, "verdict": "SCORED"}
    if alt is not None:
        score["alternate"] = {"return_discounted": alt}
    return {"score": score, "seed": seed, "first_meter_s": first_meter_s, "finish_s": finish_s,
            "fell": fell, "finished": finished, "fell_at_s": fell_at_s, "fell_at_m": fell_at_m,
            "fell_zone": fell_zone}


class TestZoneAxis(unittest.TestCase):
    def test_zone_at_uses_the_boundaries_not_proximity(self):
        cases = [(0.0, "start"), (0.999, "start"), (1.0, "accel"), (1.99, "accel"),
                 (2.0, "cruise"), (3.499, "cruise"), (3.5, "finish"), (3.589, "finish"),
                 (4.499, "finish"), (5.0, "finish")]
        for metric, want in cases:
            self.assertEqual(m0_replay.zone_at(metric), want, f"{metric} m -> {want}")

    def test_zone_at_reports_unknown_outside_the_axis(self):
        self.assertEqual(m0_replay.zone_at(-0.1), "unknown")

    def test_zone_names_match_the_zones(self):
        self.assertEqual(len(m0_replay.ZONE_NAMES), len(m0_replay.ZONES))


class TestQ1(unittest.TestCase):
    def test_q1_counts_fall_finished_and_dnf(self):
        trajs = [
            _traj(8, fell=True, finished=True, finish_s=2.3, fell_at_s=1.96, fell_at_m=3.589,
                  fell_zone="finish"),
            _traj(9, fell=True, finished=False, finish_s=None, fell_at_s=0.4, fell_at_m=0.9,
                  fell_zone="start"),
            _traj(10, fell=False),
        ]
        q1 = strat.q1_fall_has_valid_finish(trajs)
        self.assertEqual(q1["falls"], 2)
        self.assertEqual(q1["fall_finished"], 1)
        self.assertEqual(q1["fall_dnf"], 1)
        self.assertTrue(q1["detail"][0]["has_valid_finish"])
        self.assertFalse(q1["detail"][1]["has_valid_finish"])

    def test_a_finished_flag_without_a_finish_time_is_a_dnf(self):
        """finished=True but no finish_s => no valid finish time => DNF (not pairable)."""
        q1 = strat.q1_fall_has_valid_finish([_traj(8, fell=True, finished=True, finish_s=None)])
        self.assertEqual(q1["fall_finished"], 0)
        self.assertEqual(q1["fall_dnf"], 1)

    def test_no_falls_reports_zero_without_inventing_samples(self):
        q1 = strat.q1_fall_has_valid_finish([_traj(8), _traj(9)])
        self.assertEqual((q1["falls"], q1["fall_finished"], q1["fall_dnf"]), (0, 0, 0))


class TestQ2(unittest.TestCase):
    def test_q2_histogram_counts_by_zone(self):
        trajs = [
            _traj(8, fell=True, fell_zone="finish"),
            _traj(9, fell=True, fell_zone="finish"),
            _traj(10, fell=True, fell_zone="start"),
            _traj(11, fell=False, fell_zone=None),
        ]
        hist = strat.q2_fall_zone_histogram(trajs)
        self.assertEqual(hist["finish"], 2)
        self.assertEqual(hist["start"], 1)
        self.assertEqual(hist["cruise"], 0)
        self.assertEqual(hist["accel"], 0)

    def test_q2_counts_a_missing_zone_as_unknown(self):
        hist = strat.q2_fall_zone_histogram([_traj(8, fell=True, fell_zone=None)])
        self.assertEqual(hist["unknown"], 1)


class TestScaleCurPlumbing(unittest.TestCase):
    def test_defaults_are_unmodified_physics(self):
        self.assertEqual(inspect.signature(probe.rollout).parameters["scale_cur"].default, 1.0)
        self.assertEqual(inspect.signature(audit.run_arm).parameters["scale_cur"].default, 1.0)

    def test_the_tool_defaults_to_the_unmodified_arm(self):
        import re
        src = (HERE / "tools" / "e09_hr2_fall_stratum.py").read_text(encoding="utf-8")
        m = re.search(r'add_argument\("--scale-cur", type=float, default=([0-9.]+)', src)
        self.assertIsNotNone(m)
        self.assertEqual(float(m.group(1)), 1.0)


class TestFallPenaltyContext(unittest.TestCase):
    def test_penalty_uses_the_remaining_time_term(self):
        trajs = [_traj(8, fell=True, fell_at_s=1.96, fell_at_m=3.589, fell_zone="finish")]
        ctx = strat.fall_penalty_context(trajs, {"fall_pen": 2.0, "w_time": 0.5}, 30.0)
        self.assertEqual(len(ctx["per_fall"]), 1)
        # -(2.0 + 0.5*(30-1.96))/0.02 = -801
        self.assertAlmostEqual(ctx["per_fall"][0]["cost_per_step_while_fell"], -801.0, places=6)


if __name__ == "__main__":
    unittest.main()
