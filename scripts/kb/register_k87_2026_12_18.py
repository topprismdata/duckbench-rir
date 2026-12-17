#!/usr/bin/env python3
"""Register K87: F5 net-engineering-value accounting (measurable proxies; 4 core quantities NOT_DERIVABLE).
Zero training/submit. Appends 4 entities + 2 relations (idempotent).
Reads the live knowledge.jsonl streaming and rewrites it line-by-line (never loads the multi-GB file)."""
import hashlib, json, os, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402
NOW = "2026-12-18T06:00:00+08:00"
D = "experiments/f5-cost-accounting-2026-12-18"
PREREG = f"{D}/PREREG.md"
RESULT = f"{D}/RESULT.md"
INPUTS = f"{D}/f5-inputs.json"
JSONOUT = f"{D}/f5-results.json"
RUN = f"{D}/run_f5.py"
K87 = "kb/K87-2026-12-18-f5-cost-accounting.md"


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def ref(p, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}
    if note:
        o["note"] = note
    return o


entities = [
    {"id": "ART:f5-cost-accounting-2026-12-18-prereg", "type": "EvidenceArtifact", "schema_version": "0.2.0",
     "label": "raw evidence: F5 net-engineering-value accounting pre-registration (frozen criteria; benefit vs cost, 2026-12-18)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(PREREG, "frozen before running; read-only; zero training/submission"),
                     ref(INPUTS, "frozen inputs: budget-ledger 360 rows, actions.sqlite3 12 actions/52 events, git surface 81/439 commits")],
     "data": {"path": PREREG, "sha256": sha(PREREG), "verification": "VERIFIED",
              "verification_note": "frozen before execution; read-only; zero training/submission",
              "note": "cross-task methodology accounting; no single TASK binding"}},
    {"id": "ART:f5-cost-accounting-2026-12-18-result", "type": "EvidenceArtifact", "schema_version": "0.2.0",
     "label": "raw evidence: F5 accounting result (verdict NOT_FALSIFIED_BY_THIS_ACCOUNTING; 4 core quantities NOT_DERIVABLE; 4 proxies reported)",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(JSONOUT), ref(RESULT), ref(RUN)],
     "data": {"path": JSONOUT, "sha256": sha(JSONOUT), "verification": "VERIFIED",
              "verification_note": "run_f5.py deterministic recomputation from f5-inputs.json",
              "note": "verdict NOT_FALSIFIED_BY_THIS_ACCOUNTING"}},
    {"id": "ART:K87-2026-12-18-f5-cost-accounting", "type": "EvidenceArtifact", "schema_version": "0.2.0",
     "label": "raw evidence: K87 F5 net-engineering-value accounting record",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(K87), ref(RESULT), ref(RUN)],
     "data": {"path": K87, "sha256": sha(K87), "verification": "VERIFIED"}},
    {"id": "CLM:f5:cost-accounting-2026-12-18", "type": "Claim", "schema_version": "0.2.0",
     "label": "F5 net engineering value: 4 core quantities NOT_DERIVABLE from the machine layer; proxies B1=5,027.0 min, B2=7 rejections/5 VOID (190 min reserved, 34.2 min wall), C1=67 files/26,450 LOC, C2=81/439=18.45% commits",
     "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN",
     "source_refs": [ref(JSONOUT), ref(INPUTS), ref(PREREG)],
     "data": {
        "statement": "F5 net-engineering-value accounting over frozen machine-layer inputs (budget-ledger 360 rows sha256 e3062f139360078f..., actions.sqlite3 12 actions/52 events db sha 1b14054c2f48758c..., 439 git commits, 67 governance files / 26,450 LOC): measurable benefit proxies are B1 total experiment minutes 5,027.0 (train 5,005.5 / eval 20.9 / probe 0.4 / bank 0.2) and B2 avoided invalid runs as counts only (7 REJECTED events over 5 unique decisions: budget_exhausted 4 / unsettled_previous 2 / already_consumed 1; 5 VOID actions: 190.0 reserved min vs 34.2 min observed wall); measurable cost proxies are C1 governance surface 67 files / 26,450 LOC and C2 governance commit share 81/439 = 18.45%. Four core quantities are NOT_DERIVABLE: B3 saved experiment minutes (no control arm/counterfactual), B4 repeated-error reduction (no with-vs-without-frame comparison), C3 per-decision overhead (no decision timing log), C4 maintenance minutes (no time records). Verdict: NOT_FALSIFIED_BY_THIS_ACCOUNTING - the F5 falsification signal 'overhead exceeds benefit' can be neither confirmed nor refuted from the machine layer; proxies are not combined into a net figure.",
        "scope": "F5 net scientific/engineering value over the machine layer only; frozen inputs 2026-12-18; zero training/submission; cross-task methodology claim, no single TASK binding",
        "evidence_level": "MEASURED",
        "limitations": "Four core quantities (B3, B4, C3, C4) are NOT_DERIVABLE; no control arm and no time accounting exist in the machine layer; the action store covers a single day (2026-12-14: 12 actions, 6 SETTLED / 5 VOID / 1 PENDING_SETTLEMENT) and cannot be extrapolated; proxies (commit share, LOC, reserved VOID minutes) are not minutes and are not combined into a net value; the cost ledger excludes agent reasoning, human and validation time (as disclosed in K84 section 6).",
        "frozen_missing_fields": ["Decision.data.overhead_minutes", "TrainingRun.data.wasted_minutes_counterfactual",
                                  "EvaluationRun.data.decision_latency_minutes", "Experiment.data.repeated_error_of"],
        "epistemic_status": "SUPPORTED",
        "origin": "SELF_GENERATED",
        "form": "DECLARATIVE",
        "acquisition": "EXPERIENCE",
        "verification": "MEASURED"}},
]

relations = [
    {"from": "ART:f5-cost-accounting-2026-12-18-result", "relation": "SUPPORTS", "to": "CLM:f5:cost-accounting-2026-12-18"},
    {"from": "CLM:f5:cost-accounting-2026-12-18", "relation": "DERIVES_FROM", "to": "ART:f5-cost-accounting-2026-12-18-prereg"},
]

NEW_IDS = {e["id"] for e in entities}


def main():
    src = KB / "knowledge.jsonl"
    rp = KB / "relations.jsonl"
    # pass 1: existing ids (streaming, projected)
    ids = set()
    for _, obj in factlayer.iter_entities(src):
        ids.add(obj.get("id"))
    missing = [e for e in entities if e["id"] not in ids]
    if missing:
        # append to the live file directly (small lines)
        with open(src, "ab") as fh:
            for e in missing:
                fh.write((json.dumps(e, ensure_ascii=False) + "\n").encode("utf-8"))
    print("knowledge.jsonl: appended", len(missing))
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
