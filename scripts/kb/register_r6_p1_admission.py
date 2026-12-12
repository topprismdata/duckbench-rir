#!/usr/bin/env python3
"""Register the 2026-12-12 Sprint R6 P1 admission check (G01-G10) into the knowledge registry.

Idempotent by id: re-running replaces the same ids instead of duplicating them, and it
APPENDS only the records it owns (it never rewrites another record's bytes).
Every reference points at real bytes (sha256 computed here), never at remembered digests.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
NOW = "2026-12-12T07:20:00Z"
P1 = "experiments/sprint-r6-p1-admission-2026-12-12"


def sha(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def ref(path: str, note: str | None = None) -> dict:
    out = {"kind": "REPOSITORY_FILE", "path": path, "sha256": sha(path), "verification": "VERIFIED"}
    if note:
        out["note"] = note
    return out


refs = [
    ref(f"{P1}/ADMISSION.md"),
    ref(f"{P1}/admission.json"),
    ref(f"{P1}/build_admission.py"),
    ref(f"{P1}/MANIFEST.sha256"),
]

art = {
    "id": "ART:sprint-r6-p1-admission-2026-12-12.md",
    "type": "EvidenceArtifact", "schema_version": "0.2.0",
    "label": "raw evidence: Sprint R6 P1 admission check (G01-G10) - 7 PASS / 2 BLOCKED / 1 CONFLICT",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": refs,
    "data": {"path": f"{P1}/ADMISSION.md", "sha256": sha(f"{P1}/ADMISSION.md"), "verification": "VERIFIED",
             "verification_note": ("admission gate check only: no training started, no submission, confirmation band "
                                   "2002-2385 never read; admission.json is rebuilt by build_admission.py")},
}

dec = {
    "id": "DEC:sprint:r6-p1-admission-blocked",
    "type": "Decision", "schema_version": "0.2.0",
    "label": "P1 (A2R full-dose rerun) is NOT started: the admission checklist reads 7 PASS / 2 BLOCKED / 1 CONFLICT",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": refs,
    "data": {
        "statement": (
            "The R6 P1 admission checklist (G01-G10) was executed on 2026-12-12 without starting any training. "
            "G01 (donor r48 bytes), G02 (config + inherited recipe digests), G03 (handoff bank digest and sampling "
            "semantics), G04 (train_s clock semantics, MLX-fallback guard, pinned invocation), G07 (seed-band "
            "permissions, confirmation band sealed), G08 (assembly verdict tool and its five conjunctive criteria) "
            "and G10 (SIGTERM handling, log location, retry rule) PASS. G05 (disconnect-survival test) and G06 "
            "(Mac->Linux backend/precision/parallelism registration) are BLOCKED because no reachable Linux training "
            "host exists: 192.168.31.191 (the ssh-config WSL training server) is down, ghbstudio's banner times out, "
            "'ghb-dell' is neither an ssh alias nor a fleet name (ssh falls back to DNS 198.18.3.109 and is closed), "
            "and win187/dell58 are Windows hosts - the kit's uv project declares only darwin/arm64 and linux, so "
            "train.py cannot run there. G09 is a CONFLICT, not a pass: the frozen v4 invocation adds "
            "--ts-select last while DG-1 pre-registration requires 'TS_EVAL as the baseline recipe' "
            "(configs/sprint/sn_chain_hinge.py:59 => select=\"best\", band 100-115), and train.py:2324-2326 lets the "
            "CLI flag override the config - a second variable versus the pre-registration, the same defect class that "
            "voided the 11:0x arm's LR_FIXED change. The frozen rule requires 10/10 PASS, therefore P1 training did "
            "not start and no submission was made."
        ),
        "decided_at": NOW,
        "authority": "local freeze (user-approved R6 v4 gate: P1 requires 10/10 admission PASS before training)",
        "unlock_conditions": [
            "G05: on a reachable Linux host, measure systemd-run transient-service survival across an SSH disconnect, "
            "audit outer supervisor/timeout/systemd limits and record the SIGTERM sender's pid (no 'root cause fixed' "
            "claim before the sender is known)",
            "G06: register the target's learner backend, versions, precision width, parallelism and step rate, and "
            "state that an environment change is not a re-run of the original configuration",
            "G09 + the config docstring and host name: one v5 revision (drop --ts-select last, correct the docstring's "
            "refuted 38 ms claim and re-anchor, write the machine name as a resolvable name), then re-freeze",
        ],
        "source_refs": refs,
    },
}

obs_conflict = {
    "id": "OBS:sprint:r6-g09-ts-select-conflict",
    "type": "Observation", "schema_version": "0.2.0",
    "label": "frozen v4's --ts-select last contradicts DG-1's pre-registered baseline TS_EVAL (select=\"best\")",
    "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
    "source_refs": refs,
    "data": {
        "statement": (
            "DG-1 (docs/decisions/2026-12-11-sprint-post-A3-gates.md:37-40) pre-registers the A2R arm as 'reward = "
            "r48's OWN recipe ... with LR / STD / TS_EVAL as the baseline recipe'; the baseline recipe's TS_EVAL is "
            "configs/sprint/sn_chain_hinge.py:59 => select=\"best\" on band 100-115. The R6 v4 invocation instead adds "
            "--ts-select last, and train.py:2324-2326 copies the CLI's ts_select over the config's select, so the "
            "exported weights change from the baseline's mechanical best-by-TS to the last checkpoint. That is a "
            "second variable relative to the pre-registration - the same defect class that voided the 11:0x arm "
            "(fixed LR alongside the node change). The band itself is not a leak: 100-115 is disjoint from the "
            "comparison band 8-39 and from the sealed confirmation band 2002-2385. Recommended v5 fix: drop "
            "--ts-select last and restate the gate as 'selection only via the pre-registered TS band 100-115 and the "
            "baseline's mechanical best-by-TS; forbidden: selecting on 8-39 or 2002-2385, or re-selecting after seeing "
            "the assembly result'. The alternative (keep 'last' and declare it an intentional second variable) costs "
            "the arm's claim to inherit r48's whole recipe."
        ),
        "observed_at": NOW,
        "source_refs": refs,
    },
}


def upsert(path: Path, records: list[dict]) -> None:
    """Replace the records this script owns, appending them; other records' bytes stay untouched."""
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    by_id = {json.loads(l)["id"]: i for i, l in enumerate(lines) if l.strip()}
    for r in records:
        payload = json.dumps(r, ensure_ascii=False)
        if r["id"] in by_id:
            lines[by_id[r["id"]]] = payload
        else:
            lines.append(payload)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{path.name}: {len(records)} record(s) upserted")


def upsert_relations(records: list[dict]) -> None:
    path = KB / "relations.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    seen = {(json.loads(l)["from"], json.loads(l)["relation"], json.loads(l)["to"]) for l in lines if l.strip()}
    added = 0
    for r in records:
        key = (r["from"], r["relation"], r["to"])
        if key not in seen:
            lines.append(json.dumps(r, ensure_ascii=False))
            seen.add(key)
            added += 1
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"relations.jsonl: +{added} (total {len(lines)})")


upsert(KB / "knowledge.jsonl", [art, dec, obs_conflict])
upsert_relations([
    {"from": "OBS:sprint:r6-g09-ts-select-conflict", "relation": "SUPPORTS", "to": "ART:sprint-r6-p1-admission-2026-12-12.md"},
    {"from": "DEC:sprint:r6-p1-admission-blocked", "relation": "DEPENDS_ON", "to": "ART:sprint-r6-p1-admission-2026-12-12.md"},
])
