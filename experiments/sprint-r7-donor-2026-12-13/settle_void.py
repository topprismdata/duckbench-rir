#!/usr/bin/env python3
"""Register the R7 aborted-attempt GPT verdict and settle the action as VOID.

The action started (trained 98 s), so its terminal transition requires a registered
EXTERNAL verdict bound to the action (decide.require_round_review). This registers
that verdict as an EvidenceArtifact and then calls settle() with outcome=VOID.
Idempotent: re-running replaces the same ART id and a settled action is a no-op.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import settle  # noqa: E402

ACTION = "ACT-e1fbd17617444e0da16300146bb30b0f"
DECISION = "DEC:graph:e4b24c0851074996"
VERDICT_PATH = "duck-rl/kb/evidence/sprint-r7-donor-2026-12-13/reviews/gpt-verdict-r7-void-1.md"
ART_ID = "ART:GPT-R7-VOID-1"
NOW = "2026-12-14T00:30:00Z"


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def ref(rel, note=None):
    r = {"kind": "REPOSITORY_FILE", "path": rel, "sha256": sha(rel), "verification": "VERIFIED"}
    if note:
        r["note"] = note
    return r


art = {
    "id": ART_ID,
    "type": "EvidenceArtifact",
    "schema_version": "0.2.0",
    "label": "GPT verdict (marker R7-VOID-1) on the aborted R7 dg11r finish attempt: CONFIRM the 98 s stop, agree to settle the attempt as VOID",
    "recorded_at": NOW,
    "created_by": "agent",
    "origin": "EXTERNAL",
    "source_refs": [ref(VERDICT_PATH, "the verbatim GPT verdict")],
    "data": {
        "action_id": ACTION,
        "verification": "VERIFIED",
        "path": VERDICT_PATH,
        "sha256": sha(VERDICT_PATH),
        "marker": "R7-VOID-1",
        "verdict": "CONFIRM",
        "statement": ("Independent review of the aborted R7 attempt: the failure is a deterministic "
                      "deployment node-binding error (in-loop eval `no node run`), not a training "
                      "result; the 98 s stop is justified; settle as VOID (infrastructure failure), "
                      "not SETTLED (no readings); the fix is independently verified; a fresh attempt "
                      "should be registered separately, the aborted attempt keeps its 98 s charge."),
    },
}

# 1. upsert the ART into knowledge.jsonl
kpath = ROOT / "kb/data/knowledge.jsonl"
rows = [json.loads(l) for l in kpath.read_text(encoding="utf-8").splitlines() if l.strip()]
by = {r["id"]: r for r in rows}
had = ART_ID in by
by[ART_ID] = art
order = [r["id"] for r in rows if r["id"] != ART_ID] + ([ART_ID] if not had else [])
# preserve original position if it existed
if had:
    order = [r["id"] for r in rows]
kpath.write_text("\n".join(json.dumps(by[i], ensure_ascii=False) for i in order) + "\n",
                 encoding="utf-8")
print(f"{'replaced' if had else 'added'} {ART_ID}")

# 2. settle the action as VOID
evidence = {
    "outcome": "VOID",
    "readings": [],
    "write_off": {
        "evidence_ref": "duck-rl/home/runs/r7_dg11r_finish/train.log",
        "reason": ("in-loop TS eval failed on every checkpoint (policy 1: no node \"run\" in the "
                   "deploy program); BASE_STRATEGY bound the donor move to `run`, which the "
                   "drive/finish/recover program lacks -> no valid checkpoint selection, export "
                   "would be void; the run was stopped at 98 s. No valid readings were produced. "
                   "Fix (submissions/r7_dg11r_drive.json binding the donor to `drive`) is "
                   "independently verified; a fresh attempt is registered separately."),
    },
    "consultation": {
        "verdict_ref": ART_ID,
        "summary": ("CONFIRM / VOID: in-loop eval node-binding failure voided checkpoint selection "
                    "and the export; 98 s stop justified; fix independently verified; re-attempt "
                    "allowed, aborted attempt keeps its charge and is not a valid result."),
        "disposition": "CONFIRM",
        "external_advice": False,
    },
}
result = settle.settle(ROOT, ACTION, evidence)
print(json.dumps(result, ensure_ascii=False, indent=1))
