import struct
def load(p):
    b=open(p,'rb').read(); nq,fr=struct.unpack('<II', b[8:16]); st=nq+3
    v=struct.unpack(f'<{fr*st}f', b[16:]); return nq,fr,[v[i*st:(i+1)*st] for i in range(fr)]
def T(name):
    nq,fr,F=load(f"{name}.traj"); return [F[i][nq] for i in range(fr)], [F[i][0] for i in range(fr)]
qt,qx=T("quacker_s8"); ot,ox=T("ours_s8"); bt,bx=T("bonuck_s13")
def cross(s,l):
    for i,x in enumerate(s):
        if x>=l: return i/50
q_fin=cross(qx,4.5); o_fin=cross(ox,4.5); b_fin=cross(bx,4.5)
print(f"finish (root x>=4.5): champ={q_fin:.2f}s  ours={o_fin:.2f}s  bonuck={b_fin:.2f}s (ours-champ={o_fin-q_fin:+.2f})")
print("\nsegment deltas (root x) champ vs ours:")
for a,b in [(0,0.3),(0.3,0.5),(0.5,1.0),(1.0,1.5),(1.5,2.0),(2.0,q_fin)]:
    fq=int(round(a*50)); lq=int(round(b*50))
    print(f"  {a:.1f}-{b:.2f}s: champ Δx={qx[lq]-qx[fq]:.3f}m ({qx[lq]-qx[fq]:.3f}/{b-a:.2f}={ (qx[lq]-qx[fq])/(b-a):.2f}m/s)  ours Δx={ox[lq]-ox[fq]:.3f}m ({(ox[lq]-ox[fq])/(b-a):.2f}m/s)")
print("\nFINAL 0.3 s around the line (every 0.02 s):")
print(" t   | champ x  | ours x   | champ dx | ours dx")
for f in range(int(2.0*50), int(2.44*50)+1, 1):
    if f%2==0:
        print(f"{f/50:4.2f} | {qx[f]:7.3f} | {ox[f]:7.3f} | {qx[f]-qx[f-1]:8.3f} | {ox[f]-ox[f-1]:8.3f}")
