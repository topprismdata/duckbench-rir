#!/usr/bin/env python3
"""Paired board-score comparison of panel maps (384 seeds, 16 chunks x 24).
usage: panelcmp.py <ref_map.json> <label>=<map.json> [<label>=<map.json> ...]"""
import json, sys, numpy as np
def load(p):
    d=json.load(open(p)); return {int(k):v for k,v in d.items()}
def board(t):
    s=np.sort(np.asarray(t,float)); return float(s[:12].mean())
def stats(cand, base, label):
    common=sorted(set(cand)&set(base))
    if len(common)!=384: print(f"  !! {label}: only {len(common)} common seeds")
    CH=24; per=[]; ranks=[]
    for i in range(0,len(common)-CH+1,CH):
        ss=common[i:i+CH]
        b=[base[s]['t'] for s in ss]; c=[cand[s]['t'] for s in ss]
        per.append(board(c)-board(b))
        rb=np.argsort(np.argsort(b)); rc=np.argsort(np.argsort(c)); ranks.append(float(np.mean(rc-rb)))
    d=np.array(per); sd=np.array([cand[s]['t']-base[s]['t'] for s in common])
    rng=np.random.default_rng(0); bs=[rng.choice(d,len(d),replace=True).mean() for _ in range(10000)]
    lo,hi=np.percentile(bs,[2.5,97.5])
    bb=board([base[s]['t'] for s in common]); bc=board([cand[s]['t'] for s in common])
    falls_c=sum(cand[s].get('falls',0) for s in common); falls_b=sum(base[s].get('falls',0) for s in common)
    nf=sum(1 for s in common if not cand[s].get('fin',True))
    sig = 'SIG' if hi<0 else ('WORSE' if lo>0 else 'CI-crosses-0')
    print(f"  {label:22} board {bc:.3f} (ref {bb:.3f}) d={np.median(d)*1000:+.1f}ms mean={d.mean()*1000:+.1f}ms "
          f"CI[{lo*1000:+.1f},{hi*1000:+.1f}] {sig} | per-seed med {np.median(sd)*1000:+.1f}ms "
          f"IQR[{np.percentile(sd,25)*1000:+.1f},{np.percentile(sd,75)*1000:+.1f}] "
          f"| chunks better {(d<0).sum()}/16 | falls {falls_c} (ref {falls_b}) | unfinished {nf}")
    return dict(label=label, board=bc, ref_board=bb, med=float(np.median(d)), lo=float(lo), hi=float(hi),
                per_seed_med=float(np.median(sd)), falls=falls_c, unfinished=nf)
ref=load(sys.argv[1]); print(f"reference: {sys.argv[1]} n={len(ref)} board={board([ref[s]['t'] for s in ref]):.3f}")
rows=[]
for a in sys.argv[2:]:
    lbl,path=a.split("=",1); m=load(path)
    rows.append(stats(m,ref,lbl))
