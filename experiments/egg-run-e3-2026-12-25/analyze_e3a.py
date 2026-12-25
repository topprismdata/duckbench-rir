#!/usr/bin/env python3
"""E3-A historical trajectory forensics on HISTORY 5000-5255 (vx042, vx038).
Descriptive mechanism evidence for H-E05a/b/c; no threshold tuning on HISTORY."""
from __future__ import annotations
import json, numpy as np
from pathlib import Path
E3=Path(__file__).resolve().parent
CH=['5000-5063','5064-5127','5128-5191','5192-5255']
WINDOWS=[0.4,0.2,0.1,0.05]

def load(arm):
    eps=[]
    for ch in CH:
        m=json.load(open(E3/'E3A'/'metrics'/f'{arm}_{ch}.json'))
        eps+=m['runs'][0]['episodes']
    return eps

def auc(pos, neg):
    pos=np.asarray(pos,float); neg=np.asarray(neg,float)
    if len(pos)==0 or len(neg)==0: return None
    allv=np.concatenate([pos,neg]); ranks=allv.argsort().argsort().astype(float)+1
    # tie-correct
    _,inv,counts=np.unique(allv,return_inverse=True,return_counts=True)
    sums=np.bincount(inv,weights=ranks); avg=sums/counts
    r=avg[inv]; rp=r[:len(pos)].sum()
    return float((rp-len(pos)*(len(pos)+1)/2)/(len(pos)*len(neg)))

def analyze(arm):
    eps=load(arm)
    # build traces per episode (50 Hz rows up to decision)
    crack_eps=[]; intact_eps=[]
    for e in eps:
        rt=e['row_trace']; 
        if not rt: continue
        t=np.array([z['t'] for z in rt]); eo=np.array([z['egg_off'] for z in rt])
        edx=np.array([z['egg_dx'] for z in rt]); edy=np.array([z['egg_dy'] for z in rt])
        cmd=np.array([z['cmd_vx'] for z in rt]); x=np.array([z['x'] for z in rt])
        fin_x=e['finish_x']; x0=e['x0']; frac=(x-x0)/(fin_x-x0) if fin_x!=x0 else np.zeros_like(x)
        rec=dict(e=e, t=t, eo=eo, edx=edx, edy=edy, cmd=cmd, frac=frac)
        (crack_eps if e['cracked'] else intact_eps).append(rec)
    def at(rec, tt):
        i=int(np.searchsorted(rec['t'], tt))
        i=min(max(i,0),len(rec['t'])-1)
        return i
    out={'arm':arm,'n_episodes':len(eps),'n_cracked':len(crack_eps),'n_intact':len(intact_eps)}
    # H-E05c: early observable risk state egg_off>0.6 while intact >=0.2s before crack
    leads=[]; recoverable=0; any_early=0
    for rec in crack_eps:
        tc=rec['t'][-1]+0.02
        pre=rec['eo'][rec['t']<tc-0.02]
        cross=np.where(pre>0.6)[0]
        if len(cross):
            lt=float(tc-0.02-rec['t'][cross[0]])
            leads.append(lt)
            if lt>=0.2: any_early+=1
            # recoverable: after a crossing, egg_off dips back <=0.6 before crack
            if np.any(pre[cross[0]:]<=0.6): recoverable+=1
        else:
            leads.append(0.0)
    out['H_E05c']={'cracked_with_egg_off_gt_0.6_before_crack': int(sum(1 for l in leads if l>0)), 'n_cracked': len(crack_eps),
                   'with_lead_ge_0.2s': int(any_early), 'lead_s': {'median':float(np.median(leads)) if leads else None,
                   'p25':float(np.percentile(leads,25)) if leads else None, 'p75':float(np.percentile(leads,75)) if leads else None},
                   'with_dip_back_below_0.6_after_crossing': int(recoverable)}
    # H-E05a/b: at t_crack - w compare to intact episodes matched at same course fraction
    res_w={}
    for w in WINDOWS:
        pos_level=[]; neg_level=[]; pos_delta=[]; neg_delta=[]; pos_spd=[]; neg_spd=[]; pos_frac=[]
        for rec in crack_eps:
            tc=rec['t'][-1]
            if tc<=w+0.2: continue
            i=at(rec, tc-w); j=at(rec, max(0,tc-w-0.2))
            pos_level.append(rec['eo'][i]); pos_delta.append(rec['eo'][i]-rec['eo'][j]); pos_spd.append(rec['cmd'][i]); pos_frac.append(rec['frac'][i])
        # matched intact: for each pos frac, find intact episode row at same frac (nearest), for all intact eps interpolate eo at frac
        intact_tab=[]
        for rec in intact_eps:
            m=(rec['t']>0.1)
            if m.sum()>10:
                intact_tab.append((rec['frac'][m], rec['eo'][m], np.diff(rec['eo'][m], prepend=rec['eo'][m][0])/0.02))
        for pf in pos_frac:
            vals=[]; dels=[]; sp=[]
            for f,eo,d in intact_tab:
                idx=np.argmin(np.abs(f-pf))
                if abs(f[idx]-pf)<=0.03:
                    vals.append(eo[idx]); dels.append(d[idx] if idx>0 else 0.0)
            if vals:
                neg_level.append(float(np.mean(vals))); neg_delta.append(float(np.mean(dels)))
        res_w[str(w)]={'n_pos':len(pos_level),
            'crack_to_1p0': len([v for v in pos_level if v>1.0]), 'crack_to_0p6': len([v for v in pos_level if v>0.6]),
            'crack_to_0p4': len([v for v in pos_level if v>0.4]),
            'egg_off_crack_mean': float(np.mean(pos_level)) if pos_level else None,
            'egg_off_matched_intact_mean': float(np.mean(neg_level)) if neg_level else None,
            'auc_level': auc(pos_level, neg_level), 'auc_delta_0.2s': auc(pos_delta, neg_delta),
            'delta_pos_mean': float(np.mean(pos_delta)) if pos_delta else None,
            'delta_neg_mean': float(np.mean(neg_delta)) if neg_delta else None,
            'cmd_vx_crack_mean': float(np.mean(pos_spd)) if pos_spd else None}
    out['windows']=res_w
    # direction at crack window 0.1
    dxs=[]; dys=[]
    for rec in crack_eps:
        i=at(rec, rec['t'][-1]-0.1) if rec['t'][-1]>0.1 else 0
        dxs.append(abs(float(rec['edx'][i]))); dys.append(abs(float(rec['edy'][i])))
    out['direction_0.1s_before_crack']={'abs_egg_dx_mean':float(np.mean(dxs)),'abs_egg_dy_mean':float(np.mean(dys)),
        'frac_|dy|>|dx|': float(np.mean([d> x for d,x in zip(dys,dxs)]))}
    # segment of crack: progress fraction at crack time, and t25/t50/t75 of cracked episodes
    out['crack_segment']={'crack_t_median': float(np.median([r['t'][-1] for r in crack_eps])) if crack_eps else None,
        'crack_frac_median': float(np.median([r['frac'][-1] for r in crack_eps])) if crack_eps else None,
        'crack_frac_p25': float(np.percentile([r['frac'][-1] for r in crack_eps],25)) if crack_eps else None,
        'crack_frac_p75': float(np.percentile([r['frac'][-1] for r in crack_eps],75)) if crack_eps else None,
        'frac_crack_in_first_25pct_course': float(np.mean([r['frac'][-1]<0.25 for r in crack_eps])) if crack_eps else None,
        'frac_crack_in_first_50pct_course': float(np.mean([r['frac'][-1]<0.5 for r in crack_eps])) if crack_eps else None}
    # tick-level operational check: among all intact ticks (own episode not yet cracked) at progress band, P(crack within 0.2s | egg_off > x)
    band_cross=0; band_n=0; band_crack_n=0
    for rec in eps:
        if not rec['row_trace']: continue
        rt=rec['row_trace']; t=np.array([z['t'] for z in rt]); eo=np.array([z['egg_off'] for z in rt]); crk=rec['cracked']; tc=rec['crack_time']
        for i in range(len(t)):
            if t[i]<0.12: continue
            if crk and tc is not None and t[i]>=tc-0.2: continue
            band_n+=1
            if eo[i]>0.6:
                band_cross+=1
                if crk and tc is not None and t[i]>=tc-0.2-0.021: band_crack_n+=1
    out['tick_level']={'ticks_before_crack_window':band_n,'ticks_egg_off_gt_0.6':band_cross,'P_crack_within_0.2s_given_gt_0.6': None,'note':'descriptive; see windows'}
    return out

