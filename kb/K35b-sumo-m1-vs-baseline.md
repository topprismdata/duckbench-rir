# K35b: Sumo M1 vs baseline（H seeds 400-463，house:hard）

> 编号溯源（2026-12-06）：本文档原误编号 K35，与 `K35-ppo-training-knowledge-2026-11-30.md` 冲突（JSONL 引用指向后者）。改名 K35b，内容未动。

## 实测（2026-12-01）

| 臂 | points | won | lost | drew | round win rate | first spot | swapped |
|----|--------|-----|------|------|----------------|------------|----------|
| M1 (r35_sumo_m1) | 111½ | 108 | 13 | 7 | 84% | 54 | 57½ |
| baseline (r35_sumo_hard_40) | 86 | 77 | 33 | 18 | 60% | 42 | 44 |

Δ = +25½ points，+31 round wins，−20 losses，+24 pp win rate。

## 结论

M1 在 H seeds (400-463) 上显著优于 baseline（house:hard）。

## 提交

- M1: swiufprmak4f（rating 1353，rank 8，1–5–0）
- baseline: hzkoxs4137e5（rating 1384/1392，rank 8）
