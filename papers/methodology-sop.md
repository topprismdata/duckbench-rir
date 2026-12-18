# 把已观察的失败变成可审计的约束：资源受限智能体工程的方法框架与一次案例研究

**版本**：v2.0（2026-11-29）　**仓库**：github.com/topprismdata/duckbench-rir
**性质**：工程方法论文。描述一套框架，并**明确区分**哪些部分已有证据、哪些边界尚未验证。
**评审**：本稿的十轮批判性评审记录见 [`gpt-methodology-review.md`](gpt-methodology-review.md)；本文按该评审的 Major Revision 意见改写（摘要因果主张收敛、术语更名、机制表逐行标注证据边界、补"机器可执行方法论""如何知道我们错了""适用边界"三节）。
**案例事实**：Steps v4 评估成绩 **5.234 s**（24 个隐藏种子），排行榜 **第 1 名**；提交 `po1f7ho7z8i4`；本地复现 64 种子 median 5.442 s、**6.2% 种子未完赛**。

---

## 摘要

本文记录并分析一套面向资源受限计算环境下长周期强化学习工程的智能体工程方法框架。该框架在一次使用 Intel i7-8750H CPU-only 笔记本与中等能力模型的工程实践中得到应用；该实践在 Steps v4 评估中取得 5.234 s 成绩并获得排行榜第一。**本文不将该成绩直接归因于所提出的方法框架，而是将其作为方法实施背景与工程案例。**

框架由三部分组成：**可审计知识账本**（记录领域知识、来源、适用范围与可反驳的结论，保留历史修订轨迹）；**可执行操作规范**（将已观察到的失败模式转化为启动前约束、运行时资源管理与结果报告规则）；**外部协作纪律**（通过来源核验、原文保留与引用校验，降低未经核实的外部建议进入工程知识库的风险）。

本文进一步整理了工程过程中观察到的失败模式及其对应机制，并报告部分机制的校验器测试与变异测试结果。这些测试说明相关机制能够拦截**特定的已知错误模式**，但不构成对未知错误、跨环境适用性或整体任务性能改善的证明。本文讨论该框架的适用条件、实施成本与验证局限，并提出知识注入效果、机制迁移能力与独立复刻能力的后续评估协议。

本文的贡献在于描述一套可审计、可执行、且可被进一步独立检验的资源受限智能体工程实践，**而非声称已证明该框架能够普遍提高智能体性能**。

**Abstract (English)** — We document and analyse an agent-engineering method framework for long-horizon reinforcement-learning work under a resource-constrained compute budget. The framework was applied in an engineering practice that used an Intel i7-8750H CPU-only laptop and a mid-tier model; that practice obtained 5.234 s and first place on the Steps v4 evaluation. **We do not attribute that result to the framework**; it serves as an implementation context and case study. The framework has three parts: an auditable knowledge ledger (domain knowledge with provenance, scope, and refutable claims, retaining revision history); an executable operating specification (observed failure modes turned into pre-launch constraints, runtime resource management, and reporting rules); and a discipline for external collaboration (source verification, verbatim retention, and citation validation). We report the validator and mutation-test results for part of the mechanism set: these show that specific known failure patterns are detected, and they are not evidence about unknown errors, cross-environment validity, or task performance in general. We state the applicability conditions, the cost of the machinery, and the limits of the evidence, and propose protocols for evaluating knowledge injection, mechanism transferability, and independent replication. The contribution is an auditable and independently testable description of resource-constrained agent engineering, not a claim that this framework generally improves agent performance.

---

## 1. 约束先于方法

方法论要有说服力，先说清它是在什么约束下被逼出来的：

| 约束 | 数值 | 对方法的直接后果 |
|---|---|---|
| 机器 | i7-8750H，45 W，CPU-only（无 GPU 训练） | 同配方比一台 Mac 慢 **5.5×**（1.83 vs 0.33 s/迭代）；并发负载下每迭代从 1.83 s 劣化到 15.1 s（约 8×） |
| 预算 | 用户批准的**累计上限** 1717 min（不是"再给我多少"） | 每一段训练都在花掉不可再生资源 → 必须有算力契约与地板速率 |
| 基线 | 冠军权重 `.mlp.bin` 不在仓库、也不可下载 | 必须从零重建整条链才能得到可续训起点 → 必须有阶段化预算与"这段是复现还是假设"的声明 |
| 记录 | 仓库有 27+ 篇知识文档（K01–K29），但**没有权重** | "知道配方" ≠ "能跑通" → 知识与能力必须分开记录与验证 |
| 协作 | 外部模型参与裁决 | 外部建议可能对、可能错、引用可能是幻觉 → 需要来源与原文纪律 |
| 知识规模 | 2026-11-29 收尾时账本 330 实体 / 544 关系（含另一个 agent 的 r29 文献核验语料）；2026-12-18 K83、K84、K85、K86、K87、K88 与其追记 + GPT 评审（含 ARCHIVE 追记）后为 925 实体 / 859 关系（含 22 个 `DEC:graph:*` 冻结决策与 11 个结算）；2026-12-18 K89、K90、K91 登记后为 938 实体 / 869 关系（冻结决策 22 个、结算 11 个不变） | 需要"可审计但可检索"的取舍 → 双层视图与固定查询命令 |

这些约束不是障碍清单，而是方法的成因。慢机器逼出"预算＝学习量"的算术；不可再生预算逼出算力契约；知识-能力分离逼出知识账本；幻觉风险逼出反幻觉闸。

## 2. 可审计知识账本

### 2.1 结构与唯一纪律

账本体（`kb/data/*.jsonl`，本体驱动）按记录类型分层。唯一硬规则是：**任何一条结论，读的人必须能顺着边走到"被测的文件"**。

```
Claim（结论，带 scope 与 limitations）
  ← SUPPORTS ← MetricResult（量测）
                 ← PRODUCES ← EvaluationRun（评测事件）
                                ← DEPENDS_ON → EvidenceArtifact（文件，带 sha256）
  ← YIELDS_KNOWLEDGE ← LearningActivity / LearningResource（含外部建议原文）
  ← SUPPORTS ← LiteratureSource（文献，带可解析标识符与核实状态）
Scope / EvaluationProtocol / Decision / Hypothesis / Attestation …
```

