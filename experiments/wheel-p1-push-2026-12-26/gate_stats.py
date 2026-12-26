#!/usr/bin/env python3
"""Wheel P1 gate stats (PREREG s3): paired Δ = candidate − reference (negative = faster),
paired by seed ordinal; mean Δ ≤ −0.084 s AND paired-t 95% CI upper < 0 → S gate PASS.
Also: bootstrap CI, faster count, DNF counts, per-seed table. Deterministic (numpy only).

Usage: python3 gate_stats.py gate/panel-cand-1360-1487.json gate/panel-ref-1360-1487.json
"""
import json, math, sys
from pathlib import Path
import numpy as np


def rows(path):
    d = json.loads(Path(path).read_text())
    seeds = d["seeds"]
    out = {}
    if isinstance(seeds, dict):
        it = ((int(k), v) for k, v in seeds.items())
    else:
        it = ((p.get("seed", p.get("ordinal", i)), p) for i, p in enumerate(seeds))
    for ordinal, p in it:
        r = p["result"] if isinstance(p, dict) else p
        out[int(ordinal)] = float(r)
    return d.get("result"), out


def main():
    cand_paths, ref_paths = sys.argv[1:-1:2], sys.argv[2::2]
    cand_res, cand = {}, {}
    for pth in cand_paths:
        res, rows_ = rows(pth)
        cand_res, cand = res, {**cand, **rows_}
    ref_res, ref = {}, {}
    for pth in ref_paths:
        res, rows_ = rows(pth)
        ref_res, ref = res, {**ref, **rows_}
    ordinals = sorted(set(cand) & set(ref))
    if len(ordinals) != 128:
        print(f"NOTE: gate pool size {len(ordinals)} != 128 (self-check mode?)")
    c = np.array([cand[o] for o in ordinals])
    r = np.array([ref[o] for o in ordinals])
    d = c - r  # Δ = candidate − reference (negative = faster)
    n = len(d)
    mean = float(d.mean())
    sd = float(d.std(ddof=1))
    se = sd / math.sqrt(n)
    # paired-t 95% CI (t_{0.975, n-1} via interpolation-free exact for df=127: 1.9787)
    tcrit = 1.978715  # df=127
    lo, hi = mean - tcrit * se, mean + tcrit * se
    # bootstrap 10k (deterministic seed)
    rng = np.random.default_rng(20261226)
    idx = rng.integers(0, n, size=(10000, n))
    boot = d[idx].mean(axis=1)
    blo, bhi = float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))
    faster = int((d < 0).sum())
    dnf_c = int((c >= 15).sum())
    dnf_r = int((r >= 15).sum())

    def bh(xs):
        s = sorted(xs.tolist())
        return float(np.mean(s[: len(s) // 2]))

    gate_pass = (mean <= -0.084) and (hi < 0)
    print(f"n={n}")
    print(f"cand: result={cand_res} bh32={bh(c):.4f} mean={c.mean():.3f} DNF={dnf_c}")
    print(f"ref : result={ref_res} bh32={bh(r):.4f} mean={r.mean():.3f} DNF={dnf_r}")
    print(f"paired Δ (cand−ref): mean={mean:+.4f} sd={sd:.4f} t95CI=[{lo:+.4f}, {hi:+.4f}] "
          f"boot95CI=[{blo:+.4f}, {bhi:+.4f}] faster={faster}/{n}")
    print(f"S GATE (mean ≤ −0.084 AND tCI upper < 0): {'PASS' if gate_pass else 'FAIL'}")
    out = dict(n=n, cand_result=cand_res, ref_result=ref_res,
               cand_bh=bh(c), ref_bh=bh(r), cand_mean=float(c.mean()), ref_mean=float(r.mean()),
               dnf_cand=dnf_c, dnf_ref=dnf_r, delta_mean=mean, delta_sd=sd,
               t_lo=lo, t_hi=hi, boot_lo=blo, boot_hi=bhi, faster=faster,
               gate_pass=bool(gate_pass),
               per_seed={str(o): {"cand": cand[o], "ref": ref[o], "delta": float(cand[o] - ref[o])}
                         for o in ordinals})
    outp = Path(cand_paths[0]).with_name("gate-stats.json")
    outp.write_text(json.dumps(out, indent=1))
    print("wrote", outp)


if __name__ == "__main__":
    main()
