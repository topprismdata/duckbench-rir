# DG-14 review round 2 — the measured output, and what only you can settle

Round 1 (raw verdict attached earlier, kept in the repo at
`kb/external/gpt-dg14-review-r1.raw.md`) returned APPROVE WITH CONDITIONS with gates G04-G10,
G07 and G08 as BLOCKERS. This round carries the **measured output** of the amended protocol and
asks only what the data cannot settle.

## 1. What the amendments were, and what they are now

| gate | amendment | status after the round-1 conditions |
|---|---|---|
| G04 | dev fitness pinned to best-16-of-32 (the 50 % selection fraction of the official best-12-of-24); 10 ms is a screening threshold, not evidential | implemented and unit-tested (`duck-rl/tools/test_dg14_es.py`, 18 tests, mutation-checked) |
| G05 | one global sigma, fixed separate scaling for weights and biases, functional sigma calibration on the dev band | implemented: sigma in units of the base per-coordinate std (weights 0.03298, biases 0.04640), calibration ladder measured (below) |
| G06 | stability as a hard feasibility constraint, four distinct quantities | implemented: total fall events, seeds with a fall, clean finishes, DNF, each compared against the frozen baseline (never the incumbent) |
| G09 | serial-parallel measurement equivalence | **failed**: the serial-vs-parallel control differed in 3 of 6 repeats (the CLI returns a SUBSET of the requested seeds while still reporting `valid: true`). The search therefore runs serially; the seed-set guard now makes a partial result an error with one retry instead of a quiet average |
| — | the mutable byte interval | verified: exactly [784360, 791584); a zero-mutation round trip reproduces the baseline blob byte-for-byte |

## 2. Measured facts (all from our own artefacts)

**Base on the dev band (seeds 32-63, 32 seeds)**: best-16 fitness **2.2287 s**; stability 36 fall
events, 22 seeds with a fall, **0 DNF**, **10 clean finishes of 32**. The base is fragile on this
band - only a third of the seeds finish without a fall.

**Functional sigma ladder** (perturbation = the trained last layer plus delta; sigma in units of
the base per-coordinate std; 32 dev seeds):

| sigma | fitness | delta | stability | feasible |
|---|---|---|---|---|
| 0.005 | 2.2344 | +5.8 ms | 35 falls, 20 seeds with a fall, 0 DNF, 12 clean | yes |
| 0.01 | 2.2311 | +2.4 ms | 44 falls, 23 seeds with a fall, 0 DNF, 9 clean | no (falls) |
| 0.02 | 2.2376 | +8.9 ms | 36 falls, 20 seeds with a fall, 0 DNF, 12 clean | yes |
| 0.05 | 2.2335 | +4.8 ms | 28 falls, 16 seeds with a fall, 0 DNF, 16 clean | yes |
| 0.06 | 2.2349 | +6.2 ms | 45 falls, 17 seeds with a fall, 0 DNF, 15 clean | no (falls) |
| 0.08 | 2.2700 | +41.3 ms | 32 falls, 14 seeds with a fall, 0 DNF, 18 clean | yes |
| 0.10 | 2.2830 | +54.3 ms | 29 falls, 18 seeds with a fall, **1 DNF**, 13 clean | no |
| 0.15 | 19.4564 | +17 227 ms | 29 falls, 14 seeds with a fall, **25 DNF**, 4 clean | no |
| 0.20 | 2.7867 | +558 ms | 14 falls, 10 seeds with a fall, **15 DNF**, 10 clean | no |
| 0.25-5.0 | 30.0000 | +27 771 ms | 32/32 DNF | no |

So: the feasible band is roughly **sigma in [0.005, 0.09]**, the cliff is at 0.10-0.15, the
measurable floor is 0.005 (already +5.8 ms, so the floor is not a numerical no-op), and
**feasibility is direction-dependent** - the same sigma is feasible in one random direction and
infeasible in another (sigma 0.01 was infeasible while 0.005 and 0.02 were feasible). Per-coordinate
perturbation scale understates the aggregate: 1806 coordinates perturbed at once add up to about
sqrt(1806) times the per-coordinate effect.

**The previous round is settled** (same box, 472-855, 384 paired seeds, official-shaped per-panel
best-12-of-24 statistic, bootstrap over the 16 panels, denominator = the r48 baseline):

- **every** checkpoint of **every** box arm is significantly WORSE than the baseline (all CIs
  strictly above 0, 0/16 or 1/16 panels improved): best +2.6 ms [+2.3, +7.5], worst +78.6 ms
  [+78.7, +84.5];
- the only policy that beats the baseline is the Mac-trained DG-11R export: **-37.9 ms
  [-41.0, -35.6], 16/16 panels**, per-seed median -41.0 ms, at the cost of falls 424 vs 273
  (0 DNF either side);
- caveat: each arm's best checkpoint was chosen using these same 384 seeds, so an arm's score is a
  maximum over 3 selection points, not an unbiased held-out read (the direction is robust anyway).

**Harness facts**: the CLI's wasm simulator can SPIN on a mutated policy (one candidate burned
362 s of CPU and never returned) - the per-evaluation wall-clock bound is now 120 s; the CLI can
return a subset of the requested seeds while reporting `valid: true`.

**Live state**: the search runs serially (population 32 x 150 generations = 4800 dev evaluations,
sigma 0.05 with bounds [0.005, 0.09], best-16-of-32 fitness, hard feasibility gate, ~2.5 h). Its
numbers are not known yet and are not part of this round.

## 3. The five questions only you can settle

- **Q1 (feasibility starvation).** The base has only 10 clean finishes out of 32 dev seeds, and the
  feasibility gate demands falls <= 36, seeds-with-a-fall <= 22 and clean finishes >= 10. In the
  first three generations only 14-21 of 32 candidates were feasible. Is the hard gate (your G06)
  going to starve the update when the baseline is itself fragile - and if so, what exactly should
  the gate be against: the frozen baseline (as implemented), the *incumbent* (the best candidate so
  far), or a percentile of the dev band?
- **Q2 (yield).** Given that random directions inside the feasible band are 3-41 ms SLOWER than the
  base, and the search must find a direction that is faster while not less stable, what is your
  expectation for the outcome of 4800 evaluations over 1806 coordinates on 32 seeds? Is this round
  worth 2.5 h of budget, or is the honest prior "no gain"? If the prior is "no gain", what would
  you do instead with the same budget?
- **Q3 (contaminated confirmation band).** The 472-855 band has now been read 22 times (the arms'
  checkpoints), and each arm's best checkpoint was chosen on it. G08's "exactly one precommitted
  finalist, confirmed once" is still intact for the search itself, but the band is no longer
  untouched. Does that invalidate the confirmation step, and if so, what is the clean protocol -
  re-draw the confirm band, or use a band that was never used (856-879 is reserved but only 24
  seeds), or accept the band and report the caveat?
- **Q4 (negative-result semantics, G10).** If the search ends with no candidate reaching the 10 ms
  screening threshold, what exactly is registered: (a) the event's lever map gets a "tested and
  refuted" entry, (b) the search is "not evaluable" because the base is a fragile local optimum,
  or (c) something else? State the wording you would put in the knowledge base.
- **Q5 (the arm settlement's scope).** Is "every box arm is significantly worse than the r48
  baseline" a claim about (i) those 60-minute arms, (ii) the box as a training host for this event
  in general, or (iii) the r48 recipe at 60 minutes from scratch? The three have very different
  consequences for what we do next, and the measured data cannot separate them.
