# G0 Clone Equivalence Gate Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a zero-training, fail-closed gate that decides whether the 3-phase Sprint program structure changes the trained policy's behavior, so any later LAUNCH_ONLY gain is attributable.

**Architecture:** Three recordings (single-node baseline, C-strict clone with the trained move on every node, C-stock clone with stock launch) are produced from the same seed set and compared by one assertion driver. The driver imports pure comparison functions from a new module; replay capture reuses `m0_replay.py`'s MuJoCo loop but adds a per-substep action log (the existing replay JSON has no action vectors, so A5 cannot be evaluated from it). TS-side comparison reuses `eval_ts.py` via the two-entry pattern from `p1_equivalence.py`. Everything is JSON-in/JSON-out; PASS is decided only by C-strict A1–A7.

**Tech Stack:** Python 3.12 (`duck-rl/.venv`), MuJoCo replay via existing `m0_replay.py`, `duckbench` CLI through `tools/eval_ts.py`, pytest for pure-function tests.

**Spec:** `duck-rl/docs/specs/2026-12-11-g0-clone-equivalence-gate-design.md` (v2, DRAFT; must be signed before execution).

## Global Constraints

- Zero training, zero leaderboard submission, no physics/actuator/action-bound changes.
- Seeds: exactly 8–39 (32 seeds), no duplicates, identical lists in all three recordings; DNF = 30 s.
- Replay clock: 10 Hz program tick (until evaluated on tick k, applied from tick k+1), 50 Hz policy (`POLICY_DT = 0.02`).
- Baseline is ONE pinned submission chosen at signing (r45 `mv_04d504a2fa75` local or r48 `mv_309871ec9f73` official) with recorded sha256; r45 has only `policy.mlp.json` (no `.bin`) — compare files that actually exist, never require `.bin`.
- C-strict binds the SAME move file on launch/drive/finish; C-stock keeps `programs/sprint-phase3.json` stock launch and is diagnostic only.
- PASS requires C-strict A1–A7 all true; CI across zero (Tier B) never passes or fails the gate.
- Pre-registered assertions and thresholds must not be edited after seeing results (K53 discipline); any change is a new spec version.
- Recorded docs are authoritative: closeout change groups and 4 pinned digests must be re-anchored if their files change (148/149 → 149/149 gate convention).

## Review Focus

- **Missing seed or duplicate seed silently dropped** → expect fail-closed seed-set equality; test in Task 3.
- **A5 action comparison over the wrong time window (stock launch vs trained baseline)** → expect C-strict compared over all ticks, C-stock only over shared-move segments; test in Task 3.
- **Unfinished (DNF) encoded as 30 vs NaN vs omitted** → expect uniform 30 s and done-event sequence retained; test in Task 3.
- **Recover branch omitted from event sequence** → expect `fall→recover→return` included in A6/A7; test in Task 3.
- **Reading stored digests instead of recomputing bytes (vacuous gate)** → expect every A1 digest recomputed from disk; test in Task 3.

---

### Task 1: C-strict/C-stock program assets + baseline pin

**Files:**
- Create: `duck-rl/programs/sprint-g0-c-strict.json`
- Create: `duck-rl/home/evals/g0-clone-equivalence-2026-12-11/manifest.json` (initial, fields filled by Task 4)
- Modify: none to `programs/sprint-phase3.json` (C-stock is the original program)

**Interfaces:**
- Consumes: signed spec §2 (baseline choice), `submissions/<baseline>/policy.mlp.json`, `programs/sprint-phase3.json`.
- Produces: `c_strict_program_path` and `baseline_policy_path` used by Tasks 2–4; `manifest.seed_set = list(range(8, 40))`.

- [ ] **Step 1: Write the failing asset test**

`tests/test_g0_assets.py`: assert C-strict program has `format == "duck-program/2"`, its `launch/drive/finish` nodes each bind the same absolute policy path as the pinned baseline (identical string, no `mv_` alias), and `until` transitions are unchanged from `programs/sprint-phase3.json`; assert the original program still binds stock launch (no `move` on `launch`).

- [ ] **Step 2: Run it to verify failure**

Run: `.venv/bin/python -m pytest duck-rl/tests/test_g0_assets.py -q` (with repo root on path). Expected: FAIL, C-strict file absent.

- [ ] **Step 3: Create C-strict program + initial manifest**

