# K36: Sprint S-N1 探针 + R4 诊断（2026-12-01）

## Sprint S-N1（w_smooth 0.2→0.1，单变量）
- config: `configs/e4/sprint_sn1.py`，init `submissions/r35_sprint_w30/ckpt.pt`（best 2.30 s），seed 1202，20 min
- TS best 8/16: 2.29 s（baseline 2.30 s）
- local 8-39 (best-16-of-32): **2.295 s**（baseline 2.304 s，Δ=-0.009 s，paired CI [-0.0199,-0.0036]，median -0.015 s，24/32 seeds 改善）
- all-32: 2.310 s（baseline 2.322 s）
- 32/32 finished，worst seed 13 = 2.349 s
- **边际改善**，CI 不含 0，方向正确 → 过 Sprint 0.004 s 推进阈值

## Wheel W-N1（w_metric 20→30，单变量）
- config: `configs/e4/wheel_wn1.py`，init `submissions/r17_w741/ckpt.pt`（best 5.281 s），seed 1201，20 min — 运行中

## Saucer A-N1（w_spin 0.3→0.0，单变量）
- config: `configs/e4/saucer_a1.py`，init `submissions/r35_saucer30b/ckpt.pt`（best 58.48 rpm），seed 1203，20 min — 待启动

## R4 诊断（eval-only，无策略改变）
- Wheel init/w50/w30_ctrl（8-39）：5.281 / 5.305 / 5.318 s — 两臂均不如 init
- Sprint clip：term_max=7.50 every iteration（binding）；vx mean 1.87，max 2.23（0/217 > 2.5）；fwd 比例未测量
- Sumo 配对 eval（8-39，house:hard，64 rounds）：M1 52½–11½ (48W/7L/9D, 75%) vs baseline 46–18 (42W/14L/8D, 65.6%)，Δ=+6½ pts
- Saucer r35_saucer30b（8-39）：58.489 rpm，高低种子差 15 rpm（59.075 vs 44.15）
- Raft r35_wobbly_raft_hard（8-39，house:hard，64 rounds）：60–4 (94%)

## 关键观察
- Sprint S-N1 的改善边际（~0.01 s），但方向正确 + CI 不含 0
- Wheel 已无显著改善路径（w_rim 30/50 均不如 init）；W-N1 为最后单变量
- Sumo M1 局部改善 + 榜位退步的背离需 M2/M3 对手池消融解决
