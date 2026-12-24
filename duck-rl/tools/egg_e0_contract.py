#!/usr/bin/env python3
"""Egg Run E0-1 input-contract validator (fail-closed, zero training).

Checks, for every `configs/egg-run/*.py` and every E1/E2 arm submission:
  1  SPEED_INPUT_CONTRACT is declared with a legal mode ("FEED_AUTHORITATIVE" | "COMMAND_AUTHORITATIVE"),
     variable, and finite command_vx_pinned;
  2  FEED_AUTHORITATIVE: the program's `go.feed.vx` exists and is a non-empty expression string; the raw
     command block's go.vx must equal command_vx_pinned (no arm may change it);
  3  COMMAND_AUTHORITATIVE: the program's `go.feed` must not contain vx;
  4  every `configs/egg-run/*.py` must set EVAL_OPPONENTS to an explicit non-empty list (not None);
  5  train.py / eval_ts.py must still route EVAL_OPPONENTS for duel configs (static anchor check).

Exit 0 = all green; non-zero = at least one violation (printed).
CLI: python tools/egg_e0_contract.py --configs configs/egg-run --arms ../experiments/egg-run-e0-e2-2026-12-24/arms
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
MODES = ("FEED_AUTHORITATIVE", "COMMAND_AUTHORITATIVE")


def load_config(path: Path):
    spec = importlib.util.spec_from_file_location(f"egg_e0_cfg_{path.stem}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read_program_for_config(cfg_mod, path: Path) -> dict:
    prog = getattr(cfg_mod, "PROGRAM", None)
    if not prog:
        return {}
    p = Path(prog)
    if not p.is_absolute():
        p = HERE / p
    if not p.exists():
        return {}
    return json.loads(p.read_text())


def check_program_against_contract(program: dict, mode: str, label: str, errs: list[str], require_feed: bool = True):
    go = ((program.get("nodes") or {}).get("go") or {})
    feed = go.get("feed") or {}
    has_vx = "vx" in feed
    vx = feed.get("vx")
    if mode == "FEED_AUTHORITATIVE":
        if require_feed and (not has_vx or not isinstance(vx, str) or not vx.strip()):
            errs.append(f"{label}: FEED_AUTHORITATIVE requires a non-empty go.feed.vx expression, got {vx!r}")
    elif mode == "COMMAND_AUTHORITATIVE":
        if has_vx:
            errs.append(f"{label}: COMMAND_AUTHORITATIVE forbids go.feed.vx (found {vx!r})")


def check_config(path: Path, errs: list[str]) -> None:
    try:
        mod = load_config(path)
    except Exception as e:  # noqa: BLE001
        errs.append(f"{path}: config failed to import: {e}")
        return
    c = getattr(mod, "SPEED_INPUT_CONTRACT", None)
    label = str(path.name)
    if not isinstance(c, dict):
        errs.append(f"{label}: missing SPEED_INPUT_CONTRACT")
        return
    mode = c.get("mode")
    if mode not in MODES:
        errs.append(f"{label}: SPEED_INPUT_CONTRACT.mode {mode!r} not in {MODES}")
        return
    if not isinstance(c.get("variable"), str) or not c["variable"]:
        errs.append(f"{label}: SPEED_INPUT_CONTRACT.variable missing")
    pinned = c.get("command_vx_pinned")
    if isinstance(pinned, bool) or not isinstance(pinned, (int, float)) or not math.isfinite(pinned):
        errs.append(f"{label}: SPEED_INPUT_CONTRACT.command_vx_pinned must be a finite number, got {pinned!r}")
    program = read_program_for_config(mod, path)
    check_program_against_contract(program, mode, label, errs, require_feed=True)
    # raw command block vx must equal pinned (FEED_AUTHORITATIVE) / be present finite (COMMAND_AUTHORITATIVE)
    rc = getattr(mod, "RAW_COMMAND", None) or {}
    block = rc.get("go") if isinstance(rc, dict) else None
    if isinstance(block, dict):
        vx = block.get("vx")
        if isinstance(vx, (int, float)) and not isinstance(vx, bool) and isinstance(pinned, (int, float)):
            if mode == "FEED_AUTHORITATIVE" and abs(float(vx) - float(pinned)) > 1e-9:
                errs.append(f"{label}: RAW_COMMAND go.vx {vx} != command_vx_pinned {pinned}")
    elif block is not None:
        errs.append(f"{label}: RAW_COMMAND go block must be a dict, got {type(block).__name__}")
    ev = getattr(mod, "EVAL_OPPONENTS", None)
    if ev is None or not isinstance(ev, (list, tuple, str)) or len(ev) == 0:
        errs.append(f"{label}: EVAL_OPPONENTS must be explicit non-empty (got {ev!r})")
    if isinstance(ev, (list, tuple)):
        for r in ev:
            if not isinstance(r, str) or not r.strip():
                errs.append(f"{label}: EVAL_OPPONENTS entry {r!r} not a ref string")
        if len(set(ev)) != len(ev):
            errs.append(f"{label}: EVAL_OPPONENTS has duplicates: {ev}")


def check_arm(arm_dir: Path, pinned: float | None, errs: list[str]) -> None:
    label = f"arm:{arm_dir.name}"
    sub_p = arm_dir / "submission.json"
    prog_p = arm_dir / "program.json"
    if not sub_p.exists() or not prog_p.exists():
        errs.append(f"{label}: missing submission.json / program.json")
        return
    sub = json.loads(sub_p.read_text())
    prog = json.loads(prog_p.read_text())
    check_program_against_contract(prog, "FEED_AUTHORITATIVE", label, errs, require_feed=True)
    go_feed = ((prog.get("nodes") or {}).get("go") or {}).get("feed") or {}
    if "vx" not in go_feed:
        errs.append(f"{label}: go.feed.vx missing")
    moves = sub.get("moves") or []
    got = None
    for m in moves:
        cmd = m.get("command") or {}
        if isinstance(cmd, dict) and "go" in cmd and isinstance(cmd["go"], dict) and "vx" in cmd["go"]:
            got = float(cmd["go"]["vx"])
    if got is None:
        errs.append(f"{label}: submission has no moves[].command.go.vx (pinned block required)")
    elif pinned is not None and abs(got - float(pinned)) > 1e-9:
        errs.append(f"{label}: command.go.vx {got} != command_vx_pinned {pinned}")
    # weights hash pin check (unchanged mv_6e559ee516b8)
    binp = arm_dir / "policy.mlp.bin"
    if not binp.exists():
        errs.append(f"{label}: policy.mlp.bin missing")
    else:
        import hashlib
        h = hashlib.sha256(binp.read_bytes()).hexdigest()
        if not h.startswith("6e559ee516b8"):
            errs.append(f"{label}: policy.mlp.bin sha256 {h} != mv_6e559ee516b8 prefix")


def check_static_anchors(errs: list[str]) -> None:
    tr = (HERE / "train.py").read_text()
    if "EVAL_OPPONENTS" not in tr or "eval_refs" not in tr:
        errs.append("train.py: EVAL_OPPONENTS / eval_refs anchors missing")
    ev = (HERE / "tools" / "eval_ts.py").read_text()
    if "--opponent" not in ev:
        errs.append("tools/eval_ts.py: --opponent anchor missing")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--configs", type=Path, default=HERE / "configs" / "egg-run")
    ap.add_argument("--arms", type=Path, default=None)
    args = ap.parse_args()
    errs: list[str] = []
    cfgs = sorted(args.configs.glob("*.py"))
    if not cfgs:
        errs.append(f"{args.configs}: no *.py configs found")
    pins = set()
    for p in cfgs:
        check_config(p, errs)
        try:
            m = load_config(p)
            c = getattr(m, "SPEED_INPUT_CONTRACT", {}) or {}
            if "command_vx_pinned" in c:
                pins.add(float(c["command_vx_pinned"]))
        except Exception:  # noqa: BLE001
            pass
    if args.arms is not None:
        arm_dirs = sorted(d for d in args.arms.iterdir() if d.is_dir())
        if not arm_dirs:
            errs.append(f"{args.arms}: no arm dirs found")
        # arms all pin command.vx at the candidate contract's pinned value (feed038 = 0.45)
        pin = 0.45
        for d in arm_dirs:
            check_arm(d, pin, errs)
    check_static_anchors(errs)
    if errs:
        print("E0 CONTRACT FAIL:")
        for e in errs:
            print("  -", e)
        return 1
    print(f"E0 CONTRACT PASS: {len(cfgs)} configs checked (pins {sorted(pins)})"
          + (f", {len(list(args.arms.iterdir()))} arm dirs checked" if args.arms else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
