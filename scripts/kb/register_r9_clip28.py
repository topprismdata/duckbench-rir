#!/usr/bin/env python3
"""Register the R9 hypothesis HYP:sprint:clip-ceiling-28 and freeze the A/B RUN decisions.

Arm B: progress clip upper bound 2.5 -> 2.8 (r9_clip28.py).
Arm A: identical recipe, clip stays 2.5 (r9_clip25a.py) — the continuation-cost control.

GOV-1: this uses the EXISTING owner plan `sprint-speed-night` (160 min in
~/.local/state/duckbench-rir/graph-decisions/plan-budgets.json). It does NOT write
the budget table. 30 min per arm, 60 min total, inside the owner's allowance.

Anti-drift: every bound file is hashed here and the freeze script refuses to run if
any digest drifted since prereg. The invocation blocks are byte-copies of
`train_gate.py invocation` output (read-only builder), so the proposal's invocation
equals what the runtime will see.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path("/Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch")
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import decide  # noqa: E402

KB = ROOT / "kb" / "data"
NOW = "2026-12-14T09:30:00Z"

PREREG = "experiments/sprint-r9-clip-2026-12-14/prereg.md"
CFG_B = "duck-rl/configs/sprint/r9_clip28.py"
CFG_A = "duck-rl/configs/sprint/r9_clip25a.py"
PROGRAM = "duck-rl/programs/sprint-fast.json"
WARM = "duck-rl/submissions/dg11r_sc60/policy.mlp.json"
SEG = "experiments/sprint-r9-clip-2026-12-14/analysis/segment_median.tsv"
SPD = "experiments/sprint-r9-clip-2026-12-14/analysis/speed_dist_1.0-1.8s.tsv"
FIN = "experiments/sprint-r9-clip-2026-12-14/analysis/finish_dist.tsv"

EXPECTED = {
    PREREG: None, CFG_B: "07e8d08d69b31d132f6512ea4381a4d52b28cf426e49df0603e3297935cbc24f",
    CFG_A: "0b5db6597932edaf7d26bc8fc61627e0849b990355a1c69d05b845ef88d1b972",
    PROGRAM: "a929616a28c7abb50c4f18bc0a57242b4a93bed9febb8a7d2f53bfa449e7e7e4",
    WARM: "dd1af460e71a0f877a5a593357634b8f11c774f71c10fd982b88fe2ccf498b81",
}


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


for path, want in EXPECTED.items():
    got = sha(path)
    if want and got != want:
        raise SystemExit(f"DRIFT {path}: {got} != {want}")

obs_refs = [
    {"kind": "REPOSITORY_FILE", "path": PREREG, "sha256": sha(PREREG), "verification": "VERIFIED"},
    {"kind": "REPOSITORY_FILE", "path": SEG, "sha256": sha(SEG), "verification": "VERIFIED"},
    {"kind": "REPOSITORY_FILE", "path": SPD, "sha256": sha(SPD), "verification": "VERIFIED"},
    {"kind": "REPOSITORY_FILE", "path": FIN, "sha256": sha(FIN), "verification": "VERIFIED"},
]

obs = {
    "id": "OBS:sprint:r9-cruise-segment-deficit-clip-saturation",
    "type": "Observation",
    "schema_version": "0.2.0",
    "label": ("Sprint r9 screen: the 48.2 ms deficit to the leader sits in the 1.0-4.0 m cruise "
              "segment (per-segment medians +16.4/+9.5/+14.8 ms, summing to 48.3 ms); under the "
              "incumbent clip(fwd,-0.5,2.5) the progress term is constant on 39.0% of cruise "
              "samples, vs 47.0% for the champion"),
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": obs_refs,
    "data": {
        "statement": (
            "Board 2026-12-14: #1 quacker-yyc 2.169155 s (attempt 4k2cu6fd2ukn), #2 bonuck "
            "2.170867 s (4evrui8rkyk4), #3 topprism 2.217350 s (4kbudvner71w); gap 48.195 ms. "
            "Segment medians (ours-champ, 23 common finishes, 50 Hz linear interpolation): "
            "0.5-1.0 m +5.3, 1.0-2.0 m +16.4, 2.0-3.0 m +9.5, 3.0-4.0 m +14.8, 4.0-4.5 m +2.3 ms; "
            "sum 48.3 ms. At the 1.8 s handoff we are 5.81 cm behind (leading on 3/24 seeds). "
            "Cruise speed 1.0-1.8 s (n=960/side): ours mean 2.418 p50 2.441 p95 2.716; champion "
            "mean 2.460 p50 2.517 p95 2.800. Fraction above 2.5: ours 39.6% (39.0% in [2.5,2.8)), "
            "champion 52.2% (47.0% in [2.5,2.8), 5.2% above 2.8). The sim is deterministic: two "
            "CLI runs of the deployed strategy over seeds 0-23 give per-seed max diff 0.0."
        ),
        "why_it_matters": (
            "clip 2.5 flattens the progress reward on 39% of the cruise samples, so the policy earns "
            "nothing extra for the fastest part of its own gait. Raising the ceiling to 2.8 restores "
            "a rising gradient exactly in that band; it is not terminal (the leader still exceeds "
            "2.8 on 5.2% of samples)."
        ),
        "rules_out": (
            "not variance exploitation (champion p75 2.193 <= our min 2.193); not the final half "
            "metre (4.0-4.5 m only +2.3 ms); not the handoff time (t=1.6/1.7 -> 17-19/32 finished); "
            "not the smooth ladder (0.2/0.1/0.05/0.0 all measured, r8 dg12 FALSIFY +44.5 ms); not "
            "the fast hinge (continuous, 1/24 of our seeds below 2.20 s so fast_q=2.20 would zero "
            "23/24); not the host (bonuck reaches 2.170867 with 3 walk-stand moves, zero feed, "
            "zero raw); not falls (post-finish wall contacts, upright never < 0.3 in the first "
            "2.2 s of any of our replays)."
        ),
        "status": "VERIFIED",
    },
}

hyp = {
    "id": "HYP:sprint:clip-ceiling-28",
    "type": "Hypothesis",
    "schema_version": "0.2.0",
    "label": ("progress clip 2.5 -> 2.8 releases the cruise-segment reward gradient and makes the "
              "assembled sprint strategy faster than the incumbent on band 8-39, beyond the "
              "continuation cost measured by the clip-2.5 control arm"),
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": obs_refs + [
        {"kind": "REPOSITORY_FILE", "path": CFG_B, "sha256": sha(CFG_B), "verification": "VERIFIED"},
        {"kind": "REPOSITORY_FILE", "path": CFG_A, "sha256": sha(CFG_A), "verification": "VERIFIED"},
        {"kind": "REPOSITORY_FILE", "path": PROGRAM, "sha256": sha(PROGRAM), "verification": "VERIFIED"},
        {"kind": "REPOSITORY_FILE", "path": WARM, "sha256": sha(WARM), "verification": "VERIFIED"},
    ],
    "data": {
        "statement": (
            "Two arms, identical in every field except the progress clip upper bound, warm started "
            "from the incumbent's own drive weights (dd1af460, byte-identical to the deployed "
            "r7_dg11r_finish/base-0 move): A = clip 2.5 (continuation-cost control), "
            "B = clip 2.8. Both 30 min, seed 1209, learner cpu, TS 100-115/best. The invocation "
            "blocks differ only in config_sha256/config_effective_sha256."
        ),
        "prediction": (
            "EXPLOIT iff B - A has a per-seed paired median < 0 on band 8-39 AND B beats the "
            "incumbent assembly (2.217350 official, local panel recomputable) with no degradation. "
            "Mechanism readout required: the fraction of 1.0-1.8 s samples above 2.5 must DROP."
        ),
        "falsifier": (
            "B - A >= 0 with B not beating the incumbent => HOLD: the clip ladder 2.5 -> 2.8 is "
            "closed and the next lever must change face. If A alone already beats the incumbent, "
            "the verdict is DOSE (gain from continuation, not from the clip)."
        ),
        "status": "TESTABLE",
    },
}


def upsert(path: Path, records: list[dict]) -> None:
    existing = [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.exists() else []
    by_id = {r["id"]: r for r in existing}
    for r in records:
        old = by_id.get(r["id"])
        if old:
            old_refs = {s.get("path"): s.get("sha256") for s in old.get("source_refs") or []}
            new_refs = {s.get("path"): s.get("sha256") for s in r.get("source_refs") or []}
            drifted = {p: (old_refs[p], new_refs[p]) for p in new_refs
                       if p in old_refs and old_refs[p] != new_refs[p]}
            if drifted:
                print(f"WARNING {r['id']}: referenced bytes changed: {drifted} -> re-anchoring")
        by_id[r["id"]] = r
    with open(path, "w", encoding="utf-8") as fh:
        for r in by_id.values():
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{path.name}: {len(existing)} -> {len(by_id)} records")


upsert(KB / "knowledge.jsonl", [obs, hyp])
rel = [
    {"from": "OBS:sprint:r9-cruise-segment-deficit-clip-saturation", "relation": "SUPPORTS",
     "to": "HYP:sprint:clip-ceiling-28"},
]
p = KB / "relations.jsonl"
existing = [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []
seen = {(r["from"], r["relation"], r["to"]) for r in existing}
added = 0
for r in rel:
    if (r["from"], r["relation"], r["to"]) not in seen:
        existing.append(r); seen.add((r["from"], r["relation"], r["to"])); added += 1
p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in existing) + "\n")
print(f"relations.jsonl: +{added} (total {len(existing)})")
print("registered OBS + HYP")