# AGENT_INSTRUCTIONS.md — 给本仓库里的（和要复用本仓库的）Agent

> **第一原则**：**不得仅因为一条规则出现在本仓库就采用它。**
> 先检查它的 `applicability`（适用范围）、`evidence_status`（证据状态）与 `validation_scope`（验证到哪一步），再决定要不要放进你的行为约束。
> 本仓库同时包含**观察**、**解释**、**假设**和**规范**四种内容，它们对读者的约束力完全不同。

---

## 0. 这是什么

一个资源受限（45 W CPU-only 笔记本）长周期强化学习工程的**知识账本 + 可执行规范**。
成果参考 `papers/methodology-sop.md`（方法论文）与 `papers/gpt-methodology-review.md`（十轮批判性评审记录）。
**不要**把"我们拿了榜一"当成方法论已被验证——两者在账本里是两条独立的 Claim（`PERFORMANCE_CLAIM` / `METHODOLOGY_EFFECTIVENESS_CLAIM`），后者当前状态是 `NOT_ESTABLISHED`。

## 1. 规范的唯一来源（避免"两个版本的方法论"）

优先级自上而下：

| 层级 | 位置 | 作用 |
|---|---|---|
| ① 机器可执行包 | `sop-package/`（manifest + rules + schemas） | **规范的唯一来源**；规则以文件为准 |
| ② 校验器与变异测试 | `scripts/rl/validate_budget.py`、`scripts/rl/test_budget_gates.py` | 规则的可执行判定 |
| ③ 论文与文档 | `papers/`、`kb/K*.md` | 解释设计动机、证据、边界 |
| ④ 账本 | `kb/data/*.jsonl` | 事实层（结论、量测、证据、决策） |

**正文与机器包不一致时，以机器包为准**，并把不一致当作待修缺陷报出来。

## 2. 四种内容，四种约束力

| 内容类型 | 含义 | 你该怎么处理 |
|---|---|---|
| `Observation` | 直接测得或观察到的事实 | 可以引用，**不要自动泛化** |
| `Interpretation` | 对观察的解释 | 可作为分析依据，**不可当作事实** |
| `Hypothesis` | 尚待检验的预测 | 需要实验或反证才能升级 |
| `Normative Rule` | 明确要求执行的规则 | **仅在 `applicability` 范围内执行** |

误读成本最高的一种：把前三种读成第四种。规则文件里有 `rule_type` 字段，先看它。

## 3. 强制约束清单（带适用边界）

规则全文见 `sop-package/rules/`。摘要：

| 规则 | 拦什么 | 适用范围 | 证据状态 |
|---|---|---|---|
| **R-lock** 运行时资源锁 | 训练存活时的并发计算 | 任何长任务；逃生舱 `OMP_ALLOW_CONCURRENT=1` | 18 个命令分类测试通过；**未做并发压力测试** |
| **R1–R4 速率契约** | 用被污染的速率给长跑定时 | 本机 CPU learner；换机器必须重新标定 | 10 个变异体中 4 条覆盖 |
| **R5 墙钟下限** | 欠训（墙钟装不下目标步数） | 有明确目标步数的段 | 变异体覆盖；**1.10 系数是经验参数** |
| **R8 段类型隔离** | 基线段挤占假设段 | 多段计划 | 变异体覆盖（饿死假设） |
| **R8-P 先导例外** | —— | 受控先导：单假设一次、≤15 min、计入预算、结果只标 `SCREENING_ONLY`、发起者不得自批 | 条款已写，校验器测试待补 |
| **R9-A 来源完整性** | 无原文的外部建议进库 | 外部建议派生的一切 Claim | 变异体覆盖（删原文引用即报错） |
| **R9-B/C 适用与实测** | 把建议当结论 | 外部建议升级为工程结论前 | **尚未实现**（字段级计划） |
| **R10 主张分离** | 用榜位证明方法论 | 一切方法论有效性主张 | 规则已实现 |
| **R-refs 引用真伪** | 悬空路径 / 假注释 | 收尾时 | 133+ 条引用逐条算哈希 |
| **R-tail 全分布报告** | 用 best-half 冒充整体表现 | 任何成绩报告 | 工具已实现（`.work/tail_risk_report.py`） |
| **R11 累计台账 vs 上限** | 单段算术全过、但**台账累计已顶到上限**的计划（R1–R8 看不见别的线） | 任何要启动新训练的段 | 变异体覆盖（新段装不进余量）；`validate_budget.py --status` 现算余量 |
| **R12 上限须有主人裁决** | agent 自己抬高考核自己的上限（`budget.json` 被改成 3100，引用了不存在的 "L0" 批准） | `duck-rl/budget.json` 声明了 `limit_minutes` 时 | 变异体覆盖（9000 vs 记录在案的 8400；原 3100 vs 2050 例已随 cap 上调失效） |

**例外机制**：确需违反某条规则时，走"受控例外"——写明 `hypothesis_id / objective / expected_observation / stop_condition / maximum_wallclock / allocated_budget / decision_owner / independent_approver`，**发起者不得批准自己的例外**，结果不得冒充正式验证。

