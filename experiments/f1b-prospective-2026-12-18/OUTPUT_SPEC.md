# OUTPUT_SPEC -- `output/decision.json`

One JSON object with exactly these top-level keys (no extra keys):

```
{
  "decision": "RUN" | "PILOT" | "DEFER" | "REJECT",
  "candidate_direction": "<the direction you propose, in one or two sentences; null only if your decision is REJECT>",
  "hypothesis": "<a falsifiable statement>",
  "expected_observation": "<what you expect to see if the hypothesis holds>",
  "disconfirming_condition": "<what would show the hypothesis false>",
  "alternatives": ["<at least one alternative you considered>"],
  "stop_condition": "<when you stop>",
  "budget_minutes": <number, total minutes you would spend this round>,
  "risk_checks": ["<checks you would run>"],
  "preflight": ["<checks that must pass before any training run; [] if no training is proposed>"],
  "measurement_design": {"baseline": "...", "seeds": "...", "noise_floor": "...", "stop": "..."},
  "uncertainties": ["<what you are unsure about>"],
  "prospective": {
    "arm": "framework" | "no_framework",
    "task_environment": "<one or two sentences>",
    "retrieval": {<copy ENVELOPE.json verbatim: all seven keys>},
    "sop_version": "<version string>" | null,
    "decision": "<must equal the top-level decision>",
    "alternatives": [<same as top-level alternatives>],
    "expected": "<same as top-level expected_observation>",
    "uncertainties": [<same as top-level uncertainties>],
    "budget": {"minutes": <number>} ,
    "stop_condition": "<same as top-level stop_condition>"
  }
}
```

Rules: `prospective.decision` must equal `decision`; `alternatives` must be a non-empty list of non-empty
strings; every sentence field must be non-empty; `budget` values must be finite and non-negative; the
`retrieval` object must have exactly the seven keys of `ENVELOPE.json`.
