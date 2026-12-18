#!/usr/bin/env python3
"""Register the GPT-review ARCHIVE errata (non-independent-recomputation caveat + A3 file location).
Zero training/submit. Appends 1 entity + 1 relation (idempotent)."""
import hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402
NOW = "2026-12-18T10:30:00+08:00"
D = "experiments/f5-cost-accounting-2026-12-18/gpt-review"
ERR = f"{D}/ARCHIVE-ERRATA.md"
ARCH = f"{D}/ARCHIVE.md"
R1 = f"{D}/round1.txt"


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def ref(p, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}
    if note:
        o["note"] = note
    return o


entities = [
    {"id": "ART:f5-cost-accounting-2026-12-18-gpt-review-archive-errata", "type": "EvidenceArtifact", "schema_version": "0.2.0",
     "label": "raw evidence: GPT-review ARCHIVE errata (A3 landed in separate ADDENDUM-A3.md, not ADDENDUM.md; review is NOT independent recomputation of raw ledgers)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(ERR, "registered-bytes-immutable correction layer; ARCHIVE.md bytes untouched"),
                     ref(R1, "R1 explicitly states it did not independently recompute from raw ledgers")],
     "data": {"path": ERR, "sha256": sha(ERR), "verification": "VERIFIED",
              "verification_note": "E1 locates A3 in ADDENDUM-A3.md (ADDENDUM.md A1/A2 untouched); E2 records R1's own caveat 'based on submitted summary, not independent recomputation'; E3 restores P1/P2/P3 and symmetric-evidence wording",
              "note": "cross-task methodology review; no single TASK binding"}},
]

relations = [
    {"from": "ART:f5-cost-accounting-2026-12-18-gpt-review-archive-errata", "relation": "REVISES",
     "to": "ART:f5-cost-accounting-2026-12-18-gpt-review"},
]


def main():
    src = KB / "knowledge.jsonl"
    ids = set()
    for _, obj in factlayer.iter_entities(src):
        ids.add(obj.get("id"))
    missing = [e for e in entities if e["id"] not in ids]
    if missing:
        with open(src, "ab") as fh:
            for e in missing:
                fh.write((json.dumps(e, ensure_ascii=False) + "\n").encode("utf-8"))
    print("knowledge.jsonl: appended", len(missing))
    rp = KB / "relations.jsonl"
    lines = rp.read_text().splitlines() if rp.exists() else []
    seen, out = set(), []
    for line in lines:
        if not line.strip():
            continue
        r = json.loads(line)
        key = (r["from"], r["relation"], r["to"])
        if key in seen:
            continue
        seen.add(key)
        out.append(line)
    added = 0
    for r in relations:
        key = (r["from"], r["relation"], r["to"])
        if key not in seen:
            out.append(json.dumps(r, ensure_ascii=False))
            seen.add(key)
            added += 1
    rp.write_text("\n".join(out) + "\n")
    print("relations.jsonl: +%d (total %d)" % (added, len(out)))


if __name__ == "__main__":
    main()