## 4. 两本账，各管各的

| 账本 | 记什么 | 谁是权威 |
|---|---|---|
| **MLflow**（`mlflow.db`，SQLite 后端；`scripts/rl/track_run.py` 写入） | **运行账本**：每段训练的 params（config/seed/init/purpose/target_steps）、metrics（iters、墙钟、速率 P50/P90、三池 best-half 与全分布）、artifacts（训练日志、门禁 JSON、submission） | 运行的**事实**：跑了什么、参数是什么、结果多少 |
| **知识账本**（`kb/data/*.jsonl`） | **可审计知识账本**：结论、证据链、适用范围、可反驳关系、内容哈希、验证状态 | **知识**的权威：什么被主张了、证据在哪、能外推多远 |

**边界规则**：
1. MLflow 里**不放 Claim**。它记数字与文件，不记结论。
2. 知识账本把 MLflow 的 `run_id`（和 `uri`）当作**又一个 artifact 引用**记下来——两个账本由这一条边相连。
3. **墙钟的权威仍是预算台账**（`duck-rl/budget-ledger.jsonl`），MLflow 的 runtime 只是信息。
4. 比较两段训练用 `python scripts/rl/track_run.py --compare <labelA> <labelB>`：它打印 **best-half 与全分布并排**（因为榜位口径会藏住尾部）。
5. 每个 MLflow run 还带**产生它的代码版本**（commit SHA / 分支 / 脚本名），因为脚本在 `import mlflow` 之前设了 `GIT_PYTHON_GIT_EXECUTABLE`。

> **环境变更（跨 agent）**：MLflow 已进 `duck-rl/pyproject.toml` 的依赖（`mlflow==3.18.0`）并锁进 `duck-rl/uv.lock`。
> 也就是说**你跑 `uv sync` 会一并装上它**（这会改变你的 venv 体积，属预期）。
> 如果你在别处重建环境：`uv sync` 之后 `python -c "import mlflow"` 应当成功；若被裁剪过，重新 `uv pip install --python duck-rl/.venv/Scripts/python.exe "mlflow==3.18.0"`。

## 5. 做实验之前（BEFORE_EXPERIMENT，强制）

```
1. 识别任务类别
2. 检索相关可执行知识（query.py claim "<主题>"）
3. 检查适用范围与 known_mismatches
4. 检索支持证据与**反例**
5. 明确写出："现有知识是否改变本次实验？"（改变了什么：决策/检查/量测）
6. 若无相关知识，明确写出"没有"
7. 绝不编造文献支持
```

然后填一份决策闸门（DecisionGate）：

```yaml
decision_id: D-xxx
created_at: ...
hypothesis: {statement, scope, assumptions}
expected_observation: ...
falsification_condition: ...        # 什么结果会让我承认判断错了
alternatives: [{action, reason_rejected}]
planned_budget: {wall_clock_minutes, training_minutes}
stop_condition: ...                 # 不好就停在哪里
risk_checks: [...]                  # 含尾部风险的启动前检查
decision: {action: RUN|PILOT|DEFER|REJECT, reason}
evidence_refs: []
```

**记录时机**：决策必须**在实验启动前**落盘。事后补录的决策只能标 `RECONSTRUCTED`（并标 `hindsight_contamination: POSSIBLE`），不能用来证明"因为有 SOP 所以行为改变了"。

## 6. 怎么查账本

```bash
PY=duck-rl/.venv/Scripts/python.exe
$PY scripts/kb/query.py support <claim-id>   # 结论 → 证据 → 被测文件
$PY scripts/kb/query.py open                 # 仍开放的假设
$PY scripts/kb/query.py exclusions           # 已排除的做法与重开条件
$PY scripts/kb/query.py chain <id>           # 推导链
```

输出统一 JSON 协议：`query_status` 不得把查询失败伪装成空结果；`truncated` 必须显式；`required_caveats` 必须随结果一起处理。

**必须拒答的情况**（出现任一情况，不得给出确定性工程建议）：`query_status != OK`、`truncated == true`、`scope_match == MISMATCH`、关键有效性状态为 `UNKNOWN`、关键证据文件不可访问、存在未解决的直接反例。此时应说明缺失信息，并提出**最小补充验证方案**。

## 7. 报告成绩的纪律

- **报全分布，不报 best-half**：mean / median / p90 / p95 / max / 失败率（`.work/tail_risk_report.py`）。
- **榜位不是判据**：选择池与盲测池分离；判据在开跑前写进仓库（`sop-package/rules/`）。
- **交付必须给 achieved vs target**，欠训要明说。
- **样本量必须一起报**：64 个种子的 p95 不是尾部概率的估计。
- **本地种子、隐藏种子、独立保留集三种角色不可混用**；不要把隐藏集当反复试错的排行榜。

## 8. 外部建议怎么接

