import json, hashlib, os, re, statistics, math, subprocess, sys
from pathlib import Path
ROOT=str(Path(__file__).resolve().parents[3])
OLD='/Users/guohongbin/1-Projects/duckbench-rir/duck-rl'
A=str(Path(__file__).resolve().parent)
res=[]
def chk(name, cond, detail=''):
    res.append((name, bool(cond), detail))
    print(('PASS' if cond else 'FAIL'), name, detail)

def J(p): return json.load(open(p))

# --- attempt numbers ---
att={k:J(f'{A}/attempt_{k}.json') for k in ['508','r37c','quacker','shpq']}
for k,d in att.items():
    trs=d['test_runs']
    times=sorted(float(x['result']) for x in trs)
    best12=sum(times[:12])/12
    fin=sum(1 for x in trs if x.get('finished'))
    chk(f'{k}: result==best12(test_runs)', abs(best12-d['result'])<5e-4, f'{best12} vs {d["result"]}')
    chk(f'{k}: n_runs==24', len(trs)==24, str(len(trs)))
    chk(f'{k}: finished count', f'{fin}/24'==d['finished'], f'{fin}/24 vs {d["finished"]}')
    chk(f'{k}: worst', abs(float(d['worst_result'])-max(times))<1e-6, f'{d["worst_result"]} vs {max(times)}')
chk('gap 5.085-4.5317 ~ 0.55', abs((5.085-4.5317)-0.55)<0.01, f'{5.085-4.5317:.4f}')
chk('gap 5.085-4.6017 ~ 0.48', abs((5.085-4.6017)-0.48)<0.01, f'{5.085-4.6017:.4f}')

# --- attribution 5.08 ---
d508=att['508']
chk('508 move id == mv_d1c7ce1fb098', d508['moves'][0]['id']=='mv_d1c7ce1fb098', str(d508['moves']))
chk('508 minutes == 81.85', abs(d508['trained']['minutes']-81.85)<1e-9, str(d508['trained']['minutes']))
champ=J(f'{OLD}/submissions/r37_wheel_chain_champ/submission.json')
champ_min=champ['train']['minutes']; champ_pin=champ['moves'][0]['pin']
chk('Dec8 champ minutes == 81.85 == attempt minutes', abs(champ_min-81.85)<1e-9 and abs(champ_min-d508['trained']['minutes'])<1e-9, f'{champ_min}')
chk('Dec8 champ pin == 508 move id', champ_pin==d508['moves'][0]['id'], champ_pin)
h=hashlib.sha256(open(f'{OLD}/submissions/r37_wheel_chain_champ/policy.mlp.bin','rb').read()).hexdigest()
chk('Dec8 champ policy.mlp.bin sha256 starts d1c7ce1fb098', h.startswith('d1c7ce1fb098'), h[:12])
sub12=J(f'{ROOT}/duck-rl/submissions/r37_wheel_chain/submission.json')
chk('Dec12 r37_chain minutes == 82.91 != 81.85', abs(sub12['train']['minutes']-82.91)<1e-9 and abs(sub12['train']['minutes']-81.85)>0.5, str(sub12['train']['minutes']))
chk('Dec12 r37_chain pin == mv_77d03d9cbfbc != 508 move', sub12['moves'][0]['pin']=='mv_77d03d9cbfbc', sub12['moves'][0]['pin'])
chk('Dec12 submission != 5.08 move (pin differs)', sub12['moves'][0]['pin']!=d508['moves'][0]['id'])

# --- r37c G2 recompute ---
def load(p): return J(os.path.join(ROOT,p))
def times(d): return {s['seed']: float(s.get('result', s.get('finish_t', 15))) for s in d['seeds']}
r=load('experiments/wheel-baseline-2026-12-16/g2-vs-r37/panel-wheel-r37c-S-20261216-040728-9841ec.json')
b=load('experiments/wheel-baseline-2026-12-16/g2-vs-r37/panel-r37chain-S-20261216-040732-2824cb.json')
g=load('experiments/wheel-baseline-2026-12-16/g2/panel-bg_212-S-20261216-040715-e63a4f.json')
tr,tb,tg=times(r),times(b),times(g)
bh=lambda d: sum(sorted(d.values())[:16])/16
chk('r37c best16 == 5.1375', abs(bh(tr)-5.1375)<1e-6, str(bh(tr)))
chk('bg_212 best16 == 5.28125', abs(bh(tg)-5.28125)<1e-6, str(bh(tg)))
chk('r37chain-panel best16 == 5.21125', abs(bh(tb)-5.21125)<1e-6, str(bh(tb)))
def pd(a,c):
    common=sorted(set(a)&set(c)); diffs=[a[i]-c[i] for i in common]
    mean=sum(diffs)/len(diffs); sd=statistics.stdev(diffs); se=sd/math.sqrt(len(diffs))
    return len(common), mean, sd, se, sum(1 for x in diffs if x<0), sum(1 for x in diffs if x>0)
