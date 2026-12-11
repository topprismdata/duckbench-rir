# K62 · Sprint 预算/MLX 回退陷阱、best-8/16 全表与方向修正（2026-12-11）

> **本文件已按 2026-12-11 的后续证据重写**（初版结论作废，见 §1 失效说明）。首版把「2.28 是 warm-start 局部最优」「解锁 lr 反而退化」写成结论，现降级为**不可判定**。

## 1. 失效说明：初版结论为什么作废

初版 K62 依据两个实验臂：`ab_sn_nov0`（对照）与 `ab3_unlock`（解锁）。**对照臂是坏跑**：

- `logs/ab_sn_nov0.log` 末尾：`WARNING: MLX learner failed: MLX process gone (BrokenPipeError, exit code -15). Continuing on the CPU learner (rsl_rl, serial) from the last synced weights.`
- 该 MLX 子进程在 `t 440s` 被 **SIGTERM(-15)** 杀掉 → 训练循环回退到 CPU learner → 跑在 5,873,664 steps / 454 s 收尾，输出 `Training didn't help: start 2.28 s -> trained 2.29 s`。
- 这**不是**一次满 20 min 的 MLX 跑，`budget.json` 的 `limit_minutes: null`、env 无 `DUCK_RL_DEADLINE_EPOCH` ⇒ 与预算/截止无关，是**信号**（reaper 的进程组清理）。
- 杀掉解锁臂的是同类 reaper（本轮我手动停的 `ab3_unlock` 到 14.5M steps / 976 s）。
- ⇒ 「解锁 lr 退化」「2.28 是局部最优」两个结论**都失去证据基础**（对照无效 + 解锁臂被截断且配方不同：`LR_FIXED=1e-4` vs t1-a1 的自适应）。

**有效参照是 `t1-a1`**：同一 `configs/sprint/sn_chain.py` 配方 + `init submissions/r38_sprint_sn3/last.pt` + seed 1201 + **MLX 满 20 min（train_s 1201.5 s / 19.3M steps）** → 本地 TS best-8/16 **2.2699**，官方 best-12/24 **2.27 s**（attempt `pvlitlb2p9yn`，2026-12-11，24/24 完赛，最差 2.32）。

## 2. 本轮最有价值的发现：adaptive lr 的 1e-5 地板**不是**瓶颈

`t1-a1` 的 checkpoint 内嵌状态：`schedule: adaptive`、`learning_rate: 9.9999997e-06`（**正是自适应地板**）、`steps: 17752064`。即**最好的一次跑，其 lr 最终也落在 1e-5**，却拿到 2.2699。

⇒ Gemini 的核心机制假设（「lr 被 DESIRED_KL=0.01 锁死是一切之因，必须解锁 lr」）**被有效参照证伪**：`CLM:sprint:lr-floor-not-blocker`。

## 3. best-8/16 全表（此前无人按同一口径对齐过）

从 `~/.duckbench-player/runs/*/run.json` 的 16 个 seed 逐条重算（best-8/16 = 最快 8 个 seed 的均值，与 kit 的 TS eval 口径一致）：

| label | steps | best8 | mean | best1 |
|---|---|---|---|---|
| ab2_sn_nov0（r38 起点基线，MLX 被杀） | 254k | 2.2873 | 2.3103 | 2.2783 |
| ab3_unlock（LR_FIXED=1e-4，被截断） | 254k | 2.3216 | 2.3443 | 2.2904 |
| r35_sprint_sn2a | 1.75M | 2.2879 | 2.3008 | 2.2770 |
| r40_sprint_lb | 21.8M | 2.2791 | 2.2949 | 2.2660 |
| t1-b1 | 1.75M | 2.2929 | 2.3153 | 2.2608 |
| **t1-a1** | **17.75M** | **2.2699** | **2.2852** | 2.2516 |

`t1-a1` 链随步数**单调改善**：2.2972(254k) → 2.2909 → 2.2859 → 2.2839 → 2.2794 → 2.2782 → 2.2774 → 2.2771 → **2.2699**(17.75M)；19.3M 未更优 ⇒ 最佳 ckpt 为 17.75M。**同一 basin 内继续训练仍在下降**，故「吸引盆不可逃」的读法同样作废。

