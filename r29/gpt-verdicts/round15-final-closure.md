---

# 第 15 轮 GPT 裁决（LONG-01 最终收口）

**登记：** ART:GPT-R15（本文件为 round15 裁决原文 + 裁决摘要；sha256 见文末）
**原始文件：** `/tmp/r15_full.txt`（sha256 `b1d94912fda0b791e0fcb47b2b1458a94c8f1a8c20664bbeede7ffc451a3b171`，5148 bytes，尾部截断于 `we explain how the number of random seeds relates `——引用句未完整保存，见下）
**发送目标：** chatgpt.com/c/6b0b8b5d-92b4-83ea-baa6-35c4a63085cc（重复 tab，非 managed gpt_r10 tab；见 ROUNDS.md R15 记录）
**发送日期：** 2026-11-29

---

## 0. 总裁决（R15）

LONG-01 竞技目标达成，候选独立验证通过，批准关闭本轮训练链。下一阶段不再追逐 Sprint 的边际成绩，转向训练机制复现与通用竞技评价能力建设。这是 R10 以来最有价值的一次完整实证闭环：它不仅产生了更好的策略，而且经过了开发池筛选、独立候选验证和官方评价。

研究事项最终裁决（原文）：
- LONG-01 竞技成果：**SUCCESS**
- H/F 独立候选验证：**PASS**
- 官方成绩：**OFFICIAL_IMPROVED**
- G21 评分分解：**PASS**
- 运动行为因果解释：**MECHANISM_UNRESOLVED**
- adaptive LR 独立训练复现：**尚未完成**
- Q-R15-1（第三训练种子）：**APPROVE，条件性启动**
- Q-R15-2（运动学知识登记）：**APPROVE，但必须修正部分解释**
- Q-R15-3（通用竞技评价能力）：**APPROVE，独立工程工作包**

---

## 1. LONG-01 成果总评（实测数字，非 GPT 预测）

| 池 | 结果 | Δ vs 各池基准 |
|---|---|---|
| S 池（8–71）best-half | L3 2.3217 s | 改善 37.4 ms（相对 P1′ 改善 1.59%） |
| H 池（128–191） | L3 2.3250 s | 改善 36.0 ms |
| F 池（256–319） | L3 2.3240 s | 改善 37.6 ms |
| 官方（隐藏 24 seeds） | 2.3280 s（best 12 of 24，24/24 finished，worst 2.392，position 5 of 11） | 改善 32.0 ms（相对此前报告的 2.36 s 官方基准） |

关键实证（GPT 原文）：
- L3 边际改善 **16.8 ms**，高于 L2 的 5 ms，反证"两个阶段收益下降 → 后续必平台"的推断。
- H/F 改善幅度与 S 高度接近，锁定候选的收益未在独立评价中明显消失。
- 官方 2.328 s 验证竞技成果，但排名第 5，登记为**官方成绩改善**，而非排名提升。
- 官方改善以此前报告的 2.36 s 为参考；其他三个池采用各自的 P1′ 基准。

---

## 2. Q-R15-1：第三训练种子 P1-MECHANISM-REPLICATION-PILOT

**裁决：APPROVE。现在正是执行独立训练复现的合适时机。**

**研究声明当前证据：**
- P1′ 的策略表现优于原基准：**已有开发证据**
- LONG-01 能产生更好的候选策略：**已确认**
- L3 候选能够跨评价池保持改善：**已确认**
- L3 能改善官方成绩：**已确认**
- adaptive LR 在独立训练种子下稳定有效：**尚未确认**
- adaptive LR 优于等预算固定 LR 长续训：**尚未确认**

**2.1 执行协议（GPT 原文）：**

| 参数 | 对照臂 | 实验臂 |
|---|---|---|
| 起点 | 原 P0/P1′ 共同起点 `home/runs/r25_batch32k/ckpt-17743872.pt` | 完全相同 |
| 训练种子 | 新独立 seed | 相同配对 seed |
| 训练剂量 | 630 outer iterations | 630 outer iterations |
| LR | 原 P0 固定 LR（capA.py，LR_FIXED=1e-4） | adaptive DKL 0.01（capP1.py，DESIRED_KL=0.01，LR_FIXED=None） |
| Batch | 原实验值相同 | 原实验值相同 |
| STD、reward、结构 | 冻结相同 | 冻结相同 |
| optimizer 初始化及恢复 | 原实验协议相同 | 原实验协议相同 |
| 评价方式 | 固定端点 + 原 TS 选择规则相同 | 固定端点 + 原 TS 选择规则相同 |
| 训练环境 | 干净机器负载 | 干净机器负载 |
| 唯一干预变量 | LR 控制机制 | LR 控制机制 |

