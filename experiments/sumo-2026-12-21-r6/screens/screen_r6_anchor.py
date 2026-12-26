#!/usr/bin/env python3
"""R6 anchor screen (2026-12-21). Endgame center-anchor program surgery, zero training.

Hypothesis (rival fingerprints + ba60 loss chain): ba60 loses on distance at timeout because
its endgame home/face loop stalemates against a pusher (home vx0.19 vs opponent push, 65% of
losses are timeouts). quacker (board 1777) holds center with crouch@2 + stand-still@2, 0 falls.
Test: add an endgame anchor node that takes over when the push edge dies (t>=14) and holds
the center with a static move until pushed out (cd>0.15 -> home re-entry hysteresis).

Variants (single-variable ladder over ba60):
  base_ba60     : reference, no anchor node
  end_stand14   : anchor @ t>=14 & cd<0.10, bound base-stand-still@2, exit cd>0.15
  end_crouch14  : same, bound base-crouch@2 (low CoG, hard-world trained, own fall guard)
  end_crouch10  : crouch anchor from t>=10 (trades 4 s of push window for anchor time)

Panels: camper + house-hard, seeds 200-235 (out-of-pool). EXPLORATORY: not a gate verdict.
Reference (R6 exploratory, same seeds/panels): ba60 camper 76/144 hard 75/144, falls 29/26.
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

BA60 = ROOT / "duck-rl/submissions/sumo-ba60"
CROUCH = {"move": "base-crouch@2", "pin": "mv_a663985ad53a"}
STAND_STILL = {"move": "base-stand-still@2", "pin": "mv_1ecfe3edffcb"}

ANCHOR_NODE = {
    "skill": "stand",
    "until": [
        {"if": "cd > 0.15", "go": "home"},
    ],
}


def anchor_edge(t_start):
    return {"if": f"t >= {t_start} and cd < 0.10", "go": "anchor"}


def build_exports():
    EXPORTS.mkdir(parents=True, exist_ok=True)
    specs = {
        "base_ba60": None,
        "end_stand14": (14.0, STAND_STILL),
        "end_crouch14": (14.0, CROUCH),
        "end_crouch10": (10.0, CROUCH),
    }
    out = {}
    for cand, spec in specs.items():
        dst = EXPORTS / cand
        if dst.exists():
            out[cand] = dst
            continue
        shutil.copytree(BA60, dst)
        if spec is None:
            out[cand] = dst
            continue
        t_start, mv = spec
        prog = json.loads((BA60 / "program.json").read_text())
        assert "anchor" not in prog["nodes"], "ba60 unexpectedly already has anchor"
        for node in ("home", "face"):
            until = prog["nodes"][node]["until"]
            assert until[0].get("if") == "fallen", f"{node} until[0] is not the fallen edge"
            until.insert(1, anchor_edge(t_start))
        prog["nodes"]["anchor"] = json.loads(json.dumps(ANCHOR_NODE))
        (dst / "program.json").write_text(json.dumps(prog, indent=1, ensure_ascii=False))
        sub = json.loads((BA60 / "submission.json").read_text())
        sub["moves"].append({
            "nodes": ["anchor"],
            "move": mv["move"],
            "pin": mv["pin"],
            "host": "raw",
            "command": {"anchor": {}},
        })
        (dst / "submission.json").write_text(json.dumps(sub, indent=1, ensure_ascii=False))
        out[cand] = dst
    return out


def summarize(eps):
    """eps: candidate is 'a'; swapped=True means candidate played side b."""
    w = l = d = 0
    pts = 0.0
    ends = Counter()
    win_ends = Counter()
    loss_ends = Counter()
    loss_last_node = Counter()
    fell = 0
    # FIX (K109/K110 errata): in the run.json match schema `sides.a` is ALWAYS the
    # submission (own) duck and `winner`/`events`/`fell_count` keys 'a'/'b' follow the
    # sides map, independent of `swapped` (swapped only marks which spawn/start
    # position the submission took). Count our wins as winner == "a".
    for e in eps:
        win = e["winner"]
        if win == "a":
            w += 1
            pts += 1.0
        elif win is None:
            d += 1
            pts += 0.5
        else:
            l += 1
        reason = e["end"].get("reason") if isinstance(e["end"], dict) else str(e["end"])
        ends[reason] += 1
        if win == "a":
            win_ends[reason] += 1
        elif win is not None:
            loss_ends[reason] += 1
            seq = [(x["t"], x["node"]) for x in e["events"].get("a", []) if x["type"] == "node_enter"]
            if seq:
                loss_last_node[seq[-1][1]] += 1
        fell += e.get("fell_count", {}).get("a", 0) or 0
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
    results = {"format": "sumo-r6-anchor-screen/1", "seeds": f"{SEED0}-{SEED1}",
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
    (HERE / "results_anchor.json").write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n")
    print("DONE", flush=True)


if __name__ == "__main__":
    main()