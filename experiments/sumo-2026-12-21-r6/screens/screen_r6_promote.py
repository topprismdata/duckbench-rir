#!/usr/bin/env python3
"""R6 promotion screen (2026-12-21). Fresh-pool paired arbitration: anchor vs ba60.

Why a fresh pool: 8-39 is EXCLUDED (touched, K104 registry) and 200-235 was exposed by the
K108 exploratory screens (and 232-235 overlaps the FINAL pool 232-263 -> disclosed). Paired
deltas stay valid under exposure, but absolute levels do not; 264-295 is untouched by any
disclosed discipline, same 32-seed scale as the gate/confirm screens.

Cross-pool evidence so far (pts, camper/hard):
  8-39   : ba60 0.4609/0.4688 | crouch14 0.6328/0.5391 | crouch10 0.6250/0.4766
  200-235: ba60 0.5278/0.5208 | crouch14 0.5347/0.5139 | crouch10 0.5625/0.5417
  -> anchor direction positive in 11/12 cells; magnitudes pool-dependent. crouch10 is the
     only variant positive on BOTH panels in BOTH pools. This screen arbitrates on fresh seeds.

Candidates: base_ba60 (paired reference), end_crouch14, end_crouch10 (exports already built
by screen_r6_anchor.py; rebuilt here if missing). Panels: camper + house-hard.
Analysis: per-round paired hp delta (cand - base), seed-level bootstrap 10k, 95% CI.
EXPLORATORY: not a gate verdict; submission decision per K108 L1 + K109.
"""
import json
import random
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from screen_r6_anchor import (ANCHOR_NODE, anchor_edge, CROUCH, BA60, EXPORTS, RUNS,
                              simulate, summarize, CAMPER)  # noqa: E402

SEED0, SEED1 = 264, 295  # fresh pool, untouched by any disclosed discipline
CANDS = ("base_ba60", "end_crouch14", "end_crouch10")
PANELS = (("camper", str(CAMPER)), ("hard", "house:hard"))


def build_export(name):
    dst = EXPORTS / name
    if dst.exists():
        return dst
    shutil.copytree(BA60, dst)
    if name == "base_ba60":
        return dst
    t_start = 14.0 if name == "end_crouch14" else 10.0
    prog = json.loads((BA60 / "program.json").read_text())
    for node in ("home", "face"):
        until = prog["nodes"][node]["until"]
        assert until[0].get("if") == "fallen", f"{node} until[0] is not the fallen edge"
        until.insert(1, anchor_edge(t_start))
    prog["nodes"]["anchor"] = json.loads(json.dumps(ANCHOR_NODE))
    (dst / "program.json").write_text(json.dumps(prog, indent=1, ensure_ascii=False))
    sub = json.loads((BA60 / "submission.json").read_text())
    sub["moves"].append({"nodes": ["anchor"], "move": CROUCH["move"], "pin": CROUCH["pin"],
                         "host": "raw", "command": {"anchor": {}}})
    (dst / "submission.json").write_text(json.dumps(sub, indent=1, ensure_ascii=False))
    return dst


def hp_of(eps):
    """(seed, side) -> hp for that round; candidate is 'a' unless swapped."""
    out = {}
    for e in eps:
        # run.json: sides.a is always the submission; winner 'a' = own win (K109 errata)
        win = e["winner"]
        hp = 2 if win == "a" else (1 if win is None else 0)
        out[(e["seed"], "b" if e["swapped"] else "a")] = hp
    return out


def paired_bootstrap(cand_eps, base_eps, n=10000, rng=None):
    """Seed-level bootstrap of mean pts delta (cand - base). pts = hp/(2*rounds)."""
    rng = rng or random.Random(20261221)
    c, b = hp_of(cand_eps), hp_of(base_eps)
    keys = sorted(set(c) & set(b))
    assert len(keys) == len(c) == len(b), f"key mismatch {len(c)} vs {len(b)}"
    seeds = sorted({s for s, _ in keys})
    by_seed = {s: [c[(s, sd)] - b[(s, sd)] for sd in ("a", "b") if (s, sd) in c] for s in seeds}
    rounds = len(keys)
    def mean_delta(sample_seeds):
        num = sum(sum(by_seed[s]) for s in sample_seeds)
        den = 2 * sum(len(by_seed[s]) for s in sample_seeds)
        return num / den
    point = mean_delta(seeds)
    boots = sorted(mean_delta([rng.choice(seeds) for _ in seeds]) for _ in range(n))
    lo, hi = boots[int(0.025 * n)], boots[int(0.975 * n)]
    return {"point_pts_delta": round(point, 4), "ci95": [round(lo, 4), round(hi, 4)],
            "rounds": rounds, "n_seeds": len(seeds),
            "p_delta_gt_0": round(sum(1 for x in boots if x > 0) / n, 4)}


def main():
    RUNS.mkdir(parents=True, exist_ok=True)
    results = {"format": "sumo-r6-promote/1", "seeds": f"{SEED0}-{SEED1}",
               "note": "fresh pool; exploratory arbitration, not a gate verdict",
               "candidates": {}, "paired": {}}
    eps_store = {}
    for cand in CANDS:
        path = build_export(cand)
        for panel, opp in PANELS:
            label = f"{cand}__{panel}"
            t0 = time.time()
            print(f"[promote] {label} ...", flush=True)
            out = simulate(str(path / "submission.json"), opp, SEED0, SEED1,
                           str(RUNS / label), label)
            eps_store[label] = out["episodes"]
            s = summarize(out["episodes"])
            s["run_path"] = out["run_path"]
            s["wall_s"] = out["wall_s"]
            results["candidates"][label] = s
            print(f"[promote] {label}: hp={s['hp']}/{s['hp_max']} pts={s['pts']} "
                  f"w={s['w']} l={s['l']} d={s['d']} falls={s['falls']} ({time.time()-t0:.0f}s)",
                  flush=True)
    for panel, _ in PANELS:
        for cand in CANDS[1:]:
            key = f"{cand}__{panel}"
            results["paired"][key] = paired_bootstrap(eps_store[key], eps_store[f"base_ba60__{panel}"])
            p = results["paired"][key]
            print(f"[promote] paired {key}: d={p['point_pts_delta']:+.4f} "
                  f"CI{p['ci95']} P(>0)={p['p_delta_gt_0']}", flush=True)
    (HERE / "results_promote_264_295.json").write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n")
    print("DONE", flush=True)


if __name__ == "__main__":
    main()