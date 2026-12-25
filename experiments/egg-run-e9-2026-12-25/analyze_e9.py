#!/usr/bin/env python3
"""E9 staged analysis: --stage screen (selection rule only) or --stage confirm (E8 criteria, ONE read).

Chunk-glob aware: merges all probe/<stage>/metrics/<arm>_*.json files per arm (sorted)."""
import argparse, json, numpy as np
from pathlib import Path
E9=Path(__file__).resolve().parent
TAU=4.65; BOOT_N=10000

def load(stage, arm):
    eps=[]
    for f in sorted((E9/'probe'/stage/'metrics').glob(f'{arm}_*.json')):
        eps+=json.load(open(f))['runs'][0]['episodes']
    return eps

def seed_stat(eps, fn):
    by={}
    for e in eps: by.setdefault(int(e['seed']),[]).append(float(fn(e)))
    return {s:float(np.mean(v)) for s,v in by.items()}

def paired_boot(a,b,seed,n=BOOT_N):
    common=sorted(set(a)&set(b)); d=np.array([a[s]-b[s] for s in common],float)
    rng=np.random.default_rng(seed); boot=d[rng.integers(0,len(d),size=(n,len(d)))].mean(axis=1)
    return {'n':len(common),'mean_diff':float(d.mean()),'ci95':[float(np.percentile(boot,2.5)),float(np.percentile(boot,97.5))]}

def per_seed_median_t(eps):
    by={}
    for e in eps:
        if e['t_finish'] is not None: by.setdefault(int(e['seed']),[]).append(float(e['t_finish']))
    return {s:float(np.median(v)) for s,v in by.items()}

def summ(eps):
    tf=[e['t_finish'] for e in eps if e['t_finish'] is not None]
    return {'n':len(eps),
            'S465':float(np.mean([1.0 if (e['t_finish'] is not None and e['t_finish']<=TAU and not e['cracked']) else 0.0 for e in eps])),
            'fbd':float(np.mean([e['finish_by_deadline'] for e in eps])),
            'crack':float(np.mean([e['cracked'] for e in eps])),
            't_finish_median':float(np.median(tf)),
            'eff_vx_mean':float(np.mean([e['effective_vx']['mean'] for e in eps]))}

ap=argparse.ArgumentParser(); ap.add_argument('--stage', required=True, choices=['screen','confirm'])
ap.add_argument('--winner', default=None)
a=ap.parse_args()
base=load(a.stage,'e5-ctrl')
tm_b=per_seed_median_t(base)
S_b=seed_stat(base, lambda e: 1.0 if (e['t_finish'] is not None and e['t_finish']<=TAU and not e['cracked']) else 0.0)
C_b=seed_stat(base, lambda e: 1.0 if e['cracked'] else 0.0)
if a.stage=='screen':
    ARMS=['e9a','e9b']; SCREEN_SEED=20261226; ELIGIBLE_CRACK=0.025
    rows={}; eligible=[]
    for arm in ARMS:
        eps=load('screen',arm)
        if not eps:
            rows[arm]={'summary':{'n':0},'note':'not screened yet','dt_finish':None,'crack_point':None,'eligible':False}
            continue
        tm=per_seed_median_t(eps)
        C=seed_stat(eps, lambda e: 1.0 if e['cracked'] else 0.0)
        dt=paired_boot(tm,tm_b,SCREEN_SEED)['mean_diff']; dc=C_b and None
        cpoint=float(np.mean(list(C.values()))-np.mean(list(C_b.values())))
        rows[arm]={'summary':summ(eps),'dt_finish':dt,'crack_point':cpoint,
                   'eligible': bool(cpoint<=ELIGIBLE_CRACK)}
        if rows[arm]['eligible']: eligible.append(arm)
    pick=None; reason='neither arm eligible -> no confirm, K132 closure stands'
    if eligible:
        if len(eligible)==1: pick=eligible[0]; reason='only eligible arm'
        else:
            A,B=rows['e9a'],rows['e9b']
            if A['dt_finish']<B['dt_finish']-0.01: pick,reason='e9a','largest dt_finish'
            elif B['dt_finish']<A['dt_finish']-0.01: pick,reason='e9b','largest dt_finish'
            elif A['crack_point']<B['crack_point']: pick,reason='e9a','tie -> lower crack point'
            elif B['crack_point']<A['crack_point']: pick,reason='e9b','tie -> lower crack point'
            else: pick,reason='e9b','tie -> arm B (fuller training)'
    out={'stage':'screen','pool':'7100-7227','arms':rows,'winner':pick,'reason':reason}
    (E9/'probe'/'screen_analysis.json').write_text(json.dumps(out,indent=1))
    print(json.dumps(out,indent=1)[:1200])
else:
    assert a.winner, '--winner required for confirm'
    cand=load('confirm',a.winner); CONF_SEED=20261226
    tm_c=per_seed_median_t(cand)
    S_c=seed_stat(cand, lambda e: 1.0 if (e['t_finish'] is not None and e['t_finish']<=TAU and not e['cracked']) else 0.0)
    C_c=seed_stat(cand, lambda e: 1.0 if e['cracked'] else 0.0)
    vs={'t_finish':paired_boot(tm_c,tm_b,CONF_SEED),'S':paired_boot(S_c,S_b,CONF_SEED),'crack':paired_boot(C_c,C_b,CONF_SEED)}
    crit={'t_finish_le_-50ms': vs['t_finish']['mean_diff']<=-0.05,
          'S_point_ge_-5pp': vs['S']['mean_diff']>=-0.05,
          'crack_point_le_+2pp': vs['crack']['mean_diff']<=0.02,
          'crack_ci_upper_le_+2pp': vs['crack']['ci95'][1]<=0.02}
    out={'stage':'confirm','pool':'7228-7739','winner':a.winner,'e5-ctrl':summ(base),a.winner:summ(cand),'vs_e5':vs,'criteria':crit,'pass':all(crit.values())}
    (E9/'probe'/'confirm_analysis.json').write_text(json.dumps(out,indent=1))
    print(json.dumps({'vs':vs,'criteria':crit,'pass':out['pass']},indent=1))
