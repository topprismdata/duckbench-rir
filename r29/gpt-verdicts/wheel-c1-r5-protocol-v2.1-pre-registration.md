# R5 Protocol: Policy Closed-Loop Identification for Wheel C1 (v2.1)

**Status**: v2.1 — revised per GPT sign-off verdict (RETURN_FOR_MINOR_REVISION). **G0–G1 approved for execution**; G2 conditionally authorized.
**Date**: 2026-12-07
**Verdict**: `r29/gpt-verdicts/wheel-c1-r5-protocol-v2-verdict.md` (conv 6b163f9f, 2026-12-07)
**v2.1 changes**: implements 4 P0 corrections + §8.2 Option B (train=False) + G0–G3 staged execution + odd/even symmetry criteria + RNG-stream pairing + actuation-time recording. See §12 change log.

---

## 1. Objective

Identify local dynamics of the bg_212 policy (r17_w741 @ step 253952) in closed-loop by applying small, recoverable 14-dim position-target perturbations to the policy's legal output, then measuring short-time state response.

**Key constraint**: Do NOT modify torques directly. All perturbations are applied to the 14-dim position-target action space (`target = default_pos + action`, env.py:867), which the sim's servo law converts to torques. The policy then observes the resulting state and adapts — the measured response is closed-loop.

**Scope bound (verdict, final causal boundary)**: even if R5 fully passes, the result is first and foremost the **local closed-loop response of the current policy**. It must NOT be treated as an independent-plant control gain matrix without further identification. This is the last causal boundary before R5 results may feed an F1 controller redesign.

---

## 2. Operating Point — G0: RE-RECORD under train=False (verdict §8.2 = Option B)

The v2 operating point (train=True probe stream ep00, step 172) is **demoted to auxiliary engineering control**. The main experiment establishes a fresh operating point on the official track dynamics:

- **Path**: explicit Challenge-reset — `reset(ep=draw_episode(default_rng(s), end_s, PUSH_OFF))` → `train=False`, noise 0.0 (env.py:512).
- **Trajectory selection**: a trajectory that (a) finishes successfully (`finished==1` last value, no `fell`), (b) runs stably in the rim≈22–25° quasi-steady band, (c) has legitimate perturbation headroom at the chosen step.
- **Re-determine** the injection step index AND the mask headroom at the new op point. **Do not mechanically reuse step 172 or the old six-dim mask.**
- **G0 completion criterion**: unperturbed replay consistency check must pass (byte-identity preferred, since byte-level acceptance was previously committed) **before any injection is allowed**.

The old train=True stream (`/tmp/bg212_op_point.json`, `/tmp/bg212_traj.json`) is retained as an engineering cross-check only: it validates the replay/injection mechanism, not the identification target.

---

## 3. Data Interpretation (carried from v2, + naming archival)

⚠️ **rim_angle_deg ≠ wheel rotation angle**

- `rim_angle_deg` = duck's angular position θ on the rim: climbs 1→31° during startup (steps ~20–50), then **saturates oscillating ~22–25°** for the rest of the episode. It crosses 15° only during the initial climb — a transient, not the running state.
- `wheel_turns` (0→1) / `prop_angle` / `prop_turns` track the actual 360° race.
- `wheel_omega` steady ~1.36 rad/s during the running segment.

**Naming archival (verdict)**: the "F1-15" name is archived as a **historical name**. The actual operating state is rim≈22.2°, wheel_omega≈1.37 rad/s — NOT a 15° rim-angle steady state. No future document may re-interpret F1-15 as 15° rim angle.

---

## 4. Perturbation Design (Gate ID1) — revised per P0-1 / P0-4

### 4.1 Perturbation type

```
a_perturbed[t] = a_policy[t] + δ·mask    at injection step (single impulse)
```

Position-target offset on the action vector. Single injection at the G0-determined step; the policy resumes from the next step observing the perturbed state.

### 4.2 Mask: headroom masking KEPT, with actuator-semantics audit (P0-4)

Headroom masking is retained as the design idea (verdict: APPROVED_WITH_CORRECTION), but the v2 equation `headroom → effective δ` is NOT accepted as sufficient. At the new G0 op point, recompute and **audit separately**:

1. **What `jnt_range` bounds**: physical joint position, or the control target? (read MJCF + servo law, not assumption)
2. **Clipping behavior**: is a target beyond `jnt_range` actually clipped before the servo? Where in the chain?
3. **Torque saturation without clipping**: can the servo saturate (force/torque limit) even when the target is in range?
4. **Semantics of `oor` / `atlim`**: do they count target-out-of-range, joint-at-limit, or actuator state? (v2 matched oor=1.31 to leg-dim overshoot — keep that check as a validation, not as proof of actuator behavior.)

**Recording requirement (P0-4)**: for every run, record four quantities **separately, never merged**:
- `target_delta` — commanded perturbation per dim
- post-delay actual target (what the servo receives)
- actual joint motion (joint_pos change)
- torque (actuator output)