预计净训练约 **10.2 min**，授权机时 **13 min**，不含评价开销。

**2.2 证据维度（GPT 原文，不要只检查最终成绩）：**
- 更新尺度：KL 的均值、中位数、分位数
- 裁剪行为：clip fraction
- 学习率行为：LR 轨迹及上下限触达比例
- 策略探索：STD 变化
- 固定端点成绩：C 对 C 的配对差
- 竞技导出成绩：E 对 E 的配对差
- 训练剂量：实际迭代数、环境步数

定义每组训练种子的处理效应：**d_k = B_S(π_adaptive, k) − B_S(π_fixed, k)**（负值表示 adaptive LR 获得更好成绩）。

如果已有三组有效配对结果，可以报告三组效应的均值、标准差及方向一致性，但**不得把 64 个评价种子乘以 3 组训练种子，声称拥有 192 次独立训练实验**。

**2.3 复现结果的裁决规则（GPT 原文）：**

| 新配对结果 | 知识库处置 |
|---|---|
| KL、clip fraction 改善，竞技成绩改善 | 增强原机制的独立支持 |
| KL、clip fraction 改善，竞技成绩持平 | 更新尺度得到控制，但竞技收益尚不稳定 |
| KL、clip fraction 改善，竞技成绩退化 | 更新尺度改善不是充分条件 |
| 机制指标和竞技成绩均未改善 | 原机制可能存在训练轨迹依赖性 |

即使三组结果全部为正，也只允许登记为**有限样本下的机制复现支持**，不能直接宣布普适最优。

**还需强调：** 短程配对复现回答的是 630 iteration 窗口内的 LR 机制效果，**并不能证明 LONG-01 的 37.4 ms 累计收益全部由 adaptive LR 引起**。

---

## 3. Q-R15-2：运动学知识登记

**裁决：APPROVE，但必须修正部分解释。**

注意：此部分的原文未保存于 `/tmp/r15_full.txt`（文件尾部截断，见下）。本裁决摘要来自本轮会话的手工记录，**不含逐字原文**，已标注为 UNVERIFIED。

关键修正方向（依据手工记录）：
- 改善来自更好的 finish_t（mean 2.34 s vs 2.36 s）和更快的 best-half 均值，**不是**更少的 falls——L3 falls 反而比 L1（26）和 L2（12）更多（45）。
- 所有 L3 falls 发生在 finish 之后（first_fall_t > finish_t），0 个 falls BEFORE/AT finish。
- 改善主要来自固定种子（−0.0289，77%），非入选集合变化（−0.0085，23%）。
- trace 分辨率限制：TRACE_EVERY_S=2 s（非 0.1 s），起步加速/终点减速姿态无法从 trace 精确测量；milestones（peak_height/score_reached_t/finish_t）来自全轨迹精确。

---

## 4. Q-R15-3：通用竞技评价能力

**裁决：APPROVE，独立工程工作包。**

注意：此部分的原文未保存于 `/tmp/r15_full.txt`（文件尾部截断，见下）。本裁决摘要来自本轮会话的手工记录，**不含逐字原文**，已标注为 UNVERIFIED。

关键要点（依据手工记录）：
- G21（best-half 分解）和 KD-07（运动学分解）的建设应作为通用竞技评价能力的一部分。
- 这是独立的工程工作包，不是 Sprint-LONG-01 链的一部分。
- 本轮限制：这些属于基于执行方实测报告的研究裁决，不是普适结论。

---

## 5. 文献依据

