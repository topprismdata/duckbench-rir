import struct
def load(p):
    b=open(p,'rb').read(); nq,fr=struct.unpack('<II', b[8:16]); st=nq+3
    v=struct.unpack(f'<{fr*st}f', b[16:]); return nq,fr,[v[i*st:(i+1)*st] for i in range(fr)]
def series(name):
    nq,fr,F=load(f"{name}.traj")
    xs=[F[i][0] for i in range(fr)]; ts=[F[i][nq] for i in range(fr)]
    # velocity per 0.1s (5 frames)
    return ts, xs
qs, qx = series("quacker_s8"); os_, ox = series("ours_s8")
bs, bx = series("bonuck_s13")
print(" t(s) | champ_x  v_champ | ours_x  v_ours | dX(ours-champ) | bonuck_x  v_bonuck")
prev={'q':0,'o':0,'b':0}
for k in range(0, 25):
    f=k*5
    t=k*0.1
    vq=(qx[f]-prev['q'])/0.1 if k>0 else 0
    vo=(ox[f]-prev['o'])/0.1 if k>0 else 0
    vb=(bx[f]-prev['b'])/0.1 if k>0 else 0
    print(f"{t:4.1f} | {qx[f]:6.3f}  {vq:6.3f} | {ox[f]:6.3f}  {vo:6.3f} | {ox[f]-qx[f]:+7.3f} | {bx[f]:6.3f}  {vb:6.3f}")
    prev={'q':qx[f],'o':ox[f],'b':bx[f]}
# times to reach 1,2,3,4 m forward and 4.5 torso
def cross(xs, level):
    for i,x in enumerate(xs):
        if x>=level: return i/50
    return None
print("\n time to root-x = 0.5/1.0/1.5/2.0/2.5/3.0 m:")
for lv in [0.5,1.0,1.5,2.0,2.5,3.0,3.5]:
    print(f"  {lv:.1f}m: champ={cross(qx,lv)} ours={cross(ox,lv)} bonuck={cross(bx,lv)}")
