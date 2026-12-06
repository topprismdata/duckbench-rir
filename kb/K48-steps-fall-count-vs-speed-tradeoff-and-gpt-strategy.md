# K48 — Steps: fall-count vs speed tradeoff, and the GPT strategy consultation

**Status**: retrain `steps_hp090_diag_fall07` (fall_s 0.5→0.7) from `ckpt-71507968` in progress.
**Related**: K47 (action-clamp fix), K46 (diagonal-gait diagnosis), K45 (v8 confirm).

## The problem

Path-B (diagonal gait, `aggressive1.0_hp090_diag.py`, `ckpt-71507968`) is **faster** than the
incumbent but finishes **fewer** seeds:

| policy | fastest-16 (8-39) | finish | delta vs incumbent |
|---|---|---|---|
| incumbent `ckpt-100507648` | 4.694 s | 31/32 | — |
| path-B `ckpt-71507968` | **4.476 s** | **29/32** | **−0.218 s** |

The promotion gate (screen-01) requires **BOTH** fastest-16 delta ≤ −0.050 s **AND** finish ≥ 31/32.
Path-B passes speed by a wide margin (−0.218 s) but fails the finish floor (29 vs 31).

## The 3 non-finish seeds

Seeds **11, 19, 28** never cross the finish line (30.00 s). Diagnosis from per-node run/fall logs:
the duck falls **repeatedly during the walking phase** (before reaching x=3.99 m), never reaching
the finish. Seed 11 fell 4× and ended fallen (tilt 52°) at x≈1.3 m. The aggressive diagonal gait is
**unstable** — the same property that gives the speed advantage.

By node over 3 seeds: run entered on 3, fell on 3; recover entered on 3, fell on 1. The 3 seeds that
didn't finish fell first in **run 3** (the walking phase), not the recover phase.

## The lever: raise `fall_s`

The `fall` term is `-(p["fall_s"] * G / 0.02) * s["fell"]` where `G` is the good-step rate. Raising
`fall_s` directly penalizes the failure mode (falls during walking) without reducing the diagonal-gait
reward (the speed source). Moderate 40% increase first: `fall_s` 0.5 → 0.7.

- Config copy: `configs/steps/aggressive1.0_hp090_diag_fall07.py` (identical to `aggressive1.0_hp090_diag.py`
  except line 29 `fall_s=0.5`→`0.7`). Verified via `diff`.
- Retrain: `--init home/runs/steps_hp090_diag_full/ckpt-71507968.pt --minutes 60` (new run, fresh
  optimizer/LR restart from trained weights).
- **`--set` cannot target nested `fall_s`**: `apply_overrides` (train.py) requires uppercase top-level
  names (`[A-Z][A-Z0-9_]*`); `fall_s` is nested in `REWARD_PARAMS`, so a config copy was used.

## GPT strategy consultation (2026-12-05)

Consulted via ChatGPT browser relay. Verdict: **do not abandon the diagonal gait**; the problem is
**tail risk**, not overall locomotion. Speed budget: max **168 ms** loss allowed (4.476→4.644) while
keeping delta ≤ −0.050 s. GPT's prioritized strategy:

### P0 — Distinguish 3 failure modes (don't collapse to a single DNF)
- **A: pre-fall instability** — abnormal pose/angular-velocity/contact before the fall → dynamic balance reward.
- **B: recovery failure** — never returns to stable gait after a fall → recovery curriculum, staged reward.
- **C: re-entry failure** — stands up but re-enters the aggressive gait and falls again → lower heading
  aggressiveness in the recovery→re-entry phase.
- GPT's suspicion: B and C are at least as important as A. If all 3 ducks can stand but re-fall
  immediately, raising `fall_s` alone won't fix the root cause.

### P1 — Recovery-aware reward (GPT's first choice)
- Divide motion into 4 states (RACING / UNSTABLE / RECOVERY / RE-ENTRY); reward changes by state.
- Normal running keeps the learned fast gait; recovery temporarily **cancels** the diagonal-gait incentive.
- Use **potential-based shaping** for recovery: `F(s_t,s_{t+1}) = γΦ(s_{t+1}) − Φ(s_t)` (body pose near
  locomotable, height vs step surface, angular velocity in controllable range, support contact).
- **Don't** give large positive reward for each fallen→standing (reward hack: fall, recover, fall, repeat).

### P1 — Dead-zone stability penalty (NOT global upright reward)
- Penalize **exceeding** roll/pitch angular velocity, **exceeding** body tilt, support-foot slipping,
  CoM vs support-region deviation, swing-foot step-gap insufficiency (trip-type falls).
- Use a **dead-zone** (tolerance band), not a global upright reward — global upright would kill the
  dynamic balance that gives the diagonal gait its speed.
- Thresholds from **P90/P95/P99** of the current fast checkpoint's successful trajectories (not guessed
  15°/20°). Validate the discriminator's separating power on success vs failure trajectories **before**
  turning it into a reward constraint.
- Angular-velocity penalty: `C_ω = w_ω · [max(0, ||ω_xy|| − ω_0)]²` with ω_0 = high-speed gait limit.

### P1 — Soft+hard combined fall penalty
- `C_fall = c_e·I_newfall + c_d·I_fallen·Δt + c_r·I_relapse` (event + duration + relapse cost).
- More targeted than a flat `fall_s` bump: penalizes **relapse** (re-falling before stabilizing).
- If the race allows continuing after a fall, don't terminate the episode immediately — the agent must
  learn the recovery process.

### P1 — Risk-conditioned heading (dynamic gating)
- **Don't confuse heading weight with hdg_target.** Lowering weight 0.1→0.05 does NOT halve the target
  angle or the speed. Moving target 56°→0° **would** abandon the diagonal gait.