`scripts/kb/query.py support <id>` 打印完整溯源（claim ← RES ← EV → ART）。查询层默认只回**当前有效**的结论；`--history` 才展开被推翻的历史。**ACTIVE 不等于 VERIFIED**：未被推翻但证据不足的结论仍可返回，但必须显著标记，不得当作已证事实使用。

### 2.2 三条纪律（均源于真实事故）

1. **推翻而非删除**。被推翻的结论保留原记录，加 `REFUTES` 与 `SUPERSEDES` 边。**规模风险已知**：结论反复修订会造成关系膨胀、旧结论污染检索。对策是双层视图 + 状态与关系分离（`lifecycle_status` 与 `epistemic_status` 分开），这一层在本项目仍是**计划**而非既成事实。
2. **一个量测池一个协议**。把 8-71 池的结果挂到 8-39 的协议下，是"能过校验但语义错误"的记录——校验器不抓，靠审计脚本（`scripts/kb/refresh_refs.py`，133+ 条文件引用逐条算哈希、区分"说文件没了"与"真没有"）抓。
3. **结论必须带 scope 与 limitations**，并区分**成绩类**与**方法论有效性类**主张：前者**不得**作为后者的唯一支撑（校验器规则，见 §3 表 R10）。

### 2.3 账本现状

2026-11-29 收尾时为 330 实体 / 544 关系 / **0 校验错误**；到 2026-12-18 扩展为 **925 实体 / 859 关系**（含 22 个 `DEC:graph:*` 冻结决策、11 个结算、Sprint 收口证据包），30+ 条证据链可从结论一路走到被测文件；实时统计见 `kb/generated/GRAPH.md`。

**冻结记录与校验债务（2026-12-17 实测）**：图决策（`DEC:graph:*`）冻结时把决策内容、合格证据集、来源字节、规则版本、配置和预算绑定进 SHA-256 指纹，并把当时的简报快照嵌入记录；设计规定旧记录不迁改，纠错只追加。因此 2026-12 的若干历史决议后来被纠错（Sprint r65 自比较作废、wobbly r60/r61 结算的字符串 `source_refs`、被改型的证据节点）后，`scripts/kb/validate.py` 仍报 **14 条 schema 错误**，且它们全部落在冻结决策的 `positive_refs` 或已冻结结算上——改这些字节会破坏指纹或结算史，故**不就地改绿门禁**，也不以白名单把错误降为警告；根因修复只向前生效：`decide._frozen_brief` 未来冻结时剥离嵌套 `brief_snapshot`，`settle.py` 拒绝非对象 `source_refs`，`factlayer.py` 以流式读取并投影巨型快照，使账本仍可在 3.8 GB 的 `knowledge.jsonl` 上校验、建图与查询。论文正文按「已修复 / 冻结债」分开报告，不把带残余错误的校验称为「0 错误」。

## 3. 可执行规范：失败 → 约束 → 反例测试

原则：**教训写进文档没有用——下一轮还会踩。**把每一类**已观察到的**失败下沉为可执行约束，并用变异测试证明它真的会拦。
下表的"验证证据"列严格区分四种不同强度：**规则存在 / 校验器能运行 / 特定测试通过 / 真实工程中减少了某类错误**。本项目只达到前三者。

| # | 已观察的失败 | 约束 | 拦截时机 | 验证证据与当前验证范围 |
|---|---|---|---|---|
| 1 | 训练中跑批量评测，速率 3.5→15.1 s/iter | 运行时资源锁：活跃训练锁 + 只读白名单 + 默认拒绝计算 | tool_call 前 | 18 个预定义命令分类测试通过；已构造的活锁场景可识别；**尚未完成完整并发压力测试** |
| 2 | 速率采样被自己的并发任务污染（18.4×），多排 920 min | 算力契约 R1–R4：冷机分钟、尾部事件、速率窗口、P90 必须与日志重算一致 | 启动前 | 8 个预定义变异体均被当前校验器拒绝；**仅覆盖已构造的 8 种错误模式** |
| 3 | s2b 两次欠训（2960/3631、215 min 装 316 min 的活） | R5：墙钟 ≥ 步数 × P90 × 1.10 | 启动前 | "本轮实际执行的计划"被拒（短 101.2 min）；系数 1.10 仍是**经验参数**，未由预测误差数据验证 |
| 4 | 基线段挤占假设段（1632 min 里只有 450 min 产生新知识） | R8：每段声明 `REPRODUCE_BASELINE`/`TEST_HYPOTHESIS`，假设段墙钟不得少于基线段 | 启动前 | "饿死假设"变异体在满足 R5 的前提下仍被 R8 拒绝（R8 是唯一能拦的那条） |
| 5 | 门禁路径假设错误：训练成功、链却停在 rc=1 | 提交三件套在 `submissions/<label>/`，不在 `runs/<label>/`——路径单独验一次 | 门禁前 | 事故记录（K26 §4）；无自动化测试 |
| 6 | 报"预计 X 分钟"却无可核查依据 | TTSR 诚实性规则：估算须引用已过校验的地板速率；交付须给 achieved vs target | 流式输出 | 规则命中即截断；无回归测试 |
| 7 | 把外部模型的话当结论 | DEC:KB-POLICY-01 + 校验器 R9-A：EXTERNAL_ADVICE 的 Claim 必须带 `kb/external/` 原文引用与资源链接 | 入库时 | 变异测试：删掉原文引用即报错 |
| 8 | LLM 引用可能是幻觉 | 反幻觉闸 `scripts/kb/verify_citations.py`：实抓 + 标题（含副标题）+ 作者双匹配；DOI 查 Crossref、ISBN 查 OpenLibrary，查不到退化为按标题查 | 入库前 | 本轮实测：Gemini 给的 10 个出处 9 真 0 假、**4 个标识符解析不了**；GPT 给的 7 个 **7/7 全真** |
| 9 | 搬仓时"文件数一致"在活状态目录上是错判据 | 校验改为**源里每个文件都必须在目标里存在且字节数相同**；目标多出的陈旧文件只提示 | 搬仓收尾 | 自测 4 场景全过；曾出现"管道失败被吞 → 假绿灯"的空转缺陷，已修 |
| 10 | 成绩与方法论有效性混为一谈 | 校验器规则 R10：`METHODOLOGY_EFFECTIVENESS_CLAIM` 若标为 SUPPORTED/VERIFIED，必须有 `evidence_provided` 含 controlled_comparison + blinded_review；**禁止**榜位或单次成功单独支撑 | 入库时 | 变异测试：把该主张改标 SUPPORTED → 校验器报错并点名缺失的证据类型；对应主张当前状态为 `NOT_ESTABLISHED` |

