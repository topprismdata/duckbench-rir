#!/usr/bin/env python3
"""
P1.1 sumo opponent pool: build frozen Z-B1/Z-B2 (PoolB) and Z-C1/Z-C2 (PoolC) programs.

Design (GPT ruling 2026-12-08, PoolB/PoolC): all four are pure duckscript (stock skeleton,
no policy -- the policy lives in the submission wrapper, not in the program JSON).
They are FROZEN at build time; tuning them after seeing candidate results is forbidden.
Role semantics: SUMO_P1_PLAN_v1.1.md §3 (frozen authority); the boundary decisions are
pinned by tools/test_sumo_opponents.py.

Tactical layout: push-entry lives on HOME only for Z-B1/Z-B2/Z-C2; FACE is pure
re-orientation (exit-to-home is tighter than any face push cap would be, so a face push
entry would be a shadowed dead branch -- the T3-lag class). Z-C1 carries NO push/find
nodes at all: the Phase-0 decision expects lateral orbit "without a push". Until lists
are written out explicitly; no index surgery on stock.

Structural invariants (checked after build):
  - stock let bindings + start node untouched
  - every go-target exists; every node reachable from start (BFS)
  - no dead tactical branch: push-entry cd cap must not sit below the node's own feed floor
"""
import copy
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STOCK = os.path.join(ROOT, "programs", "sumo-roles.json")
OUTDIR = os.path.join(ROOT, "programs")

META = {
    "z-b1": ("Z-B1 centre-control (P1.1 PoolB, frozen 2026-12-08)",
             "early centre dash with long home dwell; engages only at extreme close "
             "range (cd<0.10 within t<10) on the stock push leash"),
    "z-b2": ("Z-B2 active-assault (P1.1 PoolB, frozen 2026-12-08)",
             "engages from long range immediately (cd<min(0.30, ring-0.10) within "
             "t<20) with minimal home dwell; full-speed charge tracking the opponent"),
    "z-c1": ("Z-C1 edge-orbiter (P1.1 PoolC holdout, frozen 2026-12-08)",
             "neither guards the centre nor charges; orbits the opponent laterally and "
             "bleeds their outward window; never pushes (no push/find nodes)"),
    "z-c2": ("Z-C2 close-grapple (P1.1 PoolC holdout, frozen 2026-12-08)",
             "closes early, glues in contact for a long press, releases only when contact "
             "is truly lost"),
}



def load_stock():
    with open(STOCK) as f:
        return json.load(f)


def base_program(stock):
    return copy.deepcopy(stock)


def face_reorient(node, exit_cd="0.20"):
    """FACE = pure re-orientation: exit to home, spin escapes at stock bearings."""
    node["until"] = [
        {"if": "fallen", "go": "recover"},
        {"if": f"cd > {exit_cd}", "go": "home"},
        {"if": "ob > 0.9", "go": "spin_l"},
        {"if": "ob < -0.9", "go": "spin_r"},
    ]


def z_b1(stock):
    """§3 Z-B1 centre-control: early centre dash, long home dwell, engage only at
    extreme close range (cd<0.10, t<10). Stock centre-hold feed kept verbatim; push
    entry on HOME only; FACE pure re-orientation; push node = stock (3.0 s leash)."""
    p = base_program(stock)
    home = p["nodes"]["home"]
    home["until"] = [
        {"if": "fallen", "go": "recover"},
        {"if": "t < 10.0 and cd < 0.10", "go": "push"},
        {"if": "cd < 0.07", "go": "face"},
    ]
    face_reorient(p["nodes"]["face"], exit_cd="0.10")
    return p




def z_b2(stock):
    """§3 Z-B2 active-assault: engage from long range immediately
    (cd<min(0.30, ring-0.10), t<20), minimal home dwell. Full-speed charge tracking
    the opponent; push entry on HOME only; FACE pure re-orientation; push = stock."""
    p = base_program(stock)
    home = p["nodes"]["home"]
    home["feed"] = {
        "vx": "0.19",
        "wz": "choose(fresh < 3, clamp(3.0 * ob, -0.6, 0.6), 0.6)",
    }
    home["until"] = [
        {"if": "fallen", "go": "recover"},
        {"if": "t < 20.0 and cd < min(0.30, ring - 0.10)", "go": "push"},
        {"if": "cd < 0.07", "go": "face"},
    ]
    face_reorient(p["nodes"]["face"], exit_cd="0.10")
    return p