Mask construction: dims with two-sided headroom ≥ max sweep δ (0.15 rad) at the new op point, subject to the audit above. Excluded dims reported as "not identifiable at this op point".

### 4.3 Perturbation magnitude

Sweep δ ∈ {0.02, 0.05, 0.10, 0.15} rad (1.1°–8.6°). Fixed mask M* across all magnitudes for clean scaling (verdict: APPROVED_AFTER_REVISION — as common-mode screen).

### 4.4 Perturbation timing + actuation-time recording (verdict §六.2)

The injected position target may reach torque only after the 4-substep delay. Every run MUST report, on the **absolute simulation time axis** (no post-hoc window shifting to inflate a result):

- `injection_step` — harness injection point
- `effective_actuation_step` — first step where the servo actually receives the perturbed target
- `first_detectable_response_step` — first step where the paired response exceeds the replay-consistency tolerance

Measurement window: [effective_actuation_step + 1, +30 steps] (0.6 s at 50 Hz), fixed before looking at responses.

---

## 5. Gates ID0–ID4 — v2.1 frozen criteria (verdict §五)

### ID0: train=False op point genuinely finishes & is repeatable

- New op point trajectory: true finish (`finished==1` last value AND no `fell` — v2 classification fix, verdict APPROVED).
- Unperturbed replay: byte-identical (or within committed numerical tolerance) — validated BEFORE injection.
- δ=0 sham through the injection path: identical to reference replay (validates injection mechanism adds nothing).

### ID1: action legal; actual target change matches mask; limits/torque/delay audited

- `a_policy + δ·mask` within legal action space; per-dim effective δ logged.
- The four recorded quantities of §4.2 (target_delta / post-delay target / joint motion / torque) confirm the mask acted as intended.
- Joint-limit, torque-saturation and delay audit (§4.2) reported per run.

### ID2: ALL runs enter the ledger — no silent exclusion (P0-3, verdict REJECTED exclusion)

- Every planned run (perturbed or not) appears in the results ledger.
- No-fall runs: full-window response fitting.
- Fall runs: NOT deleted. Record failure time, pre-failure response, mark `UNSTABLE_RESPONSE`. A fall at large δ / a sensitive direction is itself evidence — survivor-only selection would bias the identification.

### ID3: paired-difference response with odd/even symmetry decomposition (P0-2 + verdict §五 math)

**Response definition** (paired diff vs reference replay y₀; natural gait motion is already subtracted):

```
d_+(t,δ) = y_{+δ}(t) − y₀(t)
d_-(t,δ) = y_{−δ}(t) − y₀(t)
d_odd    = (d_+ − d_-) / 2
d_even   = (d_+ + d_-) / 2
```

- **Zero-response tolerance**: set by numerical replay consistency (byte-identity / committed tolerance), NOT by sham natural-drift magnitude. A small but fully repeatable response has identification value (verdict P0-2).
- **Primary report metric**: ‖d_even‖ / ‖d_odd‖ — diagnostic, NOT a hard gate (verdict declines to invent a 10%/20% threshold without prior data).
- Large even component ⇒ nonlinearity, limits, contact switching, or asymmetry — reported, not auto-failed.
- If ‖d_odd‖ is near numerical zero: report **INDETERMINATE**, never PASS.
- Sign-antisymmetry of the odd part on primary variables + repeatability across the masked dims.

### ID4: local slope consistency, NOT strict monotonicity

- Fixed mask M* across δ ∈ {0.02, 0.05, 0.10, 0.15}.
- Check whether the response **slope** (amplitude-normalized) tends to a consistent value over the small-δ range.
- Peak response need NOT be monotone in δ for every variable — closed-loop control, contact switching and discrete delay can make peaks non-monotone (verdict). Non-monotonicity is reported as a nonlinearity artifact, not an automatic fail.

---

## 6. Execution Stages G0–G3 (verdict §四, frozen)

### G0 — Operating point & sham
`train=False` Challenge-reset. Successful-finish trajectory, fixed seed/model/checkpoint/controller version/operating point. Reference replay and sham must match exactly (byte-identity preferred). **No injection before G0 passes.**

### G1 — Common-mode screen (10 runs)
δ ∈ {0.02, 0.05, 0.10, 0.15} × sign ∈ {+, −} with fixed mask M* = 8 perturbed runs, + 1 δ=0 sham + 1 unperturbed reference = **10 runs**.

**Qualification (P0-1)**: this stage answers ONE question — does a repeatable closed-loop response exist along the common perturbation direction Δy ≈ J·M*·δ? It is a `COMMON_MODE_SCREEN`. Its result must NEVER be presented as six-dim local identification.

### G2 — Per-dim identification (CONDITIONAL, +12 runs)
Triggered ONLY if G1 shows a legal, measurable, locally consistent response. Then, at the verified small amplitude, perturb each masked joint individually with ± sign. If the new mask is 6-dim: +12 runs. A single G1 common direction is NOT six independent identifications.