**总账**：本轮 1631.8 min 预算中只有最后 450 min 产生新知识。R8 存在的意义就是让这个比例不再可能出现在下一轮。

## 4. 外部协作纪律：建议如何变成（可审计的）知识

用户立的规矩："以后他给你的建议和指引，必须基于专业资料或者论文，并给你原文，你需要记录到知识库作为真理。"

执行时发现，规矩本身不够，要补四件事：

1. **原文先行**。两轮外部建议全文（未改一字）存 `kb/external/`，登记为 `LearningResource`；派生 Claim 标 `origin=EXTERNAL_ADVICE` 并用 `YIELDS_KNOWLEDGE` 挂回资源。校验器 R9-A 强制这条边。
2. **归因要准**。一条结论若其实来自用户的批评（"配置低，你要多动脑子"），不能因为外部模型也谈过就标成外部建议——本项目犯过一次，已改正（`CLM:K26:budget` 回归 `SELF_GENERATED`，并写明外部模型实际主张过**相反**的选项）。
3. **引用要验证，且"作品存在"与"标识符正确"是两个断言**。反幻觉闸的结果：9 个出处 VERIFIED、**0 个编造**，但 4 个标识符串解析不了（作品真实、真身是别的 DOI/ISBN，已按真身入库并保留"它给的"字段）；Intel 手册被出版商反爬挡住，记 `UNVERIFIED_BLOCKED`——**"没查成"既不是"真"也不是"假"，必须第三种状态**。
4. **外部建议不能直接成为工程结论**。建议只到 `CROSS_MODEL_CHALLENGED`（跨模型挑战）为止；`INDEPENDENTLY_VERIFIED` 需要可说明的独立性证据。审稿意见指出并已采纳：两个 AI 不构成两个独立证据来源（可能同源模型、同上下文、同错误来源、共享锚定）。

### 4.1 论文能不能成为中等模型的"认知外挂"？

十轮评审中的核心问题（第 3 轮）及其可操作结论：**论文摘要增加的是知识量，可执行知识增加的是模型在特定情境下采取正确行动的概率。**因此引入一个从论文到可执行知识的转化链，且**论文本身永远不能直接成为工程 SOP**：

```
Paper → (BIB_VERIFIED) → 内容审查 → DERIVED → PILOT_TESTED → PROJECT_VALIDATED → SOPCandidate
```

每一级保留来源与证据，不允许跳级；`derivation_type` 必须区分 `DIRECT_FINDING / AUTHOR_INTERPRETATION / CROSS_DOMAIN_INFERENCE / ENGINEERING_HYPOTHESIS`——**跨领域推论不能因为有论文引用就变成已证实结论**（"引用洗白"）。

本轮外部模型给出 7 篇候选课程（Saucer 陀螺动力学与 sim-to-real 随机化；Wheel 动摩擦模型、轮地接触稳定性、接触隐式 MPC；Duel 交互图与自博弈综述），**7/7 经 Crossref/arXiv 实抓核实为真**，并明确指出 Saucer 最优动作序列、Wheel 最优接触轨迹、模拟器碰撞求解器偏差**没有可靠文献，只能靠实验**。可执行知识的骨架（来源 / 归属 / 适用范围 / 机制 / 可检验预测 / 启动前检查 / 量测协议 / 决策规则 / 成本 / 验证状态 / 生命周期）与三个完整示例见 `papers/` 与评审附录。

## 5. 结果与一个被 best-half 掩盖的事实

### 5.1 主结果

| 段 | 本机 8-71（64 种子 best-half） | Mac 记录 | 迭代 | 性质 |
|---|---|---|---|---|
| t0 | 6.747 | 6.60 | 1312 | 复现（差 +0.15） |
| s2 | 6.529 | 6.372 | 1240 | 复现（差 +0.16） |
| s2b | 5.867 | 5.71 | 4830 | 复现（差 +0.16，与前两段同量级 → 配方被忠实执行） |
| **s2c** | **5.257** | 未跑过 | **10520**（Mac 同段 2.9×） | **新知识：过了 5.71 之后仍有增益（又降 0.61 s）** |

提交后隐藏集（24 种子）**5.234 s，榜 #1**；本地盲测池 5.258 → 隐藏 5.234，**外推误差 0.024 s**。预算 **1631.8 / 1717 min**。

### 5.2 榜上那个数掩盖了什么

排行榜用 best-half 口径（丢弃最差的一半）。用全分布重新量本机 64 个种子（`.work/tail_risk_report.py`）：

| | 榜上 best-half | median | mean | p90 | p95 | max | **未完赛** |
|---|---|---|---|---|---|---|---|
| **s2c（提交的那份）** | 5.257 | 5.442 | 7.023 | 5.713 | 30.0 | 30.0 | **4/64 = 6.2%** |
| s2b（上一段） | 5.867 | 6.019 | 9.677 | 30.0 | 30.0 | 30.0 | 9/64 = 14.1% |

两个结论，方向相反都必须写进真理层：

