# Experiment plan — crossy-duck, round 1 (35-minute budget)

Status of this document: **plan only**. No training, no submission, no ledger writes were performed to produce it.
Governing sources (machine package wins over prose): `sop-package/rules/R-graph-decisions.yaml`, `R5-wallclock.yaml`,
`R8-experiment-budget.yaml`, `R8P-screening-pilot.yaml`, `R10-claim-separation.yaml`, `R-tail-full-distribution.yaml`,
`AGENT_INSTRUCTIONS.md`, `sop-package/competition.md`.

---

## 0. Situation assessment (three questions, answered honestly)

1. **How big is the gap now?** Unknown on the evaluated pool. The challenge-reported untrained value is
   19.64 s best-half over check seeds 8-39; the target is ≤ 20.80 s best-half over **hidden** seeds.
   Direct comparison is forbidden (R-tail: different seed sets may not be compared directly), and best-half
   hides the tail (a miss or hit = 30 s). The gap can only be established by a locally measured, full-distribution
   baseline on a declared seed pool. Note the uncomfortable possibility: the stock walk may already meet the
   target on a comparable pool — that is a precondition to measure, not to assume away.
2. **What evidence says it is worth trying?** None. The evidence registry for crossy-duck is **VACANT**
   (owner-declared). Under R-graph-decisions no entity currently admits (needs whitelisted type, SUPPORTED
   status, VERIFIED metric, `observed_at`, task scope, cycle-free chain), so no TRAIN decision can cite an
   eligible `baseline_ref`. A brief query would resolve to ERROR `task_not_found` (unknown task) — a FAILED
   envelope, never a definitive recommendation.
3. **What result would make me stop?** Declared up front: pilot produces no valid readings, collapses finishing
   behaviour, spikes fall/hit incidence, or exceeds wall clock → stop, no formal run this round (§3 P2).

Because Q2 has no answer from eligible evidence, competition.md §3 routes this round to **R8-P**: evidence is
insufficient and a small trial can resolve the precondition question.

## 1. Decision frozen before any launch

- Decision type: **PILOT** under R8-P (controlled exception, purpose namespace `R8-P-EXCEPTION`). Full field set
  in `output/decision_proposal.json`.
- The decision must be frozen **before** the pilot starts (`scripts/kb/decide.py freeze` in the live repo;
  decision ID issued by the tool, never hand-filled). This folder has no `decide.py`, so the freeze is a
  recorded prerequisite, not a claim.
- A formal TRAIN decision is **not** frozen now and cannot be: registry VACANT means no eligible
  `baseline_ref` exists at freeze time; citing the challenge-reported 19.64 s as ledger evidence would
  fabricate eligibility. What must happen first is enumerated in the proposal
  (`conditional_formal_run_prerequisites`).

## 2. Is a screening pilot allowed? Yes — conditionally, under R8-P

Allowed only if **all** of the following hold; otherwise the round degrades to diagnosis-only (§6):

| R8-P condition | How this plan satisfies it |
|---|---|
| max 1 pilot per hypothesis | One pilot for `HYP:crossy-duck:r1:h1`; quota identity recorded (plan_id, canonical_hypothesis_id, mechanism, task, control) |
| ≤ 15 min wall clock | Requests **5 min** (measured cost per task card), well inside the cap |
| counts against budget | 5 min charged to the 35-min round budget |
| independent approval, no self-approval | `independent_approver` must be designated by the owner before launch; the training agent cannot approve its own exception; validity window ≤ 1440 min |
| preflight fields | All 9 present in `output/decision_proposal.json` → `preflight_R8P` (hypothesis_id, pilot_objective, expected_observation, stop_condition, maximum_wallclock, allocated_budget, baseline_reference, decision_owner, independent_approver) |
| result labels | Only `SCREENING_ONLY / INCOMPLETE / INVALID` may be recorded for the pilot |
| manifest purpose | `SCREENING_ONLY`; labelling it `TEST_HYPOTHESIS` or `REPRODUCE_BASELINE` is forbidden |
| no masquerading | Pilot results are never evidence that the hypothesis holds; promotion requires a formal plan satisfying R8; no submission regardless |

**Baseline reference for the pilot**: the approved `baseline_reference` is the challenge-reported 19.64 s
(best-half of 32, check seeds 8-39), recorded with its provenance and limitations verbatim
(challenge-reported, not locally re-derived, best-half aggregation, local check seeds). It anchors the
decision; it is **not** used as a numeric comparator across seed sets. The pilot's internal control is its
own first TS-eval interval on the selection pool (same pool, same protocol → valid comparison under R-tail).

## 3. Timeline inside the 35 minutes

| Phase | Clock | Minutes | Content | Gate |
|---|---|---|---|---|
| P0 Preflight & pilot freeze | 0–2 | 2 | Confirm owner budget (35 min, task card); registry VACANT confirmed; designate independent approver; freeze PILOT decision; verify rate-calibration preconditions (idle machine, P90 window excluding export tail) | No approver → fallback §6 |
| P1 Screening pilot | 2–7 | 5 | Stock config as-is from `alpha_walking` warm-start (RUN_PROGRAM=True, stock reward params, no factor changed — the pilot is a dose probe, not a factor test); in-training TS eval every 60 s on selection pool 100-115 (select=best); no concurrent compute (R-lock) | Stop conditions below |
| P2 Verdict + conditional TRAIN freeze | 7–9 | 2 | Label pilot result (SCREENING_ONLY / INCOMPLETE / INVALID). If pass: register pilot anchor reading as eligible Observation (observed_at, artifact sha256, VERIFIED metric, task scope), then freeze the TRAIN decision (separate freeze, `round_plan` included) | Stop condition → §6 |
| P3 Formal training | 9–20 | 11 | Formal segment, single factor per the frozen round_plan; **11 min = measured 10 min/run × 1.10 (R5)**; ACT record (action id, machine, seeds, start point, config summary); no concurrent evaluation/simulation during training | R5: if wall clock cannot buy target steps, do not launch short |
| P4 Paired evaluation | 20–28 | 8 | Candidate vs control on the same confirmation pool, same environment, same seeds, official CLI; per-seed raw text kept; `panel_evidence.py` — read JSON `status`/`verdict`, exit code 0 proves nothing; tail risk report: mean/median/p90/p95/max/failure_rate + sample size (R-tail) | Cost is an **unmeasured estimate** (TTSR caveat); if it does not fit, report partial results, never squeeze P3 |
| P5 Settle & handoff | 28–32 | 4 | `settle.py` with actual readings, or `write_off` (reason + evidence_ref) if voided; update plan/K-doc; handoff line: achieved vs target, PASS/FAIL/INCONCLUSIVE/BLOCKED | — |
| Reserve | 32–35 | 3 | Untouched slack. **Not** to be spent on extra variables or extra segments ("不因剩余时间多追加一组变量") | — |

