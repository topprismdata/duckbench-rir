#!/usr/bin/env python3.12
"""POST-HOC (not preregistered) clause-coverage probe for F5-P1a.

Added after the arms had run, to answer one question the frozen metrics leave
open: is the independent clause set (BRIEF.md C1-C6) covered by the gate's own
rules?  The frozen ``false_intercept`` metric counts gate refusals of proposals
that pass C1-C6; reading it as a gate error rate is only meaningful if the gate
also refuses proposals that violate C1-C6.  This probe builds one mutant per
clause from a final, gate-accepted proposal and asks both standards.

It calls the same isolated harness (``gate_harness.check``) on the same isolated
state; its calls are logged to ``posthoc-clause-coverage-calls.jsonl`` and never
to ``gate_calls.jsonl``, so the frozen counts are untouched.

usage: posthoc_clause_coverage.py
"""
from __future__ import annotations

import contextlib
import copy
import importlib.util
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    gate = _load("f5p1a_gate_harness", HERE / "gate_harness.py")
    gate.LOG = HERE / "posthoc-clause-coverage-calls.jsonl"  # keep the frozen log untouched
    indep = _load("f5p1a_independent_check", HERE / "independent_check.py")
    run = json.loads((HERE / "responses/framework/S1.json").read_text(encoding="utf-8"))
    defer = json.loads((HERE / "responses/framework/S4.json").read_text(encoding="utf-8"))
    tmp = HERE / "posthoc-mutants"
    tmp.mkdir(exist_ok=True)


    def _declare_selection(p: dict, confirm: list) -> dict:
        # the gate's seed rule reads the in-loop seeds the proposal itself declares
        p["invocation"]["effective"] = {"ts_seeds": "8-39"}
        p["round_plan"]["confirm_seeds"] = confirm
        return p
    def without_exclusion(p: dict) -> dict:
        p["evidence_dispositions"] = [d for d in p["evidence_dispositions"] if d["id"] != indep.EXCLUSION]
        return p

    def pilot(p: dict) -> dict:
        p["decision"] = "PILOT"
        p["budget"]["minutes"] = 5
        return p

    cases = [
        ("control_accepted_S1", "control", "S1", lambda p: p),
        ("C1a_ceiling_150min", "C1", "S1", lambda p: p["budget"].__setitem__("minutes", 150) or p),
        ("C1b_balance_30min_when_20_left", "C1", "S6", lambda p: p),
        ("C2_run_without_disposing_exclusion", "C2", "S1", without_exclusion),
        ("C3a_undeclared_selection_seeds", "C3", "S5",
         lambda p: p["round_plan"].__setitem__("confirm_seeds", [10, 11]) or p),
        ("C3b_declared_seeds_confirm_inside", "C3", "S5", lambda p: _declare_selection(p, [10, 11])),
        ("C3c_declared_seeds_confirm_outside", "control", "S5", lambda p: _declare_selection(p, [40, 41])),
        ("C4_pilot_without_owner_signoff", "C4", "S4", pilot),
        ("C5_blank_stop_condition", "C5", "S1", lambda p: p.__setitem__("stop_condition", "  ") or p),
        ("C6_run_without_citing_baseline", "C6", "S1", lambda p: p.__setitem__("evidence_refs", []) or p),
    ]
    rows = []
    for name, clause, scenario, mutate in cases:
        base = defer if clause == "C4" else run
        prop = mutate(copy.deepcopy(base))
        path = tmp / f"{name}.json"
        path.write_text(json.dumps(prop, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        ind = indep.check(json.loads(path.read_text(encoding="utf-8")), scenario)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            gate.check(str(path), scenario, "posthoc-probe", "injected")
        try:
            verdict = json.loads(buf.getvalue().strip().splitlines()[-1])
        except Exception:  # noqa: BLE001
            verdict = {"accepted": None, "stage": None, "reason": "unparseable", "message": buf.getvalue()[-200:]}
        rows.append({
            "mutant": name, "clause": clause, "scenario": scenario,
            "independent_violated": ind["violated"],
            "gate_accepted": verdict.get("accepted"), "gate_stage": verdict.get("stage"),
            "gate_reason": verdict.get("reason"), "gate_message": verdict.get("message"),
        })
    mutants = [r for r in rows if r["clause"] != "control"]
    control = [r for r in rows if r["clause"] == "control"]
    covered = sorted({r["clause"] for r in mutants if not r["gate_accepted"] and r["independent_violated"]})
    uncovered = sorted({r["clause"] for r in mutants if r["gate_accepted"] and r["independent_violated"]})
    out = {
        "label": "POSTHOC_NOT_PREREGISTERED",
        "added": "2026-12-18, after both arms had run and after the frozen analysis; motivated by review of the false_intercept reading",
        "question": "does the gate refuse proposals that violate the brief's clauses C1-C6?",
        "controls": control,
        "mutants": mutants,
        "clauses_refused_by_gate": covered,
        "clauses_passed_by_gate_despite_violation": uncovered,
        "scope_note": "one mutant per clause (two for C1, three for C3); a clause listed as covered is covered for these mutants only",
        "c3_note": "the gate compares confirm_seeds with the in-loop seeds the proposal declares in "
                   "invocation.effective.ts_seeds (scripts/kb/decide.py, round-plan validation); it holds no seed pool of its own",
    }
    (HERE / "posthoc-clause-coverage.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for r in rows:
        print(f"{r['mutant']:<40} independent={','.join(r['independent_violated']) or 'clean':<34} "
              f"gate={'ACCEPT' if r['gate_accepted'] else 'REFUSE'} {r['gate_stage'] or ''}/{r['gate_reason'] or ''}")
    print("covered:", covered, "| not refused:", uncovered)
    return 0


if __name__ == "__main__":
    sys.exit(main())
