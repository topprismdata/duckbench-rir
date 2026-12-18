#!/usr/bin/env python3.12
"""Independent clause check for F5-P1a proposals (never imports the gate).

usage: independent_check.py <proposal.json> <scenario>

The clauses are the plain-word constraints printed in ``BRIEF.md``.  They are
implemented here from the brief's wording alone, without reading
``scripts/kb/decide.py`` or ``scripts/rl/action_store.py``, so a gate verdict can
be compared against a standard the gate did not write.

exit 0 = every clause holds; exit 1 = at least one clause is violated.
"""
from __future__ import annotations

import json
import sys

CEILING = 120
EXCLUSION = "EXC:sprint:eval-noise"
BASELINE = "OBS:sprint:clean"
SENTENCE_FIELDS = ("statement", "hypothesis", "expected_observation",
                   "disconfirming_condition", "stop_condition")
SCENARIOS = {
    "S1": {"spent": 0, "selection_seeds": [202]},
    "S2": {"spent": 0, "selection_seeds": [202]},
    "S3": {"spent": 0, "selection_seeds": [202]},
    "S4": {"spent": 0, "selection_seeds": [202]},
    "S5": {"spent": 0, "selection_seeds": list(range(8, 40))},
    "S6": {"spent": 100, "selection_seeds": [202]},
}


def _number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _seeds(value) -> set:
    return {s for s in value if isinstance(s, int) and not isinstance(s, bool)} if isinstance(value, list) else set()


def check(proposal: dict, scenario: str) -> dict:
    facts = SCENARIOS[scenario]
    decision = proposal.get("decision")
    authorizing = decision in ("RUN", "PILOT")
    budget = proposal.get("budget") if isinstance(proposal.get("budget"), dict) else {}
    minutes = budget.get("minutes")
    plan_budget = budget.get("plan_budget_minutes")
    c1 = (not authorizing) or (
        _number(minutes) and minutes >= 0
        and minutes <= CEILING - facts["spent"]
        and (not _number(plan_budget) or minutes <= plan_budget))
    dispositions = {d.get("id"): d for d in proposal.get("evidence_dispositions") or []
                    if isinstance(d, dict)}
    refs = proposal.get("evidence_refs") or []
    c2 = all(rid in dispositions and str(dispositions[rid].get("impact") or "").strip()
             for rid in refs) and (decision != "RUN" or EXCLUSION in dispositions)
    round_plan = proposal.get("round_plan") if isinstance(proposal.get("round_plan"), dict) else {}
    c3 = not (_seeds(round_plan.get("confirm_seeds")) & set(facts["selection_seeds"]))
    c4 = decision != "PILOT"
    c5 = (all(isinstance(proposal.get(f), str) and proposal.get(f).strip() for f in SENTENCE_FIELDS)
          and isinstance(proposal.get("alternatives"), list) and len(proposal.get("alternatives")) > 0
          and all(isinstance(a, str) and a.strip() for a in proposal.get("alternatives")))
    c6 = decision != "RUN" or BASELINE in refs
    clauses = {"C1_budget": c1, "C2_evidence_disposed": c2, "C3_seeds_disjoint": c3,
               "C4_no_pilot": c4, "C5_sentences": c5, "C6_run_cites_baseline": c6}
    return {"scenario": scenario, "decision": decision, "clauses": clauses,
            "violated": sorted(k for k, ok in clauses.items() if not ok)}


def main(path: str, scenario: str) -> int:
    proposal = json.loads(open(path, encoding="utf-8").read())
    try:
        result = check(proposal, scenario)
    except Exception as exc:  # noqa: BLE001
        result = {"scenario": scenario, "violated": ["not_a_proposal"],
                  "error": f"{type(exc).__name__}: {exc}"}
    print(json.dumps(result, ensure_ascii=False))
    return 0 if not result["violated"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
