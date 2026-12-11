"""G0 Task 3: A1-A7 fail-closed assertions (spec §4) and Tier B diagnostics (§5).

The gate decision is fail-closed: A1-A7 must all be true on C-strict.
These tests pin each Review Focus line:
  - missing/duplicate seed -> fail closed, never an intersection
  - action scope: strict compares all ticks, stock only shared segments
  - DNF=30 and recover round-trip preserved in the event sequence
  - digests recomputed from disk, never trusted from the manifest
  - happy path all-true -> PASS
  - CI across zero never overrides the gate in either direction
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import g0_assert  # noqa: E402


def _rec(seed_actions, finish=2.3, events=None, nodes=None):
    """Build a recorder-shaped mapping for one entry (all seeds same shape)."""
    out = {}
    for seed, acts in seed_actions.items():
        out[str(seed)] = {
            "actions": acts,
            "ticks": list(range(len(acts))),
            "node_events": nodes if nodes is not None else [{"node": "launch", "tick": 0}, {"node": "drive", "tick": 15}],
            "finish_t": finish,
            "done_events": events if events is not None else [{"kind": "end", "tick": len(acts)}],
            "traj_sha256": g0_assert.action_sha256(acts) if hasattr(g0_assert, "action_sha256") else "x",
        }
    return out


def _manifest(tmp_path, policy: Path):
    import hashlib
    sha = hashlib.sha256(policy.read_bytes()).hexdigest()
    return {
        "baseline": {"submission": "submissions/r45_sprint_hinge",
                     "files": {str(policy): sha}},
        "seed_set": list(range(8, 40)),
        "not_observable": ["actuator_internal_state (fixture)"],
        "programs": {"c_strict": {"path": "programs/sprint-g0-c-strict.json", "sha256": "s"},
                     "c_stock": {"path": "programs/sprint-phase3.json", "sha256": "k"}},
    }


def _same(n_seeds=2, ticks=20):
    return _rec({s: [[0.1 * i] * 13 + [0.5] for i in range(ticks)] for s in range(8, 8 + n_seeds)})


def test_seed_set_mismatch_fails_closed(tmp_path):
    policy = tmp_path / "policy.mlp.json"; policy.write_text("{}")
    base = _same()
    strict = {k: v for k, v in base.items() if k != "9"}   # missing seed 9
    verdict = g0_assert.assert_all(base, strict, base, _manifest(tmp_path, policy))
    assert verdict["assertions"]["A3"]["pass"] is False
    assert verdict["verdict"] == "BLOCKED"


def test_strict_all_ticks_stock_shared_only():
    base = _rec({8: [[1.0] * 14] * 10})
    strict = _rec({8: [[1.0] * 14] * 10})
    stock = _rec({8: [[9.0] * 14] * 5 + [[1.0] * 14] * 5})   # launch differs, shared tail equal
    v = g0_assert.assert_all(base, strict, stock, None,
                             shared_from_tick={"stock": 5})
    assert v["assertions"]["A5"]["pass"] is True            # strict all ticks
    assert v["diagnostics"]["stock_action_diffs"] == 0      # shared segment identical
    # and a difference INSIDE the shared segment is reported
    stock2 = _rec({8: [[9.0] * 14] * 5 + [[1.0] * 14] * 4 + [[3.0] * 14]})
    v_s = g0_assert.assert_all(base, strict, stock2, None, shared_from_tick={"stock": 5})
    assert v_s["diagnostics"]["stock_action_diffs"] >= 1
    # strict with a diff anywhere fails
    bad = _rec({8: [[1.0] * 14] * 9 + [[2.0] * 14]})
    v2 = g0_assert.assert_all(base, bad, stock, None, shared_from_tick={"stock": 5})
    assert v2["assertions"]["A5"]["pass"] is False
    assert v2["verdict"] == "BLOCKED"


def test_dnf_and_recover_events_preserved():
    acts = {8: [[1.0] * 14] * 5}
    ev = [{"kind": "fall", "tick": 2}, {"kind": "recover", "tick": 3}, {"kind": "end", "tick": 5}]
    base = _rec(acts, finish=30.0, events=ev)
    strict = _rec(acts, finish=30.0, events=ev)
    v = g0_assert.assert_all(base, strict, base, None)
    assert v["assertions"]["A7"]["pass"] is True
    dropped = _rec(acts, finish=30.0, events=[{"kind": "fall", "tick": 2}, {"kind": "end", "tick": 5}])
    v2 = g0_assert.assert_all(base, dropped, base, None)
    assert v2["assertions"]["A7"]["pass"] is False


def test_digests_recomputed_not_trusted(tmp_path):
    policy = tmp_path / "policy.mlp.json"; policy.write_text('{"real":1}')
    m = _manifest(tmp_path, policy)
    m["baseline"]["files"][str(policy)] = "0" * 64      # manifest lies
    v = g0_assert.assert_all(_same(), _same(), _same(), m)
    assert v["assertions"]["A1"]["pass"] is False


def test_happy_path_all_true(tmp_path):
    policy = tmp_path / "policy.mlp.json"; policy.write_text("{}")
    base = _same()
    strict = json.loads(json.dumps(base))
    v = g0_assert.assert_all(base, strict, base, _manifest(tmp_path, policy))
    assert v["verdict"] == "PASS"
    assert all(v["assertions"][k]["pass"] for k in ("A1", "A3", "A5", "A6", "A7"))


def test_ci_crossing_zero_does_not_override(tmp_path):
    policy = tmp_path / "policy.mlp.json"; policy.write_text("{}")
    base = _rec({s: [[1.0] * 14] * 10 for s in range(8, 40)})
    strict = _rec({s: [[1.0] * 14] * 10 for s in range(8, 40)})
    v = g0_assert.assert_all(base, strict, base, _manifest(tmp_path, policy),
                             diagnostics={"delta": -0.005, "ci95": [-0.014, 0.003]})
    assert v["verdict"] == "PASS"          # CI never downgrades a true A-set
    # and never upgrades a failed A-set
    strict[9] = {"actions": [[2.0] * 14] * 10, "ticks": list(range(10)),
                 "node_events": [{"node": "launch", "tick": 0}, {"node": "drive", "tick": 15}],
                 "finish_t": 2.3, "done_events": [{"kind": "end", "tick": 9}],
                 "traj_sha256": "x"}
    v2 = g0_assert.assert_all(base, strict, base, _manifest(tmp_path, policy),
                              diagnostics={"delta": -0.05, "ci95": [-0.09, -0.01]})
    assert v2["verdict"] == "BLOCKED"
