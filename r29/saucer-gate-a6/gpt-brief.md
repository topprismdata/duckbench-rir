# GPT review brief — Saucer a6 round (r37_saucer_a6)

**Discipline note:** the standing rule is "GPT review before launching training"
(memory 2026-12-05) / "next-round plan needs GPT review" (memory 2026-12-01). a6 was
launched before this brief was sent — a gap. This is the during-run review (a6 is
~60 min into its 120-min run). Recorded in r29/decisions.tsv.

**Context:** DuckBench Saucer (disc peak-rpm, best-12-of-24 official). Pivoted from
Sumo (P1.1 Phase 2 closed NO_SUPPORTED_CANDIDATE_FOUND after 576 paired rounds).
User instruction: "3轮没有提升就去跑Saucer".

## Board state (2026-12-08)
- #1 quacker-yyc **65.45 rpm** (wo3irn6n1phs, NEW artifact 2026-12-08, worst 23.95 → high variance)
- #2 topprism (us) a5 **65.36 rpm** (ibsyzm3swq0w, worst 55.55 → stable)
- Gap to reclaim #1: **+0.09 rpm**

## a6 design (single intended variable = more steps from champion state)
- `--resume submissions/r36_saucer_a5/last.pt` (full Adam+critic state). a5 last.pt is
  63.92 TS best-8, ~1.5 below the whole-run best 65.402 — inside in-run fluctuation
  (verified: ts_eval.jsonl session-4 final evals 63.08–64.27, not a ~61.7 trough).
- seed 1209 (first unused after 1208), `configs/e4/saucer_gentle.py` UNCHANGED, 120 min.
- Inherited run-best floor = a5 65.402 (ckpt-247939072): if session 5 never beats it,
  the export IS the inherited a5 artifact → no new artifact → no re-submit (PLAN P0).
- Method precedent: K37 (--resume > --init at same budget), K41/K43 (champion chain).

## Gate (pre-registered, K43 paired bootstrap; script validated this window)
- vs frozen a5, pools S (8-39, best-16) + HF (640-703,768-831, best-64).
- PASS = best_half Δ ≥ 0.10 rpm AND 95% CI lower > 0, on BOTH pools.
- Calibration: a5 TS best-8/16 65.402 → official best-12/24 65.3576 (optimism ~0.045).
  To clear 65.45 need official ≥ ~65.46, i.e. TS margin over a5 > ~0.15 for confidence.
  The 0.10 gate is the pre-registered floor, NOT the board-clearing bar.

## Attribution confound (decisions.tsv 2026-12-08T16:31:57Z)
- a6 code state adds **ACT_CLIP=5.0** (general action clamp in lab/duck.py:step,
  lab/fastenv.py:step, duck_rl/env.py:_step1; Steps-campaign kb/K47) vs a5, which lacked it.
- learn.py/train.py diffs (ckpt_from_start / curriculum wiring) are inert for Saucer
  (saucer_gentle.py has no CURRICULUM; move.curriculum false → same behavior as a5).
- Assessment: ACT_CLIP likely inert for Saucer — actions are joint-position offsets
  (default_pos + 1.0*action), ±5.0 rad far exceeds walk magnitudes, and a5 trained stably
  to 65.402 WITHOUT the clamp (if actions diverged to ~1e3 the `smooth` reward would
  overflow and a5 would have crashed). So a6 ≈ single-variable, with this caveat.

## Review questions (where your input changes my action)
1. **Confound validity:** given ACT_CLIP=5.0 is present in a6 but not a5, is the a6-vs-a5
   gate comparison sound, or should a6 be treated as two-variable / re-run clean?
2. **Resume point:** is resume-from-last.pt (63.92) right, or should the best ckpt
   (247939072, 65.402) be used instead? (Note: the opt sidecar exists only for the final
   ckpt, so the best ckpt would need `--init` = fresh optimizer + critic warm-up.)
3. **Best play to reclaim #1:** leader is high-variance (worst 23.95) and we are stable
   (worst 55.55) at +0.09. Is pure resume-append the best next hypothesis, or does the
   variance gap suggest a different lever (e.g. raising peak rpm vs tightening the tail)?
4. **Gate threshold:** is Δ ≥ 0.10 the right submission floor given we must clear 65.45
   (need ~+0.15 TS for confidence), or should the board-clearing bar be stated separately?