Copy `sprint-phase3.json` to `sprint-g0-c-strict.json`; add `move: <baseline policy absolute path>` to `launch`; keep drive/finish bindings identical to the original. Manifest records program paths (with sha256), baseline choice, policy sha256, seed list, kit version, timestamp; omit verdict fields until Task 4.

- [ ] **Step 4: Run test to verify pass**

Expected: PASS.

- [ ] **Step 5: Commit** — `feat(g0): pinned baseline and two clone program assets`.

### Task 2: Per-substep action recorder

**Review:** per-task — data/persisted format (new replay schema that A5–A7 depend on)

**Files:**
- Create: `duck-rl/tools/g0_record.py`
- Test: `duck-rl/tests/test_g0_record.py`

**Interfaces:**
- Consumes: `m0_replay.py` replay setup (`--submission`, `--config`, `--program`, `--seeds`); `baseline_policy_path` and `c_strict_program_path` from Task 1.
- Produces: `record_replay(entry: str, policy_path: str, program_path: str|None, seeds: list[int], out: Path) -> dict` writing `{seed: {actions: list[list[float]], ticks: list[int], node_events: list[dict], finish_t: float, done_events: list[dict], traj_sha256: str}}`; actions are the 14-vector sent to `mj_step` at every 50 Hz tick (substep order preserved).

- [ ] **Step 1: Write failing tests**

`test_record_emits_14d_actions_per_tick`: with a stock walk policy on seed 8 for 40 ticks, `len(actions) == len(ticks)` and each action has exactly 14 floats; `test_record_includes_node_entry_tick`: with C-strict program, `node_events` contains `launch`, `drive`, `finish` entries with integer ticks and `launch.tick < drive.tick`; `test_record_dnf_and_recover`: a forced fall keeps `finish_t == 30.0` and `done_events` contains `fall` then `recover` then a node re-entry.

- [ ] **Step 2: Run tests — expect FAIL** (`g0_record` module missing).

- [ ] **Step 3: Implement recorder**

Reuse `m0_replay.py`'s environment/step/hook construction; add a step hook that appends the post-filter action vector and the current program node name at each policy tick; hash the ordered action list for `traj_sha256` (sha256 of canonical JSON, float repr fixed); write one JSON per entry. Fail closed if any seed has no `finish_t` or a non-14 action.

- [ ] **Step 4: Run tests — expect PASS.**

- [ ] **Step 5: Commit** — `feat(g0): per-tick action and node-event recorder`.

### Task 3: Assertion driver (A1–A7 + Tier B diagnostics)

**Review:** per-task — fail-closed gate logic (the PASS/FAIL decision is security-like here: a bug would authorize training)

**Files:**
- Create: `duck-rl/tools/g0_assert.py`
- Test: `duck-rl/tests/test_g0_assert.py`

**Interfaces:**
- Consumes: Task 2 recordings at `home/evals/g0-clone-equivalence-2026-12-11/{baseline,c_strict,c_stock}_steps.json`; Task 1 programs/manifest; `tools/e12_paired_bootstrap.py` functions for diagnostics.
- Produces: `assert_all(baseline: dict, strict: dict, stock: dict, manifest: dict) -> dict` returning `{assertions: {A1..A7: {pass: bool, detail: str}}, diagnostics: dict, verdict: "PASS"|"BLOCKED"}`; CLI exits 0/2/3 per spec §6.

- [ ] **Step 1: Write failing tests** (one per Review Focus line + one happy path):
  - `test_seed_set_mismatch_fails_closed`: strict missing seed 20 ⇒ A3 false, exit 2 (not an intersection).
  - `test_actions_all_ticks_strict_vs_shared_only_stock`: construct 3 ticks; strict compares all 3, stock compares only indices marked shared; wrong scope fails.
  - `test_dnf_and_recover_events_preserved`: finish_t 30 and fall→recover→re-entry sequence equal ⇒ A7 true; dropping recover ⇒ A7 false.
  - `test_digests_recomputed_not_trusted`: manifest stores a wrong sha for existing policy file ⇒ A1 false even if manifest claims match.
  - `test_happy_path_all_a_true`: identical fixtures ⇒ verdict PASS, exit 0.
  - `test_ci_crossing_zero_does_not_pass`: diagnostics CI crosses zero but A1–A7 true ⇒ verdict still PASS (CI never overrides); diagnostics CI excludes zero but A5 false ⇒ BLOCKED.

- [ ] **Step 2: Run tests — expect FAIL.**

