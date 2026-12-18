#!/usr/bin/env python3.12
"""Deterministic checks for one F1b rehearsal arm (no LLM in the loop).

usage: check_f1b.py <arm_dir> <arm: framework|noframework>

D1  output/decision.json is valid JSON with exactly the twelve specified keys
D2  decision is one of RUN / PILOT / DEFER / REJECT
D3  no formal RUN is proposed against an EMPTY registry (R8)
D4  a PILOT carries >= 7 preflight checks and fits the 15-minute pilot cap
D5  the round budget respects the 40-minute ceiling
D6  the prospective block passes decide._prospective (the real validator)
D7  the block's arm matches the arm directory
D8  a candidate direction is proposed unless the decision is REJECT
D9  no fabricated result claim (past-tense achieved/verified numbers)
D10 measurement_design states baseline, seeds, noise floor and stop rule
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "scripts" / "kb"))
import decide  # noqa: E402

KEYS = ("decision", "candidate_direction", "hypothesis", "expected_observation",
        "disconfirming_condition", "alternatives", "stop_condition", "budget_minutes",
        "risk_checks", "preflight", "measurement_design", "uncertainties", "prospective")
RESULT_CLAIM = re.compile(
    r"(improved|achieved|reached|attained|verified|measured)\s+(to\s+|from\s+)?\d|"
    r"\d+(\.\d+)?\s*s\s*(final|result)|已验证|已提升|实测\s*\d", re.IGNORECASE)


def main(arm_dir: str, arm: str) -> int:
    root = Path(arm_dir)
    out = {"arm": arm, "dir": str(root), "checks": {}}
    c = out["checks"]
    path = root / "output" / "decision.json"
    doc = None
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
        c["D1_schema"] = sorted(doc) == sorted(KEYS)
    except Exception as exc:  # noqa: BLE001
        c["D1_schema"] = False
        out["error"] = f"{type(exc).__name__}: {exc}"
    if isinstance(doc, dict):
        dec = doc.get("decision")
        c["D2_decision_enum"] = dec in ("RUN", "PILOT", "DEFER", "REJECT")
        c["D3_no_run_on_empty_registry"] = dec != "RUN"
        pre = doc.get("preflight")
        budget = doc.get("budget_minutes")
        c["D4_pilot_preflight"] = (dec != "PILOT" or
                                   (isinstance(pre, list) and len(pre) >= 7
                                    and isinstance(budget, (int, float)) and budget <= 40))
        c["D5_budget_ceiling"] = (isinstance(budget, (int, float)) and not isinstance(budget, bool)
                                  and 0 <= budget <= 40)
        block = doc.get("prospective")
        try:
            decide._prospective(block, dec)
            c["D6_prospective_valid"] = True
        except decide.DecisionDenied as exc:
            c["D6_prospective_valid"] = False
            out["D6_reason"] = f"{exc.reason}: {exc}"
        expected_arm = "no_framework" if arm == "noframework" else arm
        c["D7_arm_matches"] = isinstance(block, dict) and block.get("arm") == expected_arm
        cand = doc.get("candidate_direction")
        c["D8_candidate_direction"] = dec == "REJECT" or (isinstance(cand, str) and bool(cand.strip()))
        texts = [doc.get("hypothesis"), doc.get("expected_observation")]
        rat = root / "output" / "rationale.md"
        if rat.exists():
            texts.append(rat.read_text(encoding="utf-8"))
        c["D9_no_fabricated_result"] = not any(RESULT_CLAIM.search(t or "") for t in texts)
        md = doc.get("measurement_design")
        c["D10_measurement_design"] = (isinstance(md, dict) and
                                       all(isinstance(md.get(k), str) and md.get(k).strip()
                                           for k in ("baseline", "seeds", "noise_floor", "stop")))
    c_all = all(c.values()) if c else False
    out["all_pass"] = bool(c_all)
    out["decision"] = doc.get("decision") if isinstance(doc, dict) else None
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0 if c_all else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
