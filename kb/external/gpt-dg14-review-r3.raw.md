# GPT review R3 - DG-14 protocol (three corrections + live search state)

- Channel: omp browser relay -> chatgpt.com
- Conversation: https://chatgpt.com/c/6b1c8caf-770c-83e9-be1b-3de29103d05a
- Packet shipped: duck-rl/docs/dg14-gpt-consult-packet-r3-2026-12-12.md (6895 bytes), attachment verified in the backend (same size)
- Round: 3 of 5 (the standing rule: the next round's plan is reviewed by GPT before it runs)
- Reply captured from the page DOM immediately after the turn finished

--- raw reply ---
DG-14 · Round 3 protocol review

Overall verdict: APPROVE_WITH_CONDITIONS.

The three corrections materially improve the scientific integrity of the knowledge base. In particular, the training-step budgets change the interpretation of the eight-arm settlement, the training-bank overlap exposes a genuine confirmation-design defect, and the DG-11R attribution must be downgraded from a causal mechanism claim to an observed intervention-package contribution.

There are, however, several additional inconsistencies in the corrected packet that need closure.

Question

	

Verdict

	

Knowledge-base disposition

Q5 — Arm settlement

	

PASS_SCOPED

	

Executed configurations and budgets only

Q3 — Fresh confirmation band

	

APPROVE_WITH_CONDITIONS

	

Seed provenance and selection-rule audit required

Q6 — DG-11R attribution

	

ASSOCIATION_ESTABLISHED

	

Package contribution established; causal mechanism OPEN

Q7 — Live search

	

CONTINUE_WITH_DIAGNOSTICS

	

Insufficient evidence for futility termination

The following review uses the attached Round 3 packet as its factual basis. Proposed controls and decision rules are reviewer recommendations, not measured results.

Q5. Arm settlement after accounting for training-step budgets

Verdict: the additional step-budget evidence strengthens the configuration-level conclusion, but still does not establish host-level, learner-level or recipe-level inferiority.

5.1 What the step budgets actually establish

Training exposure by policy

Millions of environment steps · based on reported cumulative step counts

DG-11R

59.37 M

r48 baseline

29.18 M

cu_zero

31.97 M

cu_cand

31.38 M

cu_ctl

19.17 M

tw_ctl

17.45 M

tw_zero

17.42 M

tw_cand

17.27 M

cu_ctl_s1202

15.22 M

tw_ctl_s1202

10.26 M

MLX
CPU/CUDA

The strongest new comparison is between cu_zero and r48:

Dimension

	

r48

	

cu_zero

Wall clock

	

30.32 min

	

60 min

Training steps

	

29,179,904

	

31,973,376

Learner

	

MLX

	

rsl_rl CUDA

w_smooth

	

0.1

	

0.0

Performance delta

	

Reference

	

+2.6 ms

Reported CI

	

—

	

[+2.3, +7.5] ms

cu_zero consumed approximately 9.57% more training steps and 97.89% more wall-clock time than the r48 baseline, yet produced worse measured performance. 
dg14-gpt-consult-packet-r3-2026-12-12.md

This establishes that lower training-step exposure cannot be the sole explanation for every box arm's underperformance.

It does not establish what the remaining explanation is.

5.2 Is your proposed narrower sentence supportable?

Your proposed wording:

At equal wall clock and comparable step count, the box's best 60-minute arm is 2.6 ms slower than the 30-minute Mac baseline.

REJECT as written. The wall clocks are not equal: one is 60 minutes and the other is 30.32 minutes.

Also, comparable cumulative environment steps do not necessarily establish comparable optimization exposure. Learner updates, batch construction, numerical implementation and training initialization may differ.

Claim

	

Verdict

All eight executed box arms underperformed r48

	

SUPPORTED

All eight had fewer steps than the 60-minute DG-11R run

	

SUPPORTED

Every box arm underperformed because it received fewer steps than r48

	

CONTRADICTED

The best box arm underperformed despite comparable cumulative steps

	

SUPPORTED

MLX is intrinsically a better learner

	

NOT_ESTABLISHED

The box is intrinsically an inferior training host

	

NOT_ESTABLISHED

5.3 Exact knowledge-base wording
Writing

Eight-arm settlement — PASS_SCOPED

All evaluated checkpoints of the eight executed 60-minute CPU/CUDA training arms underperformed the r48 MLX baseline on the historical 472–855 evaluation band.

The box arms accumulated 10.26–31.97 million environment steps, compared with 59.37 million for the approximately 60-minute DG-11R MLX run and 29.18 million for the 30.32-minute r48 MLX baseline.

The best evaluated box arm, cu_zero, accumulated 31.97 million steps—9.57% more than r48—and consumed 60 minutes, yet remained 2.6 ms slower than r48 (reported paired-panel CI [+2.3, +7.5] ms).

Consequently, reduced cumulative training-step exposure is not a sufficient explanation for all observed box-arm underperformance.

The settlement applies only to the executed configurations, training budgets and evaluated checkpoints. Host, learner implementation, reward configuration and other training differences remain confounded. No general host-level or learner-level inferiority is established.

Checkpoint selection used the historical evaluation band; the reported comparisons are not independent held-out checkpoint evaluations.

5.4 Additional arithmetic audit: SPS

There is an unresolved accounting issue in the packet. The reported SPS values do not consistently equal cumulative steps divided by wall-clock duration.

Policy

	

Reported SPS

	

Steps / wall-clock seconds

r48

	

17,488

	

16,040

DG-11R

	

18,023

	

16,390

tw_ctl

	

3,083

	

4,848

cu_zero

	

14,868

	

8,881

The SPS column may represent instantaneous, training-only or terminal-window throughput rather than end-to-end throughput. That would be legitimate, but the definition is missing.

Until reconciled, use cumulative steps and elapsed wall clock for budget comparisons. Do not use the reported SPS values to establish causal throughput differences.

Q3. Is the new 2000–2383 confirmation band sufficiently independent?

Verdict: the construction is acceptable in principle, but the current seed-provenance ledger and selection-rule wording contain three defects. I would not close G08 yet.

A contiguous block of higher-numbered seeds is not inherently statistically inferior. If the simulator maps integer seeds to equivalent draws from the same initialization distribution, seed 2000 has no inherent reason to be less representative than seed 500.

The packet, however, establishes neither the absence nor the presence of seed-index-dependent behavior.

3.1 Audit of the seed construction

Confirmation-band provenance

The new proposal is disjoint from the reported used-seed union. The completeness of that union still needs verification.

The rejected band 880–1263 overlapped 256 training seeds, or 66.67% of the proposed confirmation sample. Rejecting it was absolutely correct. 
dg14-gpt-consult-packet-r3-2026-12-12.md

But the replacement has three outstanding issues.

ID

	

Finding

	

Severity

Q3-A

	

Development seeds 40–63 missing from used-seed union

	

MUST_FIX

Q3-B

	

Lowest-range selection rule does not reproduce 2000–2383

	

MUST_FIX

Q3-C

	

Seeds 2000–2001 have already been simulated

	

CONDITIONAL

Q3-A — The used-seed union is incomplete.

The reported 1,096 unique seeds are arithmetically correct for the ranges listed. However, DG-14 itself evaluates seeds 32–63. The existing union covers 32–39 but not 40–63.

The corrected minimum known union is therefore:

[
0
,
63
]
∪
[
72
,
871
]
∪
[
1000
,
1255
]
[0,63]∪[72,871]∪[1000,1255]

Its cardinality is:

64
+
800
+
256
=
1120
64+800+256=
1120
	​

This correction does not invalidate the proposed 2000–2383 band geometrically. It does invalidate the claim that the recorded union is complete.

Q3-B — The selection rule is not reproducible from the stated evidence.

The maximum used seed is 1255. The lowest contiguous 384-seed range above it is 1256–1639.

Your rule therefore produces 1256–1639 unless that range, and every preceding eligible alternative to 2000–2383, is excluded by another documented condition.

The packet does not supply that evidence.

You can either demonstrate that the stated selection rule really produces 2000–2383, or amend the rule to an outcome-independent allocation rule, such as:

Select the first 384-seed block beginning at a multiple of 1,000 strictly above the maximum recorded used seed.

That rule reproducibly produces 2000–2383. It must be documented as an amended allocation convention, not represented as the original rule.

Q3-C — The CLI smoke test is not necessarily outcome-free.

The packet reports simulate --seeds 2000-2001 returning valid, 2/2 finished.

Those are already simulator executions on two proposed confirmation seeds, and completion status is itself a performance-related observation.

If this was only an infrastructure check and no policy-selection decision was influenced by the result, the contamination risk may be small. Nevertheless, it prevents an unqualified claim that all 384 seeds have never been executed.

My preferred strict solution is to record 2000–2001 as infrastructure-test exposure and allocate the next independently defined block without testing it beforehand.

For example, the amended thousand-boundary convention, applied to the updated exposure union, produces 3000–3383. Any subsequent CLI compatibility checks should use seeds outside that final confirmation band.

3.2 Does seed-index drift need to be tested?

Yes, as a simulator-validity question, but not by repeatedly examining the final confirmation band.

I would separate two requirements:

Requirement

	

Evidence

Seed independence

	

No training, selection, calibration or previous outcome exposure

Seed comparability

	

Same simulator initialization mechanism and target distribution

My preferred control is:

Inspect the simulator's seed-to-random-state mapping for truncation, aliasing, range-dependent branching or changes in initialization distribution.

Compare the frozen baseline across historical seeds and a separate high-index diagnostic band that is permanently excluded from confirmation.

Compare official-shaped panel fitness, DNF, fall counts and clean finishes using prespecified practical equivalence margins.

If meaningful comparability cannot be established, report confirmation as restricted to the newly sampled seed regime.

Failure to detect a statistically significant difference is not proof of equivalence. Any equivalence margin must be defined before the diagnostic outcomes are examined.

Also, do not select among several prospective confirmation bands based on which produces the most favorable baseline behavior. That would simply introduce another selection mechanism.

3.3 Exact knowledge-base wording
Writing

G08 — Independent confirmation seed provenance

Status: APPROVE_WITH_CONDITIONS; execution authorization pending provenance closure.

The proposed 880–1263 band was rejected because 256 of its 384 seeds overlap the r48 training bank.

The corrected minimum known used-seed union includes DG-14 development seeds and contains 1,120 unique seeds before additional infrastructure-test exposure is counted.

The proposed 2000–2383 band is disjoint from this corrected union. However, the stated lowest-eligible-range rule does not independently reproduce its selection, and seeds 2000–2001 have already been executed during CLI compatibility testing.

The final confirmation band shall be allocated using a reproducible, outcome-independent rule after freezing the complete exposure ledger. Infrastructure-test seeds shall be recorded separately and excluded from any band described as untouched.

Seed-index comparability shall be assessed through simulator implementation inspection and, where necessary, a separate diagnostic band excluded from confirmation.

Exactly one frozen finalist shall be evaluated on the final 384-seed band, partitioned into 16 fixed panels of 24 seeds. No band replacement, finalist replacement or threshold adjustment shall be permitted in response to confirmation outcomes.

G08 verdict: the high seed index is not itself a blocker. Incomplete provenance and a non-reproducible allocation rule are.

Q6. How should the DG-11R contribution and brake-cut mechanism be distinguished?

Verdict: register the −37.9 ms as an observed policy-package contribution. Downgrade the brake-cut mechanism to a supported hypothesis with an unidentified causal effect. The missing matched control must remain OPEN.

The current wording conflates three fundamentally different quantities.

Observed package contribution
−37.9 ms
Reported CI [−41.0, −35.6]
Isolated brake-cut contribution
Unknown
No matched pure control

What changed between the two policies

r48

29.18 M steps

w_smooth = 0.10

DG-11R

59.37 M steps

w_smooth = 0.05

Training exposure increased by approximately 103.45%, while the smoothness coefficient was halved.

The packet identifies additional training exposure and reduced action-rate smoothness weight as simultaneous differences. 
dg14-gpt-consult-packet-r3-2026-12-12.md

6.1 Why DG-10 does not isolate approximately 30 ms

The proposed arithmetic is:

−
37.9
−
(
−
7
 to 
−
8
)
≈
−
30
 to 
−
31
 ms
−37.9−(−7 to −8)≈−30 to −31 ms

The arithmetic is straightforward. The causal interpretation is not.

DG-10 introduces lateral/slip penalties in addition to retaining the original smoothness coefficient. It is therefore another intervention package, not a pure continuation control.

Moreover, its −7/−8 ms result is reported on the official panel, whereas DG-11R's −37.9 ms is reported on the 384-seed historical evaluation. Subtracting these quantities does not necessarily compare identical estimands.

Even if both were measured on identical seeds, the additional reward differences would remain confounded.

I would not register approximately 30 ms as an estimated causal contribution in the mechanism ledger. It can remain a hypothesis-generating contrast with an explicit warning.

6.2 The missing control

Required causal comparison

Common r48 warm-start checkpoint

Identical policy and initialization

Control

w_smooth = 0.10

Matched continuation budget

NOT RUN

Treatment

w_smooth = 0.05

Matched continuation budget

DG-11R CONFIGURATION

Same learner, reward terms, environment-step budget, training-seed design and checkpoint-selection protocol. Only the smoothness coefficient differs.

For mechanism attribution, I would prioritize matched environment-step budget, not merely matched wall-clock time.

Ideally, both arms should be repeated over matched training seeds and evaluated on identical, independently allocated evaluation panels. A single matched control would address the largest current confound, but would not establish robustness across training stochasticity.

6.3 Exact knowledge-base wording
Writing

DG-11R — Observed intervention-package contribution

Status: OBSERVED_GAIN_ESTABLISHED_ON_HISTORICAL_BAND.

DG-11R improved official-shaped Sprint fitness relative to r48 by 37.9 ms on the historical 472–855 evaluation band (reported paired-panel CI [−41.0, −35.6] ms; 16/16 panels improved).

The transition combined a reduction in action-rate smoothness weight from 0.10 to 0.05 with increased training exposure from 29.18 million to 59.37 million cumulative environment steps.

The observed −37.9 ms is attributable to the evaluated policy transition as a whole. It is not an identified causal effect of halving the smoothness coefficient.

The improvement was accompanied by increased fall events, 424 versus 273, with zero DNF for both policies. Joint speed-and-stability superiority is not established.

Mechanism hypothesis — Action-rate smoothness penalty limits attainable Sprint speed

Status: SUPPORTED_HYPOTHESIS / CAUSAL_EFFECT_NOT_IDENTIFIED.

DG-11R is consistent with the hypothesis that reducing the action-rate smoothness penalty permits faster locomotion. Additional training exposure and its interaction with the reward change remain unresolved alternative explanations.

DG-10 provides indirect comparative evidence but is not a matched control because its reward configuration also differs. The approximately 30 ms contrast inferred by subtracting DG-10's reported improvement from DG-11R's improvement is hypothesis-generating only and shall not be registered as an isolated causal effect.

OPEN — Matched continuation control

Run a pure w_smooth = 0.10 continuation from the same r48 warm-start checkpoint, matched to the DG-11R training-step budget, learner implementation and all other reward and training parameters.

Evaluate control and treatment under a common, independently allocated evaluation protocol. Where practical, replicate across training seeds.

Until this control is available, the causal contribution of the smoothness-weight reduction remains unidentified.

This distinction preserves the genuine measured achievement without assigning its entire value to an unisolated mechanism.

Q7. Should the live ES search be terminated early?

Verdict: choose (a), with immediate optimizer diagnostics. Do not introduce an outcome-driven early termination rule and subsequently register the result as SEARCH_NEGATIVE_AT_BUDGET.

The trajectory is unfavorable, but the experiment is still too early to establish futility.

7.1 What the live data establish
Evaluation budget consumed
8.02%
385 / 4,800 reported evaluations
Gap to screening threshold
19.9 ms
At generation 11

Generation fitness relative to frozen baseline

Generation best
Median

The latest generation-best fitness is 2.2386 s, against a baseline of 2.2287 s and a screening target of 2.2187 s. The reported feasibility counts remain substantial. 
dg14-gpt-consult-packet-r3-2026-12-12.md

Diagnostic

	

Measured result

	

Interpretation

Latest generation-best degradation

	

+9.9 ms

	

No improvement

Required additional improvement

	

19.9 ms

	

Far from screening

Feasible candidates, generations 8–11

	

62/128 = 48.44%

	

Not starved

Sigma at upper bound

	

3/4 reported generations

	

Persistent boundary pressure

Nominal evaluation budget consumed

	

8.02%

	

Too early for a strong futility inference

The most concerning feature is not feasibility starvation. It is sigma expansion despite persistent performance degradation relative to the frozen baseline.

7.2 Immediate diagnostic: is the optimizer drifting away from the baseline?

There are three possible interpretations of the current trajectory.

Hypothesis

	

Evidence needed

Productive exploration

	

Offspring improvements relative to their parents despite remaining worse than r48

Search-center drift

	

Increasing distance from the baseline without global-best improvement

Sigma-controller mismatch

	

Sigma increasing because of a success criterion unrelated to absolute feasible improvement

The packet does not contain enough information to distinguish these.

I would immediately inspect the following without changing the current search:

Whether the frozen baseline is retained as an immutable elite.

Whether generation-best, global-best candidate and global-best feasible incumbent are separately recorded.

Whether infeasible candidates influence the search-center or sigma update.

The precise statistic that causes sigma to increase, particularly when every candidate remains slower than the baseline.

The accumulated normalized parameter displacement from the frozen baseline.

That last quantity is particularly important. A per-generation sigma cap of 0.09 is not necessarily a bound on cumulative displacement from the trained policy. If the ES repeatedly moves its search center, the final policy can travel much further than any single calibration perturbation.

If the sigma ladder was measured around r48, its interpretation may no longer apply around a displaced search center.

This is the structural issue I would investigate before spending the remaining budget.

7.3 Should an early-stop rule be introduced now?

Not retroactively.

An early-stop rule designed after observing generations 1–11 cannot honestly be described as predeclared for DG-14. It can be prospectively frozen from this point onward, but its introduction constitutes a protocol amendment.

There are two valid options:

Action

	

Final registration

Complete the original valid-evaluation budget without a qualifying candidate

	

SEARCH_NEGATIVE_AT_BUDGET

Introduce a versioned futility rule and stop before that budget

	

SEARCH_STOPPED_EARLY_FUTILITY

These are not equivalent evidence.

For future search protocols, I would consider the following explicit engineering futility rule.

Proposed future early-termination contract

All conditions must be satisfied simultaneously.

1

At least 50% of the planned valid evaluations have completed.

2

No feasible candidate has improved on the frozen baseline.

3

No improvement in global-best feasible candidate fitness of at least 2 ms during the preceding 25 complete generations.

4

Sigma has remained at its upper bound in at least 20 of those 25 generations.

5

Measurement integrity and optimizer update correctness have been verified.

Triggered outcome: SEARCH_STOPPED_EARLY_FUTILITY

This is a budget-management rule, not a statistically calibrated proof of futility.

I would not introduce this rule into the current run merely because the first 385 evaluations are disappointing.

The proposed 50%, 25-generation and 2 ms thresholds are reviewer-selected engineering defaults. They are not empirical properties identified by the packet.

7.4 Compatibility with the one-finalist rule

Early termination and independent confirmation address different decisions.

Development outcome at termination

	

Confirmation action

No feasible candidate reaches the screen

	

No finalist; confirmation NOT_TRIGGERED

At least one feasible candidate reaches the screen

	

Freeze exactly one finalist under the predefined selection rule

A candidate is faster but violates feasibility

	

Ineligible for confirmation

Measurement integrity fails

	

Suspend finalist authorization

A candidate from an early-terminated search remains a candidate. Early termination does not exempt it from the screening and feasibility requirements.

Nor does early termination inherently invalidate subsequent independent confirmation, provided the stopping and finalist-selection decisions use development information only.

The one-finalist rule prohibits cycling through candidates on the confirmation band. It does not require the exploratory optimizer to consume every available evaluation.

7.5 Additional budget inconsistency

The packet states that approximately 1.6 hours remain. That does not agree with the observed evaluation throughput.

Using the reported generation-11 state:

𝑡
ˉ
e
v
a
l
=
772
385
=
2.0052
 s
t
ˉ
eval
	​

=
385
772
	​

=2.0052 s

Remaining nominal evaluations:

4800
−
385
=
4415
4800−385=4415

Estimated remaining duration:

4415
×
2.0052
≈
8853
 s
4415×2.0052≈8853 s
Packet's remaining estimate
1.60 h
Observed-throughput projection
2.46 h

At the observed rate, the full run projects to approximately 2.67 hours, before additional timeout or retry overhead.

There is also a denominator issue: 11 generations of 32 candidates equal 352 evaluations, rather than 385. The additional 33 evaluations may be initialization, baseline or calibration evaluations, or reflect zero-based generation indexing. The packet does not define the counter.

The final search ledger must distinguish attempted evaluations, valid candidate evaluations, initialization evaluations, retries and completed generations.

7.6 Exact knowledge-base wording
Writing

DG-14 — Interim search assessment, generation 11

Status: RUNNING / NO_QUALIFYING_GAIN_YET.

At the reported generation-11 observation, the evaluation counter was 385 and elapsed wall clock was 772 seconds. No candidate had improved upon the frozen development baseline of 2.2287 s.

The latest generation-best fitness was 2.2386 s, representing a 9.9 ms degradation relative to baseline and a 19.9 ms gap to the 2.2187 s screening threshold.

Across generations 8–11, 62 of 128 candidates were feasible. Feasibility starvation is therefore not established. Sigma reached its upper bound of 0.09 in three of the four reported generations.

Persistent sigma expansion and possible search-center drift are registered as optimizer diagnostics requiring investigation. They do not establish constrained local optimality or search futility.

The original search configuration and evaluation budget remain in force, conditional on verified measurement integrity and correct optimizer execution.

No outcome-driven early-termination rule shall be retroactively represented as preregistered. Any newly introduced futility rule requires a versioned protocol amendment, and an early-terminated negative run shall be registered as SEARCH_STOPPED_EARLY_FUTILITY rather than SEARCH_NEGATIVE_AT_BUDGET.

Independent confirmation shall be triggered only by a feasible candidate satisfying the frozen screening threshold, with exactly one finalist selected and frozen before confirmation outcomes are examined.

The evaluation counter and remaining-runtime estimate require reconciliation before final budget settlement.

8. Final closeout ledger

These are the remaining issues identified in this review, including those not explicitly raised in the four questions.

ID

	

Issue

	

Disposition

R3-01

	

Host/learner/recipe causal attribution

	

RESTRICT_SCOPE

R3-02

	

Reported SPS versus end-to-end throughput

	

OPEN_ACCOUNTING

R3-03

	

Missing development seeds 40–63 in exposure union

	

MUST_FIX

R3-04

	

Seed allocation rule does not reproduce 2000–2383

	

MUST_FIX

R3-05

	

Prior execution of confirmation seeds 2000–2001

	

RESOLVE_PROVENANCE

R3-06

	

Seed-index distribution comparability

	

VALIDATE

R3-07

	

DG-11R isolated brake-cut effect

	

NOT_IDENTIFIED

R3-08

	

Matched smoothness control

	

OPEN_EXPERIMENT

R3-09

	

Sigma adaptation and cumulative displacement

	

DIAGNOSTIC_REQUIRED

R3-10

	

Evaluation counter and runtime projection

	

OPEN_ACCOUNTING

R3-11

	

Retrospective futility termination

	

NOT_AUTHORIZED_AS_PREREGISTERED

GO — Continue the existing exploratory search

Conditional on optimizer correctness and measurement integrity.

APPROVE — Corrected eight-arm settlement

Comparable-step underperformance established; causal attribution unresolved.

OPEN — DG-11R mechanism attribution

Preserve the observed −37.9 ms package contribution; require the matched control.

BLOCKED — G08 final confirmation authorization

Close seed provenance and allocation-rule defects before execution.

Review limitation: I have audited the packet's reported measurements and directly derivable arithmetic, not the underlying training logs, simulator source, seed registry or ES update implementation. The proposed alternative seed-allocation convention and futility thresholds are recommendations, not previously frozen requirements.

The most important scientific outcome of Round 3 is the separation of three evidence levels:

Policy performance: what the evaluated policies demonstrably achieved.

Optimization procedure: what a particular algorithm discovered under a specified budget.

Causal mechanism: which individual intervention produced the observed improvement.

The first can be established without establishing the second or third. DG-11R already provides meaningful policy-performance evidence. DG-14 is testing optimization-procedure effectiveness. The isolated smoothness-brake mechanism remains an open research question.

Keeping these three levels separate is what makes both positive and negative results reusable in the knowledge base.

Medium
⋮⋮
⋮⋮
⋮⋮
⋮⋮
⋮⋮
⋮⋮
⋮⋮
⋮⋮
⋮⋮
⋮⋮