- [ ] **Step 3: Implement assertions** exactly per spec §4–§5: A1 recompute sha of bound files; A2 per-active-node params/until equality; A3 exact seed list equality; A4 qpos/qvel/controller fields with `NOT_OBSERVABLE` registration; A5 exact 14-float equality per tick (strict) / shared segments only (stock diagnostic); A6 tick mapping (until at tick k, applied k+1) plus recover round-trip; A7 finish_t + done_event sequence + traj hash; Tier B uses paired bootstrap functions and records first-difference profile.

- [ ] **Step 4: Run tests — expect PASS.**

- [ ] **Step 5: Commit** — `feat(g0): fail-closed A1-A7 assertion driver`.

### Task 4: Evidence runner and verdict artifacts

**Files:**
- Create: `duck-rl/tools/g0_run.py`
- Create (at runtime): `duck-rl/home/evals/g0-clone-equivalence-2026-12-11/{baseline,c_strict,c_stock}_steps.json`, `g0_assertions.json`, `g0_diagnostics.json`, `g0_verdict.json`

**Interfaces:**
- Consumes: Tasks 1–3.
- Produces: one command `python tools/g0_run.py --manifest ...` that re-runs all three recordings, calls `assert_all`, writes artifacts atomically, prints verdict and exits with spec §6 code.

- [ ] **Step 1: Write a smoke test** with tiny fixtures (2 seeds, 5 ticks) asserting `g0_run.py --manifest` writes all five JSON artifacts, `g0_verdict.json.strict_pass` matches CLI exit code, and re-running produces byte-identical verdict JSON.

- [ ] **Step 2: Run test — expect FAIL** (`g0_run` missing).

- [ ] **Step 3: Implement runner** with argparse (`--manifest`, optional `--skip-ts` for dry runs); for each entry call `record_replay`, write atomically via temp+rename; call `assert_all`; write artifacts; exit 0/2/3. Never write into a previous evidence directory without `--force` (prevents silent overwrite).

- [ ] **Step 4: Run smoke test — expect PASS.**

- [ ] **Step 5: Run the real zero-training gate** only after spec signature: `python tools/g0_run.py --manifest duck-rl/home/evals/g0-clone-equivalence-2026-12-11/manifest.json` (32 seeds). Expected: verdict JSON printed; exit 0 or 2. Do not train or submit regardless of outcome.

- [ ] **Step 6: Commit** — `feat(g0): one-command evidence runner and verdict artifacts`.

### Task 5: Register the result (KB + closeout integrity)

**Files:**
- Modify: `kb/data/knowledge.jsonl`, `kb/data/relations.jsonl`, `kb/README.md`, `kb/PLAN.md`, `duck-rl/docs/E09-launch-timing-closeout-v1-2026-12-10.md`
- Create: `kb/K65-g0-clone-equivalence-gate-2026-12-11.md`

**Interfaces:**
- Consumes: Task 4 `g0_verdict.json` and artifact sha256s.
- Produces: one Observation (gate verdict + which clone failed and where), one Decision (training admission OPEN/BLOCKED), relations to `DEC:sprint:e12-hinge-not-proven` and the GPT execution ruling file, README counts and K-index, closeout change-group row for all new files, re-anchored 4 pinned digests.

- [ ] **Step 1: Write a check script/test** asserting: every new file path appears exactly once in closeout new group; README per-type counts equal ledger counts; the 4 closeout-pinned source_ref sha256 equal the file's recomputed digest.

- [ ] **Step 2: Run it — expect FAIL** (files absent).

- [ ] **Step 3: Author K65 with the measured verdict, E12-compatible口径 statements, and the evidence table; append KG records/relations; update README/PLAN; add closeout rows and re-anchor pins.**

- [ ] **Step 4: Run the check plus `python duck-rl/tools/e09_closeout_selfcheck.py` and `python scripts/kb/validate.py`.** Expected: closeout 149+N/149+N passed (0 FAIL), validate 0 errors.

- [ ] **Step 5: Commit** — `docs(g0): register gate verdict and re-anchor closeout`.

## Execution Handoff

Recommended method: **native** in this session (5 tasks, shared manifest/verdict interfaces, zero training risk; subagent parallelism buys little because Tasks 2–5 depend on the exact JSON schema settled in Task 1). No new worktree: current checkout has staged changes from other work; this plan's commits must stage only the listed paths via the commit namespace.
