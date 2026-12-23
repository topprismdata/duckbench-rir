#!/usr/bin/env python3
"""Mama's Brood port parity (win "bread" + rules.bread.brood, kit 1.34.x): replay a TS match run (--save-run) through
the Python DuelWorld and require the judge, both programs' node transitions, the brood readings, the crumbs/crumb_t
counts and the falls to match.

    python tools/mamas_parity.py ~/.duckbench-home/runs/<run_id> [--seeds 0-3] [--mutant nest_r]

Per episode (seed x side, match.episodes[i]):
  1  decision   the TS end (winner, reason, t) == the Python replay's (exact row);
  2  node ticks both sides' node sequences over the trajectory's per-row node extras (exact tick + node);
  3  events     every node_enter (t, node, via, rule) == the Python programs' events (exact);
  4  brood saw  at each TS transition that recorded saw (brood, brood_home, rival_brood, stray_bearing/dist,
                nest_bearing/dist, tail_bearing/dist): the Python signal at the same program tick agrees to 1e-3
                (the TS saw values are rounded to 4 decimals; the frames are float32);
  5  crumbs     the TS episode's crumbs {a, b} and crumb_t {a: [...], b: [...]} == the Python judge's (exact);
  6  falls      the fall counts per side.
--mutant FIELD applies a negative control before the replay (e.g. `nest_r`: scales rules.bread.brood.nest_r by 1.5):
the run must then FAIL on at least one episode — a parity that still passes would be vacuous.
The replay feeds the TS trajectory's qpos rows (float32) through the Python judge + Sensors, so the physics never
runs: any mismatch is the port's (judge rules, brood field, program runtime), not chaos.
Exit 0 = every check green on every episode (and, with --mutant, at least one mismatch).
"""
from __future__ import annotations

import argparse
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import duck_rl  # noqa: E402
from duck_rl.duel import DuelWorld  # noqa: E402
from duck_rl.duel_env import opponent_spec  # noqa: E402
from duck_rl.prng import rng_key  # noqa: E402
from duck_rl.program import Sensors  # noqa: E402

TRAJ_HEADER = 20  # DUCKTRJ2: magic 8, nq u32, frames u32, extra u32
BROOD_SAW = ("brood", "brood_home", "rival_brood", "stray_bearing", "stray_dist", "nest_bearing", "nest_dist",
             "tail_bearing", "tail_dist")
MUTANTS = {"nest_r", "area_r", "min_sep", "wander_v", "join_r", "gap", "break_r", "v_max", "peep_s", "steal_r",
           "steal_cool_s", "to_win"}


def read_traj(p: Path) -> np.ndarray:
    b = p.read_bytes()
    magic = b[:8]
    if magic not in (b"DUCKTRJ1", b"DUCKTRJ2"):
        raise ValueError(f"{p}: {magic!r} is not a trajectory")
    nq, n_frames, extra = struct.unpack_from("<III", b, 8)
    width = nq + extra
    frames = np.frombuffer(b, dtype="<f4", offset=TRAJ_HEADER).reshape(n_frames, width)
    return frames


def parse_seeds(s: str) -> list[int]:
    if "-" in s:
        lo, hi = s.split("-")
        return list(range(int(lo), int(hi) + 1))
    return [int(x) for x in s.split(",")]


