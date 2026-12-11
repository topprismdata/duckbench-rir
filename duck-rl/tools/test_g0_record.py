"""G0 Task 2: per-tick action + node-event recorder (spec §4 A5/A6).

Contract under test (g0_record):
  record_replay(entry, submission, config, program, seeds, out) -> dict
    {seed: {actions: [[14 floats]...], ticks: [int...], node_events: [{node,tick}...],
            finish_t: float, done_events: [{kind,tick}...], traj_sha256: str}}

Pure helpers are tested without MuJoCo; the end-to-end recorder is tested on one
seed, few steps, with a tiny step cap so the test stays fast.
"""
import json
import math
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "tools"))

import g0_record  # noqa: E402


def test_canonical_action_hash_is_order_and_repr_stable():
    a = [[0.1, -0.0], [1.0, 2.0]]
    b = [[0.1, 0.0], [1.0, 2.0]]          # -0.0 normalises to 0.0
    assert g0_record.action_sha256(a) == g0_record.action_sha256(b)
    c = [[1.0, 2.0], [0.1, -0.0]]         # order matters
    assert g0_record.action_sha256(a) != g0_record.action_sha256(c)


def test_action_row_shape_rejects_wrong_dim():
    with pytest.raises(ValueError):
        g0_record.validate_actions([[0.0] * 13])
    with pytest.raises(ValueError):
        g0_record.validate_actions([])
    g0_record.validate_actions([[0.0] * 14, [1.0] * 14])


def test_node_events_must_be_monotonic_and_known():
    ok = [{"node": "launch", "tick": 0}, {"node": "drive", "tick": 15}, {"node": "finish", "tick": 90}]
    g0_record.validate_node_events(ok)
    with pytest.raises(ValueError):
        g0_record.validate_node_events([{"node": "drive", "tick": 15}, {"node": "launch", "tick": 0}])
    with pytest.raises(ValueError):
        g0_record.validate_node_events([{"node": "nope", "tick": 0}])


def test_record_replay_end_to_end_one_seed(tmp_path):
    """One seed, capped steps: must emit 14-d actions, node events, finish_t, hash."""
    out = tmp_path / "rec.json"
    rec = g0_record.record_replay(
        entry="smoke",
        submission=str(ROOT / "submissions/r45_sprint_hinge"),
        config=str(ROOT / "configs/sprint/g0_replay.py"),
        program=str(ROOT / "programs/sprint-phase3.json"),
        seeds=[8],
        out=out,
        max_ticks=40,
    )
    d = rec[8]
    assert len(d["actions"]) == len(d["ticks"]) == len(rec[8]["actions"])
    assert all(len(a) == 14 for a in d["actions"])
    assert "finish_t" in d and isinstance(d["finish_t"], float)
    assert d["traj_sha256"] == g0_record.action_sha256(d["actions"])
    assert out.exists() and json.loads(out.read_text())["records"]["8"]["traj_sha256"] == d["traj_sha256"]
