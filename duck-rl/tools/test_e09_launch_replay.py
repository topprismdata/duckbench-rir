"""E09 launch-timing Task 1 tests (BLK-03): contact telemetry contract.

Frozen semantics: docs/specs/2026-12-10-e09-sprint-launch-design.md (v2) and
docs/E09-launch-timing-gpt-review-verdict-v1-2026-12-10.md (GPT 5-round review, 2026-12-10).

`duck_contact_forces(model, data, duck_bodyids)` contract:
  one dict per duck-environment contact: {duck_body, env_body, geom1, geom2, force, pos, frame}
  `force` = world-frame force ACTING ON THE DUCK BODY (sign resolved per geom side).
  Duck-duck (internal self-) contacts and duck-free contacts are excluded. No geom-type filtering:
  every external contact of a duck body counts (non-foot contacts included).
  Force convention (empirically calibrated, MuJoCo 3.14.0): mj_contactForce gives the contact-frame
  force f = result[:3]; R = data.contact[i].frame.reshape(3,3); R.T @ f = world force on the
  geom2 body; the geom1 body gets the negation.

Golden provenance: main repo home/evals/t1-sn3-m0.json (sha256
248b3515ef3b6ff755f3f4765c15999d1ba29d0bf67cd182a56e39362eb02eda); sn3 =
submissions/r38_sprint_sn3 (gitignored; symlink or E09_SN3_POLICY); scale_cur=1.0; stock
non-fused loop:
  seed 8: first-meter t 0.84, total 2.36, n 118, 0 falls
  seed 9: first-meter t 0.82, total 2.32, n 116, 0 falls

Momentum guard contract (R5 §5.1): over a window, dP = M*(v_end - v_start) (whole-body mass,
velocity from positions) must equal J_ext = sum of contact impulses + known non-contact external
forces (gravity for the z axis; the x axis is gravity-free). Residual gate
|dP - J_ext| <= max(0.02 N*s, 0.10*|dP|). The impulse of the transition into substep k is the
force read after mj_step k times dt; a previous-substep cached read must break closure during
the impact transient (that is what test_substep_force_time_alignment exists for).
"""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tools"))

import numpy as np
import mujoco

import m0_replay

# sn3 policy: gitignored asset (repo-root .gitignore `duck-rl/submissions/`). In a fresh worktree,
# symlink it from the main repo or set E09_SN3_POLICY to the policy.mlp.json path.
_POLICY = Path(os.environ.get("E09_SN3_POLICY",
                              str(HERE / "submissions" / "r38_sprint_sn3" / "policy.mlp.json")))

GOLDEN = {
    8: {"first_meter_t": 0.84, "total_t": 2.36, "n": 118, "falls": 0},
    9: {"first_meter_t": 0.82, "total_t": 2.32, "n": 116, "falls": 0},
}
BAR = 1.0

_SETUP = None


def build_setup():
    """Mirror m0_replay.main()'s replay setup (cached per process)."""
    global _SETUP
    if _SETUP is not None:
        return _SETUP
    import train
    from duck_rl.duel import load_runner
    from duck_rl.env import columns, make_env
    from lab.duck import LAYOUT

    cfg_path = (HERE / "configs" / "sprint" / "sn_chain.py").resolve()
    cfg_mod = train.load_config(cfg_path)
    if callable(getattr(cfg_mod, "after_set", None)):
        cfg_mod.after_set()
    challenge = train.config_challenge(cfg_mod, cfg_path)
    prog_path = train.resolve(cfg_mod.PROGRAM)
    compiled = train.compile_program(challenge, prog_path,
                                     HERE / "home" / "m0_replay" / f"compiled-{prog_path.stem}.json")
    env_cfg = train.env_config(cfg_mod, challenge, compiled)
    runner = load_runner(_POLICY.resolve())
    probe = make_env(env_cfg, 0)
    cols = columns(probe.info)
    fell_i = LAYOUT["fell"][0]
    decimation = int(probe.duck.decimation)
    duck_roots = int(probe.duck_root)
    model = probe.duck.model
    duck_bodies = set(int(b) for b in np.where(model.body_rootid == duck_roots)[0])
    del probe
    _SETUP = (env_cfg, runner, cols, fell_i, decimation, duck_bodies)
    return _SETUP


def settle(xml: str, steps: int):
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    for _ in range(steps):
        mujoco.mj_step(m, d)
    return m, d


