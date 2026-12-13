"""Segment official DuckBench sprint trajectories into fixed-distance segments.

Reuses `experiments/sprint-champion-compare/decode.py` (validated on real champion
trajectories) and adds the guard the decoder lacks: `nq` must be 21. Thresholds act on
`tail[0]` — torso_reach — never on `q[:,0]` (root x): the two differ by 4.5-5.2 cm,
about 18-21 ms, which is enough to eat the 15 ms criterion.

Time axis: frame i is at `i * 0.02` s (50 Hz). Crossings are linearly interpolated
between the two bracketing frames; taking the first frame at or past a level would
bias every segment late by up to one frame.
"""
from __future__ import annotations

import sys
from pathlib import Path

NQ = 21          # sprint policy joint count (K52/K70)
DT = 0.02        # 50 Hz
TOL_FRAMES = 1.0
LEVEL_1M = 1.0
LEVEL_32M = 3.2
LEVEL_FINISH = 4.5


def _decode():
    """Import the shared decoder from the repo root (the directory name has hyphens)."""
    root = Path(__file__).resolve().parents[2]
    d = root / "experiments" / "sprint-champion-compare"
    if str(d) not in sys.path:
        sys.path.insert(0, str(d))
    import decode  # noqa: WPS433

    return decode


def load_checked(path):
    """Decode a DUCKTRJ1 file and reject any trajectory that is not 21-DOF.

    `decode.load` checks only the magic bytes and strides by `nq+3`, so it happily
    decodes a 20-DOF file; the assertion has to live here.
    """
    nq, frames, rows = _decode().load(path)
    if nq != NQ:
        raise ValueError(f"unexpected nq={nq} in {path} (expected {NQ})")
    return nq, frames, rows


def crossing_time(rows, level):
    """First time `torso_reach` (row[NQ]) reaches `level`, interpolated; None if never."""
    prev = rows[0][NQ]
    if prev >= level:
        return 0.0
    for i in range(1, len(rows)):
        cur = rows[i][NQ]
        if cur >= level:
            span = cur - prev
            frac = (level - prev) / span if span > 0 else 0.0
            return (i - 1 + frac) * DT
        prev = cur
    return None


def _sub(a, b):
    return None if a is None or b is None else a - b


def segments(rows):
    """Three segment boundaries and durations; unreached levels yield None."""
    t1 = crossing_time(rows, LEVEL_1M)
    t32 = crossing_time(rows, LEVEL_32M)
    tf = crossing_time(rows, LEVEL_FINISH)
    return {
        "t_1m": t1,
        "t_32m": t32,
        "t_finish": tf,
        "seg_start": t1,
        "seg_mid": _sub(t32, t1),
        "seg_finish": _sub(tf, t32),
    }


def check_against_panel(seg, finish_t, tol_frames=TOL_FRAMES):
    """True when the traj's finish crossing matches the panel's unrounded finish_t."""
    t = seg.get("t_finish")
    if t is None or finish_t is None:
        return False
    return abs(t - finish_t) <= tol_frames * DT
