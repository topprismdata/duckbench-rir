# PREREG · F2 历史运行离线分类：决策质量四率普查（2026-12-17）

> 来源：`papers/methodology-sop.md` §7 F2（`流程增加但决策质量不变`）。
> 检验方法（SOP 原文）：历史运行离线分类——无效实验率、重复失败率、决策推翻率、Useful Experiment Rate（排除假设的失败实验也算有用）。
> 前案：SOP §7 该行状态为「协议已定，未执行」；本案为首次执行。
> 零训练、零提交、**只读**知识图谱；不写入任何 KB 记录。

## 1. 问题

SOP 主张「结构化知识 + 证据追踪 + 受控实验流程」能提高效率。F2 是它的证伪信号之一：
若流程加厚而决策质量指标不变，则该主张在效率维度被削弱。

要执行它，必须先回答：**这四个率在现有记录里到底可不可导出？**
本案的设计原则是**先冻结可导出性判定，再算数**：凡机器层没有对应标签的率，记 `NOT_DERIVABLE` 并写出缺哪个字段，
**不得**用主观判断或叙述性材料填充，否则普查会把「我没标」伪装成「我测了」。

## 2. 冻结数据源与总体

| 编号 | 路径 | 用途 | 规模（冻结时） |
|---|---|---|---|
| D1 | `kb/data/knowledge.jsonl`（live） | Decision / Hypothesis / CompetitionAttempt / Counterexample | 894 实体 |
| D2 | `kb/data/relations.jsonl` | REVISES / SUPERSEDES / REFUTES / SETTLES / YIELDS_KNOWLEDGE / TESTED_BY | 836 关系 |
| D3 | `kb/data/experiments.jsonl` | Experiment 登记 | 35 记录（29 Experiment） |
| D4 | `kb/data/evaluations.jsonl` | TrainingRun / EvaluationRun / MetricResult / Settlement | 133 记录 |
| D5 | `duck-rl/budget-ledger.jsonl` | 运行成本（秒） | 360 条 |

总体分母（冻结）：

- **Decision 总体** = D1 中 `type=Decision` 的记录数；分层 `graph`（id 以 `DEC:graph:` 开头，机器注册、带 `round_plan` 等完整轮次计划字段）与 `hand`（人工书写、仅 `statement`/`decided_at`/`authority`）。
- **Experiment 总体** = D3 中 `type=Experiment` 的记录数。
- **TrainingRun 总体** = D4 中 `type=TrainingRun`。
- **CompetitionAttempt 总体** = D1 中 `type=CompetitionAttempt`。
- **成本总体** = D5 全部条目，按 `kind` 分层。

## 3. 冻结指标与判据

### M-1 决策推翻率（可导出）

`R_overturn = |{d ∈ Decision : ∃ 入边 relation ∈ {REVISES, SUPERSEDES, REFUTES}, to = d.id}| / |Decision|`

同时分层报告（graph / hand），并报两个辅助率：

- `R_settled` = 有入边 `SETTLES` 的 Decision 占比（结算覆盖）；
- `R_yields` = 有出边 `YIELDS_KNOWLEDGE` 的 Decision 占比（知识产出）。

分母口径固定为 Decision 总体；**不**把 Claim 混入分母（Claim 另有 143 条，混入会使率不可解释）。

### M-2 实验→可证伪问题链接率（可导出，是代理而非目标量）

`R_linked = |{EXP ∈ Experiment : ∃ 出边 TESTED_BY}| / |Experiment|`

其补集 `1 − R_linked` = **未挂假设的实验占比**。这是「无效实验」的**必要条件代理**：
一个没挂到可证伪假设的实验，无法被判定为有用；但它**不等于**无效实验率（有的实验目的不是检验假设，而是建立基线/计量成本）。
因此本案**不**把 `1 − R_linked` 报成无效实验率。

### M-3 重复失败率（部分可导出）

按论文口径 `RFR = N(重复已知失败实验) / N(全部实验)`，必要复现与「条件实质变化后的重新验证」从分子中排除。

机器层可导出的失败签名只有两类，故本案报**下界**并显式标注：

- `RFR_trunc` = TrainingRun 中 `termination_reason = sigterm`（被 SIGTERM 截断、非自然终止）占比；
- `RFR_dup` = CompetitionAttempt 中带 `duplicate_attempt` 标记的占比。

**排除规则（冻结）**：同一 `task_ref` 且同一失败签名、且其间**无** `effective_parameters` 变化者计入分子；
若两次失败之间配置发生变化，视为「条件实质变化后的重新验证」，**排除**。

