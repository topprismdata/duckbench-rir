# Consult: our attribution framework for RL-policy improvements — can it be improved?

This is a methods consult, not a plan review. **You have web search and GitHub access - use
them.** Please search the literature and GitHub for existing work on this exact problem, then
compare it with what we do and tell us what to change. Do not answer from memory alone.

## 1. What we are doing (the framework as practised, with the numbers)

We compete on a public benchmark (DuckBench) with hidden evaluation seeds. Each challenge: a
simulated robot (MuJoCo/WASM) must finish a 2 m sprint; the board score is the **average of the best
12 of 24 hidden-seed runs** (a run that never finishes counts as 30 s). Our current best official
receipt: **2.233 s** (rank 4 of 12); the record is 2.17 s.

Our attribution machinery, as it stands:

**(a) An experiment ledger with evidence chains.** Every experiment is an `EXP` record; its runs are
`RUN`/`EV`/`RES` records; conclusions are `CLM` (supported) or `CEX` (refuted) records, joined by
typed edges. A validator enforces closure: a claim must cite evidence, a closed hypothesis must have a
`TESTED_BY` edge, an exclusion must carry a reason. Claims are never deleted - a refuted claim is
superseded by a `CEX` plus a `supersedes` edge. Counts are recomputed from the ledger by the checker.

**(b) A pre-registered protocol with gates, reviewed by an external LLM before the run.** Our latest
round (DG-14) had a protocol frozen before any budget was spent: search only the last layer of the
exported policy (1806 of 197896 parameters), development band = 32 fixed seeds, confirmation band =
384 seeds touched exactly once, acceptance = (a) dev improvement >= 10 ms AND (b) clean-finish count
not below baseline AND (c) one-shot confirmation showing a per-seed median improvement with a bootstrap
CI excluding zero. An LLM reviewed the protocol and returned "APPROVE WITH CONDITIONS" with a gate
table (G01-G10): two blockers (the confirmation endpoint must be the competition-shaped statistic;
exactly one precommitted finalist, confirmed once), four amendments (exact fitness definition; one
global mutation scale calibrated in effect space; stability as a hard feasibility constraint; early
termination and negative-result semantics), one "not verified" (serial/parallel measurement
equivalence - which then failed 3 of 6 repeats, so the search ran serially).

**(c) Effect-space mechanism readouts.** When an intervention wins, we look for a registered physical
readout, not just a clock number: for the current winner (halving the action-rate smoothness brake in
the reward), the readout is the trunk-attitude fundamental frequency (3.17 -> >= 3.30 Hz) with the
number of gait cycles to the line unchanged (7.3 cycles, +6.3 % cadence) - read from a replay of the
champion's public attempt, where "cadence is 1/time" for this gait family. Falls are reported next to
every clock number (424 vs 273 fall events over 384 seeds, 0 DNF on both sides).

**(d) Same-policy-byte local/offline calibration.** Because the board's metric is not reproducible
locally, we calibrate the local proxy against the official score using the *identical policy bytes*:
anchor policy A: local 2.2701 vs official 2.270 (-0.1 ms); candidate policy B: local 2.2318 vs
official 2.233 (+1.2 ms) => no detectable bias, and the board's sampling sd (4.7 ms) is reported so
nobody reads "no bias" as "exactly zero". We also had to correct ourselves once: a pooled statistic
(the 12 fastest of all 384 seeds) read 20-26 ms optimistic and is now banned for conversion.

**(e) External counterfactuals from public attempts.** The current #1 and #2 are other people; their
attempts are public (a JSON record plus signed per-seed trajectory files). We decode them and compare
segment by segment (time-to-line splits, per-seed fall distributions) to locate where our time is
missing.

**(f) A lever map.** For each event: levers already tested and refuted (with the decisive record),
levers already tested and effective, and open levers with a quantified anchor.

## 2. Where the framework hurts (the problems we actually hit)

1. **Attribution is confounded by budget, not just by intervention.** Our r48 -> DG-11R pair changed
   the intervention (smoothness brake 0.1 -> 0.05) *and* the budget (29.2 M training steps / 30.3 min ->
   59.4 M steps / 60.4 min). The -38 ms cannot be split between "the recipe" and "twice the
   continuation"; the nearest control is a different recipe at a different budget. We have no pure
   single-variable control. How should a campaign like ours be *designed* so that a mechanism claim is
   single-variable by construction?