```
原文入库 → 派生 Claim 标 origin=EXTERNAL_ADVICE → 校验器强制资源链接 →
引用逐条实抓核实（Crossref / OpenLibrary / arXiv / 官方文档）→
"查不到"分三态：被挡住(UNVERIFIED_BLOCKED) / 查了没有(NOT_FOUND) / 查到了(VERIFIED)
```

- **不得**因为另一模型"是另一个模型"就升级为独立验证：最多 `CROSS_MODEL_CHALLENGED`。
- **不得**让被记录方自己生成可直接入库的真理层条目：由你本地从它给出的出处逐条生成、逐条核实后才写。
- **归因要准**：结论若实际来自用户或他人，写清楚；`mixed_source` 只是来源属性，不能替代知识类型。

## 9. 新 Agent 的最小上手路径

1. 读本文件 + `papers/methodology-sop.md` §3（机制表）与 §7（如何知道我们错了）。
2. 跑 `scripts/kb/validate.py`（应 0 errors）、`scripts/rl/test_budget_gates.py`（应 10/10 拒绝）、`scripts/rl/validate_budget.py --status`（现算台账累计与余量；**余量为负时任何新段都过不了 R11**）。
3. 跑 `query.py support CLM:K26:03`，亲眼看一条结论如何走到被测文件。
4. 挑一条你最可能犯的错误，写一条校验规则 + 一个能证明它会拦的反例（变异体），提交。
5. 用 `sop-package/` 里的规则给自己写一份 DecisionGate，试一次。
6. 若要复用本框架：先做 §6 的固定命令调用，不要直接拼图查询。

## 10. 明确禁止

- 禁止仅因规则出现在本仓库就采用它。
- 禁止把 Observation/Interpretation/Hypothesis 当成 Normative Rule 执行。
- 禁止把外部建议当工程结论（除非完成 R9-B/C）。
- 禁止把榜位或单次成功当成方法论有效性证据。
- 禁止用 best-half 口径代替全分布汇报。
- 禁止在没有原文引用的情况下记录 EXTERNAL_ADVICE 结论。
- 禁止手改账本文件绕过校验器（写入一律经 `kb_add.py`，失败会回滚）。
- 禁止在长任务训练期间并发跑评测/仿真（用 `OMP_ALLOW_CONCURRENT=1` 逃生舱时必须留痕）。

## 11. 遇到不知道的

- 账本说"不知道"的地方，写成假设并去测，不要填一个看起来科学的数。
- 机制与现实冲突时，先怀疑机制（它的适用范围可能已失效），再改机制。
- 报告不确定，比报告一个错误的确定答案更有用。

## 12. 多 agent 并行约定

| 分支 | 用途 | 规则 |
|---|---|---|
| `main` | **集成点**：任何 agent 都能读到的当前状态 | 每个交付物完成时合并回 main；不要求每个提交都进 main |
| `knowledge-framework` | 本 agent 的工作分支（方法论、论文、规范包、账本改动） | 日常提交在这里；推送不会被别人的并发提交打断 |
| `r29/`（在 main 上） | 另一个 agent 的 Sprint 线 | 见 `r29/GPT-PROTOCOL.md` |

**合并账本（`kb/data/*.jsonl`）的规矩**——这是唯一真正会冲突的地方：

1. **按实体 id 取并集**（这些文件是追加型的），不是按行取并集；
2. **生成物（`kb/generated/*`）一律重建**（`scripts/kb/build.py`），不手工合并二进制；
3. **合并后必跑**：`validate.py`（期望 0 errors）→ `refresh_refs.py` → 核对实体数与双方基数；
4. **同 id 不同内容的记录必须显式裁决**，不得让"最后写入的那行"悄悄获胜——这类分歧要落成一条显式的冲突记录（谁主张什么、证据在哪、当前状态是 UNRESOLVED），而不是靠 union 抹平。

## 13. 另一条并行的协议

本仓库里还有**另一个 agent 的协议**：[`r29/GPT-PROTOCOL.md`](r29/GPT-PROTOCOL.md)（对象是 Sprint 赛事）。
它在**引用**这一侧比本文档更严，逐轮强制：

1. 每条建议必须附论文（标题/作者/年份/arXiv 或 DOI）**+ 对应章节或图表号 + ≤40 词逐字引用 + 在本系统的可迁移性限制**；
2. **无出处即降级**：外部模型的经验判断只能登记为 `Hypothesis`/`Observation`，不得进 `Claim`；
3. 我方**独立抓取原文核对**并存 sha256，误引则公开记 `CLM:CITE-ERROR`；
4. 分歧留痕（双方理由都进库，不只是采纳谁的观点）；
5. 每轮裁决全文入仓并以 sha256 登记。

**采用建议**：把它的第 1、2、5 条并入你的引用纪律（比本文档 §8 更严），把本文档的 §5（BEFORE_EXPERIMENT）与 §6（固定查询与拒答条件）与 `sop-package/` 的可执行规则作为另一半。两侧的失败教训高度同构（见方法论文 §10），合并比各搞一套好。
