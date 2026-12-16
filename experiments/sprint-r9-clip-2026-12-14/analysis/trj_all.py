import struct, statistics as st

def load(p):
    b=open(p,'rb').read(); nq,nf=struct.unpack('<II',b[8:16]); s=nq+3
    a=struct.unpack('<%df'%(nf*s),b[16:])
    return [a[i*s:(i+1)*s] for i in range(nf)]

def reach(fr): return [f[21] for f in fr]
def finish_t(v):
    for i,x in enumerate(v):
        if x>=4.5: return i/50.0
    return None
def t_to(thr,v):
    for i,x in enumerate(v):
        if x>=thr: return i/50.0
def v_at(v,t):
    i=int(round(t*50)); j=min(i+10,len(v)-1)
    return (v[j]-v[i])/((j-i)/50)

rows=[]
for s in range(24):
    ch=load(f'/tmp/champ_s{s}.traj'); ou=load(f'/tmp/ours_s{s}.traj')
    cr,orx=reach(ch),reach(ou)
    cf,of=finish_t(cr),finish_t(orx)
    rows.append(dict(seed=s,cf=cf,of=of,
        t05=(t_to(0.5,cr),t_to(0.5,orx)),
        t10=(t_to(1.0,cr),t_to(1.0,orx)),
        t20=(t_to(2.0,cr),t_to(2.0,orx)),
        t30=(t_to(3.0,cr),t_to(3.0,orx)),
        t40=(t_to(4.0,cr),t_to(4.0,orx)),
        v13=(v_at(cr,1.3),v_at(orx,1.3)),
        v16=(v_at(cr,1.6),v_at(orx,1.6)),
        v18=(v_at(cr,1.8),v_at(orx,1.8))))

def summ(key):
    ds=[]
    for r in rows:
        a,b=r[key]
        if a is not None and b is not None: ds.append(b-a)
    return st.median(ds)*1000, sum(1 for d in ds if d<0), len(ds)

print("=== time-to-X delta (ours - champ, ms); neg=faster ===")
for k in ['t05','t10','t20','t30','t40']:
    m,w,n=summ(k); print(f"  {k}: median {m:+.1f} ms  ours faster {w}/{n}")

gaps=[(r['of']-r['cf'])*1000 for r in rows if r['of'] and r['cf']]
print(f"\n=== finish gap: median {st.median(gaps):+.0f} ms, ours faster {sum(1 for g in gaps if g<0)}/{len(gaps)}")
print(f"    champ fin median {st.median([r['cf'] for r in rows if r['cf']]):.3f}s  ours {st.median([r['of'] for r in rows if r['of']]):.3f}s")

print("\n=== speed delta at t (ours-champ, m/s); neg=slower ===")
for k in ['v13','v16','v18']:
    ds=[r[k][1]-r[k][0] for r in rows]
    print(f"  {k}: median {st.median(ds):+.3f}  champ mean {st.mean([r[k][0] for r in rows]):.3f}  ours mean {st.mean([r[k][1] for r in rows]):.3f}")

# champion finish node handoff timing: champ switches finish->extend->line at t>=1.8/2.0
# ours: single finish node from t=1.8, no phase change
print("\n=== per-seed detail ===")
for r in rows[:8]:
    print(f"  s{r['seed']:2} champ {r['cf']:.2f} ours {r['of']:.2f} gap {(r['of']-r['cf'])*1000:+.0f}ms | v@1.6 c{r['v16'][0]:.2f} o{r['v16'][1]:.2f}")