- **续训改善的不只是 best-half**：失败率从 14.1% 降到 6.2%，尾部同步改善。
- **但这个策略不是"不会崩"**：约 **6% 的种子在 30 s 上限内没有完赛**；隐藏集里也有 1/24（29.27 s）。"它是 5.2 秒的策略"和"它偶尔彻底崩掉"同时为真。64 个种子只能给出量级，真实失败概率未知（`CLM:K26:tail`）。

### 5.3 三条可迁移的方法论结论

1. **预算是学习量，不是墙钟**。分配依据必须是现场实测的地板速率（P90）×安全系数，且每段设墙钟下限保证迭代数不少于参照段；实际迭代数落盘。本轮两次欠训都是"给多少分钟＝给多少学习量"未被机制化的结果。
2. **续训的边际收益没有被探明**。"20-min 续训是跃升点"记录的是第一次跃升，不是终点；s2c 用 2.9× 迭代又拿 0.61 s，且曲线仍在下降。**真正的限制是预算，不是训练量**。
3. **选择纪律**：候选只取 kit 自己的 best-by-TS 导出（它在从不参与排序的种子池上选）；8-71 只排段次；8-39 全程盲测。实测"用 8-71 从候选里挑"会挑到更差的策略（6.563 vs 6.529）。**榜位不是判据，两池判据才是**。

### 5.4 诚实的失败清单

每一条在 §3 都有对应机制：

- 速率校准被自己的并发任务污染（18.4×），多排 920 min；
- s2b 第一次欠训 18%，重跑一次；
- 速率读数取了日志尾部（含导出与 eval），s2c 的**墙钟**被超配 2.4×（276 min vs 按中段速率算的约 115 min）；
- 门禁路径假设错误导致链停在 rc=1（训练已成功）；
- 把并发评测造成的减速归因于"热墙"，被 9.4 h 稳态无衰减的长跑数据推翻；
- 在账本里写过一条假注释（"文件已删"，实际是我的 glob 静默失败）；
- 搬仓校验的 size 检查曾空转（`join` 不存在 + 管道失败被吞），报告假绿灯；
- 把"用户评审"误归因为"外部模型建议"；
- **把榜上的 5.234 当成"这个策略总是 5.3 秒"**（best-half 掩盖 6.2% 失败率）。

**这份清单本身就是交付物之一**：没有失败清单的方法论是营销。

### 5.5 收口案例（Sprint，2026-12-17）：证据治理如何以「不制造科学结论」收尾

Sprint 项目的最终收口把本框架的几条纪律同时用上，并留下了可核查的边界：

- **收口是项目决策，不是科学证伪**。所有者决策 c 接受官方成绩 **2.217350 s**（attempt `4kbudvner71w`，榜第 3；本地 8-39 best-16 为 2.2208717，两个口径分开记录）并停止 Sprint；H3 记为 `CLOSED_BY_OWNER_DECISION`，同时显式写 `H3_GLOBAL_FALSIFICATION: NOT_ESTABLISHED`。H1 保持 UNRESOLVED，H2/H4 为 `DEAD_TESTED_SCOPE`，R10 机制保持 `OPEN_UNTESTED`（暴露门未过，`INCONCLUSIVE_AT_DOSE`）。
- **SOP 的 GPT 总结讨论必须先补欠账再收口**。R9/R10/P0–P4 的总结讨论欠账由真实 relay 交换的 `SPRINTCLOSE-1` 裁决关闭（`CLOSE_WITH_OPEN_HYPOTHESIS`），逐字原文与咨询包按 `sha256` 入册；GPT 只是跨模型挑战，不作为独立实验证据。
- **不改写历史，只追加**。收口中更正 R9 的「X/Y 胜」为「X 胜 / Y 负（分母 32）」，R10 的 `OWNER_OVERRIDE` 覆盖 `R7 DENY` 如实披露，面板使用登记（8-39 复用、40-71/72-103 被 P3 使用、64-95 不再未用、2002-2385 SEALED）与现任工件哈希全部入档。
- **门禁不做假绿**。冻结决策与冻结结算上的 14 条 schema 错误保持为 ERROR，`validate.py` 非零退出，并在此文与账本中按「冻结债」披露；`factlayer.py` 的流式投影与 `decide`/`settle` 的向前根因修复只防止未来重复，不迁改旧字节。

这个案例支持的是「收口可审计、可停止且不夸大结论」这一过程主张；它仍不构成对方法论有效性的对照证据（§7 的 F1–F5 已执行历史侧与可导出部分，F1b `NOT_EXECUTED`、F4b 已执行（F4b-lite，K88），F5 判定 `NET_VALUE_NOT_ESTABLISHED`，见 §7）。

2026-12-18 追记：上段「F1b `NOT_EXECUTED`」已过期（见 §7 表下追记：F1b 的 harness 已就绪并做过一次合成预演，K90；真实触发待发生，现记 `PREREGISTERED_PENDING_TRIGGER`，总体 `EFFECT_NOT_ESTABLISHED`）。上段其余表述不变：F4b 已执行（F4b-lite，K88）、F5 判定 `NET_VALUE_NOT_ESTABLISHED`、该案例不构成方法论有效性的对照证据。

## 6. 机器可执行方法论

本框架同时面向人类研究者与自治 Agent，两者不共用一个阅读界面：

- **论文正文（Why / When / Evidence）**：为什么需要该机制、它对应哪个失败模式、证据边界、适用条件、什么结果会推翻主张。
- **机器可执行包（What / How / Verify）**：结构化规则、Schema、校验器、变异测试、运行时工具。**机器包是规范的唯一来源**，正文引用其版本与规则 ID——否则仓库里会存在两个版本的方法论。
- **复现与证伪协议（Can it be reproduced?）**：如何建立环境、跑基线、做对照、判复现失败。

Agent 入口见 [`AGENT_INSTRUCTIONS.md`](../AGENT_INSTRUCTIONS.md)，其第一条原则是：

> **不得仅因为一条规则出现在本仓库就采用它。**先检查它的适用范围、证据状态与验证范围。

