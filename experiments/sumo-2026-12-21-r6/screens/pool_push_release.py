#!/usr/bin/env python3
"""Pooled 64-seed verdict for push-release (K113 §13b amendment, frozen before pool 2).

Pool 1052-1083 (verdict FAIL under §13's per-pool P>=0.90 gate) + pool 1084-1115,
episodes concatenated, single paired_bootstrap over 64 seeds.
Amended criteria: camper delta > 0 AND P(delta>0) >= 0.95 AND hard delta >= -0.03.
Pool 1 data enters as-is (no exclusion, no reweighting).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from screen_r6_anchor import BA60, RUNS  # noqa: E402
from screen_r6_promote import paired_bootstrap  # noqa: E402
from screen_push_release import load  # noqa: E402

POOLS = ((1052, 1083), (1084, 1115))


def main():
    res = {"pools": [list(p) for p in POOLS], "criteria": "camper delta>0 & P>=0.95 & hard delta>=-0.03"}
    for panel in ("camper", "hard"):
        cand, base = [], []
        for s0, s1 in POOLS:
            c = load(f"release14__{panel}", s0, s1)
            b = load(f"base_ba60__{panel}", s0, s1)
            assert c and b, f"missing episodes for {panel} pool {s0}-{s1}"
            cand += c
            base += b
        p = paired_bootstrap(cand, base)
        res[f"pooled_release14_vs_ba60__{panel}"] = p
        print(f"POOLED release14 vs ba60 [{panel}]: {p}", flush=True)
    cp = res["pooled_release14_vs_ba60__camper"]
    hp = res["pooled_release14_vs_ba60__hard"]
    verdict = cp["point_pts_delta"] > 0 and cp["p_delta_gt_0"] >= 0.95 and hp["point_pts_delta"] >= -0.03
    res["verdict"] = "PASS" if verdict else "FAIL"
    print(f"VERDICT (§13b): {res['verdict']}", flush=True)
    (HERE / "results_push_release_pooled.json").write_text(json.dumps(res, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())