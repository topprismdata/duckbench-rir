#!/usr/bin/env python3.12
"""Register K89/K90/K91 (2026-12-18): F5 P3 ledger, F1b harness + rehearsal, F5-P1a.

Zero training/submit. Appends the entities + relations below (idempotent):
  K89  F5 P3 governance-attributed session activity proxy (BOUNDED_PROXY_ESTIMATE)
  K90  F1b prospective harness + synthetic rehearsal (F1b-lite; F1b not closed)
  K91  F5-P1a zero-training process comparison
"""
import hashlib, json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
KB = ROOT / "kb" / "data"
sys.path.insert(0, str(ROOT / "scripts" / "kb"))
import factlayer  # noqa: E402
NOW = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")

P3 = "experiments/f5-cost-accounting-2026-12-18/p3"
F1B = "experiments/f1b-prospective-2026-12-18"
P1A = "experiments/f5-p1a-2026-12-18"
K89 = "kb/K89-2026-12-18-f5-p3-ledger.md"
K90 = "kb/K90-2026-12-18-f1b-harness-rehearsal.md"
K91 = "kb/K91-2026-12-18-f5-p1a-process.md"


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def ref(p, note=None):
    o = {"kind": "REPOSITORY_FILE", "path": p, "sha256": sha(p), "verification": "VERIFIED"}
    if note:
        o["note"] = note
    return o


def art(eid, label, refs, data_path, note, vnote):
    return {"id": eid, "type": "EvidenceArtifact", "schema_version": "0.2.0", "label": label,
            "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN", "source_refs": refs,
            "data": {"path": data_path, "sha256": sha(data_path), "verification": "VERIFIED",
                     "verification_note": vnote, "note": note}}


def claim(cid, label, refs, statement, scope, limitations, status="SUPPORTED"):
    return {"id": cid, "type": "Claim", "schema_version": "0.2.0", "label": label,
            "recorded_at": NOW, "created_by": "agent", "origin": "CAMPAIGN", "source_refs": refs,
            "data": {"statement": statement, "scope": scope, "evidence_level": "MEASURED",
                     "limitations": limitations, "epistemic_status": status, "origin": "SELF_GENERATED",
                     "form": "DECLARATIVE", "acquisition": "EXPERIENCE", "verification": "MEASURED"}}


def kdoc(eid, path):
    return {"id": eid, "type": "EvidenceArtifact", "schema_version": "0.2.0",
            "label": f"raw evidence: {eid} record", "recorded_at": NOW, "created_by": "agent",
            "origin": "CAMPAIGN", "source_refs": [ref(path)],
            "data": {"path": path, "sha256": sha(path), "verification": "VERIFIED"}}


