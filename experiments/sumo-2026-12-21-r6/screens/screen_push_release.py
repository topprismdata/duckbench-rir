#!/usr/bin/env python3
"""Push-release endgame screen (2026-12-21, K113 §13). Zero training, single-variable program surgery on ba60.

Hypothesis: ba60's home/face push-ENTRY edges carry `t < 14.0 and ...`, forbidding push in the
red-zone phase (t>=14) where all loss traces are decided (timeout criterion: nearer-centre wins).
The push node itself has no time gate (exits: fallen / cd>min(0.3,ring-0.14) / fresh>1.0 / ob or
not-outward). Releasing the entry time gate makes the already-trained push behaviour available
in the endgame. K111/K112 push variants (cd relaxation / max_time / outward-exit removal) never
touched this time gate; K112 §226 showed push exits are multi-condition, so a null here needs
diagnosis of which entry conjunct (fresh<0.5 / abs(ob)<0.5 / outward / cd<min(0.22,ring-0.2))
blocks endgame entry -- follow-up diagnostic screen, not a gate verdict.

Variant (single variable): release14 = drop the `t < 14.0 and ` conjunct from BOTH home and face
push-entry edges. Everything else unchanged.

Prereg (K113 §13, frozen before run): fresh pool 1052-1083, paired vs ba60 (K110 calibre).
PASS = camper delta > 0 AND P(delta>0) >= 0.90, AND hard delta >= -0.03. Else close the route.

Pool 1052-1083 verdict: FAIL (camper P=0.887 < 0.90; hard flat). §13a.
Amendment (K113 §13b, post-hoc, frozen before pool 2): pooled 64-seed single test over
1052-1083 + 1084-1115 at camper P >= 0.95 AND hard delta >= -0.03. Pool 1 data enters
as-is. This script runs pool 2 via --seed0 1084 --seed1 1115; the pooled verdict is
computed by pool_push_release.py, not here.
"""
import glob
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from screen_r6_anchor import BA60, EXPORTS, RUNS, simulate, summarize, CAMPER  # noqa: E402
from screen_r6_promote import paired_bootstrap  # noqa: E402

DEFAULT_SEED0, DEFAULT_SEED1 = 1052, 1083
PREFIX = "t < 14.0 and "


def release14(prog):
    prog = json.loads(json.dumps(prog))
    n = 0
    for node in ("home", "face"):
        for e in prog["nodes"][node]["until"]:
            if e.get("go") == "push" and e["if"].startswith(PREFIX):
                e["if"] = e["if"][len(PREFIX):]
                n += 1
    assert n == 2, f"expected 2 push-entry edges with time gate, touched {n}"
    return prog


def build_export():
    dst = EXPORTS / "release14"
    if not dst.exists():
        shutil.copytree(BA60, dst)
        prog = release14(json.loads((BA60 / "program.json").read_text()))
        (dst / "program.json").write_text(json.dumps(prog, indent=1, ensure_ascii=False))
    return dst


def load(label, s0, s1):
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
            s = summarize(cached)
            print(f"[cached] {label}: pts={s['pts']} w={s['w']} l={s['l']} d={s['d']}", flush=True)
            continue
        r = simulate(str(Path(sub_dir) / "submission.json"), opp, seed0, seed1, str(RUNS / label), label)
        eps[panel] = r["episodes"]
        s = summarize(r["episodes"])
        print(f"[run] {label}: pts={s['pts']} w={s['w']} l={s['l']} d={s['d']} falls={s['falls']}", flush=True)
    return eps


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed0", type=int, default=DEFAULT_SEED0)
    ap.add_argument("--seed1", type=int, default=DEFAULT_SEED1)
    args = ap.parse_args()
    dst = build_export()
    assert (dst / "submission.json").exists(), f"no submission.json in {dst}"
    e_cand = run_one("release14", dst, args.seed0, args.seed1)
    e_base = run_one("base_ba60", BA60, args.seed0, args.seed1)
    res = {"seed0": args.seed0, "seed1": args.seed1}
    for panel in ("camper", "hard"):
        p = paired_bootstrap(e_cand[panel], e_base[panel])
        res[f"paired_release14_vs_ba60__{panel}"] = p
        print(f"PAIRED release14 vs ba60 [{panel}]: {p}", flush=True)
    (HERE / f"results_push_release_{args.seed0}_{args.seed1}.json").write_text(json.dumps(res, indent=1) + "\n")
    print("DONE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())