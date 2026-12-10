"""E09 launch-timing Task 2 tests (BLK-04): reward probe contract.

Frozen semantics: docs/plans/2026-12-10-e09-sprint-launch.md Task 2 (frozen interface + the seven
frozen test names), matching lab/learn.py:61-84 and train.py:489-496.

score_reward(state_rows, unpack, reward_terms, weights, *, dt, gamma, early_fall_component=None):
  r_k = dt * sum_i weights[i] * term_i(s_k, a_k, s_{k+1}); the scorer integrates the SAME post-
  transition states training passed to reward (no rows after termination). Returns per-term
  integrated (undiscounted logged return) and discounted (sum gamma^k r_k) totals for the current
  and (when early_fall_component is set) the alternate trajectory, plus a verdict.
  early_fall_component = {"term": name, "w_time": float, "race_s": float}: the offline alternate
  adds back w_time * max(0, race_s - t_k) * fell_k / dt to the designated term, removing the
  remaining-time fall penalty. The /dt matches the source term's /0.02 scale (sign + dimensions
  verified, not the formula's appearance alone).

sn_chain reward constants (configs/sprint/sn_chain.py): RACE_S=30.0, REWARD_PARAMS={w_metric:2.0,
w_prog:3.0, w_finish:5.0, w_time:0.5, fall_pen:2.0, w_head:0.5, w_smooth:0.1}; GAMMA=0.99 (inherited,
train.py:345); weights = Move.weights(0.0) = all 1.0 (no curriculum).

Frozen arithmetic (from the plan): one tick at term rate 250 integrates to +5 (dt*250); at tick 2
discounts to 5*gamma^2; an early fall at t=0 integrates to -17 (dt * -(fall_pen + w_time*RACE_S)/0.02
= 0.02 * -850); removing the remaining-time component gives -2 (dt * -fall_pen/0.02 = -2.0) while the
separate `time` term is unchanged.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tools"))

import numpy as np

import e09_reward_probe as probe

_DT = 0.02
_GAMMA = 0.99
_RACE_S = 30.0
_W_TIME = 0.5


def _cfg():
    import train
    cfg_path = (HERE / "configs" / "sprint" / "sn_chain.py").resolve()
    cfg_mod = train.load_config(cfg_path)
    if callable(getattr(cfg_mod, "after_set", None)):
        cfg_mod.after_set()
    return train, cfg_mod, dict(cfg_mod.REWARD_PARAMS)


def _duck(n: int, **kw) -> dict:
    """Synthetic unpacked duck state: neutral (zero) baseline, per-tick overrides."""
    d = {k: np.zeros(n) for k in ("dmetric", "up32", "finish_now", "finished", "t", "fell", "hdg")}
    d["disp"] = np.zeros((n, 3))
    d["prev_disp"] = np.zeros((n, 3))
    d["action"] = np.zeros((n, 14))
    d["prev_action"] = np.zeros((n, 14))
    for k, v in kw.items():
        d[k] = np.full(n, float(v)) if np.isscalar(v) else v
    return d


def _score(train, cfg_mod, params, duck: dict, **kw):
    """score_reward wired to a synthetic duck (identity unpack over a dummy row array)."""
    reward_terms = train.reward_fn(cfg_mod, params)
    names = sorted(reward_terms(duck).keys())
    weights = probe.trainer_weights(cfg_mod, names)
    n = duck["t"].shape[0]
    return probe.score_reward(np.zeros((n, 1)), lambda _rows: duck, reward_terms, weights,
                              dt=_DT, gamma=_GAMMA, **kw)


class TestRewardProbe(unittest.TestCase):
    # ---- frozen test 1: terminal reward scaling + discounting + fall removal ----
    def test_terminal_reward_is_scaled_and_discounted(self):
        train, cfg_mod, params = _cfg()
        # (a) one tick at term rate 250 integrates to +5: finish = w_finish*finish_now/0.02 = 5*1/0.02 = 250.
        duck = _duck(1, finish_now=1.0, finished=1.0)
        out = _score(train, cfg_mod, params, duck)
        self.assertAlmostEqual(out["per_term_integrated"]["finish"], 5.0, places=9)
        self.assertAlmostEqual(out["return_undiscounted"], 5.0, places=9)
        # (b) at tick 2 discounts to 5*gamma^2.
        duck = _duck(3, finish_now=np.array([0.0, 0.0, 1.0]), finished=np.array([0.0, 0.0, 1.0]))
        out = _score(train, cfg_mod, params, duck)
        self.assertAlmostEqual(out["per_term_discounted"]["finish"], 5.0 * _GAMMA ** 2, places=9)
        # (c) early fall at t=0 integrates to -17: -(fall_pen + w_time*RACE_S)/0.02 * dt = -850*0.02.
        duck = _duck(1, fell=1.0, t=0.0, finished=0.0)
        out = _score(train, cfg_mod, params, duck)
        self.assertAlmostEqual(out["per_term_integrated"]["fall"], -17.0, places=9)
        # (d) removing the remaining-time component gives -2 while the separate `time` term is unchanged.
        comp = {"term": "fall", "w_time": _W_TIME, "race_s": _RACE_S}
        out = _score(train, cfg_mod, params, duck, early_fall_component=comp)
        self.assertAlmostEqual(out["alternate"]["per_term_integrated"]["fall"], -2.0, places=9)
        self.assertAlmostEqual(out["alternate"]["per_term_integrated"]["time"],
                               out["per_term_integrated"]["time"], places=12)

    # ---- frozen test 2: absent contrast -> UNRESOLVED, never an alignment verdict ----
    def test_zero_variance_and_no_falls_not_identified(self):
        train, cfg_mod, params = _cfg()
        comp = {"term": "fall", "w_time": _W_TIME, "race_s": _RACE_S}
        duck = _duck(3, finished=np.array([0.0, 0.0, 1.0]), finish_now=np.array([0.0, 0.0, 1.0]))
        out = _score(train, cfg_mod, params, duck, early_fall_component=comp)
        self.assertEqual(out["verdict"], "UNRESOLVED")
        self.assertAlmostEqual(out["alternate"]["delta_discounted"], 0.0, places=12)
        trajs = [{"score": out, "seed": 8, "first_meter_s": 0.8, "finish_s": 2.3,
                  "fell": False, "finished": True}]
        an = probe.analyze_contrast(trajs)
        self.assertEqual(an["verdict"], "UNRESOLVED")

    # ---- frozen test 3: a fast-prefix fall never enters the paired clean-finisher analysis ----
    def test_dnf_not_fast_finisher(self):
        train, cfg_mod, params = _cfg()
        comp = {"term": "fall", "w_time": _W_TIME, "race_s": _RACE_S}
        dnf_duck = _duck(2, fell=np.array([0.0, 1.0]), t=np.array([0.3, 0.4]),
                         finished=np.array([0.0, 0.0]))
        dnf_score = _score(train, cfg_mod, params, dnf_duck, early_fall_component=comp)
        clean_duck = _duck(2, finished=np.array([0.0, 1.0]), finish_now=np.array([0.0, 1.0]))
        clean_score = _score(train, cfg_mod, params, clean_duck, early_fall_component=comp)
        trajs = [
            {"score": dnf_score, "seed": 8, "first_meter_s": 0.5, "finish_s": None,
             "fell": True, "finished": False},
            {"score": clean_score, "seed": 9, "first_meter_s": 0.8, "finish_s": 2.3,
             "fell": False, "finished": True},
        ]
        an = probe.analyze_contrast(trajs)
        self.assertIn(8, an["strata"]["fall_dnf"])
        self.assertNotIn(8, an["strata"]["clean_finish"])
        self.assertIn(9, an["strata"]["clean_finish"])
        self.assertIn(8, an["excluded_dnf_from_hr1"])

    # ---- frozen test 4: item-by-item parity with the original training reward calls ----
    def test_native_reward_trace_parity(self):
        import test_e09_launch_replay as tlr
        import train
        from duck_rl.env import DT, make_unpack

        env_cfg, runner, cols, fell_i, _dec, _bodies = tlr.build_setup()
        cfg_mod = train.load_config((HERE / "configs" / "sprint" / "sn_chain.py").resolve())
        params = dict(cfg_mod.REWARD_PARAMS)
        S, _total_t, _ft, _fell = probe.rollout(env_cfg, runner, cols, fell_i, 8)
        unpack = make_unpack(env_cfg["info"])
        reward_terms = train.reward_fn(cfg_mod, params)
        names = sorted(reward_terms(unpack(S)).keys())
        weights = probe.trainer_weights(cfg_mod, names)

        # the original training reward calls: r = sum_i weights[i]*term_i, scaled by DT (learn.py:69,84).
        terms = reward_terms(unpack(S))
        expected = {n: float(np.sum(weights[n] * terms[n])) * DT for n in names}
        got = probe.score_reward(S, unpack, reward_terms, weights, dt=DT, gamma=_GAMMA)
        self.assertGreater(S.shape[0], 5, "need a real multi-transition episode")
        for n in names:
            self.assertAlmostEqual(got["per_term_integrated"][n], expected[n], places=8, msg=n)
            self.assertAlmostEqual(got["per_term_discounted"][n],
                                   float(np.sum(_GAMMA ** np.arange(S.shape[0]) * weights[n] * terms[n]) * DT),
                                   places=8, msg=n + " discounted")

    # ---- frozen test 5: no double-integrated terminal penalty ----
    def test_terminal_counted_exactly_once(self):
        train, cfg_mod, params = _cfg()
        duck = _duck(2, fell=np.array([0.0, 1.0]), t=np.array([0.3, 0.4]),
                     finished=np.array([0.0, 0.0]))
        out = _score(train, cfg_mod, params, duck)
        expected = _DT * -(2.0 + _W_TIME * (_RACE_S - 0.4)) / 0.02  # one fell tick, counted once
        self.assertAlmostEqual(out["per_term_integrated"]["fall"], expected, places=9)
        self.assertEqual(out["falls"], 1)

    # ---- frozen test 6: clean trajectories unchanged under the alternate reward ----
    def test_fall_removal_clean_invariance(self):
        train, cfg_mod, params = _cfg()
        comp = {"term": "fall", "w_time": _W_TIME, "race_s": _RACE_S}
        duck = _duck(3, finished=np.array([0.0, 0.0, 1.0]), finish_now=np.array([0.0, 0.0, 1.0]),
                     dmetric=np.array([0.02, 0.03, 0.02]))
        out = _score(train, cfg_mod, params, duck, early_fall_component=comp)
        self.assertAlmostEqual(out["alternate"]["return_discounted"], out["return_discounted"], places=12)
        for name in out["per_term_integrated"]:
            self.assertAlmostEqual(out["alternate"]["per_term_integrated"][name],
                                   out["per_term_integrated"][name], places=12, msg=name)

    # ---- frozen test 7: the independent `time` term and all other components keep original values ----
    def test_early_fall_removal_only_target_term(self):
        train, cfg_mod, params = _cfg()
        comp = {"term": "fall", "w_time": _W_TIME, "race_s": _RACE_S}
        duck = _duck(2, fell=np.array([0.0, 1.0]), t=np.array([0.3, 0.4]),
                     finished=np.array([0.0, 0.0]), dmetric=np.array([0.02, 0.0]))
        out = _score(train, cfg_mod, params, duck, early_fall_component=comp)
        for name in out["per_term_integrated"]:
            if name == "fall":
                continue  # only the designated term changes
            self.assertAlmostEqual(out["alternate"]["per_term_integrated"][name],
                                   out["per_term_integrated"][name], places=12, msg=name)


if __name__ == "__main__":
    unittest.main()