### M-4 无效实验率 / Useful Experiment Rate（**NOT_DERIVABLE**）

判定：KB 机器层**没有** per-run「该运行是否回答了其预注册研究问题」的标签。

- D3 的 Experiment 有 `purpose` / `success_criteria` / `stop_criteria`，但**无**结局字段（29 条中仅 2 条带 `result`，且为自由文本）；
- D4 的 EvaluationRun 只有 `execution_status`（全部 ok/completed）与 `evaluation_role`，**无**「问题是否被回答」；
- D5 只有耗时，**无**结局。

缺失字段（冻结命名，供后续补齐）：`Experiment.data.question_resolved ∈ {YES, NO, UNINFORMATIVE}`，
或 EvaluationRun 上的等价字段；`Useful Experiment Rate` 另需 `Experiment.data.informed_later_decision ∈ {YES, NO}`。

**禁止**用叙述材料（K 文档正文、GPT 判决原文）人工归类来替代该字段：那会产生一个不可复算、不可审计的率，
并且归类者（本仓 agent）与被评价对象（本仓流程）同源，属自证。

### 判据与结论语义（冻结）

1. 本案产出四个率的**可导出子集**（M-1 全部、M-2、M-3 下界），以及对 M-4 的不可导出判定与缺字段清单。
2. **F2 是否触发不能由本普查判定**：F2 的证伪需要「使用框架 vs 不使用框架」的对照臂，而历史运行全部在框架内产生，无对照臂。
   因此结论只能写 `NOT_FALSIFIED_BY_THIS_CENSUS`（本普查未能否证 F2），**不得**写「F2 未触发」或「机制有效」。
3. **时代切分**仅作敏感性、非主判据：boundary A = `2026-12-11T00:00Z`（预注册轮次计划与门禁进入常规之日），
   boundary B = `2026-12-13T00:00Z`（r6-v6 冻结）。两边界下的 M-1 分层率并报，用于展示结论对边界选择的敏感度。
   **hindsight 污染披露**：时代归属由事后阅读确定（与 F1 同类污染），故切分结果只作描述，不作推断。
4. 所有率必须以 `分子/分母` 显式给出，并附 `DENOMINATOR_NOTES`；任何被排除的记录必须列出 id 与排除理由。

## 4. 输出

- `experiments/f2-decision-quality-census-2026-12-17/f2-census.py`（可复算，只读）
- `experiments/f2-decision-quality-census-2026-12-17/f2-results.json`（分子/分母/排除清单/不可导出项）
- `experiments/f2-decision-quality-census-2026-12-17/RESULT.md`

## 5. 非目标

- 不做对照臂、不新训、不提交、不写 KB；
- 不评价「机制是否有效」（第三层主张），只执行 SOP §7 F2 规定的离线分类；
- 不把本普查结果写进任何 Claim 的支持证据，除非后续单独走资格判定。

## 6. 追记（2026-12-17，执行中发现并修正；append-only，不改上文冻结文本）

**缺陷**：§2 的 D1 只列了 `kb/data/knowledge.jsonl`，首版 `f2-census.py` 据此只在 knowledge 平面上建实体总体。
实测这是错的——本仓实体跨 `kb/data/` 全部平面分布：

| 类型 | 只在 knowledge.jsonl | 跨全部平面（正确） | 漏在哪 |
|---|---|---|---|
| Decision | 53 | **54** | `domain.jsonl` 的 `DEC:KB-V30-2026-12-02`（GPT KB v3.0 verdict） |
| Experiment | 29 | **37** | `knowledge.jsonl` 内另有 8 条 Experiment |
| TrainingRun | 21 | **26** | `knowledge.jsonl` 内另有 5 条 TrainingRun |
| MetricResult | 53 | 55 | 同上 |

**修正**：`f2-census.py` 现跨 `domain/assets/experiments/evaluations/knowledge/learning` 六平面建总体
（与 `scripts/kb/register_k83_2026_12_17.py:existing_ids()` 同一口径）。分母随之改变：
Decision 54、Experiment 37、TrainingRun 26。

**连带纠正一条错误推论**：首版曾据「`DEC:KB-V30-2026-12-02` 不在 knowledge.jsonl」推断
`YIELDS_KNOWLEDGE` 的关系目标不存在。**该推论作废**——该实体存在（`domain.jsonl`，`type=Decision`）。
跨平面核对后 836 条关系的悬空端点数为 **0**。本案不报告任何「悬空关系」结论。

**对冻结判据的影响**：无。§3 的指标定义、排除规则与结论语义不变；只有分母数值随总体修正而变。