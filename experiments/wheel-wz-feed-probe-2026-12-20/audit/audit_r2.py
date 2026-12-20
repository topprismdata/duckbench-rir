import json, hashlib, os, glob, re
from pathlib import Path
ROOT=str(Path(__file__).resolve().parents[3])
OLD='/Users/guohongbin/1-Projects/duckbench-rir'
A=str(Path(__file__).resolve().parent)
res=[]
def chk(name, cond, detail=''):
    res.append((name,bool(cond),detail))
    print(('PASS' if cond else 'FAIL'), name, detail)
def J(p): return json.load(open(p))
def sha12(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()[:12]

# 5.08 champion identity in old clone
old_champ=f'{OLD}/duck-rl/submissions/r37_wheel_chain_champ/submission.json'
d=J(old_champ); t=d['train']
chk('Dec8 5.08 champ submission per-seed: minutes 81.85', abs(t['minutes']-81.85)<1e-9)
chk('Dec8 5.08 champ session 20261208-103313', t['session']=='r37_wheel_chain-20261208-103313')
chk('Dec8 5.08 champ choice ckpt-44007424', 'ckpt-44007424' in t['choice'])
chk('Dec8 5.08 champ onnx ckpt-44007424.onnx', t['onnx']=='ckpt-44007424.onnx')
chk('Dec8 5.08 champ pin mv_d1c7ce1fb098', d['moves'][0]['pin']=='mv_d1c7ce1fb098')
chk('Dec8 5.08 champ bin sha d1c7ce1fb098', sha12(f'{OLD}/duck-rl/submissions/r37_wheel_chain_champ/policy.mlp.bin')=='d1c7ce1fb098')
chk('Dec8 champ source onnx sha == a09804e9', J(f'{OLD}/duck-rl/submissions/r37_wheel_chain_champ/policy.mlp.json')['source_onnx_sha256'].startswith('a09804e9'))
chk('Dec8 champ ckpt-44007424.pt sha aa0ac746', sha12(f'{OLD}/duck-rl/home/runs/r37_wheel_chain/ckpt-44007424.pt')=='aa0ac74677bc')
chk('Dec8 champ ckpt-44007424.onnx sha a09804e9', sha12(f'{OLD}/duck-rl/home/runs/r37_wheel_chain/ckpt-44007424.onnx')=='a09804e9e1fa')
chk('Dec8 champ program sha == Dec12 program sha', sha12(f'{OLD}/duck-rl/submissions/r37_wheel_chain_champ/program.json')==sha12(f'{ROOT}/duck-rl/submissions/r37_wheel_chain/program.json'))

# current worktree lacks champion weights
found=[]
PROBE_DIR='experiments/wheel-wz-feed-probe-2026-12-20'
for root,dirs,files in os.walk(ROOT):
    if any(x in root for x in ['.venv','node_modules','.git','__pycache__']): continue
    if PROBE_DIR in root: continue
    for f in files:
        if f=='policy.mlp.bin' and hashlib.sha256(open(os.path.join(root,f),'rb').read()).hexdigest()[:12]=='d1c7ce1fb098':
            found.append(os.path.join(root,f))
chk('current worktree (excluding this probe dir) has 0 pre-existing files with 5.08 move bin d1c7ce1fb098', len(found)==0, f'found={found}')

# three distinct candidate identities
sub12=J(f'{ROOT}/duck-rl/submissions/r37_wheel_chain/submission.json')
panel=J(f'{ROOT}/experiments/wheel-baseline-2026-12-16/g2-vs-r37/sub-r37chain/submission.json')
p1=sub12['moves'][0]['pin']; p2=panel['moves'][0]['pin']; p3=d['moves'][0]['pin']
chk('three distinct wheel candidate pins', len({p1,p2,p3})==3, f'{p3}, {p1}, {p2}')
chk('Dec12 submission pin != 5.08 pin', p1!=p3)
chk('panel r37chain pin != 5.08 pin', p2!=p3)
chk('Dec12 submission weights bin = 77d03d9cbfbc', sha12(f'{ROOT}/duck-rl/submissions/r37_wheel_chain/policy.mlp.bin')=='77d03d9cbfbc')
chk('panel r37chain weights bin = 00d88cc78b80', sha12(f'{ROOT}/experiments/wheel-baseline-2026-12-16/g2-vs-r37/sub-r37chain/policy.mlp.bin')=='00d88cc78b80')
chk('panel r37chain source_onnx == ckpt-75005952 pt hash (4416e0ad)', J(f'{ROOT}/experiments/wheel-baseline-2026-12-16/g2-vs-r37/sub-r37chain/policy.mlp.json')['source_onnx_sha256'].startswith('4416e0ad'))
chk('Dec12 ckpt-75005952.pt sha = 4416e0ad', sha12(f'{ROOT}/duck-rl/home/runs/r37_wheel_chain/ckpt-75005952.pt')=='4416e0ad2879')

# Dec12 chain TS-best and no 44M eval
steps=[e.get('steps') for e in sub12['train']['ts_evals']]
chk('Dec12 ts_evals has no 44007424', 44007424 not in steps, str(steps[:3]))
chk('Dec12 ts_evals has 41500672 result 5.1475 15/16', any(e.get('steps')==41500672 and abs(e.get('result',0)-5.1475)<1e-6 and e.get('finished')==15 for e in sub12['train']['ts_evals']))
chk('r37c init = Dec12 ckpt-41500672 not 5.08 champ', J(f'{ROOT}/duck-rl/submissions/wheel-r37c/submission.json')['train']['init']=='home/runs/r37_wheel_chain/ckpt-41500672.pt')
chk('r37c minutes inherited 82.91, train_s 1201.2', J(f'{ROOT}/duck-rl/submissions/wheel-r37c/submission.json')['train']['minutes_inherited']==82.91 and J(f'{ROOT}/duck-rl/submissions/wheel-r37c/submission.json')['train']['train_s']==1201.2)

# seed-band spend (old vs current .duckbench-home)
def wheel_seeds(pattern):
    u=set()
    for f in glob.glob(pattern):
        try:
            dd=J(f)
            if dd.get('challenge',{}).get('id')=='wheel':
                for s in dd.get('seeds',[]):
                    v=s.get('index',s.get('seed')) if isinstance(s,dict) else None
                    if isinstance(v,int): u.add(v)
        except: pass
    return u
u_old=wheel_seeds(f'{OLD}/.duckbench-home/runs/*/run.json')
u_cur=wheel_seeds(f'{ROOT}/.duckbench-home/runs/*/run.json')
chk('old clone wheel used 40-71 (32/32)', len([x for x in u_old if 40<=x<=71])==32)
chk('current worktree .duckbench-home wheel does NOT include 40-71', len([x for x in u_cur if 40<=x<=71])==0, str(len(u_cur)))
chk('wheel 320-383 unused in both old and current dbh', len([x for x in (u_old|u_cur) if 320<=x<=383])==0)
chk('wheel 128-191 & 256-319 not in old/current local dbh (listed exposed in K79)', len([x for x in (u_old|u_cur) if 128<=x<=191])==0 and len([x for x in (u_old|u_cur) if 256<=x<=319])==0)

# stale attribution statements in repo
results_md=open(f'{ROOT}/experiments/wheel-baseline-2026-12-16/RESULTS.md').read()
k77=open(f'{ROOT}/kb/K77-2026-12-16-campaign-results-cliff-wobbly-wheel-sumo.md').read()
k78=open(f'{ROOT}/kb/K78-2026-12-17-rounds-gpt-closeout-and-errata.md').read()
k79=open(f'{ROOT}/kb/K79-2026-12-17-wheel-r37-gpt-closeout-errata-and-fpool-decomposition.md').read()
packet=open(f'{ROOT}/duck-rl/docs/campaign-2026-12-16-rounds-gpt-consult-packet-v1-2026-12-17.md').read()
chk('RESULTS.md has stale claim ckpt-75005952 == board 5.08', 'ckpt-75005952（现役榜面权重，5.08 s）' in results_md)
chk('RESULTS.md has stale claim 5.08 = r37 chain', '榜面 5.08 条目 lko98p6zbtvt（"1 h 22 min"）= r37 链（train_s 82.2 min' in results_md)
chk('K77 has stale 5.08 = r37 chain ckpt-75005952', 'ckpt-75005952（榜面权重 5.08）' in k77 and '榜面保持 r37 链 5.08' in k77)
chk('K78 has wheel r37 chain 5.08 #3', 'wheel r37 链（5.08 #3）' in k78)
chk('K79 says 现役 wheel 保持 r37 链榜面 5.08', '现役 wheel 策略保持 r37 链榜面（5.08 #3' in k79)
chk('consult packet has ckpt-75005952 == current board 5.08', 'ckpt-75005952（现役榜面权重 5.08）' in packet)

# probe confound: our move host/additive feed; quacker run host raw
card=J('/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/experiments/wheel-wz-feed-probe-2026-12-20/audit/wheel_audit_move_card.json'); c=card.get('card',card); h=c['host']
chk('library move host kind walk; command vx .19 wz 0', h.get('kind')=='walk' and h.get('command')=={'vx':0.19,'vy':0,'wz':0})
wzresp=h['response']['slots']['wz']
chk('library move card wz != 0 falls 4/4 (flat floor)', all(r.get('falls')==4 for r in wzresp if r['cmd']!=0), str([(r['cmd'],r['falls']) for r in wzresp]))
q=J(f'{A}/quacker.duckscript.json')
chk('quacker run has body feed slots in addition to wz; only run feeds', list(q['nodes']['run']['feed'].keys())==['wz','body_0','body_1','body_2','body_3','body_4'])
chk('quacker run host raw is required for body slots (program.py rule)', 'feeds a slot other than vx, vy, wz without a raw trained move' in open(f'{ROOT}/duck-rl/duck_rl/program.py').read())
s=J(f'{A}/shpq.duckscript.json')
att_shpq=J(f'{A}/attempt_shpq.json')
chk('shpq single move on run+cruise', len(att_shpq['moves'])==1 and sorted(att_shpq['moves'][0]['nodes'])==['cruise','run'], str(att_shpq['moves']))
chk('shpq run/cruise identical params vx .19 and no feed', s['nodes']['run'].get('params')==s['nodes']['cruise'].get('params')=={'vx':0.19} and 'feed' not in s['nodes']['run'] and 'feed' not in s['nodes']['cruise'])

print(f'\nTOTAL PASS {sum(1 for _,c,_ in res if c)} FAIL {sum(1 for _,c,_ in res if not c)}')
