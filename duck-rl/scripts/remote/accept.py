#!/usr/bin/env python3
"""Paired acceptance: candidate vs baseline over seeds 472-855 (16 chunks x 24 seeds).
usage: accept.py <candidate_dir_of_jsons> <base_472_855.json>"""
import json, glob, sys, numpy as np
def load_dir(d):
    rows={}
    for f in glob.glob(f"{d}/**/*.json", recursive=True):
        for r in json.load(open(f, encoding='utf-8-sig')).get('seeds', []):
            rows[int(r['seed'])]=float(r['result'])
    return rows
def load_map(p): return {int(k):v['t'] for k,v in json.load(open(p)).items()}
cand = load_dir(sys.argv[1]) if not sys.argv[1].endswith('.json') else load_map(sys.argv[1])
base = load_map(sys.argv[2])
common = sorted(set(cand) & set(base))
assert len(common)==len(cand)==len(base), f"populations differ: cand {len(cand)} base {len(base)} common {len(common)}"
print(f"paired seeds: {len(common)} (must be 384)")
CH=24
def board(times):            # official rule: mean of best 12
    s=np.sort(np.asarray(times,float)); return float(s[:12].mean())
per=[]; ranks=[]
for i in range(0,len(common),CH):
    ss=common[i:i+CH]
    b=[base[s] for s in ss]; c=[cand[s] for s in ss]
    per.append((ss[0], board(b), board(c), board(c)-board(b)))
    rb=np.argsort(np.argsort(b)); rc=np.argsort(np.argsort(c))
    ranks.append(float(np.mean(rc-rb)))
d=np.array([p[3] for p in per]); seed_d=np.array([cand[s]-base[s] for s in common])
rng=np.random.default_rng(0); bs=[rng.choice(d,len(d),replace=True).mean() for _ in range(10000)]
lo,hi=np.percentile(bs,[2.5,97.5])
print(f"chunk board-score delta (cand-base): median {np.median(d)*1000:+.1f} ms  mean {d.mean()*1000:+.1f} ms")
print(f"bootstrap CI over {len(d)} chunks: [{lo*1000:+.1f}, {hi*1000:+.1f}] ms  ->  {'SIGNIFICANT' if hi<0 else ('SIGNIFICANTLY WORSE' if lo>0 else 'CI crosses 0 = NO EVIDENCE')}")
print(f"per-seed delta: median {np.median(seed_d)*1000:+.1f} ms  IQR [{np.percentile(seed_d,25)*1000:+.1f}, {np.percentile(seed_d,75)*1000:+.1f}] ms  worse on {(seed_d>0).sum()}/{len(seed_d)} seeds")
print(f"mean rank shift (0=identical ordering): {np.mean(ranks):+.2f} ranks")
print(f"chunks improved: {(d<0).sum()}/{len(d)}")
