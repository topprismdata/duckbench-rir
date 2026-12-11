import struct
def load(p):
    b=open(p,'rb').read(); nq,fr=struct.unpack('<II',b[8:16]); st=nq+3
    v=struct.unpack(f'<{fr*st}f',b[16:]); return [v[i*st:(i+1)*st] for i in range(fr)]
def report(name, seed):
    F=load(name+".traj")
    # fall = upright dot (qpos[3:7]=quat w,x,y,z) -> z-axis up component = 1-2*(x^2+y^2)
    up=lambda f: 1-2*(f[4]**2+f[5]**2)
    x=[f[0] for f in F]
    fin=next((i/50 for i,v in enumerate(x) if v>=4.5), None)
    below=[i/50 for i,f in enumerate(F) if up(f)<0.5]
    # first time it drops below and the min
    first=below[0] if below else None
    print(f"{name} (seed{seed}): finish_root_x={fin}  min_upright={min(up(f) for f in F):.3f}  first_up<0.5 at t={first}  frames_up<0.5: {len(below)}")
report("quacker_s8",8); report("ours_s8",8); report("bonuck_s13",13)
print("\n--- bonuck exact: upright crossing & when torso-reach (tail0) hits 4.5 ---")
F=load("bonuck_s13.traj")
up=lambda f: 1-2*(f[4]**2+f[5]**2)
tr=[f[-3] for f in F]; x=[f[0] for f in F]
print("root x>=4.5 at", next((i/50 for i,v in enumerate(x) if v>=4.5),None),
      "| torso_reach>=4.5 at", next((i/50 for i,v in enumerate(tr) if v>=4.5),None),
      "| up<0.5 first at", next((i/50 for i,f in enumerate(F) if up(f)<0.5),None))
