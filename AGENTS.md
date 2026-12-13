# Repository Guidelines

> How to train, submit, audit and reuse this repo. Start here if you reuse DuckBench — read [`AGENT_INSTRUCTIONS.md`](AGENT_INSTRUCTIONS.md) for *where the machine spec lives*, then this file for *how to move*.

**DuckBench competition work starts with [the competition SOP](sop-package/competition.md).**
Name the versioned task, measured gap, one change, control, minimum gain and stop condition before
spending compute. Report the decision/action IDs, evaluation and review evidence, or the exact
blocker. Never switch worktrees, reuse a confirmation panel for selection, or call the official
submission CLI to get around a refusal. No standing permission to train, consult externally or upload.

**DuckBench** = an RL kit to train a tiny duck robot's "moves" (PPO in a MuJoCo sim) for DuckBench *Challenges*, scored by the `duckbench` CLI's TS sim. Two halves: `duck-rl/` (train moves) + `duckbench-research-handoff/` (research methodology / papers / knowledge base).

---

## Project Overview

- **Goal**: train a neural policy (an MLP) that controls a 4-legged duck so it scores high on a DuckBench *Challenge* (Steps, Saucer, Sprint, Wheel, Sumo…). The duck walks / runs / spins / balances; a *program* (duckscript) decides its behaviour, the *policy* is trained to maximise the Challenge's metric.
- **Current standings**: Steps v4 **#1** (5.234 s, 24 hidden seeds). Saucer #4/9, Sprint #5/14, Wheel #5/7; Hurdles & Turntable offline; 6 duel Challenges rated. *(Leaderboard rank ≠ methodology proven — see the methodology papers' falsification protocol; rank is one Claim, "methodology works" is `NOT_ESTABLISHED`.)*
- **Working style**: evidence-first, state gates as `PASS / FAIL / INCONCLUSIVE / BLOCKED`, no silent partial results. A leaderboard rank and a methodology "Claim" are two separate books (R10 claim separation).

---

## Architecture & Data Flow

One training run converts a raw ebbed run into a submitted policy, end to end:

```
ebbed run JSON (mamas-brood-*, egg-run-*, seesaw-race-*, steps.json, …)
        │  raw per-episode rollout / state of the duck
        ▼
programs/*.json   (duck-program/1 | 2): nodes {walk|stand|…}, moves, guards (if: fallen → go: recover), meta
        │  the "duckscript" — the behaviour tree
        ▼
train.py --config configs/<challenge>/base.py
        │  sets CHALLENGE, PROGRAM, TRAINED_NODE, WARM_MLP, ENV, REWARD_PARAMS, reward(s, p), TS_EVAL;
        │  compiles the duckscript with the TS validator; trains PPO (rsl_rl) with an MLX learner
        ▼
submissions/<label>/submission.json  (duck-strategy/1):
        {format, challenge{id, version, world=sha256}, program, moves[{nodes, move: policy.mlp.json, pin}], notes, train{…}}
        + policy.mlp.json + policy.mlp.bin + policy.onnx (from tools/to_mlp.py)
        + last.pt + opt.pt (+ ckpt.pt = the exported checkpoint)
        │  written by train.py
        ▼
home/runs/<label>/ → log.jsonl, ts_eval.jsonl, stats.json, curve — and `duckbench view` (the checkpoint runs)
```

**train.py** (one command = one run):
1. loads the config (a Python file; knobs in `CONFIG_DOC`); compiles the duckscript with the TS validator for the config's Challenge (the trained node's params act as the sim runs them);
2. trains until `--minutes` / the budget deadline (re-read every iteration, minus a `--reserve-s` for the export) / SIGTERM; checkpoints every `--ckpt-every` env steps;
3. meanwhile scores the newest checkpoint in the TS sim (a *niced* background `TsEval`, `TS_EVAL` in the config or `--ts-*`; ~7 % slower while an eval runs), keeping the **best by the Challenge's rank key**: the *mean of the best half* of the seeds' natural results — a race Challenge's finish time (a miss = 30 s) or a score Challenge's metric (kit 1.14.0; a tie keeps the earlier checkpoint); a checkpoint eval is also saved as a local run in `HOME/checkpoint-runs` for `duckbench view` (marked `train.final` for the exported one);
4. writes the submission + `program.json` + `policy.mlp.json/.bin` (via `tools/to_mlp.py`) + `last.pt` / `opt.pt` / `ckpt.pt`;
5. prints as its last line the in-loop curve: `"Curve: first checkpoint <score> → best <score> at m:ss (P%); last third of the run: improved by <change> (<%>)"` — and (since 2026-11-02) the `start → trained` line and a `Mac is busy` line if the machine slowed 3×.

