"""E09 launch-timing Task 3 tests (BLK-01/02/05/06): the four frozen RED names from
docs/plans/2026-12-10-e09-sprint-launch.md Task 3.

Frozen intervention semantics (docs/specs/2026-12-10-e09-sprint-launch-design.md §冻结的干预语义,
R2-01/02/03): the original `tick >= delay_ticks or tick >= active_ticks -> return original` is a P0
defect. Frozen correction (DelayIntervention): active window 0 <= tick < active; selected-leg source
tick max(0, tick - delay); per-episode history of COPIES of this episode's raw outputs (gap filled
with u[0], tick 0 unchanged); explicit release at tick >= active; no negative indices, no
cross-episode reads, no recursive delay of overridden actions.

Exact-sequence positive control (R5 §5.3): raw=[0,1,2,...], delay=2, active=5 -> selected leg
applied=[0,0,0,1,2,5,6,7,...]. Active-window comparison: active=10 vs 20 must differ at ALL of
ticks 10-19 (not only the window's first two ticks). BLK-02 no-op controls: off_target_changed_ticks
and post_release_filter_changed_ticks stay 0.

Leg mapping (duck_rl/env.py:98): left leg 0-4, head 5-8, right leg 9-13.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tools"))

import e09_launch_timing as elt

_N = 14
_LEFT = slice(0, 5)
_RIGHT = slice(9, 14)
_HEAD = slice(5, 9)


def _raw_seq(n: int) -> np.ndarray:
    """Recognizable raw actions: tick t -> every joint = t, so the applied selected-leg sequence is
    readable directly."""
    out = np.zeros((n, _N))
    for t in range(n):
        out[t] = float(t)
    return out


class TestFrozenTask3(unittest.TestCase):
    # ---- frozen test 1: delay causality, clearing, release (+ BLK-02 no-op controls) ----
    def test_delay_is_causal_clears_and_releases(self):
        # (a) exact-sequence positive control: raw=[0..7], delay=2, active=5 -> [0,0,0,1,2,5,6,7].
        raw = _raw_seq(8)
        filt = elt.DelayIntervention(leg="left", delay=2, active=5)
        applied = [filt(t, raw[t]) for t in range(8)]
        self.assertEqual([float(a[_LEFT][0]) for a in applied], [0.0, 0.0, 0.0, 1.0, 2.0, 5.0, 6.0, 7.0])

        # (b) opposite leg and head identity: the filter never touches off-target joints.
        raw = _raw_seq(6)
        filt = elt.DelayIntervention(leg="right", delay=2, active=4)
        for t in range(6):
            ap = filt(t, raw[t])
            self.assertTrue(np.array_equal(ap[_LEFT], raw[t][_LEFT]), f"left changed t={t}")
            self.assertTrue(np.array_equal(ap[_HEAD], raw[t][_HEAD]), f"head changed t={t}")

        # (c) first/last active tick + release boundary: tick >= active -> applied == raw.
        raw = _raw_seq(8)
        filt = elt.DelayIntervention(leg="left", delay=2, active=3)
        for t in range(3, 8):
            self.assertTrue(np.array_equal(filt(t, raw[t]), raw[t]), f"released t={t}")

        # (d) reset at episode boundary: history cleared, no cross-episode read.
        raw = _raw_seq(4)
        filt = elt.DelayIntervention(leg="left", delay=2, active=4)
        for t in range(4):
            filt(t, raw[t])
        filt.reset()
        self.assertTrue(np.array_equal(filt(0, raw[0]), raw[0]))
        self.assertEqual(len(filt.history), 1, "history must hold only the new episode's u[0]")

        # (e) no accumulation of modified actions: history stores RAW copies, never applied.
        raw = _raw_seq(6)
        filt = elt.DelayIntervention(leg="left", delay=2, active=6)
        for t in range(6):
            filt(t, raw[t])
        for t in range(6):
            self.assertTrue(np.array_equal(filt.history[t], raw[t]), f"history[{t}] must be raw")

        # (f) active-window comparison: active=10 vs 20 differ at ALL of ticks 10-19.
        raw = _raw_seq(24)
        a10 = elt.DelayIntervention(leg="left", delay=2, active=10)
        a20 = elt.DelayIntervention(leg="left", delay=2, active=20)
        ap10 = [a10(t, raw[t]) for t in range(24)]
        ap20 = [a20(t, raw[t]) for t in range(24)]
        for t in range(0, 10):
            self.assertTrue(np.array_equal(ap10[t], ap20[t]), f"t={t} both in window, must match")
        for t in range(10, 20):
            self.assertFalse(np.array_equal(ap10[t], ap20[t]),
                             f"t={t} must differ (a10 released, a20 still delaying)")
        for t in range(20, 24):
            self.assertTrue(np.array_equal(ap10[t], ap20[t]), f"t={t} both released")

        # (g) BLK-02 no-op negative controls: off-target and post-release changes stay 0.
        raw = _raw_seq(12)
        filt = elt.DelayIntervention(leg="left", delay=2, active=5)
        for t in range(12):
            filt(t, raw[t])
        self.assertEqual(filt.forensics["off_target_changed_ticks"], 0)
        self.assertEqual(filt.forensics["post_release_filter_changed_ticks"], 0)
        # L2 efficacy: the applied target DID change within the window (non-no-op), selected leg only.
        self.assertGreater(filt.forensics["applied_target_changed_ticks"], 0)
        self.assertGreater(filt.forensics["max_abs_applied_delta"], 0.0)
        # no negative source indices.
        self.assertGreaterEqual(filt.forensics["source_tick_min"], 0)

    # ---- frozen test 2: zero-delay control reproduces the m0 baseline on seeds 8-9 ----
    def test_zero_delay_matches_m0(self):
        import test_e09_launch_replay as tlr
        import m0_replay
        from duck_rl.env import DT

        env_cfg, runner, cols, fell_i, _dec, _bodies = tlr.build_setup()
        golden = {8: {"first_meter_t": 0.84, "total_t": 2.36, "n": 118},
                  9: {"first_meter_t": 0.82, "total_t": 2.32, "n": 116}}
        for seed, gold in golden.items():
            filt = elt.DelayIntervention(leg="left", delay=0, active=999)  # zero-delay control
            rec = m0_replay.replay_one(env_cfg, runner, cols, fell_i, seed, action_filter=filt)
            fm = m0_replay.first_meter_bracket(rec, 1.0)["t_at"]
            self.assertAlmostEqual(fm, gold["first_meter_t"], places=6, msg=f"seed {seed} first meter")
            self.assertAlmostEqual(rec["n"] * DT, gold["total_t"], places=6, msg=f"seed {seed} total")
            self.assertEqual(rec["n"], gold["n"], f"seed {seed} n")
            # zero delay is a pure passthrough: no effective change anywhere.
            self.assertEqual(filt.forensics["applied_target_changed_ticks"], 0)

    # ---- frozen test 3: DNF / seed mismatch / duplicate / second confirm all fail closed ----
    def test_dnf_missing_duplicate_and_reroll_fail_closed(self):
        # DNF (fell before finish) -> rejected.
        with self.assertRaises(elt.PoolValidationError):
            elt.validate_pool([{"seed": 8, "fell": True, "finished": False}], [8])
        # missing seed -> rejected.
        with self.assertRaises(elt.PoolValidationError):
            elt.validate_pool([{"seed": 8, "fell": False, "finished": True}], [8, 9])
        # duplicate seed -> rejected.
        with self.assertRaises(elt.PoolValidationError):
            elt.validate_pool([{"seed": 8, "fell": False, "finished": True},
                               {"seed": 8, "fell": False, "finished": True}], [8])
        # a clean, complete pool passes.
        self.assertTrue(elt.validate_pool(
            [{"seed": 8, "fell": False, "finished": True}, {"seed": 9, "fell": False, "finished": True}],
            [8, 9]))
        # second confirm attempt -> rejected (CONFIRM_CONSUMED is one-shot).
        guard = elt.ConfirmGuard()
        guard.screen_completed()
        guard.freeze_candidate(("left", 2, 10))
        guard.consume_confirm()
        with self.assertRaises(elt.PoolValidationError):
            guard.consume_confirm()
        # re-selection after freeze -> rejected.
        with self.assertRaises(elt.PoolValidationError):
            guard.reselect(("right", 1, 20))

    # ---- frozen test 4: first-meter / tail / total gates fail independently ----
    def test_gate_tail_and_total_are_separate(self):
        n = 24  # formal confirm-pool n (CI coefficient 0.4223)
        first_meter = [-30.0] * n                    # candidate 30 ms faster on the first meter
        tail = [-10.0] * 12 + [50.0] * 12            # early ok, later slowdown
        total = [f + t for f, t in zip(first_meter, tail)]  # paired total per seed
        out = elt.evaluate_timing_gates(first_meter, tail, total)
        g = out["gates"]
        # early leader: first-meter gate PASSES ...
        self.assertTrue(g["first_meter"]["passed"], "first meter is 30ms faster -> pass")
        # ... but the late slowdown fails tail and total, reported independently.
        self.assertFalse(g["tail"]["passed"], "tail CI upper must exceed +20ms")
        self.assertFalse(g["total"]["passed"], "total must not improve")
        self.assertEqual(out["failed_gates"], ["tail", "total"])
        self.assertIsNotNone(g["tail"]["reason"])
        self.assertIsNotNone(g["total"]["reason"])
        self.assertNotIn("first_meter", out["failed_gates"])
        self.assertEqual(out["verdict"], "FAIL")

    # ---- BLK-01 preflight: derive the joint mapping from the REAL model (non-circular) ----
    def test_preflight_derives_actual_joint_mapping(self):
        # The preflight must read the actuated joint names off the MuJoCo model (not re-derive the
        # hardcoded slices). Build the real sprint env and verify the derived mapping denotes limbs.
        import test_e09_launch_replay as tlr
        from duck_rl.env import make_env
        env_cfg, *_ = tlr.build_setup()
        env = make_env(env_cfg, 0)
        mapping = elt.preflight_leg_mapping(env.duck.model)
        self.assertEqual(mapping["left"], ["left_hip_yaw", "left_hip_roll", "left_hip_pitch",
                                           "left_knee", "left_ankle"])
        self.assertEqual(mapping["head"], ["neck_pitch", "head_pitch", "head_yaw", "head_roll"])
        self.assertEqual(mapping["right"], ["right_hip_yaw", "right_hip_roll", "right_hip_pitch",
                                            "right_knee", "right_ankle"])

    # ---- BLK-06: verdict reason codes (determine_verdict) ----
    def test_determine_verdict_reason_codes(self):
        good = {"identity_ok": True, "replay_equivalent": True, "telemetry_ok": True, "complete": True}
        # data-quality UNRESOLVED_* take precedence
        self.assertEqual(elt.determine_verdict({**good, "identity_ok": False}, None), "UNRESOLVED_INPUT_IDENTITY")
        self.assertEqual(elt.determine_verdict({**good, "replay_equivalent": False}, None), "UNRESOLVED_REPLAY_DRIFT")
        self.assertEqual(elt.determine_verdict({**good, "telemetry_ok": False}, None), "UNRESOLVED_TELEMETRY")
        self.assertEqual(elt.determine_verdict({**good, "complete": False}, None), "UNRESOLVED_INCOMPLETE")
        # no confirmed candidate -> the screen found nothing
        self.assertEqual(elt.determine_verdict(good, None), "NO_SIGNAL_IN_GRID")
        # confirmed candidate: the hard gates decide
        self.assertEqual(elt.determine_verdict(good, {"verdict": "PASS"}), "LOCAL_SIGNAL")
        self.assertEqual(elt.determine_verdict(good, {"verdict": "FAIL"}), "CONFIRM_FAIL")
        # all 7 reason codes are documented in the frozen table
        self.assertEqual(set(elt.REASON_CODES), {
            "LOCAL_SIGNAL", "NO_SIGNAL_IN_GRID", "CONFIRM_FAIL",
            "UNRESOLVED_INPUT_IDENTITY", "UNRESOLVED_REPLAY_DRIFT",
            "UNRESOLVED_TELEMETRY", "UNRESOLVED_INCOMPLETE"})

    # ---- BLK-05 persistence: a consumed pool must survive a process restart ----
    def test_confirm_guard_persists_consumed_state_across_restart(self):
        import json
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as td:
            rec_path = Path(td) / "confirm_record.json"
            guard = elt.ConfirmGuard(record_path=rec_path)
            guard.screen_completed()
            sel = ("left", 2, 10)
            frozen = {f: f"v-{f}" for f in elt.REQUIRED_RECORD_FIELDS}
            frozen["selected_tuple"] = list(sel)
            guard.freeze_candidate(sel, frozen)
            guard.consume_confirm()

            # the record is on disk, complete, and no temp file is left behind
            self.assertTrue(rec_path.exists())
            self.assertFalse(rec_path.with_name(rec_path.name + ".tmp").exists())
            data = json.loads(rec_path.read_text(encoding="utf-8"))
            self.assertEqual(data["state"], "CONFIRM_CONSUMED")
            self.assertTrue(data["consumed"])
            self.assertEqual(tuple(data["selected_tuple"]), sel)
            for f in elt.REQUIRED_RECORD_FIELDS:
                self.assertIn(f, data["record"])

            # RESTART: a fresh process reads the record back and the pool stays consumed.
            again = elt.ConfirmGuard(record_path=rec_path)
            self.assertEqual(again.state, "CONFIRM_CONSUMED")
            self.assertTrue(again.consumed)
            with self.assertRaises(elt.PoolValidationError):
                again.consume_confirm()           # second confirm attempt rejected
            with self.assertRaises(elt.PoolValidationError):
                again.reselect(("right", 1, 20))   # re-selection forbidden

    def test_frozen_record_must_bind_all_spec_fields(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as td:
            rec_path = Path(td) / "confirm_record.json"
            guard = elt.ConfirmGuard(record_path=rec_path)
            guard.screen_completed()
            sel = ("left", 2, 10)
            # a persisted freeze with NO record is rejected
            with self.assertRaises(elt.PoolValidationError):
                guard.freeze_candidate(sel)
            # a record missing a required field is rejected (fail closed)
            bad = {f: "v" for f in elt.REQUIRED_RECORD_FIELDS}
            bad.pop("policy_sha256")
            bad["selected_tuple"] = list(sel)
            with self.assertRaises(elt.PoolValidationError):
                guard.freeze_candidate(sel, bad)
            # a record whose selected_tuple disagrees with the candidate is rejected
            mismatch = {f: "v" for f in elt.REQUIRED_RECORD_FIELDS}
            mismatch["selected_tuple"] = ["right", 1, 20]
            with self.assertRaises(elt.PoolValidationError):
                guard.freeze_candidate(sel, mismatch)
            # a complete record freezes and is persisted
            good = {f: "v" for f in elt.REQUIRED_RECORD_FIELDS}
            good["selected_tuple"] = list(sel)
            guard.freeze_candidate(sel, good)
            self.assertEqual(guard.state, "CANDIDATE_FROZEN")
            self.assertTrue(rec_path.exists())

    # ---- BLK-06: a fall must never look like a fast early stop (spec line 18) ----
    def test_dnf_and_fall_are_scored_as_30s_in_the_gates(self):
        # A fall ends the episode early, so the recorded total is SMALLER than a clean finish.
        # Without the DNF penalty the total gate reads that as a large improvement.
        ctrl = [{"seed": s, "first_meter": 0.84, "tail": 1.52, "total": 2.36,
                 "finished": True, "falls": 0} for s in range(8)]
        cand = [({"seed": s, "first_meter": 0.84, "tail": 1.12, "total": 1.96,
                  "finished": False, "falls": 1} if s == 0 else
                 {"seed": s, "first_meter": 0.84, "tail": 1.52, "total": 2.36,
                  "finished": True, "falls": 0}) for s in range(8)]

        fm = elt._paired_ms(cand, ctrl, "first_meter")
        tw = elt._paired_ms(cand, ctrl, "tail")
        tt = elt._paired_ms(cand, ctrl, "total")

        # counterfactual: WITHOUT the penalty this seed would look 400 ms FASTER
        self.assertAlmostEqual((1.96 - 2.36) * 1000.0, -400.0, places=6)
        # with the penalty it is 30 s - 2.36 s, i.e. a large LOSS
        self.assertAlmostEqual(tt[0], (30.0 - 2.36) * 1000.0, places=6)
        self.assertGreater(tt[0], 0.0)
        self.assertAlmostEqual(tw[0], (30.0 - 0.84 - 1.52) * 1000.0, places=6)
        # and the total gate cannot pass on a fall
        self.assertFalse(elt.evaluate_timing_gates(fm, tw, tt)["gates"]["total"]["passed"])
        # the penalty applies to the control side as well
        ctrl_dnf = [dict(r, finished=False, falls=1) if r["seed"] == 0 else dict(r) for r in ctrl]
        cd = elt._paired_ms(ctrl, ctrl_dnf, "total")
        self.assertAlmostEqual(cd[0], (2.36 - 30.0) * 1000.0, places=6)
        self.assertAlmostEqual(cd[1], 0.0, places=6)
        # a detected fall is penalised even when the record still claims the seed finished
        ctrl_fell = [dict(r, falls=1) for r in ctrl]
        self.assertAlmostEqual(elt._paired_ms(ctrl, ctrl_fell, "total")[0],
                               (2.36 - 30.0) * 1000.0, places=6)

    def test_ci_coefficient_is_fail_closed_for_unauthorised_pool_sizes(self):
        # n=16 would silently fall back to the confirmation coefficient and mis-gate the pool.
        with self.assertRaises(elt.PoolValidationError):
            elt.evaluate_timing_gates([0.0] * 16, [0.0] * 16, [0.0] * 16)
        # the two authorised pools work
        self.assertEqual(elt.evaluate_timing_gates([0.0] * 8, [0.0] * 8, [0.0] * 8)["verdict"], "FAIL")
        self.assertEqual(elt.evaluate_timing_gates([0.0] * 24, [0.0] * 24, [0.0] * 24)["verdict"], "FAIL")


if __name__ == "__main__":
    unittest.main()