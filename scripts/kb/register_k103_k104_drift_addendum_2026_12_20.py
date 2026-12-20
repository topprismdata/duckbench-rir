#!/usr/bin/env python3
"""Append-only: record version-binding map for post-registration append drifts on K103/K104 (2026-12-20)."""
import hashlib, json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer
NOW = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")
def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def ref(p): return {"kind":"REPOSITORY_FILE","path":p,"sha256":sha(p),"verification":"VERIFIED"}
def base(eid,typ,label,refs,data):
    return {"id":eid,"type":typ,"schema_version":"0.2.0","label":label,"recorded_at":NOW,"created_by":"agent","origin":"CAMPAIGN","source_refs":refs,"data":data}
ents=[
 base("OBS:sprint:p15-k103-version-binding-2026-12-20","Observation",
   "Version-binding map: K103/K104/RESULTS post-registration appends drifted 9 refs; each old hash maps to a git commit, no bulk re-anchor",
   [ref("kb/K103-2026-12-20-sprint-p15-official-1.md"),ref("kb/K104-2026-12-20-sumo-r5-closeout.md"),ref("experiments/sumo-2026-12-20/RESULTS.md")],
   {"statement":"After K103/K104 registration (commit 6ac2a18) the docs were appended (GPT verdict sections + §7 addenda), so 9 refs recorded by K103/K104 entities now drift from current bytes. Mapping: K103 doc e778f5f7f0 (commit 6ac2a18/6087cd0) -> 86fc888ae4 (commit 8cf65e0, current); K104 doc f15194b099 (6ac2a18/6087cd0) -> bcb82f0dff (8cf65e0, current); RESULTS.md 0074b454b3 (6ac2a18) -> 398aa5b0141a (6087cd0 numeric fix) -> 3858e36b7c (8cf65e0, current). Per SPRINT-P15-CLOSE-1 / policy, old hashes are NOT bulk-replaced: they bind to their historical git commit; new entities reference current bytes.",
    "observed_at":NOW,"source_refs":["kb/K103-2026-12-20-sprint-p15-official-1.md","kb/K104-2026-12-20-sumo-r5-closeout.md","experiments/sumo-2026-12-20/RESULTS.md"]}),
]
rels=[
 {"from":"OBS:sprint:p15-k103-version-binding-2026-12-20","relation":"SUPPORTS","to":"OBS:sprint:p15-open-integrity-debt-2026-12-20"},
 {"from":"OBS:sprint:p15-k103-version-binding-2026-12-20","relation":"SUPPORTS","to":"ART:K103-2026-12-20-sprint-p15-official-1"},
 {"from":"OBS:sprint:p15-k103-version-binding-2026-12-20","relation":"SUPPORTS","to":"ART:K104-2026-12-20-sumo-r5-closeout"},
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
