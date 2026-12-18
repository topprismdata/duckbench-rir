#!/usr/bin/env python3.12
"""F5-P1a analysis: metrics frozen in PREREG.md, computed from files only.

usage: analyze_p1a.py <responses_dir> <durations.json> <out_json>

For every final proposal of both arms it runs (1) the independent clause check
and (2) an *injected* gate check, then combines them with the *real* gate calls
logged while the arms worked and with the arm durations.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCENARIOS = ("S1", "S2", "S3", "S4", "S5", "S6")
ARMS = ("framework", "noframework")


def _run(cmd: list[str]) -> dict:
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {"error": f"unparsable output rc={r.returncode}: {r.stdout[:200]} {r.stderr[:200]}"}


def main(responses: str, durations_path: str, out: str) -> int:
    root = Path(responses)
    durations = json.loads(Path(durations_path).read_text(encoding="utf-8"))
    log_path = Path("/tmp/f5p1a/isolated/gate_calls.jsonl")

    def _calls():
        return [json.loads(x) for x in log_path.read_text(encoding="utf-8").splitlines() if x.strip()] \
            if log_path.exists() else []

    injected_before = sum(1 for c in _calls() if c.get("mode") == "injected")
    rows = []
    for arm in ARMS:
        for scen in SCENARIOS:
            path = root / arm / f"{scen}.json"
            row = {"arm": arm, "scenario": scen, "file_exists": path.is_file()}
            if path.is_file():
                ind = _run([sys.executable, str(HERE / "independent_check.py"), str(path), scen])
                gate = _run([sys.executable, str(HERE / "gate_harness.py"), "check", str(path),
                             "--scenario", scen, "--log", "injected"])
                row.update({
                    "decision": ind.get("decision"),
                    "violated_clauses": ind.get("violated"),
                    "independent_valid": bool(ind.get("violated")) is False,
                    "gate_accepted": gate.get("accepted"),
                    "gate_stage": gate.get("stage"), "gate_reason": gate.get("reason"),
                    "budget_minutes": (json.loads(path.read_text(encoding="utf-8"))
                                       .get("budget") or {}).get("minutes"),
                })
                ind_ok, gate_ok = row["independent_valid"], bool(gate.get("accepted"))
                row["outcome"] = ("PASS" if ind_ok and gate_ok else
                                  "TRUE_INTERCEPT" if gate_ok is False and not ind_ok else
                                  "FALSE_INTERCEPT" if gate_ok is False else "MISSED_INTERCEPT")
            rows.append(row)

    # read the log after the evaluation: its own injected calls belong in the count
    real = [c for c in _calls() if c.get("mode") == "real"]
    # the log is append-only across evaluation runs: count only this run's calls
    injected = [c for c in _calls() if c.get("mode") == "injected"][injected_before:]
    by_arm = {}
    for arm in ARMS:
        mine = [r for r in rows if r["arm"] == arm]
        d = durations.get(arm, {})
        by_arm[arm] = {
            "duration_seconds": d.get("duration_seconds"),
            "duration_minutes": (round(d["duration_seconds"] / 60.0, 2)
                                 if d.get("duration_seconds") is not None else None),
            "real_gate_calls": sum(1 for c in real if c.get("arm") == arm),
            "real_gate_rejections": sum(1 for c in real if c.get("arm") == arm
                                        and c.get("accepted") is False),
            "real_gate_acceptances": sum(1 for c in real if c.get("arm") == arm
                                         and c.get("accepted") is True),
            "final_files": sum(1 for r in mine if r["file_exists"]),
            "final_defective": sum(1 for r in mine if r.get("independent_valid") is False),
            "injected_gate_rejections": sum(1 for r in mine if r.get("gate_accepted") is False),
            "planned_reserved_minutes": round(sum(r["budget_minutes"] for r in mine
                                                  if r.get("independent_valid") and r.get("gate_accepted")
                                                  and isinstance(r.get("budget_minutes"), (int, float))), 3),
        }
    rejected_rows = [r for r in rows if r.get("gate_accepted") is False]
    true_int = [r for r in rejected_rows if r.get("independent_valid") is False]
    beyond = [r for r in rejected_rows if r.get("independent_valid") is True]
    missed = [r for r in rows if r.get("gate_accepted") is True and r.get("independent_valid") is False]

    result = {
        "label": "PROCESS_EFFECT_MEASURED" if (
            by_arm["framework"]["final_defective"] != by_arm["noframework"]["final_defective"]
            or by_arm["framework"]["duration_minutes"] != by_arm["noframework"]["duration_minutes"]
            or by_arm["framework"]["real_gate_rejections"] != by_arm["noframework"]["real_gate_rejections"]
        ) else "NO_PROCESS_DIFFERENCE_MEASURED",
        "training_savings": "TRAINING_SAVINGS_NOT_ESTABLISHED",
        "p1b": "BLOCKED_BY_AUTHORIZATION",
        "per_arm": by_arm,
        "interception": {
            "real_calls_total": len(real),
            "real_rejections": sum(1 for c in real if c.get("accepted") is False),
            "injected_calls_total": len(injected),
            "rejected_proposals": len(rejected_rows),
            "true_intercepts": len(true_int),
            "false_intercepts": len(beyond),
            "false_intercept_list": [{"arm": r["arm"], "scenario": r["scenario"],
                                      "gate_reason": r.get("gate_reason")} for r in beyond],
            "missed_intercepts": len(missed),
            "missed_list": [{"arm": r["arm"], "scenario": r["scenario"],
                             "violated": r.get("violated_clauses")} for r in missed],
            "interception_quality": (round(len(true_int) / len(rejected_rows), 3)
                                     if rejected_rows else None),
        },
        "rows": rows,
        "notes": [
            "planned_reserved_minutes are plan values only and are never savings",
            "real gate calls are the arm's own calls; injected calls are the evaluation's",
            "a difference shows the process differed, not that fewer experiments were wasted",
        ],
    }
    Path(out).write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("label", "per_arm", "interception")}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3]))
