# K74 · Sprint 进线段：结构免费、权重无关、训练才有（2026-12-12）

> 证据等级：**MEASURED**（全部读数来自官方 CLI `simulate sprint`，ghb-dell 同机同种子 32/8–39 个种子；
> 零训练对照与伪证器均在本机复跑，不引用推演）。本篇是 DG-1 `A2R` 的前置测量与负知识。

## 0. 出发点（K70 的账）

- 我方官方回执 **2.233 s**（attempt `hxzlzqhcks5n`，K72）；榜首 **2.169 s**（@quacker-yyc）⇒ 缺口 **≈63–64 ms**。
- K70 §3 逐帧对账：冠军与我方在 0.5/1.0/1.5/2.0 m 几乎同步（差 0.03–0.04 m / 0.5 s），
  缺口集中在 **2.0→2.2 s 的进线段**：冠军维持 ~2.78 m/s 到线，我方 2.49 m/s，**占 78 ms 总差的 ~65 ms**。
- K70 §5：**多相位结构（A2）是两个独立冠军身上唯一共同的结构性差异**，优先于 A1；A3′ 改写为
  「进线段稳态速度维持（1.8 s→线不减速）」。

## 1. 零训练对照：t≥1.8 的相位交接在我方最好权重上也免费

组装：`drive`(DG-11R) → `finish` @t≥1.8，`recover`→BACK；**finish 节点绑定与 drive 同一个权重**
（不做任何再训练），官方 CLI，ghb-dell，种子 32–63。

| 变体 | 图结构 | result | finish_t 变动种子 | 跌倒 | 完赛 |
|---|---|---|---|---|---|
| A | 单节点（官方 DG-11R program） | **2.229** | — | 22 | 32/32 |
| B | drive→finish@1.8，同一权重 | **2.231** | 8/32（差值均为 0.01 s，舍入级） | 19 | 32/32 |

⇒ **结论（MEASURED）**：相位交接本身不花时间；此前 K70/phase-structure 的「t≥0.3 入口损失 0.07 s + 12 seed」
只发生在**早于 0.3 s 的入口**（重入训练控制器的历史/指令上下文不匹配），1.8 s 入口是免费的。
⇒ 推论：**那 65 ms 不是结构成本**；要么是 finish 段的速度行为（要训练），要么是别的机制。

## 2. 伪证器（DG-1 的便宜前置门）：换 finish 权重无效

同一组装（drive=r48），只替换 finish 节点绑定的权重，官方 CLI，ghb-dell，种子 8–39（32 个）：

| finish 权重 | result | finish_t 中位 | finish_t 均值 | 跌倒 | 完赛 |
|---|---|---|---|---|---|
| dg11r_sc60 | 2.270 | 2.285 | 2.288 | 18 | 32/32 |
| r40_sprint_lb | 2.274 | 2.290 | 2.297 | 12 | 32/32 |
| r42_sprint_t1a1 | 2.276 | 2.290 | 2.296 | 17 | 32/32 |
| r44_sprint_seed1203 | 2.275 | 2.295 | 2.296 | 18 | 32/32 |
| r45_sprint_hinge | 2.273 | 2.290 | 2.292 | 17 | 32/32 |
| r47_sprint_control_long | 2.277 | 2.290 | 2.297 | 16 | 32/32 |
| **r48_sprint_hinge_long（对照 r48/r48）** | **2.274** | **2.290** | 2.294 | 18 | 32/32 |
| r50_q24 | 2.273 | 2.290 | 2.292 | 14 | 32/32 |
| r52_launch_full | 2.273 | 2.290 | 2.292 | 21 | 32/32 |

⇒ **结论（MEASURED，负知识）**：**进线段不是「节点指派」问题**。九个既有权重（含我方最好权重）
装配后全部落在 **2.270–2.277**（极差 7 ms），finish_t 中位全部 2.285–2.295，完赛全部 32/32。
⇒ **DG-1 预注册伪证器取负分支**：不再对「换一个既有 move 当 finish」追加任何预算。
⇒ 剩下的唯一杠杆是**训练**：让一个在交接分布上训练的 finish move 学会「1.8 s→线不减速」。