**选择偏差提醒（引用即须带）**：本地 TS eval 用 seeds 100-115，而最佳 ckpt 又是按**同一组** seed 选出来的（`select="best"`）⇒ 2.2699 是**选择后**的最优值，乐观有偏；官方 24 隐藏 seed 的 best-12/24 才是裁决口径。本轮本地 2.2699 → 官方 2.27，偏差 +0.0001 s（很小但存在）。K51/K52 的 selection-seed overfit 风险同样适用：**任何本地 best-8/16 的比较都不能替代官方分**。

## 4. 本轮交付

- **提交** `submissions/r42_sprint_t1a1/`（t1-a1 的完整包：policy.mlp.json/.bin + program.json + submission.json；`pin` 与 policy 一起换为 `mv_d7b5ed59874a`，未与 r38 的 pin 混用），CLI：
  `node /Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/.bin/duckbench submit sprint submissions/r42_sprint_t1a1/submission.json`
  → **attempt `pvlitlb2p9yn` · 官方 2.27 s · 24/24 · better than 48% of 85 attempts**（输出提示「not your best attempt」⇒ 榜上另有一条更好的自家 attempt，待查）。
- **续训** `r43_sprint_t1a1_resume`：从 17.75M 的最佳 ckpt 续（session 2），同一 adaptive 配方、seed 1201、20 min，**以受监管服务运行**（不被 reaper 杀），目标越过 2.25。

## 5. 方向修正（覆盖首版）

- ❌ 不是 lr（最好的一次跑 lr 也在 1e-5 地板上）
- ❌ 不是「换起点 / 生存悬崖 / 动作先验」（同 basin 继续训练仍在改善）
- ✅ 是**跑满 + 不回退**：保证每次训练满 20 min、MLX 不被 SIGTERM、中途核 `train_s≈1200` 与 `MLX learner failed` 告警
- ✅ 其次才是奖励/目标层（GPT 的 hinge、密集速度奖励）与子赛 ROI（Sprint → Wheel → Sumo → Saucer → Raft，Gemini 排序仍成立）

## 6. 过程教训（三条，均已入 DEC/EXC）

1. **先查 EXC 表**（`DEC:sprint:exc-first`）：本轮 lr 解锁**本应**先查 K22 `EXC:sprint:lr3e-4`（**3e-4** 路线：发散）与 `configs/e4/a1.py`（同为 `LR_FIXED=1e-4` 的既有跑，其结果未入库）。**修正**：由于对照臂坏跑、本臂被截断，本次实验**既未再确认也未推翻** K22 的排除——初版写的「是 K22 的复现」属过度断言，已撤回。
2. **别用短 timeout 的 bash 调用托管长跑**（`OBS:sprint:mlx-sigterm-trap`）：非 setsid 的后台跑会被进程组清理 SIGTERM，MLX 子进程随之死 → 回退 CPU → 结论作废。做法：`setsid` + **受监管服务**（`o2ctl services`/`name`），跑完核对 `train_s` 与 `MLX learner failed` 计数为 0。
3. **外部评审是采样不是真理**（`ART:gemini-*` / `ART:gpt-ppo-ruling-2026-12-11` 存原文）：GPT 的目标错配诊断被采纳、其 hinge 处方被 Gemini 的稀疏悬崖论证降级；Gemini 的「lr 锁是根因」被本 KB 的有效参照证伪。原文入库才能这样逐条裁决。

## 7. 资产清单

- `configs/sprint/sn_chain_res.py`（sn_chain + 修好的 WARM_MLP 路径，`r20_sprintf80` 已不存在）、`configs/sprint/sn_unlock.py`、`sn_nov.py`、`sn_nov0.py`；
- `submissions/r42_sprint_t1a1/`（已提交的 2.2699 包）；`logs/ab_sn_nov0.log`（坏跑证据）、`logs/ab3_unlock.log`（被截断臂）；
- 外部评审原文：`kb/external/gemini-ppo-ruling-2026-12-11.raw.md`、`kb/external/gemini-pipeline-review-2026-12-11.raw.md`、`kb/external/gpt-ppo-ruling-2026-12-11.raw.md`；
- 证据链：`EXP:sprint:lr-unlock`→TESTED_BY→`HYP:sprint:lr-unlock`（INCONCLUSIVE）；`CEX:sprint:lr-unlock-invalidation`→REFUTES→`CEX:sprint:lr-unlock`；`CEX:sprint:lr-unlock`（WITHDRAWN）；`CLM:sprint:lr-floor-not-blocker`；`OBS:sprint:best8-leaderboard`；`OBS:sprint:mlx-sigterm-trap`；`ATT:sprint:r42_t1a1`；`DEC:sprint:direction-v2`。
