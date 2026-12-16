#!/usr/bin/env python3
"""Register the r8 hypothesis HYP:sprint:smooth-brake-zero into the knowledge registry.

Idempotent: re-running replaces the same ids instead of duplicating them.
Every record points at real bytes (sha256 computed here), never at remembered digests.
The hypothesis is TESTABLE, not yet launched: the owner must land the r8-dg12 budget
entry before decide.freeze (GOV-1: the agent never writes the budget table).
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
NOW = "2026-12-13T22:01:46Z"


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


PREREG = "experiments/sprint-r8-dg12-2026-12-14/prereg.md"
CFG = "duck-rl/configs/sprint/dg12_smooth_zero.py"
PROGRAM = "duck-rl/programs/sprint-fast.json"
WARM = "duck-rl/submissions/r48_sprint_hinge_long/policy.mlp.json"

refs = [
    {"kind": "REPOSITORY_FILE", "path": PREREG, "sha256": sha(PREREG), "verification": "VERIFIED"},
    {"kind": "REPOSITORY_FILE", "path": CFG, "sha256": sha(CFG), "verification": "VERIFIED"},
    {"kind": "REPOSITORY_FILE", "path": PROGRAM, "sha256": sha(PROGRAM), "verification": "VERIFIED"},
    {"kind": "REPOSITORY_FILE", "path": WARM, "sha256": sha(WARM), "verification": "VERIFIED"},
]

hyp = {
    "id": "HYP:sprint:smooth-brake-zero",
    "type": "Hypothesis", "schema_version": "0.2.0",
    "label": "smooth 刹车剂量梯第三点：w_smooth 0.05→0.0 在 8-39 配对面板上带来 ≥10 ms 改善",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": refs,
    "data": {
        "statement": (
            "The smooth brake (smooth = -w_smooth * sum((action - prev)^2)) is the largest single "
            "penalty term in telemetry (-0.57/step at it2670, 1.6x the sum of the two DG-10 leakage "
            "terms). The dose-response ladder is mapped: 0.2 (baseline stock) -> 0.1 (S-N1, paired "
            "-0.009 s, CI [-0.0199,-0.0036], 24/32 improved) -> 0.05 (dg11r, current best: 2.236 s "
            "on band 8-39, EXPLOIT+EXPLORE vs r48solo 2.270). The untested last point is 0.0."
        ),
        "prediction": (
            "dg12 (w_smooth=0.0, warm r48 policy 22b448ec, 30 min, seed 1208) scored on the "
            "pre-registered band 8-39 against the structurally aligned control dg11r (w_smooth=0.05, "
            "policy dd1af460e71a0f87): EXPLOIT if the CLI headline improves >= 10 ms AND the per-seed "
            "paired median < 0; EXPLORE if at least one segment's paired median <= -15 ms with no "
            "total-time degradation and 32/32 finishes. Mechanism readout when EXPLOIT: exported-move "
            "replay trunk-attitude dominant frequency 3.17 Hz -> >= 3.30 Hz with steps-to-line "
            "unchanged. falls_per_1k must be reported; CI crossing zero = NO EVIDENCE, not refuted."
        ),
        "falsifier": (
            "dg12 completes at full dose (30 min, zero DNF) and neither EXPLOIT nor EXPLORE holds "
            "=> HOLD: the 0.2/0.1/0.05/0.0 ladder is fully measured and the training-layer single-knob "
            "space is closed; the next lever must change face (reward-surface redesign or assembly "
            "confirmation), decided at GPT round close."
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
                print(f"WARNING {r['id']}: referenced bytes changed since registration: {drifted} "
                      f"-> re-anchoring; confirm the statement still describes the new bytes.")
        by_id[r["id"]] = r
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        for r in by_id.values():
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{path.name}: {len(existing)} -> {len(by_id)} records")


def upsert_relations(records: list[dict]) -> None:
    path = KB / "relations.jsonl"
    existing = [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.exists() else []
    seen = {(r["from"], r["relation"], r["to"]) for r in existing}
    added = 0
    for r in records:
        key = (r["from"], r["relation"], r["to"])
        if key not in seen:
            existing.append(r)
            seen.add(key)
            added += 1
    with open(path, "w", encoding="utf-8") as fh:
        for r in existing:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"relations.jsonl: +{added} (total {len(existing)})")


upsert(KB / "knowledge.jsonl", [hyp])
upsert_relations([
    # the rung-0.05 screen establishes the baseline this arm is measured against
    {"from": "OBS:sprint:r7-donor-dg11r-exploit-explore", "relation": "SUPPORTS", "to": "HYP:sprint:smooth-brake-zero"},
    # the ladder's first measured step (0.2->0.1) is the dose-response evidence
    {"from": "CLM:sprint:upstream-smooth-is-curriculum", "relation": "SUPPORTS", "to": "HYP:sprint:smooth-brake-zero"},
])
print("registered")