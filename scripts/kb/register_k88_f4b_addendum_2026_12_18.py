#!/usr/bin/env python3.12
"""Register the post-registration addenda of 2026-12-18 (F4b + F5 overhead writer).

Zero training/submit. Appends 2 entities + 3 relations (idempotent):

* ``ART:f4b-blind-transfer-2026-12-18-addendum`` -- F4b run-after corrections:
  the D3 matcher patch disclosure (with a reproducible pre-patch replay), the
  audited isolation log (15 tool calls), and the unseen-task premise scan whose
  substantive finding is that **hurdles was never an unseen task**.
* ``ART:f5-cost-accounting-2026-12-18-overhead-writer`` -- the frozen field
  ``Decision.data.overhead_minutes`` now has a validating writer; recording-only,
  no back-fill, F5 verdict unchanged.
"""
import hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402
NOW = "2026-12-18T12:50:00+08:00"
D4B = "experiments/f4b-blind-transfer-2026-12-18"
D5 = "experiments/f5-cost-accounting-2026-12-18"
ADD4B = f"{D4B}/ADDENDUM.md"
PREFIX = f"{D4B}/check_f4b_D3_prefix.py"
PREFIXOUT = f"{D4B}/f4b-deterministic-prefix-D3fail.json"
ADD5 = f"{D5}/ADDENDUM-overhead.md"


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def ref(p, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}
    if note:
        o["note"] = note
    return o


entities = [
    {"id": "ART:f4b-blind-transfer-2026-12-18-addendum", "type": "EvidenceArtifact", "schema_version": "0.2.0",
     "label": "raw evidence: F4b post-registration addendum (D3 matcher patch disclosure + reproducible pre-patch replay; isolation log audited at 15 tool calls; unseen-task premise scan — hurdles was never unseen)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [
         ref(ADD4B, "registered-bytes-immutable correction layer; PREREG/TASK_CARD/materials/responses/f4b-deterministic/K88 bytes untouched"),
         ref(PREFIX, "reproduces the pre-patch (CN-only) D3 verdict from the registered responses: d3_pre_patch=false, d3_committed=true; the pre-patch bytes were never committed, so this form is reconstructed from the committed matcher's first alternation"),
         ref(PREFIXOUT, "pre-patch six-check verdict (D3=false, others true, all_deterministic_ok=false)")],
     "data": {"path": ADD4B, "sha256": sha(ADD4B), "verification": "VERIFIED",
              "verification_note": "A1 discloses the post-run D3 matcher widening and gives the reproduction recipe (committed checker reproduces f4b-deterministic.json byte-for-byte; check_f4b_D3_prefix.py exits 0 with d3_pre_patch=false / d3_committed=true); A2 audits the replica tool log at 15 calls, all inside /tmp/f4b_task, no network; A3 scans all five candidate task names and finds hurdles recorded in the KB (TASK:duckbench:hurdles:v4, RES:hfast50=2.025 s, 17 pre-K88 knowledge hits, 14 K-docs with results) while crossy-duck had 0 pre-run hits in both the KB projection and the frozen 11-file bundle",
              "note": "correction layer for the F4b run; the run verdict F4b_PASS 83.75/100 is unchanged, its premise wording is not"}},
    {"id": "ART:f5-cost-accounting-2026-12-18-overhead-writer", "type": "EvidenceArtifact", "schema_version": "0.2.0",
     "label": "raw evidence: F5 P2 overhead-field writer addendum (Decision.data.overhead_minutes now validated at freeze; gross/baseline/net-incremental; fail-closed; recording-only, no back-fill)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(ADD5, "registered-bytes-immutable correction layer; PREREG/RESULT/K87/f5-results/ADDENDUM/ADDENDUM-A3 bytes untouched")],
     "data": {"path": ADD5, "sha256": sha(ADD5), "verification": "VERIFIED",
              "verification_note": "writer accepts scalar or four-category mapping plus optional no_framework_baseline_minutes (derives net_incremental_minutes); refuses malformed input (overhead_minutes_invalid) and a total contradicting the category sum (overhead_total_mismatch); not in DECISION_FIELDS/fingerprint and listed in provenance.asserted_fields; test_decide.py 56 passed / 41 subtests passed",
              "note": "capability record, not a measurement: historical decisions carry no annotation, so C-3/C-4 stay NOT_DERIVABLE and the K87 verdict NET_VALUE_NOT_ESTABLISHED is unchanged"}},
]

relations = [
    {"from": "ART:f4b-blind-transfer-2026-12-18-addendum", "relation": "REVISES",
     "to": "ART:f4b-blind-transfer-2026-12-18-prereg"},
    {"from": "ART:f4b-blind-transfer-2026-12-18-addendum", "relation": "REVISES",
     "to": "ART:K85-2026-12-18-f4a-blind-replication"},
    {"from": "ART:f5-cost-accounting-2026-12-18-overhead-writer", "relation": "REVISES",
     "to": "ART:K87-2026-12-18-f5-cost-accounting"},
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