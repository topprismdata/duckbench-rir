#!/usr/bin/env python3
"""E3-B analysis: SELECTION gate M and CONFIRMATION gate M/P, paired seed bootstrap."""
from __future__ import annotations
import json, sys, numpy as np
from pathlib import Path
E3=Path(__file__).resolve().parent
TAU=4.65; BOOT_N=10000; BOOT_SEED=20261224
SPEED=0.12  # 0.42-0.30

def load(stage, arm, chunks):
    eps=[]
    for ch in chunks:
        m=json.load(open(E3/'E3B'/stage/'metrics'/f'{arm}_{ch}.json'))
        eps+=m['runs'][0]['episodes']
    return eps

def seed_stat(eps, fn):
    by={}
    for e in eps: by.setdefault(int(e['seed']),[]).append(float(fn(e)))
    return {s:float(np.mean(v)) for s,v in by.items()}

def paired_boot(a,b,seed=BOOT_SEED,n=BOOT_N):
    common=sorted(set(a)&set(b)); d=np.array([a[s]-b[s] for s in common],float)
    rng=np.random.default_rng(seed); boot=d[rng.integers(0,len(d),size=(n,len(d)))].mean(axis=1)
    lo,hi=np.percentile(boot,[2.5,97.5])
    return {'n':len(common),'mean_diff':float(d.mean()),'ci95':[float(lo),float(hi)],'p_gt_0':float((boot>0).mean())}

def summ(eps):
    n=len(eps)
    return {'n':n,'S465':float(np.mean([1.0 if (e['t_finish'] is not None and e['t_finish']<=TAU and not e['cracked']) else 0.0 for e in eps])),
            'fbd':float(np.mean([e['finish_by_deadline'] for e in eps])),'crack':float(np.mean([e['cracked'] for e in eps])),
            't_finish_median':float(np.percentile([e['t_finish'] for e in eps if e['t_finish'] is not None],50)),
            'eff_vx_mean':float(np.mean([e['effective_vx']['mean'] for e in eps])),
            'termination': {k:sum(1 for e in eps if e['termination_reason']==k) for k in sorted({e['termination_reason'] for e in eps})}}

def S_curve(eps):
    return {t: float(np.mean([1.0 if (e['t_finish'] is not None and e['t_finish']<=t and not e['cracked']) else 0.0 for e in eps])) for t in (4.30,4.45,4.55,4.65,4.75,4.85)}