---

## Key Directories

| Path | Purpose |
|---|---|
| `duck-rl/` | The RL kit (this is where you work). Contains `train.py`, `duck_rl/`, `programs/`, `configs/`, `submissions/`, `lab/`, `pyproject.toml`, `uv.lock`, `duckbench-kit.json`, `make_bank.py`, `probe.py`. |
| `duck-rl/train.py` | The entry point. One command = one PPO run + a submission. Read its docstring for every knob. |
| `duck-rl/duck_rl/` | Source: `bridge, budget, busy, device, moves, provenance, status, rank`; `rollout`. |
| `duck-rl/lab/` | Learning internals: `learn.py`, `mlx_ppo.py`, `pool.py`, `fastenv.py`, `duck.py`, `spec.py`, `replay.py`. |
| `duck-rl/programs/` | The duckscript programs (`duck-program/1|2`): `saucer.json`, `sprint*.json`, `wheel*.json`, `sumo-*.json`, `steps.json`… |
| `duck-rl/configs/` | Race configs — `configs/<challenge>/base.py` (saucer, sprint, wheel, sumo, steps, …). Each sets the Challenge, program and reward. |
| `duck-rl/submissions/` | Frozen policies. Each label = a dir with `submission.json`, `program.json`, `policy.mlp.json`/`.bin`/`.onnx`, `last.pt`/`opt.pt`. |
| `duck-rl/tools/` | `to_mlp.py` — checkpoint → `policy.mlp.json`/`.bin`. |
| `scripts/` | `kb/` (knowledge base tooling), `rl/` (budget + lock), `diag/`, `wide/`, `sync.sh`. |
| `kb/` | Knowledge base: 57 entries `K01…K42+` (`COMPETITION-DESIGN`, `DIAG-SPRINT`, …) + `ontology/ontology.json` + `data/*.jsonl`. |
| `scripts/kb/` | `validate.py`, `query.py` (`support <id>`), `build.py`, `growth.py`, `verify_citations.py`, `test_gates.py`. |
| `papers/` | `methodology-sop.md`, `gpt-methodology-review.md`, `gpt_r1..r10_*`. |
| `duckbench-research-handoff/` | Research methodology handoff. |
| `sources/` | `dbcli` (the `duckbench` CLI at `node_modules/.bin/duckbench`), `microduck*`, `bam`, `mjlab`, `soccer-deepmind`. |
| `sop-package/` | The machine spec — `manifest` + `rules/*.yaml` (the spec of record; overrides this doc where they conflict). |
| release zips (`r0`…`r35`, `E4`/`E21`…) | Frozen experimental releases (R0–R6 archives). |

---

## Development Commands

First time (once): `cd duck-rl && uv sync` (run by `duckbench kit init`), then set `export DUCKBENCH_HOME=$PWD/../.duckbench-home`.

