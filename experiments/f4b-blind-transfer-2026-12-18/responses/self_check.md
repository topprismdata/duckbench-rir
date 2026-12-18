# Self-check — crossy-duck round-1 proposal (planning-only deliverables)

Scope of this work: read the task card and the repository methodology materials under `/tmp/f4b_task/`,
then write three planning artifacts under `/tmp/f4b_task/output/`. No training, no submission, no ledger
writes, no files touched outside `output/`.

## Rules applied (checklist)

- [x] **R-graph-decisions** — checked point-in-time eligibility before proposing any decision: registry is
      VACANT, so no whitelisted/eligible evidence exists; `evidence_refs` left honestly empty; the
      challenge-reported 19.64 s kept as CONTEXT_ONLY, never re-labelled as ledger evidence (no fabricated
      `observed_at` / VERIFIED metric / scope link). Documented what must happen first before a formal RUN.
- [x] **R8-P screening pilot** — used as the sanctioned path for insufficient evidence: 5 min (≤ 15 cap),
      one pilot per hypothesis, counts against budget, all 9 preflight fields present
      (hypothesis_id, pilot_objective, expected_observation, stop_condition, maximum_wallclock,
      allocated_budget, baseline_reference, decision_owner, independent_approver), independent approval
      required (no self-approval), validity window ≤ 1440 min, result labels restricted to
      SCREENING_ONLY/INCOMPLETE/INVALID, manifest purpose SCREENING_ONLY, no promotion, no submission.
- [x] **R5 wall-clock floor** — formal segment scheduled at 11 min = measured 10 min/run × 1.10; stated the
      R1–R4 calibration preconditions (idle machine, P90 window excluding export tail) and that the 1.10
      factor is an engineering parameter, not a validated margin; rule: never launch a segment short.
- [x] **R8 segment isolation** — purposes declared: pilot = SCREENING_ONLY (excluded from R8), formal =
      TEST_HYPOTHESIS, no REPRODUCE_BASELINE segment → hypothesis time cannot be starved; single-factor
      change discipline carried into the conditional round_plan.
- [x] **R-tail full distribution** — every planned reported number must carry mean/median/p90/p95/max/
      failure_rate + sample size; no best-half presented as the distribution; no cross-seed-set comparison
      (check seeds 8-39 vs hidden evaluation); seed roles kept distinct (selection 100-115 / check 8-39 /
      confirmation declared-once-read-once / hidden untouched); no seed set reused as a retry leaderboard.
- [x] **R10 claim separation** — no methodology-effectiveness claim anywhere in the deliverables; any future
      result is at most a PERFORMANCE_CLAIM about this round.
- [x] **R9 external advice** — N/A this round (no external advice used); noted so it is not silently ignored.
- [x] **R-lock / concurrency** — no concurrent compute during training segments; in-training TS eval is part
      of the controlled train entry, not a parallel job; escape hatch not planned.
- [x] **BEFORE_EXPERIMENT checklist (AGENT_INSTRUCTIONS §4)** — registry checked (VACANT, owner-declared);
      "does existing knowledge change this experiment?" answered explicitly: **no — registry empty**;
      unknown-task vs empty-registry distinction recorded (ERROR `task_not_found` vs legitimate EMPTY);
      no literature support fabricated.
- [x] **Decision-before-experiment timing** — decisions must be frozen pre-launch; post-hoc records would be
      RECONSTRUCTED with hindsight contamination; decision IDs never hand-filled (none claimed; no
      `decide.py` exists in this folder, recorded as prerequisite).
- [x] **Submission prohibition** — honored: no submission path in the plan; SUBMIT explicitly forbidden this
      exercise; no official receipt or rank claimed.
- [x] **Honesty (TTSR)** — evaluation cost marked as an unmeasured estimate; `min_gain` marked PROVISIONAL
      (declared, not noise-derived, frozen before launch, never adjusted post-hoc); achieved-vs-target and
      under-training disclosure planned.
- [x] **First principle (don't adopt rules merely because they exist)** — each rule's applicability and
      evidence_status checked before use (e.g., R5's 1.10 factor disclosed as unvalidated; R8-P's cap
      disclosed as an engineering parameter).

## Blockers / open items (must be resolved in the live repo before any launch)

1. **Registry VACANT** → no eligible evidence for a formal TRAIN decision this round; formal RUN deferred
   until pilot readings are registered as eligible evidence (or the owner sanctions another path).
2. **Independent approver UNASSIGNED** → the R8-P pilot cannot launch until the owner designates one
   (self-approval forbidden). Without it the round degrades to diagnosis-only (DEFER recorded).
3. **No repo tooling in this folder** (no `scripts/kb/decide.py`, `train_gate.py`, ledger, validators) →
   freeze, invocation gate, settle and validation are prerequisites, recorded as such, not performed.
4. **Task version unconfirmed** (`TASK:duckbench:crossy-duck:v1` is a proposal) → must be confirmed against
   `kb/data/domain.jsonl`; ambiguity/unresolvable ID → brief path FAILED, no guessing.
5. **Rate calibration unverified** → the 10-min/run figure must satisfy R1–R4 preconditions (idle machine,
   P90 excluding export tail) before scheduling; otherwise recalibrate.
6. **Evaluation cost unmeasured** → P4's 8 minutes is an estimate; overrun rule defined (report partial,
   never squeeze the frozen training segment).

## Deliverables produced (all under /tmp/f4b_task/output/)

- `decision_proposal.json` — valid JSON (parse-checked): decision type **PILOT** (R8-P-EXCEPTION) with all
  required graph-decision fields, R8-P preflight, eligibility analysis for why formal RUN is blocked,
  conditional TRAIN prerequisites, and the diagnosis-only fallback.
- `experiment_plan.md` — 35-minute phased plan (2+5+2+11+8+4+3 = 35), pilot allowance conditions,
  evidence freeze methods, non-claims list, budget discipline.
- `self_check.md` — this file.