# K74 · Sprint 进线段：结构免费、权重无关、训练才有（2026-12-12）

> **2026-12-12 R6 P0 更正（优先于下文历史记录）：撤回 §1b 的 38 ms 实例切换代价及其推论。** 旧 B 的回执为 DG-11R，旧 C 实际为 r48，权重混杂：取回的 C 策略声明文件（两条目同绑 dg11r_sc60）重放得 2.231 s，与 B 同分。按原 BACK 程序、32–63、t≥1.8 s 对照，DG-11R 和 r48 各自的 C−B 均为 0 ms；只换权重差 38.773 ms，与历史 +38.7725 ms 吻合。1264–1295 上 DG-11R 的 C−B 同样为 0。不能推断运行时状态连续或任意切换免费，也不能反过来证明实例复用（S3/S4 仍 NOT_ESTABLISHED）。A2R 同拓扑对照仍必要，但不预扣 38 ms；该训练后因 SIGTERM 中断，未得有效验收结果。账本按「保留原记录 + 新增反证」处理：`OBS:sprint:phase-switch-policy-instance-cost` 原文留存并标 `superseded_by`，由 `CEX:sprint:phase-switch-instance-cost-is-weight` 反证，原先指向 §1 的 `REVISES` 边已移除。见 [P0 回执、全分布与限制](../experiments/sprint-r6-p0-2026-12-12/RESULTS.md)。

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

## 1b. 已撤回（R6 P0：旧 B/C 权重不同）｜以下为原 38 ms 归因记录，不得引用为有效结论

§1 的结论需要一个边界条件。用同一策略字节、同一 program（run→finish@1.8）、同一台 ghb-dell、同一批种子 32–63：

| 装配写法 | moves 声明 | result |
|---|---|---|
| 一个 move 覆盖两个节点 | `[{nodes:["run","finish"], move:"policy.mlp.json"}]` | **2.231 s** |
| 拆成两个 move 条目（同一权重！） | `[{nodes:["run"],...},{nodes:["finish"],...}]` | **2.269 s** |

⇒ **+38 ms 纯属「换了策略实例」，与权重内容无关**（逐位相同的权重也付这笔钱）。
⇒ 因此 §1 的正确表述是：**t≥1.8 的交接在「同一策略实例跨越该节点」时免费；一旦 finish 节点绑定到另一个
策略实例（哪怕权重相同），就要付约 38 ms。**
⇒ 对本战役的含义（重要）：任何多相位方案（冠军 @bonuck 的 3 个 move、@quacker-yyc 的 10 个 raw move）
都要跨策略实例切换；**我们此前把「结构免费」当成结构免费，是错的**。
这既抬高 A2R 的意义（它训的正是「能在交接分布上直接接管的 finish 实例」），
也抬高它的门槛：**A2R 必须同时消掉这 38 ms 惩罚并吃到那 65 ms 缺口，才算赢。**
⇒ 测量侧纪律：多相位装配的每一次比较，必须写清 moves 是「一个实例跨节点」还是「多实例切换」，
否则同一批字节会给出 38 ms 的假差异（本条就是这么发现的：两次装配只差 moves 的切分方式）。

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
  - **单变量 = 被训练的节点**（2026-12-12 修正注记）：首跑（11:0x，pid 74076/74177）虽然 `LR_FIXED=1e-4`
    且未设 `DESIRED_KL`，但 r48 的配方是 `DESIRED_KL=0.01` + `LR_FIXED=None`（KL 自适应），
    而 DG-1 预注册明文要求「inherit **all of r48's recipe**（params **and** DESIRED_KL）and vary only
    node + bank」。**首跑因此是双变量臂（节点 + actor LR 调度），其读数一律作废，不作 DG-1 证据**；
    该臂已终止、日志留档 `duck-rl/logs/dg1_a2r_hinge.lr-fixed-confound.log`（导出与 run 目录改名为
    `*.RETRACTED-lr-fixed-confound`），并以 `LR_FIXED=None / DESIRED_KL=0.01` 重跑全臂。
    下面的「单变量」表述自此指修正后的臂。
  - `PROGRAM=programs/sprint-a2-deploy.json`（drive→finish@1.8→recover(BACK)），
    `TRAINED_NODE=finish`，warm start = r48 权重（`submissions/r48_sprint_hinge_long/policy.mlp.json`），
    交接分布 `ENV start="handoff"` + `home/banks/a2-finish-handoff.json`（t=1.8 / x≈3.2–3.37 m）。
  - **奖励 = r48 自己的 hinge 配方**（逐字取自 `configs/sprint/sn_chain_hinge.py`：`w_prog=3.0`、
    forward clip 2.5、`w_smooth=0.1`、`w_fast=40`、`fast_q=2.35`）。
    ⇒ 与被杀的旧 A2 的差别就是「奖励配方 + 时长」两项（旧 A2 用控制奖励且 2.52 min 被 SIGTERM）。
  - **TS 选带 = 100–115**（基线配方的带；与 DG-14 的 32–63、A2/A3 的 456–471 均不重叠）。
  **不用 8–39**：它与 DG-14 的选带 32–63 重叠 8 个种子（首跑因此作废，见下）；**不用 456–471**：已被 A2/A3 的 in-loop 选择用过。