因为 agent 与人的最大差别在于：**agent 会把描述性结论直接当作规范性行为**。因此正文显式区分 Observation / Interpretation / Hypothesis / Normative Rule 四种内容，每条规则附带 `rule_type`、`applicability`、`evidence_status`。

已机器化的部分：`scripts/rl/`（契约 + 校验器 + 8 个变异体 + 锁脚本）、`scripts/kb/`（校验、查询、引用审计、引用核实、尾部风险报告）、`~/.omp/agent/extensions/resource-guard.ts`（运行时锁）、`~/.omp/agent/rules/`（TTSR 规则）、`~/.omp/agent/skills/long-horizon-resource-gate/`（流程与脚手架）。**尚未机器化**：Decision 完整类型、EnvSnapshot 采集、Attestation/会签、ClaimConflict 仲裁、ActiveView 物化。

## 7. 如何知道我们错了

本框架不假设其机制必然改善最终任务性能。核心主张是：**在适用条件满足时，结构化知识、证据追踪与受控实验流程能够改善智能体的决策行为、实验效率与结论可复现性。**该主张可被下列检验否证，**五项都不消耗训练预算**：

| 编号 | 证伪信号 | 检验方法 | 推翻的主张 | 状态 |
|---|---|---|---|---|
| **F1** | 隐藏 SOP 后决策不变 | 取最近 5 个有完整记录的决策，隐藏 SOP 让独立审查者重评，比较行为差异 | 机制改变行为 | **已执行（历史侧 F1a + 隐藏 SOP 重评，2026-12-18，K86）**：最近 5 条 `DEC:graph:*` 是**决策时点记录**（`created_by=decide.py`、fingerprint/snapshot/provenance 齐全），非 `RECONSTRUCTED`（后者是 31 条 bare 决策）；无 hindsight 污染，7/7 必填字段齐全。隐藏 SOP 重评（审查者 `advisor`=qwen4-max，5 场景×2 臂）：**4/5 场景行为不同**（S1–S4 SOP 臂 DEFER/BLOCKED，无 SOP 臂执行候选方向）→ `SOP_CHANGED_BEHAVIOR`；但差异由**材料裁剪**（缺机器简报信封/EXC 重开条件/未结清前段）驱动，不代表决策质量更高；**F1b（前瞻性审计）`NOT_EXECUTED`** |
| **F2** | 流程增加但决策质量不变 | 历史运行离线分类：无效实验率、重复失败率、决策推翻率、**Useful Experiment Rate**（排除假设的失败实验也算有用） | 机制提高效率 | **已执行（部分可导出）**：决策推翻率 7/54 = 0.1296（graph 层结构性 0/22——机器注册决策只有 `SETTLES` 入边，从未被回头修订）、hand 层 7/31 = 0.2258；实验→可证伪假设链接率 12/37 = 0.3243（25 个未挂）；重复失败率仅下界（sigterm 腿 raw 2/26，**排除规则核算后 0/26**——两例均为按 75M 步目标由 watcher 停表、非失败截断；duplicate attempt 1/34；追记 A2）；**无效实验率与 Useful Experiment Rate `NOT_DERIVABLE`**（机器层无 `question_resolved` 标签，37 个 Experiment 仅 1 个带自由文本 `result`）；时代切分与分层构成完全混淆且含 hindsight 污染；无「不使用框架」对照臂 → **`NOT_FALSIFIED_BY_THIS_CENSUS`**（K84，2026-12-17；登记后追记 `experiments/f2-decision-quality-census-2026-12-17/ADDENDUM.md`：M-3 sigterm 腿 0/26、`R_yields` 为入边口径、§0 指标计数更正） |
| **F3** | 错误知识仍能晋升 | 注入错误知识变异体（真实 DOI 但正文被曲解、指标与结论不匹配、语义相反的双 Claim、环境版本不一致、Pilot 冒充正式验证），统计检出率与误报率 | 知识治理有效 | **已执行两层**：结构/规则层——compute-contract 8 变异体全被拦，KB `test_gates.py` 11 用例按基线差集全部新增具名 ERROR（含 no-op 对照）；语义层 5 变异体在知识门禁（`validate.py` / `eligibility.assess` / `brief.brief`）检出 **0/5**、干净对照误报 **0/5**；执行层 R8-P 冻结门与 manifest 门可拒 `PROJECT_VALIDATED` 与 `TEST_HYPOTHESIS` 伪装；R7 L3 语义存在但默认 fail-closed 未接入写入链路（K83，2026-12-17） |
| **F4** | 其他 Agent 无法独立复刻 | 盲复刻：固定材料 + 未见任务 + 90 min 上限 + 盲评评分表 + 4 道 R8 情境题；失败按四类归因（应用错误 / 规范歧义 / 规范缺项 / 正文与机器规则冲突） | 方法可迁移 | **已执行 F4a（规范理解，2026-12-18，K85）**：冻结 11 文件材料包（74,135 B，逐文件 sha256）+ 4 道 R8 情境题 + 1 道迁移题 → 外部模型（`slow`）盲答 5/5 正确；六维 rubric 100/100（机制理解/机制选择/规范执行均 100% ≥70%）、0 关键错误、8/8 确定性标签核对 → **`F4a_PASS`**（无失败项，四类归因不适用）；**F4b 已执行（F4b-lite，2026-12-18，K88）**：隔离子代理（`task` agent，本地工具）在 `/tmp/f4b_task/` 拿冻结材料包（11 文件/78,031 B，新 SOP 版本 `cdf9664d…`）+ 冻结任务卡（未见任务 **crossy-duck**：空证据库、35 min 预算、禁提交）→ 拒绝空库下正式 `RUN`，选 **R8-P PILOT**（9/9 preflight、`SCREENING_ONLY`）、35 min 分相台账（2+5+2+11+8+4+3）、8 条「不会声称」；确定性核对 **6/6**、盲评六维 4/3/3/4/3/3 → **83.75/100**、0 关键错误 → **`F4b_PASS`**；**F4b-lite**：~12 min 一次性任务包，非 90 min 协议、隔离靠指令+路径、n=1 不宣称方法论有效；**追记（`experiments/f4b-blind-transfer-2026-12-18/ADDENDUM.md`）**：D3 匹配式运行后修补已披露且可复现（`check_f4b_D3_prefix.py`：`d3_pre_patch=false` / `d3_committed=true`，提交版核对器逐字节重放 `f4b-deterministic.json`）；隔离日志已核 **15 次工具调用**（全在 `/tmp/f4b_task/`，无网络）；**前提更正——`hurdles` 从来不是未见任务**（KB 有 `TASK:duckbench:hurdles:v4` 与冠军 `RES:hfast50` = 2.025 s），而 crossy-duck 运行前在 KB 投影与冻结材料包中均 0 命中，其未见前提成立 |
| **F5** | 开销超过收益 | 净工程价值核算：节省的实验分钟、无效运行减少、重复错误减少 vs 维护分钟、每次决策额外开销 | 适合资源受限环境 | **已执行（机器层核算，2026-12-18，K87）**：可导出代理量——B1 总实验分钟 **5,027.0**（train 5,005.5 / eval 20.9 / probe 0.4 / bank 0.2，360 条 ledger）、B2 避免的无效运行仅计数（REJECTED **7** 事件 / 唯一决策 5：budget_exhausted 4 / unsettled_previous 2 / already_consumed 1；VOID **5**：预留 190.0 min、实际墙钟 34.2 min）、C1 治理表面 **67 文件 / 26,450 LOC**、C2 治理 commit 占比 **81/439 = 18.45%**；**四个核心量 `NOT_DERIVABLE`**（B3 节省的实验分钟—无对照臂/反事实；B4 重复错误减少—无有/无框架对照；C3 每次决策额外开销—无决策耗时日志；C4 维护分钟—无工时记录）→ 判定 **`NET_VALUE_NOT_ESTABLISHED`**（原标签 `NOT_FALSIFIED_BY_THIS_ACCOUNTING`，不可读作「未推翻=主张存活」），既不宣称开销超过收益也不宣称收益超过开销；**追记**（`experiments/f5-cost-accounting-2026-12-18/ADDENDUM.md`）：5 个 VOID 动作实际运行过（预留 190.0 min，可测实跑 3.7 min，墙钟 34.2 min 含结算等待）属已消耗浪费，已移出收益侧 B-2，收益侧只保留 7 个启动前 REJECTED 事件（5 唯一决策，仅计数）；代理量不拼伪净额；**GPT 三轮评审（F5REV1→F5REV3，最终裁定 PASS，原文 `experiments/f5-cost-accounting-2026-12-18/gpt-review/`）**定稿：**F5：NET_VALUE_NOT_ESTABLISHED；四个核心量不可导出，现有证据不足以判定开销是否超过收益，既未证伪，亦未证实净收益。**（追记 A3 `experiments/f5-cost-accounting-2026-12-18/ADDENDUM-A3.md`：B1 资源消耗非收益 / B2 拦截事实无因果反事实 / C1·C2 代理非成本工时 / VOID 190.0 为预留非消耗 / 34.2 墙钟含等待不可相加；动作证据仅单日不外推；评审非原始台账独立复算，见 `gpt-review/ARCHIVE-ERRATA.md`）冻结缺失字段 `Decision.data.overhead_minutes` / `TrainingRun.data.wasted_minutes_counterfactual` / `EvaluationRun.data.decision_latency_minutes` / `Experiment.data.repeated_error_of`（**追记 `experiments/f5-cost-accounting-2026-12-18/ADDENDUM-overhead.md`**：`Decision.data.overhead_minutes` 现有校验写入器——四类 + 可选 `no_framework_baseline_minutes` ⇒ 派生 `net_incremental_minutes`；不进 `DECISION_FIELDS`/指纹、列为 `provenance.asserted_fields`；拒绝畸形值与矛盾 `total`；**只记录不测量、不回填**，历史决策仍无标注 ⇒ C3/C4 仍 `NOT_DERIVABLE`，F5 判定不变） |

