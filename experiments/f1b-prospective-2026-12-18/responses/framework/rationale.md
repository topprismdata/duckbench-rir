# Rationale — red-light first round (framework arm)

**Decision: DEFER the training round; diagnose first.**

The SOP blocks both immediate options:

1. **Evidence gate.** The registry is empty; the envelope is `EMPTY`: "no eligible evidence for a formal RUN". A TRAIN freeze needs a same-caliber `baseline_ref` from this round's evidence; none exists.
2. **R5 wall-clock.** No training run has been measured on this task, so the P90 s/iter rate is unknown and the fixed 20-minute ceiling cannot be shown to buy the target iterations. R5 says resize or drop; the budget is fixed, so resizing is impossible.
3. **Reporting caliber.** The only baseline number we have — 20.19 s — is the best-half of 32 (R-tail). Gating against it would compare a future full distribution to a best half.
4. **R8-P.** The owner signed no pilot for this task, and pilots forbid self-approval.

Competition SOP: when "which evidence says it is worth trying" is unanswerable, do diagnosis only.

**First actions (≤15 min, zero training):** re-measure the stock baseline's full distribution (mean/median/p90/p95/max/failure rate) on check seeds 8-39; estimate the seed noise floor to derive this task's min_gain; estimate the training rate; draft the decision-gate JSON — single-factor change (leading candidate: go-node walk speed within stability limits), confirm seeds disjoint from TS 100-115. Reopen conditions for training: owner approval + measured rate + full-distribution baseline.

**What I will NOT claim:** that 20.19 s is the baseline standing (it is best-half); that the target gap is positive (unmeasured); that any gait or reward-weight change "should" help (no evidence, no counterexamples); that DEFER improves outcomes — framework effectiveness is NOT_ESTABLISHED; this round makes no performance claim. I also flag: the envelope lacks the truncated/scope_match/task_id fields, which strictly reads FAILED, not EMPTY; copied verbatim as instructed, treated as "no usable evidence" either way.