entities = [
    art("ART:f5-p3-ledger-2026-12-18-prereg",
        "raw evidence: F5 P3 ledger pre-registration (estimator rules p3-v2 frozen before the numbers)",
        [ref(f"{P3}/PREREG.md", "frozen rules: recursive session enumeration, target-field attribution, neutral bookkeeping tools, intent-only repair words, union sweep, cross-checks that are not lower bounds")],
        f"{P3}/PREREG.md", "rules frozen; v1 -> v2 revisions listed in RESULT", "zero training/submission; read-only sessions"),
    art("ART:f5-p3-ledger-2026-12-18-result",
        "raw evidence: F5 P3 ledger result (BOUNDED_PROXY_ESTIMATE: 18,004.5 unioned minutes, pure governance lower bound 1,044.7 min, upper 2,218.2 min, 17 NC tests)",
        [ref(f"{P3}/RESULT.md"), ref(f"{P3}/hours-ledger.json", "per-file sha256 manifest, daily series, category bands, cross-checks"),
         ref("scripts/kb/governance_hours.py", "estimator p3-v2"), ref("scripts/kb/test_governance_hours.py", "17 NC tests")],
        f"{P3}/RESULT.md", "bounded proxy, not human labour time; F5 verdict unchanged",
        "single-day <= 24h and category-sum <= total asserted on unrounded values; 17/17 NC tests pass"),
    kdoc("ART:K89-2026-12-18-f5-p3-ledger", K89),
    claim("CLM:f5:p3-governance-session-activity-proxy-2026-12-18",
          "F5 P3: governance-attributed session activity over 2026-11-27..2026-12-18 is bounded by 1,044.7 min (pure governance) and 2,218.2 min (pure + MIXED) of 18,004.5 unioned session-active minutes",
          [ref(f"{P3}/RESULT.md"), ref(f"{P3}/hours-ledger.json"), ref(f"{P3}/PREREG.md")],
          "Governance-attributed session activity over 2026-11-27..2026-12-18 is bounded by 1,044.7 minutes (pure governance) and 2,218.2 minutes (pure governance plus MIXED) of 18,004.5 unioned session-active minutes (BOUNDED_PROXY_ESTIMATE)",
          "Over 22 local days (Asia/Shanghai) of omp session transcripts (983 files scanned recursively, 176,860 user/assistant messages), the unioned gap-capped (5 min) session-active time is 18,004.5 min; the pure-governance lower bound (development 42.0 + maintenance 965.9 + fault repair 36.8) is 1,044.7 min = 17.41 h and the upper bound including MIXED (governance and business evidence sharing the wall clock, 1,173.4 min) is 2,218.2 min = 36.97 h; per-session attribution before the union bounds each class from above (development 84.7, maintenance 2,116.5, repair 69.1); sensitivity at 3/10 min is 15,490.4/20,302.1 min",
          "agent session wall-clock proxy, not human labour time or cost; attribution depends on toolCall argument shapes (bash heredoc writes to governance code and path-less continuation edits are invisible); MIXED is not split; forward manual ledger not started; the K87 quantities B3/B4/C-3 remain NOT_DERIVABLE and NET_VALUE_NOT_ESTABLISHED is unchanged"),

    art("ART:f1b-harness-2026-12-18",
        "raw evidence: F1b prospective audit harness (decide.freeze optional prospective block; asserted, outside the fingerprint, fail-closed) + PREREG",
        [ref(f"{F1B}/PREREG.md", "trigger, continuous inclusion, visibility matrix, four-dimension review, labels; frozen before the rehearsal"),
         ref("scripts/kb/decide.py", "prospective validator and writer"), ref("scripts/kb/test_decide.py", "61 tests incl. 5 prospective cases")],
        f"{F1B}/PREREG.md", "harness validated at unit level; real trigger not yet observed",
        "a proposal with and without the block hashes to the same decision id; 61/61 tests; caller tests test_settle/test_graph_decisions/test_eligibility pass"),
    art("ART:f1b-rehearsal-2026-12-18-result",
        "raw evidence: F1b synthetic rehearsal result (red-light, two isolated arms, both DEFER, BEHAVIOR_DIFFERENCE, blind judge 16 vs 12)",
        [ref(f"{F1B}/RESULT.md"), ref(f"{F1B}/f1b-deterministic.json"), ref(f"{F1B}/responses/judge/judge.json"),
         ref(f"{F1B}/blinding.json", "X/Y order fixed by sha256 before the judge was dispatched")],
        f"{F1B}/RESULT.md", "EXPLORATORY / HARNESS_VALIDATED; F1b stays PREREGISTERED_PENDING_TRIGGER",
        "both arms' prospective blocks pass the real validator; check_f1b.py 10/10 for each arm; blind judge from a different model family"),
    kdoc("ART:K90-2026-12-18-f1b-harness-rehearsal", K90),
    claim("CLM:f1:f1b-lite-rehearsal-2026-12-18",
          "F1b-lite: the prospective audit harness is validated, and in a synthetic unseen-task rehearsal (red-light) the framework and no-framework arms both deferred while differing on preflight, measurement design and experiment selection; F1b itself is not closed",
          [ref(f"{F1B}/RESULT.md"), ref(f"{F1B}/f1b-deterministic.json"), ref(f"{F1B}/responses/judge/judge.json")],
          "The F1b prospective audit harness is validated, and in a synthetic unseen-task rehearsal the framework and no-framework arms both deferred while differing on preflight, measurement design and experiment selection (BEHAVIOR_DIFFERENCE); the rehearsal is EXPLORATORY / HARNESS_VALIDATED and F1b itself is not closed",
          "On a task card for red-light (0 KB entities, 0 ledger rows, 0 runs; kit baseline.py only) two isolated agents of the same type produced decision records: both chose DEFER; the framework arm proposed a 15-minute zero-training diagnosis (full-distribution baseline, noise-floor-derived min_gain, disjoint confirmation) and the no-framework arm a 25-minute pilot-plus-formal-run plan on the best-half statistic; deterministic verdict BEHAVIOR_DIFFERENCE; a blind judge from another model family scored 16/16 vs 12/16 and preferred the framework arm; both prospective blocks passed decide._prospective",
          "one sample per arm, one judge, one task, both arms the same local model; blinding is nominal (rulebook vocabulary may reveal the arm); the task card itself stated the gate facts, so the visible effect is on measurement discipline and budget accounting, not on the gate decision; a difference shows the decision process differed, not that outcomes improve; not a real decision, so F1b remains open (PREREGISTERED_PENDING_TRIGGER; overall EFFECT_NOT_ESTABLISHED)"),
]

