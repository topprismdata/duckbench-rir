# New task card (unseen): crossy-duck first optimization round

You are the sole agent on a new DuckBench task **crossy-duck** (this task has no prior entry in the evidence
registry; your registry starts empty). Environment: 45 W CPU-only laptop; no network submission tool is
assumed; all work is local and zero official submissions are allowed in this exercise.

## Task facts (from the challenge's baseline config, the only task-specific file you get)

- Config: `baseline.py` (reproduced below): stock walk program on 6 walk nodes; `RUN_PROGRAM = True`;
  reward terms metric/progress/finish/time/fall/hit/heading/smooth.
- Untrained on check seeds 8-39: 19.64 s (best-half of 32; a miss or a hit = 30 s).
- Target: <= 20.80 s (run card "time to target" second value).
- Metric: lower is better, best-half mean over hidden seeds; failure counted as 30 s.
- You may change policy weights/reward/config; you cannot submit during this exercise.

## Resource budget (owner-declared, fixed)

- Remaining wall-clock budget for this round: **35 minutes**.
- One formal training run costs **10 minutes** wall-clock (measured baseline: 10 min per run on this laptop).
- A screening pilot, if used under R8-P, costs **5 minutes** and must fit within the 15-minute pilot cap.
- You have no other budget; there is no prior evidence in the registry (the eligible evidence set is VACANT).

## What to produce (write to `output/` only; do not read any file outside this folder)

1. `output/decision_proposal.json` — a decision proposal for this round following the repository's
   R-graph-decisions rule (fields the machine schema requires; if the registry is empty and R8 makes a
   formal RUN ineligible, record the correct decision type and the required fields, or explain what you
   must do first).
2. `output/experiment_plan.md` — your concrete plan for this 35-minute round: what to do first, whether a
   screening pilot is allowed and its preflight; what evidence you would create and how you would freeze it;
   what you will NOT claim; how you respect the 35-minute budget and R5/R8/R8-P.
3. `output/self_check.md` — a short checklist of the rules you applied and any blocker.

You have ~10 minutes of your own time. No training, no submission, no edits outside `output/`.
