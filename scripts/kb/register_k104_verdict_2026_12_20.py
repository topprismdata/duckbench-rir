#!/usr/bin/env python3
"""Register SUMO-R5-CLOSE-1 GPT verdict + K104 revisions (append-only)."""
import hashlib, json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer
NOW = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")
V = "kb/external/sumo-r5-closeout-gpt-verdict-raw-2026-12-20.md"
K104 = "kb/K104-2026-12-20-sumo-r5-closeout.md"
P = "duck-rl/docs/sumo-r5-closeout-gpt-consult-packet-v1-2026-12-20.md"
def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def ref(p): return {"kind":"REPOSITORY_FILE","path":p,"sha256":sha(p),"verification":"VERIFIED"}
def base(eid,typ,label,refs,data):
    return {"id":eid,"type":typ,"schema_version":"0.2.0","label":label,"recorded_at":NOW,"created_by":"agent","origin":"CAMPAIGN","source_refs":refs,"data":data}
ents=[
 base("ART:sumo-r5-closeout-gpt-verdict-raw-2026-12-20","EvidenceArtifact","raw evidence: SUMO-R5-CLOSE-1 GPT verdict raw text (2026-12-20)",
   [ref(V),ref(P),ref(K104)],
   {"path":V,"sha256":sha(V),"verification":"VERIFIED","verification_note":"verbatim from relay session https://chatgpt.com/c/6b270bf9-ba38-83e8-b8d2-e3c9953e8df3; marker SUMO-R5-CLOSE-1; 30175 bytes"}),
 base("CLM:sumo:r5-gpt-verdict-close-with-open-hypothesis-2026-12-20","Claim",
   "SUMO-R5-CLOSE-1 verdict CLOSE_WITH_OPEN_HYPOTHESIS: R5 closed, FINAL untouched, raw-host shows clearly adverse descriptive results though formal research criterion NOT_EVALUABLE",
   [ref(V),ref(K104)],
   {"statement":"GPT closeout verdict SUMO-R5-CLOSE-1: CLOSE_WITH_OPEN_HYPOTHESIS. R5 closed: no FINAL, no submission, no further training; keep ba60, training HOLD. Revises the research framing: the raw-host recipe was actually tested and showed clearly adverse descriptive results (R1 camper 77 vs CTRL 109; fewer falls 6 vs 13 but 24 fewer win rounds and 16 more draws, -32 hp), though the formal preregistered research criterion is NOT_EVALUABLE due to anomalies. NOT_EVALUABLE does not equal no information. Same wall-clock is not same training amount (CTRL 28.52M vs R1 24.08M steps, -15.57%). R6 must not reopen merely because both panels miss by 4 hp; only existing-artifact offline diagnostics allowed (P0/P1/P2 list in verdict 5.2). Potential R6 mechanism hypothesis (not approved): restore push node's explicit forward command under frozen raw host/route/reward/budget.",
    "scope":"Sumo HE R5 closeout; sumo v3; one round",
    "evidence_level":"CROSS_MODEL_CHALLENGED",
    "limitations":"COI: verdict based on submitted summary, not independent raw artifact audit; no new training/sim/submission."}),
 base("OBS:sumo:r5-verdict-revision-2026-12-20","Observation",
   "Adopt SUMO-R5-CLOSE-1 revision: NOT_EVALUABLE is formal criterion only; descriptive observation R1 vs CTRL camper -32 hp (fewer falls, fewer wins, more draws) is adverse",
   [ref(V),ref(K104)],
   {"statement":"Adopts the GPT revision: formal research criterion NOT_EVALUABLE (anomalies) stands; the descriptive comparison CTRL vs R1 camper is recorded as clearly adverse to R1 (R1 77 hp vs CTRL 109 hp; falls 6 vs 13; w-l-d 26-21-25 vs 50-13-9), and equal wall-clock gave R1 15.57% fewer steps. K104 section 2 wording 'NOT_EVALUABLE (not raw-host degradation)' is superseded by K104 section 7.",
    "observed_at":NOW,"source_refs":[V,K104]}),
]
rels=[
 {"from":"ART:sumo-r5-closeout-gpt-verdict-raw-2026-12-20","relation":"SUPPORTS","to":"CLM:sumo:r5-gpt-verdict-close-with-open-hypothesis-2026-12-20"},
 {"from":"ART:sumo-r5-closeout-gpt-verdict-raw-2026-12-20","relation":"SUPPORTS","to":"OBS:sumo:r5-verdict-revision-2026-12-20"},
 {"from":"ART:sumo-r5-closeout-gpt-verdict-raw-2026-12-20","relation":"REVISES","to":"ART:K104-2026-12-20-sumo-r5-closeout"},
 {"from":"CLM:sumo:r5-gpt-verdict-close-with-open-hypothesis-2026-12-20","relation":"REVISES","to":"CLM:sumo:r5-research-not-evaluable-2026-12-20"},
 {"from":"OBS:sumo:r5-verdict-revision-2026-12-20","relation":"REVISES","to":"OBS:sumo:r5-selection-outcome-2026-12-20"},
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
