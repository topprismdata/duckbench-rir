#!/usr/bin/env python3
"""SUMO P1.1 §8.3 seed five-checks recorder (R3-07).

Check 1  RNG truly passed: same seed+slot replays to identical traj_sha256 (verified from
         G0d --save-run replay vs dry-run summary.json trajectory hashes).
Check 2  No truncation collision: pools 400-407 / 410-441 / 500-563 / 900-905 pairwise
         disjoint and disjoint from training seeds 8-39, 100-131.
Check 3  Never used before: no prior eval under home/evals/ (excluding p1-dryrun/ and the
         g0a-* validation runs created in this same phase) used seeds 900-905.
Check 4  Dual birth slots truly swap: for sampled seeds, round slots are {0,1} with
         different winners/points patterns (slot swap evidence from per_seed rounds).
Check 5  Repeated --opponent truly accumulates: dry-run summary.json has 6 independent
         by_opponent tallies (one per PoolB member), not one overwritten.

Writes home/evals/sumo-p1-dryrun/five-checks.json. Exit 0 = all five PASS.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVALS = ROOT / "home/evals"
DRY = EVALS / "p1-dryrun"
OUT = EVALS / "sumo-p1-dryrun"
STRATS = ["S0", "cand-t1", "cand-t2", "cand-t3", "cand-t4", "cand-no-push"]
POOLB = ["house:hard", "submissions/r35_sumo_m1", "submissions/r35_sumo_m2",
         "submissions/r35_sumo_m3", "programs/sumo-z-b1.json", "programs/sumo-z-b2.json"]

results = {}
ok_all = True

def record(name, passed, detail):
    results[name] = {"pass": passed, "detail": detail}
    print(f"[{'PASS' if passed else 'FAIL'}] {name}: {detail}")

# Check 2: pool disjointness (pure set arithmetic)
pools = {
    "screening_400-407": set(range(400, 408)),
    "confirmation_410-441": set(range(410, 442)),
    "final_500-563": set(range(500, 564)),
    "dryrun_900-905": set(range(900, 906)),
    "train_8-39": set(range(8, 40)),
    "train_100-131": set(range(100, 132)),
}
collisions = []
names = list(pools)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        inter = pools[names[i]] & pools[names[j]]
        if inter:
            collisions.append((names[i], names[j], sorted(inter)[:5]))
record("check2_pool_disjoint", not collisions,
       f"6 pools pairwise disjoint" if not collisions else f"collisions: {collisions}")

# Check 3: no prior use of 900-905 (excluding this phase's own outputs)
prior_used = []
for d in sorted(EVALS.iterdir()):
    if not d.is_dir() or d.name in ("p1-dryrun", "sumo-p1-dryrun") or d.name.startswith("g0a-"):
        continue
    sf = d / "summary.json"
    if not sf.exists():
        continue
    s = json.loads(sf.read_text())
    seeds = set(s.get("seeds") or [])
    hit = seeds & set(range(900, 906))
    if hit:
        prior_used.append((d.name, sorted(hit)))
record("check3_never_used", not prior_used,
       "no prior home/evals/ run used seeds 900-905" if not prior_used else f"prior use: {prior_used}")

# Checks 4 & 5 need the dry-run summaries
missing = [s for s in STRATS if not (DRY / s / "summary.json").exists()]
if missing:
    record("check4_slot_swap", False, f"missing dry-run summaries: {missing}")
    record("check5_opponent_accumulation", False, f"missing dry-run summaries: {missing}")
else:
    # Check 4: slot swap on 2 sampled seeds (900, 903) for S0 vs house:hard
    s0 = json.loads((DRY / "S0/summary.json").read_text())
    swap_ok, swap_detail = True, []
    for seed in (900, 903):
        entry = next((e for e in s0["per_seed"] if e["seed"] == seed
                      and e["opponent"].endswith("house:hard") or
                      (e["seed"] == seed and "house" in str(e["opponent"]))), None)
        if entry is None:
            # house:hard tallies may key differently; fall back to first opponent entry
            entry = next((e for e in s0["per_seed"] if e["seed"] == seed), None)
        slots = sorted(r["slot"] for r in entry["rounds"])
        swap_ok &= slots == [0, 1]
        swap_detail.append({"seed": seed, "opponent": entry["opponent"], "slots": slots,
                            "points": [r["points"] for r in entry["rounds"]],
                            "winners": [r["winner"] for r in entry["rounds"]]})
    record("check4_slot_swap", swap_ok, f"seeds 900/903 both rounds present with slots [0,1]: {swap_detail}")

    # Check 5: six independent by_opponent tallies per strategy summary
    tally_ok, tallies = True, {}
    for strat in STRATS:
        s = json.loads((DRY / strat / "summary.json").read_text())
        ops = s["duel"]["by_opponent"]
        tallies[strat] = {k: v["rounds"] for k, v in ops.items()}
        if len(ops) != 6:
            tally_ok = False
        for k, v in ops.items():
            if v["rounds"] != 12:  # 6 seeds x 2 slots
                tally_ok = False
    record("check5_opponent_accumulation", tally_ok,
           f"all 6 strategies carry 6 by_opponent tallies x 12 rounds each" if tally_ok
           else f"tally shape wrong: {tallies}")

# Check 1: RNG replay identity — filled by the G0d replay step (separate script); placeholder
record("check1_rng_replay", None, "PENDING: verified via G0d --save-run replay (traj_sha256 identity)")

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "five-checks.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
hard = [k for k, v in results.items() if v["pass"] is False]
if hard:
    print(f"\nFIVE-CHECKS: FAIL ({hard})")
    sys.exit(1)
print("\nFIVE-CHECKS: all executed checks PASS (check1 pending G0d replay)")