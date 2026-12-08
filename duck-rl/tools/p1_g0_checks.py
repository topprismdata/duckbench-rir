#!/usr/bin/env python3
"""SUMO P1.1 Phase-1 G0 static gates: G0b (submission shape + bindings) and G0c (structural diff).

G0b per strategy (S0 + 5 candidates), SUMO_P1_PLAN_v1.1.md §9:
  - submission.json format duck-strategy/1; challenge sumo v3; world sha256:53340ff1…
  - moves[0]: nodes [home,face,push,find] -> policy.mlp.json, pin mv_2cf99b04f14e;
    pin == sha256(policy.mlp.bin)[:12]
  - four library bindings with pins + host/command, identical to S0's (semantic equality)
  - candidate policy files byte-identical to r35_sumo_m1 (zero-training requirement)
  - program.json: node set == 9 stock names; NO node-level move keys (NODE_MOVE_KEYS)
  - SHA256SUMS self-verification: every listed file present + matching; no unlisted file

G0c candidate program vs S0 program (submissions/r35_sumo_m1/program.json):
  - top-level keys / start / format identical; node set identical; per-node key set + skill identical
  - let: every S0 var unchanged; additions allowed ONLY t3 -> lag = "od - cd"
  - home/face/push until-branch edits limited to the authorized variant deltas:
      t1/t2/t4: stock push-entry condition rewritten (t4 also push-exit abs(ob) constant)
      t3:       stock list preserved as subsequence; one trailing branch inserted after the
                stock push entry in home+face with the authorized lag-recover condition
      no-push:  stock push-entry branch replaced in place by {if: "cd < -1", go: "push"}
  - all other nodes byte-identical to S0
Exit 0 = all gates PASS. Any FAIL prints per-item reasons and exits 1.
"""
import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S0 = ROOT / "submissions/r35_sumo_m1"
CANDS = ["cand-t1", "cand-t2", "cand-t3", "cand-t4", "cand-no-push"]
NODE_MOVE_KEYS = ("move", "host", "command", "done")
WORLD = "sha256:53340ff10b27ab7781ccb7cbab16af6911"
POLICY_PIN = "mv_2cf99b04f14e"
LIB_BINDINGS = {
    "open": ("base-run-forward@3", "mv_73b46082d686", {"open": {"vx": 0.7}}),
    "settle": ("base-stand-still@2", "mv_1ecfe3edffcb", {"settle": {}}),
    "spin_l": ("base-turn-left@2", "mv_e3ef50da734f", {"spin_l": {"wz": 1.5}}),
    "spin_r": ("base-turn-right@2", "mv_f4a8b352378d", {"spin_r": {"wz": -1.5}}),
}
T3_TRAILING = ("t >= 15 and lag < -0.10 and fresh < 0.5 and abs(ob) < 0.5 "
               "and cd < min(0.25, ring - 0.15)")
STOCK_PUSH_HOME = "t < 14.0 and fresh < 0.5 and abs(ob) < 0.5 and outward and cd < min(0.22, ring - 0.2)"

fails = []
def check(cond, msg):
    if not cond:
        fails.append(msg)
    return cond

def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def load_json(p: Path):
    return json.loads(p.read_text())

def stock_push_idx(prog, node):
    idxs = [i for i, b in enumerate(prog["nodes"][node]["until"])
            if b.get("go") == "push" and str(b.get("if", "")) == STOCK_PUSH_HOME]
    return idxs

def g0b(label, d: Path):
    sub = load_json(d / "submission.json")
    check(sub.get("format") == "duck-strategy/1", f"{label}: format {sub.get('format')}")
    ch = sub.get("challenge", {})
    check(ch.get("id") == "sumo", f"{label}: challenge id {ch.get('id')}")
    check(ch.get("version") == 3, f"{label}: challenge version {ch.get('version')}")
    check(str(ch.get("world", "")).startswith(WORLD), f"{label}: world {ch.get('world')}")
    moves = sub.get("moves", [])
    check(len(moves) == 5, f"{label}: {len(moves)} moves entries, want 5")
    m0 = moves[0] if moves else {}
    check(m0.get("nodes") == ["home", "face", "push", "find"], f"{label}: moves[0].nodes {m0.get('nodes')}")
    check(m0.get("move") == "policy.mlp.json", f"{label}: moves[0].move {m0.get('move')}")
    check(m0.get("pin") == POLICY_PIN, f"{label}: moves[0].pin {m0.get('pin')}")
    bin_sha = sha(d / "policy.mlp.bin")
    check(bin_sha[:12] == POLICY_PIN[3:], f"{label}: bin sha256[:12] {bin_sha[:12]} != {POLICY_PIN[3:]}")
    # library bindings semantic-equal to the four stock entries
    lib = {e["nodes"][0]: e for e in moves[1:]}
    check(set(lib) == set(LIB_BINDINGS), f"{label}: lib binding nodes {sorted(lib)}")
    for node, (ref, pin, cmd) in LIB_BINDINGS.items():
        e = lib.get(node, {})
        check(e.get("move") == ref, f"{label}: {node} move {e.get('move')} != {ref}")
        check(e.get("pin") == pin, f"{label}: {node} pin {e.get('pin')} != {pin}")
        check(e.get("host") == "raw", f"{label}: {node} host {e.get('host')}")
        check(e.get("command") == cmd, f"{label}: {node} command {e.get('command')} != {cmd}")
    # program shape
    prog = load_json(d / "program.json")
    nodes = prog.get("nodes", {})
    check(len(nodes) == 9, f"{label}: {len(nodes)} nodes, want 9")
    for name, node in nodes.items():
        if isinstance(node, dict):
            leftover = [k for k in NODE_MOVE_KEYS if k in node]
            check(not leftover, f"{label}: node {name} carries {leftover}")
    # SHA256SUMS self-verification (candidates carry it; S0 predates the convention —
    # its integrity is established by pool-manifest.json recorded hashes)
    sums_file = d / "SHA256SUMS"
    if sums_file.exists():
        listed = {}
        for line in sums_file.read_text().splitlines():
            h, _, name = line.partition("  ")
            listed[name] = h
        on_disk = sorted(f.name for f in d.iterdir() if f.name != "SHA256SUMS")
        check(sorted(listed) == on_disk, f"{label}: SHA256SUMS list {sorted(listed)} != dir {on_disk}")
        for name, h in listed.items():
            check(sha(d / name) == h, f"{label}: {name} sha mismatch vs SHA256SUMS")
    else:
        print(f"  [{label}] note: no SHA256SUMS (S0); integrity via pool-manifest recorded hashes")
    print(f"  [{label}] G0b OK")

