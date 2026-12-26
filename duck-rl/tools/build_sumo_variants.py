#!/usr/bin/env python3
"""Build SUMO tactical variants from the stock roles program (GPT P1 ruling R1-01..R5-05, SUMO_P1_PLAN_v1.1.md §5).

Variants (each = stock sumo-roles.json + minimal authorized tactical edits):
  T1  early-close engage   : push-entry t<14 -> t<12, cd cap min(0.22, ring-0.2) -> min(0.15, ring-0.30)
  T2  fresh-engage         : push-entry fresh<0.5 -> fresh<0.4, cd cap -> min(0.18, ring-0.28); stock exits kept
  T3  lag-recover (lag=od-cd): new let lag (DSL names are lowercase snake_case); home+face get a t>=15
      behind-recover push branch (no `outward` term, else dead branch: behind-state od<cd makes outward
      always false)
  T4  alignment-gated      : push-entry abs(ob)<0.5 -> <0.35; push-exit abs(ob)>1.0 -> >0.8
  S6  no-push (ablation)   : delete both push-entry branches; validator rejects unreachable nodes, so a
      never-true `cd < -1` transition to push is added back (node set + bindings unchanged)

Adaptation (G0 smoke 2026-12-08): the roles base carries node-level `move` keys on
open/settle/spin_l/spin_r (needed for the --program ID-B entry). Variants are --submission-only
artifacts (v1.1 R4-01 unified entry): their library bindings are carried by submission.json
(S0's pinned 5-entry moves, carried over byte-identical by build_sumo_submission.py), so the
node-level move keys are stripped at build time. Keeping them makes `kit eval --submission`
fail with `node "<n>" has two policies` (eval.js nodeIdx duplicate check).

Writes programs/sumo-t1.json .. sumo-t4.json, sumo-no-push.json (indent=1, byte-exact round-trip of stock).
Verifies: node set unchanged, library-move bindings unchanged, per-variant structural diff printed.
Exit 0 = all built + verified.
"""
import copy, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROGRAMS = ROOT / "programs"
STOCK = PROGRAMS / "sumo-roles.json"

def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def load():
    text = STOCK.read_text()
    obj = json.loads(text)
    assert json.dumps(obj, indent=1) + "\n" == text or json.dumps(obj, indent=1) == text, "stock round-trip broken"
    return obj

def push_entry_indices(prog):
    """Indices of until entries that enter push with the stock t<14 condition, per node."""
    out = {}
    for node in ("home", "face"):
        idxs = [i for i, b in enumerate(prog["nodes"][node]["until"])
                if b.get("go") == "push" and str(b.get("if", "")).startswith("t < 14.0")]
        out[node] = idxs
    return out

def rewrite_push_entry(prog, new_cond_tmpl):
    """Replace stock push-entry condition in home & face. new_cond_tmpl: str with {cd} placeholder for cd cap."""
    idxs = push_entry_indices(prog)
    assert all(len(v) == 1 for v in idxs.values()), f"expected exactly one stock push entry per node, got {idxs}"
    for node in ("home", "face"):
        i = idxs[node][0]
        prog["nodes"][node]["until"][i]["if"] = new_cond_tmpl

def build_t1(prog):
    rewrite_push_entry(prog, "t < 12.0 and fresh < 0.5 and abs(ob) < 0.5 and outward and cd < min(0.15, ring - 0.30)")

def build_t2(prog):
    rewrite_push_entry(prog, "t < 14.0 and fresh < 0.4 and abs(ob) < 0.5 and outward and cd < min(0.18, ring - 0.28)")

def build_t3(prog):
    # add lag to let (after ring, keeping key order stable)
    assert "lag" not in prog["let"], "lag already defined"
    new_let = {}
    for k, v in prog["let"].items():
        new_let[k] = v
        if k == "ring":
            new_let["lag"] = "od - cd"
    prog["let"] = new_let
    cond = "t >= 15 and lag < -0.10 and fresh < 0.5 and abs(ob) < 0.5 and cd < min(0.25, ring - 0.15)"
    idxs = push_entry_indices(prog)
    for node in ("home", "face"):
        i = idxs[node][0]
        prog["nodes"][node]["until"].insert(i + 1, {"if": cond, "go": "push"})

