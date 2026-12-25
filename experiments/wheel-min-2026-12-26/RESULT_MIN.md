# Wheel MIN RESULT — lineage mining NEGATIVE, wheel closure TOTAL (2026-12-26)

Prereg: PREREG_MIN.md (sha256 in PREREG_MIN.sha256, commit d15a7046). Owner auth: "重新授权"
(chat, 2026-12-26). Pools 1360+ NOT consumed (no candidate → no TS → no gate).

## Sweep
178 ckpts replayed zero-training (tools/theta_sweep.py, stride 4 over ~700 survivors in 4 dirs,
densify ±4 around θ ≥ 25.0; kit's own to_mlp converter; paired harness = WANG readout, champion
baseline 24.59° ± 1.19). 0 conversion errors. Top of the entire lineage:

| dir | ckpt steps | steady θ | falls | fin |
|---|---|---|---|---|
| r37_wheel_chain | 62,251,008 | 24.98 ± 1.13 | 0/4 | 4/4 |
| r37_wheel_chain | 53,256,192 | 24.68 ± 1.38 | 0/4 | 4/4 |
| r37_wheel_chain | 45,252,608 | 24.65 ± 0.99 | 0/4 | 4/4 |
| wheel-r37c | 21,250,048 | 24.55 ± 1.27 | 0/4 | 4/4 |

**CANDIDATES (θ ≥ 25.6, 0 falls, fin ≥ 3/4): 0.**

## The decisive negative
The chain's θ*-curriculum paid FULL penalty (λ = 0.9913 × 1.0, the (θ*−θ)₊² term saturated at its cap)
for 60% of training with θ* = 30.5° — and the mid-stage ckpts' replayed attractors still sit at
~24.5°. There never was a high-angle basin to wash out: not at rest (K134), not after flat pretraining
(L3), not under a permanent climb reward (WANG), and not even DURING full-strength θ-target training
(MIN). The ~23.5–25° attractor is structural to this duck/program/wheel geometry.

## Verdict per prereg
**Wheel closure TOTAL**: five axes (K122 feed, K125 duration, K134 restart, L3 pretrain, WANG reward)
+ lineage mined (MIN). All wheel mechanism classes tested within this duck/program/morphology are
exhausted; the 550 ms gap to #1 (4.53 s) requires a lever that changes the gait's structural attractor,
which none of the accessible knobs (program skills, feed terms, rewards, training history, checkpoints)
provide. Standings stand: #3, 5.08 s, champion mv_d1c7ce1fb098, pools 768+/1104+/1360+ all untouched.

Any future wheel compute requires NEW owner authorization naming a mechanism outside everything above
(e.g., an officially valid program/gait representation change not expressible in the current skill set).

Evidence: min-sweep.json (178 rows, machine-readable).