class TestForceOnDuckInWorldFrame(unittest.TestCase):
    """R5 §5.1: signed world force on the duck body; both geom orderings; rotated frame;
    internal body-body pairs excluded; sole-floor (and other external) pairs included."""

    def test_duck_as_geom2_floor_pair(self):
        # world floor geom (index 0) + ball body: the duck is contact.geom2 at rest
        xml = ('<mujoco><worldbody>'
               '<geom type="plane" size="10 10 0.1"/>'
               '<body pos="0 0 0.25"><joint type="free"/><geom type="sphere" size="0.2"/></body>'
               '</worldbody></mujoco>')
        m, d = settle(xml, 400)
        self.assertGreater(d.ncon, 0)
        c = d.contact[0]
        self.assertEqual(int(m.geom_bodyid[c.geom2]), 1)  # sanity: ball is the geom2 side
        out = m0_replay.duck_contact_forces(m, d, {1})
        self.assertEqual(len(out), 1)
        w = m.body_mass[1] * abs(m.opt.gravity[2])
        np.testing.assert_allclose(out[0]["force"], [0.0, 0.0, w], rtol=2e-2, atol=0.05)
        self.assertEqual(out[0]["duck_body"], 1)
        self.assertEqual(out[0]["env_body"], 0)

    def test_duck_as_geom1_static_base_pair(self):
        # duck body declared FIRST (lower geom index) resting on a static base box:
        # the duck is contact.geom1 -> the sign must flip relative to the geom2 case
        xml = ('<mujoco><worldbody>'
               '<body pos="0 0 0.6"><joint type="free"/><geom type="sphere" size="0.2"/></body>'
               '<body pos="0 0 0"><geom type="box" size="5 5 0.1"/></body>'
               '</worldbody></mujoco>')
        m, d = settle(xml, 600)
        self.assertGreater(d.ncon, 0)
        c = d.contact[0]
        duck_body = int(m.geom_bodyid[c.geom1])
        self.assertNotEqual(duck_body, 0)  # not the world body
        out = m0_replay.duck_contact_forces(m, d, {duck_body})
        self.assertEqual(len(out), 1)
        w = m.body_mass[duck_body] * abs(m.opt.gravity[2])
        np.testing.assert_allclose(out[0]["force"], [0.0, 0.0, w], rtol=2e-2, atol=0.05)

    def test_rotated_contact_frame(self):
        # 10-degree incline: the contact frame is not axis-aligned; the world force on the duck
        # must still balance gravity to within the rolling-dynamics tolerance
        xml = ('<mujoco><worldbody>'
               '<body euler="0 10 0" pos="0 0 0"><geom type="box" size="5 5 0.1"/></body>'
               '<body pos="0 0 0.55"><joint type="free"/><geom type="sphere" size="0.2" '
               'friction="1 0.01 0.001"/></body>'
               '</worldbody></mujoco>')
        m = mujoco.MjModel.from_xml_string(xml)
        d = mujoco.MjData(m)
        for _ in range(3000):  # land, then settle into steady rolling
            mujoco.mj_step(m, d)
            if d.ncon and d.time > 1.2:
                break
        self.assertGreater(d.ncon, 0)
        # MuJoCo does not guarantee geom1 < geom2: find the contact involving the sphere (body 2)
        ci = next(i for i in range(d.ncon)
                  if 2 in (int(m.geom_bodyid[d.contact[i].geom1]), int(m.geom_bodyid[d.contact[i].geom2])))
        c = d.contact[ci]
        R = np.asarray(c.frame).reshape(3, 3)
        # the frame really is rotated ~10 deg about y (normal not parallel to world z)
        normal = R[0, :]  # world direction of the frame's first (normal) axis
        ang = np.degrees(np.arccos(np.clip(abs(normal[2]), -1, 1)))
        self.assertTrue(5.0 < ang < 15.0, f"frame not rotated as expected: {ang}")
        out = m0_replay.duck_contact_forces(m, d, {2})  # the sphere is the duck body
        self.assertEqual(len(out), 1)
        w = m.body_mass[2] * abs(m.opt.gravity[2])
        f = out[0]["force"]
        self.assertGreater(f[2], 0.85 * w)
        self.assertLess(f[2], 1.05 * w)
        self.assertLess(abs(f[0]), 0.25 * w)  # rolling-friction tangential component stays small

    def test_internal_and_external_pairs_classified(self):
        # stacked boxes: stable internal contact. Both bodies duck -> excluded; duck only -> included.
        xml = ('<mujoco><worldbody>'
               '<body pos="0 0 0.8"><joint type="free"/><geom type="box" size="0.3 0.3 0.2"/></body>'
               '<body pos="0 0 0"><geom type="box" size="2 2 0.2"/></body>'
               '</worldbody></mujoco>')
        m, d = settle(xml, 500)
        self.assertGreater(d.ncon, 0)
        self.assertEqual(m0_replay.duck_contact_forces(m, d, {1, 2}), [],
                         "duck-duck internal self-contact must be excluded")
        out = m0_replay.duck_contact_forces(m, d, {1})
        self.assertGreaterEqual(len(out), 1)  # face-face contact: several points share the load
        w = m.body_mass[1] * abs(m.opt.gravity[2])
        fz = sum(float(r["force"][2]) for r in out)
        fx = sum(float(r["force"][0]) for r in out)
        fy = sum(float(r["force"][1]) for r in out)
        self.assertAlmostEqual(fz, w, delta=0.02 * w)  # at rest: the contacts carry the weight
        self.assertLess(abs(fx), 0.02 * w)
        self.assertLess(abs(fy), 0.02 * w)
        self.assertEqual(m0_replay.duck_contact_forces(m, d, set()), [],
                         "no duck body -> no contacts")


