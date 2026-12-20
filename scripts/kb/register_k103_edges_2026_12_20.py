#!/usr/bin/env python3
"""K103 graph closure: p15 hypothesis outcome claim + supersession/link edges (append-only)."""
import hashlib, json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer
NOW = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")
K103 = "kb/K103-2026-12-20-sprint-p15-official-1.md"
V = "kb/external/sprint-p15-closeout-gpt-verdict-raw-2026-12-20.md"
P = "experiments/seesaw-rl-2026-12-19/attempt_h777dr76ypoo.official.json"
def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def ref(p): return {"kind":"REPOSITORY_FILE","path":p,"sha256":sha(p),"verification":"VERIFIED"}
def base(eid,typ,label,refs,data):
    return {"id":eid,"type":typ,"schema_version":"0.2.0","label":label,"recorded_at":NOW,"created_by":"agent","origin":"CAMPAIGN","source_refs":refs,"data":data}
ents=[
 base("CLM:sprint:p15-continuation-confirmed-2026-12-20","Claim",
   "Sprint p15 continuation hypothesis confirmed at dose: more PPO steps (45 min resume) beat p14 on both frozen panels and reached #1",
   [ref(P),ref(K103),ref(V)],
   {"statement":"HYP:sprint:p15-continuation prediction met: p15-finish-cont (45 min --resume p14 last.pt) beat deployed p14 on both frozen reused panels (8-39 -5.10 ms CI [-8.31,-4.28]; 40-71 -5.49 ms CI [-7.18,-4.83]; DNF 0) and official attempt h777dr76ypoo scored 2.1650885 s, 24/24, rank 1 of 12. Scope: one dose (45 min), reused panels, official hidden 24 seeds; stable marginal return of more PPO steps remains OPEN (SPRINT-P15-CLOSE-1).",
    "scope":"Sprint v6 p15-finish-cont single arm vs deployed p14 assembled; 45 min continuation dose",
    "evidence_level":"MEASURED",
    "limitations":"reused panels 8-39/40-71; single training seed; official board margin 4.07 ms over #2; more-steps stable return OPEN."}),
]
rels=[
 {"from":"CLM:sprint:p15-continuation-confirmed-2026-12-20","relation":"SUPPORTS","to":"HYP:sprint:p15-continuation"},
 {"from":"ATT:sprint:p15-finish-cont","relation":"SUPPORTS","to":"CLM:sprint:p15-continuation-confirmed-2026-12-20"},
 {"from":"RES:sprint:p15:official","relation":"SUPPORTS","to":"CLM:sprint:p15-continuation-confirmed-2026-12-20"},
 {"from":"EXP:sprint:p15-closeout","relation":"SUPERSEDES","to":"EXP:sprint:p15-finish-cont"},
 {"from":"LB:sprint:2026-12-20-p15","relation":"SUPERSEDES","to":"LB:sprint:2026-12-20"},
 {"from":"LB:sprint:2026-12-20-p15","relation":"SUPPORTS","to":"CLM:sprint:p15-continuation-confirmed-2026-12-20"},
 {"from":"OBS:sprint:p15-k92-drift-2026-12-20","relation":"REVISES","to":"ART:K92-2026-12-20-sprint-p9-p14-and-seesaw-rl"},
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
