#!/usr/bin/env python3
"""Register K79: the W1 wheel r37 GPT closeout (WHEELR37-1), errata, P1 F-pool decomposition,
complete E0 rebuild curve, and SOP v2 governance extension.

Idempotent by id: new records are appended to knowledge.jsonl only if absent;
relations are deduped by (from, relation, to). Small files only; the 3.8 GB
knowledge.jsonl is appended to, never rewritten.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402

NOW = "2026-12-17T14:10:00+08:00"
PACKET = "duck-rl/docs/wheel-r37-closeout-gpt-consult-packet-v1-2026-12-17.md"
VERDICT = "duck-rl/docs/wheel-r37-closeout-gpt-verdict-v1-2026-12-17.md"
RAW = "kb/external/wheel-r37-closeout-gpt-verdict-v1-2026-12-17.raw.md"
K79 = "kb/K79-2026-12-17-wheel-r37-gpt-closeout-errata-and-fpool-decomposition.md"
SOP2 = "kb/SOP-round-close-gpt-v2-2026-12-17.md"
SOP1 = "kb/SOP-round-close-gpt-2026-12-12.md"
FP_DEC = "r37_wheel_theta/closeout/f_pool_decomposition.json"
FP_SCRIPT = "r37_wheel_theta/closeout/f_pool_decomposition.py"
CURVE = "r37_wheel_theta/evidence/ts-curve/e0_rebuild_complete_ts_eval.jsonl"
K75 = "kb/K75-wheel-r37-chain-frozen-gate-pass-and-dual-reference-2026-12-12.md"
TASK = "TASK:duckbench:wheel:r37"


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def ref(path: str, note: str | None = None) -> dict:
    out = {"kind": "REPOSITORY_FILE", "path": path, "sha256": sha(path), "verification": "VERIFIED"}
    if note:
        out["note"] = note
    return out


entities = [
    {"id": "ART:wheelr37-consult-packet-v1-2026-12-17", "type": "EvidenceArtifact",
     "schema_version": "0.2.0",
     "label": "raw evidence: WHEELR37-1 consult packet v1 (wheel r37 closeout, 2026-12-17)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(PACKET)],
     "data": {"path": PACKET, "sha256": sha(PACKET), "verification": "VERIFIED",
              "verification_note": "consult packet sent to GPT; facts taken from r37_wheel_theta artifacts",
              "task_ref": TASK}},
    {"id": "ART:wheelr37-gpt-verdict-v1-2026-12-17", "type": "EvidenceArtifact",
     "schema_version": "0.2.0",
     "label": "raw evidence: WHEELR37-1 GPT wheel r37 closeout verdict (verbatim, 2026-12-17)",
     "recorded_at": NOW, "created_by": "agent", "origin": "EXTERNAL",
     "source_refs": [ref(VERDICT), ref(RAW, "same verbatim text under kb/external/, per DEC:KB-POLICY-01")],
     "data": {"path": VERDICT, "sha256": sha(VERDICT), "verification": "VERIFIED",
              "evidence_level": "CROSS_MODEL_CHALLENGED",
              "verification_note": "verbatim GPT verdict (marker WHEELR37-1, conversation 6b23769e-b3a4-83e9-a7ba-a84512c0351e); method review, not an independent measurement",
              "verdict": "CLOSE_WITH_OPEN_HYPOTHESIS", "task_ref": TASK}},
    {"id": "ART:K79-2026-12-17-wheel-r37-closeout", "type": "EvidenceArtifact",
     "schema_version": "0.2.0",
     "label": "raw evidence: K79 - W1 wheel r37 GPT closeout record, errata and F-pool decomposition",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(K79)],
     "data": {"path": K79, "sha256": sha(K79), "verification": "VERIFIED",
              "verification_note": "our closeout record responding to WHEELR37-1", "task_ref": TASK}},
    {"id": "ART:wheelr37-fpool-decomposition-2026-12-17", "type": "EvidenceArtifact",
     "schema_version": "0.2.0",
     "label": "raw evidence: descriptive decomposition of the 64-seed G3-F panel (zero training)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(FP_DEC), ref(FP_SCRIPT),
                     ref("r37_wheel_theta/g3-panels/leg-f-e0/candidate-e2_endpoint.json"),
                     ref("r37_wheel_theta/g3-panels/leg-f-e0/reference-e0_orig.json")],
     "data": {"path": FP_DEC, "sha256": sha(FP_DEC), "verification": "VERIFIED",
              "verification_note": "P1 decomposition; all-64 mean delta +246.25 ms is the frozen statistic; subsets are diagnostics only",
              "task_ref": TASK}},
    {"id": "ART:wheelr37-e0-rebuild-complete-curve-2026-12-17", "type": "EvidenceArtifact",
     "schema_version": "0.2.0",
     "label": "raw evidence: complete 99-row E0 rebuild ts_eval curve (snapshot-independent copy)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(CURVE)],
     "data": {"path": CURVE, "sha256": sha(CURVE), "verification": "VERIFIED",
              "verification_note": "complete run curve (99 rows) vs original E0 (86 rows): 35 common steps, 35/35 four-field identical; audit JSON snapshot had 94 rows / 33 common",
              "task_ref": TASK}},
    {"id": "ART:SOP-round-close-gpt-v2-2026-12-17.md", "type": "EvidenceArtifact",
     "schema_version": "0.2.0",
     "label": "SOP v2: round-close GPT discussion + governance extension (2026-12-17)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(SOP2), ref(SOP1, "v1 original, immutable, still registered")],
     "data": {"path": SOP2, "sha256": sha(SOP2), "verification": "VERIFIED",
              "verification_note": "v2 appends section 7 governance rules (CAMPAIGN1216-1 + WHEELR37-1); v1 unchanged",
              "task_ref": TASK}},
    {"id": "LR:wheelr37-gpt-verdict-v1", "type": "LearningResource", "schema_version": "0.2.0",
     "label": "WHEELR37-1 GPT wheel r37 closeout verdict (verbatim text)",
     "recorded_at": NOW, "created_by": "agent", "origin": "EXTERNAL",
     "source_refs": [ref(RAW)],
     "data": {"resource_kind": "GPT_VERDICT_TEXT", "artifact_ref": RAW, "version": "v1", "task_ref": TASK}},
    {"id": "CLM:wheel:r37:gpt-verdict", "type": "Claim", "schema_version": "0.2.0",
     "label": "WHEELR37-1 ruling: CLOSE_WITH_OPEN_HYPOTHESIS; G2 PASS confirmed, G3-F FAIL, mechanism OPEN, chain STOP, no new training",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(RAW, "the original text of the advice this claim is taken from"), ref(VERDICT), ref(PACKET)],
     "data": {
         "statement": "WHEELR37-1 returns overall CLOSE_WITH_OPEN_HYPOTHESIS for the wheel r37 round: the pre-registered endpoint ckpt-75005952 G2 PASS vs historical baseline bg_212 is CONFIRMED (but the contract is point estimate >= 84 ms and CI excluding zero, not a 95% proof of >= 84 ms); the matched-E0 second leg is report-only (-0.0688 s < material bar); G3-H direction PASS (t-CI includes 0, bootstrap excludes 0, reported side by side); G3-F direction FAIL (+0.2463 s, not 'significantly worse'); theta mechanism and washout retention stay OPEN because G1 is NOT_RUN; TS selection failure is NOT_ESTABLISHED (one reversal instance); original E0 is confirmed as a Behaviorally Equivalent Matched Control (not byte-identical); r37 chain STOP, no incumbent promotion, no new training; erratum and F-pool decomposition recorded in K79.",
         "scope": "Wheel r37 theta-curriculum chain (W1, 2026-12-12); does not cover other challenges or future theta-curriculum experiments",
         "evidence_level": "CROSS_MODEL_CHALLENGED", "origin": "EXTERNAL_ADVICE",
         "limitations": "External model method review based on the submitted packet's artifact summary; raw JSON not independently recomputed, historical gate freeze timestamps not checked, repository not modified by reviewer.",
         "task_ref": TASK}},
    {"id": "OBS:wheel:r37:gpt-disposition", "type": "Observation", "schema_version": "0.2.0",
     "label": "our disposition on WHEELR37-1: GPT debt closed, r37 chain STOP, G1 stays NOT_RUN, P1 decomposition executed, SOP v2 written",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(K79), ref(VERDICT), ref(FP_DEC)],
     "data": {
         "statement": "We accept WHEELR37-1: r37 chain archived STOP; incumbent wheel policy unchanged (r37 chain board 5.08 #3); no new training, no additional budget, no leaderboard submission; A/B arm and actor/PPO stay BLOCKED. DEC:wheel:r37:gpt-round-debt superseded by CLM:wheel:r37:gpt-verdict. P1 F-pool decomposition executed with zero training/new evaluation (full-64 +246.25 ms = both-finished 61 seeds +81.25 ms + candidate-DNF 2 seeds +294.06 ms + reference-DNF 1 seed -129.06 ms). P2 static telemetry check found no per-tick theta/rim_speed trajectory, so G1 stays NOT_RUN. Errata (behaviorally equivalent control naming; Development-panel Completion Eligibility Gate naming; F-pool contract wording; one-sided DNF diagnostic) recorded append-only in K79; K75 bytes and all historical ART sha256 anchors unchanged. Panel lifecycle and SOP v2 section 7 rules registered.",
         "observed_at": NOW, "task_ref": TASK,
         "source_refs": [K79, VERDICT, FP_DEC]}},
    {"id": "CLM:sop:v2-governance-rules", "type": "Claim", "schema_version": "0.2.0",
     "label": "SOP v2 governance extension: gate-layer separation, panel lifecycle, threshold freeze, tie semantics, append-only errata, asset precheck",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(SOP2), ref(RAW)],
     "data": {
         "statement": "SOP-round-close-gpt v2 (2026-12-17) appends section 7: (1) Mechanism/Research/Generalization/Promotion gates are separate and low-level PASS does not carry upward; a frozen direction-gate FAIL is not reclassified INCONCLUSIVE; (2) evaluation panels have registered lifecycle roles and become development panels once used for selection; revealed pools stop being independent confirmation; (3) thresholds, DNF rules, win denominators, seed bands and panel roles are frozen before results; threshold drift is recorded with ORIGINAL_GATE/REVISED_GATE/PROTOCOL_DEVIATION; (4) tie/double-loss tracks report half-point score, pure win rate, double-loss rate and official scoring semantics together; (5) errata are append-only, control equivalence distinguishes byte/path/behaviour levels, and DNF sensitivity states its removal direction; (6) asset preflight precedes training launch; (7) stopping an experiment is not falsifying a research direction.",
         "scope": "process rules for this campaign's experiment rounds (all challenges)",
         "evidence_level": "EXPLORATORY",
         "limitations": "Process rule distilled from two GPT closeouts (CAMPAIGN1216-1, WHEELR37-1); enforced procedurally at round close, not by an automated gate; v1 rules remain in force unchanged.",
         "task_ref": TASK}},
]

relations = [
    {"from": "LR:wheelr37-gpt-verdict-v1", "relation": "YIELDS_KNOWLEDGE", "to": "CLM:wheel:r37:gpt-verdict"},
    {"from": "CLM:wheel:r37:gpt-verdict", "relation": "SUPERSEDES", "to": "DEC:wheel:r37:gpt-round-debt"},
    {"from": "ART:wheelr37-gpt-verdict-v1-2026-12-17", "relation": "SUPPORTS", "to": "OBS:wheel:r37:gpt-disposition"},
    {"from": "ART:wheelr37-consult-packet-v1-2026-12-17", "relation": "SUPPORTS", "to": "CLM:wheel:r37:gpt-verdict"},
    {"from": "ART:K79-2026-12-17-wheel-r37-closeout", "relation": "SUPPORTS", "to": "OBS:wheel:r37:gpt-disposition"},
    {"from": "OBS:wheel:r37:gpt-disposition", "relation": "SUPPORTS", "to": "CLM:wheel:r37:gpt-verdict"},
    {"from": "ART:wheelr37-fpool-decomposition-2026-12-17", "relation": "SUPPORTS", "to": "OBS:wheel:r37:gpt-disposition"},
    {"from": "ART:wheelr37-e0-rebuild-complete-curve-2026-12-17", "relation": "SUPPORTS", "to": "OBS:wheel:r37:runtime-source-drift"},
    {"from": "ART:SOP-round-close-gpt-v2-2026-12-17.md", "relation": "SUPPORTS", "to": "CLM:sop:v2-governance-rules"},
    {"from": "CLM:wheel:r37:gpt-verdict", "relation": "REVISES", "to": "OBS:wheel:r37:runtime-source-drift"},
    {"from": "CLM:wheel:r37:gpt-verdict", "relation": "REVISES", "to": "DEC:wheel:r37:e0-rebuild-completed"},
    {"from": "CLM:wheel:r37:gpt-verdict", "relation": "REVISES", "to": "OBS:wheel:r37:ts-pool-winner-reversed"},
    {"from": "CLM:wheel:r37:gpt-verdict", "relation": "REVISES", "to": "CLM:wheel:r37:g3-f-direction-fail"},
    {"from": "CLM:wheel:r37:gpt-verdict", "relation": "REVISES", "to": "CLM:wheel:r37:g2-pass"},
]


def existing_ids() -> set:
    ids = set()
    for name in ("domain", "assets", "experiments", "evaluations", "knowledge", "learning"):
        p = KB / f"{name}.jsonl"
        if not p.exists():
            continue
        with open(p, "rb") as fh:
            for raw in fh:
                if not raw.strip():
                    continue
                ids.add(factlayer.loads_line(raw).get("id"))
    return ids


def main() -> None:
    ids = existing_ids()
    missing = [e for e in entities if e["id"] not in ids]
    if missing:
        with open(KB / "knowledge.jsonl", "a", encoding="utf-8") as fh:
            for e in missing:
                fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    print(f"knowledge.jsonl: appended {len(missing)}")
    rpath = KB / "relations.jsonl"
    lines = rpath.read_text().splitlines() if rpath.exists() else []
    seen, out = set(), []
    for line in lines:
        if not line.strip():
            continue
        r = json.loads(line)
        key = (r["from"], r["relation"], r["to"])
        if key in seen:
            continue
        seen.add(key)
        out.append(line)
    added = 0
    for r in relations:
        key = (r["from"], r["relation"], r["to"])
        if key not in seen:
            out.append(json.dumps(r, ensure_ascii=False))
            seen.add(key)
            added += 1
    rpath.write_text("\n".join(out) + "\n")
    print(f"relations.jsonl: +{added} (total {len(out)})")


if __name__ == "__main__":
    main()
