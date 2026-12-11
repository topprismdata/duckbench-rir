#!/usr/bin/env python3
"""G0 zero-training clone-equivalence: per-tick action + node-event recorder.

Spec: docs/specs/2026-12-11-g0-clone-equivalence-gate-design.md (§4 A5/A6, §6).

Why this exists: m0_replay.py records per-step telemetry (t, x, up32, metric, ...)
but NOT the 14-vector action sent to the env, and NOT which program node was
active at each tick. A5 (per-tick action equality) and A6 (switch-boundary
equality) need exactly those two things, so this module reuses m0_replay's
environment construction and replay loop and adds one read-only hook.

The hook is m0_replay.replay_one's existing `action_filter(tick, raw_action)`
plus a node tracker read from the env's program state after each step. The
filter returns the action unchanged (identity), so replay behaviour is identical;
only the recording is new.

Contract:
  record_replay(entry, submission, config, program, seeds, out, max_ticks=None) -> dict
    {seed: {"actions": [[14 floats]...], "ticks": [int...],
            "node_events": [{"node": str, "tick": int}...],
            "finish_t": float, "done_events": [{"kind": str, "tick": int}...],
            "traj_sha256": str}}
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def action_sha256(actions: list[list[float]]) -> str:
    """Canonical hash: fixed 6-decimal float repr, -0.0 normalised, order preserved."""
    rows = []
    for row in actions:
        vals = []
        for v in row:
            f = float(v)
            if f == 0.0:
                f = 0.0  # normalise -0.0
            vals.append(f"{f:.6f}")
        rows.append(vals)
    blob = json.dumps(rows, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(blob.encode()).hexdigest()


def validate_actions(actions: list[list[float]]) -> None:
    if not actions:
        raise ValueError("empty action list")
    for i, row in enumerate(actions):
        if len(row) != 14:
            raise ValueError(f"action row {i} has {len(row)} dims, expected 14")


def validate_node_events(events: list[dict]) -> None:
    known = {"launch", "drive", "finish", "recover", "run"}
    last_tick = -1
    for e in events:
        if e.get("node") not in known:
            raise ValueError(f"unknown node in node_events: {e.get('node')!r}")
        if not isinstance(e.get("tick"), int):
            raise ValueError(f"node event tick must be int: {e!r}")
        if e["tick"] < last_tick:
            raise ValueError(f"node events not monotonic: {events}")
        last_tick = e["tick"]


def _node_of(env) -> str | None:
    """Best-effort current program node; None outside program mode."""
    prog = getattr(env, "program", None)
    if prog is None:
        return None
    node = getattr(prog, "node", None)
    if node is None:
        node = getattr(prog, "current_node", None)
    if node is None:
        st = getattr(prog, "state", None)
        node = getattr(st, "node", None) if st is not None else None
    return node if isinstance(node, str) else None


class ProgramRuntimeUnavailable(RuntimeError):
    """The challenge's info has no `runtime` block, so the kit cannot run the
    duckscript in the training env (sprint 2026-12-11: only `program_runtime`).
    G0 is NOT_EVALUABLE on such a challenge; never fall back to a single-node run."""


def record_replay(entry: str, submission: str, config: str, program: str | None,
                  seeds: list[int], out: Path, max_ticks: int | None = None) -> dict:
    """Replay each seed and record actions/ticks/node events/finish/done/hash."""
    sys.path.insert(0, str(HERE))
    sys.path.insert(0, str(ROOT))
    import numpy as np  # noqa: E402
    import train  # noqa: E402
    from duck_rl.duel import load_runner  # noqa: E402
    from duck_rl.env import make_env  # noqa: E402
    import m0_replay  # noqa: E402

    cfg_path = Path(config).resolve()
    cfg_mod = train.load_config(cfg_path)
    if callable(getattr(cfg_mod, "after_set", None)):
        cfg_mod.after_set()
    if program:
        cfg_mod.PROGRAM = str(Path(program).resolve())
    challenge = train.config_challenge(cfg_mod, cfg_path)
    # kit 1.19.0: a program whose nodes carry trained moves cannot be compiled as-is;
    # node_moves() binds them (runner/card loader) and rewrites cfg_mod.PROGRAM to the
    # plain duckscript. Reuse it exactly as train.py does, so the env is the same one
    # the in-loop TS eval builds.
    workdir = ROOT / "home" / "m0_replay"
    fixed = train.node_moves(cfg_mod, challenge, workdir)
    cfg_mod._FIXED_MOVES = fixed
    prog_path = train.resolve(cfg_mod.PROGRAM)
    # TRAINED_NODE must name a node the program actually has (baseline=sprint-fast has
    # `run`; C-strict/C-stock have drive/finish). Pick the first walk node otherwise.
    try:
        prog_json = json.loads(Path(prog_path).read_text())
        pnodes = prog_json.get("nodes") or {}
        if cfg_mod.TRAINED_NODE not in pnodes:
            walk = [n for n, nd in pnodes.items() if isinstance(nd, dict) and nd.get("skill") == "walk"]
            if walk:
                cfg_mod.TRAINED_NODE = walk[0]
    except Exception:
        pass
    compiled = train.compile_program(challenge, prog_path,
                                     workdir / f"compiled-{Path(prog_path).stem}.json")
    try:
        env_cfg = train.env_config(cfg_mod, challenge, compiled)
        runner = load_runner((Path(submission) / "policy.mlp.json").resolve())
        probe = make_env(env_cfg, 0)
    except ValueError as e:
        if "has no runtime block" in str(e):
            raise ProgramRuntimeUnavailable(str(e)) from e
        raise
    cols = m0_replay.columns(probe.info)
    fell_i = __import__("lab.duck", fromlist=["LAYOUT"]).LAYOUT["fell"][0]
    del probe

    result: dict = {}
    for seed in seeds:
        actions: list[list[float]] = []
        ticks: list[int] = []
        node_events: list[dict] = []
        done_events: list[dict] = []
        state = {"prev_node": None}

        def action_filter(tick, raw_action):
            if max_ticks is not None and tick >= max_ticks:
                return raw_action
            actions.append([float(x) for x in np.asarray(raw_action).reshape(-1)])
            ticks.append(int(tick))
            return raw_action

        env = make_env(env_cfg, seed)
        obs, _ = env.reset()
        act = np.zeros(14, np.float32)
        k = 0
        finish_t = float("nan")
        while True:
            node = _node_of(getattr(env, "world", env))
            if node is not None and node != state["prev_node"]:
                node_events.append({"node": node, "tick": k})
                state["prev_node"] = node
            runner.run(obs, act)
            if max_ticks is not None and k >= max_ticks:
                break
            stepped = action_filter(k, act)
            obs, _, st, term, trunc = env.step(stepped.copy())
            if "finish_t" in cols:
                finish_t = float(st[cols["finish_t"]])
            if float(st[fell_i]) > 0:
                done_events.append({"kind": "fall", "tick": k})
            k += 1
            if term or trunc:
                done_events.append({"kind": "end", "tick": k})
                break
        if math.isnan(finish_t):  # no finish column or unfinished -> DNF
            finish_t = 30.0
        validate_actions(actions)
        if node_events:
            validate_node_events(node_events)
        result[int(seed)] = {
            "actions": actions, "ticks": ticks, "node_events": node_events,
            "finish_t": finish_t, "done_events": done_events,
            "traj_sha256": action_sha256(actions),
        }
        del env

    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = {"entry": entry, "config": str(cfg_path), "program": str(prog_path),
               "seeds": seeds, "max_ticks": max_ticks, "records": result}
    out.write_text(json.dumps(payload, indent=1))
    return result
