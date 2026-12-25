# Wheel L4 prerequisite probe PREREG (2026-12-25, frozen before the full probe; smoke already run)

## Question
L4 reopening clause (K125 / docs/specs/2026-12-24-wheel-next-lever-literature-synthesis.md §4):
「不重开：除非有 bank 在 θ≥26° 稳态的零训练证据」。
Does the CURRENT champion policy (r37_wheel_chain_champ, mv_d1c7ce1fb098, 5.08 s submitted) have a
zero-training quasi-steady state at θ ≥ 26° — a state that, restored via bank_state (bit-exact
fidelity gate), the policy either HOLDS for 10 s or drops back (FELL_BACK)?

## Method (zero training, zero submission, zero official budget)
Script `probe_l4_bank.py` (same mechanics as r37_wheel_theta/probe_high_angle.py, policy swapped from
the frozen r17 ckpt to the current champion):
1. capture: champion replay on seeds 8-39 (decision pool) + 1000-1063 (fresh, zero-training replay
   only), first 48 episodes (32+16), recording full sim state per tick.
2. select per band b ∈ {26.0, 26.5, 27.0, 28.0, 29.0, 30.5}: window [b-0.75, b+0.75], quasi-steady
   candidate = min |rim - v_eq(θ)|, tie latest tick.
3. fidelity gate: restore via bank_state, replay recorded actions, PASS iff max|Δqpos| ≤ 1e-6 and
   max|Δqvel| ≤ 1e-6 over ≥ min(50, remaining) ticks (bit-exact as in P0-FREEZE §8.1).
4. arm: restore + free policy 500 ticks (10 s at 0.02 s/tick): HELD = timed out with min θ ≥ b-0.75;
   FELL_BACK = θ crossed below b-0.75; TIPPED = fall; FINISHED = crossed the line.

## Decision (frozen)
L4 reopen evidence = EXISTS band b ≥ 26.0 with candidate θ ≥ 26.0, fidelity PASS, arm HELD.
Otherwise (all bands FELL_BACK/TIPPED with PASS fidelity): L4 stays CLOSED — no zero-training
θ≥26° steady bank state exists for the champion; reopening L4 requires a new mechanism or a
trained-bank prereg, not this probe.
Honest note: smoke run (8 seeds, arm 300 ticks) already showed all bands FELL_BACK and is disclosed;
the full probe is the frozen read on 48 episodes × 500 ticks. No post-hoc edits to the decision.