n,m,sd,se,fa,sl=pd(tr,tg)
chk('r37c vs bg_212 paired n=32 mean=-0.175625', n==32 and abs(m-(-0.175625))<1e-6, f'n={n} mean={m:.6f} sd={sd:.6f} faster={fa} slower={sl}')
try:
    from scipy import stats
    tcrit=stats.t.ppf(0.975, n-1)
    ci=(m-tcrit*se, m+tcrit*se)
    chk('r37c vs bg CI ~ [-0.2193,-0.1319]', abs(ci[0]-(-0.2193))<2e-3 and abs(ci[1]-(-0.1319))<2e-3, f'{ci}')
except ImportError:
    print('NO_SCIPY')
n2,m2,_,_,fa2,sl2=pd(tr,tb)
chk('r37c vs r37chain-panel mean=-0.05875', n2==32 and abs(m2-(-0.05875))<1e-6, f'{m2:.6f} faster={fa2} slower={sl2}')

# --- F pool decomposition ---
chk('F decomposition 81.25+294.06-129.06 == 246.25', abs((81.25+294.06-129.06)-246.25)<1e-9)

# --- quacker/shpq structure ---
q=J(f'{A}/quacker.duckscript.json'); s=J(f'{A}/shpq.duckscript.json'); o=J(f'{A}/ours.duckscript.json')
chk('quacker 3 moves on run/drive/push distinct', len(att['quacker']['moves'])==3 and sorted(sum([m['nodes'] for m in att['quacker']['moves']],[]))==['drive','push','run'])
mt={m['nodes'][0]:m for m in att['quacker']['moves']}
chk('quacker run host raw, drive/push walk-stand', mt['run']['host']=='raw' and mt['drive']['host']=='walk-stand' and mt['push']['host']=='walk-stand', str({k:v['host'] for k,v in mt.items()}))
chk('quacker run max_time 1.2 -> drive, drive max_time 0.5 -> push', q['nodes']['run']['max_time']=={'s':1.2,'go':'drive'} and q['nodes']['drive']['max_time']=={'s':0.5,'go':'push'})
chk('quacker feed only on run; wz + body_0..4', list(q['nodes']['run']['feed'].keys())==['wz','body_0','body_1','body_2','body_3','body_4'] and 'feed' not in q['nodes']['drive'] and 'feed' not in q['nodes']['push'])
chk('shpq single move on run+cruise', len(att['shpq']['moves'])==1 and sorted(att['shpq']['moves'][0]['nodes'])==['cruise','run'])
chk('shpq run/cruise identical params & no feed', s['nodes']['run']['params']==s['nodes']['cruise']['params']=={'vx':0.19} and 'feed' not in s['nodes']['run'] and 'feed' not in s['nodes']['cruise'])
chk('ours nodes run+recover', list(o['nodes'].keys())==['run','recover'])

# --- schema/feed legality ---
ch=J('/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/experiments/wheel-wz-feed-probe-2026-12-20/audit/ch_wheel.json')
ps=json.dumps(ch['program_schema'])
chk('walk feed allows wz slot (schema/program)', 'wz' in ps)
code=open(f'{ROOT}/duck-rl/duck_rl/program.py').read()
chk('program.py: non-raw move feed only slots<=2 (vx/vy/wz)', 'feeds a slot other than vx, vy, wz without a raw trained move' in code)

# --- panel spend labels ---
k25=open(f'{ROOT}/kb/K25-windows-training-and-knob-sweep.md').read()
chk('K25 says wheel scanned 8-39 and 40-71 (spent)', '5.281（8–39）/ 5.275（40–71）' in k25)
k79=open(f'{ROOT}/kb/K79-2026-12-17-wheel-r37-gpt-closeout-errata-and-fpool-decomposition.md').read()
chk('K79: S 8-39 used, H 128-191 used, F 256-319 exposed', 'S 8-39 | 已使用研究验收池' in k79 and 'H 128-191 | 已使用泛化确认池' in k79 and 'F 256-319 | 已揭盲最终保留池' in k79)
chk('quacker meta says phase-aware r38 1.0->0.5 handoff', 'Phase-aware launch' in q.get('meta',{}).get('title','') and '1.0s to 0.5s' in q.get('meta',{}).get('idea',''))

print(f'\nTOTAL PASS {sum(1 for _,c,_ in res if c)} FAIL {sum(1 for _,c,_ in res if not c)}')
