#!/usr/bin/env python3
"""R6 exploratory screen (2026-12-21). Zero-training mechanism probes on OUT-OF-POOL seeds.

Candidates (all scored as side 'a' against the panel opponent):
  base_ba60    : duck-rl/submissions/sumo-ba60 as-is (reference)
  fc1_best     : duck-rl/candidates/cand-sumo-fc1-best (layer-1 camper-injection arm, never screened)
  ba60_t3prog  : ba60 policy + T3 late-push program edges (t>=15 and lag<-0.10, bypass outward)

Panels: camper (experiments/sumo-2026-12-16/camper.json) and house-hard.
Seeds 200-235 (36 seeds x 2 sides = 72 rounds), disjoint from DEV 100-131 and SELECTION 132-167.

This is EXPLORATORY: it does not consume the frozen SELECTION pool and is not a gate verdict.
Gate-shaped readout (for direction only): hp = 2*wins + draws, max 144; frozen R5 bars camper>=113,
hard>=121 and >= ba60 same batch.
"""
import json
import shutil
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
R6 = HERE.parent
ROOT = R6.parent.parent
SCRIPTS = ROOT / "experiments/sumo-2026-12-20/scripts"
sys.path.insert(0, str(SCRIPTS))
from panel_pipeline import simulate, CAMPER, BA60_SUB  # noqa: E402

SEED0, SEED1 = 200, 235
EXPORTS = HERE / "exports"
RUNS = HERE / "runs"

T3_LATE_EDGE = {
    "if": "t >= 15 and lag < -0.10 and fresh < 0.5 and abs(ob) < 0.5 and cd < min(0.25, ring - 0.15)",
    "go": "push",
}


def build_exports():
    EXPORTS.mkdir(parents=True, exist_ok=True)
    # base_ba60
    dst = EXPORTS / "base_ba60"
    if not dst.exists():
        shutil.copytree(ROOT / "duck-rl/submissions/sumo-ba60", dst)
    # fc1_best
    dst = EXPORTS / "fc1_best"
    if not dst.exists():
        shutil.copytree(ROOT / "duck-rl/candidates/cand-sumo-fc1-best", dst)
    # ba60_t3prog: ba60 tree + merged program (pin is policy-derived, program surgery is pin-safe)
    dst = EXPORTS / "ba60_t3prog"
    if not dst.exists():
        shutil.copytree(ROOT / "duck-rl/submissions/sumo-ba60", dst)
        ba = json.loads((ROOT / "duck-rl/submissions/sumo-ba60/program.json").read_text())
        t3 = json.loads((ROOT / "duck-rl/candidates/cand-t3/program.json").read_text())
        assert "lag" not in ba["let"], "ba60 unexpectedly already has lag"
        ba["let"]["lag"] = t3["let"]["lag"]
        for node in ("home", "face"):
            until = ba["nodes"][node]["until"]
            assert not any(u.get("go") == "push" and "lag" in str(u.get("if", "")) for u in until)
            # insert the late edge right after the existing push edge
            idx = next(i for i, u in enumerate(until) if u.get("go") == "push")
            until.insert(idx + 1, dict(T3_LATE_EDGE))
        (dst / "program.json").write_text(json.dumps(ba, indent=1, ensure_ascii=False))
    return {
        "base_ba60": EXPORTS / "base_ba60",
        "fc1_best": EXPORTS / "fc1_best",
        "ba60_t3prog": EXPORTS / "ba60_t3prog",
    }


def summarize(eps):
    """eps: candidate is 'a'; swapped=True means candidate played side b."""
    w = l = d = 0
    pts = 0.0
    ends = Counter()          # end reason over ALL rounds
    win_ends = Counter()      # end reason over wins
    loss_ends = Counter()     # end reason over losses
    loss_last_node = Counter()
    fell = 0
    for e in eps:
        side = "b" if e["swapped"] else "a"
        win = e["winner"]
        if win == side:
            w += 1
            pts += 1.0
        elif win is None:
            d += 1
            pts += 0.5
        else:
            l += 1
        reason = e["end"].get("reason") if isinstance(e["end"], dict) else str(e["end"])
        ends[reason] += 1
        if win == side:
            win_ends[reason] += 1
        elif win is not None:
            loss_ends[reason] += 1
            seq = [(x["t"], x["node"]) for x in e["events"].get(side, []) if x["type"] == "node_enter"]
            if seq:
                loss_last_node[seq[-1][1]] += 1
        fell += e.get("fell_count", {}).get(side, 0) or 0
    n = len(eps)
    return {
        "rounds": n, "w": w, "l": l, "d": d,
        "hp": 2 * w + d, "hp_max": 2 * n, "pts": round(pts / n, 4),
        "ends": dict(ends), "win_ends": dict(win_ends), "loss_ends": dict(loss_ends),
        "loss_last_node": dict(loss_last_node), "falls": fell,
    }


def main():
    exports = build_exports()
    RUNS.mkdir(parents=True, exist_ok=True)
    results = {"format": "sumo-r6-exploratory-screen/1", "seeds": f"{SEED0}-{SEED1}",
               "note": "exploratory, out-of-pool; NOT a gate verdict", "candidates": {}}
    for cand, path in exports.items():
        for panel, opp in (("camper", str(CAMPER)), ("hard", "house:hard")):
            label = f"{cand}__{panel}"
            runs_dir = RUNS / label
            t0 = time.time()
            print(f"[screen] {label} ...", flush=True)
            out = simulate(str(path / "submission.json"), opp, SEED0, SEED1, str(runs_dir), label)
            s = summarize(out["episodes"])
            s["run_path"] = out["run_path"]
            s["wall_s"] = out["wall_s"]
            results["candidates"][label] = s
            print(f"[screen] {label}: hp={s['hp']}/{s['hp_max']} pts={s['pts']} "
                  f"w={s['w']} l={s['l']} d={s['d']} falls={s['falls']} ({time.time()-t0:.0f}s)", flush=True)
    (HERE / "results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n")
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
