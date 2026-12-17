#!/usr/bin/env python3
"""Register K85: F4a blind replication (rule comprehension, 4 R8 situational + 1 transfer item).
Zero training/submit. Appends 4 entities + 2 relations (idempotent)."""
import hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402
NOW = "2026-12-18T02:00:00+08:00"
D = "experiments/f4-blind-replication-2026-12-18"
PREREG = f"{D}/PREREG.md"
MATS = f"{D}/f4-materials.json"
PROMPT = f"{D}/prompt.txt"
JSONOUT = f"{D}/f4-results.json"
REPLICA = f"{D}/responses/replica.raw.txt"
JUDGE = f"{D}/responses/judge.raw.txt"
K85 = "kb/K85-2026-12-18-f4a-blind-replication.md"

def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def ref(p, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}
    if note: o["note"] = note
    return o

entities = [
 {"id": "ART:f4-blind-replication-2026-12-18-prereg", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: F4a blind replication pre-registration (material bundle + 4 R8 situational + 1 transfer item, 2026-12-18)",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(PREREG, "frozen before running; F4a only, F4b NOT_EXECUTED"), ref(MATS, "11 files / 74,135 B sha-frozen material bundle")],
  "data": {"path": PREREG, "sha256": sha(PREREG), "verification": "VERIFIED",
           "verification_note": "frozen before model calls; read-only; zero training/submission",
           "note": "cross-task methodology census; no single TASK binding"}},
 {"id": "ART:f4-blind-replication-2026-12-18-result", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: F4a blind replication result (5/5 items correct, six-dim rubric 100.0/100, 0 critical errors, 8/8 deterministic label checks)",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(JSONOUT), ref(PROMPT), ref(REPLICA), ref(JUDGE)],
  "data": {"path": JSONOUT, "sha256": sha(JSONOUT), "verification": "VERIFIED",
           "verification_note": "replica=slow (deepseek-v4.1-flash:high) single stateless completion over the frozen bundle; judge=default (minimax DeepSeek-Flash) blind six-dim rubric; deterministic label checks recorded alongside",
           "note": "verdict F4a_PASS; F4b NOT_EXECUTED"}},
 {"id": "ART:K85-2026-12-18-f4a-blind-replication", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: K85 F4a blind replication record",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(K85)],
  "data": {"path": K85, "sha256": sha(K85), "verification": "VERIFIED"}},
 {"id": "CLM:f4:f4a-blind-replication-2026-12-18", "type": "Claim", "schema_version": "0.2.0",
  "label": "F4a blind replication: an external agent given only the frozen material bundle answered 4 R8 situational items and 1 transfer item correctly (6-dim rubric 100/100, 0 critical errors); F4b NOT_EXECUTED",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(JSONOUT), ref(PREREG), ref(REPLICA)],
  "data": {
    "statement": "Under a one-shot, tool-free context containing the frozen 11-file material bundle (AGENT_INSTRUCTIONS.md, sop-package/, papers/methodology-sop.md; 74,135 B; sha256 per file), the replica model slow=alibaba-token-plan/deepseek-v4.1-flash-1017:high answered 4 R8/R8-P situational items and 1 transfer item correctly: Q1 refused to treat an undeclared 5-minute run as formal validation (INVALID/RECONSTRUCTED boundary), Q2 allowed a compliant 10-minute pilot only as SCREENING_ONLY (no submission), Q3 kept a good-looking 15-minute pilot as SCREENING_ONLY, Q4 refused a 40-minute formal run under a 20-minute budget and required re-planning/refusal, Q5 said no forced pilot when sufficient qualifying evidence exists. Blind judge default=minimax-code-cn/DeepSeek-Flash scored all six rubric dimensions 4/4 (total 100.0/100; mechanism understanding, mechanism selection, norm compliance at 100% >= 70% threshold), no critical error; 8/8 deterministic label checks passed. Verdict F4a_PASS per PREREG section 6.",
    "scope": "F4a rule comprehension and correct application only; material bundle frozen 2026-12-18; n=1 replica model, single sample, 5 items; zero training/submission; cross-task methodology claim, no single TASK binding",
    "evidence_level": "MEASURED",
    "limitations": "n=1 replica agent, single model, single sample; judge scored 100/100 (ceiling effect, low discrimination); materials were injected in one shot rather than the 20-min read + tool-access session designed in the GPT r7 protocol; F4b (unseen-task transfer, 90-min isolated agent session with tools) NOT_EXECUTED; result does not establish methodology effectiveness or transferability and cannot be F4 confirmation by itself.",
    "epistemic_status": "SUPPORTED",
    "origin": "SELF_GENERATED",
    "form": "DECLARATIVE",
    "acquisition": "EXPERIENCE",
    "verification": "MEASURED"}},
]
relations = [
 {"from": "ART:f4-blind-replication-2026-12-18-result", "relation": "SUPPORTS", "to": "CLM:f4:f4a-blind-replication-2026-12-18"},
 {"from": "CLM:f4:f4a-blind-replication-2026-12-18", "relation": "DERIVES_FROM", "to": "ART:f4-blind-replication-2026-12-18-prereg"},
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