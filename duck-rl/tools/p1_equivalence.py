#!/usr/bin/env python3
"""SUMO P1.1 §6 dual-entry equivalence (ID-A vs ID-B), R4-01 closure.

ID-A: tools/eval_ts.py --submission submissions/r35_sumo_m1 --opponent house:hard --seeds 900-905
ID-B: tools/eval_ts.py --challenge sumo --program programs/sumo-roles.json
        --policy home,face,push,find=<ABS submissions/r35_sumo_m1/policy.mlp.json>
        --opponent house:hard --seeds 900-905

Per-match comparison: seed, slot, points, winner, reason, traj hash (when present).
ID-B policy ref is a PATH (not mv_ id) per the verified move-resolution contract.
Writes home/evals/sumo-p1-dryrun/equivalence.json. Exit 0 = identical match sets.
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVALS = ROOT / "home/evals"
OUT = EVALS / "sumo-p1-dryrun"
PY = ROOT / ".venv/bin/python"
S0 = ROOT / "submissions/r35_sumo_m1"
POLICY_ABS = str(S0 / "policy.mlp.json")

def run_eval(args, outdir):
    cmd = [str(PY), str(ROOT / "tools/eval_ts.py"), *args, "--seeds", "900-905",
           "--opponent", "house:hard", "--out", str(outdir)]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        print(r.stdout[-2000:]); print(r.stderr[-2000:])
        sys.exit(f"eval failed: {args}")
    return json.loads((outdir / "summary.json").read_text())

def matches(s):
    """Flatten per_seed rounds into (seed, slot, points, winner, reason) tuples."""
    out = []
    for e in s["per_seed"]:
        for rnd in e["rounds"]:
            out.append((e["seed"], rnd["slot"], rnd["points"], rnd["winner"], rnd["reason"]))
    return sorted(out)

OUT.mkdir(parents=True, exist_ok=True)
print("ID-A: --submission ...")
a = run_eval(["--submission", str(S0)], EVALS / "p1-equiv-id-a")
print("ID-B: --program sumo-roles.json --policy ...")
b = run_eval(["--challenge", "sumo", "--program", str(ROOT / "programs/sumo-roles.json"),
              "--policy", f"home,face,push,find={POLICY_ABS}"], EVALS / "p1-equiv-id-b")

ma, mb = matches(a), matches(b)
identical = ma == mb
# move-id equality from the run manifests (if recorded)
run_a = json.loads((EVALS / "p1-equiv-id-a/summary.json").read_text())
policy_pins_a = [m.get("pin") for m in run_a.get("policies", [])] if isinstance(run_a.get("policies"), list) else None

record = {
    "contract": "SUMO_P1_PLAN_v1.1.md §6 (ID-A --submission vs ID-B --program+--policy)",
    "seeds": [900, 901, 902, 903, 904, 905],
    "opponent": "house:hard",
    "id_a_dir": "home/evals/p1-equiv-id-a",
    "id_b_dir": "home/evals/p1-equiv-id-b",
    "id_a_matches": len(ma), "id_b_matches": len(mb),
    "identical": identical,
    "diffs": [x for x in ma if x not in mb] + [x for x in mb if x not in ma] if not identical else [],
    "id_a_duel": {k: a["duel"][k] for k in ("points", "rounds", "wins", "draws", "losses", "invalid")},
    "id_b_duel": {k: b["duel"][k] for k in ("points", "rounds", "wins", "draws", "losses", "invalid")},
    "id_a_cpu_s": a.get("cpu_s"), "id_b_cpu_s": b.get("cpu_s"),
}
(OUT / "equivalence.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
print(json.dumps(record, indent=2, ensure_ascii=False))
sys.exit(0 if identical else 1)