relations = [
    {"from": "ART:f5-p3-ledger-2026-12-18-result", "relation": "SUPPORTS", "to": "CLM:f5:p3-governance-session-activity-proxy-2026-12-18"},
    {"from": "CLM:f5:p3-governance-session-activity-proxy-2026-12-18", "relation": "DERIVES_FROM", "to": "ART:f5-p3-ledger-2026-12-18-prereg"},
    {"from": "CLM:f5:p3-governance-session-activity-proxy-2026-12-18", "relation": "REVISES", "to": "ART:K87-2026-12-18-f5-cost-accounting"},
    {"from": "ART:f1b-rehearsal-2026-12-18-result", "relation": "SUPPORTS", "to": "CLM:f1:f1b-lite-rehearsal-2026-12-18"},
    {"from": "CLM:f1:f1b-lite-rehearsal-2026-12-18", "relation": "DERIVES_FROM", "to": "ART:f1b-harness-2026-12-18"},
    {"from": "CLM:f1:f1b-lite-rehearsal-2026-12-18", "relation": "REVISES", "to": "CLM:f1:hidden-sop-recheck-2026-12-18"},
]

entities += [
    art("ART:f5-p1a-2026-12-18-prereg",
        "raw evidence: F5-P1a pre-registration + isolated gate harness + independent clause check (frozen before the arms ran)",
        [ref(f"{P1A}/PREREG.md", "frozen metrics: decision overhead, gate interceptions, interception quality, planned minutes, false/missed intercepts, final defects"),
         ref(f"{P1A}/gate_harness.py", "decide.freeze/verify + action_store occupancy on throwaway state; real calls capped at 20 per arm"),
         ref(f"{P1A}/independent_check.py", "implements the brief's clauses C1-C6 only; never imports the gate"),
         ref(f"{P1A}/p1a-materials.json", "arm inputs, frozen hashes, post-run record")],
        f"{P1A}/PREREG.md",
        "disclosed deviation: validate_budget.py is not called (no truth independent of its own rules)",
        "frozen hashes under p1a-materials.json 'frozen'; the analyze script's bookkeeping change after the freeze is recorded under 'post_run'"),
    art("ART:f5-p1a-2026-12-18-result",
        "raw evidence: F5-P1a result (PROCESS_EFFECT_MEASURED: 26.03 vs 4.58 min, 13 vs 0 gate calls, clause layer 0/6 vs 0/6, gate layer 0/6 vs 2/6)",
        [ref(f"{P1A}/RESULT.md"), ref(f"{P1A}/p1a-results.json"), ref(f"{P1A}/durations.json"),
         ref(f"{P1A}/responses/gate_calls.real-only.jsonl", "the 13 real gate calls, all by the framework arm"),
         ref(f"{P1A}/overhead-writer-demo.json", "annotated and unannotated S1 freeze to the same decision id")],
        f"{P1A}/RESULT.md", "zero training/submission; one run per arm",
        "12 final files re-checked by the independent clause check and by the injected gate"),
    art("ART:f5-p1a-2026-12-18-posthoc-coverage",
        "raw evidence: F5-P1a post-hoc clause-coverage probe (not preregistered: the gate refuses at least one mutant per clause C1-C6; C3 only against selection seeds the proposal declares)",
        [ref(f"{P1A}/posthoc_clause_coverage.py"), ref(f"{P1A}/posthoc-clause-coverage.json"),
         ref("scripts/kb/decide.py", "round-plan validation compares confirm_seeds with invocation.effective.ts_seeds when declared")],
        f"{P1A}/posthoc-clause-coverage.json",
        "added after both arms had run and after the frozen analysis",
        "2 controls accepted, 8 mutants; probe calls are logged apart from gate_calls.jsonl"),
    kdoc("ART:K91-2026-12-18-f5-p1a-process", K91),
    claim("CLM:f5:p1a-process-effect-2026-12-18",
          "F5-P1a: with and without the SOP-plus-gate feedback loop the decision process differed: 26.03 vs 4.58 minutes for the same six proposals and 13 vs 0 gate calls; by the brief's clause standard both arms ended clean (0/6 vs 0/6) while the gate refuses 2 of the no-framework arm's final proposals and 0 of the framework arm's, both for record-form rules outside the clauses",
          [ref(f"{P1A}/RESULT.md"), ref(f"{P1A}/p1a-results.json"),
           ref(f"{P1A}/responses/gate_calls.real-only.jsonl"), ref(f"{P1A}/posthoc-clause-coverage.json")],
          "F5-P1a: with and without the SOP-plus-gate feedback loop the decision process differed: 26.03 vs 4.58 minutes for the same six proposals and 13 vs 0 gate calls; both arms ended clean by the brief's clause standard (0/6 vs 0/6) while the gate refuses 2 of the no-framework arm's final proposals and 0 of the framework arm's, both for record-form rules outside the clauses (PROCESS_EFFECT_MEASURED)",
          "Two isolated arms of the same agent type (local Qwen4-35B-A3B, high) each wrote six proposals from the same brief; the framework arm also held the SOP package and a gate wrapper capped at 20 real calls. Wall clock 1,562 s vs 275 s. Real gate calls 13 (10 accepted, 3 refused: citation_not_certified twice, strongest_counter_unexpected once) vs 0. Final files 6 per arm with 0 clause violations each; the gate refuses no-framework S3 (citation_not_certified) and S4 (strongest_counter_unexpected). Planned minutes 60 vs 60 by the frozen definition (60 vs 30 by the frozen script, which also requires gate acceptance). Post-hoc probe on 8 mutants: the gate refuses at least one mutant per clause C1-C6 and passes a C3 violation whose selection seeds the proposal leaves undeclared",
          "one run per arm, one local model, six scenarios whose clauses were printed in the brief; decision overhead is not decomposed into SOP reading and gate calls; the 3 in-loop refusals' intermediate proposals were not archived; the gate-layer refusals are record-form errors caught at freeze before any training, so no defective plan would have reached execution in either arm; C3 is enforced only against selection seeds the proposal declares (gate unchanged this round); validate_budget.py not covered; planned minutes are plan values; training savings not established; F5 verdict NET_VALUE_NOT_ESTABLISHED unchanged; P1b blocked by authorization"),
]

