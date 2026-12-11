# Sprint decision gates queued after A3 (recorded 2026-12-11, before any of them runs)

Why these exist: AGENT_INSTRUCTIONS §4 requires the decision to be on disk **before** the
experiment. A3 is running under the resource lock; none of the below may run while
`~/.omp/run-locks/*` holds it (K62 §6.2 / K25 §9: concurrent evals silently under-train).
All three are ordered by measured prize, using K70 §9 (official-`torso_reach` splits on the
single matched trace pair `quacker_s8`/`ours_s8`): **+1 ms @1 m, +13 ms @2 m, +38 ms @3.2 m,
+75 ms @4.5 m**, and at the t=1.8 handoff the two are within 6 cm and 0.002 m/s.

---

## DG-1 `A2R` — finish-segment arm, full budget, hinge reward (RUN next)

- **hypothesis**: the ~49 ms that accrues after 3.5 m is the largest single block of the 75 ms
  deficit, and it belongs to the node r48 currently owns unchanged from t=1.8 to the line.
- **why the old A2 does not answer it**: `home/runs/a2_fin/stats.json` = 2.52 min, 2,244,608 steps,
  `stopped: sigterm`, `train_s: null`; `home/a2_fin.log:65` = MLX exit -15 → CPU learner. The
  2.27 s is a pre-emption snapshot. It also used the control reward (`a2_finish_handoff.py`,
  no `fast` term) — a reward that pays nothing for finishing inside 2.35 s, while K64 rates the
  hinge DIRECTIONAL_POSITIVE. Two defects, one arm.
- **single variable vs A2 (so the re-run is interpretable)**: same program
  (`programs/sprint-a2-deploy.json`), same `TRAINED_NODE=finish`, same handoff bank
  (`home/banks/a2-finish-handoff.json`, t=1.8 / x≈3.2–3.37 m), same warm start (r48), same seed
  family, `--learner mlx` under `run_with_lock.sh`, **30 min wall clock with `train_s` verified
  ≈1800 s and `MLX learner failed` count = 0**. The reward changes to the hinge form
  (`w_fast=40, fast_q=2.35, w_prog=3.0, clip 2.5, w_smooth=0.1` = `sn_chain_hinge.py`), which
  makes this arm *two* variables against A2 — so the control is **A3-with-hinge**, not A2. Both
  hinge arms then differ only in the trained node.
- **expected observation**: single-node TS of the exported finish move faster than r48's own
  single-node 2.27 on the same seeds; assembled drive(r48)→finish(new) best-12 below 2.27.
- **falsification**: full-budget hinge finish arm completes, its move is faster single-node, and
  the assembly gains < 20 ms on the fresh 472-855 panels (CI lower bound ≥ −20 ms) → the finish
  segment is not reachable by this reward/initialiser, and the remaining candidate is a new basin.
- **budget**: 30 min training + ~2 min TS. **stop_condition**: SIGTERM/CPU fallback detected → the
  arm is INVALID, not a null, and is re-run rather than reported.
- **decision owner / independent approver**: user (the 30 min spend needs their go-ahead).

## DG-2 `R52-SCREEN` — spend the 40 min already paid for (zero training)

- **hypothesis**: r52's published 2.37 s / 27-32 is its **last** checkpoint (`choice: "last"`,
  `ts_evals: []`, `ckpt_from: ckpt-54050816.pt`) — an unscored 40-min trajectory, so the export
  may not be the best point on it. r48's own curve proves late drift is real: it peaked at
  12.50 M and finished 11.2 ms slower (K64).
- **taps** (all verified present): `ckpt-8257536.onnx`, `ckpt-12500992.onnx`, `ckpt-27000832.onnx`
  + the final. Pre-declared before screening; no fourth strategy, no post-hoc tap.
- **mechanics**: `.onnx` → `.mlp.json` via `tools/to_mlp.py <in> <out> --check` (K66 §7.2:
  `--policy` refuses `.onnx`), then swap **only** the `launch` node of
  `programs/sprint-phase3-r48.json` (drive/finish carry r48 built in; passing `--policy` for a
  node that already has a move ⇒ `Error: node "X" has two policies`).
- **pool**: **8-39**, not 456-471 — 456-471 is the in-loop selection set for A2 and A3 and is
  inside 72-455; 8-39 has been used for structure screens before, so any winner is a *diagnosis*,
  and promotion still needs the fresh 472-855 panels.
- **controls**: (a) r48 on launch in the same 3-phase graph (K66: 2.335 / 20-32), (b) r48
  single-node (2.27 / 32-32). Report paired 1 m / 2 m / 3.5 m / 4.5 m crossings and
  newly-lost vs newly-rescued finishes separately from best-half (K54 §3).
- **refusal condition**: an intermediate that beats final r52 but loses to r48 single-node is
  recorded as "the 40-min run contained a better point than its export" — a checkpoint-selection
  finding, **not** a launch-phase gain, and it does not unlock LAUNCH_ONLY (K65 G0 stays
  NOT_EVALUABLE).

## DG-3 `HP-SCREEN` — head_pitch 0.72 / 0.8 zero-shot (10 s, never run)

- K63 records #2 running launch/drive at 0.72 and finish at 0.8; GPT R3 Q3 said "指令与自适应分开；
  未测"; `programs/sprint_hp072.json` already ships. The falsified sweep only covered **0.0, −0.3,
  1.1, −0.6** — 0.72/0.8 sit unmeasured between them.
- **mandatory caveat before it closes anything**: r48 was trained at `head_pitch=0.6`, so a
  zero-shot change is an OOD command — the same reason the `feed` port (A2b) cannot condemn
  `feed`. A negative here reads "this policy cannot act on a new pitch", not "pitch is dead".
  #2 clones policy *and* command before training, which is the config a positive would have to
  match.

## Explicitly not queued

More reward rebalancing on r48's basin (K68, c_max ladder 0.3/0.6/1.0 with a non-degenerate
positive control); fixed `wz` feed grafts (A2b + OOD); multi-phase splits without a trained entry
(C3: 0.07 s / 12 seeds at t≥0.3); rolling the finish into the ground (K70 §7: `torso−root`
constant ≈4.5–5.2 cm through the line); re-deriving #3 as a control (weights private, `pull`
refuses, `trunk_speed` flags on 8 of 24 seeds); LR/`INIT_STD`/scratch sweeps (K62, K01, K22).
