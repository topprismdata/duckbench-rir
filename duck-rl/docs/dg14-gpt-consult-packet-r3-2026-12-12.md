# DG-14 review round 3 — three corrections and the live state

Round 2 (raw verdict in `kb/external/gpt-dg14-review-r2.raw.md`) returned APPROVE WITH CONDITIONS
per question: Q1 retain the frozen-baseline feasibility constraint, Q2 complete the bounded experiment
without assuming a gain, Q3 the confirmation band must be fresh, Q4 a negative result is
SEARCH_NEGATIVE_AT_BUDGET, Q5 the arm settlement is PASS_SCOPED. This round carries the corrections
that came out of applying R2 and a second look at the data, plus the live state of the search.

## 1. Correction A — Q5 needs the step budget, which the R2 packet omitted

The R2 packet asked "is the arm settlement about those 60-minute arms, the box as a training host, or
the recipe?" without the training budgets, so the question could not be answered as asked. The
measured budgets:

| policy | learner | wall clock | steps | sps |
|---|---|---|---|---|
| r48 baseline export (the denominator) | MLX (Mac) | 30.32 min | **29,179,904** | 17,488 |
| DG-11R export (the only policy beating the baseline) | MLX (Mac) | 60.37 min | **59,367,424** | 18,023 |
| tw_ctl (rsl_rl CPU, r48 recipe, seed 1201) | CPU | 60 min | **17,453,568** | 3,083 |
| tw_cand (CPU, w_smooth 0.05) | CPU | 60 min | **17,267,712** | 2,611 |
| tw_zero (CPU, w_smooth 0.0) | CPU | 60 min | **17,424,384** | 4,780 |
| tw_ctl_s1202 (CPU, r48 recipe, seed 1202) | CPU | 60 min | **10,256,384** | 5,910 |
| cu_ctl (rsl_rl CUDA, r48 recipe, seed 1201) | CUDA | 60 min | **19,169,280** | 8,279 |
| cu_cand (CUDA, w_smooth 0.05) | CUDA | 60 min | **31,375,360** | 12,127 |
| cu_zero (CUDA, w_smooth 0.0) | CUDA | 60 min | **31,973,376** | 14,868 |
| cu_ctl_s1202 (CUDA, r48 recipe, seed 1202) | CUDA | 60 min | **15,220,736** | 9,263 |

At equal wall clock the box arms trained **1.9x-5.8x fewer steps** than the Mac; the highest-step box
arm (`cu_zero`, 32.0 M) is step-comparable to the r48 baseline export (29.2 M in 30 min) and is still
**+2.6 ms [+2.3, +7.5]** worse. Host vs learner (rsl_rl CPU/CUDA vs Apple MLX) vs recipe
(w_smooth 0.0 / 0.05 vs the baseline's 0.1) is **not separable** by these data.

**Q5 (re-asked).** Given the step budget, what exact sentence should the knowledge base carry? Please
give the wording you would register, and say whether any narrower reading is still supported (for
example: "at equal wall clock and comparable step count, the box's best 60-minute arm is 2.6 ms slower
than the 30-minute Mac baseline" - is that supportable, or does it still need a caveat?).

## 2. Correction B — the fresh confirmation band: 880-1263 was not fresh

Your Q3 verdict was BLOCKED with "allocate a fresh, untouched confirmation band". I then found that my
first candidate band **880-1263 was not untouched**: the training bank
`duck-rl/banks/a2drv-r48-bank.json` uses **256 seeds, 1000-1255**, which sits inside it.

The campaign's **used-seed union** (computed from the recorded bands and the bank):

| range | source |
|---|---|
| 0-7 | practice seeds (the official runs use "24 seeds beyond the 8 practice seeds") |
| 8-39 | the in-loop TS eval band |
| 100-123 | some arms' in-loop eval seeds |
| 72-871 | the historical eval pool - it **contains** the 472-855 confirmation band (read 22 times) and the **partly used** 856-871 "reserved" band |
| 1000-1255 | the 256 training-bank seeds |

= **1096 seeds**. The confirmation band is now **2000-2383** (384 seeds = 16 panels of 24), outside the
union; the CLI accepts it (`simulate --seeds 2000-2001` -> valid, 2/2 finished). The selection rule -
"the lowest contiguous 384-seed range above the union's maximum that the CLI accepts" - and the union
itself are frozen into the confirmation contract **before** any outcome is examined, and the tool refuses
a band that touches a used seed.

**Q3 (re-asked).** Does this satisfy your independence requirement, or does a contiguous block far
above the used range create a problem of its own (e.g. the simulator's behaviour drifting with seed
index, so that the band is "untouched" but not comparable to the earlier bands)? If the latter matters,
what would you require - a different construction, a comparability control against the historical band,
or something else?

## 3. Correction C — the DG-11R attribution is not one variable

The mechanism record for the 2.270 -> 2.233 step says "halving the action-rate smoothness brake
(w_smooth 0.1 -> 0.05) on the r48 warm start is worth -38 ms". The pair differs in **budget** as well:
r48's export is 29.2 M steps / 30.32 min, DG-11R is 59.4 M steps / 60.37 min - a doubled continuation.
The nearest 60-minute control is DG-10 (w_smooth 0.1 + lateral/slip penalties, -7 / -8 ms on the
official panel), which suggests the brake cut carries roughly 30 of the 38 ms, but **no pure 60-minute
w_smooth-0.1 control exists**.

**Q6.** How should the knowledge base state this attribution so that a later reader cannot read
"halving the brake alone bought 38 ms"? Give the exact wording, including how to label the DG-11R
contribution (the r48 -> DG-11R delta) versus the mechanism claim (the brake cut). And should the
knowledge base record the missing control as an OPEN item (a 60-minute w_smooth-0.1 arm that we have not
run)?

## 4. Live state of the search (status, not results)

Serial (the serial/parallel equivalence control failed 3 of 6 repeats - the CLI returns a subset of the
requested seeds while still reporting `valid: true` - so `--workers 1`), population 32 x 150
generations, best-16-of-32 fitness on seeds 32-63, hard feasibility gate against the frozen baseline,
sigma in [0.005, 0.09] with one global sigma, 120 s wall-clock bound per evaluation.

| gen | best fitness | median | feasible | sigma | evals | elapsed |
|---|---|---|---|---|---|---|
| 8 | 2.2413 | 2.2529 | 15/32 | 0.090 (cap) | 289 | 579 s |
| 9 | 2.2490 | 2.2622 | 12/32 | 0.090 (cap) | 321 | 643 s |
| 10 | 2.2526 | 2.2687 | 18/32 | 0.0765 | 353 | 709 s |
| 11 | 2.2386 | 2.2563 | 17/32 | 0.090 (cap) | 385 | 772 s |

Base on the dev band: **2.2287** (stability: 36 fall events, 22 seeds with a fall, 0 DNF, 10 clean
finishes of 32). So far **no candidate is faster than the base**, and the best candidate is ~10 ms
slower; the sigma adaptation keeps pushing to the 0.09 cap, where the ladder says the gait starts to
break (sigma 0.10 -> 1 DNF, 0.15 -> 25 DNF). ~1.6 h of the budget remains (150 generations).

**Q7.** Per your G10 (early termination and negative-result semantics): with the search this far from
the 10 ms screening threshold and the sigma pinned at the feasibility cliff, should we (a) run the
remaining budget to the end and register the outcome as SEARCH_NEGATIVE_AT_BUDGET, (b) stop early on a
pre-declared rule, or (c) something else? If (b), what exactly is the pre-declared rule - and is it
compatible with the one-finalist rule (a candidate that is stopped early is still a candidate)?
