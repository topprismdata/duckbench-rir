#!/usr/bin/env python3
"""E8 gate: E8 export (vx44 + w_egg 4.0) vs E5 export on fresh stand-still pool 6843-7098 (256 seeds), paired bootstrap (RNG 20261225)."""
import json, numpy as np
from pathlib import Path
E8=Path(__file__).resolve().parent
TAU=4.65; BOOT_N=10000; BOOT_SEED=20261225

def load(arm, ch='6843-7098'):
    # chunked layout: merge all per-chunk metrics files (sorted for determinism)
    eps=[]
    for f in sorted((E8/'probe'/'gate'/'metrics').glob(f'{arm}_*.json')):
        eps+=json.load(open(f))['runs'][0]['episodes']
    return eps

def seed_stat(eps, fn):
    by={}
    for e in eps: by.setdefault(int(e['seed']),[]).append(float(fn(e)))
    return {s:float(np.mean(v)) for s,v in by.items()}

def paired_boot(a,b,seed=BOOT_SEED,n=BOOT_N):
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

base=load('e5-ctrl'); cand=load('e8-train')
tm_b=per_seed_median_t(base); tm_c=per_seed_median_t(cand)
S_b=seed_stat(base, lambda e: 1.0 if (e['t_finish'] is not None and e['t_finish']<=TAU and not e['cracked']) else 0.0)
S_c=seed_stat(cand, lambda e: 1.0 if (e['t_finish'] is not None and e['t_finish']<=TAU and not e['cracked']) else 0.0)
C_b=seed_stat(base, lambda e: 1.0 if e['cracked'] else 0.0)
C_c=seed_stat(cand, lambda e: 1.0 if e['cracked'] else 0.0)
vs={'t_finish':paired_boot(tm_c,tm_b),'S':paired_boot(S_c,S_b),'crack':paired_boot(C_c,C_b)}
crit={'t_finish_le_-50ms': vs['t_finish']['mean_diff']<=-0.05,
      'S_point_ge_-5pp': vs['S']['mean_diff']>=-0.05,
      'crack_point_le_+2pp': vs['crack']['mean_diff']<=0.02,
      'crack_ci_upper_le_+2pp': vs['crack']['ci95'][1]<=0.02}
out={'pool':'6843-7098','candidate':'ckpt-40681472 (deepest TS=1.000 per ADDENDUM-1 guard; final ckpt TS .969)','e5-ctrl':summ(base),'e8-train':summ(cand),'vs_e5':vs,'criteria':crit,'pass':all(crit.values())}
(E8/'probe'/'gate_analysis.json').write_text(json.dumps(out,indent=1))
lines=['# E8 GATE (stand-still, fresh seeds 6843-7098) — candidate ckpt-40681472 (vx44+w_egg4) vs E5 export (vx42)','',
       '| arm | S(4.65) | fbd | crack | t_finish med | eff vx |','|---|---:|---:|---:|---:|---:|']
for a in ('e5-ctrl','e8-train'):
    sm=out[a]; lines.append(f"| {a} | {sm['S465']:.4f} | {sm['fbd']:.4f} | {sm['crack']:.4f} | {sm['t_finish_median']:.3f} | {sm['eff_vx_mean']:.4f} |")
lines += ['', f"Δt_finish (paired per-seed median): {vs['t_finish']['mean_diff']:+.4f} s [{vs['t_finish']['ci95'][0]:+.4f},{vs['t_finish']['ci95'][1]:+.4f}]",
          f"ΔS vs E5: {vs['S']['mean_diff']:+.4f} [{vs['S']['ci95'][0]:+.4f},{vs['S']['ci95'][1]:+.4f}]",
          f"Δcrack vs E5: {vs['crack']['mean_diff']:+.4f} [{vs['crack']['ci95'][0]:+.4f},{vs['crack']['ci95'][1]:+.4f}]",
          '', f"**GATE: {'PASS — submit' if out['pass'] else 'FAIL — honest FAIL, no submission'}** (criteria: {crit})"]
(E8/'probe'/'gate_report.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
