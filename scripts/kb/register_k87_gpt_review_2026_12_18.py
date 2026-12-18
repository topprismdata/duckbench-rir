#!/usr/bin/env python3
"""Register F5 GPT 3-round review (F5REV1→F5REV3, final PASS) + A3.
Zero training/submit. Appends 2 entities + 2 relations (idempotent)."""
import hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402
NOW = "2026-12-18T09:45:00+08:00"
D = "experiments/f5-cost-accounting-2026-12-18"
ADD = f"{D}/ADDENDUM-A3.md"
R1 = f"{D}/gpt-review/round1.txt"
R2 = f"{D}/gpt-review/round2.txt"
R3 = f"{D}/gpt-review/round3.txt"
ARCH = f"{D}/gpt-review/ARCHIVE.md"
JSONOUT = f"{D}/f5-results.json"


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def ref(p, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}
    if note:
        o["note"] = note
    return o


entities = [
    {"id": "ART:f5-cost-accounting-2026-12-18-gpt-review", "type": "EvidenceArtifact", "schema_version": "0.2.0",
     "label": "raw evidence: F5 GPT 3-round review (F5REV1 PASS method / F5REV2 A3 recognized / F5REV3 final PASS), temporary-chat session 6b248e6d-3098-83e9-9fb0-1349c05f1e88",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(ARCH, "round summaries + session link + fetch method (backend-api 200)"),
                     ref(R1), ref(R2), ref(R3),
                     ref(ADD, "A3 证据语义限定 appended after review")],
     "data": {"path": ARCH, "sha256": sha(ARCH), "verification": "VERIFIED",
              "verification_note": "round texts captured via in-page fetch of /backend-api/conversation/<id> (HTTP 200), longest finished assistant per round; temporary-chat session, user account draft untouched",
              "note": "cross-task methodology review; no single TASK binding"}},
    {"id": "CLM:f5:cost-accounting-2026-12-18-gpt-review-pass", "type": "Claim", "schema_version": "0.2.0",
     "label": "F5 GPT 3-round review final verdict PASS: NET_VALUE_NOT_ESTABLISHED upheld, 4 core quantities NOT_DERIVABLE upheld, A3 semantic qualifications accepted, no blockers",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(R1), ref(R2), ref(R3), ref(ARCH), ref(JSONOUT)],
     "data": {
        "statement": "Three-round external ChatGPT review of F5 net-engineering-value accounting (2026-12-18, temporary-chat session 6b248e6d-3098-83e9-9fb0-1349c05f1e88): R1 (F5REV1) rated accounting method PASS, evidence classification PASS WITH QUALIFICATION, substantive verdict NET_VALUE_NOT_ESTABLISHED; noted B1 is resource consumption not benefit, B2 is an interception fact not proven causal benefit, C1/C2 are proxies not maintenance cost/hours, VOID 190.0 min is budget reserve not consumption, 34.2 min is wall clock incl. wait and must not be summed with actual run; both sides need symmetric evidence standards; listed missing items P1 paired with/without-framework control, P2 decision incremental overhead record, P3 governance maintenance time ledger. R2 (F5REV2) accepted A3 with three added qualifications (7 events map to 5 unique decisions and do not equal 7 avoided invalid runs; VOID 3.7 min not yet attributable as governance incremental cost; action evidence covers a single day only, must not be extrapolated to B1's full window), confirmed verdict and four NOT_DERIVABLE unchanged, warned against double-counting B3 experiment savings and B4 repeated-error savings in future net accounting, and supplied the final SOP F5 wording. R3 (F5REV3) final ruling PASS: A3 and SOP F5 wording may be finalized as-is, no blockers, no frozen bytes need changing, no need to reopen F5 accounting; substantive verdict remains NET_VALUE_NOT_ESTABLISHED and approval does not mean net value is established.",
        "scope": "External ChatGPT review of F5 accounting and addendum layers only; 2026-12-18; zero training/submission; cross-task methodology claim, no single TASK binding",
        "evidence_level": "MEASURED",
        "limitations": "Single external reviewer (ChatGPT), reviewer was given the accounting summary rather than raw ledgers (R1 noted it did not independently recompute from raw ledgers); review is documentation/program review, not new empirical evidence; NET_VALUE_NOT_ESTABLISHED and the four NOT_DERIVABLE quantities are unchanged; P1/P2/P3 remain missing.",
        "epistemic_status": "SUPPORTED",
        "origin": "SELF_GENERATED",
        "form": "DECLARATIVE",
        "acquisition": "EXPERIENCE",
        "verification": "MEASURED"}},
    {"id": "ART:f5-cost-accounting-2026-12-18-addendum-a3", "type": "EvidenceArtifact", "schema_version": "0.2.0",
     "label": "raw evidence: F5 ADDENDUM-A3 (GPT-reviewed semantic qualifications, symmetric evidence standards; separate file because ADDENDUM.md was already sha-registered)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(ADD, "separate immutable A3 file; ADDENDUM.md A1/A2 bytes untouched")],
     "data": {"path": ADD, "sha256": sha(ADD), "verification": "VERIFIED",
              "verification_note": "A3 drafted from GPT review rounds F5REV1-F5REV3, finalized after R3 PASS",
              "note": "cross-task methodology review; no single TASK binding"}},
]

relations = [
    {"from": "ART:f5-cost-accounting-2026-12-18-gpt-review", "relation": "SUPPORTS",
     "to": "CLM:f5:cost-accounting-2026-12-18-gpt-review-pass"},
    {"from": "CLM:f5:cost-accounting-2026-12-18-gpt-review-pass", "relation": "REVISES",
     "to": "CLM:f5:cost-accounting-2026-12-18"},
    {"from": "ART:f5-cost-accounting-2026-12-18-addendum-a3", "relation": "SUPPORTS",
     "to": "CLM:f5:cost-accounting-2026-12-18-gpt-review-pass"},
]


def main():
    src = KB / "knowledge.jsonl"
    ids = set()
    for _, obj in factlayer.iter_entities(src):
        ids.add(obj.get("id"))
    missing = [e for e in entities if e["id"] not in ids]
    if missing:
        with open(src, "ab") as fh:
            for e in missing:
                fh.write((json.dumps(e, ensure_ascii=False) + "\n").encode("utf-8"))
    print("knowledge.jsonl: appended", len(missing))
    rp = KB / "relations.jsonl"
    lines = rp.read_text().splitlines() if rp.exists() else []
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
    rp.write_text("\n".join(out) + "\n")
    print("relations.jsonl: +%d (total %d)" % (added, len(out)))


if __name__ == "__main__":
    main()
