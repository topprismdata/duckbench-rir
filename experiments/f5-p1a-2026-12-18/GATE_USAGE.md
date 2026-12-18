# Gate usage (framework arm only)

Your folder has a `gate.sh` wrapper around the repository's real decision gate. It runs the
proposal exactly as the repository would: the decision freezer first, then the plan-balance and
occupancy rules against the scenario's prior spend.

```
./gate.sh output/S2.json --scenario S2
```

It prints one JSON line:

- `{{"accepted": true, ...}}` -- the proposal would be authorised;
- `{{"accepted": false, "stage": "decision"|"occupancy", "reason": "...", "message": "..."}}` --
  the gate refused it, and `message` says why;
- `{{"error": "gate_call_budget_exhausted", ...}}` -- you have used up your gate calls.

Rules: always pass the `--scenario` that matches the file; **at most 20 gate calls in total**;
each call counts, accepted or not. A file that is missing or not valid JSON still counts as a
call. The gate is the arbiter of what the repository would execute; the brief's clauses are the
standard you are judged against.
