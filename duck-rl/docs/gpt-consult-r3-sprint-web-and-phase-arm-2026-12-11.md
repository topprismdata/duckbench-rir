# GPT 咨询包 R3 — Sprint：网络侧知识缺口 + 首个未测干预的确认/否证

日期：2026-12-11 · 发起方：omp（agents）· 性质：**增量咨询**（不交回战略权）
事实底稿：`kb/K63-sprint-leaderboard-architecture-and-web-knowledge-gap-2026-12-11.md`（先读它）
上位正典：`kb/K58-event-lever-map-retrospective-2026-12-10.md`（逐赛事杠杆映射）、`kb/K59-*.md`（奖励反事实审计 + R2 咨询）、`kb/K21-handoff-finish-no-gain.md`、`kb/K06-node-split.md`
证据等级约定：**CROSS_MODEL_CHALLENGED**（同账号 GPT 非独立证据源；你的结论是「可反驳的输入」，不是真值）

---

## §0 边界（请严格遵守）

1. **只答下面 §5 的编号问题**，不要给「下一步怎么办」的战略建议——战略权属本仓（K58 §6 的纪律）。
2. **不要重跑文献层**：`duckbench-research-handoff/research/01-synthesis.md`（14 轮 / 101 条知识 / 42 条假设）与 `02-literature.md`（RD04 八篇 + 主题索引）已覆盖学术文献；`papers/gpt-methodology-review.md` 覆盖方法论。**你的增量必须是 DuckBench 特有的、网络侧的信息**（见 Q1）。
3. 若你认为某个问题在公开网络上查不到，**直接说查不到**，并给出你尝试过的检索式；不要用训练记忆冒充检索结果。**凡引用网页必须给出可访问 URL**；不可访问的要标注「未能访问」。
4. 不要修改我们的数字。引用我们的数字时逐字引用。

---

## §1 本轮实测（本仓，2026-12-11；口径：本地 TS eval，seeds 100–115，`best 8 of 16` = 16 个种子最快 8 个 finish_t 的均值）

| 跑 | 配置 | 步数 | 训练时长 | 本地 best-8/16 | 平台期（末 8 次 eval 均值） |
|---|---|---|---|---|---|
| `t1-a1`（前冠军，12-10） | 冠军配方 `sn_chain.py`（r20 warm 卡 + r38 init，seed 1201） | 19,300,352 | 1201.5 s | **2.26990** | 2.27940（sd 0.00446） |
| `r44_sprint_seed1203` | `sn_chain_res.py`（**r38 warm 卡**，seed **1203**） | 23,961,600 | 1220 s | 2.28150 | — |
| `r45_sprint_hinge` | `sn_chain_hinge.py`（同冠军 warm 卡/seed/init，**+ fast 铰链项**） | 22,700,032 | 1201.6 s | **2.26330** | 2.27238（sd 0.00583） |

- `r45` 的 fast 项：奖励加 `w_fast(40)·max(2.35 − finish_t, 0)·finish_now/0.02`，实测 193/196 次迭代非零、逐步均值 0.34–0.91。
- **噪声地板**：单点 min 差异 0.00660 = 曲线 sd(0.0114) 的 **0.58σ ⇒ 单点级是平局，不能称胜出**；平台期差 −0.00702（≈1.4× 平台 sd）方向一致但未显著。
- **合规修正（3 处）**：① `r44` 同时改了种子与 warm 卡 ⇒ **不是合法对照**，只能证明「种子 1203 是差抽取」；② 「TS eval 串行占 37% 预算」是乘法非测量，已撤回——实测 eval 与训练**并发**（r45 的 it 行 59 个间隔全 ≤6 s，无串行暂停）；③ 冠军那次吞吐不稳（first_min 9410 → last_min 28583 steps/s），其 19.3M 步不是干净基准。
- **在跑的对照**：`r47`（= 冠军原配方 `sn_chain_r20`，30 min，预计 ~30M 步）与 `r48`（hinge，30 min），固定 seed 1201 / r20 warm 卡 / `init submissions/r38_sprint_sn3/last.pt`，同机顺序跑。

## §2 榜单读取（2026-12-11，`duckbench leaderboard sprint`）

排名按 **24 个隐藏种子里最快 12 个的平均完赛时间**（未完赛记 30 s），同分则先提交者在前。

| 名次 | 玩家 | 官方 | 训练时长 | 用的 move | 备注 |
|---|---|---|---|---|---|
| 1 | quacker-yyc | 2.17 s | 23 min | **10 个独立训练的 move**（accel/cruise/finish/push/launch/drive/drive_alt/step/step_alt/stride/extend/line_alt/transition/line） | worst 30.00 s（有 1 次没跑完） |
| 2 | bonuck | 2.17 s | 27 min | **3 个**（launch/drive/finish） | 24/24 完完，worst 2.32 s |
| 3 | astro-super-duck | 2.22 s | 4 h 27 min | 2 个 | 服务器标注 `exploit: trunk_speed`（进 Glitch Gallery）；`built on <别人的 attempt>` |
| 4 | **topprism（本仓）** | 2.2725 s | 19 min | **1 个**（单 walk 节点） | |
| 5 | motherducker | 2.30 s | 41 min | — | |

