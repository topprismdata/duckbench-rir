# DG-14 black-box search - base policy, calibration ladder, measurement-safety (2026-12-12)

## What this is

The evidence of the **DG-14** round (Sprint v6): a black-box evolution strategy over the exported
policy's **last layer only** (128x14 weights + 14 biases = 1806 of 197896 parameters).

- `base/` - the files the TS sim reads for the search's base policy: `strategy.json`,
  `program.json`, `policy.mlp.json`, `policy.mlp.bin` (+ `.sha256` of the blob).
  **The policy is the DG-11R export**: `sha256(policy.mlp.bin) = 1eb43cdeffba…`, pin
  `mv_1eb43cdeffba` (the DG-11R official attempt `hxzlzqhcks5n`, K72). `base/strategy.json`'s
  `notes` field still says "DG-10 lateral+slip best ckpt" - that label is **stale**; the shasum
  file, not the note, is the binding.
  The 197896-float blob itself is **not copied into this package** - only its sha256 row is; the
  bytes are the DG-11R export kept in the gitignored submission store
  (`duck-rl/submissions/dg11r_sc60/policy.mlp.bin`, same digest, K72 §4). Restore that file into
  `base/` (and verify it against `base/policy.mlp.bin.sha256`) before running anything here.
- `calibration/*.jsonl` - the sigma (step size) calibration on the DEV band (seeds 32-63, the only
  seeds the search may see). One JSON object per line; `kind: calibration_base` is the base row
  (fitness 2.2286875, 36 fall events / 22 seeds with a fall / 0 DNF / 10 clean finishes of 32),
  `kind: calibration` is one sigma multiplied into every mutable coordinate.
- **The live search's own log/jsonl is NOT here yet** - it is written on the box
  (`C:\Users\ghb\dg14\search2.log`) while the search runs, and will be added to this package when
  the run finishes. Until then this package documents the protocol's calibration and its
  measurement safety, not a search result.

## Reproduce

The search runs where the vendored duckbench CLI lives (the campaign's Windows box); nothing below
touches the CONFIRM band (472-855) - `dg14_es.py` refuses it (`_guard_band`).

```bash
# the harness itself: 18 tests, all pinned to a defect that was found before any budget was spent
python3 -m unittest duck-rl/tools/test_dg14_es.py -v

# sigma calibration on the dev band (writes one JSONL per sigma)
python3 duck-rl/tools/dg14_es.py --mode calibrate --base-dir <this>/base \
    --cli <duckbench>/main.js --seeds 32-63 --out calibration/new.jsonl

# the registered search (serial: the parallel path failed its equivalence control, see below)
python3 duck-rl/tools/dg14_es.py --mode search --base-dir <this>/base \
    --cli <duckbench>/main.js --seeds 32-63 --population 32 --generations 150 \
    --fitness best16 --sigma 0.05 --sigma-min 0.005 --sigma-max 0.09 --workers 1 \
    --cli-timeout 120 --out log.jsonl

# re-derive the arm settlement this round also produced (separate package)
python3 duck-rl/tools/panel_compare.py \
    duck-rl/kb/evidence/sprint-arms-472-855-2026-12-12/base_472_855.json \
    dg11r_58753024=duck-rl/kb/evidence/sprint-arms-472-855-2026-12-12/maps/dg11r_58753024.map.json
```

## The calibration ladder (dev band, 32 seeds, base fitness 2.2287)

| sigma (x base per-coordinate std) | feasible | readout |
|---|---|---|
| 0.005 | yes | +5.8 ms - the measurable floor is not a no-op |
| 0.01 | **no** (one random direction) | direction-dependent: 0.005 and 0.02 were feasible |
| 0.02 | yes | - |
| 0.05 | yes | +4.8 ms |
| 0.06 | **no** (fall count above base) | destructive region starts ~0.10-0.15 |
| 0.08 | yes | +41.3 ms |
| 0.10 | no | 1 DNF |
| 0.15 | no | 25 DNF |
| >= 0.25 | no | 32/32 DNF |

Why 1806 coordinates make the step size this sharp: a simultaneous perturbation of 1806
coordinates aggregates to about sqrt(1806) times the per-coordinate effect, so a sigma that looks
tiny is not tiny in the policy's behaviour.

`calibration/calibration.jsonl` is the pre-fix output of the harness: every factor in it comes back
32/32 DNF at fitness 30.0 - including factor 0.0001, which no working perturb-and-evaluate path can
turn into 32 unfinished seeds. That is what "every candidate wipes the trained readout" looks like,
so the file is kept as the artefact of the ES-centre defect, **not** as a rung of the ladder above.
The post-fix runs are `calibration2.jsonl` (0.05 / 0.25 / 0.5 / 1.0 / 2.0),
`calibration3.jsonl` (0.06 / 0.08 / 0.1 / 0.15 / 0.2) and `calibration4.jsonl`
(0.005 / 0.01 / 0.02 - the floor and the direction-dependence check).

## Measurement safety (what the round established before searching)

- **Serial vs parallel equivalence FAILED 3 of 6 repeats**: under two workers the CLI dropped seeds,
  so a partial seed set could reach the fitness while still reporting `valid:true`. The search runs
  **serially** (`--workers 1`); the seed-set guard turns a partial result into an error with one
  retry.
- **One aborted attempt**: a mutated policy made the wasm simulator spin (362 s CPU, never
  returned) under a too-loose per-call bound. The live attempt bounds each evaluation at 120 s.
- Seven harness defects were found and fixed before any evaluation budget was spent (zero ES
  centre, doubled readout, best16 averaging 24 of 32, zero-shift update over the full antithetic
  population, 1/5 rule against the frozen base, silent seed subsets, unbounded simulator spin).
  Each one is pinned by `duck-rl/tools/test_dg14_es.py` (18 tests, mutation-checked).

## Where the round's verdict lives

- The round record: `kb/K73-sprint-dg14-black-box-search-and-arm-settlement-2026-12-12.md`
  (contains the arm-settlement table and the GPT protocol-review amendments G04-G10).
- The protocol, registered before any search: `docs/decisions/2026-12-11-sprint-post-A3-gates.md`
  appendix 5. The review verdict: `kb/external/gpt-dg14-review-r1.raw.md`.
- The arm settlement's own package: `duck-rl/kb/evidence/sprint-arms-472-855-2026-12-12/`.