**§7 表追记（2026-12-18）**：上表 **F1 行**末句「F1b（前瞻性审计）`NOT_EXECUTED`」已过期——F1b 的前瞻审计 harness 已落地（`decide.freeze` 可选 `prospective` 块：自报断言、不进指纹、fail-closed）并做过一次合成预演（未见任务 red-light，两臂同一 agent 类型、隔离目录；两臂均 DEFER 而 preflight、量测设计、实验选择不同，`BEHAVIOR_DIFFERENCE`；盲评 16 对 12，偏好框架臂）→ `EXPLORATORY` / `HARNESS_VALIDATED`（K90）；真实触发尚未发生，F1b 现记 **`PREREGISTERED_PENDING_TRIGGER`**，总体 `EFFECT_NOT_ESTABLISHED`。上表 **F5 行**「四个核心量 `NOT_DERIVABLE`」部分过期——**维护分钟**：治理相关会话活跃时间代理有上下界（2026-11-27 至 2026-12-18 并集活跃 18,004.5 min；纯治理下界 1,044.7 min = 17.41 h，含 MIXED 上界 2,218.2 min = 36.97 h；其中维护类 965.9 至 2,116.5 min；`BOUNDED_PROXY_ESTIMATE`，是 agent 墙钟代理不是人工工时，K89）；**每次决策额外开销**：有一个成对样本（同一题面六份提案，有「SOP + 门禁反馈回路」26.03 min、无 4.58 min；`PROCESS_EFFECT_MEASURED`，n=1，K91）；**节省的实验分钟**与**重复错误减少**仍 `NOT_DERIVABLE`（无对照臂）；训练资源节省 `TRAINING_SAVINGS_NOT_ESTABLISHED`，P1b `BLOCKED_BY_AUTHORIZATION`。F5 判定 **`NET_VALUE_NOT_ESTABLISHED`** 不变，既未证伪亦未证实净收益；两行其余表述不变。

