#!/usr/bin/env python3
"""P1 descriptive decomposition of the 64-seed wheel r37 G3-F panel (no new training/eval).

Reads the frozen F-leg panels (candidate = r37 chain endpoint ckpt-75005952,
reference = original E0 matched-step ckpt-75005952) and writes f_pool_decomposition.json.
The all-64-seed mean delta (DNF=15 s) is the only frozen-criterion statistic;
both-finished and DNF subsets are diagnostics only (result-conditioned selection).
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
PANELS = ROOT / "r37_wheel_theta" / "g3-panels" / "leg-f-e0"
OUT = Path(__file__).resolve().parent / "f_pool_decomposition.json"
DNF_S = 15.0


def main() -> None:
    cand = json.loads((PANELS / "candidate-e2_endpoint.json").read_text())
    ref = json.loads((PANELS / "reference-e0_orig.json").read_text())
    cm = {x["seed"]: x for x in cand["seeds"]}
    rm = {x["seed"]: x for x in ref["seeds"]}
    seeds = sorted(set(cm) & set(rm))

    def t(x: dict) -> float:
        return DNF_S if not x.get("finished") else float(x["result"])

    delta = {s: t(cm[s]) - t(rm[s]) for s in seeds}
    arr = np.array([delta[s] for s in seeds])
    both = [s for s in seeds if cm[s].get("finished") and rm[s].get("finished")]
    only_c = [s for s in seeds if (not cm[s].get("finished")) and rm[s].get("finished")]
    only_r = [s for s in seeds if cm[s].get("finished") and (not rm[s].get("finished"))]
    both_dnf = [s for s in seeds if (not cm[s].get("finished")) and (not rm[s].get("finished"))]

    out = {
        "source": {
            "candidate_panel": "r37_wheel_theta/g3-panels/leg-f-e0/candidate-e2_endpoint.json",
            "reference_panel": "r37_wheel_theta/g3-panels/leg-f-e0/reference-e0_orig.json",
            "seed_range": [256, 319], "n": len(seeds), "dnf_s": DNF_S,
        },
        "all_64": {
            "mean_delta_s": float(arr.mean()),
            "mean_delta_ms": round(float(arr.mean()) * 1000, 2),
            "median_delta_ms": round(float(np.median(arr)) * 1000, 2),
            "p90_delta_ms": round(float(np.percentile(arr, 90)) * 1000, 2),
            "worst_delta_ms": round(float(arr.max()) * 1000, 2),
            "best_delta_ms": round(float(arr.min()) * 1000, 2),
            "faster": int((arr < 0).sum()), "slower": int((arr > 0).sum()),
            "ties": int((arr == 0).sum()),
        },
        "partitions": {
            "both_finished": {
                "n": len(both),
                "mean_delta_ms": round(float(np.mean([delta[s] for s in both])) * 1000, 2),
                "contribution_to_full_mean_ms": round(float(sum(delta[s] for s in both) / len(seeds)) * 1000, 2),
            },
            "only_candidate_dnf": {
                "n": len(only_c), "seeds": only_c,
                "deltas_ms": [round(delta[s] * 1000, 1) for s in only_c],
                "contribution_to_full_mean_ms": round(float(sum(delta[s] for s in only_c) / len(seeds)) * 1000, 2),
            },
            "only_reference_dnf": {
                "n": len(only_r), "seeds": only_r,
                "deltas_ms": [round(delta[s] * 1000, 1) for s in only_r],
                "contribution_to_full_mean_ms": round(float(sum(delta[s] for s in only_r) / len(seeds)) * 1000, 2),
            },
            "both_dnf": {"n": len(both_dnf), "seeds": both_dnf},
        },
        "worst_contributors": [
            {"seed": s, "delta_ms": round(delta[s] * 1000, 1),
             "candidate_finished": bool(cm[s].get("finished")),
             "reference_finished": bool(rm[s].get("finished"))}
            for s in sorted(seeds, key=lambda s: -delta[s])[:8]
        ],
        "note": ("descriptive decomposition of the existing 64-seed F panel; all_64 mean delta is the "
                 "only frozen-criterion statistic; both_finished and DNF subsets are diagnostics only"),
    }
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
