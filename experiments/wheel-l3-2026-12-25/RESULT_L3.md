# Wheel L3 RESULT — raw host two-phase: NEGATIVE, line closed (2026-12-25)

Prereg: PREREG_L3.md (frozen sha256 in PREREG_L3.sha256, commit 495ac2d6). Pools 768-895 / 896-1023
were NOT consumed (S gate died at the TS stage before any official-pool spend).

## Runs
- Stage 1 `wheel-l3-s1-flat` (configs/base/move.py BASE_MOVE=walk_forward, 30 min, seed 1220, raw host):
  **PASS** frozen gate — track_check vx=0.4: **0.395 m/s, 0/8 falls** (gate ≤1/8, ≥0.25; stock
  alpha_walking same-harness baseline 0.187). Evidence: evidence/s1-status.json, gate output in session log.
- Stage 2 `wheel-l3-s2-wheel` (configs/wheel/l3_stage2_wheel.py = arm A config with single variable
  WARM_MLP=stage-1 export, 60 min, seed 1221, smoke passed): state=done, 60:40 wall,
  **9.67M steps** (sps 1.8k→2.5k, TS eval overhead), std 0.120→0.111. Evidence: evidence/s2-status.json,
  evidence/s2-ts-eval.jsonl.

## TS curve (seeds 100-115, every 50 s): 32/32 evals = 15.00, 0 finishes
Arm A (stock warm start, K122) produced its first TS finish at ~23.5M steps. Prereg prediction (i)
"first TS finish by minute ≤ 15" **falsified**: 0 finishes in the entire 60 min.

## Why (training-log forensics)
- Falls: 17.6/1k (it 0) → 0 by it 600 (4.9M steps); ep_len at 750 cap. The warm start DID transfer
  raw-host stability: the duck stands on the wheel.
- But vx ≈ 0 throughout (0.073 → 0.003 → −0.001 m/s), reward_step stays negative (−0.18 at end):
  **the duck learned to stand still on the wheel, never to rotate the rim.**
- Zero-training replays of the export (pin mv_221d265fb438 ≠ champion mv_d1c7ce1fb098; submission
  valid: challenge wheel v2, host raw, wheel-raw-feed program, cmd vx 0.4):
  - wheel program: **vx −0.034 m/s, 4/4 falls** (replay harness with reset noise)
  - flat program (retention check): 0 falls, 0.24–0.43 m/s — flat gait survived wheel training.

## Gate verdicts
- S gate: **FAIL** (candidate mean 15.0 DNF vs champion ~7.04 — unpassable; pool not spent).
- Mechanism kill rule: would fire (no θ basin at all — rim never rotates).
- Validity: state=done ✓, single-variable vs arm A ✓ (config diff = WARM_MLP only), export pin ≠
  champion ✓.

## Closure per L3-G06
- **L3 (raw host two-phase) CLOSED — negative.** Falsified mechanism: flat raw-host pretrain
  transfers *stability* but not *rim rotation*; the wheel's specific-stage bottleneck (getting the
  drum spinning, θ basin > 23.4°) is not seeded by flat locomotion.
- Wheel training line stays closed (K125); no default roll into L4 (independently closed by K134);
  no pool extension; **zero submission** (G07: submission would need separate owner approval anyway).
- Remaining wheel lever per K134: none in-training; wheel effort would need a genuinely new
  mechanism class (and fresh owner authorization).

## Honest caveats
- Stage 2 ran 9.7M steps vs arm A's ~23.5M to first finish (slower sps from TS eval + wall-clock
  budget identical). The falsification stands on the prereg's own ≤15-min prediction, but a
  longer stage-2 budget is an untested variant — recorded, not recommended (arm A's own ceiling
  7.04 s already missed the gate; a warm-start repeat would need to beat the G2 gate, not arm A).
- Training env showed 0 falls late; replay harness shows 4/4 — reset/noise distribution differs
  between training and replay; both agree there is no forward rim motion.
