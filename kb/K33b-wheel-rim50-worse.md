# K33b: Wheel w_rim 30→50 未改善（r35_wheel_w50）

> 编号溯源（2026-12-06）：本文档原误编号 K33，与 `K33-robot-simulation-knowledge-system.md` 冲突（JSONL `CLM:K33:*` 指向后者）。改名 K33b，内容未动。

## 实测（2026-12-01）

| 臂 | local 8-39 | finished | worst | all-32 mean | best 16 mean | steps |
|----|-----------|----------|-------|-------------|-------------|-------|
| w50 (w_rim=50.0) | 5.305 s | 31/32 | 15 s (seed 24 DNF) | 5.741 s | 5.305 s | 15.9M |
| w30 control (w_rim=30.0) | 5.318 s | 32/32 | 9.64 s | 5.664 s | 5.318 s | 14.0M |
| init (r17_w741) | 5.281 s | 32/32 | 7.12 s (seed 14) | 5.486 s | 5.281 s | 253952 |

TS eval（seeds 100-115，best 8 of 16）：5.36–5.58 s，不如 init 的 5.32 s。

## 配对 per-seed Δ（w50 vs init，seeds 8-39）

| 指标 | 值 |
|------|----|
| best-16-of-32 Δ | +0.024 s |
| all-32 mean Δ | +0.255 s（seed 24 DNF 15 s 主导） |
| median Δ | +0.020 s |
| 95% CI | [−0.437, +2.238] s |

31/32 finished seeds 的 median Δ = +0.020 s，低于 paired-comparison noise 0.084 s。

## 结论

w_rim=50.0 未改善。w_rim=30.0 控制臂也未改善。两臂均不如 init。

## 实际剂量

| 臂 | steps | train_s | sps |
|----|-------|---------|-----|
| w50 | 15.9M | 1201.5 | ~13k |
| w30 control | 14.0M | 1201.2 | ~11.7k |
| r35_wheel_w30（旧，WARM_MLP start） | 25.3M | 1200.8 | 21080 |
