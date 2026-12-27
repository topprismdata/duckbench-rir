import json, numpy as np, os
E="/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/experiments/mamas-brood-rl3-2026-12-26"
HOME="/tmp/gate-iso-home/runs"

def load_old(rid):
    d=json.load(open(f"{HOME}/{rid}/run.json"))
    out={}
    for ep in d['match']['episodes']:
        out.setdefault(ep['seed'], []).append(1 if ep['winner']=='a' else 0)
    return out

def load_new(path):
    d=json.load(open(path))
    out={}
    for r in d['rounds']:
        out.setdefault(r['seed'], []).append(1 if r['result']=='W' else 0)
    return out

OLD = {
 'd0': {'cal_easy':'20261226-200309-cc41fc','cal_hard':'20261226-200345-a7f409','conf_easy':'20261226-200335-0cda6e','conf_hard':'20261226-200402-55cb81'},
 'd1': {'cal_easy':'20261226-200155-f15c76','cal_hard':'20261226-200237-118b42','conf_easy':'20261226-200226-7d3fdd','conf_hard':'20261226-200256-beca73'},
 'c0': {'cal_easy':'20261226-195834-2331ee','cal_hard':'20261226-195911-d61b76','conf_easy':'20261226-195901-0e26ef','conf_hard':'20261226-195930-e797bb'},
 'c1': {'cal_easy':'20261226-195945-82e4b7','cal_hard':'20261226-200025-69382a','conf_easy':'20261226-200014-a3ce1d','conf_hard':'20261226-200046-dd2367'},
}
data={}
for arm,cells in OLD.items():
    for cell,rid in cells.items():
        data[(arm,cell)]=load_old(rid)
for pool in ('cal','conf'):
    for tier in ('easy','hard'):
        data[('c0b',f'{pool}_{tier}')]=load_new(f"{E}/deconf-gates/subject-{pool}-{tier}.json")
        data[('r2',f'{pool}_{tier}')]=load_new(f"{E}/deconf-gates/r2-{pool}-{tier}.json")

def rate(d): return sum(sum(v) for v in d.values())/sum(len(v) for v in d.values())
print("=== aggregates (verify vs recorded) ===")
for arm in ['d0','d1','c0','c1','c0b','r2']:
    print(arm, {c: f"{rate(data[(arm,c)]):.3f} (n={sum(len(v) for v in data[(arm,c)].values())})" for c in ['cal_easy','conf_easy','cal_hard','conf_hard']})

def paired(a,b,cell,B=10000,seed=20261227):
    da,db=data[(a,cell)],data[(b,cell)]
    seeds=sorted(set(da)&set(db))
    x=np.array([np.mean(da[s])-np.mean(db[s]) for s in seeds])
    rng=np.random.default_rng(seed)
    means=np.array([x[rng.integers(0,len(x),len(x))].mean() for _ in range(B)])
    return x.mean(), np.percentile(means,2.5), np.percentile(means,97.5), len(seeds)

print("\n=== paired seed-cluster bootstrap (rng=20261227, B=10000) ===")
tests=[('c1','c0b','conf_easy'),('c1','c0b','cal_easy'),('c0b','c0','conf_easy'),('c0b','c0','cal_easy'),
       ('c0b','r2','conf_easy'),('c0b','r2','cal_easy'),
       ('c0b','d0','conf_easy'),('c0b','d1','conf_easy'),
       ('c1','c0b','conf_hard'),('c0b','c0','conf_hard'),('c0b','r2','conf_hard'),
       ('c0b','d0','conf_hard'),('c0b','d1','conf_hard'),
       ('c1','c0b','cal_hard'),('c0b','c0','cal_hard'),('c0b','r2','cal_hard')]
for a,b,cell in tests:
    m,lo,hi,n=paired(a,b,cell)
    print(f"{a} - {b}  {cell}: delta {100*m:+.1f}pp  95% CI [{100*lo:+.1f}, {100*hi:+.1f}]  {'SIG' if lo>0 or hi<0 else 'ns'}  (seeds={n})")
