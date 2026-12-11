#!/usr/bin/env python3
"""Sprint experiment ledger: hypothesis-driven, two-layer verdict (GPT method consult 2026-12-11).

The research unit is the HYPOTHESIS, not the run. A run without
`hypothesis_id` / `control_id` / `falsification_rule` is a training event, not an
experiment.

Two-layer verdict (GPT 5.2): a mechanism happened or not x the score improved or
not; "mechanism did not happen" must NEVER be reported as refuting the mechanism.

Usage:
  python tools/sprint_ledger.py add-experiment --json experiment.json
  python tools/sprint_ledger.py verdict --id r52_launch_full --mechanism yes --score no \
      --delta 0.10 --ci -0.02 0.22 --mde 0.0129 --note "..."
  python tools/sprint_ledger.py list
  python tools/sprint_ledger.py show --id r52_launch_full

The ledger is a single JSONL file, append-only, one record per experiment.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "home" / "experiments" / "sprint_ledger.jsonl"

# GPT method consult: 16 eval seeds, alpha 0.05, power 0.80 => MDE 0.0129 s
MDE_16SEEDS = 0.0129


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _load() -> list[dict]:
    if not LEDGER.exists():
        return []
    return [json.loads(l) for l in LEDGER.read_text().splitlines() if l.strip()]


def _append(rec: dict) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


REQUIRED = ("id", "hypothesis_id", "control_id", "falsification_rule",
            "mechanism", "expected_direction", "config_diff")


def cmd_add(args) -> int:
    rec = json.loads(Path(args.json).read_text())
    missing = [k for k in REQUIRED if not rec.get(k)]
    if missing:
        print(f"REFUSED: a run without {missing} is not an experiment", file=sys.stderr)
        return 2
    rec.setdefault("recorded_at", _now())
    rec.setdefault("layer", "identity")
    _append(rec)
    print(f"recorded experiment {rec['id']}")
    return 0


def cmd_verdict(args) -> int:
    recs = _load()
    idx = next((i for i, r in enumerate(recs) if r.get("id") == args.id and r.get("layer") == "identity"), None)
    if idx is None:
        print(f"no experiment {args.id}", file=sys.stderr)
        return 2
    base = recs[idx]
    mde = args.mde or MDE_16SEEDS
    delta = args.delta
    improved = args.score
    # two-layer table (GPT 5.2)
    if args.mechanism == "unjudgeable" or improved == "unjudgeable":
        knowledge = "MEASUREMENT_GAP"
    elif args.mechanism == "no" and improved == "no":
        knowledge = "INTERVENTION_NOT_IMPLEMENTED (does NOT refute the mechanism)"
    elif args.mechanism == "no" and improved == "yes":
        knowledge = "UNEXPECTED_PATH (original attribution wrong)"
    elif args.mechanism == "yes" and improved == "no":
        knowledge = "MECHANISM_NOT_THE_BOTTLENECK (or benefit cancelled by cost)"
    else:
        knowledge = "SUPPORTS_HYPOTHESIS"
    detectable = abs(delta) >= mde if delta is not None else None
    out = {
        "id": args.id, "layer": "verdict", "recorded_at": _now(),
        "hypothesis_id": base.get("hypothesis_id"), "control_id": base.get("control_id"),
        "mechanism_observed": args.mechanism, "score_improved": improved,
        "delta_s": delta, "ci95": args.ci, "mde_s": mde,
        "effect_detectable_at_mde": detectable,
        "delta_over_mde": (abs(delta) / mde) if delta is not None else None,
        "knowledge_gained": knowledge, "falsification_rule": base.get("falsification_rule"),
        "note": args.note,
    }
    _append(out)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    if detectable is False:
        print(f"\nNOTE: |delta| {abs(delta):.4f} < MDE {mde:.4f} -> "
              f"this experiment could not have detected a real effect of this size "
              f"(GPT: report INSUFFICIENT_EVIDENCE, not 'no improvement').", file=sys.stderr)
    return 0


def cmd_list(args) -> int:
    recs = _load()
    exps = {r["id"]: r for r in recs if r.get("layer") == "identity"}
    verds = {r["id"]: r for r in recs if r.get("layer") == "verdict"}
    print(f"{'id':<22}{'hypothesis':<24}{'mech':<6}{'score':<8}{'delta':>9}{'Δ/MDE':>8}  knowledge")
    for eid, e in exps.items():
        v = verds.get(eid, {})
        d = v.get("delta_s")
        print(f"{eid:<22}{str(e.get('hypothesis_id')):<24}{str(v.get('mechanism_observed','-')):<6}"
              f"{str(v.get('score_improved','-')):<8}{(f'{d:+.4f}' if d is not None else '-'):>9}"
              f"{(f'{v.get(chr(100)+chr(101)+chr(108)+chr(116)+chr(97)+chr(95)+chr(111)+chr(118)+chr(101)+chr(114)+chr(95)+chr(109)+chr(100)+chr(101)):.2f}' if v.get('delta_over_mde') is not None else '-'):>8}"
              f"  {v.get('knowledge_gained','(no verdict yet)')}")
    return 0


def cmd_show(args) -> int:
    recs = [r for r in _load() if r.get("id") == args.id]
    if not recs:
        print(f"no records for {args.id}", file=sys.stderr)
        return 2
    for r in recs:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("add-experiment", help="record an experiment identity (refuses without hypothesis/control/falsification)")
    a.add_argument("--json", required=True)
    a.set_defaults(fn=cmd_add)

    v = sub.add_parser("verdict", help="record the two-layer verdict")
    v.add_argument("--id", required=True)
    v.add_argument("--mechanism", required=True, choices=["yes", "no", "unjudgeable"])
    v.add_argument("--score", required=True, choices=["yes", "no", "unjudgeable"])
    v.add_argument("--delta", type=float, help="candidate minus control, seconds (negative = faster)")
    v.add_argument("--ci", type=float, nargs=2, help="95%% CI low high")
    v.add_argument("--mde", type=float, help=f"minimum detectable effect (default {MDE_16SEEDS})")
    v.add_argument("--note", default="")
    v.set_defaults(fn=cmd_verdict)

    l = sub.add_parser("list")
    l.set_defaults(fn=cmd_list)

    s = sub.add_parser("show")
    s.add_argument("--id", required=True)
    s.set_defaults(fn=cmd_show)

    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
