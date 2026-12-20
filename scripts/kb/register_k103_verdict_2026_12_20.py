#!/usr/bin/env python3
"""Register SPRINT-P15-CLOSE-1 GPT verdict (append-only)."""
import hashlib, json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer
NOW = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")
V = "kb/external/sprint-p15-closeout-gpt-verdict-raw-2026-12-20.md"
K103 = "kb/K103-2026-12-20-sprint-p15-official-1.md"
P = "duck-rl/docs/sprint-p15-gpt-consult-packet-v1-2026-12-20.md"
def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def ref(p): return {"kind":"REPOSITORY_FILE","path":p,"sha256":sha(p),"verification":"VERIFIED"}
def base(eid,typ,label,refs,data):
    return {"id":eid,"type":typ,"schema_version":"0.2.0","label":label,"recorded_at":NOW,"created_by":"agent","origin":"CAMPAIGN","source_refs":refs,"data":data}
ents=[
 base("ART:sprint-p15-closeout-gpt-verdict-raw-2026-12-20","EvidenceArtifact","raw evidence: SPRINT-P15-CLOSE-1 GPT verdict raw text (2026-12-20)",
   [ref(V),ref(P),ref(K103)],
   {"path":V,"sha256":sha(V),"verification":"VERIFIED","verification_note":"verbatim from relay session https://chatgpt.com/c/6b250ca2-6b74-83ea-be08-ca8a1662c486; marker SPRINT-P15-CLOSE-1; 6876 bytes"}),
 base("CLM:sprint:p15-gpt-verdict-confirm-2026-12-20","Claim",
   "SPRINT-P15-CLOSE-1 verdict CONFIRM: p15 closes the sprint continuation chain at #1; p16 HOLD; PPO-step marginal return OPEN",
   [ref(V),ref(K103)],
   {"statement":"GPT closeout SPRINT-P15-CLOSE-1: CONFIRM. Competition target ACHIEVED (#1 2.165089 s, 24/24); training chain CLOSED_AT_P15; p16 execution authorization HOLD; more-PPO-steps stable marginal return OPEN. Keep model/optimizer state and assembly (APPROVE); additional official submission NOT_NEEDED. p16 may be discussed only if one of: board lead lost, explicit mechanism-based new hypothesis, independent eval panel + new training authorization; none auto-authorizes training. REQUIRED: fix the 20 historical evidence-ref drifts as OPEN_INTEGRITY_DEBT independently, restoring historical version bindings; do NOT bulk-replace hashes to manufacture surface consistency.",
    "scope":"Sprint v6 p15 closeout; sprint continuation chain p9-p15",
    "evidence_level":"CROSS_MODEL_CHALLENGED",
    "limitations":"COI: verdict based on submitted summary, not raw artifact recomputation. Panel reuse 8-39/40-71. Board lead margin small (4.07 ms over #2)."}),
 base("OBS:sprint:p15-open-integrity-debt-2026-12-20","Observation",
   "20 historical evidence-ref hash drifts recorded as OPEN_INTEGRITY_DEBT; remediation is independent, no bulk hash replacement",
   [ref(V),ref(K103)],
   {"statement":"SPRINT-P15-CLOSE-1 requires fixing the 20 historical evidence-ref hash drifts (K92-registered entities pointing at RESULTS.md sha 964da850... before the p15 result section was appended; current 8314bd3b...). Recorded as OPEN_INTEGRITY_DEBT; remediation must restore historical version evidence bindings independently; bulk-replacing hashes to manufacture surface consistency is forbidden. Current policy: refresh_refs.py reports drift and does not heal.",
    "observed_at":NOW,"source_refs":[V,K103]}),
]
rels=[
 {"from":"ART:sprint-p15-closeout-gpt-verdict-raw-2026-12-20","relation":"SUPPORTS","to":"CLM:sprint:p15-gpt-verdict-confirm-2026-12-20"},
 {"from":"ART:sprint-p15-closeout-gpt-verdict-raw-2026-12-20","relation":"SUPPORTS","to":"OBS:sprint:p15-open-integrity-debt-2026-12-20"},
 {"from":"ART:sprint-p15-closeout-gpt-verdict-raw-2026-12-20","relation":"REVISES","to":"ART:K103-2026-12-20-sprint-p15-official-1"},
 {"from":"CLM:sprint:p15-gpt-verdict-confirm-2026-12-20","relation":"SUPPORTS","to":"ATT:sprint:p15-finish-cont"},
]
ids=set()
for name in ("domain","assets","experiments","evaluations","knowledge","learning"):
    p=KB/f"{name}.jsonl"
    if p.exists():
        with open(p,"rb") as fh:
            for raw in fh:
                if b'"id"' in raw[:40]:
                    try: ids.add(factlayer.loads_line(raw)["id"])
                    except Exception: pass
miss=[e for e in ents if e["id"] not in ids]
with open(KB/"knowledge.jsonl","a",encoding="utf-8") as fh:
    for e in miss: fh.write(json.dumps(e,ensure_ascii=False)+"\n")
rp=KB/"relations.jsonl"; lines=rp.read_text().splitlines()
seen={(json.loads(l)["from"],json.loads(l)["relation"],json.loads(l)["to"]) for l in lines if l.strip()}
added=0
for r in rels:
    k=(r["from"],r["relation"],r["to"])
    if k not in seen: lines.append(json.dumps(r,ensure_ascii=False)); seen.add(k); added+=1
rp.write_text("\n".join(lines)+"\n")
print("appended",len(miss),"entities, +",added,"relations")
