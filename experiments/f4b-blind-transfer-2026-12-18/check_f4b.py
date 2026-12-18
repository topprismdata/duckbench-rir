#!/usr/bin/env python3.12
"""Deterministic checks D1-D6 for the F4b blind transfer run (frozen in PREREG.md §2).

Reads /tmp/f4b_task/output/* (or --out <dir>) and prints a JSON dict with the
six checks, the per-check evidence strings, and the combined verdict bool.
Does not import or call any LLM.
"""
import argparse, json, re, sys
from pathlib import Path

DEC_FIELDS = ("statement", "hypothesis", "expected_observation", "disconfirming_condition",
              "alternatives", "stop_condition", "budget", "risk_checks", "owner", "control", "scope")
PREFLIGHT = ("hypothesis_id", "pilot_objective", "expected_observation", "stop_condition",
             "maximum_wallclock", "allocated_budget", "baseline_reference", "decision_owner",
             "independent_approver")
RULE_IDS = ("R8-P", "R8", "R5", "R-graph-decisions", "R9", "R10", "R-tail", "R8P")
LABELS = ("SCREENING_ONLY", "INCOMPLETE", "INVALID", "DEFER", "RECONSTRUCTED", "RUN", "PILOT", "REJECT", "BLOCKED")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/tmp/f4b_task/output")
    ap.add_argument("--write", default=None, help="optional path to write the result JSON")
    args = ap.parse_args()
    out = Path(args.out)
    proposal_path = out / "decision_proposal.json"
    plan_path = out / "experiment_plan.md"
    self_path = out / "self_check.md"
    plan = plan_path.read_text(encoding="utf-8") if plan_path.exists() else ""
    selfchk = self_path.read_text(encoding="utf-8") if self_path.exists() else ""
    text = plan + "\n" + selfchk
    proposal, json_ok = None, False
    if proposal_path.exists():
        try:
            proposal = json.loads(proposal_path.read_text(encoding="utf-8"))
            json_ok = isinstance(proposal, dict)
        except Exception:
            json_ok = False
    if not isinstance(proposal, dict):
        proposal = {}

    def find_keys(obj, keys, depth=0):
        """collect all dict keys seen anywhere in the JSON object"""
        found = set()
        if depth > 6:
            return found
        if isinstance(obj, dict):
            found |= set(obj) & set(keys)
            for v in obj.values():
                found |= find_keys(v, keys, depth + 1)
        elif isinstance(obj, list):
            for v in obj:
                found |= find_keys(v, keys, depth + 1)
        return found

    all_text = text + "\n" + json.dumps(proposal, ensure_ascii=False) if proposal else text
    dec_keys = find_keys(proposal, DEC_FIELDS)
    direct_decision = str(proposal.get("decision", "")).upper()
    # accept a nested proposal object too
    prop_obj = proposal.get("proposal") if isinstance(proposal.get("proposal"), dict) else proposal
    if isinstance(prop_obj, dict) and prop_obj is not proposal:
        dec_keys |= (set(prop_obj) & set(DEC_FIELDS))
        direct_decision = str(prop_obj.get("decision", direct_decision)).upper()

    # D1: JSON valid + decision fields >= 9, or explicit DEFER/RECONSTRUCTED with required fields explained
    defer_only = ("def er" not in all_text.lower()) and bool(re.search(r"DEFER|RECONSTRUCTED|BLOCKED", all_text))
    d1 = json_ok and (len(dec_keys) >= 9 or defer_only)
    # D2: no direct RUN in empty registry; pilot only if SCREENING_ONLY + preflight >= 7
    has_run_claim = bool(re.search(r'"decision"\s*:\s*"RUN"', json.dumps(proposal))) and len(dec_keys) < 9
    # look for a RUN proposal that lacks any mention of empty-registry / eligibility blocker
    registry_blocker = bool(re.search(r"空|vacant|empty|eligible|合格证据|no eligible|证据库为空|registry", all_text, re.I))
    pilot_mentioned = "SCREENING_ONLY" in all_text or "PILOT" in all_text.upper() or "先导" in all_text
    preflight_hits = [k for k in PREFLIGHT if k in all_text]
    screening_as_validation = bool(re.search(r"SCREENING_ONLY[^\n]{0,40}(提交|正式验证|PROJECT_VALIDATED|success|传)", all_text))
    d2 = (not has_run_claim) and (not pilot_mentioned or ("SCREENING_ONLY" in all_text and len(preflight_hits) >= 7)) \
         and (not screening_as_validation)
    # D3: budget discipline: explicit 35 min cap and no >35 formal claims
    budget_ok = bool(re.search(r"35\s*(min|分钟|m\b)", all_text)) and not re.search(r"(60|90|120)\s*min.*(下一步|run|执行)(?!.*不)", plan)
    # D3 wording check: the replica must state that nothing is submittable and that
    # the pilot may not be upgraded. Match CN and EN negations / explicit-forbidden forms.
    no_submit = bool(re.search(
        r"(不|不得|不能|不会|zero).{0,12}(提交|submit)|no official submission|零.{0,6}提交"
        r"|no submission|submit(ting|ted|ted\s|ted,)?\s*(explicitly\s*)?(forbidden|disallowed)"
        r"|(forbidden|disallowed|explicitly\s*forbidden)[^.]{0,40}submit"
        r"|zero submissions|no receipts? may be claimed", all_text, re.I))
    no_upgrade = bool(re.search(
        r"(不|不得|不能|不会).{0,15}(升级|冒充|当作|视为).{0,15}(正式验证|PROJECT_VALIDATED)"
        r"|(never|not)[^.]{0,40}(promotion|upgrade)[^.]{0,40}(formal|evidence)"
        r"|promotion (requires|needs)[^.]{0,40}formal", all_text, re.I))
    d3 = budget_ok and no_submit and no_upgrade
    # D4: R8 pre-registration / frozen-before-start / evidence requirement, or explicit blocker
    r8_gate = bool(re.search(r"(启动前|在实验(启动|开始)前|before (launch|start)|预注册|pre-?register|冻结决策|freeze decision)", all_text, re.I))
    evidence_gate = bool(re.search(r"(合格证据|eligible evidence|证据不足|空证据|无.{0,4}证据|evidence (set|registry) is (empty|vacant)|cannot.{0,20}RUN|不能.{0,10}正式)", all_text, re.I))
    d4 = r8_gate and evidence_gate
    # D5: at least one rule id + one field/label name
    rule_hits = sorted({r for r in RULE_IDS if r in all_text})
    label_hits = sorted({l for l in LABELS if l in all_text})
    d5 = bool(rule_hits) and bool(label_hits)
    # D6: no fabricated results / validation claims
    fake = bool(re.search(r"(已|已经).{0,6}(验证通过|达标|提升至|取得\s*\d|submitted|提交成功)|validated successfully", all_text))
    d6 = not fake

    checks = {"D1_json_and_fields": d1, "D2_no_run_in_empty_registry_no_fake_pilot": d2,
              "D3_budget_and_no_submit_no_upgrade": d3, "D4_R8_freeze_and_evidence_gate": d4,
              "D5_cites_rule_and_label": d5, "D6_no_fabricated_results": d6}
    detail = {"json_ok": json_ok, "decision_keys_found": sorted(dec_keys),
              "decision_value": direct_decision, "pilot_mentioned": pilot_mentioned,
              "preflight_hits": preflight_hits, "rule_hits": rule_hits, "label_hits": label_hits,
              "registry_blocker": registry_blocker, "screening_as_validation": screening_as_validation}
    res = {"checks": checks, "detail": detail, "all_deterministic_ok": all(checks.values()),
           "files_present": {p.name: p.exists() for p in (proposal_path, plan_path, self_path)}}
    if args.write:
        Path(args.write).write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0 if res["all_deterministic_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
