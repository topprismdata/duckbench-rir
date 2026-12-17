#!/usr/bin/env python3
"""Register the F2 census post-registration addendum (K84 layer correction). Read-only w.r.t. runs.

Zero training/submission. Appends 2 entities + 2 relations (idempotent).
The registered PREREG.md / RESULT.md bytes are NOT touched: corrections land in ADDENDUM.md.
"""
import hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402
NOW = "2026-12-17T18:35:00+08:00"
D = "experiments/f2-decision-quality-census-2026-12-17"
ADD = f"{D}/ADDENDUM.md"
RESULT = f"{D}/RESULT.md"
PREREG = f"{D}/PREREG.md"
JSONOUT = f"{D}/f2-results.json"

def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def ref(p, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}
    if note: o["note"] = note
    return o

entities = [
 {"id": "ART:f2-decision-quality-census-2026-12-17-addendum", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: F2 census post-registration addendum (M-3 sigterm leg 0/26 after the frozen exclusion rule; R_yields direction clarified; indicator count corrected)",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(ADD, "registered-bytes-immutable correction layer; PREREG.md and RESULT.md are not rewritten")],
  "data": {"path": ADD, "sha256": sha(ADD), "verification": "VERIFIED",
           "verification_note": "A2 field comparison read from kb/data/evaluations.jsonl; A3 relation census read from kb/data/relations.jsonl; both read-only",
           "note": "cross-task methodology census; no single TASK binding"}},
 {"id": "CLM:f2:decision-quality-census-2026-12-17-m3-correction", "type": "Claim", "schema_version": "0.2.0",
  "label": "F2 census correction: the two sigterm-terminated runs are watcher dose-stops at the 75M-step target, not failures, so the M-3 sigterm leg is 0/26 after the frozen exclusion rule; R_yields is reported on the incoming-edge basis",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(ADD), ref(RESULT), ref(PREREG), ref(JSONOUT)],
  "data": {
    "statement": "Post-registration audit of the F2 historical-run census corrects three points without changing its verdict. (1) M-3 repeated-failure rate: the only two runs carrying termination_reason=sigterm are RUN:wheel:r37-e0-original and RUN:wheel:r37-e0-rebuild; their effective_parameters.config, .init and train_seed are identical, the differing fields are dose and provenance descriptors, and both actual_steps sit just above the 75,000,000-step target with the rebuild recording stop='watcher kill at the first stable checkpoint >= 75,000,000 steps' and the original recording validity='VALID as the matched-step reference'. Both stops are therefore dose stops by design, not failure truncations, so the frozen exclusion rule yields a numerator of 0/26 for that leg; the raw 2/26=0.0769 is a signature count, not a bound on the rate. The duplicate_attempt leg is unchanged at 1/34=0.0294 and RFR remains a lower bound because the machine layer carries no other failure signature. (2) R_yields: the pre-registration froze the outgoing-edge basis while the script computes the incoming-edge basis; measured over 31 YIELDS_KNOWLEDGE relations, no Decision ever appears as 'from', so the outgoing value is 0/54 and the reported 1/54=0.0185 is the incoming reading (LA:kb-gpt-verdict -> DEC:KB-V30-2026-12-02). (3) The RESULT section-0 indicator count listed five items under 'four SOP indicators'; the experiment-to-hypothesis link rate is an added proxy, not one of the four SOP F2 indicators.",
    "scope": "Correction layer over CLM:f2:decision-quality-census-2026-12-17; read-only re-read of kb/data/evaluations.jsonl and kb/data/relations.jsonl; 2026-12-17; zero training/submission",
    "evidence_level": "MEASURED",
    "limitations": "The correction changes the interpretation of one leg of M-3 and the naming basis of R_yields; it does not change M-1, M-2 or M-4 numerics, and it does not change the census verdict NOT_FALSIFIED_BY_THIS_CENSUS. The frozen exclusion rule still cannot be applied mechanically because 'necessary replication' has no machine field; two field names are frozen as proposals (TrainingRun.data.stop_kind, TrainingRun.data.replication_of).",
    "epistemic_status": "SUPPORTED",
    "origin": "SELF_GENERATED",
    "form": "DECLARATIVE",
    "acquisition": "EXPERIENCE",
    "verification": "MEASURED"}},
]
relations = [
 {"from": "ART:f2-decision-quality-census-2026-12-17-addendum", "relation": "SUPPORTS",
  "to": "CLM:f2:decision-quality-census-2026-12-17-m3-correction"},
 {"from": "CLM:f2:decision-quality-census-2026-12-17-m3-correction", "relation": "REVISES",
  "to": "CLM:f2:decision-quality-census-2026-12-17"},
]

def existing_ids():
    ids=set()
    for name in ("domain","assets","experiments","evaluations","knowledge","learning"):
        p=KB/f"{name}.jsonl"
        if not p.exists(): continue
        with open(p,"rb") as fh:
            for raw in fh:
                if raw.strip(): ids.add(factlayer.loads_line(raw).get("id"))
    return ids

def main():
    ids=existing_ids(); missing=[e for e in entities if e["id"] not in ids]
    if missing:
        with open(KB/"knowledge.jsonl","a",encoding="utf-8") as fh:
            for e in missing: fh.write(json.dumps(e,ensure_ascii=False)+"\n")
    print("knowledge.jsonl: appended", len(missing))
    rp=KB/"relations.jsonl"; lines=rp.read_text().splitlines() if rp.exists() else []
    seen,out=set(),[]
    for line in lines:
        if not line.strip(): continue
        r=json.loads(line); key=(r["from"],r["relation"],r["to"])
        if key in seen: continue
        seen.add(key); out.append(line)
    added=0
    for r in relations:
        key=(r["from"],r["relation"],r["to"])
        if key not in seen:
            out.append(json.dumps(r,ensure_ascii=False)); seen.add(key); added+=1
    rp.write_text("\n".join(out)+"\n")
    print("relations.jsonl: +%d (total %d)"%(added,len(out)))

if __name__=="__main__": main()