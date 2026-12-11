"""Final-review fixes: each test reproduces one confirmed finding (RED before fix).

C1  baseline must run the SINGLE-NODE program, not C-strict
C2  A6 must fail closed when no node events were observed on either side
I4  A1 must resolve pinned paths from the repo root, not the process cwd
I5  empty recordings must fail closed (never PASS on nothing)
I6  seed parsing must be real (dead `__dict__` assignment removed) and seed_set enforced
M11 PLAN.md must carry the G0 admission status (checked in test_g0_register)
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import g0_assert  # noqa: E402
import g0_run  # noqa: E402


def _rec(actions, events=None):
    return {"actions": actions, "ticks": list(range(len(actions))),
            "node_events": events if events is not None else [],
            "finish_t": 2.3, "done_events": [{"kind": "end", "tick": len(actions)}],
            "traj_sha256": g0_assert.action_sha256(actions)}


def test_c1_baseline_program_is_single_node(tmp_path):
    """A baseline recorded with the C-strict program cannot measure single-node behaviour."""
    src = (ROOT / "tools/g0_run.py").read_text()
    assert 'base = record("baseline", c_strict)' not in src, \
        "baseline must not run the C-strict program"


def test_c2_a6_fails_closed_without_node_events():
    base = {8: _rec([[1.0] * 14] * 5)}
    strict = {8: _rec([[1.0] * 14] * 5)}
    v = g0_assert.assert_all(base, strict, None, None)
    assert v["assertions"]["A6"]["pass"] is False, "no observed node transitions must not pass A6"


def test_i4_a1_resolves_paths_from_repo_root(tmp_path, monkeypatch):
    """Pinned paths are repo-relative; a different cwd must not break A1."""
    import os
    policy = ROOT / "submissions/r45_sprint_hinge/policy.mlp.json"
    assert policy.exists()
    import hashlib
    sha = hashlib.sha256(policy.read_bytes()).hexdigest()
    manifest = {"baseline": {"files": {"submissions/r45_sprint_hinge/policy.mlp.json": sha}}}
    monkeypatch.chdir(tmp_path)   # run from an unrelated cwd
    ok, detail = g0_assert._a1_digest(manifest)
    assert ok, detail


def test_i5_empty_recordings_fail_closed():
    v = g0_assert.assert_all({}, {}, None, None)
    assert v["verdict"] == "BLOCKED"


def test_i6_parse_seeds_helper_and_seed_set_enforced(tmp_path):
    assert g0_run.parse_seeds("8-10,12") == [8, 9, 10, 12]
    base = {s: _rec([[1.0] * 14] * 3) for s in (8, 9, 10)}
    strict = {s: _rec([[1.0] * 14] * 3) for s in (8, 9)}   # missing 10 vs manifest
    manifest = {"seed_set": [8, 9, 10], "baseline": {"files": {}}}
    v = g0_assert.assert_all(base, strict, None, manifest)
    assert v["assertions"]["A3"]["pass"] is False