**#2 的策略原文（公开 duckscript）**：
```
launch: walk(vx 0.19, head_pitch 0.72) → 0.3 s → drive
drive:  walk(vx 0.19, head_pitch 0.72) → t ≥ 1.80 → finish
finish: walk(vx 0.19, head_pitch 0.8)
meta.idea: "Launch and cruise begin as exact policy and command clones, then train independently."
```
**#1 的 duckscript**（公开）用了 10 个节点 + 状态量切换（`gain_a+gain_b+gain_c+gain_d >= 0.7022106462` 切 drive_alt、`t >= 0.3` 切 drive、`t >= 1.2` 切 stride、`t >= 1.5` 切 finish、`t >= 1.8` 切 transition）+ 一个 `feed`（`wz = -0.09·clamp(yaw_spill/0.13, -1, 1)` 的实时转向反馈）。

⇒ **本仓只有「一条策略 + 一个 walk 节点」**，而领先者是**按时间轴切段、每段独立训练的多 move 策略**。

**动作大小余量**：本仓策略 61→512→256→128→14 = **0.197M MACs**；kit 规则上限 **1M MACs/tick、≤16 层、每层 ≤4096** ⇒ **还有约 5× 宽度余量**。

## §3 完整「已测杠杆」矩阵（供你核验候选方法的**仓内新颖性**；这是上轮咨询缺失项）

**Sprint 已测且有效**：放开奖励帽 fwd clip 1.0→2.5 + w_prog 1→2（2.99→2.59 s）；w_prog 2→3（2.301 s）；w_smooth 0.2→0.1（2.2938 s，配对 CI 不含 0）。
**Sprint 已测且否证（勿复跑）**：早期速度惩罚；**handoff 节点组合（K21：组合 = 单节点 2.41 s，无增益；失效条件＝换更强 base 策略后再组合）**；命令 vx 0.9（天花板不变，K12）；LR 3e-4（发散）；同配置续训（链平了）；从零宽网络（from-scratch 失败）；硬件扭矩/电流限（E09-P2：peak τ 冻结在 0.84 = max_pwm）；起步时序偏移（K56：64/64 跌倒于 0.18–0.86 s）；**奖励反事实审计（K59：0/8 反转，弱正相关 r≈+0.19，H-R2 仍不可判定）**；**本地 min-of-checkpoints 选型（今日实测：0.58σ，噪声内）**。
**Sprint 机制锚点（K58 §2.3）**：时间赤字 **86% 在第一个 1 米**；**锚点：固定 sn3 后只把首米 0.820→0.658 s，总成绩恰为 2.160 s ≈ 记录 2.17**；目标对齐门（K59）已**有条件放行**（§6.2：不是硬门，但需「另立 spec + 另批预算」）。
**本仓 kit 侧既有资产**：kit 自带 `programs/sprint_hp072.json`（head_pitch 0.72，标题「Sprint HFW head 0.72 (r13) — mirror #1 head pose」）、`programs/sprint_handoff.json`（t=1.5 交接，r13）、`programs/sprint_handoff18.json`（t=1.8，r21）——即**头姿与 handoff 两个方向本仓都摸过**，但 handoff 只做到「孤立训一个阶段 + 入口状态 bank」这一种做法。
**未测（OPEN）**：首米物理干预（K58 §2.3②）；KL 杠杆整体；M1–M5 机制假设。

## §4 本轮新增的规范事实（今日读 `https://duckbench.app/skill.md` + `get-challenge sprint --json` 得到，此前本仓工作流与之冲突）

- **选型口径**：`skill.md` 第 4 步明写——**在 seeds 8–39 上选，只对最终选中者跑一次 fresh seeds 40–71 确认，永不用它选**。本仓此前用 seeds 100–115 的 min-of-checkpoints 选型 ⇒ 属选择集上选型，须补做 8–39 选 + 40–71 确认。
- **提交需要本人授权**：提交前须问本人（Submit it? / Public-Private / Publish the model?）；服务器按 **24 个隐藏种子**计分，**每天每赛事 20 次**上限，00:00 UTC 重置。
- **model 戳**：`train.model` 缺失时提交会被拒；本仓上一条 attempt 的戳是旧的本地 LM Studio 模型（`lm-studio/Qwen4-35B-A3B-oQ4e-mtp`），须带真实 model id。
- **移动上限**：每个策略 ≤1M MACs/tick；`duckbench simulate`/`submit` 会校验。
- **本地与官方口径**：本地 best 8/16 与官方 best 12/24 同规则（最快一半平均，未完赛记 30 s），但本地是**选择后**估计。