def g0c(label, s0prog, cprog):
    check(sorted(s0prog) == sorted(cprog), f"{label}: top-level keys differ")
    check(s0prog.get("start") == cprog.get("start"), f"{label}: start differs")
    check(s0prog.get("format") == cprog.get("format"), f"{label}: format differs")
    sn, cn = s0prog["nodes"], cprog["nodes"]
    check(set(sn) == set(cn), f"{label}: node set differs")
    for name in sn:
        check(set(sn[name]) == set(cn[name]), f"{label}: {name} key set differs")
        check(sn[name].get("skill") == cn[name].get("skill"), f"{label}: {name} skill differs")
    # let
    for k, v in s0prog["let"].items():
        check(cprog["let"].get(k) == v, f"{label}: let.{k} changed")
    added = sorted(set(cprog["let"]) - set(s0prog["let"]))
    if label == "cand-t3":
        check(added == ["lag"], f"{label}: let additions {added}, want ['lag']")
        check(cprog["let"].get("lag") == "od - cd", f"{label}: lag def {cprog['let'].get('lag')}")
    else:
        check(not added, f"{label}: unexpected let additions {added}")
    # home / face until branches
    for node in ("home", "face"):
        su, cu = sn[node]["until"], cn[node]["until"]
        si = stock_push_idx(s0prog, node)
        if len(si) != 1:
            fails.append(f"{label}: S0 {node} stock push entries {si}")
            continue
        i = si[0]
        if label in ("cand-t1", "cand-t2", "cand-t4"):
            check(len(cu) == len(su), f"{label}: {node} until length {len(cu)} != {len(su)}")
            check(all(a == b for j, (a, b) in enumerate(zip(su, cu)) if j != i),
                  f"{label}: {node} non-push-entry branches changed")
            check(cu[i].get("go") == "push", f"{label}: {node} rewritten branch loses go:push")
        elif label == "cand-t3":
            check(len(cu) == len(su) + 1, f"{label}: {node} until length {len(cu)} != {len(su)}+1")
            # stock list preserved as subsequence with insertion right after i
            expect = su[:i + 1] + [{"if": T3_TRAILING, "go": "push"}] + su[i + 1:]
            check(cu == expect, f"{label}: {node} until != stock + trailing insertion")
        elif label == "cand-no-push":
            check(len(cu) == len(su), f"{label}: {node} until length changed")
            expect = list(su)
            expect[i] = {"if": "cd < -1", "go": "push"}
            check(cu == expect, f"{label}: {node} until != stock with push entry replaced by cd < -1")
    # push node
    sp, cp = sn["push"]["until"], cn["push"]["until"]
    if label == "cand-t4":
        check(len(cp) == len(sp), f"{label}: push until length changed")
        hits = [j for j, b in enumerate(sp) if "abs(ob) > 1.0" in str(b.get("if", ""))]
        check(len(hits) == 1, f"{label}: S0 push abs(ob)>1.0 exits {hits}")
        if len(hits) == 1:
            j = hits[0]
            check(all(a == b for k, (a, b) in enumerate(zip(sp, cp)) if k != j),
                  f"{label}: push non-target branches changed")
            check("abs(ob) > 0.8" in str(cp[j].get("if", "")), f"{label}: push exit not rewritten to > 0.8")
    else:
        check(sp == cp, f"{label}: push until changed")
    # every other node byte-identical
    touched = {"home", "face", "push"} if label == "cand-t4" else {"home", "face"}
    for name in sn:
        if name not in touched:
            check(sn[name] == cn[name], f"{label}: node {name} changed (must stay identical)")
    print(f"  [{label}] G0c OK (let added: {added or '-'})")

def main():
    s0prog = load_json(S0 / "program.json")
    s0sub = load_json(S0 / "submission.json")
    print("G0b: S0")
    g0b("S0", S0)
    for label in CANDS:
        d = ROOT / "candidates" / label
        if not check(d.is_dir(), f"{label}: missing dir"):
            continue
        print(f"G0b: {label}")
        g0b(label, d)
        # candidate policy byte-identical to S0 (zero-training)
        for f in ("policy.mlp.json", "policy.mlp.bin"):
            check(sha(d / f) == sha(S0 / f), f"{label}: {f} differs from S0")
        # moves bindings semantically identical to S0's
        csub = load_json(d / "submission.json")
        check({json.dumps(m, sort_keys=True) for m in csub["moves"]}
              == {json.dumps(m, sort_keys=True) for m in s0sub["moves"]},
              f"{label}: moves bindings differ from S0")
        print(f"G0c: {label}")
        g0c(label, s0prog, load_json(d / "program.json"))
    if fails:
        print(f"\nFAIL ({len(fails)}):")
        for f in fails:
            print(" -", f)
        sys.exit(1)
    print("\nALL G0b/G0c CHECKS PASS")

if __name__ == "__main__":
    main()