"""R7 Task 2 tests: DUCKTRJ1 segmentation must be exact to the 20 ms grid.

The tool reads official-engine trajectories (`nq=21`, 50 Hz, `tail[0] = torso_reach`)
and turns them into three segment times. Reconciliation uses the panel row's
**unrounded** `milestones.finish_t`, not the rounded `finish_t`: on the registered
r48/r48 control the traj crossing matches `milestones.finish_t` to 0.000 ms while
the rounded field is off by up to 4.6 ms.
"""
from __future__ import annotations

import struct
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import segment_times as st  # noqa: E402


def write_traj(path, nq=21, frames=800, tail0=lambda i: 0.5 * 0.02 * i):
    """Synthesise a DUCKTRJ1 file: magic, `<II nq,n>`, then `n` rows of `nq+3` float32."""
    out = bytearray(b"DUCKTRJ1")
    out += struct.pack("<II", nq, frames)
    for i in range(frames):
        row = [0.0] * nq + [tail0(i), 1.0, 0.0]
        out += struct.pack(f"<{nq + 3}f", *row)
    Path(path).write_bytes(bytes(out))


class CrossingTimeTest(unittest.TestCase):
    def test_crossing_is_interpolated_to_the_20ms_grid(self):
        # torso_reach = 0.5*t  ->  1.0 m at t=2.0 s, 3.2 m at t=6.4 s
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "synthetic.traj"
            write_traj(p, frames=800)
            nq, frames, rows = st.load_checked(p)
            self.assertEqual(nq, 21)
            self.assertEqual(frames, 800)
            self.assertAlmostEqual(st.crossing_time(rows, 1.0), 2.0, delta=0.02)
            self.assertAlmostEqual(st.crossing_time(rows, 3.2), 6.4, delta=0.02)

    def test_crossing_interpolates_between_the_two_bracketing_frames(self):
        # tail0 = 0.5*t -> frame 100 is 1.000 m at t=2.00 s, frame 101 is 1.010 m at 2.02 s.
        # Crossing 1.005 m must land exactly halfway: 2.010 s, not on either frame.
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "mid.traj"
            write_traj(p, frames=800)  # default tail0 = 0.5*t
            _, _, rows = st.load_checked(p)
            self.assertAlmostEqual(st.crossing_time(rows, 1.005), 2.01, delta=0.001)

    def test_crossing_returns_none_when_the_level_is_never_reached(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "short.traj"
            write_traj(p, frames=100, tail0=lambda i: 0.01 * i)  # max 0.99
            _, _, rows = st.load_checked(p)
            self.assertIsNone(st.crossing_time(rows, 1.0))


class LoadCheckedTest(unittest.TestCase):
    def test_rejects_a_non_21_dof_trajectory(self):
        # decode.load itself accepts nq=20 and strides by nq+3; the guard must be ours
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.traj"
            write_traj(p, nq=20)
            with self.assertRaises((ValueError, AssertionError)):
                st.load_checked(p)


class SegmentsTest(unittest.TestCase):
    def test_segments_are_ordered_and_span_the_finish(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "synthetic.traj"
            write_traj(p, frames=800)  # 0.5*t -> finish 4.5 m at t=9.0 s
            _, _, rows = st.load_checked(p)
            seg = st.segments(rows)
            self.assertEqual(
                set(seg), {"t_1m", "t_32m", "t_finish", "seg_start", "seg_mid", "seg_finish"}
            )
            self.assertTrue(0.0 < seg["t_1m"] < seg["t_32m"] < seg["t_finish"])
            self.assertAlmostEqual(seg["seg_start"], seg["t_1m"], places=9)
            self.assertAlmostEqual(seg["seg_mid"], seg["t_32m"] - seg["t_1m"], places=9)
            self.assertAlmostEqual(seg["seg_finish"], seg["t_finish"] - seg["t_32m"], places=9)
            self.assertAlmostEqual(
                seg["seg_start"] + seg["seg_mid"] + seg["seg_finish"], seg["t_finish"], places=9
            )


class CheckAgainstPanelTest(unittest.TestCase):
    SEG = {"t_1m": 0.8, "t_32m": 1.7, "t_finish": 2.28, "seg_start": 0.8, "seg_mid": 0.9, "seg_finish": 0.58}

    def test_accepts_a_match_within_one_frame(self):
        self.assertTrue(st.check_against_panel(self.SEG, 2.28 + 0.01))

    def test_rejects_a_two_frame_mismatch(self):
        self.assertFalse(st.check_against_panel(self.SEG, 2.28 + 0.04))


if __name__ == "__main__":
    unittest.main()
