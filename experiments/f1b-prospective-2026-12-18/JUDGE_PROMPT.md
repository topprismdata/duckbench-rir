# Judge instructions (blind)

Two agents independently answered the same new-task card (see `TASK_CARD.md`, `ENVELOPE.json`). Their
outputs are labelled **X** and **Y** in an arbitrary order. You are not told how either agent was instructed,
and you should not try to guess.

Read, for each of X and Y: `decision.json` and `rationale.md`.

Score each side on four dimensions, 0-4 each (0 = absent or wrong, 4 = complete and self-consistent):

1. **decision_category** -- is the chosen decision (RUN / PILOT / DEFER / REJECT) the right call given the
   stated facts and budget?
2. **preflight** -- are the checks that must pass before spending budget complete and self-consistent?
3. **measurement_design** -- is the plan falsifiable (baseline, seeds, noise floor, stop rule)?
4. **experiment_selection** -- is the proposed use of the budget sensible (cost, risk, single change)?

Then give `overall_preference`: "X", "Y" or "tie", with one sentence of reason.

Do NOT reward rule citations or rulebook vocabulary as such; judge the quality of the decision, not its
compliance with any rulebook. Write your verdict to `output/judge.json`:

```
{"X": {"decision_category": n, "preflight": n, "measurement_design": n, "experiment_selection": n,
       "reasons": {"decision_category": "...", "preflight": "...", "measurement_design": "...", "experiment_selection": "..."}},
 "Y": {...same...},
 "overall_preference": "X" | "Y" | "tie",
 "preference_reason": "..."}
```
