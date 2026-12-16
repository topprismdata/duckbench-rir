import struct, json, math

def load(p):
    b = open(p,'rb').read()
    assert b[:8]==b'DUCKTRJ1'
    nq, nf = struct.unpack('<II', b[8:16])
    stride = nq+3
    assert len(b)==16+4*nf*stride, (len(b), 16+4*nf*stride)
    arr = struct.unpack('<%df'%(nf*stride), b[16:])
    fr = [arr[i*stride:(i+1)*stride] for i in range(nf)]
    return nq, nf, fr

def reach_x(fr):
    return [f[21] for f in fr]  # tail[0]=torso_reach
def rootx(fr):
    return [f[0] for f in fr]

nq,nf,ch = load('/tmp/champ_s8.traj')
_,_,ou = load('/tmp/ours_s8.traj')
print('nq',nq,'nf',nf)
cr, orx = reach_x(ch), reach_x(ou)
cx, ox = rootx(ch), rootx(ou)
print(f"champ final reach={cr[-1]:.3f} x={cx[-1]:.3f}")
print(f"ours  final reach={orx[-1]:.3f} x={ox[-1]:.3f}")

def t_to(thr, vals):
    for i,v in enumerate(vals):
        if v>=thr: return i/50.0
    return None
print("\n=== time to torso_reach X (s) ===")
print("X     champ   ours    delta")
for X in [0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0,4.5]:
    tc, to = t_to(X,cr), t_to(X,orx)
    if tc and to: print(f"{X:.1f}   {tc:.3f}  {to:.3f}  {to-tc:+.3f}")
    else: print(f"{X:.1f}   {tc}  {to}")

print("\n=== speed per 0.5s window (m/s, torso_reach) ===")
print("t     champ  ours")
for i in range(0, min(len(cr),len(orx))-25, 25):
    vc=(cr[i+25]-cr[i])/0.5; vo=(orx[i+25]-orx[i])/0.5
    print(f"{i/50:.1f}   {vc:.2f}  {vo:.2f}")

print("\n=== torso_reach - root_x (lean) ===")
for i in [10,25,50,75,100]:
    print(f"t={i/50:.1f} champ {ch[i][21]-ch[i][0]:.3f}  ours {ou[i][21]-ou[i][0]:.3f}")
