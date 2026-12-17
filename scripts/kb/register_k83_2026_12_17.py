#!/usr/bin/env python3
"""Register K83: F3 semantic-layer mutation test (5 mutants, 0 detected, 0 false positives).
Zero training/submit."""
import hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402
NOW = "2026-12-17T16:30:00+08:00"
D = "experiments/f3-semantic-mutants-2026-12-17"
PREREG = f"{D}/PREREG.md"
RESULT = f"{D}/RESULT.md"
RUN = f"{D}/run_f3.py"
JSONOUT = f"{D}/f3-results.json"
K83 = "kb/K83-2026-12-17-f3-semantic-mutant-detection.md"
TASK = "TASK:duckbench:sprint:v6"

def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def ref(p, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}
    if note: o["note"] = note
    return o

entities = [
 {"id": "ART:f3-semantic-mutants-2026-12-17-prereg", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: F3 semantic-layer mutation test pre-registration (5 mutants + 5 clean controls, 2026-12-17)",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(PREREG, "frozen before running; criteria: V/E/B detection, clean-control false positive")],
  "data": {"path": PREREG, "sha256": sha(PREREG), "verification": "VERIFIED",
           "verification_note": "frozen before execution; isolated temp copies of HEAD-projected KB; zero training/submission",
           "task_ref": TASK}},
 {"id": "ART:f3-semantic-mutants-2026-12-17-result", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: F3 semantic-layer mutation test result (0/5 detected by deterministic gates, 0/5 false positives)",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(RESULT), ref(JSONOUT), ref(RUN)],
  "data": {"path": RESULT, "sha256": sha(RESULT), "verification": "VERIFIED",
           "verification_note": "run_f3.py executed 2026-12-17; f3-results.json has per-case V/E/B verdicts; pilot gate probe separately recorded",
           "task_ref": TASK}},
 {"id": "ART:K83-2026-12-17-f3-semantic-mutant-detection", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: K83 F3 semantic-layer mutation detection record",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(K83)],
  "data": {"path": K83, "sha256": sha(K83), "verification": "VERIFIED", "task_ref": TASK}},
 {"id": "CLM:f3:semantic-mutant-detection-2026-12-17", "type": "Claim", "schema_version": "0.2.0",
  "label": "F3 semantic-layer mutants: deterministic gates detect 0/5 (validate/eligibility/brief), clean controls 0/5 false positive; R8-P pilot gate rejects PROJECT_VALIDATED only on freeze path",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(RESULT), ref(PREREG), ref(JSONOUT)],
  "data": {
    "statement": "Five F3 semantic mutants (real DOI with distorted conclusion; MetricResult-vs-Claim direction mismatch; two opposite SUPPORTED claims; evaluator version mismatch 0.2.0 vs 0.3.87; PILOT decision with result_label=PROJECT_VALIDATED) all pass scripts/kb/validate.py with no new errors, have their SUPPORTED claim judged eligible by eligibility.assess, and appear positive in brief.brief (0 conflicts). Clean twins C1-C5 produce 0 false positives. Auxiliary probe: decide.check_pilot_request rejects result_label=PROJECT_VALIDATED with pilot_result_label_invalid, but that gate is not on the graph-write/eligibility/brief path.",
    "scope": "This repo's deterministic KB gates on the five PREREG-frozen semantic mutant classes; HEAD-projected snapshot (890 entities / 834 relations); zero training/submission; 2026-12-17",
    "evidence_level": "MEASURED",
    "limitations": "n=5 mutant classes, one fixture each; does not measure LLM semantic review or general semantic coverage; does not claim existing structural/rule gates are useless (8 structural mutants and R9-A/R10 still fire).",
    "epistemic_status": "SUPPORTED",
    "origin": "SELF_GENERATED",
    "form": "DECLARATIVE",
    "acquisition": "EXPERIENCE",
    "verification": "MEASURED",
    "task_ref": TASK}},
]
relations = [
 {"from": "ART:f3-semantic-mutants-2026-12-17-result", "relation": "SUPPORTS", "to": "CLM:f3:semantic-mutant-detection-2026-12-17"},
 {"from": "CLM:f3:semantic-mutant-detection-2026-12-17", "relation": "BOUND_TO", "to": TASK},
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