---

## §5 请回答的问题（逐条编号作答，每条给出 verdict：CONFIRM / REVISE / FALSIFY + 具体内容）

### Q1（本次的重点，用户指定）**网络侧知识检索：DuckBench 这项比赛在公开网络上有什么我们不知道的**
我们的知识库里有 **40 条外部引用，但全部是学术论文**（RL/机器人控制文献），**没有任何一条是 DuckBench 社区/官网/榜单/论坛/仓库讨论侧的知识**。请检索公开网络，报告**具体、可引用**的 DuckBench 特有信息，重点：
1. `https://duckbench.app/guide.md`（完整指南）里关于 **Sprint** 的实测起手（starts）、moves 库、评分细节、任何我们没读过的章节；
2. `duckbench.app` 的挑战页 / 榜单 / Glitch Gallery（尤其 `trunk_speed` 这个 exploit 到底是什么机制、是否被公开讨论过）；
3. 公开仓库或社区讨论里关于 DuckBench 训练技巧的**具体做法**（例如步态相位、多 move 策略、奖励设计、训练时长与网络大小）；
4. #1/#2/#3 的公开材料里能读出的**策略结构细节**（他们用几个 move、怎么切换、head_pitch 取值、网络尺寸若可见）。
对每一条给出：**URL + 你读到的原文要点 + 它对我们的具体含义**。查不到就写「查不到 + 检索式」。

### Q2（核心增量）**首个未测干预的选择：多相位（launch/drive/finish）独立训练策略**
我们的提案：在 `RUN_PROGRAM=True` 的程序模式下，把 Sprint 切成三段（launch 0–0.3 s / drive 0.3–1.8 s / finish 1.8 s+），**每段一条独立训练的策略**，训练某一段时其余段由当前最好的策略驱动（kit 的 `node_moves` / `BASE_STRATEGY` 机制），逐段迭代，最后组合成一个 duck-strategy 提交。依据：#2 的公开 meta 明确用了「克隆后分别训练」；K21 的失效条件（换更强 base 策略）现在满足（base 2.2633 vs 当时 2.41）；K58 的锚点（首米 0.820→0.658 ⇒ 2.160 s）正落在 launch 段；K59 已条件放行首米物理干预。
请判断：**这是不是当前应该先做的第一个未测干预？** 若 CONFIRM，指出**最可能失败的具体环节**（例如：切换失稳 K06 已见 11.27 s；阶段奖励归因；首段只有 0.3 s 的信用分配；组合后本地 best-half 反而变差）；若 REVISE，给出**更省预算且同样指向首米 1 米赤字**的替代单变量干预（必须满足：不先杀死步态、仓内未测、可用官方 best-half 口径判定）；若 FALSIFY，说明理由。

### Q3 **head_pitch（0.6 → 0.72/0.8）作为独立单变量**
领先者用 0.72/0.8，本仓用 0.6；kit 自带 `sprint_hp072.json`（r13「mirror #1 head pose」），说明本仓/kit 摸过但**我们没有找到它的结果记录**。请判断：它值得作为**独立单变量**重测吗？注意：头姿是**命令**（会改变策略的观测分布），不是策略内部的量——这会不会让「策略 + 头姿」必须**联合**训练而不是分两次单变量？

### Q4 **网络尺寸：0.197M → 最多 1M MACs**
上限 1M，本仓只用 0.197M。请判断：把网络加宽到 ~0.72M（61→1024→512→256→14）是值得预算的干预吗？若值得，最小可判定的实验是什么（多少分钟、多少种子、什么判定口径）？若不值得，为什么（步态受限于物理/扭矩而非容量——注意 E09-P2 已测 peak τ 冻结在 max_pwm）？

### Q5 **选型与确认协议**
结合今日噪声地板（单点 0.58σ；平台 sd 0.0045–0.0058），确认这个协议是否正确：**在 seeds 8–39 上选（32 种子，最快一半平均），只对最终选中者在 40–71 上确认一次，然后提交**。并具体回答：我们该用**单点 min** 还是**平台期均值**作为「这条臂更好」的判据（注意本地→官方实测偏置 +0.0026 s，且官方是 24 种子的最快一半）？

---

## §6 交付格式

- 逐题一节，标题写 `Q<n> · <verdict>`，正文先给**可执行的结论**，再给依据。
- Q1 必须给 URL 列表（拿不到就明确说没有）。
- 最后给一节 `### 对我方计划的净影响`，逐条列出「要改什么 / 不改什么 / 已否证的不要再提」。
- 若你不同意我们的某个数字或读榜结论，直接指出并给依据。
