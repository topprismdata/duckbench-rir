#!/usr/bin/env python3
"""Egg Run port parity (win "race" + the dish egg, kit 1.33.x): replay a TS match run (--save-run) through the
Python DuelWorld and require the judge, both programs' node transitions and the egg readings to match.

    python tools/egg_parity.py /tmp/egg-ts-runs/<run_id> [--seeds 0-3]

Per episode (seed x side, match.episodes[i]):
  1  decision     the TS end (winner, reason, t) == the Python replay's (exact row);
  2  node ticks   both sides' node sequence over the trajectory's per-row node extras (exact tick + node);
  3  events       every node_enter (t, node, via, rule) == the Python programs' events (exact);
  4  egg sense    at each TS transition that recorded saw {egg_dx, egg_dy, egg_off}: the Python formula over the
                   same frame row (float32) agrees to 1e-3 — the spill frame's values for the side whose egg
                   cracked (the sense freezes there, match.ts eggField);
  5  falls        the fall counts per side.
The replay feeds the TS trajectory's qpos rows (float32) through the Python judge + Sensors, so the physics never
runs: any mismatch is the port's (judge rules, the egg offset formula / latch, program runtime), not chaos.
Exit 0 = every check green on every episode.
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

TRAJ_HEADER = 20  # DUCKTRJ2: magic 8, nq u32, frames u32, extra u32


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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run", type=Path, help="a TS duel run dir (--save-run): run.json + episode-N.traj")
    ap.add_argument("--seeds", default=None, help="only these seeds (default: every saved episode)")
    args = ap.parse_args()

    run = json.loads((args.run / "run.json").read_text())
    info = duck_rl.load_info(run["challenge"]["id"])
    key = rng_key(info["challenge"])
    version = int(run["challenge"]["version"])
    frames_meta = run["match"]["frames"]
    nq, extra = int(frames_meta["nq"]), int(frames_meta["extra"])
    duck_adr = [int(a) for a in frames_meta["duck_qpos_adr"]]

    w = DuelWorld(challenge=run["challenge"]["id"])
    # both sides from the run's own files (a: the submission, b: the opponent; their moves resolve beside them)
    for side in (0, 1):
        w.set_side(side, opponent_spec(Path(run["match"]["sides"]["ab"[side]]["file"]), run["challenge"]["id"]))
    node_order = list(run["node_order"])

    eps = run["match"]["episodes"]
    if args.seeds:
        want = set(parse_seeds(args.seeds))
        eps = [e for e in eps if int(e["seed"]) in want]
    bad = []
    print(f"{run['challenge']['id']} v{version}: {len(eps)} episodes, nodes {node_order}")
    for e in eps:
        ordinal, seed, swapped = int(e["ordinal"]), int(e["seed"]), bool(e["swapped"])
        frames = read_traj(args.run / f"episode-{ordinal}.traj")
        assert frames.shape[1] == nq + extra, (frames.shape, nq, extra)
        rows = [r[:nq].astype(np.float64) for r in frames]
        label = f"{key}:{version}:{seed}"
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

        # 4 the egg sense: the readings the TS recorded at a transition, recomputed from the same frame row; for the
        # side whose egg cracked the sense froze at the spill frame (the round's decision row), so compare against that
        spill_row: dict[int, int | None] = {0: None, 1: None}
        if e["end"]["reason"] == "cracked" and e["winner"] in ("a", "b"):
            loser_side = 1 if e["winner"] == "a" else 0
            spill_row[w.slot_of[loser_side]] = min(int(round(float(e["end"]["t"]) * 50)), len(rows) - 1)
        dish_r, ddx, ddy, _dz, _oa = j.egg
        for side, ts_events in (("a", e["events"]["a"]), ("b", e["events"]["b"])):
            slot = w.slot_of[0 if side == "a" else 1]
            for x in ts_events:
                saw = x.get("saw") or {}
                if not any(kk in saw for kk in ("egg_dx", "egg_dy", "egg_off")):
                    continue
                t = float(x["t"])
                k = min(int(round(t * 50)), len(rows) - 1)  # the row whose tick the program read
                src = k
                if spill_row[slot] is not None and k >= spill_row[slot]:
                    src = spill_row[slot]  # the sense froze at the spill frame
                lx, ly, off, _h = j._egg_offset(rows[src], slot, dish_r, ddx, ddy)
                for kk, v in (("egg_dx", lx), ("egg_dy", ly), ("egg_off", off)):
                    if kk in saw and abs(v - float(saw[kk])) > 1e-3:
                        errs.append(f"side {side} t={t} {kk} ts={saw[kk]:.6f} py={v:.6f}")

        # 5 the falls per side
        for side, n_fall in (("a", e.get("fell_count", {}).get("a")), ("b", e.get("fell_count", {}).get("b"))):
            if n_fall is None:
                continue
            slot = w.slot_of[0 if side == "a" else 1]
            py_falls = sum(1 for (t, k, *_) in w.programs[slot].events if k == "fall")
            if int(n_fall) != py_falls:
                errs.append(f"side {side} falls ts={n_fall} py={py_falls}")

        status = "OK" if not errs else "FAIL"
        print(f"  seed {seed} swapped={int(swapped)}: {status}"
              + ("" if not errs else "\n    - " + "\n    - ".join(errs)))
        bad.extend(errs)
    if bad:
        print(f"PARITY FAIL: {len(bad)} mismatches")
        return 1
    print("PARITY PASS: decisions, node ticks, events, egg sense and falls all match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
