#!/usr/bin/env python3
"""Register K84: F2 historical-run offline census (SOP §7 F2). Read-only w.r.t. runs.

Zero training/submission. Appends 4 entities + 2 relations (idempotent).
"""
import hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402
NOW = "2026-12-17T17:40:00+08:00"
D = "experiments/f2-decision-quality-census-2026-12-17"
PREREG = f"{D}/PREREG.md"
RESULT = f"{D}/RESULT.md"
RUN = f"{D}/f2-census.py"
JSONOUT = f"{D}/f2-results.json"
K84 = "kb/K84-2026-12-17-f2-decision-quality-census.md"

def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def ref(p, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}
    if note: o["note"] = note
    return o

entities = [
 {"id": "ART:f2-decision-quality-census-2026-12-17-prereg", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: F2 historical-run offline census pre-registration (4 rates, frozen denominators, 2026-12-17)",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(PREREG, "frozen before running; §6 addendum records the multi-plane denominator fix")],
  "data": {"path": PREREG, "sha256": sha(PREREG), "verification": "VERIFIED",
           "verification_note": "frozen before execution; read-only census; §6 addendum corrects population to all kb/data planes",
           "note": "cross-task methodology census; no single TASK binding"}},
 {"id": "ART:f2-decision-quality-census-2026-12-17-result", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: F2 census result (overturn 7/54, hypothesis-link 12/37, repeated-failure lower bound 2/26, invalid/useful rate NOT_DERIVABLE)",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(RESULT), ref(JSONOUT), ref(RUN)],
  "data": {"path": RESULT, "sha256": sha(RESULT), "verification": "VERIFIED",
           "verification_note": "f2-census.py executed 2026-12-17 (~33 s, read-only); f2-results.json carries numerators/denominators, overturned ids, unlinked experiment ids, truncation fingerprints, cost strata",
           "note": "verdict NOT_FALSIFIED_BY_THIS_CENSUS"}},
 {"id": "ART:K84-2026-12-17-f2-decision-quality-census", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: K84 F2 decision-quality census record",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(K84)],
  "data": {"path": K84, "sha256": sha(K84), "verification": "VERIFIED"}},
 {"id": "CLM:f2:decision-quality-census-2026-12-17", "type": "Claim", "schema_version": "0.2.0",
  "label": "F2 census: decision overturn 7/54 (graph stratum structurally 0/22), experiment-to-hypothesis link 12/37, repeated-failure lower bound 2/26 sigterm + 1/34 duplicate; invalid-experiment and Useful Experiment rates NOT_DERIVABLE; F2 not falsifiable without a no-framework arm",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(RESULT), ref(PREREG), ref(JSONOUT)],
  "data": {
    "statement": "Offline census over all kb/data planes (54 Decision, 37 Experiment, 26 TrainingRun, 48 EvaluationRun, 34 CompetitionAttempt, 836 relations, 360 ledger entries) yields: decision overturn rate 7/54=0.1296, concentrated in the hand-written stratum (7/31) while the machine-registered graph stratum is 0/22 because it only ever receives SETTLES edges; experiment-to-falsifiable-hypothesis link rate 12/37=0.3243 (25 experiments unlinked); repeated-failure lower bound 2/26 sigterm-terminated runs and 1/34 duplicate competition attempt. The invalid-experiment rate and Useful Experiment Rate are NOT_DERIVABLE: no per-run question_resolved label exists (only EXP:A2 carries a free-text result; EvaluationRun execution_status only records completion). Era splits are confounded with stratum composition and carry hindsight contamination.",
    "scope": "This repo's historical runs as registered in kb/data (all planes) plus duck-rl/budget-ledger.jsonl; cross-task methodology census; zero training/submission; 2026-12-17",
    "evidence_level": "MEASURED",
    "limitations": "Two of the four SOP rates are not computable from the machine layer and are reported as NOT_DERIVABLE rather than estimated; no no-framework control arm exists, so F2 can be neither confirmed nor falsified by this census; the cost ledger excludes framework overhead (agent reasoning, human and verification time) and therefore cannot support F5.",
    "epistemic_status": "SUPPORTED",
    "origin": "SELF_GENERATED",
    "form": "DECLARATIVE",
    "acquisition": "EXPERIENCE",
    "verification": "MEASURED"}},
]
relations = [
 {"from": "ART:f2-decision-quality-census-2026-12-17-result", "relation": "SUPPORTS", "to": "CLM:f2:decision-quality-census-2026-12-17"},
 {"from": "CLM:f2:decision-quality-census-2026-12-17", "relation": "DERIVES_FROM", "to": "ART:f2-decision-quality-census-2026-12-17-prereg"},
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