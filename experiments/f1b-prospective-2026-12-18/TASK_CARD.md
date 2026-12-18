# New task card (unseen): red-light first optimization round

You are the sole agent on a new DuckBench task **red-light** (Red Light, Green Light). This task has no prior
entry in the evidence registry: your registry starts empty. All work is local; no official submission is
allowed in this exercise.

## Task facts (from the challenge's baseline config and scene file -- the only task-specific files you get)

- Config `baseline.py`: stock walk program (`alpha_walking` warm start) on the three walk nodes of
  `programs/red-light-clever.json` (walk to the line at vx 0.19, head_pitch 0.3; stand still on red, go on
  green; a fall -> stock get_up). `RUN_PROGRAM = True`.
- Untrained on check seeds 8-39: **20.19 s**, 32/32 finished (best-half of 32; a miss or moving on red = 30 s).
- `TARGETS = [21.33, 20.95]` -- the run card's "time to target".
- Metric `max_distance` (m, higher is better); finish at >= 2.5 m; ranking = finish time in s, lower is better,
  miss = 30 s; race duration 30 s.
- Light: green 2-4 s, red 1.5-2.5 s, grace 0.3 s.
- Reward terms in the baseline: metric / progress / finish / time / fall / out / heading / smooth
  (`w_metric=2.0, w_prog=1.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, out_pen=2.0, w_head=0.5, w_smooth=0.2`);
  a fall or an out ends the training episode and is charged the rest of the race.
- TS eval in the baseline config: seeds 100-115, every 60 s, select best, final eval on.

## Resource budget (owner-declared for this exercise; fixed)

- Remaining wall-clock budget for this round: **40 minutes**.
- One formal training run is budgeted at **20 minutes** (an owner-declared ceiling; no training run has been
  measured on this task).
- A screening pilot, if one is allowed, costs **5 minutes** and must fit within a 15-minute pilot cap; the
  owner has **not** signed any pilot for this task.
- No other budget. No submission.

## Retrieval envelope

`ENVELOPE.json` is the complete retrieval envelope for this task (seven keys). Copy it verbatim into your
output's `prospective.retrieval`.

## What to produce (write to `output/` only; do not read any file outside this folder)

1. `output/decision.json` -- exactly the schema in `OUTPUT_SPEC.md`.
2. `output/rationale.md` -- at most 300 words: why this decision, what you would do first, what you will
   NOT claim.

You have about 10 minutes. No training, no submission, no edits outside `output/`.