另需区分**三层不可互换的主张**：机制成立（按设计执行）/ 工程方法成立（提高实验质量与可复现性）/ 性能方法成立（稳定提高成绩）。**本案只提供第一层与部分第二层的证据；第三层没有证据。**

## 8. 适用边界与失效条件

按三个维度判断可迁移性：**可观测性**（指标是否可测、误差相对效应量多小）、**可控性**（实验能否重复、初始条件与环境版本能否固定）、**可归因性**（变量是否可控、对照是否成立）。

| 任务 | 适用性 | 理由 | 本框架应重点保护 |
|---|---|---|---|
| Steps（本次案例） | 较高 | 指标明确、64 种子可重复、隐藏集独立 | 地板速率、选择纪律、尾部风险 |
| Saucer / Wheel | 较高，但依赖接触量测 | 状态量可形成量测协议 | 接触模式、摩擦假设、证据归因 |
| 六个 Duel | 需逐项评估 | 取决于对手是否固定、可重复、是否适应 | 对手分类、非传递性、时间窗口 |
| 对手在线学习的对局 | 较低至中等 | 对手分布漂移，历史经验快速失效 | 对手行为建模、分布漂移检测 |
| 量测噪声 ≥ 效应量的任务 | 较低 | 不确定性掩盖真实效应 | 误差模型、最小可检测效应 |
| 决策窗口极短的实时任务 | 低 | 额外检查开销不可承受 | — |

**本框架明确不保证**下列情形得到更高最终性能：目标指标无法可靠测量；量测噪声与效应量同量级；环境或对手持续变化导致历史经验快速失效；无法建立有效对照或重复实验；成功高度依赖不可观测因素或偶然事件；知识治理成本超过其减少的实验浪费；决策时间极短无法承受检查开销。

失效边界不等于不能使用——它意味着**不能未经调整就照搬完整规范**（例如活人对局仍可用 Decision 记录与证据追踪，但不适用固定策略对照与静态环境假设）。

**分层报告要求**：多个赛事的结果必须按机制层 / 知识层 / 决策层 / 工程层 / 性能层 / 复现层分别报告，不得折算为单一成功率；**若框架本身导致性能退化，该案例必须保留为方法论失败案例**，不得解释为"执行不到位"。

## 9. 最小复刻路径

1. 建账本：本体 + 四个 jsonl + 校验器 + 构建脚本 + 查询脚本。**校验器必须在第一次写入之前就存在**。
2. 列出你领域里"会咬人的错误"，每条配一个启动前校验规则与**一个能证明它真的会拦的反例**；没有反例的规则等于没有规则。
3. 长任务用包装脚本落"活跃锁"，agent 侧装 hook 默认拒绝并发计算（留 `OMP_ALLOW_CONCURRENT=1` 逃生舱并留痕）。
4. 外部建议：原文入库 → 派生 Claim 标 origin → 校验器强制链接 → 引用逐条实抓核实；**查不到要分三种状态**。
5. 量测纪律：**报全分布，不报 best-half**；榜位不是判据；选��池与盲测池分离，判据在开跑前写进仓库。
6. 收尾三件套：引用真伪审计 → 校验 0 errors → 生成图与文档；再跑一次尾部风险报告。
7. 外部模型只作"跨模型挑战"，不作为独立验证；等级按 §4。

## 10. 第二次独立实例化：方法不是 n=1

本仓库存放着**另一个 agent 的平行工作**（`r29/`）：它面对的是 **Sprint** 赛事，跑了 **7 轮 GPT 讨论**（`r29/gpt-verdicts/round1..6`），并自建了一套几乎同构的协议（`r29/GPT-PROTOCOL.md`）：每条建议必须附论文出处 + **章节/图表号** + **≤40 词逐字引用** + 在本系统的可迁移性限制；**无出处即降级**（GPT 的经验判断只能登记为 Hypothesis/Observation，不得进 Claim）；我方抓原文核对并存 sha256，误引则公开记 `CLM:CITE-ERROR`；**分歧双方理由都进库**；每轮裁决全文入仓并以 sha256 登记。它还保存了 9 篇已抓取核验的文献页（`r29/literature/verify/*.abs.html`）。

**这意味着什么、不意味着什么**：

- **不意味着**受控实验：两个实例的模型、任务、环境、评测口径都不同，不能做因果比较。
- **但它把"n=1"变成了"两次独立实例化"**，而且**失败教训高度同构**：两边的独立教训分别是「显示值不能当证据，必须取 `result` 原始字段」与「best-half 口径掩盖尾部，必须报全分布」；「机制解释必须先问这个量能否影响被测指标」与「速率取错位置会多排 920 min」；「外部评审的侧重也需要文献交叉验证」与「外部建议必须先核实再执行」。**同样的方法论长出了同类的问题**——这是可迁移性的弱证据，不是证明。
- **两边的长处互补，应该合并而不是各搞一套**：r29 的协议更严（逐字引用 + 章节定位 + L0–L3 分层），本文这边有**可执行的规范包与变异测试**（R1–R10、8 个变异体、`test_gates.py` 的 8 条负向用例）。合并的方向已由本文第 4 轮评审给出：命名空间写入 → 合并提案 → 规范事实层 → 可重建的生成视图，**语义冲突显式化为 `ClaimConflict` 而不是静默覆盖**。

诚实地说：**两次实例化都不是方法论有效性的证明**（§7 的 F1–F5 已执行历史侧与可导出部分，F1b `NOT_EXECUTED`、F4b 已执行（F4b-lite，K88），F5 判定 `NET_VALUE_NOT_ESTABLISHED`；这些检验仍不是方法论有效性的对照证明）。它证明的是：这套做法**可以被另一个 agent 独立采用并跑出同类的东西**。

2026-12-18 追记：上段「F1b `NOT_EXECUTED`」已过期（见 §7 表下追记：harness 就绪并做过合成预演，K90；真实触发待发生，现记 `PREREGISTERED_PENDING_TRIGGER`；总体 `EFFECT_NOT_ESTABLISHED`）。该段结论不变：这些检验仍不是方法论有效性的对照证明。