- 运行：`--minutes 30 --learner mlx --seed 1204 --ts-every-s 30`，Mac 本机；
  **起点 TS = best 8 of 16 2.26 s**（干净臂日志 `logs/dg1_a2r_hinge.log`，选带 100–115）。
  更正：本节初稿写的「best 16 of 32 2.27 s」出自**已作废**的 8–39 跑
  （`logs/dg1_a2r_hinge.band8-39-aborted.log`，选带与 DG-14 重叠且带固定 LR），16 颗种子的带不可能给出 best-16-of-32 的读数。
  （即 r48/r48 对照装配）。
- 验收（预注册 + 2026-12-12 补记）：装配 `drive(r48)→finish(A2R)` 在**比较带 8–39** 上比**同结构**对照
  （drive=r48 + finish=r48 两个 move 条目，实测 2.274 s）**快 ≥20 ms**（配对 CI 下界 ≥ −20 ms）、
  **全 rank 配对**与**逐 seed delta 中位数**同时改善（尾部增益不算进展），且 finish dwell
  （median finish_t − 1.8 s）变短；否则本支否证，进「换 donor / 换课程」的新盆地路线。
  确认仍靠未触碰的 2002–2385 一枪；8–39 只是比较带，472–855 已降级（K73）。
- **不得用训练侧指标判死**：`ret`/`success`/`metric@end` 在装配退化 0.8 s 时仍然完美（K70 §5）。

### 事故记录（诚实留痕）

第一次启动的臂被我自己的 `pkill` 打断（53 s，仅跑出起点分数），随后的重发被 kit 的 label 守卫拒绝
（`a training with label 'dg1_a2r_hinge' is still running`），中间一度**没有任何 A2R 在跑**；
第三次以 `setsid nohup` 脱链 + 无 tool deadline 重发（pid 71532）才真正跑起来。
⇒ 教训：**长训练臂必须 `setsid` + 无 deadline 启动**，且重发前必须确认旧进程已死、label 已释放。

## 4. 并行状态

- **DG-14**（ghb-win，黑盒末层 ES）—— **终局已定（2026-12-12 10:49 结束）**：150 代 / 4774 次评估 /
  10795 s；base 2.2287 s，最好 **2.2244 s**（gen 118，+4.25 ms），**0/4774 达门** ⇒
  **`SEARCH_NEGATIVE_AT_BUDGET`**（协议范围内的负结果，不否证杠杆族，不回退重跑）。
  证据包 `duck-rl/kb/evidence/dg14-blackbox-es-2026-12-12/`，详见 `kb/K73` §7.1。
  （本节初稿写的「gen121/150、逐代最好 2.2328–2.2409、剩 ~29 代」是搜索中途的状态快照，
  且那个区间漏掉了 gen118 的最好值 2.2244；终局数字以 K73 §7.1 为准。）
- **多机控制面**：`duck-rl/tools/fleet.py`（registry/status/panel/fetch + 追加式账本），21 测试全绿，
  三机（mac / ghb-win / ghb-dell）同种子标定 32/32 逐字一致。

## 5. 本篇给下一轮的判词

1. **结构免费**（A vs B：+2 ms，舍入级）⇒ 不要在「多装几个节点」上花预算。
2. **权重指派无效**（9 权重极差 7 ms）⇒ 不要在「换一个现成 move 当 finish」上花预算。
3. **唯一在跑的可证伪赌注是 A2R**：训练一个交接分布上的 finish move 去维持速度；
   若 A2R 也不动（<20 ms），则进线段缺口**不是同一配方/同一 basin 内可解**，
   下一候选是**不同 donor 或不同课程**（NB2 P06 的第三条：上游 HF 速度跟踪策略作运动学 donor）。
4. 一句话给老板：**离冠军 63 ms，其中 65 ms 落在最后 0.4 s 的进线段；结构不要钱、换权重不要钱，
   要钱的是把最后这 0.4 s 训成不减速——这一支正在跑，30 分钟出结果。**