## 3. DG-1 `A2R` 臂（进行中）

- 配置：`duck-rl/configs/sprint/dg1_a2r_hinge.py`（新写）
  - **单变量 = 被训练的节点**：`PROGRAM=programs/sprint-a2-deploy.json`（drive→finish@1.8→recover(BACK)），
    `TRAINED_NODE=finish`，warm start = r48 权重（`submissions/r48_sprint_hinge_long/policy.mlp.json`），
    交接分布 `ENV start="handoff"` + `home/banks/a2-finish-handoff.json`（t=1.8 / x≈3.2–3.37 m）。
  - **奖励 = r48 自己的 hinge 配方**（逐字取自 `configs/sprint/sn_chain_hinge.py`：`w_prog=3.0`、
    forward clip 2.5、`w_smooth=0.1`、`w_fast=40`、`fast_q=2.35`）。
    ⇒ 与被杀的旧 A2 的差别就是「奖励配方 + 时长」两项（旧 A2 用控制奖励且 2.52 min 被 SIGTERM）。
  - **TS 选带 = 8–39**（官方 "choose" 带）。**不用 456–471**：那一条已被 A2/A3 的 in-loop 选择用过。
- 运行：`--minutes 30 --learner mlx --seed 1204 --ts-every-s 30`，Mac 本机；起点 TS = **best 16 of 32 2.27 s**
  （即 r48/r48 对照装配）。
- 验收（预注册）：装配 `drive(r48)→finish(A2R)` 在 8–39 上比 r48/r48 对照 **快 ≥20 ms**（配对 CI 下界 ≥ −20 ms）
  且 finish dwell（median finish_t − 1.8 s）变短；否则本支否证，进「换 donor / 换课程」的新盆地路线。
- **不得用训练侧指标判死**：`ret`/`success`/`metric@end` 在装配退化 0.8 s 时仍然完美（K70 §5）。

### 事故记录（诚实留痕）

第一次启动的臂被我自己的 `pkill` 打断（53 s，仅跑出起点分数），随后的重发被 kit 的 label 守卫拒绝
（`a training with label 'dg1_a2r_hinge' is still running`），中间一度**没有任何 A2R 在跑**；
第三次以 `setsid nohup` 脱链 + 无 tool deadline 重发（pid 71532）才真正跑起来。
⇒ 教训：**长训练臂必须 `setsid` + 无 deadline 启动**，且重发前必须确认旧进程已死、label 已释放。

## 4. 并行状态

- **DG-14**（ghb-win，黑盒末层 ES）：gen121/150，逐代最好 2.2328–2.2409，σ 顶在 0.09，**未出现 ≥10 ms 的改善**
  ⇒ 预注册门（dev 带 ≥10 ms）目前为负，剩 ~29 代 ≈ 24 min。
- **多机控制面**：`duck-rl/tools/fleet.py`（registry/status/panel/fetch + 追加式账本），14 测试全绿，
  三机（mac / ghb-win / ghb-dell）同种子标定 32/32 逐字一致。

## 5. 本篇给下一轮的判词

1. **结构免费**（A vs B：+2 ms，舍入级）⇒ 不要在「多装几个节点」上花预算。
2. **权重指派无效**（9 权重极差 7 ms）⇒ 不要在「换一个现成 move 当 finish」上花预算。
3. **唯一在跑的可证伪赌注是 A2R**：训练一个交接分布上的 finish move 去维持速度；
   若 A2R 也不动（<20 ms），则进线段缺口**不是同一配方/同一 basin 内可解**，
   下一候选是**不同 donor 或不同课程**（NB2 P06 的第三条：上游 HF 速度跟踪策略作运动学 donor）。
4. 一句话给老板：**离冠军 63 ms，其中 65 ms 落在最后 0.4 s 的进线段；结构不要钱、换权重不要钱，
   要钱的是把最后这 0.4 s 训成不减速——这一支正在跑，30 分钟出结果。**
