#!/usr/bin/env python3
"""E5 gate: trained export vs C0 on fresh stand-still pool 6500-6563, paired bootstrap (RNG 20261225)."""
import json, numpy as np
from pathlib import Path
E5=Path(__file__).resolve().parent
TAU=4.65; BOOT_N=10000; BOOT_SEED=20261225

def load(arm, ch='6500-6563'):
    m=json.load(open(E5/'probe'/'gate'/'metrics'/f'{arm}_{ch}.json'))
    return m['runs'][0]['episodes']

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

base=load('c0'); cand=load('e5-train')
S_b=seed_stat(base, lambda e: 1.0 if (e['t_finish'] is not None and e['t_finish']<=TAU and not e['cracked']) else 0.0)
S_c=seed_stat(cand, lambda e: 1.0 if (e['t_finish'] is not None and e['t_finish']<=TAU and not e['cracked']) else 0.0)
C_b=seed_stat(base, lambda e: 1.0 if e['cracked'] else 0.0)
C_c=seed_stat(cand, lambda e: 1.0 if e['cracked'] else 0.0)
vs={'S':paired_boot(S_c,S_b),'crack':paired_boot(C_c,C_b)}
crit={'S_point_ge_-5pp': vs['S']['mean_diff']>=-0.05, 'crack_le_-5pp': vs['crack']['mean_diff']<=-0.05,
      'crack_ci_upper_lt_0': vs['crack']['ci95'][1]<0.0}
out={'pool':'6500-6563','c0':summ(base),'e5-train':summ(cand),'vs_c0':vs,'criteria':crit,'pass':all(crit.values())}
(E5/'probe'/'gate_analysis.json').write_text(json.dumps(out,indent=1))
lines=['# E5 GATE (stand-still, fresh seeds 6500-6563) — trained export vs C0 vx042','',
       '| arm | S(4.65) | fbd | crack | t_finish med | eff vx |','|---|---:|---:|---:|---:|---:|']
for a in ('c0','e5-train'):
    sm=out[a]; lines.append(f"| {a} | {sm['S465']:.4f} | {sm['fbd']:.4f} | {sm['crack']:.4f} | {sm['t_finish_median']:.2f} | {sm['eff_vx_mean']:.4f} |")
lines += ['', f"ΔS vs c0: {vs['S']['mean_diff']:+.4f} [{vs['S']['ci95'][0]:+.4f},{vs['S']['ci95'][1]:+.4f}]",
          f"Δcrack vs c0: {vs['crack']['mean_diff']:+.4f} [{vs['crack']['ci95'][0]:+.4f},{vs['crack']['ci95'][1]:+.4f}]",
          '', f"**GATE: {'PASS — submit candidate' if out['pass'] else 'FAIL — honest FAIL, no submission'}** (criteria: {crit})"]
(E5/'probe'/'gate_report.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
