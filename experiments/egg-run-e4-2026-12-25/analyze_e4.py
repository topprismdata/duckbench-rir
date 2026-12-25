#!/usr/bin/env python3
"""E4 analysis: discovery gate and confirm gate, paired seed bootstrap (RNG 20261225)."""
import json, numpy as np
from pathlib import Path
E4=Path(__file__).resolve().parent
TAU=4.65; BOOT_N=10000; BOOT_SEED=20261225

def load(stage, arm, chunks):
    eps=[]
    for ch in chunks:
        m=json.load(open(E4/'probe'/stage/'metrics'/f'{arm}_{ch}.json'))
        eps+=m['runs'][0]['episodes']
    return eps

def seed_stat(eps, fn):
    by={}
    for e in eps: by.setdefault(int(e['seed']),[]).append(float(fn(e)))
    return {s:float(np.mean(v)) for s,v in by.items()}

def paired_boot(a,b,seed=BOOT_SEED,n=BOOT_N):
    common=sorted(set(a)&set(b)); d=np.array([a[s]-b[s] for s in common],float)
    rng=np.random.default_rng(seed); boot=d[rng.integers(0,len(d),size=(n,len(d)))].mean(axis=1)
    return {'n':len(common),'mean_diff':float(d.mean()),'ci95':[float(np.percentile(boot,2.5)),float(np.percentile(boot,97.5))]}

def summ(eps):
    return {'n':len(eps),
            'S465':float(np.mean([1.0 if (e['t_finish'] is not None and e['t_finish']<=TAU and not e['cracked']) else 0.0 for e in eps])),
            'fbd':float(np.mean([e['finish_by_deadline'] for e in eps])),
            'crack':float(np.mean([e['cracked'] for e in eps])),
            't_finish_median':float(np.percentile([e['t_finish'] for e in eps if e['t_finish'] is not None],50)),
            'eff_vx_mean':float(np.mean([e['effective_vx']['mean'] for e in eps]))}

def gate(stage, chunks, arms, require_S_ci=False):
    base=load(stage,'c0',chunks)
    baseS=seed_stat(base, lambda e: 1.0 if (e['t_finish'] is not None and e['t_finish']<=TAU and not e['cracked']) else 0.0)
    baseC=seed_stat(base, lambda e: 1.0 if e['cracked'] else 0.0)
    out={'stage':stage,'pool':chunks,'arms':{},'passing':[]}
    for a in arms:
        eps=load(stage,a,chunks)
        s=seed_stat(eps, lambda e: 1.0 if (e['t_finish'] is not None and e['t_finish']<=TAU and not e['cracked']) else 0.0)
        c=seed_stat(eps, lambda e: 1.0 if e['cracked'] else 0.0)
        vs={'S':paired_boot(s,baseS),'crack':paired_boot(c,baseC)}
        crit={'crack_le_-5pp': vs['crack']['mean_diff']<=-0.05, 'crack_ci_upper_lt_0': vs['crack']['ci95'][1]<0.0,
              'S_point_ge_-5pp': vs['S']['mean_diff']>=-0.05}
        if require_S_ci: crit['S_ci_lower_ge_-5pp']=vs['S']['ci95'][0]>=-0.05
        out['arms'][a]={'summary':summ(eps),'vs_c0':vs,'criteria':crit,'pass':all(crit.values())}
        if all(crit.values()): out['passing'].append(a)
    return out

if __name__=='__main__':
    disc=gate('discovery',['6300-6363'],['s1','s2','s3'])
    (E4/'probe'/'discovery_analysis.json').write_text(json.dumps(disc,indent=1))
    lines=['# E4 DISCOVERY (seeds 6300-6363) — segment-speed probe, PREREG_E4','',
           '| arm | S(4.65) | fbd | crack | t_finish med | eff vx | ΔS vs c0 [CI95] | Δcrack vs c0 [CI95] | pass |','|---|---:|---:|---:|---:|---:|---|---|---|']
    c0=summ(load('discovery','c0',['6300-6363']))
    lines.append(f"| c0 (control) | {c0['S465']:.4f} | {c0['fbd']:.4f} | {c0['crack']:.4f} | {c0['t_finish_median']:.2f} | {c0['eff_vx_mean']:.4f} | — | — | — |")
    for a in ('s1','s2','s3'):
        r=disc['arms'][a]; sm=r['summary']
        lines.append(f"| {a} | {sm['S465']:.4f} | {sm['fbd']:.4f} | {sm['crack']:.4f} | {sm['t_finish_median']:.2f} | {sm['eff_vx_mean']:.4f} | {r['vs_c0']['S']['mean_diff']:+.4f} [{r['vs_c0']['S']['ci95'][0]:+.4f},{r['vs_c0']['S']['ci95'][1]:+.4f}] | {r['vs_c0']['crack']['mean_diff']:+.4f} [{r['vs_c0']['crack']['ci95'][0]:+.4f},{r['vs_c0']['crack']['ci95'][1]:+.4f}] | {'PASS' if r['pass'] else 'FAIL'} |")
    lines += ['', f"**Discovery verdict: {'PASS -> confirm ' + ', '.join(disc['passing']) if disc['passing'] else 'NO ARM PASSES -> honest FAIL, no confirm, no training'}**"]
    (E4/'probe'/'discovery_report.md').write_text('\n'.join(lines)+'\n')
    print('\n'.join(lines))
