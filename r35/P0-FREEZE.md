# P0 基线冻结与启动前检查（2026-12-01）

## 基线 Checkpoint 哈希（冻结）

| 赛事 | submission | ckpt_sha256 | best | best_steps | TS seeds |
|------|-----------|-------------|------|------------|----------|
| Sprint | r35_sprint_w30 | c63e2eea5af81ef989c84dce8e3d791d89349aa3e1a8dc699009f4e2edf6544a | 2.2965 s | 11255808 | 100-115 (16 seeds) |
| Sumo | r35_sumo_hard_40 | eac5f88d656764f89ad6121c7cca488ffdb5c5023b1c5e5141be2911bcb0c9a7 | 0.8633 pts | 7503872 | 100-131 (32 seeds) |
| Wheel | r17_w741 | 23a4c10448064c954c5b6c793ee522dba49f0fd36e1aac9912d0abff16dc411c | 5.32 s | 253952 | 100-115 (16 seeds) |
| Wobbly-raft | r35_wobbly_raft_hard | 577e958c9663ae6d8c2516d49e7a7cc810921a5727014a556335db781cd1cd4b | 1.0 pts | 5505024 | 200-215 (16 seeds) |

## 训练 seed 与 init

| 赛事 | seed | config | init |
|------|------|--------|------|
| Sprint | 924 | configs/e4/sprint_w30.py | submissions/r31_L4/last.pt |
| Sumo | 101 | configs/e4/sumo_hard.py | submissions/r35_sumo_hard/last.pt（r35_sumo_hard_40 自己的 init） |
| Wheel | 741 | configs/wheel/baseline.py | None |
| Wobbly-raft | 101 | configs/e4/wobbly_raft_hard.py | submissions/wobbly-raft1/last.pt |

## --init 恢复状态验证（四个 submission 实测）

--init 恢复：Policy weights（actor）、Observation normalizer std（obs_normalizer._std）、
Action std（distribution.log_std_param）、Critic weights（critic）。
--init 不恢复：Optimizer state（fresh optimizer）、LR（restart）、Critic warm-up（restart）。

| submission | opt.pt | Optimizer 可恢复? |
|-----------|--------|------------------|
| r35_sprint_w30 | 无 | 不可恢复（fresh optimizer） |
| r35_sumo_hard_40 | 无 | 不可恢复（fresh optimizer） |
| r17_w741 | 有 | 可恢复（--resume，非 --init） |
| r35_wobbly_raft_hard | 有 | 可恢复（--resume，非 --init） |

## Wheel 基线噪声标定（bg_212 + official + TS）

| 来源 | 结果 | 种子数 | worst | 指标 |
|------|------|--------|-------|------|
| Official (j923hn213ltn) | 5.248 s | 24 | 7.54 s (test_run 23) | best 12 of 24 |
| Local eval (bg_212) | 5.281 s | 32 | 7.12 s (seed 14) | best 16 of 32 |
| TS eval (r17_w741) | 5.32 s | 16 | — | best 8 of 16 |
| TS eval (r35_wheel_w30) | 5.31 s | 16 | — | best 8 of 16 |
| TS eval (r35_wheel_w50) | 5.37 s | 16 | 5.90 s | best 8 of 16 |

TS 评估噪声 ≥ 0.06 s（同一权重 ckpt-0253952 在 seeds 100-115 上跑出 5.31/5.32/5.37）。
Local eval 是确定性的（bg_212 重跑 5.281 字节一致）。
Decision metric = 确定性 local eval (seeds 8-39) + best-16-of-32 bootstrap。

Wheel 最小实质性提升门槛（两部分规则）：
(i) Paired per-seed Δ on seeds 8-39 with 95% CI excluding 0（computed when both arms exist）；
(ii) |mean Δ| ≥ 0.084 s（seed-set generalization noise，Δ of two independent seed-set draws of the SAME policy）。
TS eval noise（≥0.06，stochastic）单独记录，不用于判定。
Input array = /tmp/wheel-eval.json（seeds 8-39，32 seeds，best-16-of-32 mean = 5.281 s）。

## Sprint H/F 池定义

