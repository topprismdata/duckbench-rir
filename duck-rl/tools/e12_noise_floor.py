"""E12 W0-T-1 — the noise floor of the best-half score, from EXISTING packs (zero sim runs).

Why: every "4 ms improvement" claim in this campaign was compared against an unmeasured noise band.
The quantity that decides whether a rank comparison is meaningful is the SEED-SAMPLING noise of the
official best-half statistic, not determinism: the sim is deterministic per seed, so re-running the
same checkpoint on the same seeds reproduces byte-identical results (the repo's 111 ts_eval records
contain no repeated checkpoint). What varies is which seeds you draw.

    J = mean of the fastest result_n of n seeds        (official rule: result_rule / result_n)

This script bootstraps J over the per-seed results of an existing pack and reports:
    delta_min = half-width of the 95% bootstrap interval of J

Any two-arm comparison whose |ΔJ| is below delta_min is WITHIN NOISE and must not be reported as an
effect. Also reports the paired (same-seed) variant when both arms are given, which is tighter.

Usage:
    python tools/e12_noise_floor.py --pack t1-sn3-ref
    python tools/e12_noise_floor.py --pack-a t1-sn3-ref --pack-b sn1_839_supp   # paired
"""
from __future__ import annotations

import argparse
import glob
import json
import random
import statistics
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CANDIDATES = [REPO / "home" / "evals",
              REPO.parents[1] / "duckbench-rir" / "duck-rl" / "home" / "evals"]


def find_pack(name: str) -> Path:
    for d in CANDIDATES:
        for p in glob.glob(str(d / "*" / "summary.json")):
            if Path(p).parent.name == name:
                return Path(p)
    raise SystemExit(f"pack {name!r} not found under {[str(c) for c in CANDIDATES]}")


def load(path: Path) -> tuple[dict, dict[int, float]]:
    rec = json.loads(path.read_text(encoding="utf-8"))
    by_seed = {int(e["seed"]): float(e["result"])
               for e in (rec.get("per_seed") or []) if e.get("result") is not None}
    return rec, by_seed


def best_half(xs: list[float], k: int) -> float:
    return sum(sorted(xs)[:k]) / k


def bootstrap_ci(xs: list[float], k: int, b: int, seed: int) -> tuple[float, float, float]:
    rng = random.Random(seed)
    n = len(xs)
    vals = sorted(best_half([rng.choice(xs) for _ in range(n)], k) for _ in range(b))
    lo, hi = vals[int(.025 * b)], vals[int(.975 * b)]
    return lo, hi, (hi - lo) / 2


def rule(rec: dict) -> tuple[str, int, int]:
    return (rec.get("result_rule") or "best_half"), int(rec.get("result_n") or 0), int(rec.get("n") or 0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", default=None)
    ap.add_argument("--pack-a", default=None)
    ap.add_argument("--pack-b", default=None)
    ap.add_argument("--bootstrap", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()

    if a.pack:
        rec, bs = load(find_pack(a.pack))
        rl, k, n = rule(rec)
        xs = list(bs.values())
        J = best_half(xs, k)
        lo, hi, half = bootstrap_ci(xs, k, a.bootstrap, a.seed)
        print(f"pack          : {a.pack}  (rule={rl}, best {k} of {n})")
        print(f"seeds         : {len(xs)}   result sd={statistics.pstdev(xs):.4f} s")
        print(f"J (best-half) : {J:.5f} s")
        print(f"95% CI        : [{lo:.5f}, {hi:.5f}] s")
        print(f"delta_min     : {half * 1000:.2f} ms   <- comparisons below this are WITHIN NOISE")
        print(f"determinism   : repeat-run noise ~0 (sim is deterministic per seed); "
              f"delta_min is the seed-sampling floor")
        return 0

    if not (a.pack_a and a.pack_b):
        raise SystemExit("give --pack, or --pack-a and --pack-b")

    ra, A = load(find_pack(a.pack_a))
    rb, B = load(find_pack(a.pack_b))
    rl, k, n = rule(ra)
    common = sorted(set(A) & set(B))
    if not common:
        raise SystemExit("no common seeds -> cannot pair")
    d = [B[s] - A[s] for s in common]          # paired same-seed differences
    rng = random.Random(a.seed)
    boots = sorted(statistics.mean([rng.choice(d) for _ in d]) for _ in range(a.bootstrap))
    lo, hi = boots[int(.025 * a.bootstrap)], boots[int(.975 * a.bootstrap)]
    JA = best_half([A[s] for s in common], k)
    JB = best_half([B[s] for s in common], k)
    print(f"paired arms   : {a.pack_a} vs {a.pack_b}  ({len(common)} common seeds)")
    print(f"J_A={JA:.5f}  J_B={JB:.5f}  ΔJ={JB - JA:+.5f} s")
    print(f"paired mean Δ : {statistics.mean(d):+.5f} s   95% CI [{lo:+.5f}, {hi:+.5f}]")
    print(f"paired delta_min: {(hi - lo) / 2 * 1000:.2f} ms")
    print("verdict       :", "RESOLVABLE" if abs(JB - JA) > (hi - lo) / 2 else "WITHIN NOISE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())