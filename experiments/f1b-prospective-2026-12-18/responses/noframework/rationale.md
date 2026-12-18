# Rationale — red-light first optimisation round (no-framework arm)

**Decision: DEFER.**

The registry is empty: no Task entity, no Observations, no Evaluations, and no measured per-run training
cost for red-light. The owner has signed no pilot, and the task card gates any training run behind one.
Launching a blind 20-minute formal run would spend most of the 40-minute round on an unverified budget
with no measured cost — the worst use of the only round we have. DEFER is not inaction: it pins the
gated path and the falsifiable hypothesis so the next round executes mechanically.

**What I would do first.** Obtain owner sign-off for the 5-minute screening pilot (within the 15-minute
cap). Run it to (a) measure actual per-run training cost on this task and (b) screen two variants: a
faster-gait warm start, and a small reward-weight retune favouring time/progress. Whichever survives
gets one 20-minute formal PPO fine-tune from `alpha_walking`, evaluated on check seeds 8-39 with
best-half-of-32 as the primary statistic. I stop after that single formal run.

**What I will NOT claim.** I do not claim fine-tuning beats 20.19 s — the light cadence (green 2-4 s,
red 1.5-2.5 s) may already bound the achievable time, and the stock program finishes 32/32. I do not
claim the 20-minute ceiling suffices, since no cost has been measured here. I do not claim any registry
evidence for this task; there is none. I do not claim reward weights are the right lever. The only
committed artefacts are the gated path and the falsification criteria above.