2. **Three different objectives in one chain.** The search objective (best-16 of 32 dev seeds), the
   confirmation objective (median paired per-seed difference) and the board's objective (best-12 of 24
   hidden-seed runs) are different statistics; a candidate can improve the median while worsening the
   board's statistic. We only fixed this after an external review flagged it (the panel-shaped paired
   difference became the primary endpoint). Is there a principled hierarchy for choosing the objective
   at each stage, and a known way to avoid the mismatch rather than patching it after the fact?
3. **Mechanism vs objective artifact.** The campaign's own conclusion (K68/K69) is that the export sits
   in a *local basin* whose boundary is the reward's own shape, so "the lever works" and "the lever is
   the mechanism" are different claims; one intervention (a smoothness brake cut) buys speed by making
   the policy worse-conditioned in ways that show up as more falls. How do published methods decide
   "the intervention changed the behaviour" versus "the intervention exploited the objective's blind
   spot"? What is the right family of readouts for a legged-locomotion policy?
4. **Stability is not in the objective.** Faster is better on the board, but our best policy falls more
   (424 vs 273 fall events). The official server voids unstable runs regardless of score. Our search
   treats stability as a hard feasibility constraint against a frozen baseline, which on a 32-seed dev
   band with a fragile baseline (only 10 of 32 seeds finish without a fall) starves the update 12-18
   of 32 candidates per generation. Is there a better formulation - a constrained MDP / Lagrangian /
   risk-sensitive objective, or a distributional one?
5. **Local proxy vs board metric.** We calibrate with two anchors and report "no detectable bias"
   because the board's own sampling sd (4.7 ms) is larger than the offsets. Is there a better way to
   claim local/offline agreement for a best-K-of-N board metric, and a standard way to report the
   resulting uncertainty?
6. **Causal language without a counterfactual.** Our claims are "the intervention caused X ms" with
   paired seeds and a bootstrap CI, but the treatment (a reward reweighting) is applied at training
   time and the counterfactual is a different training run - so we are comparing two noisy draws of a
   stochastic training process, not two arms of a randomized experiment. What would a rigorous
   treatment look like given a fixed training budget and fixed seeds? (paired seeds, common random
   numbers, multiple training seeds, etc.)
7. **Small-n everything.** 24-384 evaluation seeds, 32 dev seeds, a handful of training runs per
   configuration, and an effect we need to resolve at ~10-60 ms. Our MDE reasoning is ad hoc.

## 3. What we want from you

1. **Search** the literature (RL/robotics policy improvement and attribution, sim-to-real, reward
   shaping side effects, ablating/identifying causal contributions in RL, best-K-of-N evaluation
   statistics, safety/robustness constraints in RL, deep policy search / ES in high dimensions) and
   **GitHub** (tools and harnesses that do policy evaluation, counterfactual or ablation studies,
   ES/CEM implementations with the pitfalls, experiment-tracking / claim-evidence systems). Name
   concrete papers, tools and repositories, and say which of our problems each addresses.
   **Citation requirement (mandatory):** for every citation give an exact, resolvable identifier -
   the full title + venue/year + arXiv id or DOI for a paper, or the GitHub `owner/repo` plus a
   tag or commit for a repository. Label anything you could not actually find through search as
   `UNVERIFIED (from memory)`. We run every citation list through our own verifier
   (`scripts/kb/verify_citations.py`, policy DEC:KB-POLICY-01), so a citation we cannot resolve is
   discarded - an `UNVERIFIED` label costs nothing, an invented identifier costs the entry.
2. **Judge our framework** against that literature: what does it get right that we should keep, what is
   missing, and what is idiosyncratic to this benchmark that does not generalise.
3. **Propose a concrete improved framework** for attributing an improvement to a mechanism under
   (i) a stochastic training process, (ii) a best-K-of-N board metric, (iii) a stability constraint
   the board does not score, and (iv) a few seeds per configuration. We want gates, controls,
   statistics and record-keeping rules - not a philosophy.
4. **Say what to change now** (this round, with one search running and a few hours of budget) versus
   what to change for the next round, and what to change never.
5. **Flag anything in our current claims that a referee would call an overclaim** - we would rather
   weaken a claim than defend it later.

Everything about our own numbers above is measured by us and re-derivable from our evidence packages;
your job is the comparison and the proposal, not to re-verify our arithmetic.
