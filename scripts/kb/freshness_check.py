#!/usr/bin/env python3
"""freshness_check — evidence-based staleness triage for the DuckBench KB (ANF-style).

Adapts the classification semantics of topprismdata/agent-nurture-framework
`scripts/evidence_freshness_check.py` to our jsonl KB. Deterministic, no LLM, no mtime:

  ok-as-of               evidence pins verified and no contradiction on file
  source-drift           a source_ref / EvidenceArtifact sha256 no longer matches its file
  missing-source         a source_ref / EvidenceArtifact points at a file that is not in the repo
  contradicted-unresolved  record linked to a Counterexample / disputed competency
  unknown-freshness      record has no source_refs and no EvidenceArtifact data (unverifiable)

Exit: 0 clean; 1 if any source-drift / missing-source / contradicted-unresolved (hard signals);
with --strict, unknown-freshness also exits 1.

Usage: python3 scripts/kb/freshness_check.py [--json] [--strict]
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "kb/data"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main() -> int:
    strict = "--strict" in sys.argv
    as_json = "--json" in sys.argv
    ents, rels = [], []
    for f in sorted(DATA.glob("*.jsonl")):
        if f.name == "relations.jsonl":
            continue
        for l in f.read_text().splitlines():
            if l.strip():
                ents.append(json.loads(l))
    rp = DATA / "relations.jsonl"
    if rp.exists():
        rels = [json.loads(l) for l in rp.read_text().splitlines() if l.strip()]

    # contradiction links (same semantics as validate.py _contradictions)
    contradicted = set()
    by_id = {e.get("id"): e for e in ents}
    for r in rels:
        for a, b in ((r.get("from"), r.get("to")), (r.get("to"), r.get("from"))):
            if a in by_id and by_id[a].get("type") == "Counterexample" and b in by_id:
                contradicted.add(b)
    # disputed competencies
    for e in ents:
        if e.get("type") == "Competency" and e.get("data", {}).get("lifecycle_status") == "disputed":
            contradicted.add(e["id"])
        if e.get("data", {}).get("status") == "disputed":
            contradicted.add(e["id"])

    counts = {"ok-as-of": 0, "source-drift": 0, "missing-source": 0,
              "contradicted-unresolved": 0, "archived-unavailable": 0, "unknown-freshness": 0}
    flagged = []
    # a linked Counterexample is an UNRESOLVED contradiction only when the record itself has not
    # already been adjudicated as FALSIFIED / REFUTED (ANF: contradicted-unresolved freezes
    # promotion; adjudicated records are resolved)
    adjudicated = {"FALSIFIED", "REFUTED", "DISPUTED"}
    for e in ents:
        eid = e.get("id", "?")
        reasons = []
        if eid in contradicted:
            st = {str((e.get("data") or {}).get(k, "")).upper()
                  for k in ("status", "epistemic_status", "evidence_level")}
            if not (st & adjudicated):
                reasons.append("contradicted-unresolved")
        refs = [(s.get("path"), s.get("sha256")) for s in e.get("source_refs", [])
                if s.get("kind") == "REPOSITORY_FILE" and s.get("path")]
        d = e.get("data") or {}
        if e.get("type") == "EvidenceArtifact" and d.get("path"):
            refs.append((d.get("path"), d.get("sha256")))
        if not refs:
            reasons.append("unknown-freshness")
        else:
            archived = bool(d.get("historical_unavailable"))
            for path, claimed in refs:
                p = ROOT / path
                if not p.is_file():
                    if archived:
                        reasons.append("archived-unavailable")
                    else:
                        reasons.append("missing-source")
                elif claimed and sha256(p) != claimed:
                    reasons.append("source-drift")
        if not reasons:
            counts["ok-as-of"] += 1
        else:
            seen = []
            for r in reasons:
                if r not in seen:
                    seen.append(r)
            for r in seen:
                counts[r] += 1
            flagged.append({"id": eid, "type": e.get("type"), "reasons": seen})
    report = {"counts": counts, "flagged": flagged[:200], "total_entities": len(ents)}
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=1))
    else:
        print("freshness:", " ".join(f"{k}={v}" for k, v in counts.items()))
        for x in flagged[:20]:
            print("  ", x["id"], x["type"], x["reasons"])
    hard = counts["source-drift"] + counts["missing-source"] + counts["contradicted-unresolved"]
    if hard:
        return 1
    if strict and counts["unknown-freshness"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
