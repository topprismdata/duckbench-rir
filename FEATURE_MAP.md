# FEATURE_MAP — duckbench-rir

Index only. Read it, then open the file it names. Do not scan the tree.

## Module entry points

| Path | Owns | Open it when |
| --- | --- | --- |
| `r6/SYNTHESIS.md` | R0–R6 research conclusions + evidence grades | the archive's headline findings |
| `r6/CLAIM-BOUNDARIES.md` | what the archive does **not** support | citing any archive claim |
| `kb/data/*.jsonl` | **single source of truth** for facts (154 entities + 121 relations) | any number, entity, or relation |
| `kb/ontology/ontology.json` | 29 entity types, required fields, relation types, enums | adding or checking a KB entity |
| `scripts/kb/validate.py` | structure + reference + closure gates (claim needs evidence, closed hypothesis needs TESTED_BY) | before trusting the KB |
| `scripts/kb/test_gates.py` | mutation tests proving the gates actually reject | after touching a gate |
| `scripts/kb/build.py` | regenerates `kb/generated/{graph.sqlite,GRAPH.md}` | after any KB edit |
| `scripts/kb/query.py` | `support <id>` / `open` / `exclusions` / `chain <id>` | tracing why a claim holds |
| `duck-rl/` | official kit + 3 minimal patches (`kit_files.json`, `kit_diff.patch`) | training or evaluation |
| `duck-rl/budget-ledger.jsonl` | **source of truth for machine time** (122 run records) | any "how much did this cost" claim |
| `duckbench-research-handoff/` | V1.0 handoff pack: synthesis, claims.tsv, hypotheses.tsv, protocol | starting the research programme |
| `r14/STEPS.md`, `r18/PARTICIPATION.md` | competition submissions and attempt archive | competition track |
| `r23/` | capacity arm (net2wider null test → real arm, noisy init) | the newest experiment |
| `kb/K01`–`K12` | distilled findings (init override, library finetune, champion recipes, …) | reusing a result |

## Round directories

| Range | What | Integrity manifest |
| --- | --- | --- |
| `r0/`–`r6/` | research archive (platform forensics → training variance → transfer) | root `PACKAGE-SHA256.txt` (591 entries, this range only) |
| `r7/`–`r13/` | competition infra, knowledge-graph build | per-round `PACKAGE-SHA256.txt` in `r7`, `r10`, `r11`, `r12`, `r13` |
| `r14/`–`r23/` | competition submissions, capacity arm | **none** |

## Data and solver contracts

| Contract | Where | Invariant |
| --- | --- | --- |
| Machine-time accounting | `duck-rl/budget-ledger.jsonl` | one record per run (`label`, `seconds`, `start`); the only admissible source for a minutes claim |
| Budget ceiling | `duck-rl/budget.json` | `limit_minutes` is a hard cap, not a target |
| Published artifact hashes | `PACKAGE-SHA256.txt` (root = R0–R6 scope) | every regular file in the archive except itself; `*.pt`/`*.zip` stay local by design |
| KB fact source | `kb/data/*.jsonl` | append-only JSONL; regenerate `kb/generated/` via `build.py`, never hand-edit |
| Claim closure | `kb/ontology/ontology.json` | a claim needs `source_refs`; a closed hypothesis needs `TESTED_BY`; an exclusion needs a `reason` |
| Evaluation seeds | per-run JSON (`seed_set`) | "fresh" seeds are disjoint from the 8 practice seeds; report the set, not the count |
| Local-only state | `.duckbench-home/`, `sources/`, `duck-rl/home/` | gitignored; not evidence |

## Acceptance commands

| Command | Checks |
| --- | --- |
| `python scripts/kb/validate.py` | KB structure, references, closure gates → exit 0 = pass, 1 warning allowed |
| `python scripts/kb/test_gates.py` | the gates reject 6 deliberate mutations (must be 6/6 PASS) |
| `sha256sum -c PACKAGE-SHA256.txt` | R0–R6 archive integrity (local archive, not the git tree) |
| `python scripts/diag/state_trace.py` | trajectory-level state trace |
