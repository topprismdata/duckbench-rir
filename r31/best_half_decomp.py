import json

def load(path):
    d = json.load(open(path))
    return {int(s['seed']): float(s['result']) for s in d['seeds']}

def best_half_seeds(times, n=32):
    return set(s for s, t in sorted(times.items(), key=lambda kv: kv[1])[:n])

def best_half_val(times, seed_set):
    return sum(times[s] for s in seed_set) / len(seed_set)

def decomp(cand_path, base_path, label):
    cand = load(cand_path)
    base = load(base_path)
    seeds = sorted(set(cand) & set(base))
    c = {s: cand[s] for s in seeds}
    b = {s: base[s] for s in seeds}
    A = best_half_seeds(b)         # baseline best-half (32)
    D = best_half_seeds(c)         # candidate best-half (32)
    B_A = best_half_val(b, A)      # baseline best-half value
    B_D = best_half_val(c, D)      # candidate best-half value
    fixed = sum(c[s] - b[s] for s in A) / len(A)   # per-seed delta on A
    B_A_c = sum(c[s] for s in A) / len(A)          # candidate's value on A
    B_A_b = B_A                                     # baseline's value on A
    delta_fixed = B_A_c - B_A_b                     # fixed-seed improvement (candidate on A vs baseline on A)
    reselect = B_D - B_A_c                          # reselection effect (candidate on D vs candidate on A)
    total = B_D - B_A_b                             # total
    # note: B_D - B_A_b = (B_A_c - B_A_b) + (B_D - B_A_c) = delta_fixed + reselect
    print(f"=== {label} (seeds={len(seeds)}) ===")
    print(f"A=baseline best-half {len(A)} seeds, D=candidate best-half {len(D)} seeds")
    print(f"baseline best-half value (B_A) = {B_A:.4f}")
    print(f"candidate best-half value (B_D) = {B_D:.4f}")
    print(f"total delta (cand - base) = {total:+.4f}")
    print(f"delta_fixed (candidate on A vs baseline on A) = {delta_fixed:+.4f}")
    print(f"delta_reselect (candidate on D vs candidate on A) = {reselect:+.4f}  (must be <= 0)")
    print(f"check: delta_fixed + delta_reselect = {delta_fixed+reselect:+.4f} (== total: {total:+.4f})")
    # four-set partition
    inter = A & D
    only_A = A - D
    only_D = D - A
    neither = set(seeds) - (A | D)
    print(f"four-set partition: A∩D={len(inter)}, A∖D={len(only_A)}, D∖A={len(only_D)}, neither={len(neither)} (|A∖D|=|D∖A|: {len(only_A)} vs {len(only_D)})")
    # Jaccard
    jac = len(inter) / len(A | D)
    print(f"Jaccard(A,D) = {jac:.4f}")
    # quartile grouping by baseline rank
    sorted_base = sorted(seeds, key=lambda s: b[s])
    n = len(sorted_base)
    q_size = n // 4
    for qi, (lo, hi) in enumerate([(0, q_size), (q_size, 2*q_size), (2*q_size, 3*q_size), (3*q_size, n)]):
        grp = sorted_base[lo:hi]
        vals = [c[s] - b[s] for s in grp]
        print(f"  Q{qi+1} (baseline rank {lo+1}-{hi}, n={len(grp)}): mean delta {sum(vals)/len(vals):+.4f} s, per-seed wins {sum(1 for v in vals if v<0)}/{len(vals)}")
    # per-seed improvements, sorted by baseline rank
    print("per-seed deltas (by baseline rank, 0-based):")
    for s in sorted_base:
        print(f"  seed {s}: base {b[s]:.4f}, cand {c[s]:.4f}, delta {c[s]-b[s]:+.4f} {'WIN' if c[s]-b[s]<0 else 'LOSS'}")
    return A, D

A1, D1 = decomp('r31_L1_8_71.json', 'r28_P1_8_71.json', 'L1 vs P1′')
A2, D2 = decomp('r31_L2_8_71.json', 'r28_P1_8_71.json', 'L2 vs P1′')
A3, D3 = decomp('r31_L3_8_71.json', 'r28_P1_8_71.json', 'L3 vs P1′')
