#!/usr/bin/env python3
"""Register K81: first real execution of the five-pair blind comparison (F1/design §5).
Zero training/submit. NOT_PROMOTABLE outcome; methodology-effectiveness claim stays NOT_ESTABLISHED."""
import hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402
NOW = "2026-12-17T14:45:00+08:00"
D = "experiments/methodology-eval-2026-12-17"
PREREG = f"{D}/PREREG.md"; RESULT = f"{D}/RESULT.md"; PAIRS = f"{D}/pairs.json"
CMP = f"{D}/compare_result.json"; K81 = "kb/K81-2026-12-17-methodology-five-pair-blind-eval.md"
TASK = "TASK:duckbench:wheel:v2"
def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def ref(p, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}
    if note: o["note"] = note
    return o
entities = [
 {"id": "ART:methodology-eval-2026-12-17-prereg", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: five-pair blind evaluation pre-registration (F1/design §5, 2026-12-17)",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(PREREG, "inputs_digest = shared question sha256; material_digest per arm")],
  "data": {"path": PREREG, "sha256": sha(PREREG), "verification": "VERIFIED",
           "verification_note": "frozen before generation; 5 cases sprint/wheel/sumo/cliff/steps", "task_ref": TASK}},
 {"id": "ART:methodology-eval-2026-12-17-result", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: five-pair blind evaluation result (NOT_PROMOTABLE, delta blind +0.5)",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(RESULT), ref(PAIRS), ref(CMP)],
  "data": {"path": RESULT, "sha256": sha(RESULT), "verification": "VERIFIED",
           "verification_note": "compare_decisions.py exit 1; reasons quality_gain_with_regression, pair_regression", "task_ref": TASK}},
 {"id": "ART:K81-2026-12-17-methodology-five-pair-blind-eval", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: K81 five-pair blind evaluation record",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(K81)],
  "data": {"path": K81, "sha256": sha(K81), "verification": "VERIFIED", "task_ref": TASK}},
 {"id": "CLM:methodology:five-pair-blind-eval-2026-12-17", "type": "Claim", "schema_version": "0.2.0",
  "label": "Five-pair blind comparison (F1/§5 first real execution): NOT_PROMOTABLE; structured-brief increment not observed; methodology effectiveness NOT_ESTABLISHED",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(RESULT), ref(PAIRS), ref(CMP), ref(PREREG)],
  "data": {
    "statement": "First real execution of the five-pair blind comparison (papers/methodology-sop §7 F1, graph-decisions design §5), 5 historical cases (sprint/wheel/sumo/cliff/steps) with cut-off briefs: graph (structured digest) vs control (same-fact plain markdown), generation model slow=deepseek-v4.1-flash-1017:high, blind judge default=minimax DeepSeek-Flash, alternating A/B. Mean blind score 95.0 (graph) vs 94.5 (control), delta +0.5 (median +2.5, 3 wins 2 losses); mean counterexample recall delta -0.017; errors +0.4; objective id-recall 44/51 both arms. compare_decisions.py: NOT_PROMOTABLE, reasons quality_gain_with_regression, pair_regression. Tests only the structured-presentation increment (control carries the same facts), not the presence/absence of a knowledge system.",
    "scope": "Five historical DuckBench cases, one generation model, one blind judge, one sample per arm, zero training/submission; 2026-12-17",
    "evidence_level": "MEASURED",
    "limitations": "n=5; single model/single sample; near-ceiling blind scores (94.5/95.0) reduce discrimination; historical reconstruction; neither confirms nor refutes methodology effectiveness; outcome NOT_PROMOTABLE is honest negative.",
    "claim_type": "METHODOLOGY_EFFECTIVENESS_CLAIM",
    "epistemic_status": "NOT_ESTABLISHED",
    "evidence_provided": ["controlled_comparison", "blinded_review"],
    "controlled_comparison_id": "ART:methodology-eval-2026-12-17-result",
    "blinded_review_id": "ART:methodology-eval-2026-12-17-result",
    "task_ref": TASK}},
]
relations = [
 {"from": "ART:methodology-eval-2026-12-17-result", "relation": "SUPPORTS", "to": "CLM:methodology:five-pair-blind-eval-2026-12-17"},
 {"from": "CLM:methodology:five-pair-blind-eval-2026-12-17", "relation": "BOUND_TO", "to": TASK},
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