- Dynamic gating (GPT's top heading experiment H1): `w_hdg(s) = 0.1·[1 − q(s)]` where q(s)∈[0,1] is a
  normalized instability risk. Keep heading reward when stable; weaken as risk grows; cancel during
  recovery. Add **hysteresis** to avoid frame-by-frame switching between aggressive and conservative.

### P2 — Fall penalty scaling: use recovery-risk, not speed
- **Don't** use simple speed scaling `C = c(1+αv²)` — high speed → higher failure cost pushes PPO toward
  conservative gait, and at a fall the forward velocity is often already ~0.
- Prefer recovery-failure-risk scaling: `C_relapse = c_r·min(1+α·N_recent, M)` (N_recent = recent
  recovery-failure count, reset on stable recovery end, M cap ~2).

### P2 — Failure-oriented curriculum + nominal replay
- 80% nominal / 15% pre-instability / 5% post-fall → shift toward more difficulty over stages.
- Start episodes from **pre-instability states** (fall 100-300 ms earlier) if the sim can restore full
  state (joint velocities, contact, policy history — not just body pose).
- Add small physical perturbations: yaw ±2-5°, roll/pitch ±1-3°, velocity ±5%, friction ±5-10%.
- **Evaluation isolation discipline**: do NOT train on the actual failing seeds (11,19,28) trajectories —
  use legal training seeds with the same instability features, or 8-39 loses its screening meaning.

### P2 — PPO refinement (Policy Refinement, not Discovery)
- Actor LR → 0.25-0.5× current; target KL 0.005-0.010; PPO clip 0.10-0.15; update epochs 50-75%;
  std floor near current effective std (don't blindly raise). Keep critic LR higher (old value estimate
  is stale after reward change; old actor still holds valuable motor skill).
- **Launch anchor** (GPT's deeper idea): `L_anchor = β·E_{s~stable}[D_KL(π_ref ‖ π_θ)]` — constrain the
  policy to stay near the frozen fast reference **only in stable states**; allow it to change in
  unstable/recovery states.

### P10 — Constraint RL (Lagrangian) — align the objective with the gate
- The gate is `min T_fastest16(θ) s.t. N_finish(θ) ≥ 31`. Plain PPO maximizes average reward and won't
  satisfy the constraint (a policy can earn lots of speed reward on most seeds and still DNF a few).
- `max_θ J_R − λ·J_C` where `J_R = E[R_race]`, `J_C = E[I_DNF]`. Raise λ when DNF rate is high; lower
  it once finishing recovers. Use **independent training samples** for the risk estimate (not the
  8-39/72-99 screening results).

### Checkpoint selection — Pareto, not a weighted score
- Promote region: fastest-16 ≤ 4.644 s **AND** finish ≥ 31. **Don't** merge speed and finish into one
  hand-weighted acceptance score; **don't** select by cumulative reward alone.

## Experiment matrix (GPT's R00-R09)

Keep same seed pool, init ckpt, eval protocol across R00-R08.

| ID | unique variable | hypothesis |
|---|---|---|
| R00 | baseline params | exclude training-induced change (control) |
| R01 | fall_s 0.5→0.7 | is a flat fall penalty enough (**currently running**) |
| R02 | event+duration+relapse fall | is re-falling due to insufficient recovery incentive |
| R03 | dead-zone angular-velocity penalty | can it suppress instability early |
| R04 | risk-conditioned heading | keep fast gait AND improve recovery |
| R05 | failure-state curriculum | is hard-state exploration missing |
| R06 | small LR + KL constraint | is refinement causing gait forgetting |
| R07 | heading 0.075, target 56° | mild aggressiveness cut |
| R08 | heading 0.05, target 56° | moderate aggressiveness cut |
| R09 | best mechanism combo | verify complementarity |

## Current retrain status (`steps_hp090_diag_fall07`, R01)

From `ckpt-71507968.pt`, seed 2014857618, 8 workers, 60-min cap. Health during training:
- falls/1k dropping 0.24 → 0.08; success rising 0.76 → 0.92; metric@end ~3.7-3.9; sps ~23.5k.
- In-loop TS eval on seeds 100-115 (config `TS_EVAL`, `select=best`): best 4.48 s but only 12/16
  finished (worst 30.00 s) — seeds 100-115 are a harder probe than 8-39; the official gate is on 8-39.

## After R01 completes

1. Export correct weights: `python3 tools/to_mlp.py <new_ckpt>.pt <out>/policy.mlp.json` — verify
   `[checkpoint 'plain' (PlainActor); normaliser sub/div]` and blob sha matches reconstructed actor.
2. Create submission dir, copy correct `.mlp.bin` + `policy.mlp.json`, set pin to resolved policy mv id.
3. Screen on seeds 8-39. Gate: fastest-16 ≤ 4.644 s **AND** finish ≥ 31/32.
   - If pass → submit with **open weights**.
   - If finish still < 31/32 → next lever: R02 (event+duration+relapse) or R03 (dead-zone penalty) or
     R07/R08 (heading cut). GPT warns fall_s alone may be insufficient if the failure mode is re-entry (C).

## Screen-01 gate (promotion)

Promote only if fastest 16/32 delta ≤ −0.050 s AND finish ≥ 31/32 on seeds 8-39; confirm on seeds
72-99 with ≥ 26/28 finishes and delta ≤ −0.050 s. Never submit anything dropping 8-39 finish count
below 31/32. Path-B base for the delta = incumbent `ckpt-100507648` = 4.694 s; so path-B must hit
≤ 4.644 s on best-16.

Screening command (CLI wrapper `duck-rl/scripts/db.sh`):
```
duck-rl/scripts/db.sh simulate steps submissions/<label>/submission.json --seeds 8-39
```
