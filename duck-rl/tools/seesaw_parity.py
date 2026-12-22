#!/usr/bin/env python3
"""Seesaw Race port parity (win "race" + the ninja planks, kit 1.31.2): replay a TS match run (--save-run) through
the Python DuelWorld and require the judge, both programs' node transitions and the plank readings to match.

    python tools/seesaw_parity.py /tmp/seesaw-ts-runs/<run_id> [--seeds 0-3]

Per episode (seed x side, match.episodes[i]):
  1  decision     the TS end (winner, reason, t) == the Python replay's (exact row);
  2  node ticks   both sides' node sequence over the trajectory's per-row node extras (exact tick + node);
  3  events       every node_enter (t, node, via, rule) == the Python programs' events (exact);
  4  saw values   at each TS transition that recorded saw {plank_tilt, plank_dx, ...}: the Python formula over the
                   same frame row (float32) agrees to 1e-3 (the frames' rounding);
  5  falls        the fall counts per side.
The replay feeds the TS trajectory's qpos rows (float32) through the Python judge + Sensors, so the physics never
runs: any mismatch is the port's (judge rules, plank signal choice / formula, program runtime), not chaos.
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

        # 4 the saw values: the plank readings the TS recorded at a transition, recomputed from the same frame row
        for side, ts_events in (("a", e["events"]["a"]), ("b", e["events"]["b"])):
            slot = w.slot_of[0 if side == "a" else 1]
            for x in ts_events:
                saw = x.get("saw") or {}
                if not saw:
                    continue
                t = float(x["t"])
                k = min(int(round(t * 50)), len(rows) - 1)  # the row whose tick the program read
                a = duck_adr[slot]
                x_body = float(rows[k][a])
                i = len(w.planks) - 1
                for j, p in enumerate(w.planks):
                    if p["x"] + p["len"] / 2 > x_body:
                        i = j
                        break
                p = w.planks[i]
                if "plank_tilt" in saw:
                    v = math.degrees(_qpos_of(rows[k], w, i) - p["tilt"])
                    if abs(v - float(saw["plank_tilt"])) > 1e-3:
                        errs.append(f"side {side} t={t} plank_tilt ts={saw['plank_tilt']:.6f} py={v:.6f}")
                if "plank_dx" in saw:
                    v = p["x"] - x_body
                    if abs(v - float(saw["plank_dx"])) > 1e-3:
                        errs.append(f"side {side} t={t} plank_dx ts={saw['plank_dx']:.6f} py={v:.6f}")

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
    print("PARITY PASS: decisions, node ticks, events, saw values and falls all match")
    return 0


def _qpos_of(qrow: np.ndarray, w: DuelWorld, i: int) -> float:
    """Plank i's hinge qpos in a frame row (the world's ducks occupy [0, duck_nq); the planks follow)."""
    p = w.planks[i]
    # the frame row is the TS world's qpos; the plank hinge's qpos address comes from the model
    qa = int(w.m.jnt_qposadr[_joint_id(w, i)])
    return float(qrow[qa])


def _joint_id(w: DuelWorld, i: int) -> int:
    import mujoco
    name = "ninja_plank_hinge" if i == 0 else f"ninja_plank{i}_hinge"
    return mujoco.mj_name2id(w.m, mujoco.mjtObj.mjOBJ_JOINT, name)


if __name__ == "__main__":
    sys.exit(main())
