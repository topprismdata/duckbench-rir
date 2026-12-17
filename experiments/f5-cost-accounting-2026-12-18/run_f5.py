#!/usr/bin/env python3
"""F5 net-engineering-value accounting (read-only).
Recomputes the measurable benefit/cost quantities from frozen inputs (f5-inputs.json)
and marks non-derivable quantities explicitly. Zero training/submission.
"""
import json
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent

def _ts(s): return datetime.fromisoformat(s)

def main():
    inp = json.loads((HERE / "f5-inputs.json").read_text())
    led = inp["ledger"]; act = inp["actions"]; gov = inp["governance_surface"]
    states = act["states"]; events = act["events"]
    rows = act["rows"]
    rejected = events.get("REJECTED", 0)
    # unique decisions that were rejected (events carry decision_id)
    rej = json.loads((HERE / "f5-inputs.json").read_text()).get("rejected_events", [])
    rej_decisions = sorted({r.get("decision_id") for r in rej if r.get("decision_id")})
    reasons = {}
    for r in rej:
        reason = r.get("reason", "")
        kind = "budget_exhausted" if "minutes used" in reason else ("unsettled_previous" if "unsettled" in reason else "already_consumed" if "already consumed" in reason else "other")
        reasons[kind] = reasons.get(kind, 0) + 1
    void = states.get("VOID", {"n": 0, "budget_minutes": 0.0})
    settled = states.get("SETTLED", {"n": 0, "budget_minutes": 0.0})
    pending = states.get("PENDING_SETTLEMENT", {"n": 0, "budget_minutes": 0.0})
    void_rows = [r for r in rows if r["state"] == "VOID"]
    void_wall = sum((_ts(r["updated_at"]) - _ts(r["created_at"])).total_seconds() / 60.0 for r in void_rows)
    action_dates = sorted({r["created_at"][:10] for r in rows})
    benefit = {
        "B1_total_experiment_minutes": {"value": led["total_minutes"], "derivable": True,
                                         "source": "duck-rl/budget-ledger.jsonl", "n": led["n"],
                                         "by_kind_minutes": led["by_kind_minutes"],
                                         "date_range": [led["date_min"], led["date_max"]]},
        "B2_avoided_invalid_runs": {"rejected_events": rejected,
                                    "rejected_unique_decisions": len(rej_decisions),
                                    "rejection_reason_counts": reasons,
                                    "void_actions": void["n"],
                                    "void_reserved_budget_minutes": void["budget_minutes"],
                                    "void_observed_wall_minutes": round(void_wall, 1),
                                    "derivable": "COUNT_ONLY",
                                    "note": "avoided minutes require a counterfactual; NOT_DERIVABLE"},
        "B3_saved_experiment_minutes": {"value": None, "derivable": False,
                                         "reason": "no control arm / no counterfactual run"},
        "B4_repeated_error_reduction": {"value": None, "derivable": False,
                                         "reason": "no with-vs-without-frame historical error comparison"},
    }
    cost = {
        "C1_governance_surface": {"files": gov["files"], "loc": gov["loc"], "derivable": True,
                                   "scope": "scripts/kb/*.py + scripts/rl/*.py + sop-package/rules/*.yaml"},
        "C2_governance_commit_share": {"gov_commits": gov["gov_commits"], "total_commits": gov["total_commits"],
                                        "share": gov["gov_commit_share"], "derivable": True,
                                        "note": "proxy only, not minutes"},
        "C3_per_decision_overhead": {"value": None, "derivable": False,
                                      "reason": "no decision-timing log; model/token time not booked"},
        "C4_maintenance_minutes": {"value": None, "derivable": False,
                                    "reason": "no time records; git commits are a proxy, not minutes"},
    }
    core_missing = [k for k, v in {**benefit, **cost}.items() if v.get("derivable") is False]
    verdict = "NOT_FALSIFIED_BY_THIS_ACCOUNTING"
    out = {
        "date": "2026-12-18",
        "accounting": "F5 net engineering value (benefit vs overhead)",
        "benefit": benefit,
        "cost": cost,
        "core_nonderivable": core_missing,
        "verdict": verdict,
        "verdict_reason": "core benefit quantities (saved minutes, repeated-error reduction) and cost quantities (per-decision overhead, maintenance minutes) are NOT_DERIVABLE from the machine layer; cannot rule the F5 falsification signal in or out",
        "frozen_missing_fields": [
            "Decision.data.overhead_minutes",
            "TrainingRun.data.wasted_minutes_counterfactual",
            "EvaluationRun.data.decision_latency_minutes",
            "Experiment.data.repeated_error_of",
        ],
        "action_store": {"settled": settled, "void": void, "pending": pending,
                          "events": events, "db_sha256": act["db_sha256"],
                          "action_dates": action_dates},
    }
    (HERE / "f5-results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps({"verdict": verdict, "core_nonderivable": core_missing,
                      "B2": benefit["B2_avoided_invalid_runs"]}, ensure_ascii=False))

if __name__ == "__main__":
    main()