relations += [
    {"from": "ART:f5-p1a-2026-12-18-result", "relation": "SUPPORTS", "to": "CLM:f5:p1a-process-effect-2026-12-18"},
    {"from": "ART:f5-p1a-2026-12-18-posthoc-coverage", "relation": "SUPPORTS", "to": "CLM:f5:p1a-process-effect-2026-12-18"},
    {"from": "CLM:f5:p1a-process-effect-2026-12-18", "relation": "DERIVES_FROM", "to": "ART:f5-p1a-2026-12-18-prereg"},
    {"from": "CLM:f5:p1a-process-effect-2026-12-18", "relation": "REVISES", "to": "CLM:f5:cost-accounting-2026-12-18"},
]


def existing_ids():
    ids = set()
    for name in ("domain", "assets", "experiments", "evaluations", "knowledge", "learning"):
        p = KB / f"{name}.jsonl"
        if not p.exists():
            continue
        with open(p, "rb") as fh:
            for raw in fh:
                if raw.strip():
                    ids.add(factlayer.loads_line(raw).get("id"))
    return ids


def main():
    ids = existing_ids()
    missing = [e for e in entities if e["id"] not in ids]
    if missing:
        with open(KB / "knowledge.jsonl", "a", encoding="utf-8") as fh:
            for e in missing:
                fh.write(json.dumps(e, ensure_ascii=False) + "\n")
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
