#!/usr/bin/env python3
"""ba60-sense fresh screen (prereg_ba60sense.md, frozen before any 1116+ consumption).

Candidate: duck-rl/submissions/sumo-ba60-sense (ba60 weights + opp_vel05 sense; ob/od/outward
use sense-extrapolated opponent position). Base: ba60, same pool rerun.
Pool: 1116-1147, panels camper + house:hard. PASS = camper delta>0 & P>=0.95 & hard delta>=-0.03.
Single test, no pooling across pools, no re-run on failure (K113 13c discipline).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent.parent / "experiments/sumo-2026-12-20/scripts"))
from panel_pipeline import simulate, CAMPER  # noqa: E402
from screen_r6_promote import paired_bootstrap  # noqa: E402

ROOT = HERE.parent.parent.parent
SENSE = ROOT / "duck-rl/submissions/sumo-ba60-sense"
BA60 = ROOT / "duck-rl/submissions/sumo-ba60"
RUNS = HERE / "runs"

S0, S1 = 1116, 1147


def load(label, s0, s1):
    import glob
    for f in sorted(glob.glob(str(RUNS / label / "*" / "run.json"))):
        d = json.loads(open(f).read())
        eps = d.get("match", d).get("episodes") or []
        if eps and eps[0]["seed"] == s0 and eps[-1]["seed"] == s1:
            return eps
    return None


def run_one(name, sub_dir, seed0, seed1):
    eps = {}
    for panel, opp in (("camper", str(CAMPER)), ("hard", "house:hard")):
        label = f"{name}__{panel}"
        cached = load(label, seed0, seed1)
        if cached:
            eps[panel] = cached
            print(f"[cached] {label}", flush=True)
            continue
        r = simulate(str(Path(sub_dir) / "submission.json"), opp, seed0, seed1, str(RUNS / label), label)
        eps[panel] = r["episodes"]
        w = sum(1 for e in eps[panel] if e.get("winner") == "a")
        l = sum(1 for e in eps[panel] if e.get("winner") == "b")
        print(f"[run] {label}: W{w} L{l} D{len(eps[panel]) - w - l}", flush=True)
    return eps


def main():
    e_cand = run_one("ba60sense", SENSE, S0, S1)
    e_base = run_one("base_ba60", BA60, S0, S1)
    res = {"seed0": S0, "seed1": S1, "prereg": "prereg_ba60sense.md"}
    verdict = True
    for panel in ("camper", "hard"):
        p = paired_bootstrap(e_cand[panel], e_base[panel])
        res[f"paired_ba60sense_vs_ba60__{panel}"] = p
        print(f"PAIRED ba60sense vs ba60 [{panel}]: {p}", flush=True)
    c = res["paired_ba60sense_vs_ba60__camper"]
    h = res["paired_ba60sense_vs_ba60__hard"]
    verdict = c["point_pts_delta"] > 0 and c["p_delta_gt_0"] >= 0.95 and h["point_pts_delta"] >= -0.03
    res["criteria"] = "camper delta>0 & P>=0.95 & hard delta>=-0.03"
    res["verdict"] = "PASS" if verdict else "FAIL"
    (HERE / f"results_ba60sense_{S0}_{S1}.json").write_text(json.dumps(res, indent=1) + "\n")
    print("VERDICT:", res["verdict"], flush=True)


if __name__ == "__main__":
    main()