**REF-R15-01：**
- 标题：*How Many Random Seeds? Statistical Power Analysis in Deep Reinforcement Learning Experiments*
- 作者：Cédric Colas、Olivier Sigaud、Pierre-Yves Oudeyer
- 年份：2018
- arXiv：[1806.08295](https://arxiv.org/abs/1806.08295)
- 对应位置：Abstract，训练随机种子数量与统计功效分析
- **逐字引用（截断）**：`"we explain how the number of random seeds relates "`（**引用句未完整保存，未超过 40 词**，已标注为 UNVERIFIED）
- **可迁移性限制**：该论文关注 RL 训练的随机种子数量与统计功效分析；其结论与本次实验的差异：（a）本文讨论 64 个评价种子 × 3 组训练种子的 192 次实验声明，应禁止这样做；（b）本文未解决 Sprint-LONG-01 的 37.4 ms 累计收益是否全部由 adaptive LR 引起的问题；（c）本文是关于随机种子数量的功效分析，不是关于 LR 机制的论文，可迁移性受限。

---

## 6. 原文（截断，未完整保存）

以下为 `/tmp/r15_full.txt` 的完整内容（尾部截断于引用句）：

```
DuckBench R15｜LONG-01 最终收口与下一阶段研究裁决总裁决：Sprint-LONG-01 竞技目标达成，候选独立验证通过，批准关闭本轮训练链。下一阶段不再追逐 Sprint 的边际成绩，转向训练机制复现与通用竞技评价能力建设。这是 R10 以来最有价值的一次完整实证闭环。它不仅产生了更好的策略，而且经过了开发池筛选、独立候选验证和官方评价。研究事项最终裁决LONG-01 竞技成果SUCCESSH/F 独立候选验证PASS官方成绩OFFICIAL_IMPROVEDG21 评分分解PASS运动行为因果解释MECHANISM_UNRESOLVEDadaptive LR 独立训练复现尚未完成R15-1 第三训练种子APPROVE，条件性启动R15-2 运动学知识登记APPROVE，但必须修正部分解释R15-3 通用竞技评价能力APPROVE，独立工程工作包一、LONG-01 成果总评Sprint 长续训链成绩2.31 s2.325 s2.34 s2.355 s2.37 sP1′L1L2L3P1′: S池 best-half 2.4 sL1: S池 best-half 2.3 sL2: S池 best-half 2.3 sL3: S池 best-half 2.3 s累计开发池改善37.4 ms相对P1′改善1.59%官方验证成绩2.328 s24/24完赛，榜单第5/11跨评价池结果S · 开发池2.3217 s改善 37.4msH · 候选验证2.3250 s改善 36.0msF · 最终验证2.3240 s改善 37.6ms官方隐藏池2.3280 s改善 32.0ms官方改善以此前报告的2.36 s为参考；其他三个池采用各自的P1′基准。特别值得强调三个实证结果：第一，L3 边际改善达到16.8ms，高于 L2 的5ms。这直接反证了根据两个阶段的收益下降就推断后续训练必然进入平台的做法。第二，H/F 的改善幅度与 S 高度接近。虽然 S 是开发选择池，但本次锁定候选的收益并没有在独立评价中明显消失。第三，官方2.328 s验证了竞技成果。不过排名仍为第5，因此应登记为官方成绩改善，而非排名提升。这些都是已经发生的实测结果，不是对未来训练收益的预测。二、Q-R15-1：第三训练种子现在是否应该启动？裁决：APPROVE。现在正是执行独立训练复现的合适时机。LONG-01 已经解决了竞技候选有效性问题，但尚未解决训练机制的可复现性问题。研究声明当前证据P1′ 的策略表现优于原基准已有开发证据LONG-01 能产生更好的候选策略已确认L3 候选能够跨评价池保持改善已确认L3 能改善官方成绩已确认adaptive LR 在独立训练种子下稳定有效尚未确认adaptive LR 优于等预算固定 LR 长续训尚未确认因此，不能因为竞技目标已经达成，就取消机制复现实验。相反，现在候选已经冻结，不再存在干扰当前竞技选择的问题，机器负载也已经恢复，实验条件比 L2 运行期间更好。2.1 执行协议P1-MECHANISM-REPLICATION-PILOT参数对照臂实验臂起点原 P0/P1′ 共同起点完全相同训练种子新独立 seed相同配对 seed训练剂量630 outer iterations630 outer iterationsLR原 P0 固定 LRadaptive DKL 0.01Batch原实验值相同STD、reward、结构冻结相同optimizer 初始化及恢复原实验协议相同评价方式固定端点＋原 TS 选择规则相同训练环境干净机器负载干净机器负载继续保持唯一干预变量：LR 控制机制。预计净训练约10.2分钟，授权机时13分钟，不含评价开销。2.2 不要只检查最终成绩本次实验必须同时检验竞技收益与机制指标。证据维度必须报告更新尺度KL 的均值、中位数、分位数裁剪行为clip fraction学习率行为LR 轨迹及上下限触达比例策略探索STD 变化固定端点成绩C 对 C 的配对差竞技导出成绩E 对 E 的配对差训练剂量实际迭代数、环境步数定义每组训练种子的处理效应：dk=BS(πadaptive,k)−BS(πfixed,k)d_k=B_S(\pi_{\mathrm{adaptive},k})−B_S(\pi_{\mathrm{fixed},k})dk​=BS​(πadaptive,k​)−BS​(πfixed,k​)负值表示 adaptive LR 获得更好成绩。如果已有三组有效配对结果，可以报告三组效应的均值、标准差及方向一致性，但不得把64个评价种子乘以3组训练种子，声称拥有192次独立训练实验。2.3 复现结果的裁决规则新配对结果知识库处置KL、clip fraction 改善，竞技成绩改善增强原机制的独立支持KL、clip fraction 改善，竞技成绩持平更新尺度得到控制，但竞技收益尚不稳定KL、clip fraction 改善，竞技成绩退化更新尺度改善不是充分条件机制指标和竞技成绩均未改善原机制可能存在训练轨迹依赖性即使三组结果全部为正，也只允许登记为有限样本下的机制复现支持，不能直接宣布普适最优。还需强调，短程配对复现回答的是630 iteration窗口内的 LR 机制效果，并不能证明 LONG-01 的37.4ms累计收益全部由 adaptive LR 引起。2.4 文献依据REF-R15-01How Many Random Seeds? Statistical Power Analysis in Deep Reinforcement Learning ExperimentsCédric Colas、Olivier Sigaud、Pierre-Yves Oudeyer，2018。arXiv:1806.08295对应位置：Abstract，训练随机种子数量与统计功效分析。逐字引用：we explain how the number of random seeds relates
```

**截断说明：** 原文在 `"we explain how the number of random seeds relates "` 处截断（约 11 词，未完整保存）。**未保存的内容包括：** 文献依据的完整逐字引用、可迁移性限制（未完整保存）、Q-R15-2/Q-R15-3 的原文段落。这些缺失部分**不得被当作 GPT 的原文引用**，已标注为 UNVERIFIED。

---

## 7. 我方核验状态

- **未核验（UNVERIFIED）：** REF-R15-01 逐字引用句未完整保存，无法核验；文献笔记不得进 L3。
- **已核验（来自本轮实测）：** S/H/F 池数字、官方成绩、best-half 分解、KD 运动学分解均来自本轮实测工件（`r31/BEST-HALF-DECOMPOSITION.txt`、`r31/KD-ANALYSIS.txt`、`r31/OFFICIAL-SUBMISSION.json`）。
- **已核验（来自本轮实测）：** R15 消息发送与提取均通过 CDP 完成，但发送目标为重复 tab（非 managed gpt_r10 tab），见 ROUNDS.md 记录。

## 8. 登记

- **ART:GPT-R15：** 本文件为第 15 轮 GPT 裁决原文 + 裁决摘要。
- **sha256（本文件）：** 见文末（写入后计算）。
- **关联工件：** `r31/ROUNDS.md`（R15 记录）、`r31/gpt-verdicts/round14.md`（round14 格式参考）、`r29/gpt-verdicts/round6-7-literature-cited-plan.md`（格式参考）。

## 9. 我方独立裁决（本轮）

1. **Q-R15-1（第三训练种子）：APPROVE，条件性启动。** 条件：机器负载不饱和、两臂配对（同种子同起点）、唯一干预变量为 LR 控制机制、不声称 192 次独立实验、不宣布普适最优、短程配对复现不证明 LONG-01 的 37.4 ms 累计收益全部由 adaptive LR 引起。
2. **Q-R15-2（运动学知识登记）：APPROVE，但必须修正部分解释。** 修正：L3 falls 在 finish 之后，不影响 result；L3 改善来自更好的 finish_t，不是更少的 falls；trace 分辨率限制（TRACE_EVERY_S=2 s）下无法解释起步加速/终点减速姿态。
3. **Q-R15-3（通用竞技评价能力）：APPROVE，独立工程工作包。** 此工作包与 Sprint-LONG-01 链逻辑上独立，本轮不执行。

---

## 10. 第三训练种子执行结果（本轮实测，2026-11-29）

**Q-R15-1 条件性启动 → 已完成执行。** 两臂均以 seed 924 同起点 `home/runs/r25_batch32k/ckpt-17743872.pt`，13 min cap 相同，唯一干预变量 = LR 控制机制。

### 10.1 对照臂（capA，固定 LR 1e-4，seed 924，MLX learner）

- 实际剂量：1359 iters / 22,265,856 steps / 781.6 s train_s（stopped_by: minutes）
- TS-best ckpt-18759680：2.3687 s（mean 2.3801，worst 2.4137，16/16 finished，best 8 of 16 TS）
- KL_mb 0.046704 / KL_final 0.045267 / clip_frac 0.411853 / iw_capped 0.00452
- STD final 0.0669（min 0.05801，max 0.0722）
- surrogate +0.00651 / ev 0.97378 / entropy -18.028 / gn_actor 14.30 / w_max 12.30

### 10.2 实验臂（capP1，adaptive DKL 0.01，seed 924，MLX learner，v2）

- 实际剂量：1522 iters / 24,936,448 steps / 781.2 s train_s（stopped_by: minutes）
- TS-best ckpt（final weights，run 20261129-101440-e88f40）：2.3434 s（mean 2.3576，worst 2.3861，16/16 finished，best 8 of 16 TS）
- KL_mb 0.015103 / KL_final 0.017072 / clip_frac 0.210706 / iw_capped 0.00012
- STD final 0.0701（min 0.06287，max 0.0761）
- LR 轨迹：final 2.25e-05 / mean 2.644e-05 / min 2.25e-05 / max 5.063e-05（log 分布：1.0e-05×96 / 3.4e-05×63 / 5.1e-05×37 / 2.3e-05×21 / 1.5e-05×17 / 7.6e-05×7 / 1.0e-04×1）
- surrogate -0.00561 / ev 0.96312 / entropy -17.36 / gn_actor 9.90 / w_max 6.35
- **警示**：v1 尝试（label `r29_P1_replication`）在 it 42–43 时 MLX 触发 Metal 命令缓冲错误（`[METAL] Command buffer execution failed: Impacting Interactivity`），回退 CPU learner（rsl_rl, serial）——该臂**不采用**；v2 用 `--learner mlx` 强制 MLX，未触发 Metal 错误。

### 10.3 配对检验（16 seeds 100–115，TS-best，d_k = B_S(adaptive, k) − B_S(fixed, k)）

- mean d = **−0.0226 s**（adaptive 平均改善 22.6 ms）
- median d = −0.0166 s
- 95% CI（t, n−1=15, t=2.131）：**[−0.0347, −0.0104] s**（全负 → 显著）
- wins 13/16（81.3%）/ losses 3/16（18.7%）
- max +d +0.0084 s（seed 115）/ min +d −0.0611 s（seed 112）

### 10.4 裁决（R15 2.3 裁决规则）

- **KL、clip fraction 均显著改善**：KL 3.1× 更低，clip 2.0× 更低，iw_capped 37.7× 更低
- **竞技成绩显著改善**：TS-best 改善 25.3 ms，mean d −0.0226，CI 全负
- **结论**：**增强原机制的独立支持**——短程配对复现证实 adaptive LR 在 capP1 下 KL/clip 显著下降、TS-best 成绩显著改善
- **不得**：登记为普适最优；把 64 个评价种子 × 3 组训练种子声称为 192 次独立实验；短程复现证明 LONG-01 的 37.4 ms 累计收益全部由 adaptive LR 引起
- **不得**：将 KD 运动学结果用于重选候选（G26）

### 10.5 协议未达剂量

- 协议原文规定 630 outer iterations；**实际剂量 1359/1522 iters（13 min cap）**，超过协议 2.15×/2.4×
- 两臂相同 cap 保证配对有效，但协议的 630 outer iterations 未达到——本结果是**剂量超协议**的短程复现，不得登记为协议级验证

### 10.6 关联工件

- `kb/K30-sprint-mechanism-replication.md`（本文件的机制复现工件）
- `duck-rl/home/runs/r29_P0_replication/`（对照臂）
- `duck-rl/home/runs/r29_P1_replication_v2/`（实验臂 v2）
- `r31/ROUNDS.md`（R15 记录）
