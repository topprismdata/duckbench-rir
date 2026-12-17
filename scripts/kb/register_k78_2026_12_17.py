#!/usr/bin/env python3
"""Register K78: the 2026-12-15/16 five-round GPT closeout (CAMPAIGN1216-1) and errata.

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

NOW = "2026-12-17T12:30:00+08:00"
PACKET = "duck-rl/docs/campaign-2026-12-16-rounds-gpt-consult-packet-v1-2026-12-17.md"
VERDICT = "duck-rl/docs/campaign-2026-12-16-rounds-gpt-verdict-v1-2026-12-17.md"
RAW = "kb/external/campaign-2026-12-16-rounds-gpt-verdict-v1-2026-12-17.raw.md"
K78 = "kb/K78-2026-12-17-rounds-gpt-closeout-and-errata.md"
TASK = "TASK:duckbench:campaign-2026-12-16"


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def ref(path: str, note: str | None = None) -> dict:
    out = {"kind": "REPOSITORY_FILE", "path": path, "sha256": sha(path), "verification": "VERIFIED"}
    if note:
        out["note"] = note
    return out


entities = [
    {"id": "ART:campaign1216-consult-packet-v1-2026-12-17", "type": "EvidenceArtifact",
     "schema_version": "0.2.0",
     "label": "raw evidence: CAMPAIGN1216-1 consult packet v1 (five-round closeout, 2026-12-17)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(PACKET)],
     "data": {"path": PACKET, "sha256": sha(PACKET), "verification": "VERIFIED",
              "verification_note": "consult packet sent to GPT; facts taken from campaign RESULTS artifacts",
              "task_ref": TASK}},
    {"id": "ART:campaign1216-gpt-verdict-v1-2026-12-17", "type": "EvidenceArtifact",
     "schema_version": "0.2.0",
     "label": "raw evidence: CAMPAIGN1216-1 GPT five-round closeout verdict (verbatim, 2026-12-17)",
     "recorded_at": NOW, "created_by": "agent", "origin": "EXTERNAL",
     "source_refs": [ref(VERDICT), ref(RAW, "same verbatim text under kb/external/, per DEC:KB-POLICY-01")],
     "data": {"path": VERDICT, "sha256": sha(VERDICT), "verification": "VERIFIED",
              "evidence_level": "CROSS_MODEL_CHALLENGED",
              "verification_note": "verbatim GPT verdict (marker CAMPAIGN1216-1, conversation 6b2368c2-7720-83ea-b415-5360d2e5d657); method review, not an independent measurement",
              "verdict": "CLOSE_WITH_OPEN_HYPOTHESIS", "task_ref": TASK}},
    {"id": "ART:K78-2026-12-17-rounds-gpt-closeout-errata", "type": "EvidenceArtifact",
     "schema_version": "0.2.0",
     "label": "raw evidence: K78 - CAMPAIGN1216-1 closeout record and append-only errata",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(K78)],
     "data": {"path": K78, "sha256": sha(K78), "verification": "VERIFIED",
              "verification_note": "our closeout record and errata table responding to CAMPAIGN1216-1",
              "task_ref": TASK}},
    {"id": "LR:campaign1216-gpt-verdict-v1", "type": "LearningResource", "schema_version": "0.2.0",
     "label": "CAMPAIGN1216-1 GPT five-round closeout verdict (verbatim text)",
     "recorded_at": NOW, "created_by": "agent", "origin": "EXTERNAL",
     "source_refs": [ref(RAW)],
     "data": {"resource_kind": "GPT_VERDICT_TEXT", "artifact_ref": RAW, "version": "v1", "task_ref": TASK}},
    {"id": "CLM:campaign:2026-12-16-rounds-gpt-verdict", "type": "Claim", "schema_version": "0.2.0",
     "label": "CAMPAIGN1216-1 ruling: CLOSE_WITH_OPEN_HYPOTHESIS; cliff CONFIRM, wobbly REVISE, wheel CONFIRM, sumo FALSIFY, gpu-rush CLOSE_WITH_OPEN_HYPOTHESIS",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(RAW, "the original text of the advice this claim is taken from"), ref(VERDICT), ref(PACKET, "the consultation packet the verdict answers")],
     "data": {
         "statement": "CAMPAIGN1216-1 returns overall CLOSE_WITH_OPEN_HYPOTHESIS for the 2026-12-15/16 five-round closeout. Cliff self-play chain: CONFIRM final5 (2539) frozen, final6 not submitted; final6 template-limit wording revised to TEMPLATE_BOUNDARY_OBSERVED; final2 post-hoc waiver retained as protocol deviation. Wobbly-raft sp1..sp4: REVISE - competitive result accepted (2090 provisional), but hard gate drifted 47/48 -> 46/48 (ORIGINAL_GATE FAIL, REVISED_GATE PASS, THRESHOLD_DRIFT). Wheel-r37c: CONFIRM G2 PASS vs historical baseline bg_212, does not confirm incumbent promotion (hidden 5.15 not on board); research gate and promotion gate separated. Sumo fc1/ba120: FALSIFY both candidates' acceptance hypotheses; conservative mode approved (ba60 retained, training HOLD, camper mechanism OPEN). GPU-rush probe: CLOSE_WITH_OPEN_HYPOTHESIS (asset-blocked, zero effective dose, ability untested). No new training authorisation; no immediate rollback required. Summary discussion obligation fulfilled; repository record update PENDING.",
         "scope": "Five rounds 2026-12-15/16 (cliff, wobbly-raft, wheel-r37c, sumo fc1/ba120, gpu-rush probe); does not cover other challenges",
         "evidence_level": "CROSS_MODEL_CHALLENGED", "origin": "EXTERNAL_ADVICE",
         "limitations": "External model method review based on the submitted packet's artifact summary; raw JSON not independently recomputed, historical gate freeze timestamps not checked, repository not modified by reviewer.",
         "task_ref": TASK}},
    {"id": "OBS:campaign:2026-12-16-rounds-gpt-disposition", "type": "Observation", "schema_version": "0.2.0",
     "label": "our disposition on CAMPAIGN1216-1: GPT debt closed, errata recorded append-only, incumbents kept, no new training budget",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(K78), ref(VERDICT)],
     "data": {
         "statement": "We accept CAMPAIGN1216-1: incumbents kept (cliff final5 2539, wobbly sp4 2090 provisional, wheel r37 chain 5.08 #3, sumo ba60 1569, gpu-rush no submission); no new training budget, cliff no mechanical final7, wobbly chain stopped, sumo conservative mode, gpu-rush re-check only after CLI/assets change. Errata recorded append-only in K78 (final6 TEMPLATE_BOUNDARY_OBSERVED; self-play gate incremental-value wording; wobbly ORIGINAL_GATE FAIL/THRESHOLD_DRIFT; wheel cross-pool noise open; sumo single-seed/scope wording; gpu-rush environment-blocked). CLM:campaign:2026-12-16-rounds-gpt-debt superseded by CLM:campaign:2026-12-16-rounds-gpt-verdict. No historical ART sha256 anchor rewritten.",
         "observed_at": NOW, "task_ref": TASK,
         "source_refs": [K78, VERDICT]}},
]

relations = [
    {"from": "LR:campaign1216-gpt-verdict-v1", "relation": "YIELDS_KNOWLEDGE", "to": "CLM:campaign:2026-12-16-rounds-gpt-verdict"},
    {"from": "CLM:campaign:2026-12-16-rounds-gpt-verdict", "relation": "SUPERSEDES", "to": "CLM:campaign:2026-12-16-rounds-gpt-debt"},
    {"from": "ART:campaign1216-gpt-verdict-v1-2026-12-17", "relation": "SUPPORTS", "to": "OBS:campaign:2026-12-16-rounds-gpt-disposition"},
    {"from": "ART:campaign1216-consult-packet-v1-2026-12-17", "relation": "SUPPORTS", "to": "CLM:campaign:2026-12-16-rounds-gpt-verdict"},
    {"from": "ART:K78-2026-12-17-rounds-gpt-closeout-errata", "relation": "SUPPORTS", "to": "OBS:campaign:2026-12-16-rounds-gpt-disposition"},
    {"from": "OBS:campaign:2026-12-16-rounds-gpt-disposition", "relation": "SUPPORTS", "to": "CLM:campaign:2026-12-16-rounds-gpt-verdict"},
    {"from": "CLM:campaign:2026-12-16-rounds-gpt-verdict", "relation": "REVISES", "to": "CLM:cliff:selfplay-dual-gate-template-2026-12-16"},
    {"from": "CLM:campaign:2026-12-16-rounds-gpt-verdict", "relation": "REVISES", "to": "CLM:wobbly:sp4-wup-lever-2026-12-16"},
    {"from": "CLM:campaign:2026-12-16-rounds-gpt-verdict", "relation": "REVISES", "to": "CLM:wheel:local-gate-vs-hidden-gap-2026-12-16"},
    {"from": "CLM:campaign:2026-12-16-rounds-gpt-verdict", "relation": "REVISES", "to": "CLM:sumo:pool-missing-archetype-overestimate-2026-12-16"},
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
