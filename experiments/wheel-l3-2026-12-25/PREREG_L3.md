# Wheel L3 two-phase prereg (raw host: flat pre-train → wheel) — frozen 2026-12-25, before any L3 run

Reopening per K125 closure clause: L3 (raw host two-phase, ≥2 h) allowed iff L3-G01..07. Mapped below.
Owner authorization (L3-G07): owner instruction 2026-12-25, this chat: "那就做 L3 的两阶段方案吧".

## L3-G01 新机制证据（非仅 L2 失败）
Three NEW mechanism facts, all measured (artifacts under evidence/):
1. **Arm A slow-start / plateau bottleneck** (wheel-rf1 TS curve, home/runs/wheel-rf1/ts_eval.jsonl):
   first ~23.5M steps (≈33 min of 60) at TS 15.0 (0/16 finished), then 12.56 → 8.51 → 7.89 → 7.29 → 7.04;
   ended at steady θ 19.18° vs champion 23.4°. The from-stock raw-host run spent ≥1/3 of its budget
   learning raw-host locomotion, never reached the champion basin (specific-stage optimization bottleneck
   — the G01 admissible signal class).
2. **Arm B OOD diagnosis** (K122): walk-stand wheel move (sol@1) in raw host falls at 0.34 s — raw host
   changes the obs mask (slots 55/56 differ by 1.1 at tick 0) and drops the WalkController yaw loop.
   Warm-transplant from walk-stand is a distribution mismatch, not a feed idea failure.
3. **Zero-shot probe (new, today)**: a raw-host-NATIVE flat gait (base-run-forward@2, flat vx 1.01 m/s,
   0/32 falls on floor) in the wheel raw-host program: 0/4 finish, falls 1.3–1.7 s
   (evidence/zeroshot-flat-raw-wheel.json). So NEITHER a walk-stand gait NOR a flat raw gait is
   wheel-competent zero-shot: the wheel gait must be trained, and L3's question is whether a raw-host
   flat pre-train is a better initialization for that training than stock (arm A) — a falsifiable
   initialization question, not "more training".

## L3-G02 两阶段目标、切换条件、可证伪预测
- **Stage 1 (flat pre-train, raw host)**: `train.py --config configs/base/move.py --set BASE_MOVE=walk_forward
  --label wheel-l3-s1-flat --minutes 30 --seed 1220` (sprint flat floor, HOST raw, command vx drawn
  0.25–0.45 raw units with export cmd 0.35 — the same slot semantics the wheel raw host feeds at 0.4;
  stock alpha_walking warm start; export = last weights per base-move convention).
  Stage-1 gate (frozen, zero-training): `tools/track_check.py --submission submissions/wheel-l3-s1-flat
  --set BASE_MOVE=walk_forward --command "vx=0.4" --episodes 8` → falls ≤ 1/8 AND mean forward vx ≥ 0.25 m/s
  (stock alpha_walking baseline measured today under the same harness: vx 0.187 m/s, 0 falls — the gate
  demands a learned raw-host gait beyond stock). Kill criterion (lever table): FAIL → stop, no stage 2.
  Falsifiable prediction: stage-1 reaches the gate within 30 min (the kit's base-move recipe is designed
  for ~20 min; arm A needed 33 min inside the wheel just to stand).
- **Stage 2 (enter wheel, raw host + feed)**: `configs/wheel/l3_stage2_wheel.py` (single variable vs arm A:
  WARM_MLP = stage-1 export instead of stock), `--label wheel-l3-s2-wheel --minutes 60 --seed 1221`,
  smoke 2 min first. Predictions: (i) first TS finish by minute ≤ 15 (arm A: ~33 min) — transfer-efficiency
  read; (ii) S-gate pass; (iii) mechanism: steady θ > arm A's 19.18°, target ≥ champion's 23.4°.

## L3-G03 raw host vs existing path zero-training equivalence check
`tools/parity.py --challenge wheel --program wheel-raw-feed --node run --mlp <wheel-rf1 raw move>
--raw '{"vx":0.4}' --seeds 1000-1002 --ticks 1,10` → max |dqpos| row0 1.23e-08, after 10 ticks 2.35e-08,
metric diff 0.0; sensitivity: the walk-stand mirror instead diverges 1.05 (proves the check catches a
wrong host). Python raw-host env == TS raw-host sim (evidence/parity-wheel-raw.json). Stage 1 uses the
same raw host contract on sprint (kit's own base-move recipe).

## L3-G04 依据（区别于延长训练）
Not "more minutes": two-phase splits the learning problem — stage 1 acquires raw-host locomotion on
flat ground (cheap, stable, same obs mask/command slots), stage 2 spends its full 60 min on the wheel
task starting in-distribution. Arm A's curve (fact 1) shows from-stock wasted the budget on stage-1's
job; arm B (fact 2) shows the warm-start alternative is OOD. Longer wheel training from stock is
explicitly NOT claimed.

## L3-G05 冻结池、候选选择、最大预算
- Stage-1: budget 30 min, no TS eval (base-move convention: export = last weights).
- Stage-2: budget 60 min + 2-min smoke; TS eval seeds 100-115 every_s=50 select="best" final=True
  (wheel precedent; wheel TS is a continuous finish-time metric — no saturation tie, P2 n/a); candidate
  = kit export; provenance check after export (pin == mv hash of the selected ckpt's weights, P4).
- Fresh pools (never touched by any wheel eval; wheel consumed ≤639 + 704-767 reserved + 1000-1063
  zero-training replay + 1100-1103 zero-shot probe): **S = 768-895 (128 seeds)** primary gate;
  **C = 896-1023 (128 seeds)** confirmation, accessed only if S passes AND mechanism θ lifted.
- Power (P3 arithmetic, sd 2.5041 from S3 panels): n=128 → CI half-width ≈ 0.43 s; the gate therefore
  effectively certifies a ≥ ~0.45 s improvement — the region of the 0.55 s gap to #1. A smaller true
  gain will FAIL the gate honestly; no post-hoc pool extension.

## 门（一次读数）
- **S gate (primary)**: 128 paired (candidate − champion mv_d1c7ce1fb098, DNF=15 s, official CLI,
  isolated DUCKBENCH_HOME + NO_UPLOAD, same pool): mean Δ ≤ −0.084 s AND paired-t 95% CI upper < 0.
- **Mechanism kill rule (mirror K125)**: same-pool Python-env replay steady θ (2 s→finish): if candidate
  θ ≤ champion's same-pool θ → basin not lifted → negative & stop even if S passes (disclose both).
- **C confirm (only if S passes AND θ lifted)**: 128 paired, direction gate mean Δ < 0, disclose CI/DNF.
- Validity: state=done, stopped=="minutes", train_s ≥ 3300, export pin ≠ mv_d1c7ce1fb098, provenance
  check pass.

## L3-G06 关闭规则（无默认滚入 L4）
- Stage-1 gate FAIL → stop; record L3 negative (phase-1 bottleneck not cleared); no stage 2.
- Stage-2 S gate FAIL or θ not lifted → record L3 negative; raw-host two-phase line CLOSED; wheel
  training line stays closed (K125); no default roll into L4 (L4 independently closed by K134);
  no pool extension, no re-reads, zero submission.
- Full PASS (S + θ lifted + C) → submission requires separate owner approval (this prereg does not
  authorize submission).

## L3-G07 owner 单独授权
Owner instruction 2026-12-25 (this chat): "那就做 L3 的两阶段方案吧" — authorizes the L3 two-phase
plan above (both stages + gates). Submission of any resulting candidate still needs separate approval.
