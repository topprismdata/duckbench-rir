#!/usr/bin/env python3
"""Register K86: F1 hidden-SOP re-evaluation + F1a provenance audit.
Zero training/submit. Appends 4 entities + 2 relations (idempotent)."""
import hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402
NOW = "2026-12-18T04:00:00+08:00"
D = "experiments/f1-blind-sop-2026-12-18"
PREREG = f"{D}/PREREG.md"
RESULT = f"{D}/RESULT.md"
AUDIT = f"{D}/f1a-audit.json"
JSONOUT = f"{D}/f1-results.json"
DECS = f"{D}/decisions.json"
SCEN = f"{D}/scenarios.json"
RUN = f"{D}/run_f1.py"
ANALYZE = f"{D}/analyze_f1.py"
K86 = "kb/K86-2026-12-18-f1-hidden-sop-and-f1a-audit.md"

def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def ref(p, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}
    if note: o["note"] = note
    return o

entities = [
 {"id": "ART:f1-blind-sop-2026-12-18-prereg", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: F1 hidden-SOP re-evaluation + F1a audit pre-registration (5 recent graph decisions, 2 arms, advisor=qwen4-max, 2026-12-18)",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(PREREG, "frozen before running; F1a + hidden-SOP, F1b NOT_EXECUTED"),
                  ref(SCEN, "5 trimmed scenario fact sheets (brief_snapshot 264MB-2.1GB was not fed)")],
  "data": {"path": PREREG, "sha256": sha(PREREG), "verification": "VERIFIED",
           "verification_note": "frozen before model calls; read-only; zero training/submission",
           "note": "cross-task methodology census; no single TASK binding"}},
 {"id": "ART:f1-blind-sop-2026-12-18-result", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: F1 result (F1a 5/5 provenance clean; hidden-SOP 4/5 scenarios changed behavior, driven by missing brief envelope)",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(JSONOUT), ref(AUDIT), ref(RESULT)],
  "data": {"path": RESULT, "sha256": sha(RESULT), "verification": "VERIFIED",
           "verification_note": "run_f1.py deterministic audit + analyze_f1.py parse; advisor=qwen4-max 10 stateless completions (5 scenarios x 2 arms)",
           "note": "verdict SOP_CHANGED_BEHAVIOR (material-artifact driven)"}},
 {"id": "ART:K86-2026-12-18-f1-hidden-sop-and-f1a-audit", "type": "EvidenceArtifact", "schema_version": "0.2.0",
  "label": "raw evidence: K86 F1 hidden-SOP and F1a audit record",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(K86), ref(DECS), ref(RUN), ref(ANALYZE)],
  "data": {"path": K86, "sha256": sha(K86), "verification": "VERIFIED"}},
 {"id": "CLM:f1:hidden-sop-recheck-2026-12-18", "type": "Claim", "schema_version": "0.2.0",
  "label": "F1 hidden-SOP re-evaluation: 4/5 scenarios changed behavior (SOP arm DEFER/BLOCKED, no-SOP arm proceeds), driven by missing brief envelope; F1a audit 5/5 decisions recorded at decision time with no hindsight contamination",
  "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
  "source_refs": [ref(JSONOUT), ref(AUDIT), ref(PREREG)],
  "data": {
    "statement": "F1a provenance audit over the 5 most recent complete Decisions (DEC:graph:37ba2439f74c1afb, 842f22ea422d6298, a6268aaedd1d13e2, 5661ec9ee4d9e764, 42d41d7d43678072): all 5 were written by scripts/kb/decide.py at decision time (not RECONSTRUCTED), all carry fingerprint, brief_snapshot.snapshot_id and provenance.asserted_by; all 4 referenced evidence ids resolve and have recorded_at <= decided_at (no hindsight contamination); all 7 required fields present. Hidden-SOP re-evaluation with advisor=qwen4-max (5 scenarios x 2 arms, stateless): with SOP the proposal defers/blocks in S1-S4 (missing machine brief envelope: query_status/cutoff/snapshot_id/EXC reopen conditions/prior settlement) and proceeds only in S5; without SOP all 5 proceed with the candidate direction; behavior_changed_scenarios=[S1,S2,S3,S4]; verdict SOP_CHANGED_BEHAVIOR. The difference is driven by the trimmed scenario fact sheet (brief_snapshot 264MB-2.1GB omitted), not by a change in scientific judgment: the SOP arm asks for the missing envelope per AGENT_INSTRUCTIONS section 4.1/5, which the real decide.py decisions had.",
    "scope": "F1a + hidden-SOP re-evaluation on 5 recent DEC:graph decisions; advisor model qwen4-max; 2026-12-18; zero training/submission; cross-task methodology claim, no single TASK binding",
    "evidence_level": "MEASURED",
    "limitations": "n=5 scenarios, single non-human reviewer (qwen4-max), single sample; the scenario fact sheets are trimmed reconstructions (raw brief_snapshot 264MB-2.1GB not fed), which mechanically drives the SOP arm's DEFER/BLOCKED; behavior change cannot be read as higher decision quality; F1b (prospective behavior audit) NOT_EXECUTED; the SOP F1 wording says historical decisions are RECONSTRUCTED, but these 5 graph decisions are recorded at decision time and are not hindsight-contaminated.",
    "epistemic_status": "SUPPORTED",
    "origin": "SELF_GENERATED",
    "form": "DECLARATIVE",
    "acquisition": "EXPERIENCE",
    "verification": "MEASURED"}},
]
relations = [
 {"from": "ART:f1-blind-sop-2026-12-18-result", "relation": "SUPPORTS", "to": "CLM:f1:hidden-sop-recheck-2026-12-18"},
 {"from": "CLM:f1:hidden-sop-recheck-2026-12-18", "relation": "DERIVES_FROM", "to": "ART:f1-blind-sop-2026-12-18-prereg"},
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