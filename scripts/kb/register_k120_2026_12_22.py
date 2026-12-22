#!/usr/bin/env python3
"""Register (append-only, idempotent): K120 independent-audit settlement node,
audit ART entities (design doc, packet v1, R1 verdict raw gen-A, DOM variant,
R2 receipt v1.1), audit verdict CLM (GREEN_WITH_NOTES stage / final PENDING),
and relations. No existing entity is modified."""
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys_path = str(ROOT / "scripts" / "kb")
NOW = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")

DOCS = {
    "ART:K120-2026-12-22-independent-audit-gov-full-settlement":
        ("kb/K120-2026-12-22-independent-audit-gov-full-settlement.md",
         "raw evidence: K120 - independent audit (INDEPENDENT-AUDIT-GOV-FULL-1) settlement and governance errata (R1 GREEN_WITH_NOTES stage per gen-A; R2 receipt delivered; final ruling PENDING; errata-01..09)"),
    "ART:independent-audit-gov-full-design-2026-12-22":
        ("docs/specs/2026-12-22-independent-audit-gov-full-design.md",
         "audit design doc (user-signed; sha 4839099a...; scope full E1-E5; auditor gpt_sealed)"),
    "ART:independent-audit-gov-full-packet-v1-2026-12-22":
        ("duck-rl/docs/independent-audit-gov-full-gpt-consult-packet-v1-2026-12-22.md",
         "audit consult packet v1 (frozen 090b1732; A-01..A-16; delivered conv 6b2a49c8)"),
    "ART:independent-audit-gov-full-verdict-raw-gen-a-2026-12-22":
        ("duck-rl/docs/independent-audit-gov-full-gpt-verdict-v1-2026-12-22.raw.txt",
         "R1 verdict authoritative gen-A (f3b4b560; 1V[A-10]/15NV; GREEN_WITH_NOTES stage; head 27 chars backfill-rebuilt)"),
    "ART:independent-audit-gov-full-verdict-domvariant-2026-12-22":
        ("duck-rl/docs/independent-audit-gov-full-gpt-verdict-v1-2026-12-22.domvariant.txt",
         "R1 verdict DOM display variant provenance (2V[A-10,A-15]/14NV transient; regeneration variance registered, not authoritative)"),
    "ART:independent-audit-gov-full-r2-receipt-v1-1-2026-12-22":
        ("duck-rl/docs/independent-audit-gov-full-gpt-r2-receipt-v1-2026-12-22.md",
         "R2 receipt v1.1 delivered text + post-delivery errata-07 (single receipt; AUD-R1-01..10 responses; R2-01..08 ZIP index; SUPPLIED_PENDING_FINAL wording)"),
}


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def ref(p):
    return {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}


def base(eid, typ, label, refs, data):
    return {"id": eid, "type": typ, "schema_version": "0.2.0", "label": label,
            "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
            "source_refs": refs, "data": data}


ZIP_SHA = "5d14a189621fdd0742c4586f18578d2db1049387c9b5847023160f956fb06766"

ents = []
for eid, (path, label) in DOCS.items():
    ents.append(base(eid, "EvidenceArtifact", "raw evidence: " + label, [ref(path)],
                     {"path": path, "sha256": sha(path), "verification": "VERIFIED",
                      "verification_note": "origin=EXTERNAL conversation (GPT 6.2 Sol, session 6b2a49c8-cf84-83e8-94ef-a387b2362ee4); independence CROSS_SESSION_AUDITED_SAME_FAMILY (errata-09); raw head 27 chars backfill note (gen-A)"}))

