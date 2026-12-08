"""Check opponent role decisions at the P1.1 boundaries, not DSL spelling."""
import hashlib
import math
import unittest
from pathlib import Path

from build_sumo_opponents import META, load_stock, z_b1, z_b2, z_c1, z_c2
import json


def evaluate(expression, **state):
    return eval(expression, {"__builtins__": {}}, {
        "choose": lambda flag, a, b: a if flag else b,
        "clamp": lambda value, lo, hi: min(hi, max(lo, value)),
        "wrap": lambda angle: math.remainder(angle, math.tau),
        "abs": abs, "max": max, "min": min, "cos": math.cos, "sin": math.sin,
        **state,
    })


def next_node(program, **overrides):
    state = dict(cd=0.09, cb=0.0, fresh=0.1, ob=0.0, outward=True,
                 ring=0.5, t=9.9, fallen=False)
    state.update(overrides)
    for branch in program["nodes"]["home"]["until"]:
        if evaluate(branch["if"], **state):
            return branch["go"]
    return "home"


class OpponentRoles(unittest.TestCase):
    def setUp(self):
        self.stock = load_stock()

    def test_center_control_stays_home_when_attack_window_closes(self):
        program = z_b1(self.stock)
        self.assertEqual(next_node(program), "push")
        self.assertEqual(next_node(program, cd=0.10), "home")
        self.assertEqual(next_node(program, t=10.0), "home")
        self.assertEqual(next_node(program, fallen=True), "recover")

    def test_assault_enters_at_distance_and_tracks_the_shrinking_ring(self):
        program = z_b2(self.stock)
        self.assertEqual(next_node(program, cd=0.29), "push")
        self.assertNotEqual(next_node(program, cd=0.30), "push")
        self.assertEqual(next_node(program, cd=0.18, ring=0.29, t=19.9), "push")
        self.assertNotEqual(next_node(program, cd=0.20, ring=0.29, t=19.9), "push")
        self.assertNotEqual(next_node(program, cd=0.09, t=20.0), "push")
        self.assertEqual(next_node(program, fallen=True), "recover")

    def test_orbiter_moves_sideways_and_retreats_from_the_boundary(self):
        program = z_c1(self.stock)
        self.assertEqual(next_node(program), "home")
        home = program["nodes"]["home"]
        state = dict(t=3.0, cd=0.24, ring=0.5, fresh=0.1, ob=0.0, cb=0.0)
        self.assertGreater(evaluate(home["feed"].get("vy", "0"), **state), 0.03)
        state.update(cd=0.43)
        self.assertGreater(evaluate(home["feed"].get("vx", "0"), **state), 0.03)
        self.assertEqual(evaluate(home["feed"].get("vy", "0"), **state), 0)

    def test_grappler_artifact_is_byte_identical(self):
        root = Path(__file__).resolve().parents[1]
        original = (root / "programs/sumo-z-c2.json").read_bytes()
        program = z_c2(self.stock)
        program["meta"] = dict(zip(("title", "idea"), META["z-c2"]))
        self.assertEqual((json.dumps(program, indent=1) + "\n").encode(), original)
        self.assertEqual(hashlib.sha256(original).hexdigest()[:16], "17d9df3af844cb2e")


if __name__ == "__main__":
    unittest.main()
