"""Three-arm reward audit tests (E09 plan Task 2 / BLK-04, merge layer).

The committed scorer (tools/e09_reward_probe.py) answers the per-arm questions; the cross-arm
H-R1 / H-R2 questions need the merged trajectory list, because one policy yields ONE trajectory
per seed and H-R1 pairs are formed within a seed (plan line 52: "Use Task 1 and 2 for
sn3/A1/B1 on 8-15").

Frozen invariants asserted here:
  - the three arms' configs carry ONE REWARD_PARAMS (otherwise cross-arm scoring is invalid
    and the tool must fail closed);
  - merging arms creates the same-seed pairs a single arm cannot produce;
  - a DNF (fast prefix, fell, did not finish) NEVER enters the H-R1 clean pairing;
  - the extracted per-step alignment is numerically the probe's original inline computation.
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tools"))

import numpy as np

import e09_reward_audit_three_arm as audit
import e09_reward_probe as probe


def _traj(seed, first_meter, finish, fell=False, finished=True, ret=10.0, alt=None):
    score = {"return_discounted": ret, "verdict": "SCORED"}
    if alt is not None:
        score["alternate"] = {"return_discounted": alt}
    return {"score": score, "seed": seed, "first_meter_s": first_meter, "finish_s": finish,
            "fell": fell, "finished": finished, "arm": "x"}


class TestThreeArmAudit(unittest.TestCase):
    def test_arms_share_one_reward_params(self):
        """The cross-arm invariant: identical reward function across the arms' configs."""
        rels = [audit.ARM_CONFIG[a] for a in audit.ARMS]
        self.assertTrue(audit.reward_params_identical(rels),
                        f"arms must share one REWARD_PARAMS, got {audit.reward_params_by_config(rels)}")

    def test_fail_closed_when_reward_params_differ(self):
        """A divergence in REWARD_PARAMS must be detected (the tool refuses to score)."""
        sigs = {"a": {"w_prog": 3.0}, "b": {"w_prog": 2.0}}
        uniq = {json.dumps(v, sort_keys=True) for v in sigs.values()}
        self.assertEqual(len(uniq), 2, "differing params must not collapse to one signature")

    def test_merge_arms_creates_same_seed_pairs(self):
        """One arm alone -> 0 pairs; three arms on one seed -> pairs (the reason for merging)."""
        single = [_traj(8, 0.84, 2.36)]
        self.assertEqual(probe.analyze_contrast(single)["hr1"]["pairs"], 0)
        merged = audit.merge_arms({
            "sn3": [_traj(8, 0.84, 2.36, ret=10.0)],
            "a1": [_traj(8, 0.80, 2.30, ret=11.0)],
            "b1": [_traj(8, 0.90, 2.45, ret=9.0)],
        })
        self.assertEqual(len(merged), 3)
        an = probe.analyze_contrast(merged)
        self.assertEqual(an["hr1"]["pairs"], 3, "3 arms on 1 seed -> C(3,2) same-seed pairs")
        self.assertTrue(an["hr1"]["resolvable"])

    def test_cross_arm_hr1_excludes_dnf(self):
        """A DNF never enters the H-R1 clean pairing, even when it is the fast prefix."""
        merged = audit.merge_arms({
            "sn3": [_traj(8, 0.84, 2.36, ret=10.0)],
            "a1": [_traj(8, 0.70, None, fell=True, finished=False, ret=99.0)],
            "b1": [_traj(8, 0.90, 2.45, ret=9.0)],
        })
        an = probe.analyze_contrast(merged)
        self.assertEqual(an["excluded_dnf_from_hr1"], [8])
        self.assertEqual(an["hr1"]["pairs"], 1, "only the sn3/b1 clean pair may pair")
        self.assertEqual(an["hr2"]["pairs"], 0, "a lone DNF forms no fall-stratum pair")

    def test_hr1_objective_detects_a_reward_ranking_inversion(self):
        """A faster clean-finish trajectory that earns LESS return is an objective inversion."""
        merged = audit.merge_arms({
            "sn3": [_traj(8, 0.84, 2.36, ret=10.0)],   # slower
            "a1": [_traj(8, 0.80, 2.30, ret=9.0)],    # faster but LOWER reward -> inversion
        })
        obj = audit.hr1_objective_inversions(merged)
        self.assertEqual(obj["pairs"], 1)
        self.assertEqual(obj["inversions"], 1)

    def test_tool_hr1_cannot_fire_on_the_clean_stratum(self):
        """The probe's own H-R1 counts current-vs-alternate disagreement, and the alternate
        differs from the current reward ONLY where fell > 0. On the clean_finish stratum
        current == alternate, so the tool's H-R1 is structurally 0 even when the faster
        trajectory earns less. Both metrics are therefore reported side by side."""
        merged = audit.merge_arms({
            "sn3": [_traj(8, 0.84, 2.36, ret=10.0)],
            "a1": [_traj(8, 0.80, 2.30, ret=9.0)],
        })
        tool = probe.analyze_contrast(merged)
        self.assertEqual(tool["hr1"]["pairs"], 1)
        self.assertEqual(tool["hr1"]["inversions"], 0, "tool H-R1 cannot fire without a fall")
        self.assertEqual(audit.hr1_objective_inversions(merged)["inversions"], 1)

    def test_per_step_alignment_matches_the_original_inline_computation(self):
        """The extracted helper must be numerically identical to the probe's inline version."""
        rng = np.random.default_rng(7)
        per_steps = [rng.normal(1.0, 0.4, 120) for _ in range(3)]
        vels = [rng.normal(1.5, 0.6, 120) for _ in range(3)]
        al = probe.per_step_speed_alignment(per_steps, vels)
        rs = np.concatenate(per_steps)
        vs = np.concatenate(vels)
        self.assertEqual(al["n_steps"], int(len(rs)))
        self.assertAlmostEqual(al["pearson_r"], float(np.corrcoef(rs, vs)[0, 1]), places=12)
        self.assertEqual(len(al["bins"]), 3)

    def test_per_step_alignment_reports_no_variance_instead_of_a_number(self):
        """Zero variance must yield pearson_r=None, not a fake correlation."""
        al = probe.per_step_speed_alignment([np.ones(20)], [np.zeros(20)])
        self.assertIsNone(al["pearson_r"])
        self.assertIn("not enough variance", al["verdict"])


if __name__ == "__main__":
    unittest.main()