ents.append(base(
    "CLM:audit:gov-full-r1-green-with-notes-pending-final-2026-12-22", "Claim",
    "Independent audit INDEPENDENT-AUDIT-GOV-FULL-1 R1: GREEN_WITH_NOTES stage (1V/15NV per gen-A), material_discrepancy=0, historical verdicts maintained; R2 receipt delivered with evidence ZIP; final ruling PENDING_FINAL_RULING_NOT_OBTAINED",
    [ref("duck-rl/docs/independent-audit-gov-full-gpt-verdict-v1-2026-12-22.raw.txt"),
     ref("duck-rl/docs/independent-audit-gov-full-gpt-r2-receipt-v1-2026-12-22.md"),
     ref("kb/K120-2026-12-22-independent-audit-gov-full-settlement.md")],
    {"statement": "R1 (gen-A authoritative, f3b4b560): GREEN_WITH_NOTES stage; claims A-10 VERIFIED (v13 G4 arithmetic), 15 NOT_VERIFIABLE (auditor without repo bytes); material_discrepancy_count=0; BROOD-R1-CLOSE-1 and SUMO-R6-CLOSE-1 maintained CLOSED_WITH_OPEN_HYPOTHESES; all NOT_AUTHORIZED items stand (no resubmit/retrain/1148+ consumption/auto-monitoring/extra probes). R2 evidence delivered (ZIP sha 5d14a189..., 30 files): per-round b3 vs x15 64/64 zero outcome diff; v13 G4 direct recompute 24-39-1; mv pin byte-level hashes; git single-parent chain; submit timing chain with submit_call_count NOT_VERIFIABLE fallback; A-04 attribution downgrade accepted. Final ruling NOT OBTAINED after could-not-load x2 + Reload x3 (bounded) + empty turn; audit_final=PENDING; GREEN_WITH_NOTES must not be externally presented as full independent verification of all governance mechanisms.",
     "scope": "governance audit record level only; no experiments, no submissions, no pool consumption authorized",
     "evidence_level": "CROSS_SESSION_AUDITED_SAME_FAMILY",
     "limitations": "auditor (GPT 6.2 Sol) received packet text + R2 evidence ZIP; repository command execution not independently run by auditor; regeneration variance registered (gen-A 1V/15NV vs display 2V/14NV); delivered receipt carries errata-07 (audit_evidence_commit mislabel, corrected c8861678)",
     "evidence_zip_sha256": ZIP_SHA}))

rels = [
    {"from": "ART:K120-2026-12-22-independent-audit-gov-full-settlement", "relation": "SUPPORTS", "to": "CLM:audit:gov-full-r1-green-with-notes-pending-final-2026-12-22"},
    {"from": "ART:independent-audit-gov-full-verdict-raw-gen-a-2026-12-22", "relation": "SUPPORTS", "to": "CLM:audit:gov-full-r1-green-with-notes-pending-final-2026-12-22"},
    {"from": "ART:independent-audit-gov-full-packet-v1-2026-12-22", "relation": "SUPPORTS", "to": "CLM:audit:gov-full-r1-green-with-notes-pending-final-2026-12-22"},
    {"from": "ART:independent-audit-gov-full-r2-receipt-v1-1-2026-12-22", "relation": "SUPPORTS", "to": "CLM:audit:gov-full-r1-green-with-notes-pending-final-2026-12-22"},
    {"from": "ART:independent-audit-gov-full-verdict-domvariant-2026-12-22", "relation": "DERIVES_FROM", "to": "ART:independent-audit-gov-full-verdict-raw-gen-a-2026-12-22"},
    {"from": "ART:independent-audit-gov-full-r2-receipt-v1-1-2026-12-22", "relation": "DERIVES_FROM", "to": "ART:independent-audit-gov-full-packet-v1-2026-12-22"},
    {"from": "ART:K120-2026-12-22-independent-audit-gov-full-settlement", "relation": "DERIVES_FROM", "to": "ART:K118-2026-12-22-brood-r1-gpt-closeout-settlement"},
    {"from": "ART:K120-2026-12-22-independent-audit-gov-full-settlement", "relation": "DERIVES_FROM", "to": "ART:K119-2026-12-22-sumo-r6-gpt-closeout-settlement"},
    {"from": "ART:K120-2026-12-22-independent-audit-gov-full-settlement", "relation": "DERIVES_FROM", "to": "ART:independent-audit-gov-full-design-2026-12-22"},
]


def main():
    import sys
    sys.path.insert(0, sys_path)
    import factlayer  # noqa: E402

    ids = set()
    for name in ("domain", "assets", "experiments", "evaluations", "knowledge", "learning"):
        p = KB / f"{name}.jsonl"
        if p.exists():
            with open(p, "rb") as fh:
                for raw in fh:
                    if b'"id"' in raw[:40]:
                        try:
                            ids.add(factlayer.loads_line(raw)["id"])
                        except Exception:
                            pass
    miss = [e for e in ents if e["id"] not in ids]
    with open(KB / "knowledge.jsonl", "a", encoding="utf-8") as fh:
        for e in miss:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    rp = KB / "relations.jsonl"
    lines = rp.read_text().splitlines()
    seen = {(json.loads(l)["from"], json.loads(l)["relation"], json.loads(l)["to"]) for l in lines if l.strip()}
    added = 0
    for r in rels:
        k = (r["from"], r["relation"], r["to"])
        if k not in seen:
            lines.append(json.dumps(r, ensure_ascii=False))
            seen.add(k)
            added += 1
    rp.write_text("\n".join(lines) + "\n")
    print("appended", len(miss), "entities, +", added, "relations")


if __name__ == "__main__":
    main()