class TestSubstepForceTimeAlignment(unittest.TestCase):
    """R5 §5.1: force read after mj_step k corresponds to the impulse of the step just solved.
    A previous-substep cached read must break closure during the impact transient."""

    def test_impact_window_momentum_closure(self):
        xml = ('<mujoco><worldbody>'
               '<geom type="plane" size="10 10 0.1"/>'
               '<body pos="0 0 1.2"><joint type="free"/><geom type="sphere" size="0.08"/></body>'
               '</worldbody></mujoco>')
        m = mujoco.MjModel.from_xml_string(xml)
        d = mujoco.MjData(m)
        dt = m.opt.timestep
        M = m.body_mass[1]
        g = abs(m.opt.gravity[2])
        duck = {1}
        zs = [d.xpos[1][2]]
        per_step_J = []
        touch = None
        for k in range(4000):
            mujoco.mj_step(m, d)
            zs.append(d.xpos[1][2])
            forces = m0_replay.duck_contact_forces(m, d, duck)
            per_step_J.append(sum(r["force"][2] for r in forces) * dt)
            if d.ncon and touch is None:
                touch = len(zs) - 1
                # a cached-force read would see zero contact force on the first touched substep
                self.assertGreater(sum(abs(r["force"][2]) for r in forces), 0.1 * M * g,
                                   "first contact substep must already carry force (no stale cache)")
        self.assertIsNotNone(touch)
        # window straddling touchdown; z axis: dP = J_contacts - M*g*T (gravity is external, known).
        # Window [i0, i1] covers transitions i0..i1-1 -> sum per_step_J[i0:i1].
        i0, i1 = max(2, touch - 3), touch + 40
        v_start = (zs[i0 + 1] - zs[i0 - 1]) / (2 * dt)
        v_end = (zs[i1 + 1] - zs[i1 - 1]) / (2 * dt)
        dP = M * (v_end - v_start)
        Jz_win = sum(per_step_J[i0:i1]) - M * g * (i1 - i0) * dt
        residual = abs(dP - Jz_win)
        gate = max(0.02, 0.10 * abs(dP))
        self.assertLessEqual(residual, gate,
                             f"momentum closure failed: dP={dP:.4f} J_ext={Jz_win:.4f} "
                             f"residual={residual:.4f} gate={gate:.4f}")


class TestAllExternalContactsMomentum(unittest.TestCase):
    """Non-foot external contacts are included (no geom filtering); multiple simultaneous
    contacts sum; closure holds with gravity accounted on z."""

    def test_two_contact_body_closure(self):
        xml = ('<mujoco><worldbody>'
               '<geom type="plane" size="10 10 0.1"/>'
               '<body pos="0 0 0.8"><joint type="free"/><geom type="sphere" size="0.15" pos="-0.15 0 0"/>'
               '<geom type="sphere" size="0.15" pos="0.15 0 0"/></body>'
               '</worldbody></mujoco>')
        m = mujoco.MjModel.from_xml_string(xml)
        d = mujoco.MjData(m)
        dt = m.opt.timestep
        M = m.body_mass[1]
        g = abs(m.opt.gravity[2])
        duck = {1}
        zs = [d.xpos[1][2]]
        per_step_J = []
        touch = None
        for k in range(4000):
            mujoco.mj_step(m, d)
            zs.append(d.xpos[1][2])
            forces = m0_replay.duck_contact_forces(m, d, duck)
            per_step_J.append(sum(r["force"][2] for r in forces) * dt)
            if d.ncon >= 2 and touch is None:
                touch = len(zs) - 1
                self.assertEqual(len(forces), 2,
                                 "both external contacts of one duck body must be returned")
        self.assertIsNotNone(touch, "expected two simultaneous floor contacts")
        i0, i1 = max(2, touch - 3), touch + 40
        v_start = (zs[i0 + 1] - zs[i0 - 1]) / (2 * dt)
        v_end = (zs[i1 + 1] - zs[i1 - 1]) / (2 * dt)
        dP = M * (v_end - v_start)
        Jz = sum(per_step_J[i0:i1]) - M * g * (i1 - i0) * dt
        residual = abs(dP - Jz)
        gate = max(0.02, 0.10 * abs(dP))
        self.assertLessEqual(residual, gate,
                             f"two-contact closure failed: dP={dP:.4f} J={Jz:.4f} res={residual:.4f}")


