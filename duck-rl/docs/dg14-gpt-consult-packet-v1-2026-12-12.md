# DG-14 review brief — black-box search over the exported Sprint policy's last layer

## 1. Where the campaign stands (measured, all from the repo's own artefacts)

- Event: DuckBench **Sprint v6** (2 m race, 14-joint Microduck biped, finish = `torso_reach >= 4.5 m`).
- Our best official receipt: **2.233 s** (attempt `hxzlzqhcks5n`, 24/24 finished, worst 2.282, rank **4 of 12**).
  The same policy bytes score **2.2318** on a local 384-seed panel shaped exactly like the official
  metric (16 panels × mean of each panel's best-12-of-24). An anchor run with the *identical* r48
  policy bytes scored 2.2701 locally and 2.270 officially ⇒ **no detectable local→official bias**
  (one official score is a single 24-seed panel, sampling sd ≈ 4.7 ms, so smaller offsets are
  unresolvable — not "zero").
- Record holder: **2.17 s** (@quacker-yyc). Gap to #1: **63 ms**. #3 is 2.22 s (+13 ms to pass).
- The previous accepted step (DG-11R, "cut the existing action-rate brake" `w_smooth 0.1 → 0.05`,
  MLX on Apple Silicon, 60 min, r48 warm start) is worth **−38 ms per-seed median**
  (bootstrap CI over chunks [−41.0, −35.6] ms, 16/16 panels improved, 376/384 seeds faster) —
  but it also raised the fall count (424 vs 273 fall events over 384 seeds; 0 DNF either side).
- Explicitly falsified / not queued: reward rebalancing on the same basin, fixed feed grafts (OOD
  command), multi-phase splits without a trained entry, LR/INIT_STD/scratch sweeps, donor moves
  from the move library (best library move 4.500 s), `w_head` ablation (the term is 0.06 % of the
  positives), vx command cap (the race runs at 2.4–2.5 m/s under a 0.19 command).
- So the *one* remaining lever with a quantified anchor is a **direct search on the policy's own
  output layer**, which is what DG-14 is.

## 2. What DG-14 is (registered in-repo BEFORE any search)

Source: `docs/decisions/2026-12-11-sprint-post-A3-gates.md`, appendix 5 (2026-12-12), which itself
quotes an external Gemini report. The protocol, verbatim in substance:

- **Scope**: search **only the last layer + its bias** of `duck-mlp/1`
  (128×14 weights + 14 biases = **1 806 parameters** of 197 896 in the blob). Full-net ES is out of scope.
- **DEV band = seeds 32–63 (32 seeds)** — the only seeds the search may ever see. Fixed set, reused for
  every candidate (common random numbers). `simulate` is deterministic per seed, so the failure mode
  is **not** evaluation noise but **selection bias on the dev band**; the held-out band is the only defence.
- **CONFIRM band = seeds 472–855 (384 seeds)** — the already-staged baseline denominator. Untouched by
  the search; **evaluated exactly once per accepted candidate**, same machine, paired per seed
  (per-seed median difference + bootstrap CI over chunks). A CI crossing 0 = no evidence.
- **Third band 856–879** reserved for the in-loop evals, so the three never overlap.
- **Acceptance**: promote only if (a) dev best-12 improves by ≥ 10 ms, (b) clean-finish count does not
  drop below the baseline's on the same seeds, and (c) the one-shot confirm shows a per-seed median
  improvement with CI excluding 0. Any candidate whose fitness rises while its fall count rises is
  **rejected outright** (an unstable run is voided server-side regardless of score).
- **Budget**: population 32 × 150 generations = **4 800 dev evaluations** ≈ 2.7 h of panel time;
  run only when the CPU arms are done so panel calls and training never contend on the same cores.
  (The CPU/CUDA arms of the previous round are now finished, so the precondition is met.)

## 3. Implementation I intend to build (the things I want challenged)

1. **Mutation space.** The exported policy is a flat little-endian float32 blob (791 584 B = 197 896
   params) plus `policy.mlp.json` describing the layout; the last layer sits at
   `weight_offset=196090` (1792 values, `out_major`) and `bias_offset=197882` (14 values).
   The search writes candidate blobs and re-uses the same `strategy.json`/`program.json`.
   The base policy is the **DG-11R export** (`mv_1eb43cdeffba`, the one that scored 2.233 officially).
2. **Fitness on the dev band.** The official metric is *best-12-of-24 finish time*. The protocol says
   "dev best-12 improves by ≥ 10 ms" but the dev band has 32 seeds, so the statistic must be pinned:
   candidate readings are (a) best-12-of-32 (literal), (b) best-16-of-32 (same 50 % fraction as the
   official), (c) mean-of-32.
3. **ES variant.** (μ+λ) with antithetic pairs, rank-based update on the 1 806 coordinates, per-coordinate
   Gaussian mutation with an adaptive σ. The open question is the σ scale: a large perturbation of the
   output layer destroys the gait (falls), a tiny one is a no-op. The natural scale is the per-coordinate
   standard deviation of the base weights/biases, but the *effect* on the joint targets is what matters.
4. **Falls.** Fitness is simulated finish time; a candidate that falls more than the baseline must be
   rejected outright, so the fall count has to enter the selection (reject / rank penalty / veto).
5. **Wall clock.** One dev evaluation = one CLI call over 32 seeds (≈2.7 s of simulation) plus node
   startup (≈1–2 s). Serial ≈ 4 h; the protocol's 2.7 h estimate is in that range. The fitness is
   *simulated* time (deterministic per seed, proved by a control that reproduced the base policy
   bit-for-bit), so running several CLI calls in parallel does not perturb the measurement — only the
   wall clock. Is that reasoning safe, or is there any hidden state (wasm warm-up, seed scheduling)
   that makes concurrent evaluations non-identical to serial ones?
6. **Early stop / early warning.** The protocol has no stop rule. A search that gains on 32 seeds can be
   pure selection bias; what observable (fall trend, per-generation fitness spread, dev-vs-confirm gap
   after the one-shot confirm) should abort the round instead of burning the remaining budget?

## 4. Questions for you (answer each, briefly and concretely)

- Q1. Which dev-band fitness statistic (a/b/c above) do you recommend, and why? Give the bias/variance
  argument for a 32-seed dev band with a 150-generation search, and whether 10 ms is a meaningful
  threshold under that statistic.
- Q2. Is the ES update rule you would choose (μ+λ, antithetic, rank-based) different from mine, and
  does the σ schedule need a floor/ceiling tied to something measurable (e.g. the base layer's own
  scale, or the action-space clipping) rather than to my intuition?
- Q3. How should the fall count enter the selection, given that the official server voids unstable runs
  regardless of score?
- Q4. Is parallelising the CLI calls measurement-safe, and how many workers?
- Q5. What is the *structural* way this round can fail even if everything is executed as written
  (i.e. the failure mode that is not "the search just found nothing")? Name the check that would
  catch it.
- Q6. If the round ends with no candidate reaching the 10 ms dev threshold, what is the honest
  conclusion for the event, and what (if anything) should be registered in the knowledge base?

## 5. Constraints I am holding (so you can judge the design against them)

- No result is reported without a same-machine, same-seed paired comparison; the board's own statistic
  (best-K-of-N) is never used for local→official conversion (it read 20–26 ms optimistic once).
- A CI crossing zero is "no evidence", not "mechanism refuted".
- The confirm band is evaluated **once** per promoted candidate; the search never sees it.
- The search starts from a fixed base policy (the DG-11R export) that was already frozen, already
  submitted and already scored on the confirm band — so no confirm-band information leaks into the
  choice of the base.
- Fall counts are reported next to every clock number.