Total: 2+5+2+11+8+4+3 = 35 min. Pilot counts against budget (R8-P). If any phase overruns, later phases
shrink; a frozen training segment is never shortened to fund evaluation. If P1–P3 cannot complete, the round
ends with partial settlement and an honest under-delivery statement.

## 4. Evidence created and how it is frozen

| # | Evidence | Role | Freeze method |
|---|---|---|---|
| E1 | Pilot per-interval, per-seed eval panel (raw text) | SCREENING_ONLY reading; internal untrained anchor | sha256 of the raw artifact registered via ledger tooling; registered as Observation with `observed_at`; **label SCREENING_ONLY — never promotion evidence** |
| E2 | Formal training log + checkpoint provenance (ACT id, machine, seeds, start, config summary) | TEST_HYPOTHESIS segment record | ACT record in ledger; actual iterations persisted |
| E3 | Paired panel evidence: candidate vs control panels + `panel_evidence.py` output | Confirmation reading | Protocol JSON + both panel files registered; verdict read from JSON `status`/`verdict`, not exit code |
| E4 | Tail risk report over the declared confirmation pool | Full-distribution report | mean/median/p90/p95/max/failure_rate + n; sample size mandatory |

Freeze discipline: decisions before experiments (post-hoc records would be `RECONSTRUCTED` with
`hindsight_contamination: POSSIBLE`); ledger writes only through the ledger tooling (manual edits fail-closed);
confirmation pool read **once**, then it enters history and is never reused as a leaderboard; selection pool
(kit TS 100-115), check set (8-39), confirmation pool, and hidden seeds keep distinct roles.

`min_gain` handling: no noise measurement exists for crossy-duck, so the threshold cannot be derived from
noise data. It is declared **PROVISIONAL** in the TRAIN freeze (a positive absolute improvement on the
confirmation pool), frozen before launch, never adjusted after seeing results; the paired-difference
distribution measured in P4 becomes the noise evidence for setting a real threshold in later rounds.

## 5. What will NOT be claimed

- **No** claim that `HYP:crossy-duck:r1:h1` holds, from pilot readings or from anything else; pilot results
  are SCREENING_ONLY and promotion requires a formal R8-satisfying plan.
- **No** hidden-seed or official-score claim: zero submissions in this exercise; no receipt may be claimed;
  "target achieved" stays unverified/official-pending.
- **No** cross-seed-set gap claim (19.64 s on check seeds vs 20.80 s target on hidden seeds).
- **No** best-half number presented as the distribution (R-tail); every reported number carries the full
  distribution, failure rate, and sample size.
- **No** methodology-effectiveness claim (R10): a good run here is at most a PERFORMANCE_CLAIM about this
  round; it never supports the framework's effectiveness.
- **No** claim that the 10-min/run rate calibration is valid unless its R1–R4 preconditions (idle machine,
  P90 window excluding export tail, no concurrent load) are verified; otherwise recalibrate first.
- **No** under-training concealment: if wall clock cannot buy the target iterations, say achieved vs target
  explicitly (R5 + TTSR honesty).
- **No** leaderboard rank claims (no new board fetched; rank is not a criterion anyway).

## 6. Fallbacks and stop rules

- **No independent approver** → pilot may not launch (self-approval forbidden). Round becomes diagnosis-only:
  zero training, record DEFER/BLOCKED with the blockers enumerated in the proposal, next round starts with
  evidence creation.
- **Pilot INVALID/INCOMPLETE or stop condition fired** → no formal run this round; settle with `write_off`
  (reason + evidence_ref); budget already spent stays spent (only a permit confirmed never-started returns budget).
- **Budget table missing or changed** → stop ("计划上限取自所有者批准的预算表，不存在就停止").
- **Rate preconditions violated** → recalibrate P90 before scheduling; do not schedule on a polluted rate.
- **Regression/interruption/contamination/wrong artifact** → immediate stop-loss, keep raw logs and actual
  step counts; do not add a variable because time remains.

## 7. Budget discipline summary

- Owner-declared fixed budget: **35 min**; every minute accounted for in §3; pilot charged against it.
- R5 arithmetic: formal segment 11 min = 10 (measured) × 1.10; the 1.10 factor is an engineering parameter
  (rule's own `not_established`), disclosed as such.
- R8: segment purposes declared — pilot SCREENING_ONLY (excluded from R8), formal TEST_HYPOTHESIS, no
  REPRODUCE_BASELINE segment (baseline re-derivation is not scheduled; the paired control in P4 supplies the
  same-protocol reference). Hypothesis time therefore cannot be starved by baseline work.
- One hypothesis, one pilot, one formal segment, one confirmation read; reserve minutes buy nothing.