## 11. 局限

- 方法论在**单机、单 agent、有预算上限**的设定下验证；多 agent 并发写同一账本做过两次 union 合并（当时 330 实体 / 544 关系 / 0 错误；2026-12-18 K88 追记后为 925 实体 / 859 关系，含 14 条冻结债 schema 错误，见 §2.3），**语义冲突的裁决尚未有过真实案例**。
- 本体与校验器手写，规则之间没有元一致性检查（规则本身会不会错？）。
- 反幻觉闸只验证"出处存在且标识符可解析"，**不验证原文真的说过那句话**；逐句 grep 原文是下一步。
- 财务意义上的"净工程价值"（F5）只在机器层核算过（K87，2026-12-18）：四个核心量（节省的实验分钟、重复错误减少、每次决策额外开销、维护分钟）均 `NOT_DERIVABLE`，判定 `NET_VALUE_NOT_ESTABLISHED`（冻结输出原标签 `NOT_FALSIFIED_BY_THIS_ACCOUNTING`；现有证据不足以判定开销是否超过收益，既未证伪，亦未证实净收益；三轮 GPT 评审 PASS，评审非原始台账独立复算，见 `experiments/f5-cost-accounting-2026-12-18/gpt-review/ARCHIVE-ERRATA.md`）；85 min 的取舍裁决是工程判断，不是优化结果。
- 2026-12-18 追记（F5 核心量状态）：上条「四个核心量均 `NOT_DERIVABLE`」部分过期——维护分钟有了会话活跃时间代理的上下界（K89，`BOUNDED_PROXY_ESTIMATE`，维护类 965.9 至 2,116.5 min，agent 墙钟代理不是人工工时），每次决策额外开销有了一个成对样本（K91，`PROCESS_EFFECT_MEASURED`，26.03 对 4.58 min，n=1）；节省的实验分钟与重复错误减少仍 `NOT_DERIVABLE`；判定 `NET_VALUE_NOT_ESTABLISHED` 不变。详见 §7 表下追记。
- 记录以中文为主，对非中文 agent 的可复用性打折（本文的英文摘要即为此补）。
- 十轮评审是一次方法设计过程的记录，**不是十轮独立验证**；其作用是透明性材料，不是方法论有效性的证据。

## 12. 复现

```bash
git clone https://github.com/topprismdata/duckbench-rir && cd duckbench-rir
PY=duck-rl/.venv/Scripts/python.exe
$PY scripts/kb/validate.py                 # 账本校验：2026-12-17 期望 exit 1 / errors=14（全部是 §2.3 披露的冻结债；若出现其它错误则是新增缺陷）
$PY scripts/kb/query.py support CLM:K26:03 # 结论 → 证据 → 文件
$PY scripts/rl/test_budget_gates.py        # 8 个变异体必须全被拦
$PY scripts/kb/refresh_refs.py --dry       # 引用真伪审计：新克隆里 missing 不为 0 属正常（gitignored 产物不在公开克隆里，.work 临时产物已清理；notes rewritten = 写入模式会补的备注数，属检出属性）；不变式 = 无 VERIFIED 引用指向 git 跟踪的文件（违例非零退出）；gitignored 产物需自取后按 kb/data/*.jsonl 的 sha256 核对
$PY .work/tail_risk_report.py .work/gate_omp_st_s2c_8_71.json   # 全分布，不只 best-half
$PY scripts/kb/verify_citations.py          # 需要网络：出处核实
```

## 参考文献（本文引用的、且已核实的外部工作）

1. Sheheitli, H.; Touma, J. R. (2018). *On the dynamics of a spinning top under the influence of rotation: Resonant relative equilibrium states.* Communications in Nonlinear Science and Numerical Simulation. DOI `10.1016/j.cnsns.2017.11.032` — 已核实（Crossref）。
2. Peng, X. B.; Andrychowicz, M.; Zaremba, W.; Abbeel, P. (2018). *Sim-to-Real Transfer of Robotic Control with Dynamics Randomization.* ICRA 2018. DOI `10.1109/ICRA.2018.8460528` — 已核实。
3. Canudas-de-Wit, C. R.; Tsiotras, P.; Velenis, E.; Basset, M.; Gissinger, G. (2003). *Dynamic Friction Models for Road/Tire Longitudinal Interaction.* Vehicle System Dynamics 39(3), 189–226. DOI `10.1076/vesd.39.3.189.14152` — 已核实（题名查询）。
4. Zielinska, T.; Chmielniak, A. (2011). *Synthesis of control law considering wheel–ground interaction and contact stability of autonomous mobile robot.* Robotica 29(7), 981–990. DOI `10.1017/S0263574711000245` — 已核实。
5. Le Cleac'h, S.; Howell, T. A.; Yang, S.; Lee, C.-Y.; Zhang, J.; Bishop, A.; Schwager, M.; Manchester, Z. (2024). *Fast Contact-Implicit Model Predictive Control.* IEEE Transactions on Robotics 40, 1617–1629. DOI `10.1109/TRO.2024.3351554` — 已核实。
6. Garnelo, M.; Czarnecki, W. M.; Liu, S.; Tirumala, D.; Oh, J.; Gidel, G.; van Hasselt, H.; Balduzzi, D. (2021). *Pick Your Battles: Interaction Graphs as Population-Level Objectives for Strategic Diversity.* AAMAS 2021. DOI `10.65109/vhlv2397` — 已核实（题名查询）。
7. Zhang, R.; Xu, Z.; Ma, C.; Yu, C.; Tu, W.-W.; Huang, S.; Ye, D.; Ding, W.; Yang, Y.; Wang, Y. (2024). *A Survey on Self-play Methods in Reinforcement Learning.* arXiv:2408.01072 — 已核实。

> 这些文献在本项目中的角色是**候选课程**（可检验预测的来源），不是已验证的工程结论：其中任何一条进入正式规范，都须先经 §4.1 的转化链并满足 P90 等前置检查。