class TestReplayHooks(unittest.TestCase):
    """replay_one gains read-only hooks without changing fields/defaults; observer on a fused
    env is rejected; goldens preserved; first-meter bracket persisted."""

    @classmethod
    def setUpClass(cls):
        cls.env_cfg, cls.runner, cls.cols, cls.fell_i, cls.decimation, cls.duck_bodies = build_setup()

    def test_golden_seeds_8_9_and_substep_count(self):
        for seed, g in GOLDEN.items():
            calls = [0]

            def on_substep(model, data, _c=calls):
                _c[0] += 1

            rec = m0_replay.replay_one(self.env_cfg, self.runner, self.cols, self.fell_i, seed,
                                       on_substep=on_substep)
            self.assertEqual(rec["n"], g["n"], f"seed {seed} tick count")
            metric, t = rec["metric"], rec["t"]
            idx = int(np.argmax(metric >= BAR))
            self.assertTrue(metric[idx] >= BAR and (idx == 0 or metric[idx - 1] < BAR))
            self.assertAlmostEqual(float(t[idx]), g["first_meter_t"], places=6,
                                   msg=f"seed {seed} first-meter time")
            self.assertAlmostEqual(float(t[-1]), g["total_t"], places=6, msg=f"seed {seed} total time")
            self.assertEqual(int(np.count_nonzero(rec["fell"] > 0.5)), g["falls"], f"seed {seed} falls")
            self.assertEqual(calls[0], g["n"] * self.decimation,
                             f"seed {seed}: on_substep must fire once per physics substep")

    def test_observer_does_not_mutate_state(self):
        stock = m0_replay.replay_one(self.env_cfg, self.runner, self.cols, self.fell_i, 8)
        seen = []

        def on_transition(st, term, trunc):
            seen.append((bool(term), bool(trunc)))

        def on_substep(model, data):
            len(data.contact)  # read-only probe: never write

        instr = m0_replay.replay_one(self.env_cfg, self.runner, self.cols, self.fell_i, 8,
                                     on_transition=on_transition, on_substep=on_substep)
        for key in stock:
            a, b = stock[key], instr[key]
            if isinstance(a, np.ndarray):
                self.assertTrue(np.array_equal(a, b, equal_nan=True), f"field {key} drifted")
            else:
                self.assertEqual(a, b, f"field {key} drifted")
        self.assertEqual(len(seen), stock["n"])
        self.assertTrue(seen[-1][0] or seen[-1][1], "last transition must terminate")

    def test_metric_crossing_bracket(self):
        rec = m0_replay.replay_one(self.env_cfg, self.runner, self.cols, self.fell_i, 8)
        br = m0_replay.first_meter_bracket(rec, BAR)
        self.assertAlmostEqual(br["t_at"], 0.84, places=6)
        self.assertLess(br["prev"]["metric"], BAR)
        self.assertGreaterEqual(br["cross"]["metric"], BAR)
        self.assertAlmostEqual(br["prev"]["t"], float(rec["t"][br["i"] - 1]), places=9)
        self.assertAlmostEqual(br["cross"]["t"], float(rec["t"][br["i"]]), places=9)

    def test_fused_observer_rejected(self):
        real_make_env = m0_replay.make_env

        def make_fused(cfg, seed, fused=False):
            env = real_make_env(cfg, seed, fused)
            env._fused = object()  # sentinel: a fused kernel is attached
            return env

        with mock.patch.object(m0_replay, "make_env", make_fused):
            with self.assertRaises(ValueError):
                m0_replay.replay_one(self.env_cfg, self.runner, self.cols, self.fell_i, 8,
                                     on_substep=lambda model, data: None)


if __name__ == "__main__":
    unittest.main(verbosity=2)