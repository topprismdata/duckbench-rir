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
- **objective, stated as a behaviour (measured this session, `/tmp/{quacker_s8,ours_s8}.traj`)**:
  the finish node is not merely slower than the leader's, it is **decelerating** — root vx over
  1.8–2.0 s / 2.0–2.18 s is **2.501 → 2.450 m/s for r48** against **2.696 → 2.784 m/s for the
  leader**, while at t=1.8 the two are within 6 cm and 0.002 m/s. So the target is
  **"hold speed through 1.8 s → line"**, not "retrain the node" in general.
- **cheap pre-spend falsifier (16-seed TS eval, ~15 s, before the 30 min)**: score the finish
  segment of an *existing* assembly — no new arm is needed to test whether deceleration after
  1.8 s is a policy choice at all. Bind r48 to `drive` and the *fastest available* alternative move
  to `finish` (r45/r47/r42 from the same chain) and read per-seed `finish_t` and, where the JSON
  carries it, the post-1.8 s speed from `seeds[].trace`. If **no** available move holds ≥2.5 m/s
  after 1.8 s, the deficit is not a node-assignment problem and A2R's expected prize collapses to
  whatever the reward can buy; record that and skip the spend.
- **why the old A2 does not answer it**: `home/runs/a2_fin/stats.json` = 2.52 min, 2,244,608 steps,
  `stopped: sigterm`, `train_s: null`; `home/a2_fin.log:65` = MLX exit -15 → CPU learner. The
  2.27 s is a pre-emption snapshot. It also used the control reward (`a2_finish_handoff.py`,
  no `fast` term) — a reward that pays nothing for finishing inside 2.35 s, while K64 rates the
  hinge DIRECTIONAL_POSITIVE. Two defects, one arm.
- **single variable = the trained node, nothing else** (revised 2026-12-11 after review; the first
  version of this gate changed the reward *and* the duration and named a control arm —
  "A3-with-hinge" — that does not exist, since A3 runs the control reward):
  same program (`programs/sprint-a2-deploy.json`), same `TRAINED_NODE=finish`, same handoff bank
  (`home/banks/a2-finish-handoff.json`, t=1.8 / x≈3.2–3.37 m), same warm start (r48),
  **reward = r48's OWN recipe** (`configs/sprint/sn_chain_hinge.py`: `w_prog=3.0`, forward clip 2.5,
  `w_smooth=0.1`, `w_fast=40`, `fast_q=2.35`) with LR / STD / TS_EVAL as the baseline recipe,
  `--learner mlx` under `run_with_lock.sh`, **30 min with `train_s` verified ≈1800 s and
  `MLX learner failed` count = 0**.
- **A3 is no longer a valid control (K70 §11, measured)**: under the control recipe the assembly
  degraded from the **first** checkpoint (start 2.27 → best 2.3133 @254k → 3.08 s / 9-16 at 24.5 M)
  and never once beat the start. Pairing a null against a known-harmful reward is not a
  single-variable design, so the earlier "A3 (drive) vs A2R (finish) two-cell at the control
  reward" plan is **withdrawn**. If a two-cell is still wanted, it must be {drive, finish} both
  under the hinge recipe, preceded by one reproduction of r48's recipe as the true control.
