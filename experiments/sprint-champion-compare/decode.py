import struct, sys, math
def load(p):
    b=open(p,'rb').read()
    assert b[:8]==b'DUCKTRJ1', b[:8]
    nq,fr=struct.unpack('<II', b[8:16])
    stride=nq+3
    vals=struct.unpack(f'<{fr*stride}f', b[16:16+4*fr*stride])
    frames=[vals[i*stride:(i+1)*stride] for i in range(fr)]
    return nq,fr,frames

if __name__ == "__main__":
    for name in ["quacker_s8","bonuck_s13","ours_s8"]:
        nq,fr,F=load(f"{name}.traj")
        tails=[F[i][nq:] for i in range(0,fr,50)]
        print(f"{name}: nq={nq} frames={fr} dur={(fr-1)/50:.2f}s  tail(f0)={[round(v,3) for v in F[0][nq:]]}")
