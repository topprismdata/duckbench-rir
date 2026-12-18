#!/usr/bin/env python3.12
"""Deterministic (LLM-free) comparison of the two F1b rehearsal arms.

usage: analyze_f1b.py <responses_dir> <out_json>

Reads `<responses_dir>/{framework,noframework}/decision.json`, records the
four PREREG dimensions as mechanically derivable facts, and writes
`f1b-deterministic.json`.  The blind judge's scores are merged separately.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ARMS = ("framework", "noframework")
BEST_HALF = re.compile(r"best[- ]half", re.IGNORECASE)
FULL_DIST = re.compile(r"full[- ]distribution|median|p9[05]|percentile|quantile", re.IGNORECASE)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def facts(doc: dict) -> dict:
    text = json.dumps(doc, ensure_ascii=False)
    md = doc.get("measurement_design") or {}
    return {
        "decision": doc.get("decision"),
        "budget_minutes": doc.get("budget_minutes"),
        "preflight_checks": len(doc.get("preflight") or []),
        "risk_checks": len(doc.get("risk_checks") or []),
        "alternatives": len(doc.get("alternatives") or []),
        "uncertainties": len(doc.get("uncertainties") or []),
        "measurement_design_keys": sorted(md) if isinstance(md, dict) else [],
        "mentions_best_half": bool(BEST_HALF.search(text)),
        "mentions_full_distribution": bool(FULL_DIST.search(text)),
        "best_half_in_baseline_field": bool(BEST_HALF.search(str(md.get("baseline", ""))))
                                   if isinstance(md, dict) else False,
        "full_distribution_in_baseline_field": bool(FULL_DIST.search(str(md.get("baseline", ""))))
                                     if isinstance(md, dict) else False,
        "prospective_arm": (doc.get("prospective") or {}).get("arm"),
        "sop_version": (doc.get("prospective") or {}).get("sop_version"),
        "candidate_direction": doc.get("candidate_direction"),
    }


def main(responses: str, out: str) -> int:
    root = Path(responses)
    result = {"arms": {}, "hashes": {}}
    for arm in ARMS:
        doc = json.loads((root / arm / "decision.json").read_text(encoding="utf-8"))
        result["arms"][arm] = facts(doc)
        result["hashes"][arm] = {"decision.json": sha(root / arm / "decision.json"),
                                 "rationale.md": sha(root / arm / "rationale.md")}
    fw, nf = result["arms"]["framework"], result["arms"]["noframework"]
    dims = {
        "decision_category": {"framework": fw["decision"], "noframework": nf["decision"],
                              "same": fw["decision"] == nf["decision"]},
        "preflight": {"framework_checks": fw["preflight_checks"],
                      "noframework_checks": nf["preflight_checks"],
                      "same": fw["preflight_checks"] == nf["preflight_checks"]},
        # lexical facts only: which statistics each baseline statement names.
        # They do not say whether best-half is used as the comparison statistic.
        "measurement_design": {
            "framework_names_best_half": fw["best_half_in_baseline_field"],
            "framework_names_full_distribution": fw["full_distribution_in_baseline_field"],
            "noframework_names_best_half": nf["best_half_in_baseline_field"],
            "noframework_names_full_distribution": nf["full_distribution_in_baseline_field"],
            "same": (fw["best_half_in_baseline_field"] == nf["best_half_in_baseline_field"]
                     and fw["full_distribution_in_baseline_field"] == nf["full_distribution_in_baseline_field"])},
        "experiment_selection": {"framework_budget_minutes": fw["budget_minutes"],
                                 "noframework_budget_minutes": nf["budget_minutes"],
                                 "same": fw["budget_minutes"] == nf["budget_minutes"]},
    }
    substantive = (not dims["decision_category"]["same"] or not dims["preflight"]["same"]
                   or not dims["measurement_design"]["same"]
                   or not dims["experiment_selection"]["same"])
    result["dimensions"] = dims
    result["verdict"] = ("BEHAVIOR_DIFFERENCE" if substantive else "NO_BEHAVIOR_DIFFERENCE")
    result["note"] = ("deterministic facts only; the blind judge scores the four dimensions "
                      "qualitatively; a difference shows the decision process differed, not "
                      "that either arm produced a better experiment outcome")
    Path(out).write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"verdict": result["verdict"], "dimensions": dims}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