def selection():
    stage='selection'; chunks=['6064-6127']
    arms=['b_vx038','b_vx042','b_vx040','b_dyn','d1','d2','d3','d4']
    data={a:load(stage,a,chunks) for a in arms}
    out={'stage':'selection','pool':'6064-6127','tau':TAU,'arms':{}}
    base=data['b_vx042']
    baseS=seed_stat(base, lambda e: 1.0 if (e['t_finish'] is not None and e['t_finish']<=TAU and not e['cracked']) else 0.0)
    baseC=seed_stat(base, lambda e: 1.0 if e['cracked'] else 0.0)
    for a in arms:
        eps=data[a]; sm=summ(eps)
        s=seed_stat(eps, lambda e: 1.0 if (e['t_finish'] is not None and e['t_finish']<=TAU and not e['cracked']) else 0.0)
        c=seed_stat(eps, lambda e: 1.0 if e['cracked'] else 0.0)
        rec={'summary':sm,'S_curve':S_curve(eps),'vs_vx042':{'S':paired_boot(s,baseS),'crack':paired_boot(c,baseC)}}
        if a!='b_vx042':
            rec['vs_vx042']['fbd']=paired_boot(seed_stat(eps, lambda e: 1.0 if e['finish_by_deadline'] else 0.0), seed_stat(base, lambda e: 1.0 if e['finish_by_deadline'] else 0.0))
        if a in ('d1','d2','d3','d4'):
            d4c=seed_stat(data['d4'], lambda e: 1.0 if e['cracked'] else 0.0)
            rec['vs_d4']={'crack':paired_boot(c,d4c)}
        out['arms'][a]=rec
    # gate M per prereg
    gate={}
    for a in ('d1','d2','d3'):
        vs=out['arms'][a]['vs_vx042']; vsd4=out['arms'][a]['vs_d4']
        dS=vs['S']['mean_diff']; dci=vs['S']['ci95']; dC=vs['crack']['mean_diff']; cci=vs['crack']['ci95']
        crit={'crack_drop_ge_5pp': dC<=-0.05, 'crack_ci_upper_lt_0': cci[1]<0.0,
              'S_noninf_point_ge_-5pp': dS>=-0.05, 'S_ci_lower_ge_-5pp': dci[0]>=-0.05,
              'vs_d4_crack_lower_point': vsd4['crack']['mean_diff']<0.0, 'vs_d4_crack_ci_upper_lt_0': vsd4['crack']['ci95'][1]<0.0}
        gate[a]={'criteria':crit,'pass':all(crit.values()),
                 'dS':dS,'dS_ci':dci,'dCrack':dC,'dCrack_ci':cci,'dCrack_vs_d4':vsd4['crack']['mean_diff'],'dCrack_vs_d4_ci':vsd4['crack']['ci95']}
    out['gate_M']=gate
    passing=[a for a in ('d1','d2','d3') if gate[a]['pass']]
    if passing:
        # lowest crack rate, tie-break higher S, then simpler D1<D2<D3
        best=sorted(passing, key=lambda a:(out['arms'][a]['summary']['crack'], -out['arms'][a]['summary']['S465'], int(a[1])))[0]
    else: best=None
    out['main_candidate']=best
    out['verdict']='GATE_M_PASS' if best else 'GATE_M_NOT_MET'
    (E3/'E3B'/'selection_analysis.json').write_text(json.dumps(out, indent=1))
    lines=['# E3-B SELECTION (seeds 6064-6127) — thresholds frozen th=0.65, v_safe=0.30, D4 p=0.05','',
           '| arm | S(4.65) | fbd | crack | t_finish med | eff vx | ΔS vs vx042 [CI] | Δcrack vs vx042 [CI] |','|---|---:|---:|---:|---:|---:|---|---|']
    for a in arms:
        r=out['arms'][a]; sm=r['summary']
        if a=='b_vx042':
            lines.append(f"| {a} | {sm['S465']:.4f} | {sm['fbd']:.4f} | {sm['crack']:.4f} | {sm['t_finish_median']:.2f} | {sm['eff_vx_mean']:.3f} | — | — |")
        else:
            vs=r['vs_vx042']
            lines.append(f"| {a} | {sm['S465']:.4f} | {sm['fbd']:.4f} | {sm['crack']:.4f} | {sm['t_finish_median']:.2f} | {sm['eff_vx_mean']:.3f} | {vs['S']['mean_diff']:+.4f} [{vs['S']['ci95'][0]:+.4f},{vs['S']['ci95'][1]:+.4f}] | {vs['crack']['mean_diff']:+.4f} [{vs['crack']['ci95'][0]:+.4f},{vs['crack']['ci95'][1]:+.4f}] |")
    lines += ['', '## Gate M detail', '| arm | pass | criteria | dCrack vs D4 [CI] |', '|---|---|---|---|']
    for a,g in gate.items():
        lines.append(f"| {a} | {'PASS' if g['pass'] else 'FAIL'} | {', '.join(k for k,v in g['criteria'].items() if v) or 'none'} | {g['dCrack_vs_d4']:+.4f} [{g['dCrack_vs_d4_ci'][0]:+.4f},{g['dCrack_vs_d4_ci'][1]:+.4f}] |")
    lines += ['', f"**SELECTION verdict: {out['verdict']}**; main_candidate = {best}"]
    (E3/'E3B'/'selection_report.md').write_text('\n'.join(lines)+'\n')
    return out

if __name__=='__main__':
    out=selection()
    print(open(E3/'E3B'/'selection_report.md').read())