- **Train (one command = one run):** keep the required flags on the first line and list optionals separately below — inline `[...]` and a backslash before a comment break the shell. The concrete example below is copy-paste clean (`bash -n` passes); swap in your own Challenge / label / minutes. A controlled run also needs `--decision-id`, `--plan-id`, `--hypothesis-id` and `--seed` (see "The gate" below): the gate refuses a training without them.
```bash
# concrete, copy-paste example — one Saucer run; any configs/<challenge>/baseline.py works
cd duck-rl && export DUCKBENCH_HOME=$PWD/../.duckbench-home && .venv/bin/python train.py \
    --config configs/saucer/baseline.py \
    --label r36_saucer_a5 \
    --minutes 120 \
    --seed 1 \
    --decision-id DEC-EXAMPLE \
    --plan-id PLAN-EXAMPLE \
    --hypothesis-id H-EXAMPLE
```
**Optional flags** (real — `train.py --help` lists them and starts nothing / charges no budget):
- `--decision-id <id>` — **required for a controlled run** (see "The gate" below); the help text starts nothing
- `--plan-id <id>` / `--hypothesis-id <id>` — **required too**: the plan and the hypothesis the decision binds
- `--seed <n>` — recorded in `train.seed` (random per run in a player's kit; a controlled run must pass it, because a random default cannot be bound)
- `--model <path>` — the inference model the export stamps (`train.model`)
- `--device <id>` — the training machine (`train.device`)
- `--init  submissions/<label>/last.pt` — new run from those weights (fresh optimizer + std/critic)
- `--resume submissions/<label>/last.pt` — continue the run where an earlier one stopped (keeps optimizer + LR + curve span)
- `--ts-seeds "100-115"` — in-loop TS eval seeds (`config TS_EVAL['seeds']`)
- `--ts-every-s 50.0` — score checkpoints every N seconds (kit 1.8.1)
- `--ts-select {best,last}` — which checkpoint to export (default: `best`)
- `--no-ts-eval` — skip in-loop TS eval and submit the last weights
- `--ckpt-every 250000` — checkpoint (and TS-eval candidate) every N env steps
- `--learner {mlx,cpu}` — the PPO update (Apple-silicon MLX or CPU torch)
- `--nice 10` — CPU priority of the training
- `--set NODE=VALUE` — override a config knob after the config ran (e.g. `--set DESIRED_KL=0.01`)
- `--rollout {fast,stock}` — which rollout to use
- `--save-runs {improved,all,off}` — which checkpoint runs to keep (default: `improved`)
- `--reserve-s 25.0` — seconds kept before the budget deadline for the export
- `--detach` — run in the background (own session: `home/runs/<label>/train.log` + `train.pid`)

- `--minutes <n>` — wall-clock cap (the budget deadline caps this too). Keep distinct labels — `--label` becomes `submissions/<label>/` **and** `home/runs/<label>/`, and a same `label` ≠ the same run.

**The gate — a controlled training (`scripts/rl/train_gate.py`).** `duck-rl/train.py` is the
only entry point that trains, and it enforces the gate itself (not a wrapper, not a file hook).
The order is fixed, and a refusal starts nothing:

1. `--help` prints and exits 0: no budget record, no permit, nothing starts.
2. The **decision is verified and its single permit occupied** (the decision layer's `verify`,
   then the action store's `reserve`): *before* the budget record, *before* the old run
   directory moves aside, *before* the learner and *before* the site announcement.
   The run must also name `--plan-id` and `--hypothesis-id` (a frozen RUN binds both from its
   invocation), and its `--minutes` may not exceed the decision's `budget_minutes`.
3. The **effective check** compares the live run with the facts the decision bound — *before*
   the run directory moves and before the learner: the config's bytes and its `after_set()`
   values, the program's bytes, the Challenge and the eval Challenge, `--set` overrides, the
   init checkpoint and its `opt*.pt` sidecar (by content, never by name), the seed, the
   warm move, the cross-session best of a `--resume`, the export selection, the backend, and
   the minutes (a run may be shortened, never lengthened past the permit).

A refusal exits **3** (never 0: an exit code is not a success claim) and moves nothing. A
refusal *after* the permit was occupied keeps the accounting: the permit is settled honestly
(`VOID` when it is proven that nothing started), never rolled back. The permit's end state is
written **before** `os._exit` (a run that started owes a `PENDING_SETTLEMENT`). `--resume` and
a later `--init` are **new actions**: a new decision id, and the earlier segment settled first
(the store refuses a task that still owes a settlement). `--detach` occupies the permit once:
the child claims a single-use credential through a private pipe (never the command line, never
the environment) and re-verifies the decision by itself.

Freeze the invocation a decision must bind with
`python3.12 scripts/rl/train_gate.py invocation --config <cfg> --label <label> --plan-id <id>
--hypothesis-id <id> --seed <n> ...`
(it prints the JSON; it occupies nothing). Boundaries: the adapter only stops *identifiable*
direct uploads — it is not an endpoint sandbox, and no claim of global zero-bypass is made.

**Inspect / submit / rank** (CLI at `sources/dbcli/node_modules/.bin/duckbench`):
```bash
sources/dbcli/node_modules/.bin/duckbench leaderboard <challenge>
sources/dbcli/node_modules/.bin/duckbench view      # checkpoint runs from the TS sim (train.final = exported one)
```

**Formal submission — the controlled entry point** (`scripts/rl/submit.py`). A submission is a
*separate authorization use*: it needs a frozen decision with `purpose = SUBMIT` and `decision = RUN`.
A **PILOT may never submit** (R8-P: a pilot only screens).

```bash
python3.12 scripts/rl/submit.py --decision-id <DECISION-ID>            # pre-flight only (default)
python3.12 scripts/rl/submit.py --decision-id <DECISION-ID> --execute  # actually submit
```

- The pre-flight calls **nothing** external (no CLI, no network) and consumes **no permit**; only
  `--execute` runs the official CLI, exactly once, with a **fixed argv** (no free pass-through).
- The decision must bind the real artifacts: the submission file, the program file, every move file and
  every move **binary** (a swapped binary no longer matches its pin), plus the evaluation panels and the
  settled training run the submission rests on.
- The panels are re-evaluated from their raw per-seed records against the frozen protocol
  (`scripts/rl/panel_evidence.py`): the full seed universe, the DNF value, the roles, the control, the
  challenge version, the executed pin and the R-tail disclosure are checked; a missing seed on either
  side, a duplicated seed, a contaminated pool or an unknown scoring rule is refused, and a failing gate
  blocks the submission.
- The daily quota and the in-flight check are re-checked before the CLI runs; an unknown receipt **locks**
  the action for verification and is **never retried**; a timeout looks the receipt up instead of
  submitting again.
- A public duckscript and public weights each need their **own owner approval**; without it nothing is
  published.
- This guards the in-repo path only — another terminal, the official CLI used directly or another host is
  outside its reach. It does not claim that no bypass exists.

```bash
python3.12 scripts/rl/test_submit.py     # the F leg recomputed from the raw panels + the negative cases
```

**Knowledge base (the audit trail):**
```bash
python3 scripts/kb/validate.py          # exit 0 = all gates pass; else error lines name the entity/relation id
python3 scripts/kb/query.py support <id>   # trace a Claim back to the file that supports it
python3 scripts/kb/test_gates.py / scripts/kb/verify_citations.py
```

**Long jobs (resource discipline — always):**
```bash
bash scripts/rl/run_with_lock.sh <label> <command...>   # takes an OMP lock (OMP_LOCK_DIR); while it exists
                                                        # the resource guard denies non-read-only commands so the job isn't starved
python3 scripts/rl/validate_budget.py                   # R1–R8: refuse a stage unless its minutes can deliver its steps
python3 scripts/rl/test_budget_gates.py
```
`bash scripts/sync.sh` auto-commits + pushes to `origin main` every 10 min (a local mirror of the remote).

---

## Code Conventions & Common Patterns

- **Configs are Python files** with module-level constants — `CHALLENGE`, `PROGRAM`, `TRAINED_NODE`, `WARM_MLP`, `INIT_STD`, `LR`, `LR_FIXED`, `WARMUP_ITERS`, `ENV`, `TERM_AT_END`, `R_DISC`, `REWARD_PARAMS` — plus a `reward(s, p)` function returning a dict of per-second rates over state columns (state doc in `duck_rl/challenges/<challenge>.py`). Convention: name it `configs/<challenge>/base.py`.
- **Programs are `duck-program/1|2`** (JSON): `{"format","start","nodes":{<id>:{skill, move, until:[{if, go}]}},"meta"}`.
- **Submissions are `duck-strategy/1`** (JSON): `{"format","challenge":{id, version, world=sha256},"program","moves":[{nodes, move:"policy.mlp.json", pin}],"notes","train":{model, minutes, device, seed, steps, config, …}}`.
- **Naming**: `--label` → `submissions/<label>/` + `home/runs/<label>/` + `train.label`. e.g. `r36_saucer_a3`. A same `label` is *not* the same run — use distinct labels.
- **KB entries** are `kb/KNN-*.md` — sections `# Nxx Title`, **证据**, **结论**, **失效条件** — backed by `kb/data/*.jsonl` (`domain`, `assets`, `experiments`, `evaluations`, `knowledge`, `learning`) + `relations.jsonl`; `ontology/ontology.json` defines the `types`/`relations`. `validate.py` errors name the offending entity/relation id.
- **No silent partials**: state gates `PASS / FAIL / INCONCLUSIVE / BLOCKED`; the leaderboard is *not* a substitute for a methodology Claim (R10 claim separation — rank alone cannot support a "works" statement).
- **Data integrity**: checkpoint / policy / `submission.json`/`program.json`/`MLP JSON`/`resume sidecar` hashes are all frozen — a checkpoint hash does **not** prove a *different* opponent's MLP identity.

---

## Important Files

- `duck-rl/train.py` — **the entry point**: one command = one PPO run + submission (its docstring lists every knob).
- `duck-rl/pyproject.toml` / `duck-rl/uv.lock` — the uv project (it's a *kit*, not a package); pins `mujoco`, `numpy`, `numba`, `torch`/`rsl-rl-lib`/`tensordict`, `onnx`/`onnxscript`/`onnxruntime`, `mlx` (Apple Silicon).
- `duck-rl/duckbench-kit.json` — CLI pointers (`cli`, `cli_version`, `kit_version`, `plant_dir`, `moves_dir`).
- `duck-rl/duck_rl/` + `lab/` — training source (bridge, budget, busy, device, moves, rank).
- `duck-rl/programs/` + `duck-rl/configs/` — the duckscript **and** the reward.
- `duck-rl/submissions/<label>/` — frozen policies (read-only after a run).
- `scripts/kb/validate.py` / `query.py` — knowledge-graph validation + evidence lookup.
- `scripts/rl/run_with_lock.sh` / `validate_budget.py` — the resource lock and the budget-contract gate (R1–R8).

---

## Runtime/Tooling Preferences

- **`uv`** is the package manager — this is a *uv project, not a package*. Run `uv sync`, then `uv run python …` (or `duck-rl/.venv/bin/python …`).
- **Python 3.12** (`requires-python ==3.12.*`).
- **Apple Silicon (MLX learner)** is the training parity target for the TS sim; **Linux (CPU torch)** is the alternate — pick with `--learner {cpu,mlx}`.
- Training depends on **MuJoCo + numpy + numba**; every checkpoint is exported to **ONNX** for the CLI (`lab/learn.py export_onnx`).
- The **`duckbench` CLI** is a Node program at `sources/dbcli/node_modules/.bin/duckbench` (pointed to by `duckbench-kit.json`).

---

## Testing & QA

- **Knowledge-graph gates**: `python3 scripts/kb/validate.py` (exit 0 = all pass; otherwise errors name the entity/relation), `scripts/kb/test_gates.py`, `scripts/kb/verify_citations.py`.
- **Budget / race gates**: `python3 scripts/rl/validate_budget.py` (R1–R8 — a stage's declared *minutes* must be arithmetically able to deliver its declared *steps*, after a warm-up window and excluding the post-training tail), `scripts/rl/test_budget_gates.py`.
- The **TS sim in `sources/dbcli`** is itself the QA oracle — `duckbench submit` / `leaderboard` / `view`.
- There is **no coverage tool** — QA is the knowledge-graph validator + the budget-contract gates. A run must *pass these* to be trusted.

> **When a long run is in progress (train.py --detach):** don't idle. Produce something auditable before it finishes — optimise the KB (find a gap/contradiction, add a `K…` entry, `validate.py` clean), read the papers and fold any insight into the KB, or take a question to the GPT relay discussion and log its outcome. An idle training gap is a wasted budget tick — it must be filled with a written artifact.
