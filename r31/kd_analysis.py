import json
import numpy as np

def load(path):
    d = json.load(open(path))
    return {int(s['seed']): s for s in d['seeds']}

def trace_speed(s):
    tr = s.get('trace', [])
    return [float(t[4]) for t in tr]

def trace_y(s):
    tr = s.get('trace', [])
    return [float(t[2]) for t in tr]

def trace_z(s):
    tr = s.get('trace', [])
    return [float(t[3]) for t in tr]

def trace_x(s):
    tr = s.get('trace', [])
    return [float(t[1]) for t in tr]

def milestone(s, key):
    m = s.get('milestones', {})
    return m.get(key)

for cand, base, label in [('r31_L1_8_71.json','r28_P1_8_71.json','L1'),
                          ('r31_L2_8_71.json','r28_P1_8_71.json','L2'),
                          ('r31_L3_8_71.json','r28_P1_8_71.json','L3')]:
    cand_s = load(cand)
    base_s = load(base)
    print(f"=== {label} vs P1′ ===")
    # KD-03: start acceleration (first 2 trace points: t=2 and t=4; speed delta)
    accel_start = []
    for seed, s in cand_s.items():
        tr = s.get('trace', [])
        if len(tr) >= 2:
            v0, v1 = float(tr[0][4]), float(tr[1][4])
            t0, t1 = float(tr[0][0]), float(tr[1][0])
            if t1 > t0:
                accel_start.append((v1 - v0) / (t1 - t0))
    if accel_start:
        print(f"KD-03 start-speed delta (t=2→4): mean {np.mean(accel_start):+.3f} m/s/s, min {np.min(accel_start):+.3f}, max {np.max(accel_start):+.3f}, n={len(accel_start)}")
    # KD-04: mid-run speed and lateral offset (trace at t=8..12; mean speed and mean |y|)
    mid_speeds, mid_y = [], []
    for seed, s in cand_s.items():
        tr = s.get('trace', [])
        mid = [t for t in tr if 8 <= float(t[0]) <= 12]
        if mid:
            mid_speeds.append(np.mean([float(t[4]) for t in mid]))
            mid_y.append(np.mean([abs(float(t[2])) for t in mid]))
    if mid_speeds:
        print(f"KD-04 mid-run speed (t=8-12): mean {np.mean(mid_speeds):.3f} m/s, min {np.min(mid_speeds):.3f}, max {np.max(mid_speeds):.3f}")
        print(f"KD-04 mid-run |y| (t=8-12): mean {np.mean(mid_y):.3f} m, min {np.min(mid_y):.3f}, max {np.max(mid_y):.3f}")
    # KD-05: end speed (last trace point) and end z (pose)
    end_speeds, end_z = [], []
    for seed, s in cand_s.items():
        tr = s.get('trace', [])
        if tr:
            last = tr[-1]
            end_speeds.append(float(last[4]))
            end_z.append(float(last[3]))
    if end_speeds:
        print(f"KD-05 end speed (last trace): mean {np.mean(end_speeds):.3f} m/s, min {np.min(end_speeds):.3f}, max {np.max(end_speeds):.3f}")
        print(f"KD-05 end z (last trace): mean {np.mean(end_z):.3f} m, min {np.min(end_z):.3f}, max {np.max(end_z):.3f}")
    # KD-02/06: peak_height, score_reached_t, finish_t (milestones, precise)
    ph_t, ph_m = [], []
    sr_t, finish_t = [], []
    for seed, s in cand_s.items():
        m = s.get('milestones', {})
        if 'peak_height' in m:
            ph_t.append(m['peak_height']['t'])
            ph_m.append(m['peak_height']['m'])
        if 'score_reached_t' in m:
            sr_t.append(m['score_reached_t'])
        if 'finish_t' in m:
            finish_t.append(m['finish_t'])
    print(f"KD-02/06 peak_height t: mean {np.mean(ph_t):.2f} s, min {np.min(ph_t):.2f}, max {np.max(ph_t):.2f}")
    print(f"KD-02/06 peak_height m: mean {np.mean(ph_m):.3f} m, min {np.min(ph_m):.3f}, max {np.max(ph_m):.3f}")
    print(f"KD-02/06 score_reached_t: mean {np.mean(sr_t):.2f} s, min {np.min(sr_t):.2f}, max {np.max(sr_t):.2f}")
    print(f"KD-02/06 finish_t: mean {np.mean(finish_t):.2f} s, min {np.min(finish_t):.2f}, max {np.max(finish_t):.2f}")
    # KD-07: falls, first_fall_t
    falls = [s['falls'] for s in cand_s.values()]
    ff = [s.get('first_fall_t') for s in cand_s.values()]
    ff_known = [f for f in ff if f is not None]
    print(f"KD-07 falls: mean {np.mean(falls):.2f}, min {np.min(falls)}, max {np.max(falls)}, total {sum(falls)}")
    print(f"KD-07 first_fall_t: mean {np.mean(ff_known):.2f} s, min {np.min(ff_known):.2f}, max {np.max(ff_known):.2f}, n={len(ff_known)}")
    # fall fraction
    n_fall = sum(1 for f in falls if f > 0)
    print(f"KD-07 seeds with >=1 fall: {n_fall}/{len(falls)} ({100*n_fall/len(falls):.1f}%)")
    # per-seed delta summary
    deltas = [cand_s[seed]['result'] - base_s[seed]['result'] for seed in cand_s if seed in base_s]
    print(f"delta: mean {np.mean(deltas):+.4f}, min {np.min(deltas):+.4f}, max {np.max(deltas):+.4f}")
    wins = sum(1 for d in deltas if d < 0)
    print(f"wins (delta<0): {wins}/{len(deltas)} ({100*wins/len(deltas):.1f}%)")
    print()
