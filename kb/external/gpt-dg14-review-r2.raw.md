# GPT review R2 - DG-14 protocol (measured output + five open questions)

- Channel: omp browser relay -> chatgpt.com
- Conversation: https://chatgpt.com/c/6b1c8caf-770c-83e9-be1b-3de29103d05a
- Packet shipped: duck-rl/docs/dg14-gpt-consult-packet-r2-2026-12-12.md (7167 bytes), attachment verified in the backend (same size)
- Round: 2 of 5 (the standing rule: the next round's plan is reviewed by GPT before it runs)
- Reply captured from the page DOM immediately after the turn finished

--- raw reply ---
Temporary chat
You said:
dg14-gpt-consult-packet-r2-2026-12-12.md
Document
Round 2 of the DG-14 protocol review. The attached packet carries the MEASURED output of the amended protocol (sigma ladder, dev-band base stability, the 8 arms' settlement on 472-855, and the G09 serial/parallel failure) and five questions (Q1 feasibility starvation, Q2 expected yield, Q3 the now-previously-read confirm band, Q4 negative-result semantics, Q5 the arm settlement's scope). Please answer Q1-Q5 concretely and say if any amendment I recorded in section 1 is still wrong. Use only the attached packet.

DG-14 · Round 2 protocol review

Overall verdict: APPROVE_WITH_CONDITIONS for exploratory search; BLOCKED for independent confirmation on 472–855.

The amended protocol is substantially stronger. The measured results expose two different problems: optimization under a direction-dependent feasibility constraint, and the loss of independence of the confirmation band. Neither establishes that last-layer optimization is ineffective.

My principal judgments are:

Question

	

Verdict

	

Required decision

Q1 — Feasibility starvation

	

NOT_ESTABLISHED

	

Retain the frozen baseline constraint

Q2 — Expected yield

	

LOW_CONFIDENCE

	

Complete the bounded experiment, but do not assume a gain

Q3 — Confirmation independence

	

BLOCKED

	

Allocate a fresh, untouched confirmation band

Q4 — Negative-result semantics

	

SEARCH_NEGATIVE, not LEVER_REFUTED

	

Register a protocol-scoped negative result

Q5 — Arm settlement

	

PASS_SCOPED

	

Restrict the conclusion to the executed arms

This review uses only the attached Round 2 packet. All recommendations, calculations and statistical interpretations below are derived from that packet; no previous conversations or external evidence are used.

Q1. Is the hard feasibility gate going to starve the update?

Retain the frozen baseline as the hard constraint. Do not replace it with the incumbent or a percentile. The observed feasibility rate does not yet demonstrate starvation.

The first three generations produced 14–21 feasible candidates out of 32, equivalent to 43.75–65.63%. That is a restricted search space, but not a collapsed one. 
dg14-gpt-consult-packet-r2-2026-12-12.md

Observed feasible population

43.8–65.6%

Observed range across the first three generations, not a confidence interval.

The reference choice matters:

Constraint reference

	

Decision

	

Reason

Frozen baseline

	

ACCEPT

	

Preserves a stationary definition of acceptable stability

Current incumbent

	

REJECT as hard gate

	

Creates a ratchet: incidental stability gains permanently restrict later exploration

Population percentile

	

REJECT as hard gate

	

Allows absolute stability to deteriorate while relative ranking remains acceptable

Keep the four frozen inequalities:

𝑁
f
a
l
l
s
	
≤
36

𝑁
f
a
l
l
 
s
e
e
d
s
	
≤
22

𝑁
c
l
e
a
n
	
≥
10

𝑁
D
N
F
	
=
0
N
falls
	​

N
fall seeds
	​

N
clean
	​

N
DNF
	​

	​

≤36
≤22
≥10
=0
	​

However, distinguish candidate feasibility from optimizer update viability. If the optimizer requires more feasible parents than are available, the update can still starve despite a seemingly reasonable feasibility rate.

My proposed operational rule, not a measured threshold:

At least 8 feasible candidates: permit an update using feasible parents, provided the optimizer supports that parent count.

4–7 feasible candidates: reduce sigma and suspend aggressive updates.

Fewer than 4 feasible candidates for three consecutive generations: restart from the best feasible incumbent at a reduced sigma.

Persistent starvation at sigma 0.005: terminate the affected search trajectory and register a constraint-limited outcome.

These rules should be frozen before being used to alter the current search, or introduced as an explicitly versioned intervention.

There is also a subtle G06 issue: if a clean finish means a completed seed without a fall, then under zero DNF, clean finishes and seeds-with-a-fall are complementary. They remain useful reporting quantities, but should not be interpreted as independent stability evidence.

The baseline is fragile, but fragility alone is not a reason to relax the stability constraint.

Q2. Expected yield from 4,800 evaluations over 1,806 coordinates

My prior is conservative: a dev-band improvement is plausible, but an independently confirmed improvement of at least 10 ms should not be the expected outcome. Nevertheless, I approve spending the 2.5-hour budget once.

The sigma ladder provides the following evidence:

Measured perturbation cost relative to baseline

Milliseconds · lower is better · sigma ≤ 0.10

0.005

+5.8 ms

0.010

+2.4 ms

0.020

+8.9 ms

0.050

+4.8 ms

0.060

+6.2 ms

0.080

+41.3 ms

0.100

+54.3 ms

Feasible
Infeasible

All four feasible calibration perturbations are slower than the baseline, with a median degradation of 7.35 ms. None provides a positive directional witness. 
dg14-gpt-consult-packet-r2-2026-12-12.md

But four feasible perturbations are insufficient to establish a local optimum, estimate the probability of discovering an improving direction, or reject an adaptive optimizer.

2.1 What 4,800 evaluations actually buy

Quantity

	

Value

	

Interpretation

Parameter dimension

	

1,806

	

Relatively large search space

Evaluations

	

4,800

	

Policy-level evaluations

Evaluations/dimension

	

2.66

	

Limited exploration relative to dimension

Generations

	

150

	

Opportunities for adaptive updates

Unique development seeds

	

32

	

Fixed throughout the search

Nominal seed evaluations

	

153,600

	

Not independent generalization samples

Required dev improvement

	

10 ms

	

Approximately 0.449%

Screening target

	

2.2187 s

	

Using the displayed baseline

The most serious limitation is not simply the 1,806-dimensional search space. It is adaptive optimization over the same 32 seeds across 4,800 evaluations.

The optimizer may find a genuine improvement in the policy, or it may discover a perturbation that exploits the particular seed composition. Both appear identical on the development band.

For illustration, under an independent random-search model, the probability of finding at least one qualifying candidate is:

𝑃
(
at least one
)
=
1
−
(
1
−
𝑝
)
4800
P(at least one)=1−(1−p)
4800
Illustrative yield sensitivity — not a fitted ES prediction
Per-evaluation success probability
0.0100%
Chance of ≥1 success
38.1%
0.0001%
0.01%
1%
Actual ES candidates are adaptive and correlated. The packet does not identify p.

I would not manufacture a numerical success probability from the sigma ladder.

2.2 Would I spend the budget differently?

For the currently running experiment, complete the precommitted run without changing its search algorithm midstream, assuming measurement integrity is maintained.

If allocating a new, identical 4,800-evaluation budget from scratch, I would prefer a design that first establishes directional sensitivity and then exploits the useful subspace.

Stage

	

Evaluations

	

Purpose

Antithetic directional probes

	

512

	

Measure paired +δ/−δ responses across several sigma values

Structured subspace search

	

1,024

	

Compare bias-only, weight-only, output-row and low-dimensional directions

Adaptive exploitation

	

2,752

	

Concentrate search in the promising feasible subspace

Development robustness

	

512

	

Evaluate shortlisted candidates on additional development-only seeds

Total

	

4,800

	

Separate discovery, exploitation and robustness

For example, paired perturbations provide:

𝑔
𝑑
≈
𝐹
(
𝜃
+
𝜎
𝑑
)
−
𝐹
(
𝜃
−
𝜎
𝑑
)
2
𝜎
g
d
	​

≈
2σ
F(θ+σd)−F(θ−σd)
	​

The point is not to assume that the objective is smooth. It is to distinguish a directionally informative response from symmetric degradation around the base.

This alternative is a proposed experiment design, not a demonstrated superior method. The packet contains insufficient information about the current ES update rule to determine whether it already implements some of these mechanisms.

Budget verdict: GO once. Repeating the same 4,800-evaluation design after a negative result would require a new justification.

Q3. Does the previously read confirmation band invalidate G08?

Yes, it invalidates the designation of 472–855 as an untouched confirmation band for the overall research campaign. It does not invalidate the numerical measurements already obtained on that band.

There are three distinct forms of independence:

Independence requirement

	

Status

DG-14 candidate selection uses only development seeds

	

Intended to be preserved

Exactly one precommitted DG-14 finalist

	

Preserved by the stated protocol

Confirmation band untouched by previous campaign decisions

	

FAIL

The packet establishes 22 previous reads and checkpoint selection using the same 384 seeds. 
dg14-gpt-consult-packet-r2-2026-12-12.md

However, prior reads alone do not mathematically prove that the DG-14 finalist is biased toward these seeds. That depends on whether previous results influenced the choice of baseline, intervention, or search strategy.

Because the packet cannot establish that independence, I would not approve an untouched-confirmation claim.

Recommended clean protocol

Development · 32–63

Adaptive search, feasibility gate, 10 ms screen

Freeze exactly one finalist

Policy hash, baseline hash, estimand, gates and analysis

Fresh confirmation · 384 untouched seeds

16 paired panels × 24 seeds; one confirmatory read

472–855 · Historical evaluation band

Retain for descriptive comparison, not independent confirmation

The fresh confirmation must freeze, before outcomes are examined:

The finalist and baseline policy hashes.

The unused seed list and fixed partition into 16 panels.

The official-shaped best-12-of-24 statistic, paired panel difference and confidence interval procedure.

The confirm-band stability acceptance rule, evaluated against the baseline on those same seeds.

Invalid measurement, retry, termination and final decision rules.

Why not use 856–879?

Twenty-four seeds constitute just one official-shaped panel. That permits a valid single-panel comparison, but does not provide the 16 independent-panel observations required by the existing panel-bootstrap design.

Bootstrapping individual seeds within that one panel is not equivalent to the planned panel bootstrap.

Option

	

Judgment

Fresh 384-seed band

	

APPROVE — preferred

Reserved 856–879 only

	

Descriptive independent check, insufficient for the existing confirmation design

Reuse 472–855 with caveat

	

Historical comparison only

Combine old and fresh seeds as untouched

	

REJECT

One additional correction: if 10 ms is strictly a screening threshold, confirmation of improvement does not automatically establish a population-level gain of at least 10 ms. Those are different inferential claims. G08 must specify which it intends to establish.

G08 remains BLOCKED until the fresh-band confirmation contract is frozen.

Q4. Negative-result semantics under G10

Choose (c): an evaluable, protocol-scoped negative search result, not a refutation of the intervention family and not automatically NOT_EVALUABLE.

The experiment tests whether a specific finite-budget search procedure discovers a qualifying policy. It does not exhaustively test whether an improving policy exists.

Formally, the search may establish:

min
⁡
𝜃
∈
𝑆
e
v
a
l
u
a
t
e
d
∩
𝐶
𝐹
d
e
v
(
𝜃
)
>
𝐹
0
−
0.010
θ∈S
evaluated
	​

∩C
min
	​

F
dev
	​

(θ)>F
0
	​

−0.010

It cannot establish:

min
⁡
𝜃
∈
Θ
∩
𝐶
𝐹
d
e
v
(
𝜃
)
>
𝐹
0
−
0.010
θ∈Θ∩C
min
	​

F
dev
	​

(θ)>F
0
	​

−0.010

Here, 
𝑆
e
v
a
l
u
a
t
e
d
S
evaluated
	​

 is the finite set of evaluated candidates, 
Θ
Θ is the entire permitted parameter space, and 
𝐶
C denotes the feasibility constraints.

Exact wording for the knowledge base

I would register the following, conditional on the search completing its valid-evaluation budget:

Writing

DG-14 — Constrained last-layer evolutionary search

Verdict: SEARCH_NEGATIVE_AT_BUDGET

Scope: Exported baseline policy; 1,806 mutable last-layer parameters; development seeds 32–63; best-16-of-32 fitness; frozen-baseline stability constraints; specified ES configuration; sigma bounds [0.005, 0.09]; 4,800 valid candidate evaluations.

Finding: Under the tested search configuration and finite evaluation budget, no evaluated feasible candidate achieved the precommitted 10 ms development screening threshold.

Interpretation: The tested search procedure did not demonstrate a qualifying improvement. No finalist advanced to independent confirmation.

Not established: Nonexistence of an improving last-layer perturbation; constrained local optimality of the baseline; ineffectiveness of last-layer optimization generally; or ineffectiveness of alternative search distributions, parameter subspaces or optimization budgets.

Lever-map status: TESTED_NO_QUALIFYING_GAIN_UNDER_PROTOCOL.

Confirmation status: NOT_TRIGGERED.

The outcome taxonomy should distinguish the following:

Actual outcome

	

Registration

Valid budget completed; no qualifying candidate

	

SEARCH_NEGATIVE_AT_BUDGET

Faster candidates found, but all violate stability

	

NO_FEASIBLE_QUALIFYING_GAIN

Persistent feasible-parent starvation

	

SEARCH_CONSTRAINT_LIMITED

Measurement defects prevent adequate valid evaluations

	

NOT_EVALUABLE or INCOMPLETE

Dev screening passes, independent confirmation does not

	

DEV_POSITIVE_NOT_CONFIRMED

Dev screening and independent confirmation both pass

	

CONFIRMED_GAIN

The harness timeout and partial-seed defects make this distinction particularly important. A run with 4,800 attempted evaluations is not necessarily a run with 4,800 valid evaluations.

Do not register the baseline as a fragile local optimum. Fragility is measured; local optimality is not.

Q5. What exactly has the eight-arm settlement established?

Only claim (i) is supported: the executed 60-minute box arms under their tested configurations. Claims (ii) and (iii) are not established.

The measured settlement is internally compelling in direction, subject to the reported statistical and measurement limitations.

Performance difference against r48 · milliseconds
Displayed point estimates from the packet. Negative values indicate faster policies.
DG-11R improved panels
16/16
DG-11R increase in fall events
55.3%
424 versus 273

These measurements support a performance comparison among evaluated policies, not a causal attribution to the training host. 
dg14-gpt-consult-packet-r2-2026-12-12.md

Claim

	

Verdict

	

Missing evidence

(i) The executed 60-minute box arms underperformed r48

	

PASS_SCOPED

	

Audit qualifications below

(ii) The box is an inferior training host for Sprint generally

	

NOT_ESTABLISHED

	

Controlled host comparison

(iii) The r48 recipe cannot reproduce r48 performance in 60 minutes from scratch

	

NOT_ESTABLISHED

	

Verified recipe equivalence and replicated training runs

The 384 paired evaluation seeds quantify performance variability of the trained policies. They do not quantify variability across independent training runs.

That distinction is decisive. A highly precise evaluation of one trained checkpoint is still not a replicated training experiment.

What DG-11R establishes

DG-11R demonstrates an evaluated export with substantially better time performance than r48 on the historical band. However, it also incurs 151 additional fall events.

Under a hard baseline-relative total-fall constraint, it would fail that stability requirement on this band.

Therefore:

Speed superiority: supported on the evaluated band.

Joint speed and stability superiority: not supported.

Mac training-host superiority: not established.

DG-11R is a performance witness for faster policies, not a witness for faster policies satisfying all DG-14 feasibility constraints.

Two issues in the settlement wording

First, checkpoint selection. Selecting the fastest checkpoint makes the reported arm time optimistically biased. The packet acknowledges this correctly. The fact that even the selected checkpoints underperform is descriptively strong evidence against those executed arms.

However, individual confidence intervals are not automatically simultaneous confidence intervals across every checkpoint. The exact strength of the family-wide inferential claim depends on the testing contract. An all-components-worse intersection–union test could support a global conjunction claim without ordinary multiplicity correction, but the packet does not specify such a test.

Second, the worst checkpoint interval needs an audit.

The reported point estimate is +78.6 ms, while its interval is [+78.7, +84.5] ms. Some bootstrap interval constructions can exclude the original point estimate, so this is not proof of an error. Nevertheless, the asymmetry warrants checking the source values, estimand, rounding, bootstrap method and resampling implementation.

I would use this settlement wording:

On the historical 472–855 evaluation band, all evaluated checkpoints of the eight executed 60-minute box arms had worse official-shaped Sprint fitness than r48. Their reported paired-panel confidence intervals excluded zero in the adverse direction. This conclusion is restricted to the executed configurations and trained policies; it does not establish host-level inferiority or general recipe failure.

6. Audit of the Section 1 amendments

Gate

	

Review verdict

	

Required correction or qualification

G04 — Fitness alignment

	

ACCEPT_WITH_SCOPE

	

Same selection fraction, different finite-sample estimand

G05 — Sigma calibration

	

ACCEPT_WITH_CORRECTIONS

	

Calibration bounds are provisional, not an established feasible interval

G06 — Stability constraints

	

ACCEPT

	

Retain frozen baseline; do not claim four independent dimensions

G07

	

NOT_REVIEWABLE

	

Amendment absent from Section 1

G08

	

BLOCKED

	

Fresh independent confirmation required

G09 — Measurement equivalence

	

FAIL_MITIGATED

	

Serial fallback is containment, not closure

G10 — Negative semantics

	

ACCEPT_WITH_CONDITIONS

	

Freeze protocol-scoped outcome taxonomy

Mutable byte interval

	

ACCEPT_SCOPED

	

Byte arithmetic and reported round trip are consistent

G04 — Same selection fraction is not the same objective

Best-16-of-32 and best-12-of-24 both select 50% of the seeds. That is correct.

They are nevertheless different finite-sample order statistics. Two policies can be ranked differently under the two estimands.

The development objective is an official-fraction-aligned screening surrogate, not an exact reproduction of the official metric.

The amendment itself is acceptable, provided that distinction is preserved.

G05 — Three overstatements in the sigma interpretation

This is the amendment that most needs technical correction.

1. Feasible interval. The observations support a provisional search range of [0.005, 0.09], not a guaranteed feasible interval. There are already infeasible candidates at 0.01 and 0.06, and 0.09 itself is not shown in the ladder.

2. Direction dependence. Comparing an infeasible perturbation at sigma 0.01 with feasible perturbations at 0.005 and 0.02 does not establish that different directions at the same sigma have different feasibility outcomes.

The first-three-generation feasibility counts would support that claim if the candidates within a generation used the same sigma and otherwise identical evaluation conditions. This needs to be made explicit.

Similarly, 0.005 is the smallest tested nontrivial scale, not an identified numerical or functional resolution floor.

3. Aggregate perturbation magnitude. The 
1806
≈
42.5
1806
	​

≈42.5 factor describes the root-sum-square accumulation of equal-scale coordinate perturbations. It is not a 42.5-fold amplification of the policy's functional response.

With separate weight and bias scales, the expected squared perturbation norm is, under unit-variance normalized perturbations,

𝐸
∥
𝛿
𝜃
∥
2
2
=
𝜎
2
(
𝑛
𝑤
𝑠
𝑤
2
+
𝑛
𝑏
𝑠
𝑏
2
)
E∥δθ∥
2
2
	​

=σ
2
(n
w
	​

s
w
2
	​

+n
b
	​

s
b
2
	​

)

where 
𝑛
𝑤
+
𝑛
𝑏
=
1806
n
w
	​

+n
b
	​

=1806, 
𝑠
𝑤
=
0.03298
s
w
	​

=0.03298, and 
𝑠
𝑏
=
0.04640
s
b
	​

=0.04640.

The functional response depends on the policy's sensitivity to those perturbations. It must be measured, not inferred from parameter count.

I approve retaining the current sigma bounds as engineering choices. I reject describing them as established feasibility boundaries.

G09 — Serial execution is not a PASS

The serial/parallel equivalence test failed in three of six repeats. Switching to serial execution and enforcing the exact seed set is an appropriate containment measure. 
dg14-gpt-consult-packet-r2-2026-12-12.md

But the search still needs to establish serial measurement integrity, including seed uniqueness, finite outputs, complete stability records, reproducibility and timeout handling.

An evaluator timeout must not silently become a physical DNF. A malformed or incomplete CLI result must not enter fitness ranking. If repeated failures occur preferentially for particular mutations, dropping those candidates can also change the effective search distribution.

There is a separate budget issue:

Budget quantity

	

Calculated value

Planned evaluations

	

4,800

Planned runtime

	

2.5 h

Implied average evaluation time

	

1.875 s

Individual timeout

	

120 s

Worst-case runtime before retries

	

160 h

Consequently, 2.5 hours is an estimate, not a hard runtime bound established by the per-evaluation timeout.

G09 should remain FAIL_MITIGATED_SERIAL until a serial-only measurement contract has been verified.

Mutable byte interval

The reported interval is arithmetically consistent:

791584
−
784360
=
7224
791584−784360=7224
7224
/
1806
=
4
 bytes per parameter
7224/1806=4 bytes per parameter

The reported zero-mutation round trip supports preservation of the baseline artifact. It does not independently establish that every mutated coordinate has the intended last-layer semantics. That broader claim requires the corresponding parameter-layout evidence.

G07 — Missing from the amendment ledger

The packet identifies G07 as a previous blocker but does not document its amended contract or closure evidence.

Because this review is restricted to the packet, I cannot reconstruct G07 from Round 1. It must remain NOT_REVIEWABLE, not implicitly closed.

7. Final authorization

GO — Current exploratory ES run

Retain the fixed baseline and bounded search configuration.

CONDITIONAL — Negative-result registration

Requires adequate valid evaluations and auditable search execution.

BLOCKED — Independent confirmation

472–855 cannot retain untouched-confirmation status.

PASS_SCOPED — Eight-arm settlement

Executed policies only; no general host or recipe attribution.

My five required closeout actions are:

Reclassify 472–855 and freeze a fresh confirmation band.

Correct G05's feasible-interval, resolution-floor and perturbation-amplification claims.

Establish valid-evaluation accounting and a total runtime termination rule under G09.

Provide the missing G07 contract and freeze G10's negative-result semantics.

Audit the reported +78.6 ms confidence interval and preserve the arm settlement's restricted scope.

Review limitation: I have reviewed the packet's measured summaries and recomputed the directly derivable quantities. I have not independently inspected the raw evaluation artifacts, ES implementation, unit tests or bootstrap code. The proposed starvation thresholds and alternative budget allocation are reviewer recommendations, not measured findings.

The central conclusion is that DG-14 remains a worthwhile finite-budget search experiment. What must be prevented is converting its possible failure to discover an improvement into scientific evidence that an improvement cannot exist.

Medium
⋮⋮
⋮⋮