if __name__=='__main__':
    out={arm:analyze(arm) for arm in ('vx042','vx038')}
    (E3/'E3A'/'e3a_forensics.json').write_text(json.dumps(out, indent=1))
    lines=['# E3-A historical forensics (HISTORY 5000-5255, stand-still)','',
           'Descriptive only. Row traces regenerated under frozen config; trajectories deleted after metrics.','',
           '| arm | episodes | cracked | earlier window egg_off>0.6 | lead median (s) | dip-back | |dx| vs |dy| @0.1s |',
           '|---|---:|---:|---:|---:|---:|---|']
    for arm,r in out.items():
        c=r['H_E05c']; d=r['direction_0.1s_before_crack']
        lines.append(f"| {arm} | {r['n_episodes']} | {r['n_cracked']} | {c['cracked_with_egg_off_gt_0.6_before_crack']}/{c['n_cracked']} (lead≥0.2s: {c['with_lead_ge_0.2s']}) | {c['lead_s']['median']} (p25 {c['lead_s']['p25']}, p75 {c['lead_s']['p75']}) | {c['with_dip_back_below_0.6_after_crossing']} | {d['abs_egg_dx_mean']:.3f} vs {d['abs_egg_dy_mean']:.3f} |")
    for arm,r in out.items():
        lines += ['', f'## {arm} windows before crack', '', '| window (s) | n | crack egg_off mean | matched intact mean | AUC level | Δ0.2s pos/neg | AUC Δ | cmd_vx at crack |', '|---|---:|---:|---:|---:|---|---:|---:|']
        for w,v in r['windows'].items():
            lines.append(f"| {w} | {v['n_pos']} | {v['egg_off_crack_mean']:.3f} | {v['egg_off_matched_intact_mean']:.3f} | {v['auc_level']:.3f} | {v['delta_pos_mean']:+.3f}/{v['delta_neg_mean']:+.3f} | {v['auc_delta_0.2s']:.3f} | {v['cmd_vx_crack_mean']:.3f} |")
        lines += ['', f"crack segment: crack_t median {r['crack_segment']['crack_t_median']} s, frac median {r['crack_segment']['crack_frac_median']}, frac<0.25 {r['crack_segment']['frac_crack_in_first_25pct_course']}, frac<0.50 {r['crack_segment']['frac_crack_in_first_50pct_course']}"]
    (E3/'E3A'/'e3a_report.md').write_text('\n'.join(lines)+'\n')
    print('\n'.join(lines))