- **rule, from the same curve**: the training-side metrics stayed *perfect* throughout
  (`success 1.00`, `fall 0.00`, `metric@end 4.52`, `ret 13.3`) while the deployed assembly lost
  0.8 s ⇒ **never gate an arm on `ret` / `success` / `metric@end`**; the training env is not a proxy
  for the deployed program (K66 §7.1's saturating window, and now its converse). Only TS eval of the
  assembled strategy decides.
- **vs the killed A2**: duration and dose are repaired, but the arm is *not* single-variable
  against it (2.52 min CPU-fallback vs 30 min MLX), so A2 is retracted as evidence and A2R is
  the first valid measurement of this cell.
- **expected observation** (no OOD probe: a t≥1.8-handoff-trained move has never seen a spawn
  start, so scoring it single-node over the whole race is meaningless):
  assembled `drive(r48)→finish(A2R)` best-12 < 2.27 s, **and** the finish-node dwell
  `median(finish_t) − 1.8 s` shorter than the r48/r48 control's (0.47 s on 456-471) — computable
  from the same `simulate --json` (`seeds[].finish_t`), no new tooling.
- **falsification**: A2R completes at full dose and assembled best-12 gains < 20 ms on the fresh
  472-855 panels (paired CI lower bound ≥ −20 ms), with the finish dwell unchanged → the finish
  segment is not reachable by this reward/initialiser either, and the remaining candidate is a
  new basin (different donor / curriculum), not another node.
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

## DG-4 `LATE-IMPULSE` — point the existing force instrumentation at the right window

- **why this is the mechanics gap, not a knowledge gap**: `duck-rl/tools/m0_replay.py` already
  exposes world-frame signed contact forces (`duck_contact_forces`, `mj_contactForce` + `frame`),
  per-zone `atlim`/`copper`/`mech`, and a `--scale-cur` ablation. E09/K55 used them on the
  **first 0.8 s** and concluded "reduce braking may beat adding propulsion". K70 §9 then measured
  that we are +1 ms at 1 m and +75 ms at 4.5 m, ~49 ms accruing after 3.5 m — so the instrument
  was aimed at a window that is already tied. Nothing new has to be built; the window changes.
- **frame (corrected, K71 §1)**: Microduck is a **biped** — two feet, alternating single support.
  "front foot braking vs rear foot pushing" and quadruped duty-factor reasoning do not apply; the
  admissible axes are per-stance impulse, stance/aerial time ratio and leg stiffness (SLIP), and a
  duty factor near 0.5 is already the ceiling before it becomes hopping.
- **question** (one, falsifiable): in 3.5–4.5 m, is r48's speed loss per stance dominated by
  **negative fore-aft impulse at touchdown** (braking), by **insufficient positive impulse**, or
  by **stance frequency** (legs cannot cycle faster)? See DG-4b for the quantitative version:
  the plant's own BAM puts the current-limited plateau at 0.641 N·m up to ω≈6.8 rad/s, after which
  back-EMF and viscous damping (0.51–0.58 N·m at ω=12, i.e. 78–90% of the plateau) take it away.
- **measurement**: frozen r48, nominal physics (`--scale-cur 1.0`; the ×1.5 arm is modified physics
  per K60 and must not be used as a nominal robustness arm), per-foot signed impulses split into
  J+ / J− **before summing the two feet** (summing first hides one foot braking while the other
  pushes), plus stance/swing durations from the same trace, and COM/pitch to check trunk bob.
- **what each outcome buys**:
  Datasheet reasoning stays out: the plant is the model of record (its own `kt/R/eg/max_cur/vin`
  and the sag term below are what bind).
  | outcome | consequence |
  |---|---|
  | large repeatable J− at touchdown | the lever is force *direction* (consistent with atlim=0.60 being commanded-current, E12-D7) → a gait-shape/curriculum arm, not a reward weight |
  | J+ already near the friction cone, J− small | amplitude-bound at the tested knobs → E09's closure extends to the late window; stop retraining in this basin and change donor/curriculum |
  | stance frequency, not impulse, separates us | stride-frequency limit → power-density/leg-cycle problem, again a different gait family |
- **hard limit on inference**: the archived leader `.traj` files are 50 Hz **kinematics only** — no
  forces. The leader cannot be replayed (weights private). So this arm measures our own impulse
  profile against the Δv the leader's kinematics imply; it cannot compare forces directly. Report
  it as "r48 loses speed via mechanism X", never "the champion avoids X".
- **cost**: replay only (the skill measures ~4 s for 32 seeds); zero training, zero submissions.
  Run after the lock releases, before committing another 30-min arm.

### Mechanics knowledge: what to read and what to skip (calibration, 2026-12-11, zero cost)

Hip height 0.12 m (the bank's `qpos[2]`); leg length taken as 0.12–0.20 m. At our 2.49 m/s and the
leader's 2.87 m/s: $Fr = v^2/gL \approx 3.2\text{–}7.0$, $v/\sqrt{gL}\approx1.8\text{–}2.6$, and the
swing budget is only **42–80 ms** per half-cycle.

| branch | verdict |
|---|---|
| spring-mass / Froude dynamic similarity, gravity-limited running, airtime scaling (Blickhan, Full, Farley) | **skip** — $Fr\gg2.5$ is outside the regime where those scalings bound speed; importing them would produce false ceilings or false permission. Cannot be used to argue "2.87 m/s is near the plant's limit". |
| actuator bandwidth: torque–speed curve, back-EMF, gear ratio, $P[0]/P[5]$ limits (DYNAMIXEL XL330 class) | **read next if DG-4 says frequency-limited** — a 42–80 ms swing budget implies large joint angular rates, where available torque collapses with speed. E09-P2's "peak τ frozen at max_pwm" plus E12-D7's "atlim = *commanded* current" are exactly this signature, not a torque-magnitude ceiling. |
| impulse-based stance mechanics: $\Delta v = J/m$ per stance, duty factor, negative fore-aft impulse at touchdown, friction-cone saturation | **read now** — the cone is already observed saturated (slip absorbed), so only the *direction* of force is available; this is the branch DG-4 tests in the 3.5–4.5 m window. |

No tooling is missing for the branch we need: `m0_replay.py` already records world-frame signed
contact forces and per-zone `atlim`/`copper`/`mech`. Read theory only after DG-4 says which of the
three outcomes holds — otherwise it is unfalsifiable background.

## DG-4b — the actuator budget, computed from the plant's own BAM (2026-12-11)

`plant.xml` + `manifest.json` (`microduck-legs-bam-v1`), equations in `lab/duck.py:85-101`:
`tau = kt(vin·duty − kt·ω)/R`, `duty ∈ [ktω/vin ± R·max_cur/vin] ∩ [−1, 1]`,
`vin = max(7.4 − 0.1·Σ|τ_prev|, 6.0)`. **Every joint instantiates one class only —
`chosen_actuator`: damping 0.005359668, armature 0.0018077, `frictionloss="0"`,
`<motor gear="1" forcerange="±1.06755">`.** The 0.041/0.044/0.048 dampings belong to
`chosen_actuator_old/_new/_antoine`, which nothing in the file uses (an earlier version of this
section read those, and its numbers were wrong — amended 2026-12-11).

| quantity | value | source |
|---|---|---|
| current-limited plateau τ = kt·max_cur | **0.641 N·m** | `manifest /actuator/params/kt=0.36601`, `max_current=1.75`; equals `tlim` (env.py:762); `forcerange` 1.0676 never binds |
| knee where PWM saturates | **ω ≈ 6.8 rad/s** (8.1 at full sag) | `span = R·max_cur/vin` vs `max_pwm=1` |
| no-load speed | 20.2 rad/s (16.4 at full sag) | `kt²ω/R` term → 0 |
| viscous damping @ ω=12 | **0.064 N·m ≈ 10% of the plateau** | class `chosen_actuator` damping 0.00536 — small, **not** the brake |
| BAM M6 load-dependent friction | **≈26.7% of the commanded torque** + up to 8.1% of external torque, + 0.0095 N·m Coulomb/Stribeck at low speed | `fl = P10 + s·P11 + \|P12·τ_ext − P13·τ_m\| + s·\|P14·τ_ext − P15·τ_m\| + s·quad` (`lab/duck.py:66-70`, params `load_friction_motor=0.26679`, `_external=8.5e-6`, `_external_stribeck=0.08078`) |
| **net usable joint torque** | **≈0.47 N·m** at ω→0, decaying linearly to 0 at ω≈20 | plateau × (1 − 0.267) − Coulomb − damping |
| servo model actually used | **`xl330` (plastic), one parameter set for all 14 joints** | `manifest /actuator/motor`; so upstream's metal-gear `xl330m288t-MG` and its **1 A supply-current limit do NOT apply to this plant** |
| supply sag | couples **all** joints through Σ\|τ\| | `vin = 7.4 − 0.1·Σ\|τ_prev\|`, floor 6.0 |

**Corrections this forces on the record:**
1. My earlier "the plant has no speed-dependent torque" is wrong — the sim models back-EMF
   (`kt²ω/R`); and XLT-330 **datasheet** curves must not be imported (advisory: the plant is the
   model of record). No speed-independent-torque reading either.
2. E09-P2's null ("widening current/PWM did not shorten the first metre") is **not** "not
   torque-limited". The accurate reading: not **current**-limited; the binding ceilings above
   ω≈7 rad/s are back-EMF and viscous damping. K64's closure of the current/torque lever stands,
   but its stated *reason* was wrong.
3. `atlim` (commanded-current saturation share, E12-D7) can therefore be high while the useful
   torque ceiling is already collapsing with joint rate — the two are different instruments.

**What DG-4 must now record** (same replay, no new tooling): per-leg-joint |ω| and per-foot signed
J+/J− through 3.5–4.5 m, against the 6.8 / 20.2 rad/s line, plus Σ|τ| as the sag channel, plus
stance vs aerial time per stride (K71 §2 correction: viscous damping is only ~10% of the plateau —
the earlier 78–90% figure read an unused default class — so the two live ceilings are back-EMF at
ω>6.8 rad/s and BAM M6's **26.7 % of commanded torque returned as friction**).
Predictive form of the hypothesis: +0.1 s needs 2.49→2.87 m/s, i.e. either Δv per stance up ~15%
from removing braking impulse, or stride frequency up ~15% — and the frequency route is only open
while the joints stay below the knee. **Falsification is specific**: measured joint rates already
sit above ~7 rad/s *and* net per-stance impulse is already near the friction-cone limit ⇒ neither
axis has room in this basin. Fr ≈ 5–7 is **not** evidence the target is unreachable (human sprint
reaches Fr ≈ 10); it only says gravity-based scaling cannot set the bound.

## Acceptance rule required by the uniform-shift finding (K70 §10)

Because the deficit is a distribution-wide ~90–107 ms shift, best-12 alone cannot decide an arm —
that is exactly the statistic that hid K69's 16 ms truncation gain. Required for A3/A2R:
paired **per-rank comparison over all 24 ranks** + the **median of per-seed deltas** as the shift
estimate, with best-12 reported alongside. A gain that appears only in the tail at unchanged
median contradicts every current hypothesis and must be treated as a shape artifact, not progress.
Two mechanical notes: the dwell control (`median(finish_t) − 1.8`) is computed from the saved
control JSON over seeds that actually entered `finish` — not asserted from the 2.27 best-half
(456-471 spans 2.256–2.363 with 9/16 falls after the line), so the control must be re-run and
persisted; and `simulate` caps one call at 64 seeds (R31 G02), so the 472-855 acceptance is
**16 separate 24-seed invocations**. If `drive` improves, `finish` inherits a faster entry state,
so the 38 ms / 37 ms split is **not additive** — only the assembled strategy on the fresh panels
counts; never accept on a single-node drive gain.

## What the program shapes of the three archived attempts settle (2026-12-11, zero cost)

Decoded from the attempt JSONs: **ours `dk3btg8dotam` = `start: run`, 2 nodes (`run`,`recover`),
ONE move, vx 0.19 / head 0.6** — no 1.8 s handoff at all. bonuck = 3 walk-stand moves
(launch/drive/finish). quacker = 19 nodes / 10 raw moves.

1. The measured **2.50 → 2.45 m/s deceleration after t=1.8 s is intrinsic to r48's gait**, not a
   splice artifact: there is no node entry in that trace. So the ~49 ms late deficit is
   "the policy stops accelerating", not "the handoff costs something".
2. **A3's own identity must be downgraded accordingly.** Its env runs one move over the whole
   episode from a t=0 bank (= spawn), with the control reward and warm r48 — that is
   **K32's falsified "same-configuration continuation"**, differing only in node name and in which
   node the TS eval binds. A flat A3 result therefore *confirms K32*; it does not refute
   phase-specialisation. Read it that way and do not write "training drive does not help".
3. The informative cell is the one whose **state distribution actually differs from the incumbent's
   training distribution** — A2R's bank (t=1.8 / x≈3.2–3.37 m), which no full-race run ever
   conditions on. That is the arm A2 never completed. Priority therefore **flips: A2R before any
   further drive-side or LR/dose arm.**

## DG-5 `LATE-VX-DENSE` — the reward variant that targets the measured profile (untested)

- **what is already closed**: raising the existing hinge does nothing — `w_fast 40→60`,
  `fast_q 2.35→2.40`, 20 min from the best checkpoint: training reward +12%, TS best-half
  2.2612 vs 2.2610 (skill: reward↔clock decoupled, r≈0.19 per K59). That is a *sparse,
  finish-step-only* payment, and E12-D8 shows a finish-step reward must cross ≥1 bootstrap
  boundary (γ⁶⁴≈0.53) to influence earlier actions.
- **the untested form**: pay **per tick while the duck is late in the race**, i.e. a dense term
  gated on state, e.g. `w_late · clip(vx − 2.6, 0, ·) · [x > 3.2]`, which is credited to the very
  actions inside the same 64-tick rollout that produce it — no bootstrap crossing needed.
- **primary-source support added by K71 §3**: upstream's canonical task is **velocity tracking**
  (command in the observation, pay for following it), and its AGENTS.md rule "*no jackpots: any
  'reach X' reward must be rate-limited or slewed*" names exactly the shape our reward uses today —
  a one-tick `finish = 5.0` plus a hinge paid at the finish step, which E12-D8 measured must cross
  ≥1 bootstrap boundary (γ⁶⁴ ≈ 0.53) to influence anything earlier. So the concrete design is a
  **rate-limited reference-speed ramp** (pay Δ progress against v_ref per tick, zero for beating the
  ramp) rather than a bigger terminal payment.
- **do not re-add a per-step jackpot**: a term that pays every tick once `vx > v_ref` holds is the
  failure mode upstream reports (the policy farms it); slew the target instead.
- **why this is not just another weight tweak**: it changes *where in the episode the gradient
  lands*, which is the specific failure K32/K59 hit (their terms paid at the end or globally).
- **pre-declared check that costs nothing first**: replay r48 with this reward shape (no updates,
  E12 GEG-04 style) and confirm the actor-gradient mass actually concentrates on ticks in
  x>3.2 m. If the gradient does not move, the arm is dead before any training minutes are spent.
- gate: same acceptance rule as above (paired 24 ranks + median shift, fresh 472-855 panels).

## DG-6 `ARCHIVE-QD` — mine the 229 already-exported policies for one that does not decelerate

*Added after the OR-engine discussion (2026-12-11). Zero training, zero new weights; this is the
cheap half of E12's Plan D (escape-the-basin) and it generalises DG-1's pre-spend falsifier.*

- **population**: every exported `policy.mlp.json` on this box (K60 P1: 229 export dirs across the
  whole Sprint chain — r20 sprintf*/r25/r27/r28 P0-P2/t1-a1/r38/r40/r45/r47/r48/r50/r52), described
  by behaviour, not lineage: `peak vx`, `vx over 3.5–4.5 m`, `sign of dvx after t=1.8`,
  `falls`, `first_fall_t`, `best-12`.
- **screen**: `simulate sprint <strategy> --seeds 8-39 --json` per policy (~5 s), so a first pass over
  the top-40 by `result` plus every distinct reward-era representative ≈ 15–20 min CPU, **0 training
  minutes**. Pair per seed (common random numbers) so the comparison is a paired design.
- **decision it produces** (this is the point — it settles the K68 boundary without any training):
  | archive outcome | consequence |
  |---|---|
  | some policy holds or gains speed after 1.8 s **and** finishes < 2.27 | a non-decelerating gait exists in the explored family ⇒ the blocker is **reward / credit assignment**, not capacity → DG-5 and A2R are the right spends |
  | **every** policy decelerates after 1.8 s, at every dose/reward variant tried | upgrade K68's H3 from "this policy's action neighbourhood" to "the whole explored gait family is latched" ⇒ stop all continuation arms; only a genuinely different donor / curriculum can move it |
  | a policy is faster late but slower overall (net loss) | the trade-off is real: log it as the speed-continuity vs stability boundary (cf. r52: finishes 20→27 while 33 ms slower) |
- **why OR/optimisation is not needed to run this, and where it belongs instead**: the objective is
  `best-12-of-24`, a rank functional of a noisy simulator — non-smooth, non-convex, no constraint
  matrix. Solvers (MIP/CP-SAT/OR-Tools) do not apply; what applies from OR is **ranking & selection**:
  OCBA-style allocation across the ~40 candidates, F-RACE screening to drop dominated policies after
  a few panels, and an indifference-zone stop so we do not keep paying the measured 37 % eval overhead
  (K47: 40 TS evals ≈ 440 s of a 20-min run) on arms that cannot reach the 20 ms MDE.
- **runtime infeasibility, stated once**: the submission contract is `duck-mlp/1` (61→14, ≤1 M MACs)
  plus a declarative duckscript. An optimiser can only run **offline**; its output must be compiled
  into constants/thresholds or distilled into the MLP. And structure search is bounded by our own
  measurements (A2b flat-or-worse; C3 −0.07 s per t≥0.3 entry; bonuck wins with 3 nodes and 5
  constants), so thresholds are not where the 0.1 s lives.

## Corrections after review (2026-12-11, same day)

1. **A3's degradation has three confounds, not one.** A3 differs from r48's own training in
   (a) reward (`w_prog` 1.0 vs 3.0, clip 1.0 vs 2.5, no `fast` hinge), (b) **LR schedule**
   (`LR_FIXED=1e-4` vs r48's `DESIRED_KL=0.01` with `LR_FIXED=None`), (c) reset distribution
   (256 fixed t=0 bank draws, `handoff_share=1.0`, vs spawn). The monotone curve is measured;
   "the reward pulled it to another optimum" is one of three live causes. A2R must therefore
   inherit **all of r48's recipe** (params **and** DESIRED_KL) and vary only node + bank.
2. **Run gait/reward work on the single-node program first.** #2 wins with the same 3-phase graph
   that costs us ~70 ms, so the split is neither the lever nor the barrier; paying a 70 ms tariff
   while testing a gait term confuses the two. Only re-split after the single-node gait improves.
3. **DG-11 (donor) is closed on the reachable pool** (probe: best library move 4.500 s vs our
   2.2744 s) — recorded as negative rather than deferred, with the HF walk policies as a bounded
   last check.
4. **DG-8 retired for a measured reason, not taste**: @bonuck's late race has zero flight frames
   and all three runs share 3.33 Hz cadence, so an air-time bonus pushes away from what wins.

## Addendum 2026-12-11 (late): the 472-855 denominator now exists, and the comparator is calibrated

- **Baseline staged on ghb-win** (node -> file -> scp -> Python, zero parse failures): `r48`
  (move mv_309871ec9f73) over seeds **472-855 = 384/384 seeds, all finished**,
  **best-12 mean 2.2437 s**, median 2.288, worst 2.386, falls 273.
  Map persisted at `/tmp/ssh187/base_472_855.json`. Cross-machine rule still applies:
  the candidate must be scored **on the same box**, and r48 itself must be re-run there as the control.
- **Comparator** `/tmp/ssh187/accept.py` reports: per-chunk board delta + bootstrap CI over the 16
  chunks, **per-seed median difference** (with IQR), mean rank shift, and improved-chunk count.
  Population equality across all 384 seeds is asserted, so a partial run cannot silently score.
  - Positive control (candidate == baseline): every statistic +0.0, rank shift 0.00, verdict
    "CI crosses 0 = NO EVIDENCE".
  - Negative control (+30 ms injected on every other seed): per-seed median +15.0 ms, 192/384 worse,
    board delta +12.0 ms with CI [+10.9, +13.0].
  - **Consequence for reporting**: best-12-of-24 *compresses a partial-population shift to ~0.4x*
    (30 ms -> 12 ms), because membership of the fastest 12 changes. So the **per-seed median
    difference is the detection statistic**; the board delta only answers "would this actually win".
- **Correction to a review note**: `home/runs/r52_launch_full/ts_eval/ckpt-47251456/` does contain
  `policy.mlp.bin` (791 584 B), so that checkpoint was exportable and WAS scored in the official sim
  (2.28 s, 24/24 finished, 11 seeds with a fall). The blank earlier was my PowerShell parse, not a
  missing weight. DG-6/DG-2 therefore close on **measured scores** (best archive candidate 2.266-2.280
  vs control 2.267; no valid row reaches 2.7 m/s in the finish zone), not on absent artefacts.

## Addendum 3 (late): the Windows box now runs a PAIRED twin arm (CPU learner, off the Mac)

`ghb-win` (i7-14700KF 20C/28T) was proven able to run the kit end-to-end: uv + CPython 3.12.11, the
pinned deps import, `duckbench-kit.json` regenerated for Windows paths (must be written BOM-less:
`Set-Content -Encoding utf8` adds a BOM and `json.loads` then dies), and a 2-minute probe trained,
ran its in-loop TS eval and exported `policy.mlp.json/.bin` (onnx-vs-numpy max |diff| 2.29e-05, OK).

Measured, so nobody pretends it is a free 2nd GPU:
* **throughput 7795 sps vs the Mac MLX ~17000** (a 60-min arm ≈ 26M steps vs ≈ 61M);
* `learner: cpu`, `CRITIC_EPOCHS 10` is MLX-only (CPU runs 5), `nice` skipped on nt -- **the CPU
  learner is a different implementation, so a Windows arm is NOT comparable to an MLX arm.**

Therefore the arm is designed as a **same-machine pair**, both seed 1201, both 60 min:
`tw_ctl` = `configs/sprint/tw_control_r48.py` (r48's recipe untouched, w_smooth 0.1) and
`tw_cand` = `configs/sprint/dg11_smooth_cut.py` (w_smooth 0.05). This is an **independent replication**
of the Mac's DG-11R under a different learner and different silicon: agreement doubles the mechanism
claim, disagreement says the effect is learner-specific. Acceptance uses the same box's TS panel
(no cross-machine comparison), against the staged 472-855 denominator + `/tmp/ssh187/accept.py`.
Logs: `C:\Users\ghb\tw_ctl.log` / `tw_cand.log`; kit at `C:\Users\ghb\duck-rl`.

## Addendum 4: DG-10 verdict (official panel, same machine, 384 paired seeds)

`submissions/dg10_ls60` (move mv_80e12489a2e8), run integrity **VALID** (full 60-min budget,
`learner: mlx` end to end, 57.67 M steps, median 17 444 sps). In-loop: start 2.27 s -> best 2.26 s
at 35.5 M steps.

Paired against the staged r48 denominator (seeds 472-855, both scored on ghb-win, `accept.py`):

| statistic | value |
|---|---|
| per-seed median difference | **-7.0 ms** |
| per-chunk board-score delta (best-12 of 24), median | **-7.8 ms** |
| bootstrap CI over the 16 chunks | **[-9.4, -5.7] ms -> does not cross 0** |
| chunks improved | **16 / 16** |
| mean rank shift | 0.00 (a uniform translation, not a reordering) |

So DG-10 (lateral-velocity + loaded-foot-slip penalties) **works, and is worth ~8 ms**, taking the
board score from 2.2699 to roughly 2.262 -- still #4. It confirms the mechanism (the live term means
moved lateral -0.49 -> -0.14 and training vx 1.785 -> 1.916 m/s) and simultaneously bounds it: killing
the lateral/slip leaks cannot close the ~97 ms that separates us from @quacker. Per K71/the champion
replay (same gait cycles to the line, +6.3 % frequency), the remaining gap is leg cycling rate, which
is what `w_smooth` caps -- hence DG-11R (0.05) on the Mac and the server pair (`tw_ctl` 0.1 /
`tw_cand` 0.05 / `tw_zero` 0.0, all seed 1201, CPU learner, same-machine acceptance).
Submission of DG-10 is held until DG-11R lands, so one attempt carries the best recipe.

Also recorded: the box reaches `download.pytorch.org` at only ~308 KB/s, and the Windows cu128 torch
wheel is a single ~3 GB file, so the CUDA learner path (which would target the 58 %-of-iteration
`t_update`) is bandwidth-blocked tonight; the arms stay on the CPU learner, and adding arms beat
adding workers (12 workers/arm measured 6.8-7.0k sps vs 8 workers 7.4-7.6k; ~14.3 cores busy at 3 arms).

## Addendum 5: DG-14 protocol (black-box fine-tune of the exported move) — registered BEFORE any search

Motivation (the one new lever the external Gemini report contributed): PPO optimises a discounted
dense proxy; the metric that decides the board is best-12-of-24 **finish time**, which is directly
optimisable now that one 24-seed official-panel evaluation costs ~2 s on ghb-win and the net itself
runs 12.98x faster on GPU than on the box's CPU.

Scope is deliberately small: search **only the last layer + its bias** of `duck-mlp/1`
(128x14 + 14 = **1 806 parameters**, out of 197 896 in the whole blob). Full-net ES is out of scope.

Seed-band contract (this is the anti-overfit spine):
* **DEV band = seeds 32-63 (32 seeds)** — the only seeds the search may ever see. Fixed set, reused for
  every candidate, i.e. common random numbers; `simulate` is deterministic per seed (proved by the
  `vxcap` control reproducing base bit-for-bit), so the failure mode is not evaluation noise but
  **selection bias on the dev band** — hence a held-out band is the only real defence.
* **CONFIRM band = seeds 472-855 (384 seeds)** — the already-staged baseline denominator. Untouched by
  the search; **evaluated exactly once** per accepted candidate, same machine, paired per seed via
  `accept.py` (per-seed median difference + bootstrap CI over chunks). A CI crossing 0 = no evidence.
* Third band 856-879 stays reserved for the in-loop evals so the three never overlap.

Acceptance rule: promote only if (a) dev best-12 improves by >= 10 ms, (b) clean-finish count does not
drop below the baseline's on the same seeds, and (c) the one-shot confirm shows a per-seed median
improvement with CI excluding 0. Any candidate whose fitness rises while its fall count rises is
rejected outright (an unstable run is voided server-side regardless of score).
Budget: population 32 x 150 generations = 4 800 dev evaluations ~ 2.7 h of panel time; run only when the
CPU arms are done so panel calls and training never contend on the same cores.

Rejected from the same report, with the measurements that kill it: `w_head` ablation is a no-op (the
term is yaw heading `-w_head*(1-cos hdg)`, live -0.0063 = 0.06 % of positives); the "raise/remove the
vx command cap" item is void because the race runs at 2.4-2.5 m/s under a 0.19 command (the clamp
governs stock walk only); the 5-metal/9-plastic servo split does not apply (the challenge plant carries
one actuator parameter set); and its phase-time table is uncalibrated because it assumed a 2.0 m track
while Sprint v6 finishes at `torso_reach >= 4.5 m`.

## Addendum 2026-12-12 (mid): the acceptance band is superseded, and the control must match the candidate's structure

- **band**: the "fresh 472-855 panels" wording above (lines 58, 61-62) is superseded. 472-855 was read 22 times
  during A2/A3 and is downgraded to a descriptive control (K73 §4b); the untouched confirmation band is
  2002-2385 and gets ONE shot per accepted candidate. Arm-to-arm comparison therefore runs on 8-39 (the
  official "choose" band), and no claim of confirmation may rest on it.
- **control structure**: the A2R candidate is necessarily a TWO-INSTANCE assembly (drive=r48 card + finish=A2R card),
  so it necessarily pays the measured policy-instance switch cost (~38 ms; 2026-12-12, same bytes, same host,
  same seeds 32-63: one move spanning run+finish = 2.231 s, two move entries carrying the same weight = 2.269 s;
  K74 §1b). The comparator must therefore be the SAME structure with the same weights -- drive=r48 + finish=r48
  as two move entries (measured 2.274 s on 8-39, 2026-12-12) -- not a one-instance assembly. Comparing a
  two-instance candidate against a one-instance control would charge the switch cost to the arm.
  The one-instance reading stays as a side note that quantifies the switch cost.
- **statistics**: the acceptance statistics above (paired per-rank comparison over all ranks, median of per-seed
  deltas as the shift estimate, best-half reported alongside, tail-only gains are shape artifacts) are unchanged
  and are now implemented in `duck-rl/tools/a2r_assembly_verdict.py`.
- the original lines are left as written; this addendum is the current reading.