### G3 — Design-use review
Report closed-loop response matrix, delays, contact states, control saturation. Only direction-stable, identifiable channels may be proposed for the new F1 controller. F1 controller redesign remains BLOCKED until then.

---

## 7. Measurement Protocol

### 7.1 Primary response variables
- `wheel_omega` (rad/s) — race-relevant
- `rim_deg` (°)
- `vx` / `lin_vel` (m/s)
- `ang_vel` (rad/s)

### 7.2 Secondary
- `joint_pos`, `joint_vel` (14-dim), `feet_contact`, `oor`, `atlim`, `power`, torque

### 7.3 Response metric
- Paired diffs d±(t,δ) = y±δ(t) − y₀(t) over the fixed window (§4.4).
- Odd/even decomposition (§5 ID3); peak |d_odd|, mean |d_odd|, ‖d_even‖/‖d_odd‖ per primary variable per δ.

### 7.4 Null / control
- δ=0 sham: byte-identity check vs reference (§5 ID0). Replay-consistency tolerance defines the zero-response band (§5 ID3).

---

## 8. Implementation Checks (verdict §六, mandatory)

### 8.1 RNG-stream pairing, not just seed fixing
Even with `train=False`: verify that **before** the perturbation, every run's state, action, RNG state (where available) and inner-loop queue are identical. If post-perturbation random-call counts depend on state, **record the divergence** — random-path differences must NOT be counted as dynamics response.

### 8.2 Actuation-time alignment
Report `injection_step / effective_actuation_step / first_detectable_response_step` per run on the absolute time axis (§4.4). The response window is frozen before viewing responses; no post-hoc shifting.

---

## 9. Limitations

1. **Closed-loop**: the policy cancels the perturbation; the measured response is closed-loop, not a naked-plant response. Expected and accepted for R5.
2. **train=True stream**: auxiliary engineering control only (verdict REJECTED it as main experiment). Its seeded episode draws + joint noise differ from official track dynamics; sham cannot absorb that distribution difference.
3. **Masked dims**: dims excluded at the new op point are reported as "not identifiable at this operating point without re-positioning".
4. **Scope bound** (§1): local closed-loop response of the current policy ≠ independent-plant gain matrix.

---

## 10. Expected Outcome & Next Steps

G1 valid response → G2 per-dim identification → G3 review → F1 controller redesign proposal.
G1 invalid → diagnose failure mode (δ too large / policy cancels too fast / response within replay tolerance / UNSTABLE_RESPONSE pattern) and report honestly.

Execution order: G0 (re-record op point, train=False) → G1 (10 runs) → gates assessment → G2 decision.

---

## 11. Sign-off Checklist (verdict §七, frozen)

| Item | Status |
|---|---|
| R5 closed-loop ID direction | APPROVED |
| Replay-from-start | APPROVED |
| Finish classification fix | APPROVED |
| Fixed-mask idea | APPROVED_WITH_CORRECTION |
| 10-run common-mode screen | APPROVED_AFTER_REVISION |
| 10 runs = six-dim identification | REJECTED |
| sham-drift threshold | REJECTED |
| Fall-run exclusion | REJECTED |
| train=True main experiment | REJECTED |
| train=False main experiment | APPROVED |
| F1 controller redesign | BLOCKED pending valid R5 |
| F2/F4, reference pretrain, PPO long-train | BLOCKED |

---

## 12. v2.1 Change Log (verdict item → fix)

| # | Verdict item | Fix in v2.1 |
|---|---|---|
| P0-1 | 6 dims same δ ≠ 6 independent channels | §6 G1 qualified as COMMON_MODE_SCREEN; per-dim ID deferred to conditional G2 (+12 runs) |
| P0-2 | sham drift ≠ detection threshold | §5 ID3: paired diff is the response; zero tolerance from replay consistency; drift band removed |
| P0-3 | silent fall exclusion = survivor bias | §5 ID2: all runs in ledger; falls recorded with failure time + pre-fail response, marked UNSTABLE_RESPONSE |
| P0-4 | headroom ≠ effective actuation | §4.2: jnt_range semantics audit (physical vs target, clipping, torque saturation, oor/atlim semantics); four quantities recorded separately |
| §8.2 | Option B chosen | §2: op point re-recorded under train=False Challenge-reset; step index + mask re-determined; train=True demoted to control |
| §四 | staged execution | §6: G0–G3 frozen |
| §五 | ID0–ID4 criteria | §5: rewritten with odd/even decomposition; ‖d_even‖/‖d_odd‖ diagnostic not gate; INDETERMINATE state; slope-consistency ID4 |
| §六.1 | RNG pairing | §8.1 |
| §六.2 | actuation-time recording | §4.4 + §8.2 |
| naming | F1-15 historical | §3: archived as historical name; op state = rim≈22.2° |
| scope | causal boundary | §1 + §9.4 |