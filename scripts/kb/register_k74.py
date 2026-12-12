#!/usr/bin/env python3
"""Register the 2026-12-12 finish-segment findings (K74) into the knowledge registry.

Idempotent: re-running replaces the same ids instead of duplicating them.
Every record points at real bytes (sha256 computed here), never at remembered digests.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
NOW = "2026-12-12T02:40:00Z"


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


K74 = "kb/K74-sprint-finish-segment-structure-free-weights-irrelevant-2026-12-12.md"
CFG = "duck-rl/configs/sprint/dg1_a2r_hinge.py"
EV = "experiments/sprint-a2-phasestructure/falsifier-2026-12-12"

refs = [
    {"kind": "REPOSITORY_FILE", "path": K74, "sha256": sha(K74), "verification": "VERIFIED"},
    {"kind": "REPOSITORY_FILE", "path": CFG, "sha256": sha(CFG), "verification": "VERIFIED"},
    {"kind": "REPOSITORY_FILE", "path": f"{EV}/A_single.json", "sha256": sha(f"{EV}/A_single.json"), "verification": "VERIFIED"},
    {"kind": "REPOSITORY_FILE", "path": f"{EV}/B_finish18_sameweight.json", "sha256": sha(f"{EV}/B_finish18_sameweight.json"), "verification": "VERIFIED"},
]

obs_switch = {
    "id": "OBS:sprint:phase-switch-policy-instance-cost",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "多相位交接的策略实例切换成本：同一权重拆成两个 move 条目即付 ~38 ms",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": refs,
    "data": {
        "statement": (
            "Same policy bytes, same program (run->finish at t>=1.8), same host (ghb-dell), same seeds "
            "32-63: one move covering both nodes scores 2.231 s; two move entries carrying the SAME "
            "weight score 2.269 s. The ~38 ms is the cost of switching to a different policy INSTANCE, "
            "not of different weights. Therefore the earlier observation that a t>=1.8 handoff is free "
            "holds only while one policy instance spans the node; any multi-phase assembly that binds a "
            "separately trained phase move must also pay this switching cost."
        ),
        "observed_at": NOW, "source_refs": refs,
    },
}

SOP_DOC = "kb/SOP-round-close-gpt-2026-12-12.md"

sop_art = {
    "id": "ART:SOP-round-close-gpt-2026-12-12.md",
    "type": "EvidenceArtifact", "schema_version": "0.2.0",
    "label": "SOP 卡：每轮实验收口必须以一轮 GPT 总结讨论收尾",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [{"kind": "REPOSITORY_FILE", "path": SOP_DOC, "sha256": sha(SOP_DOC), "verification": "VERIFIED"}],
    "data": {"path": SOP_DOC, "sha256": sha(SOP_DOC), "verification": "VERIFIED",
             "verification_note": "written 2026-12-12 from the user's standing instruction"},
}

sop_clm = {
    "id": "CLM:sprint:round-close-requires-gpt-review",
    "type": "Claim", "schema_version": "0.2.0",
    "label": "每轮实验收口必须完成一轮 GPT 总结讨论并把裁决入册",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": [{"kind": "REPOSITORY_FILE", "path": SOP_DOC, "sha256": sha(SOP_DOC), "verification": "VERIFIED"}],
    "data": {
        "statement": (
            "Every experiment round that produced new measured readings (including arms invalidated by "
            "SIGTERM, CPU fallback, label conflict or seed-band contamination) must be closed with one "
            "GPT summary/review round whose verdict is recorded verbatim and registered in the knowledge "
            "base; a round without a registered GPT verdict artifact is not closed."
        ),
        "scope": "process rule for this campaign's experiment rounds (all challenges)",
        "evidence_level": "EXPLORATORY",
        "limitations": (
            "Enforced procedurally (checklist + sweep), not by an automated gate; the check is a human "
            "review step at round close. GPT is not an independent experimental evidence source, so the "
            "verdict is a method review, not a measurement."
        ),
    },
}

art = {
    "id": "ART:K74-sprint-finish-segment-structure-free-weights-irrelevant-2026-12-12.md",
    "type": "EvidenceArtifact", "schema_version": "0.2.0",
    "label": "raw evidence: kb/K74-sprint-finish-segment-structure-free-weights-irrelevant-2026-12-12.md",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": refs,
    "data": {"path": K74, "sha256": sha(K74), "verification": "VERIFIED",
             "verification_note": "written 2026-12-12; all numbers in it come from the CLI JSON in "
                                  "experiments/sprint-a2-phasestructure/falsifier-2026-12-12/"},
}

obs_struct = {
    "id": "OBS:sprint:finish-phase-handoff-free-same-weight",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "零训练对照：drive→finish@1.8 交接在我方最好权重上也免费（+2 ms，舍入级）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": refs,
    "data": {
        "statement": (
            "Official CLI simulate sprint on ghb-dell, seeds 32-63, identical policy bytes for both "
            "nodes: single-node DG-11R program scored 2.229 s (32/32 finished, 22 falls); the same "
            "weight bound to a drive->finish node entry at t>=1.8 scored 2.231 s (32/32 finished, "
            "19 falls). Only 8/32 seeds differ, each by 0.01 s (rounding). The phase handoff at "
            "t>=1.8 therefore costs nothing; the known 0.07 s / 12-seed penalty applies only to "
            "entries at t>=0.3."
        ),
        "observed_at": NOW, "source_refs": refs,
    },
}

obs_fals = {
    "id": "OBS:sprint:finish-weight-assignment-irrelevant",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "伪证器取负分支：九个既有 finish 权重的装配全部落在 2.270–2.277（极差 7 ms）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": refs,
    "data": {
        "statement": (
            "Pre-registered cheap falsifier for DG-1 (assemble drive=r48 with nine different existing "
            "weights bound to the finish node; official CLI; ghb-dell; seeds 8-39): results "
            "2.270/2.273/2.273/2.273/2.274/2.274/2.275/2.276/2.277 s, median finish_t 2.285-2.295 s, "
            "all 32/32 finished, falls 12-21. The finish segment is therefore NOT a node-assignment "
            "problem: no existing move holds a materially better post-1.8 s behaviour. Recorded as "
            "negative knowledge; no further budget is spent on swapping an existing move into finish."
        ),
        "observed_at": NOW, "source_refs": refs,
    },
}

exp = {
    "id": "EXP:sprint:dg1-a2r-finish-handoff",
    "type": "Experiment", "schema_version": "0.2.0",
    "label": "DG-1 A2R：在交接分布上训练 finish 节点（hinge 配方），检验 1.8 s→线能否不减速",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": refs,
    "data": {
        "purpose": (
            "The ~65 ms champion gap sits in the 1.8-2.2 s line-entry segment (K70); structure is free "
            "and weight assignment is irrelevant (this run's two observations), so the only remaining "
            "lever inside this basin is training a finish move on the handoff state distribution so it "
            "holds speed to the line."
        ),
        "design_kind": (
            "single-variable arm: trained node = finish (programs/sprint-a2-deploy.json), warm start = "
            "r48 weights, ENV start='handoff' with home/banks/a2-finish-handoff.json (t=1.8, "
            "x~3.2-3.37 m), reward = r48's own hinge recipe (configs/sprint/sn_chain_hinge.py: w_prog=3.0, "
            "forward clip 2.5, w_smooth=0.1, w_fast=40, fast_q=2.35), MLX learner, seed 1204, 30 min."
        ),
        "arms": [
            {"name": "control", "what": "drive(r48)+finish(r48) assembly, official CLI on seeds 8-39",
             "result": "2.274 s, median finish_t 2.290 s, 32/32 finished"},
            {"name": "A2R", "what": "drive(r48)+finish(A2R) assembly, best checkpoint by in-loop TS on 8-39"},
        ],
        "primary_endpoint": (
            "official CLI simulate sprint on seeds 8-39: best-16-of-32 result of the assembled strategy, "
            "paired against the r48/r48 control assembly, plus the finish dwell median(finish_t) - 1.8 s."
        ),
        "success_criteria": (
            "assembled best-16-of-32 at least 20 ms better than the r48/r48 control with the paired CI "
            "lower bound >= -20 ms AND a shorter finish dwell. Training-side ret/success/metric@end are "
            "NOT gates (they stayed perfect while a deployed assembly lost 0.8 s, K70 section 5)."
        ),
        "stop_criteria": (
            "SIGTERM or CPU-learner fallback (train_s != ~1800 s, or 'MLX learner failed' > 0) invalidates "
            "the arm and it is re-run, not reported as a null. If the arm completes at full dose and the "
            "assembled gain is < 20 ms with the dwell unchanged, the finish segment is not reachable with "
            "this reward/initialiser and the next candidate is a different donor/curriculum."
        ),
    },
}

hyp = {
    "id": "HYP:sprint:finish-phase-speed-hold",
    "type": "Hypothesis", "schema_version": "0.2.0",
    "label": "进线段 1.8 s→线不减速是可学的（交接分布上的 finish move 训练可达）",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": refs,
    "data": {
        "statement": (
            "A finish move trained on the handoff state distribution with r48's own hinge recipe can learn "
            "to hold speed from 1.8 s to the line, closing part of the ~65 ms line-entry deficit that "
            "K70 measured (r48 decelerates 2.501->2.450 m/s over 1.8-2.18 s; the leader holds "
            "2.696->2.784 m/s)."
        ),
        "prediction": (
            "assembled drive(r48)->finish(A2R) scores >= 20 ms better than the r48/r48 control on seeds "
            "8-39, with a shorter finish dwell."
        ),
        "falsifier": (
            "A2R completes at full dose (train_s ~1800 s, zero MLX learner failures) and the assembled "
            "gain is < 20 ms with the finish dwell unchanged => the deficit is not reachable with this "
            "reward/initialiser; move to a different donor/curriculum rather than another node."
        ),
        "status": "TESTING",
    },
}


def upsert(path: Path, records: list[dict]) -> None:
    existing = [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.exists() else []
    by_id = {r["id"]: r for r in existing}
    for r in records:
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


upsert(KB / "knowledge.jsonl", [art, sop_art, sop_clm, obs_struct, obs_fals, obs_switch, exp, hyp])
upsert_relations([
    {"from": "EXP:sprint:dg1-a2r-finish-handoff", "relation": "TESTED_BY", "to": "HYP:sprint:finish-phase-speed-hold"},
    {"from": "CLM:sprint:round-close-requires-gpt-review", "relation": "DEPENDS_ON", "to": "ART:SOP-round-close-gpt-2026-12-12.md"},
    {"from": "OBS:sprint:finish-phase-handoff-free-same-weight", "relation": "SUPPORTS", "to": "HYP:sprint:finish-phase-speed-hold"},
    {"from": "OBS:sprint:finish-weight-assignment-irrelevant", "relation": "SUPPORTS", "to": "HYP:sprint:finish-phase-speed-hold"},
    {"from": "OBS:sprint:phase-switch-policy-instance-cost", "relation": "REVISES", "to": "OBS:sprint:finish-phase-handoff-free-same-weight"},
    {"from": "EXP:sprint:dg1-a2r-finish-handoff", "relation": "YIELDS_KNOWLEDGE", "to": "ART:K74-sprint-finish-segment-structure-free-weights-irrelevant-2026-12-12.md"},
])
print("registered")
