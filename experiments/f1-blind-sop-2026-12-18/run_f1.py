#!/usr/bin/env python3
"""F1a historical-explainability audit over the 5 most recent graph Decisions (read-only).

Writes f1a-audit.json: provenance fields, evidence resolution, hindsight contamination check,
required-field completeness. Deterministic, no model calls.
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
from factlayer import iter_entities  # noqa: E402

HERE = Path(__file__).resolve().parent
REQUIRED = ["hypothesis", "expected_observation", "disconfirming_condition",
            "stop_condition", "alternatives", "budget", "control"]

def main():
    decs = json.loads((HERE / "decisions.json").read_text())
    # index recorded_at for every entity id in kb/data (streaming)
    rec = {}
    for p in sorted((ROOT / "kb" / "data").glob("*.jsonl")):
        for _, e in iter_entities(p):
            if isinstance(e, dict) and e.get("id"):
                rec.setdefault(e["id"], e.get("recorded_at"))
    rows = []
    for d in decs:
        did = d["id"]
        decided_at = d.get("decided_at") or ""
        ev = d.get("evidence_refs") or []
        resolved = []
        for eid in ev:
            r = rec.get(eid)
            resolved.append({"id": eid, "resolved": r is not None, "recorded_at": r,
                             "before_decision": bool(r and decided_at and r <= decided_at)})
        fields_present = {k: bool(d.get(k)) for k in REQUIRED}
        rows.append({
            "decision_id": did,
            "task_id": d.get("task_id"),
            "decided_at": decided_at,
            "record_status": "RECORDED_AT_DECISION_TIME" if d.get("created_by") == "scripts/kb/decide.py" else "UNKNOWN",
            "created_by": d.get("created_by"),
            "has_fingerprint": bool(d.get("fingerprint_value")),
            "has_snapshot_id": bool(d.get("snapshot_id")),
            "has_provenance": bool(d.get("provenance_block")),
            "evidence": resolved,
            "evidence_all_resolved": all(x["resolved"] for x in resolved) if resolved else False,
            "hindsight_contamination": [x["id"] for x in resolved if x["resolved"] and not x["before_decision"]],
            "required_fields_present": fields_present,
            "required_fields_complete": all(fields_present.values()),
        })
    out = {"audit": "F1a historical-explainability audit", "n": len(rows),
           "decisions": rows,
           "summary": {
               "all_recorded_at_decision_time": all(r["record_status"] == "RECORDED_AT_DECISION_TIME" for r in rows),
               "all_have_fingerprint": all(r["has_fingerprint"] for r in rows),
               "all_have_snapshot": all(r["has_snapshot_id"] for r in rows),
               "all_have_provenance": all(r["has_provenance"] for r in rows),
               "all_evidence_resolved": all(r["evidence_all_resolved"] for r in rows),
               "any_hindsight_contamination": any(r["hindsight_contamination"] for r in rows),
               "all_required_fields_complete": all(r["required_fields_complete"] for r in rows),
               "missing_required": {r["decision_id"]: [k for k, v in r["required_fields_present"].items() if not v]
                                    for r in rows if not r["required_fields_complete"]},
           }}
    (HERE / "f1a-audit.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps(out["summary"], ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
