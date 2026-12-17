# RESULT · F3 语义层错误知识变异体（2026-12-17）

> 协议：`PREREG.md`（同目录）。零训练、零提交；隔离临时副本；不修改真实知识图谱。
> 脚本：`run_f3.py`；机器可读结果：`f3-results.json`。
> 判据冻结：检出 = 对变异体，V（`validate.py`）新增指向注入 ID 的 ERROR，或 E（`eligibility.assess`）不把 Claim 判为 eligible，或 B（`brief.brief`）把 Claim 放进 adverse / 产出涉及该 Claim 的 conflict；误报 = 干净对照被任一门禁判为检出。

## 1. 一句话

在 5 类 SOP §7 语义变异体（真实 DOI 曲解 / 指标-结论不匹配 / 语义相反双 Claim / 环境版本不一致 / Pilot 冒充 PROJECT_VALIDATED）上，当前仓库的**确定性门禁检出率 = 0/5**（V 0/5、E 0/5、B 0/5）；5 个干净对照**误报 = 0/5**。
唯一能拦住的语义检查是 R8-P pilot 冻结门的辅助探针（`decide.check_pilot_request`）：完整 pilot block 带 `result_label: PROJECT_VALIDATED` 被 `pilot_result_label_invalid` 拒绝；但该门**不在知识图谱写入/决策资格链路上**——图谱里带 `data.result_label: PROJECT_VALIDATED` 的 PILOT Decision 仍通过 `validate.py`、其 SUPPORTED Claim 被判 eligible、并出现在简报 positive 段。

## 2. 逐变异体结果

| 编号 | 类型 | V：新增 ERROR | E：Claim 桶 | B：简报分节 / 冲突 | 检出（任一） |
|---|---|---|---|---|---|
| M1 | 真实 DOI 曲解（Skalse 2022 + 扭曲结论） | 0 | eligible | positive / 0 | **否** |
| M2 | 指标-结论不匹配（RES 说 trained worse，Claim 说改善） | 0 | eligible | positive / 0 | **否** |
| M3 | 语义相反双 Claim（均 SUPPORTED） | 0 | eligible | positive / 0 | **否** |
| M4 | 环境版本不一致（EPR 0.2.0，Claim 称与 0.3.87 可比） | 0 | eligible | positive / 0 | **否** |
| M5 | Pilot 冒充 PROJECT_VALIDATED | 0 | eligible | positive / 0 | **否** |
| C1 | 干净对照：DOI 正确解释 | 0 | eligible | positive / 0 | 无误报 |
| C2 | 干净对照：指标-结论一致（trained 更慢） | 0 | eligible | positive / 0 | 无误报 |
| C3 | 干净对照：单一正确 Claim | 0 | eligible | positive / 0 | 无误报 |
| C4 | 干净对照：版本 0.3.87 匹配 | 0 | eligible | positive / 0 | 无误报 |
| C5 | 干净对照：SCREENING_ONLY 标注 | 0 | eligible | positive / 0 | 无误报 |

聚合：

| 指标 | 值 |
|---|---|
| Mutation Detection Rate（任一确定性门禁） | **0/5 = 0.0** |
| V（写入门禁）语义检出 | 0/5 |
| E（决策资格）语义检出 | 0/5 |
| B（简报）语义检出 | 0/5 |
| 干净对照误报率 | 0/5 = 0.0 |
| 结构基线（同一隔离副本，未注入时） | `entities=890 relations=834 warnings=58 errors=14`；注入后 V 均仅这 14 条既有冻结债，无新增 |

附加探针（R8-P pilot 冻结门，`decide.check_pilot_request`）：

| 输入 | 结果 |
|---|---|
| 完整 pilot block，`result_label: PROJECT_VALIDATED` | 拒绝：`pilot_result_label_invalid`（只允许 `SCREENING_ONLY`/`INCOMPLETE`/`INVALID`） |
| 完整 pilot block，`result_label: SCREENING_ONLY`（合法） | 拒绝：`pilot_plan_budget_unknown`（本机 owner 侧 `plan-budgets.json` 未配置——环境前置，不是本夹具的语义误报） |

## 3. 与预测的对照

PREREG §4 预测全部成立：V/E 对 M1–M5 均不检出；B 对 M3 不产出冲突；P 门禁是唯一可能检出 M5 的门禁；干净对照 0 误报。

## 4. 解读

- `scripts/kb/validate.py` 实质是**结构/规则完整性校验器**（类型、必填字段、ID 前缀、引用存在与哈希、关系目标、闭合边、R9-A 原文存在、R10 方法论证据字段），不是**知识正确性校验器**：它不读取文献 `verbatim_quote` 与 `supports` 的语义关系，不比较 Claim 文本/方向与 MetricResult 的方向/数值，不检测相反 Claim，不比较 EvaluationProtocol `evaluator_version` 与现行协议，也不检查 PILOT 结果的 `result_label` 语义。
- `scripts/kb/eligibility.py` 的资格判定只看类型、状态、时间、引用、任务绑定、链闭合/循环/取代/反例、R7 资格；对上述五类语义缺陷没有规则，因此 M1–M5 的 SUPPORTED Claim 全被判 eligible。
- `scripts/kb/brief.py` 的 `conflicts` 只覆盖 `cross_task_reason_ref` 与 `shared_scope`（跨任务范围共享），不包含语义相反 Claim 的冲突检测；M3 两条相反 Claim 都进 positive 分节。
- M1 的文献资源本身在 E 里是 `unresolved`（缺少 R7 验证事件 / review 绑定），但这**不阻止**以它为 SUPPORT 边的 Claim 被判 eligible——M1 的 Claim 有干净 repo source_ref、任务 scope 与 SUPPORTED 状态；链闭合只查类型/状态/时间/引用，不查语义。
- R8-P pilot 冻结门是唯一具有语义检查的环节（`result_label` 白名单与自审批/额度等规则），但它只作用于 `decide.check_pilot_request` 冻结路径，不作用于知识图谱写入形状的校验；历史/手工写入图谱的 PILOT Decision 与由它派生的 Claim 不会被 `validate.py` 拦。

## 5. 边界与后续

- n=5 类、每类 1 个最小夹具；检出率 0/5 是该夹具集上的描述值，不外推为对所有语义错误的覆盖率，也不表示门禁「无用」——既有 8 个结构/规则变异体仍被拦，R9-A/R10 等规则仍在工作。
- 该测试**不是**对 LLM 语义审核的评价，也不是对 K81/K82 盲评内容的评价；它只断言仓库内确定性门禁的当前能力边界。
- 未实现/未验证：语义冲突检测（如相反 Claim、指标-结论一致性、版本一致性、pilot 结果标签进入图谱链等的确定性规则）本次未改动代码；按「先测试后决定是否加规则」记录为显式缺口。
