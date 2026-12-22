import json, hashlib, os
ROOT=os.path.expanduser("~/.omp/wt/graph-decisions-duckbench-rir-e09-launch")
KB=os.path.join(ROOT,"kb/data")
k114=os.path.join(ROOT,"kb/K114-2026-12-21-mamas-brood-herding-recon.md")
sha=hashlib.sha256(open(k114,'rb').read()).hexdigest()
ref={"kind":"REPOSITORY_FILE","path":"kb/K114-2026-12-21-mamas-brood-herding-recon.md","sha256":sha,"verification":"VERIFIED"}
base=lambda i,t,l,d:{"id":i,"type":t,"schema_version":"0.1.0","label":l,"recorded_at":"2026-12-21T16:00:00Z","created_by":"agent","origin":"NATIVE","source_refs":[ref],"data":d}
now=lambda i,t,l,d:base(i,t,l,d)
ent=[
 now("TASK:duckbench:mamas-brood:v2","Task","mamas-brood v2",{"challenge_key":"mamas-brood","task_version":"v2","objective":"first to lead 4/7 ducklings into own nest wins the round; at 60 s more home wins; level = both lose","task_mode":"duel"}),
 now("HYP:B1","Hypothesis","Brood v7 program-first closes the discipline gap",{"statement":"v7(全速race/凑队拖线0.18/稳定状态机) 在 G4 duel 对现役 house-hard baseline(win-rate>=60%) 与 G1 8/8 过门","prediction":"G4>=60% 且 G1=8/8","falsifier":"速度段归因(race/tow占比>50%)触发 route B 后仍不过 G4，或 duel <=现役","status":"OPEN","opened_at":"2026-12-21T16:00:00Z"}),
 now("HYP:B2","Hypothesis","Rival 20cm tail-snatch stealing is a primary threat",{"statement":"对手利用 20cm 偷尾机制构成主要失分来源","prediction":"replay 中可观测对手偷取事件","falsifier":"3 场 replay 无对手偷取事件则降级，v2 不做反偷","status":"OPEN","opened_at":"2026-12-21T16:00:00Z"}),
 now("LIT:B1","LiteratureSource","Solving the shepherding problem (RS Interface 2014)",{"url":"https://royalsocietypublishing.org/rsif/article/11/100/20140719/35292","finding":"collect/drive 双模式自适应切换启发式","relevance":"对应 brood 的 seek(捡散鸭)/tow(拖线回家) 模式划分"}),
 now("LIT:B2","LiteratureSource","Planning-assisted autonomous shepherding (arXiv 2301.10363)",{"url":"https://arxiv.org/pdf/2301.10363","finding":"shepherding 建模为 TSP + 模式切换","relevance":"多只散鸭拾取顺序=最近邻序"}),
 now("LIT:B3","LiteratureSource","Multi-robot item delivery and foraging (MDPI Robotics 2015)",{"url":"https://www.mdpi.com/2218-6581/4/3/365","finding":"collect-and-deliver 循环与容量约束","relevance":"容量=队列、交付=nest 的循环结构"}),
]
# uniqueness check
def ids(path):
    out=set()
    if not os.path.exists(path): return out
    for line in open(path):
        line=line.strip()
        if not line: continue
        try: out.add(json.loads(line)["id"])
        except Exception: pass
    return out
dom=os.path.join(KB,"domain.jsonl"); kn=os.path.join(KB,"knowledge.jsonl")
have_d, have_k = ids(dom), ids(kn)
new_d=[e for e in ent if e["id"] not in have_d and e["type"]=="Task"]
new_k=[e for e in ent if e["id"] not in have_k and e["type"]!="Task"]
before_k=sum(1 for _ in open(kn)) if os.path.exists(kn) else 0
with open(dom,"a") as f:
    for e in new_d: f.write(json.dumps(e,ensure_ascii=False)+"\n")
with open(kn,"a") as f:
    for e in new_k: f.write(json.dumps(e,ensure_ascii=False)+"\n")
# validate
for path,exp in ((dom,len(new_d)),(kn,len(new_k))):
    n=0; seen=set()
    for line in open(path):
        line=line.strip()
        if not line: continue
        d=json.loads(line); n+=1
        assert d["id"] not in seen, f"dup {d['id']}"
        seen.add(d["id"])
    print(path.split('/')[-1], "lines:", n, "appended:", exp, "unique-ids OK")
print("K114 sha256[:12]:", sha[:12])