| 池 | 种子范围 | 用途 |
|----|----------|------|
| S 池 | 8-71 (best-half) | 候选筛选 |
| H 池 | 128-191 | Holdout 配对比较 |
| F 池 | 256-319 | Final 独立最终种子池 |

## Sumo / Wheel / Raft H/F 池定义（冻结）

| 赛事 | S 池 | H 池 | F 池 | TS 池 |
|------|------|------|------|-------|
| Sumo | 8-39 | 400-463 | 512-575 | 100-131 |
| Wheel | 8-39 | 128-191 | 256-319 | 100-115 |
| Wobbly-raft | 8-39 | 128-191 | 256-319 | 200-215 |

注意：Sumo TS 池 100-131 与 Sprint H/F 池 128-191/256-319 有交集 {128..131}，
因此 Sumo 使用独立 H/F 池（400-463 / 512-575），与 TS 池不相交。

## 候选选择规则（冻结）

- 候选 = TS 池 EVAL_OPPONENTS 均值最优的 ckpt
- 同分 → 更早的 ckpt（较小 steps）
- H/F 池不用于候选选择
- 官方榜单不用于候选选择
- kit rank key: mean pts/round over EVAL_OPPONENTS, then worst, ties → earlier ckpt

## H/F 池使用历史

Sprint H/F 池只在 L3 上评过（LOCKED_BEFORE_H 2026-11-29T05:24Z）：
- H 池（128-191）：L3 2.325 / P1′ 2.361，Δ=−0.0360，64/64 胜，CI [−0.0409,−0.0318]
- F 池（256-319）：L3 2.324 / P1′ 2.361，Δ=−0.0376，61/64 胜，CI [−0.0418,−0.0335]
L4 和 r35_sprint_w30 只用 in-loop TS 选择，未在 H/F 池上评过。
Sumo/Wheel/Raft 未有 H/F 池评估记录。

## Wheel 30→50 消融合同

奖励函数从 30 变成 50，旧 Critic 可能不再准确估计新价值函数。
--init 恢复 Critic 权重但 LR 重启 + Critic warm-up 重新开始。
30/50 两臂必须使用一致的初始化合同（--init 相同 ckpt + 相同 seed）。

Control arm = wheel_w30.py --init r17_w741/ckpt.pt seed 741 20 min（r35_wheel_w30 是 WARM_MLP start
with std reset，不匹配）。judge both arms on local 8-39，不用 TS。

## Wheel 实际剂量（冻结）

| 臂 | config | init | seed | steps | train_s | sps |
|----|--------|------|------|-------|---------|-----|
| w50 | wheel_w50.py | r17_w741/ckpt.pt | 741 | ~17-18M (est) | 20 min | ~10-12k |
| w30 control | wheel_w30.py | r17_w741/ckpt.pt | 741 | 25.3M | 20 min | 21080 |

两臂必须在 MATCHED steps 处评估（如 5M / 10M / 12M），不用 best-of-run。
TS eval（≥0.06，stochastic）不用于判定。

## Wheel w30 控制臂结果（2026-12-01）

| 臂 | local 8-39 | finished | worst | best 16 mean | steps |
|----|-----------|----------|-------|-------------|-------|
| w50 (w_rim=50.0) | 5.305 s | 31/32 | 15 s (seed 24 DNF) | 5.305 s | 15.9M |
| w30 control (w_rim=30.0) | 5.318 s | 32/32 | 9.64 s | 5.318 s | 14.0M |
| init (r17_w741) | 5.281 s | 32/32 | 7.12 s | 5.281 s | 253952 |

两臂不如 init（Δ = +0.024 / +0.037，均低于 paired-comparison noise 0.084 s）。

## 续训 init 规则（冻结）

init = 最近一轮 select-best ckpt（非 last.pt）。
证据：Sumo 40min 续训 init 用 last.pt（最终 ckpt 0.7148），首个 eval 0.688 vs 20min 探针 best
ckpt-6004736（0.8164，frac 0.663）——从最弱起跑。Sprint/Wheel 同理。

- Sumo M1: --init submissions/r35_sumo_hard_40/ckpt.pt（best 0.8633 pts，step 7503872）
- Wheel w50: --init submissions/r17_w741/ckpt.pt（best 5.32 s，step 253952）
