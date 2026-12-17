#!/usr/bin/env python3
"""Register K82: four-arm blind evaluation (none / methodology / knowledge / both).
Zero training/submit. All three contrasts NOT_PROMOTABLE; methodology effectiveness NOT_ESTABLISHED."""
import hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402
NOW = "2026-12-17T15:10:00+08:00"
D = "experiments/methodology-eval-2026-12-17-arms"
PREREG = f"{D}/PREREG.md"; RESULT = f"{D}/RESULT.md"; K82 = "kb/K82-2026-12-17-methodology-four-arm-blind-eval.md"
TASK = "TASK:duckbench:wheel:v2"

def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def ref(p, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}
    if note: o["note"] = note
    return o
entities = [
 {"id": "ART:methodology-eval-arms-2026-12-17-prereg", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: four-arm blind evaluation pre-registration (none/methodology/knowledge/both, 2026-12-17)",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(PREREG, "builds on K81; tests presence of knowledge/methodology, not format")],
  "data": {"path": PREREG, "sha256": sha(PREREG), "verification": "VERIFIED",
           "verification_note": "frozen before generation; 5 cases x 4 arms; methodology material has no case-specific numbers or IDs",
           "task_ref": TASK}},
 {"id": "ART:methodology-eval-arms-2026-12-17-result", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: four-arm blind evaluation result (none 84.5 < methodology 92.2 < knowledge 97.0 < both 98.0; all NOT_PROMOTABLE)",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(RESULT), ref(f"{D}/pairs-methodology.json"), ref(f"{D}/pairs-knowledge.json"),
                  ref(f"{D}/pairs-both.json"), ref(f"{D}/compare-methodology.json"),
                  ref(f"{D}/compare-knowledge.json"), ref(f"{D}/compare-both.json")],
  "data": {"path": RESULT, "sha256": sha(RESULT), "verification": "VERIFIED",
           "verification_note": "compare_decisions.py exit 1 for all three contrasts; reasons quality_gain_with_regression (+ pair_regression for methodology)",
           "task_ref": TASK}},
 {"id": "ART:K82-2026-12-17-methodology-four-arm-blind-eval", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: K82 four-arm blind evaluation record",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(K82)],
  "data": {"path": K82, "sha256": sha(K82), "verification": "VERIFIED", "task_ref": TASK}},
 {"id": "CLM:methodology:four-arm-eval-2026-12-17", "type": "Claim", "schema_version": "0.2.0",
  "label": "Four-arm blind comparison (subset of K81 gap): none 84.5 < methodology 92.2 < knowledge 97.0 < both 98.0; all contrasts NOT_PROMOTABLE; methodology effectiveness NOT_ESTABLISHED",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(RESULT), ref(PREREG), ref(f"{D}/compare-methodology.json"),
                  ref(f"{D}/compare-knowledge.json"), ref(f"{D}/compare-both.json")],
  "data": {
    "statement": "Four-arm blind evaluation on 5 historical DuckBench cases (sprint/wheel/sumo/cliff/steps), generator slow=deepseek-v4.1-flash-1017:high, blind judge default=minimax DeepSeek-Flash, anonymous A-D Latin square. Arms: none (goal only), methodology (generic 4.7 KB research SOP without case-specific facts), knowledge (frozen graph digest), both. Mean blind scores: none 84.5, methodology 92.2 (+7.7, 4W-1L), knowledge 97.0 (+12.5, 5W-0L), both 98.0 (+13.5, 5W-0L); judge counterexample recall 0 / 0 / 0.953 / 0.941; objective literal ID recall 0 / 0 / 0.876 / 0.906; mean errors 1.00 / 1.20 / 0.80 / 0.20; citations valid 5/5 / 3/5 / 4/5 / 5/5; proposes_excluded 0 all arms. compare_decisions.py: NOT_PROMOTABLE for all three contrasts (quality_gain_with_regression; plus pair_regression for methodology). Strict promotion fails on single-case error/citation regressions and a likely judge false positive (sprint).",
    "scope": "Five historical DuckBench cases, one generation model, one blind judge LLM, one sample per arm, zero training/submission; 2026-12-17",
    "evidence_level": "MEASURED",
    "limitations": "n=5; single model/sample; LLM judge near ceiling (97-98) and internally inconsistent citations_valid verdicts; historical cut-off reconstruction; no universal effectiveness established.",
    "claim_type": "METHODOLOGY_EFFECTIVENESS_CLAIM",
    "epistemic_status": "NOT_ESTABLISHED",
    "evidence_provided": ["controlled_comparison", "blinded_review"],
    "controlled_comparison_id": "ART:methodology-eval-arms-2026-12-17-result",
    "blinded_review_id": "ART:methodology-eval-arms-2026-12-17-result",
    "task_ref": TASK}},
]
relations = [
 {"from": "ART:methodology-eval-arms-2026-12-17-result", "relation": "SUPPORTS", "to": "CLM:methodology:four-arm-eval-2026-12-17"},
 {"from": "CLM:methodology:four-arm-eval-2026-12-17", "relation": "BOUND_TO", "to": TASK},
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
