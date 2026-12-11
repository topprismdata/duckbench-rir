# GPT review R1 - DG-14 protocol (black-box ES over the exported move's last layer)

- Channel: omp browser relay -> chatgpt.com, temporary chat
- Conversation: https://chatgpt.com/c/6b1c85f3-134c-83e9-8885-88e494949d7e
- Brief shipped: dg14_gpt_brief.md (7848 bytes), attachment verified in the backend (same size)
- Round: 1 of 5 (the standing rule: the next round's plan is reviewed by GPT before it runs)
- Reply captured from the page DOM immediately after the turn finished (temporary chats are not reopenable by URL)

--- raw reply ---
DG-14 independent protocol review
APPROVE WITH CONDITIONS

Pre-execution review · Protocol amendment required

The experiment is worth running. The current acceptance protocol, however, is not yet worth freezing.

Searching the exported policy's last layer directly is a coherent, bounded experiment. It isolates 1,806 parameters out of 197,896 (0.913%), starts from an officially validated policy, avoids reopening previously falsified intervention families, and operates under a finite evaluation budget.

I identify three structural weaknesses:

The development fitness, confirmation statistic and official competition metric are not aligned.

The confirmation band is protected against direct search exposure, but not necessarily against repeated candidate selection.

The aggregate fall-count constraint is not sufficiently specified to establish server-side eligibility.

All findings below are based exclusively on dg14_gpt_brief.md. I accept its measured quantities as supplied, without independently verifying the underlying repository artefacts. Proposed thresholds and implementation changes are recommendations, not measured results.

Q1. Development fitness statistic

Verdict: choose (b), best-16-of-32. Retain 10 ms as a screening threshold, not an evidential threshold.

Statistic

	

Relationship to official objective

	

Verdict

Best-12-of-32

	

Optimizes fastest 37.5%; disproportionately rewards the fastest tail

	

REJECT

Best-16-of-32

	

Optimizes fastest 50%; closest of the three to official scoring

	

ACCEPT

Mean-of-32

	

Optimizes general performance rather than competition scoring

	

Diagnostic only

Define the development objective explicitly:

𝐹
d
e
v
(
𝜃
)
=
1
16
∑
𝑖
=
1
16
𝑇
(
𝑖
)
(
𝜃
)
F
dev
	​

(θ)=
16
1
	​

i=1
∑
16
	​

T
(i)
	​

(θ)

where the finish times are independently sorted for each candidate.

The development gate becomes:

𝐹
d
e
v
(
𝜃
0
)
−
𝐹
d
e
v
(
𝜃
)
≥
0.010
 
s
F
dev
	​

(θ
0
	​

)−F
dev
	​

(θ)≥0.010 s

Best-16-of-32 is not an exact unbiased estimator of best-12-of-24: finite-sample order statistics differ. Nevertheless, it preserves the relevant selection fraction and uses more observations than option (a).

The central statistical problem is adaptive overfitting, not simulator noise. The same 32 deterministic seeds are exposed to 4,800 candidate evaluations. Common random numbers improve the precision of paired candidate comparisons, but they do not prevent the optimizer from exploiting peculiarities of those seeds.

The reported official-panel sampling SD of 4.7 ms provides useful context, but it is not the standard error of a paired best-16-of-32 improvement. Nor does it account for adaptive selection. 
dg14_gpt_brief.md

10 ms screening threshold in competitive context

Official panel sampling SD

4.7 ms

DG-14 screening threshold

10 ms

Gap to #3

13 ms

Previous DG-11R median improvement

38 ms

Gap to #1

63 ms

Different statistical quantities shown for magnitude comparison only.

Ten milliseconds is competitively meaningful, particularly relative to the 13 ms gap to third place. It is not sufficient evidence of generalization after 150 generations.

Q2. ES update rule and mutation scale

Verdict: retain antithetic, rank-based ES with elitism, but define the update precisely and calibrate σ in action space rather than raw parameter space.

The proposed algorithm combines three sensible ingredients, but (μ+λ) selection and antithetic rank-based gradient estimation are not, by themselves, a complete update specification.

I would use the following implementation:

Component

	

Recommended specification

Population

	

32 candidates, 16 antithetic pairs

Distribution

	

Diagonal Gaussian with initially fixed coordinate scaling

Update

	

Rank-weighted antithetic search-direction estimate

Elitism

	

Separately retain the best evaluated feasible candidate

Adaptation

	

One global σ, bounded by calibrated limits

Covariance

	

No full covariance learning

Finalist

	

Evaluated, feasible policy blob; never an unevaluated distribution centre

The dimension-to-population ratio is already high: 1,806 coordinates against 16 antithetic directions per generation. I would avoid introducing another 1,806 independently adaptive mutation scales within this budget.

Calibrate mutation by its functional effect

For a final affine layer, before any downstream activation or clipping:

𝑧
=
𝑊
ℎ
+
𝑏
,
Δ
𝑧
=
Δ
𝑊
ℎ
+
Δ
𝑏
z=Wh+b,Δz=ΔWh+Δb

The actual perturbation experienced by the robot depends on the hidden features 
ℎ
h, not just on the magnitude of the weights.

Before the main search, use only development-band trajectories to calibrate the following:

Measurement

	

Purpose

RMS and P95 joint-output perturbation

	

Establish functional mutation magnitude

Per-joint perturbation magnitude

	

Detect concentration in particular joints

Additional clipping or saturation

	

Identify excessively large mutations

Float32 parameter changes and output changes

	

Detect numerically or functionally ineffective mutations

Clean finishes and falls

	

Establish the feasible mutation range

Set the σ floor above the effective numerical no-op region and the ceiling below the empirically observed destructive perturbation region.

Use separate fixed scaling for weights and biases. A bias perturbation affects every observation, whereas a weight perturbation is mediated by the hidden features.

I would not specify an absolute numerical σ from this brief. The necessary weight distributions, activation magnitudes and clipping behaviour are not provided. Any calibration evaluations must count toward the 4,800-evaluation budget.

Q3. Fall-count selection

Verdict: hard feasibility constraint, not a weighted fitness penalty. Apply it on both DEV and CONFIRM.

A weighted penalty allows sufficient speed improvement to compensate for additional falls. That contradicts the registered rejection rule.

Use the fixed DG-11R baseline as the reference throughout the search, not the previous generation's incumbent.

Candidate outcome

	

Selection decision

Faster, more falls

	

REJECT

Faster, fewer clean finishes

	

REJECT

Faster, additional DNF

	

REJECT

Faster, all stability constraints satisfied

	

Eligible

Slower, all stability constraints satisfied

	

Feasible but inferior

Infeasible candidates may provide information for adapting σ or restoring feasibility, but must never become the retained elite or promoted finalist.

There is an important distinction missing from the protocol:

Total fall events.

Number of seeds experiencing a fall.

Falls before the finish.

Falls after the finish, if simulation continues.

DNF and server-invalid outcomes.

These are not interchangeable.

DG-11R recorded 424 fall events over 384 seeds, yet had zero DNF and an accepted official receipt. Consequently, the supplied evidence does not establish aggregate fall count as an exact proxy for server validity. 
dg14_gpt_brief.md

Retain the aggregate fall-count veto because it is a registered constraint, but independently define and enforce the actual eligibility conditions. Freeze the definition of a clean finish and the treatment of invalid or missing finish times before execution.

Q4. Parallel evaluation safety and worker count

Verdict: conditionally measurement-safe. Begin with two workers, validate four, and increase only when measured throughput justifies it.

Deterministic simulation time should be independent of wall-clock execution time. However, the demonstrated serial reproducibility does not establish concurrent reproducibility.

The missing engineering gate is a serial–parallel equivalence test.

Control

	

Required result

Identical policy and seeds, repeated serially

	

Exact match

Identical policy and seeds, evaluated concurrently

	

Exact match

Different candidate blobs evaluated concurrently

	

Match respective serial references

Changed execution order

	

Identical results after alignment by seed

Candidate file isolation

	

No shared writable candidate paths

Fall, DNF and validity outputs

	

Exact match, not merely equal aggregate fitness

Include both stable and unstable policies in this control. Freeze a generation before dispatching evaluations, then wait for its complete results before performing the rank-based update. Do not let worker completion order influence the optimizer.

Wall-clock estimate correction

The registered 2.7-hour estimate is arithmetically inconsistent with the supplied per-call measurements. 
dg14_gpt_brief.md

Using 4,800 evaluations:

Serial simulation only

3.60 h

Serial including startup

4.93–6.27 h

2 workers (ideal)

2.47–3.13 h

4 workers (ideal)

1.23–1.57 h

8 workers (ideal)

0.62–0.78 h

Parallel estimates assume ideal scaling, excluding contention, calibration, orchestration and confirmation.

The brief does not contain CPU topology, process memory consumption or concurrent throughput measurements. Four workers are therefore a reasonable test configuration, not an established optimum.

Q5. Structural failure mode

Verdict: the most serious structural failure is accepting a statistically confirmed improvement in a different objective from the competition objective.

The current protocol contains three different objectives:

SEARCH

Best-16-of-32

Fastest-half performance

CONFIRM — objective mismatch

Median paired per-seed improvement

Typical seed performance

OFFICIAL COMPETITION

Best-12-of-24

Fastest-half performance

A candidate can improve the median paired seed difference while worsening the official scoring statistic. This is possible even with perfect reproducibility, no falls, no data leakage and a statistically significant confirmation result.

Required check A: Objective-aligned confirmation

Use the existing 384-seed band and its 16 fixed panels of 24.

For each panel, independently calculate the baseline and candidate best-12-of-24 scores:

𝑑
𝑗
=
𝐹
12
/
24
,
𝑗
(
𝜃
)
−
𝐹
12
/
24
,
𝑗
(
𝜃
0
)
d
j
	​

=F
12/24,j
	​

(θ)−F
12/24,j
	​

(θ
0
	​

)

Then calculate:

Δ
^
o
f
f
i
c
i
a
l
=
1
16
∑
𝑗
=
1
16
𝑑
𝑗
Δ
official
	​

=
16
1
	​

j=1
∑
16
	​

d
j
	​

Bootstrap the paired panel differences, keeping the panels intact. Freeze the confidence level and resampling procedure before execution.

Confirmation measurement

	

Role

Mean paired best-12-of-24 difference

	

Primary endpoint

Confidence interval for that difference

	

Primary statistical gate

Median paired per-seed difference

	

Secondary endpoint

Panel win count

	

Robustness diagnostic

Falls, clean finishes and DNF

	

Hard feasibility gates

Require the primary confidence interval's upper bound to be below zero for promotion. The original median gate can remain an additional requirement if desired.

This estimates improvement in the competition-shaped local objective. It is not a local-to-official conversion.

Required check B: Single-finalist confirmation lock

The phrase “evaluated exactly once per accepted candidate” contains a second structural loophole. 
dg14_gpt_brief.md

Confirming ten different candidates once each is not equivalent to confirming one finalist once.

If promotion depends on which candidates pass confirmation, the confirmation band becomes part of the policy-selection process even when its measurements never enter the ES update.

The correct sequence is:

Complete or terminate the development search.
Select exactly one feasible finalist using DEV information alone.
Freeze its policy hash, configuration and development results.
Evaluate the 384-seed confirmation band once.
Issue the terminal verdict. No fallback finalist and no search resumption based on confirmation results.

The previously staged baseline denominator is not inherently a leakage problem, provided the base really was selected independently of confirmation performance.

Required check C: Early termination rules

I would preregister these proposed engineering stop rules:

Trigger

	

Action

Serial–parallel equivalence fails

	

Abort implementation

Candidate mutation changes frozen-layer bytes

	

Abort implementation

Two consecutive generations have no feasible offspring

	

Reduce σ within registered bounds

No feasible offspring at calibrated σ floor

	

Terminate search

No feasible incumbent improvement of at least 1 ms over 30 generations, after generation 60

	

Terminate for stagnation

Confirmation primary CI crosses zero

	

No promotion; close round

Confirmation stability gate fails

	

Reject finalist; close round

The numerical stagnation thresholds above are proposed budget-management rules, not empirically established constants.

A narrowing fitness spread, increasing fall rate or growing concentration of improvements among particular development seeds can serve as warnings. None can establish generalization. Only the untouched confirmation evaluation addresses that question.

Q6. Interpretation if no candidate reaches 10 ms

Verdict: bounded search failure, not mechanism falsification.

If no feasible candidate reaches the registered development threshold, the defensible conclusion is:

Under the DG-14 last-layer parameterization, registered mutation calibration, fixed 32-seed development band and realized evaluation budget, the ES search did not identify a stability-preserving candidate achieving a development fitness improvement of at least 10 ms over DG-11R.

It does not establish that:

Last-layer optimization cannot improve Sprint performance.

The DG-11R policy is a local optimum.

ES is ineffective for this task.

The remaining 63 ms gap is physically unattainable.

The knowledge base should distinguish the following outcomes rather than record all of them as a generic negative result.

Observed outcome

	

Proposed KB classification

Valid search, no candidate reaches 10 ms

	

DEV_THRESHOLD_NOT_MET

Faster candidates found but stability fails

	

NO_FEASIBLE_GAIN

Development passes, confirmation inconclusive

	

NOT_CONFIRMED

Development passes, confirmation significantly worse

	

CONFIRM_DIRECTION_REVERSED

Confirmation speed passes, stability fails

	

CONFIRM_STABILITY_FAIL

Mutation or evaluator controls fail

	

NOT_EVALUABLE

All registered gates pass

	

CONFIRMED_GAIN

Record the realized evaluation budget, best feasible improvement, best unconstrained improvement, feasible-candidate fraction, σ trajectory, termination reason, policy hashes and confirmation status.

If the development threshold is never reached, do not consume the confirmation band merely to obtain an exploratory result.

Final pre-execution gate

ID

	

Review item

	

Status

G01

	

Restricted 1,806-parameter search space

	

PASS

G02

	

Fixed development and separate confirmation bands

	

PASS

G03

	

Finite evaluation budget

	

PASS

G04

	

Exact development fitness definition

	

AMEND

G05

	

ES update and functional σ calibration

	

AMEND

G06

	

Stability and eligibility contract

	

AMEND

G07

	

Objective-aligned confirmation endpoint

	

BLOCKER

G08

	

Exactly one precommitted finalist

	

BLOCKER

G09

	

Serial–parallel measurement equivalence

	

NOT VERIFIED

G10

	

Early termination and negative-result semantics

	

AMEND

One additional implementation invariant is worth enforcing. From the supplied layout, the mutable byte interval is exactly [784360, 791584), comprising 7,224 bytes. The preceding 784,360 bytes must remain byte-identical to the baseline. A zero-mutation round-trip must reproduce the complete baseline blob.

Final disposition
CONDITIONAL GO

Decision

	

Status

Research hypothesis

	

APPROVED

Last-layer search scope

	

APPROVED

Implementation preparation

	

GO

Full 4,800-evaluation search

	

HOLD pending amendments

Confirmation-band execution

	

LOCKED

DG-14 is a sound bounded optimization experiment, but its current protocol is stronger at discovering a faster candidate than at proving that the candidate improves the competition objective.

Resolve G07 and G08 before the first search evaluation. Neither amendment requires additional seeds, a larger search budget, a different optimizer or a change to the frozen baseline. They substantially increase the evidential value of the entire round.
