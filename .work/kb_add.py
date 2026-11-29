#!/usr/bin/env python3
"""Append records to the DuckBench knowledge base, then validate and show the evidence chain.

The KB's own discipline (kb/README.md):
  1. facts live in the JSONL, not only in the markdown;
  2. every round: EXP -> RUN/EV/RES -> CLM (or CEX) -> relations, and validate.py must exit 0;
  3. a conclusion that gets overturned is NOT deleted -- add a CEX/REFUTES and a SUPERSEDES edge;
  4. before submitting a champion, `query.py support <CLM>` must list the path to ATT/LB/EV.

So this writes the structured layer (artifacts, evaluations, results, attempts, leaderboard
snapshots, claims, counterexamples) and the relations that connect them, then validates and
prints the evidence chain for the claims you name.

Usage:
  python .work/kb_add.py <spec.json> [--dry-run] [--show CLM:K26:01 CLM:...]
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "kb" / "data"
# which file each entity type belongs to (mirrors how the base was laid out)
EVAL_TYPES = {"TrainingRun", "EvaluationRun", "MetricResult"}


def load(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def append(path: Path, rows: list[dict]) -> None:
    with path.open("a", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


def main() -> int:
    args = [a for a in sys.argv[1:]]
    dry = "--dry-run" in args
    args = [a for a in args if a != "--dry-run"]
    show: list[str] = []
    if "--show" in args:
        i = args.index("--show")
        rest = args[i + 1:]
        show = []
        for a in rest:
            if a.startswith("--"):
                break
            show.append(a)
        args = args[:i]
    if not args:
        print(__doc__)
        return 2

    spec = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    records = spec.get("records", [])
    relations = spec.get("relations", [])

    # --- id uniqueness check against what is already in the base ---
    existing = {}
    for f in ("knowledge.jsonl", "evaluations.jsonl", "relations.jsonl"):
        for r in load(DATA / f):
            if "id" in r:
                existing[r["id"]] = f
    clash = [r["id"] for r in records if r.get("id") in existing]
    if clash:
        print(f"ABORT: these ids already exist: {clash}")
        return 1

    know = [r for r in records if r.get("type") not in EVAL_TYPES]
    evals = [r for r in records if r.get("type") in EVAL_TYPES]

    if dry:
        print(f"[dry-run] {len(know)} knowledge + {len(evals)} evaluation records, {len(relations)} relations")
        for r in records:
            print("  +", r.get("id"), "|", r.get("type"), "|", (r.get("data") or {}).get("statement", "")[:70])
        return 0

    # --- back up first: a failed write must not leave the base polluted ---
    backups = {}
    for name in ("knowledge.jsonl", "evaluations.jsonl", "relations.jsonl"):
        p = DATA / name
        if p.exists():
            bak = p.with_suffix(p.suffix + ".bak")
            bak.write_bytes(p.read_bytes())
            backups[name] = bak

    append(DATA / "knowledge.jsonl", know)
    append(DATA / "evaluations.jsonl", evals)
    append(DATA / "relations.jsonl", relations)
    print(f"[kb-add] wrote {len(know)} knowledge + {len(evals)} evaluation records, {len(relations)} relations")

    # --- validate, and roll back if it fails (never leave a broken base behind) ---
    v = subprocess.run([sys.executable, "scripts/kb/validate.py"], cwd=str(ROOT),
                       capture_output=True, text=True)
    print(v.stdout.strip())
    if v.returncode != 0:
        for name, bak in backups.items():
            (DATA / name).write_bytes(bak.read_bytes())
        print(f"[kb-add] ROLLED BACK from {len(backups)} .bak file(s) -- the base is unchanged")
        print("VALIDATE FAILED -- fix the records before claiming anything")
        return 1

    # --- rebuild the graph and show the evidence chain ---
    subprocess.run([sys.executable, "scripts/kb/build.py"], cwd=str(ROOT), capture_output=True, text=True)
    for cid in show:
        q = subprocess.run([sys.executable, "scripts/kb/query.py", "support", cid],
                           cwd=str(ROOT), capture_output=True, text=True)
        print(f"--- support {cid}")
        print(q.stdout.strip() or "(no SUPPORTS path -- the claim has no evidence chain yet)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