def z_c1(stock):
    """§3 Z-C1 edge skirmisher: neither guards the centre nor charges; orbits the
    opponent laterally and bleeds their outward window. Per the Phase-0 decision
    (expected_observation: "without a push") this program carries NO push/find nodes:
    the lateral orbit feed is the only positive action."""
    p = base_program(stock)
    del p["nodes"]["push"]
    del p["nodes"]["find"]
    home = p["nodes"]["home"]
    home["feed"] = {
        "vx": "choose(cd > 0.42, 0.15, 0.0)",
        "vy": "choose(abs(ob) < 1.2 and cd < 0.40 and cd > 0.16, 0.05, 0.0)",
        "wz": "choose(fresh < 3, clamp(2.0 * ob, -0.6, 0.6), 0.6)",
    }
    home["until"] = [
        {"if": "fallen", "go": "recover"},
        {"if": "cd > 0.42", "go": "face"},
    ]
    face_reorient(p["nodes"]["face"], exit_cd="0.25")
    return p



def z_c2(stock):
    """Close-grapple: early entry (cd<0.30, t<16), long glue (5 s press), release only on
    lost contact (fresh>1.5) or gross misalignment."""
    p = base_program(stock)
    home = p["nodes"]["home"]
    home["until"] = [
        {"if": "fallen", "go": "recover"},
        {"if": "t < 16.0 and cd < min(0.30, ring - 0.15)", "go": "push"},
        {"if": "cd > 0.40", "go": "face"},
    ]
    face_reorient(p["nodes"]["face"], exit_cd="0.20")
    push = p["nodes"]["push"]
    push["max_time"] = {"s": 5.0, "go": "home"}          # longest press
    push["until"] = [
        {"if": "fallen", "go": "recover"},
        {"if": "cd > min(0.35, ring - 0.14)", "go": "home"},
        {"if": "fresh > 1.5", "go": "find"},             # glue: release only when truly lost
        {"if": "abs(ob) > 1.4 or (not outward and cd > 0.15)", "go": "home"},
    ]
    return p


BUILDERS = {"z-b1": z_b1, "z-b2": z_b2, "z-c1": z_c1, "z-c2": z_c2}


def let_set(prog):
    s = set()
    for node in prog["nodes"].values():
        s |= set(node.get("let", {}).keys())
    return s


def reachability_ok(prog):
    """every node reachable from start via go-targets (BFS)."""
    seen = set()
    stack = [prog["start"]]
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        seen.add(n)
        for br in prog["nodes"].get(n, {}).get("until", []) or []:
            stack.append(br["go"])
    return set(prog["nodes"]) - seen


def branch_sanity(prog):
    """Dead-branch detector (T3-lag / Z-C1-v1 class).

    For each home/face node whose feed drives cd with an explicit floor
    (`choose(cd < X, -v, ...)`), a push-entry guard with cd cap <= X can never fire while
    the feed is active -> flagged.
    """
    violations = []
    for name in ("home", "face"):
        node = prog["nodes"].get(name)
        if not node:
            continue
        feed_txt = json.dumps(node.get("feed", {}))
        floors = [float(x) for x in re.findall(r"cd < (\d+\.?\d*), -", feed_txt)]
        if not floors:
            continue
        floor = min(floors)
        for br in node.get("until", []) or []:
            if br.get("go") != "push":
                continue
            for cap in [float(x) for x in re.findall(r"cd < (\d+\.?\d*)", br["if"])]:
                if cap <= floor:
                    violations.append(f"{name}: push-entry cd cap {cap} <= feed floor "
                                      f"{floor} -> dead branch (T3-class)")
    return violations


def verify(stock, prog, name):
    errs = []
    if let_set(stock) != let_set(prog):
        errs.append("let changed")
    if stock["start"] != prog["start"]:
        errs.append("start changed")
    missing = reachability_ok(prog)
    if missing:
        errs.append(f"unreachable nodes: {sorted(missing)}")
    # every go-target must exist
    for node in prog["nodes"].values():
        for br in node.get("until", []) or []:
            if br["go"] not in prog["nodes"]:
                errs.append(f"go-target {br['go']} missing")
    errs += branch_sanity(prog)
    return errs


def main():
    stock = load_stock()
    with open(STOCK, "rb") as f:
        print(f"stock file sha256={hashlib.sha256(f.read()).hexdigest()[:16]} (expect 5662d8ad)")
    for key, fn in BUILDERS.items():
        prog = fn(stock)
        prog["meta"] = {"title": META[key][0], "idea": META[key][1]}
        errs = verify(stock, prog, key)
        if errs:
            raise SystemExit(f"[{key}] VERIFY FAILED: {errs}")
        name = f"sumo-{key}.json"
        path = os.path.join(OUTDIR, name)
        with open(path, "w") as f:
            json.dump(prog, f, indent=1)
            f.write("\n")
        with open(path, "rb") as f:
            sha = hashlib.sha256(f.read()).hexdigest()
        print(f"built {name} sha256={sha[:16]}  [verify OK, nodes={len(prog['nodes'])}, "
              f"all reachable, no dead tactical branch]")
    print("ALL OPPONENTS BUILT + VERIFIED")


if __name__ == "__main__":
    main()