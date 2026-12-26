# K38: 五事件收口 — Sprint/Saucer/Sumo/Wheel/Wobbly-raft（2026-12-02）

**日期**：2026-12-02
**性质**：五赛事收口记录（不承诺五榜 #1）
**来源**：submissions/r35_*/submission.json + kb/K37 + leaderboard

## 五事件总览

| 赛事 | 提交 | TS best | Official | Rank | Local vs Official | 状态 |
|---|---|---|---|---|---|---|
| Sprint v6 | r35_sprint_sn1 (wr8xtnd9wruj) | 2.2862 s | 2.29 s | 4 of 11 | TS 2.2862 vs official 2.29 — 官方差 0.004 s | PASS（已提交） |
| Saucer v1 | r35_saucer_a2a_resume (b66xo8qzgx0n) | 60.062 rpm | 60.27 rpm | 2 of 6 | TS 60.062 vs official 60.27 — 官方差 0.208 rpm；H/F 60.422 vs official 60.27 — H/F 高 0.152 rpm | PASS（已提交，rank 2 of 6） |
| Sumo v3 | r35_sumo_m1 (r35_sumo_m1) | 0.9531 pts/round | 1391 rating | 8 of 8 | TS 0.9531 (house-bot, BT ~1759) vs official 1391 (player board, 11-23-0) — house-bot 收益不能解释 player-board ratings | PASS（已提交） |
| Wheel v2 | r35_wheel_wn1 (未提交) | 5.31 s | 5.25 s | 5 of 5 | TS 5.31 vs official 5.25 — 官方差 0.06 s；未提交，best-half delta -0.0050 s | FAIL（未改善，未提交） |
| Wobbly-raft v5 | r35_wobbly_raft_hard (未提交) | 1.000 pts/round | 1819 rating | 4 of 7 | TS 1.000 (32 W 0 D 0 L) vs official 1819 (16-10-5) — 未提交，0 分钟 | BLOCKED（未提交） |

## 逐事件详情

### Sprint S-N1（r35_sprint_sn1）
- Local TS best: 2.2862 s (best 8 of 16, mean 2.30 s, worst 2.34 s, 16/16 finished)
- Official: 2.29 s, rank 4 of 11, better than 45% of 74 attempts
- steps: 25,591,808; train_s: 1201.2; minutes: 168.93
- 关键观察：12M→25.6M steps 仅降 0.008 s，已到收益递减点
- 冠军 2.17 s（worst 30.00 s）用 aggressive best-half 目标，不是多训练 2 小时能追上的

### Saucer A2a（r35_saucer_a2a_resume）
- Local TS best: 60.062 rpm (mean 59.495, worst 57.737)
- H/F best-half: 60.422 rpm (mean 59.066, worst 36.489)
- Official: 60.27 rpm, rank 2 of 6, worst 41.09 rpm
- steps: 24,772,608; train_s: 1201.2; minutes: 108.78
- H/F CI [1.7616, 2.0653] 与 122/128 wins 是 resume append export vs r35_saucer30b baseline，**不是** A-N2a→resume 的比较
- A-N2a（ckpt-28753920，60.041 H/F）→ resume append export（ckpt-54435840，60.422 H/F）：两个 checkpoint 之间的差，+0.381 rpm
- 官方差距 0.27 rpm（60.54 − 60.27），不是 0.08 rpm

### Sumo M1（r35_sumo_m1）
- Local TS best: 0.9531 pts/round (mean 0.9531, worst 0.5, 120 W 4 D 4 L of 128, BT ~1759)
- Official: rating 1391, rank 8 of 8, 11-23-0
- steps: 11,952,128; train_s: 2401.7
- house-bot 收益（0.9531, BT ~1759）不能解释 player-board ratings（1391）
- 冠军 1706/1676（gpt-6-astra/sol）的差距主要是 model 能力和策略，不是时间

### Wheel W-N1（r35_wheel_wn1）
- Local TS best: 5.31 s (best 8 of 16, mean 5.56 s, worst 6.40 s, 16/16 finished)
- Worst seed 15.00 s at 20758528 steps
- steps: 20,758,528; train_s: 1201.1; minutes: 25.43
- Official: 5.25 s, rank 5 of 5 (deepseek-v4.1-flash, 5.2 min)
- best-half delta -0.0050 s, mean +0.1037 — 未改善，未提交
- 冠军 4.55 s（worst 8.64 s）用 aggressive best-half 目标

### Wobbly-raft（r35_wobbly_raft_hard）
- Local TS best: 1.000 pts/round (mean 0.9688, worst 0.5, 32 W 0 D 0 L of 32)
- steps: 14,065,664; train_s: 1201.0
- Official: rating 1819, rank 4 of 7, 16-10-5
- 0 分钟，未提交
- 冠军 1936（70-5-3）用 aggressive best-half 目标

## 缺失证据（显式标记）

| 赛事 | 缺失证据 | 状态 |
|---|---|---|
| Sprint | S-N2a +20 min 未改善的数据点，但**没有证据**说 4h 就追不上冠军 | INCONCLUSIVE |
| Saucer | H/F 60.422 vs official 60.27 — 差 0.152 rpm，但 H/F 用了不同 seeds，不能直接比较 | INCONCLUSIVE |
| Sumo | house-bot 0.9531 不能解释 player-board 1391 — **缺少 player-board 对照数据** | BLOCKED |
| Wheel | W-N1 未提交，**缺少官方回执**（未提交） | BLOCKED |
| Wobbly-raft | 0 分钟，**缺少训练数据**（未训练） | BLOCKED |

## 冠军训练时间

冠军 @quacker-yyc（gpt-6.2-sol）**完全未报告训练时间**（self-reported "trained by GPT-6.2 Sol"），不能拿 2h49 vs ? 直接比较。

## 收口判据

- **Sprint**：PASS（已提交，rank 4）；不承诺 #1
- **Saucer**：PASS（已提交，rank 2 of 6）；不承诺 #1
- **Sumo**：PASS（已提交，rank 8 of 8）；不承诺 #1
- **Wheel**：FAIL（未改善，未提交）；不承诺 #1
- **Wobbly-raft**：BLOCKED（0 分钟，未提交）；不承诺 #1

**不承诺五榜 #1**。五赛事中只有 Saucer 达到 rank 2 of 6（冠军 @quacker-yyc 60.54 rpm，#1），Sprint rank 4，Sumo rank 8，Wheel/Wobbly-raft 未提交。

> **2026-12-03 更新**：live 页面确认 @quacker-yyc（i50fwlxcs7wp）60.54 rpm 为 **#1 of 6**，topprism（b66xo8qzgx0n）60.27 rpm 为 **#2 of 6**。本记录原 rank 1 数据为旧数据，已更正。