def build_t4(prog):
    rewrite_push_entry(prog, "t < 14.0 and fresh < 0.5 and abs(ob) < 0.35 and outward and cd < min(0.22, ring - 0.2)")
    # push exit: abs(ob) > 1.0 -> > 0.8
    pu = prog["nodes"]["push"]["until"]
    hits = [b for b in pu if "abs(ob) > 1.0" in str(b.get("if", ""))]
    assert len(hits) == 1, f"expected one abs(ob)>1.0 exit in push, got {len(hits)}"
    hits[0]["if"] = str(hits[0]["if"]).replace("abs(ob) > 1.0", "abs(ob) > 0.8")

def build_s6(prog):
    for node in ("home", "face"):
        u = prog["nodes"][node]["until"]
        idxs = [i for i, b in enumerate(u)
                if b.get("go") == "push" and str(b.get("if", "")).startswith("t < 14.0")]
        assert len(idxs) == 1, f"{node}: expected one stock push entry, got {len(idxs)}"
        i = idxs[0]
        del u[i]
        # validator rejects unreachable nodes: keep a never-true transition to push (cd >= 0 always)
        u.insert(i, {"if": "cd < -1", "go": "push"})

BUILDERS = {"t1": build_t1, "t2": build_t2, "t3": build_t3, "t4": build_t4, "no-push": build_s6}
OUT_NAMES = {"t1": "sumo-t1", "t2": "sumo-t2", "t3": "sumo-t3", "t4": "sumo-t4", "no-push": "sumo-no-push"}
NODE_MOVE_KEYS = ("move", "host", "command", "done")  # mirrors chunk-QMIUBDEH.js

def strip_node_moves(prog):
    """Remove node-level move binding keys; returns the stripped node names."""
    stripped = []
    for name, node in prog["nodes"].items():
        if isinstance(node, dict) and any(k in node for k in NODE_MOVE_KEYS):
            for k in NODE_MOVE_KEYS:
                node.pop(k, None)
            stripped.append(name)
    return stripped


def verify(name, stock, var):
    """Structural invariants: nodes unchanged, library bindings unchanged, let superset, diff summary."""
    errs = []
    if set(stock["nodes"]) != set(var["nodes"]):
        errs.append("node set changed")
    for node in stock["nodes"]:
        if stock["nodes"][node].get("default") != var["nodes"][node].get("default"):
            errs.append(f"{node}: default changed")
        for b in stock["nodes"][node].get("moves", []):
            pass
    # library-move bindings (moves arrays on nodes)
    for node in stock["nodes"]:
        sm, vm = stock["nodes"][node].get("moves"), var["nodes"][node].get("moves")
        if sm != vm:
            errs.append(f"{node}: moves binding changed")
    # let: stock vars unchanged, variant may add
    for k, v in stock["let"].items():
        if var["let"].get(k) != v:
            errs.append(f"let.{k} changed")
    added = set(var["let"]) - set(stock["let"])
    # no node-level move bindings may remain (R4-01: variants are --submission-only artifacts)
    for node in var["nodes"]:
        for k in NODE_MOVE_KEYS:
            if k in var["nodes"][node]:
                errs.append(f"{node}: node-level '{k}' key remains")
    # entry counts
    for node in ("home", "face"):
        n_stock = sum(1 for b in stock["nodes"][node]["until"] if b.get("go") == "push")
        n_var = sum(1 for b in var["nodes"][node]["until"] if b.get("go") == "push")
        print(f"  [{name}] {node}: push-entry branches stock={n_stock} variant={n_var}")
    if errs:
        raise SystemExit(f"{name}: VERIFY FAIL: {errs}")
    print(f"  [{name}] verify OK; let added: {sorted(added) or '-'}")

def main():
    stock_text = STOCK.read_text()
    stock = json.loads(stock_text)
    print(f"stock sumo-roles.json sha256={sha(STOCK)}")
    for key, fn in BUILDERS.items():
        prog = copy.deepcopy(stock)
        fn(prog)
        stripped = strip_node_moves(prog)
        assert sorted(stripped) == ["open", "settle", "spin_l", "spin_r"], \
            f"unexpected node-move carriers stripped: {stripped}"
        out = PROGRAMS / f"{OUT_NAMES[key]}.json"
        body = json.dumps(prog, indent=1)
        out.write_text(body + "\n")
        print(f"built {out.name} sha256={sha(out)}")
        verify(key, stock, prog)
    print("ALL VARIANTS BUILT + VERIFIED")

if __name__ == "__main__":
    main()