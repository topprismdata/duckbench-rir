你在做一个**独立第三方评审**。请直接给结论，不要铺陈背景。开头必须回显标记 `F5REV1`。

## 背景（已冻结，勿改）

这是一个"证据治理"研究仓（DuckBench RIR 方法论，F1–F5 五项证伪检验）。F5 = 证伪信号「开销超过收益」，检验方法 = 净工程价值核算：节省的实验分钟、无效运行减少、重复错误减少 vs 维护分钟、每次决策额外开销。

刚完成 F5（K87，2026-12-18）：
- **判定 `NOT_FALSIFIED_BY_THIS_ACCOUNTING`**（原冻结标签），追记改为 **`NET_VALUE_NOT_ESTABLISHED`**（净工程价值不可判定）
- **四个核心量 NOT_DERIVABLE**：B3 节省的实验分钟（无对照臂/反事实）、B4 重复错误减少（无有/无框架对照）、C3 每次决策额外开销（无决策耗时日志）、C4 维护分钟（无工时记录）
- **可导出代理量**：
  - B1 总实验分钟 **5,027.0 min**（train 5,005.5 / eval 20.9 / probe 0.4 / bank 0.2；`duck-rl/budget-ledger.jsonl` 360 条；2026-11-27..12-16）
  - B2 避免的无效运行 **仅计数**：REJECTED 事件 **7** 个 / 5 个唯一决策（budget_exhausted 4 / unsettled_previous 2 / already_consumed 1）
  - C1 治理表面 **67 文件 / 26,450 LOC**（`scripts/kb/*.py` + `scripts/rl/*.py` + `sop-package/rules/*.yaml`）
  - C2 治理 commit 占比 **81/439 = 18.45%**（`scripts/kb`+`scripts/rl`+`sop-package`+`papers`）
- **VOID 追记（A1）**：5 个 VOID 动作（预留 190.0 min，可测实跑 3.7 min，墙钟 34.2 min 含结算等待）实际运行过（RESERVED→HANDOFF/STARTED→PENDING_SETTLEMENT→VOID，readings:[]），属**已消耗浪费**，已移出收益侧 B-2；收益侧只保留 7 个启动前 REJECTED 事件（仅计数）
- **干净配置**：冻结 `PREREG.md`/`RESULT.md`/`f5-results.json` 字节未改（B2 字段原样保留），更正落在 `ADDENDUM.md`，注册 `REVISES` 关系
- 评分与缺失字段已冻结列明：`Decision.data.overhead_minutes`、`TrainingRun.data.wasted_minutes_counterfactual`、`EvaluationRun.data.decision_latency_minutes`、`Experiment.data.repeated_error_of`
- 受控动作层 12 条动作/52 事件 仅覆盖 2026-12-14 单日（6 SETTLED / 5 VOID / 1 PENDING_SETTLEMENT），不得外推
- 已知披露：成本台账不含代理推理/人工/验证时间；不用 commit 数/LOC/token 当分钟；代理量不拼伪净额

## 请你做三件事（逐条回答，简短）

1. **核算逻辑是否成立**：从上述数字与判据，`NET_VALUE_NOT_ESTABLISHED` 是否正确？有没有把某个可导出的量错当不可导出、或反之？
2. **分类是否干净**：B-2 收益侧只留 7 个 REJECTED 事件、VOID 移入浪费，是否还有别的项目被错放（例如 C2 18.45% 是否该算开销、B1 是"已花成本"还是"收益"）？
3. **还缺什么才能判定 F5 触发与否**：按重要性排序，最关键缺哪 1–3 个字段/实验设计？

只回答这三问；不要建议改冻结字节（只用追记层更正）。