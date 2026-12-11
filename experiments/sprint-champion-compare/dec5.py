import struct
def load(p):
    b=open(p,'rb').read(); nq,fr=struct.unpack('<II', b[8:16]); st=nq+3
    v=struct.unpack(f'<{fr*st}f', b[16:]); return [v[i*st:(i+1)*st] for i in range(fr)]
def info(name):
    F=load(name+".traj"); t=[f[-3] for f in F]; x=[f[0] for f in F]
    fin=next((i/50 for i,v in enumerate(x) if v>=4.5), None)
    reach=max(f[-3] for f in F)
    return dict(finish=fin, maxreach=round(reach,3), endx=round(x[-1],3), fell_frame=next((i for i,f in enumerate(F) if f[3]<0.5), None))
for n in ["quacker_s8","ours_s8","bonuck_s13"]:
    print(n, info(n))
