#!/usr/bin/env python3
"""G0 zero-training clone-equivalence: one-command evidence runner (spec §6).

Builds three recordings (baseline single-node, C-strict clone, C-stock clone),
runs A1-A7 + Tier B, and writes the artifacts atomically. Zero training, zero
submission. Exit 0 = PASS, 2 = BLOCKED, 3 = operational error.

Usage:
  duck-rl/.venv/bin/python tools/g0_run.py --manifest home/evals/g0-clone-equivalence-2026-12-11/manifest.json
  # fast smoke:
  ... --seeds 8 --max-ticks 20 --out-dir /tmp/g0-smoke
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))

import g0_assert  # noqa: E402
import g0_record  # noqa: E402

CONFIG = ROOT / "configs/sprint/g0_replay.py"
SINGLE_NODE_PROGRAM = ROOT / "programs/sprint-fast.json"   # the config's single-node baseline program


def parse_seeds(text: str) -> list[int]:
    """Parse '8-10,12' -> [8,9,10,12]; the only seed parser this module uses."""
    out: list[int] = []
    for part in text.split(","):
        part = part.strip()
        if "-" in part:
            lo, hi = part.split("-", 1)
            out.extend(range(int(lo), int(hi) + 1))
        elif part:
            out.append(int(part))
    return out


def _atomic_write(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=1, ensure_ascii=False) if not isinstance(payload, str) else payload)
    os.replace(tmp, path)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out-dir", default=None,
                    help="artifact directory (default: the manifest's directory)")
    ap.add_argument("--seeds", default=None, help="override seed range (e.g. 8-39 or 8 for smoke)")
    ap.add_argument("--max-ticks", type=int, default=None, help="cap ticks per seed (smoke only)")
    ap.add_argument("--force", action="store_true", help="overwrite an existing evidence directory")
    ap.add_argument("--skip-ts", action="store_true", help="reserved; TS cross-check is Tier B only")
    a = ap.parse_args()

    manifest_path = Path(a.manifest)
    if not manifest_path.exists():
        print(f"OPERATIONAL ERROR: missing manifest {manifest_path}", file=sys.stderr)
        return 3
    manifest = json.loads(manifest_path.read_text())
    out_dir = Path(a.out_dir) if a.out_dir else manifest_path.parent
    if out_dir.exists() and any(out_dir.glob("*_steps.json")) and not a.force:
        print(f"OPERATIONAL ERROR: {out_dir} already holds evidence; pass --force to overwrite",
              file=sys.stderr)
        return 3

    seeds = list(range(8, 40))
    if a.seeds:
        seeds = parse_seeds(a.seeds)
    declared = manifest.get("seed_set")
    if declared is not None and seeds != list(declared) and a.seeds is None:
        print(f"OPERATIONAL ERROR: manifest seed_set {declared} != default; pass --seeds explicitly",
              file=sys.stderr)
        return 3

    baseline_dir = ROOT / manifest["baseline"]["submission"]
    c_strict = ROOT / manifest["programs"]["c_strict"]["path"]
    c_stock = ROOT / manifest["programs"]["c_stock"]["path"]

    def record(entry, program):
        out = out_dir / f"{entry}_steps.json"
        rec = g0_record.record_replay(entry=entry, submission=str(baseline_dir), config=str(CONFIG),
                                      program=str(program), seeds=seeds, out=out,
                                      max_ticks=a.max_ticks)
        return {"records": {str(k): v for k, v in rec.items()}}

    try:
        print("[g0] recording baseline (single node)...", flush=True)
        base = record("baseline", SINGLE_NODE_PROGRAM)
        print("[g0] recording C-strict (same policy on every node)...", flush=True)
        strict = record("c_strict", c_strict)
        print("[g0] recording C-stock (stock launch)...", flush=True)
        stock = record("c_stock", c_stock)
    except g0_record.ProgramRuntimeUnavailable as e:
        verdict = {"status": "NOT_EVALUABLE", "verdict": "NOT_EVALUABLE",
                   "reason": "the challenge's info has no runtime block; the training env "
                             "cannot run the duckscript (sprint 2026-12-11)",
                   "detail": str(e), "seeds": seeds}
        _atomic_write(out_dir / "g0_verdict.json", verdict)
        print(json.dumps({"verdict": "NOT_EVALUABLE", "reason": verdict["reason"]}, ensure_ascii=False))
        return 3

    # stock's shared segment begins after the 0.3 s launch window at 50 Hz = tick 15
    shared_from = 15
    result = g0_assert.assert_all(base, strict, stock, manifest, shared_from_tick={"stock": shared_from})

    _atomic_write(out_dir / "g0_assertions.json", result["assertions"])
    _atomic_write(out_dir / "g0_diagnostics.json", result["diagnostics"])
    verdict = {
        "strict_pass": result["strict_pass"],
        "verdict": result["verdict"],
        "stock_summary": result["diagnostics"].get("stock_action_diffs"),
        "failed": [k for k, v in result["assertions"].items() if not v["pass"]],
        "seeds": seeds, "max_ticks": a.max_ticks,
    }
    _atomic_write(out_dir / "g0_verdict.json", verdict)
    print(json.dumps({"verdict": verdict["verdict"], "failed": verdict["failed"],
                      "stock_action_diffs": verdict["stock_summary"]}, ensure_ascii=False))
    return 0 if verdict["strict_pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