def _apply_mutant(w: DuelWorld, field: str) -> None:
    """Negative control: perturb one brood rule before the episodes run (must break parity somewhere)."""
    rules = w.rules
    b = rules["bread"]
    if field == "to_win":
        b["to_win"] = int(b["to_win"]) + 1
    else:
        b["brood"][field] = float(b["brood"][field]) * 1.5


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path, help="a TS duel run dir (--save-run): run.json + episode-N.traj")
    ap.add_argument("--seeds", default=None, help="only these seeds (default: every saved episode)")
    ap.add_argument("--mutant", default=None, choices=sorted(MUTANTS),
                    help="negative control: perturb this brood rule; parity must FAIL")
    args = ap.parse_args()

    run = json.loads((args.run / "run.json").read_text())
    info = duck_rl.load_info(run["challenge"]["id"])
    key = rng_key(info["challenge"])
    version = int(run["challenge"]["version"])
    frames_meta = run["match"]["frames"]
    nq, extra = int(frames_meta["nq"]), int(frames_meta["extra"])
    duck_adr = [int(a) for a in frames_meta["duck_qpos_adr"]]

    w = DuelWorld(challenge=run["challenge"]["id"])
    if not w.is_brood:
        raise SystemExit(f"{run['challenge']['id']}: not a brood challenge (duel.rules.bread.brood missing)")
    # both sides from the run's own files (a: the submission, b: the opponent; a house bot's compiled program is
    # embedded in the run as `program`, since its `file` is the installed baseline)
    for side in (0, 1):
        w.set_side(side, opponent_spec(Path(run["match"]["sides"]["ab"[side]]["file"]), run["challenge"]["id"]))
    node_order = list(run["node_order"])

    # record each slot's program signals at every program tick (DuckProgram.step calls Sensors.compute) so the TS saw
    # values can be compared at the exact tick; the slot is the world duck the sensors belong to
    sig_log: list[dict[int, dict]] = [{}, {}]
    orig_compute = Sensors.compute

    def tagging_compute(self, d, n, n_enter, fallen, done):
        v = orig_compute(self, d, n, n_enter, fallen, done)
        for slot, x in enumerate(w.ducks):
            if x is self.duck:
                sig_log[slot][n] = {k: v[k] for k in BROOD_SAW if k in v}
                break
        return v

    if args.mutant:
        _apply_mutant(w, args.mutant)
    Sensors.compute = tagging_compute

    eps = run["match"]["episodes"]
    if args.seeds:
        want = set(parse_seeds(args.seeds))
        eps = [e for e in eps if int(e["seed"]) in want]
    bad = []
    print(f"{run['challenge']['id']} v{version}: {len(eps)} episodes, nodes {node_order}"
          + (f" [MUTANT {args.mutant}]" if args.mutant else ""))
    for e in eps:
        ordinal, seed, swapped = int(e["ordinal"]), int(e["seed"]), bool(e["swapped"])
        frames = read_traj(args.run / f"episode-{ordinal}.traj")
        assert frames.shape[1] == nq + extra, (frames.shape, nq, extra)
        rows = [r[:nq].astype(np.float64) for r in frames]
        label = f"{key}:{version}:{seed}"
        sig_log[0].clear()
        sig_log[1].clear()
        row = w.replay(rows, label, swapped=swapped)  # replay records always (it needs rec_qpos)
        j = w.judge
        errs: list[str] = []

        # 1 the decision: TS winner a/b and the replay's row.winner are both SIDES (a/0 = the submission)
        ts_winner = None if e["winner"] is None else (0 if e["winner"] == "a" else 1)
        py_winner = None if row.winner is None else int(row.winner)
        if ts_winner != py_winner:
            errs.append(f"winner ts={ts_winner} py={py_winner}")
        if e["end"]["reason"] != row.reason:
            errs.append(f"reason ts={e['end']['reason']!r} py={row.reason!r}")
        ts_t = round(float(e["end"]["t"]), 6)
        py_t = round(float(row.t_end or math.nan), 6)
        if abs(ts_t - py_t) > 1e-6:
            errs.append(f"t ts={ts_t} py={py_t}")
        pts = e["points"]
        if (float(pts["a"]), float(pts["b"])) != (float(row.points[0]), float(row.points[1])):
            errs.append(f"points ts=({pts['a']},{pts['b']}) py=({row.points[0]},{row.points[1]})")

        # 2 the node ticks from the frames' extras: [ring, node_a, skill_a, node_b, skill_b] in slot order; the
        # extras record the node BEFORE the row's program tick (the Python rec_node is post-tick): shift by one
        ex = frames[:, nq:].astype(np.int64)
        for slot in (0, 1):
            ts_nodes = ex[:, 1 + 2 * slot]
            rec = [r[slot] for r in w.rec_node]
            py_nodes = np.array([rec[0], *rec[:-1]], dtype=np.int64)[: len(ts_nodes)]
            if not np.array_equal(ts_nodes[: len(py_nodes)], py_nodes[: len(ts_nodes)]):
                d = np.nonzero(ts_nodes[: len(py_nodes)] != py_nodes[: len(ts_nodes)])[0]
                first = int(d[0]) if len(d) else -1
                errs.append(f"slot {slot} node ticks differ (first row {first}: ts {ts_nodes[first]} "
                            f"py {py_nodes[first]})")

        # 3 the events: node_enter (t, node, via, rule) per TS side (a/b -> side 0/1 -> its slot this episode)
        for side, ts_events in (("a", e["events"]["a"]), ("b", e["events"]["b"])):
            slot = w.slot_of[0 if side == "a" else 1]
            py_ev = [(round(t, 6), n, via, rule) for (t, k, n, via, rule) in w.programs[slot].events
                     if k == "node_enter"]
            ts_ev = [(round(float(x["t"]), 6), x["node"], x.get("via"), x.get("rule"))
                     for x in ts_events if x["type"] == "node_enter"]
            ts_ev = [(t, n, v, int(r) if r is not None else None) for (t, n, v, r) in ts_ev]
            py_ev = [(t, n, v, int(r) if r is not None and not isinstance(r, str) else r) for (t, n, v, r) in py_ev]
            if py_ev != ts_ev:
                errs.append(f"side {side} node_enter events differ: ts={ts_ev} py={py_ev}")

        # 4 the brood saw values: the TS recorded the signal values at each transition (rounded to 4 decimals); the
        # Python Sensors computed the same signal at the same program tick (t * 10 -> tick n)
        for side, ts_events in (("a", e["events"]["a"]), ("b", e["events"]["b"])):
            slot = w.slot_of[0 if side == "a" else 1]
            for x in ts_events:
                saw = x.get("saw") or {}
                if not any(kk in BROOD_SAW for kk in saw):
                    continue
                t = float(x["t"])
                n = int(round(t * 10))
                py = sig_log[slot].get(n)
                if py is None:
                    # the transition tick had no program tick recorded (e.g. the replay stopped earlier)
                    if not (j.decided and t > (row.t_end or 0.0) + 1e-9):
                        errs.append(f"side {side} t={t}: no Python signal record at tick {n}")
                    continue
                for kk, val in saw.items():
                    if kk not in BROOD_SAW or val is None:
                        continue
                    v = py.get(kk)
                    if v is None:
                        errs.append(f"side {side} t={t} {kk}: Python has no signal")
                        continue
                    if abs(float(v) - float(val)) > 1e-3:
                        errs.append(f"side {side} t={t} {kk} ts={val:.6f} py={float(v):.6f}")

        # 5 the crumbs and crumb_t per side (match.ts sideResult crumbs / crumb_t)
        for side in ("a", "b"):
            if side not in e.get("crumbs", {}):
                continue
            ts_c = e["crumbs"][side]
            ts_t = e.get("crumb_t", {}).get(side, [])
            sl = w.slot_of[0 if side == "a" else 1]
            py_c = int(w.crumbs.counts[sl])
            py_t = [round(float(v), 6) for v in j.crumb_t[sl]]
            if int(ts_c) != py_c:
                errs.append(f"side {side} crumbs ts={ts_c} py={py_c}")
            if [round(float(v), 6) for v in ts_t] != py_t:
                errs.append(f"side {side} crumb_t ts={ts_t} py={py_t}")

        # 6 the falls per side
        for side, n_fall in (("a", e.get("fell_count", {}).get("a")), ("b", e.get("fell_count", {}).get("b"))):
            if n_fall is None:
                continue
            slot = w.slot_of[0 if side == "a" else 1]
            py_falls = sum(1 for (t, k, *_) in w.programs[slot].events if k == "fall")
            if int(n_fall) != py_falls:
                errs.append(f"side {side} falls ts={n_fall} py={py_falls}")

        status = "OK" if not errs else "FAIL"
        print(f"  seed {seed} swapped={int(swapped)}: {status}"
              + ("" if not errs else "\n    - " + "\n    - ".join(errs[:12])))
        bad.extend(errs)
    Sensors.compute = orig_compute
    if args.mutant:
        if bad:
            print(f"MUTANT CAUGHT: {len(bad)} mismatches under --mutant {args.mutant} (parity is non-vacuous)")
            return 0
        print(f"MUTANT MISSED: --mutant {args.mutant} still passed — the parity check is vacuous for it")
        return 1
    if bad:
        print(f"PARITY FAIL: {len(bad)} mismatches")
        return 1
    print("PARITY PASS: decisions, node ticks, events, brood saw, crumbs and falls all match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
