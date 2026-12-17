#!/usr/bin/env python3
"""Register the F5 post-registration addendum (K87 layer correction).
Zero training/submit. Appends 2 entities + 2 relations (idempotent).
The registered PREREG.md / RESULT.md / K87 / f5-results.json bytes are NOT touched:
corrections land in experiments/f5-cost-accounting-2026-12-18/ADDENDUM.md."""
import hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402
NOW = "2026-12-18T07:00:00+08:00"
D = "experiments/f5-cost-accounting-2026-12-18"
ADD = f"{D}/ADDENDUM.md"
RESULT = f"{D}/RESULT.md"
PREREG = f"{D}/PREREG.md"
JSONOUT = f"{D}/f5-results.json"


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def ref(p, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}
    if note:
        o["note"] = note
    return o


entities = [
    {"id": "ART:f5-cost-accounting-2026-12-18-addendum", "type": "EvidenceArtifact", "schema_version": "0.2.0",
     "label": "raw evidence: F5 post-registration addendum (VOID actions are consumed waste, reclassified out of benefit B-2; verdict reads NET_VALUE_NOT_ESTABLISHED)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(ADD, "registered-bytes-immutable correction layer; PREREG.md / RESULT.md / K87 / f5-results.json are not rewritten"),
                     ref(JSONOUT, "frozen PREREG output; B2 field kept as registered, reclassification is in the addendum")],
     "data": {"path": ADD, "sha256": sha(ADD), "verification": "VERIFIED",
              "verification_note": "actions.sqlite3 event chains re-read: every VOID action was RESERVED->HANDOFF/STARTED->PENDING_SETTLEMENT->VOID with readings=[]; actual-run span STARTED->PENDING 1.6/1.1/1.0 min for 3 measurable, 2 have no PENDING_STATE event; wall created_at->updated_at 34.2 min includes settlement wait",
              "note": "cross-task methodology accounting; no single TASK binding"}},
    {"id": "CLM:f5:cost-accounting-2026-12-18-void-reclassification", "type": "Claim", "schema_version": "0.2.0",
     "label": "F5 addendum: the 5 VOID actions (190.0 min reserved, 3.7 min measured actual run, 34.2 min wall) are consumed waste and are reclassified out of benefit B-2; B-2 benefit is only the 7 pre-launch REJECTED events (5 unique decisions); NET_VALUE_NOT_ESTABLISHED",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(ADD), ref(RESULT), ref(PREREG), ref(JSONOUT)],
     "data": {
        "statement": "Post-registration audit of the F5 accounting corrects the classification of VOID actions without changing the verdict. Every VOID action in actions.sqlite3 ran before being voided (RESERVED -> HANDOFF consumed:true or STATE STARTED -> STATE PENDING_SETTLEMENT (exit_code 0, readings []) -> STATE VOID): ACT-e1fbd176 (1.6 min STARTED->PENDING, 11.0 min wall), ACT-53b41bae (1.1 / 6.7), ACT-dadbaa28 (1.0 / 3.4), ACT-1ab424d5 (no PENDING event; 6.1 wall upper bound), ACT-d03717cc (no PENDING event; 7.0 wall upper bound); reserved total 190.0 min, measured run 3.7 min for the three observable, wall total 34.2 min. Therefore VOID is consumed waste, not an avoided invalid run; the benefit-side B-2 avoidance is only the 7 pre-launch REJECTED events over 5 unique decisions (budget_exhausted 4, unsettled_previous 2, already_consumed 1) and is count-only (no counterfactual minutes). The 34.2 min wall includes settlement wait and is not compute minutes. The verdict NOT_FALSIFIED_BY_THIS_ACCOUNTING is to be read as NET_VALUE_NOT_ESTABLISHED (net value not determinable): it does not mean the falsification signal was tested and did not fire.",
        "scope": "Correction layer over CLM:f5:cost-accounting-2026-12-18; re-read of actions.sqlite3 event chains; 2026-12-18; zero training/submission",
        "evidence_level": "MEASURED",
        "limitations": "f5-results.json keeps the frozen B2_avoided_invalid_runs field as registered (PREREG definition); this addendum is the authoritative reclassification. Two of the five VOID actions have no PENDING_SETTLEMENT event, so their actual-run duration has only a wall-clock upper bound. The verdict and the four NOT_DERIVABLE core quantities (B3, B4, C3, C4) are unchanged.",
        "epistemic_status": "SUPPORTED",
        "origin": "SELF_GENERATED",
        "form": "DECLARATIVE",
        "acquisition": "EXPERIENCE",
        "verification": "MEASURED"}},
]

relations = [
    {"from": "ART:f5-cost-accounting-2026-12-18-addendum", "relation": "SUPPORTS",
     "to": "CLM:f5:cost-accounting-2026-12-18-void-reclassification"},
    {"from": "CLM:f5:cost-accounting-2026-12-18-void-reclassification", "relation": "REVISES",
     "to": "CLM:f5:cost-accounting-2026-12-18"},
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
