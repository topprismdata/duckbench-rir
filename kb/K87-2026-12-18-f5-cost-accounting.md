# K87 · F5 净工程价值核算（2026-12-18）

> 来源：`papers/methodology-sop.md` §7 F5「开销超过收益」——净工程价值核算：节省的实验分钟、无效运行减少、重复错误减少 vs 维护分钟、每次决策额外开销。
> 零训练、零提交、只读。证据等级 **MEASURED**（仅限可导出量）。
> 原始产物：`experiments/f5-cost-accounting-2026-12-18/`（`PREREG.md`、`f5-inputs.json`、`run_f5.py`、`f5-results.json`、`RESULT.md`）。

## 1. 设计与执行

- **数据源（只读）**：`duck-rl/budget-ledger.jsonl`（360 条，sha256 `e3062f139360078f…`）、`~/.local/state/duckbench-rir/graph-decisions/actions.sqlite3`（12 动作 / 52 事件 / 12 结算，db sha256 `1b14054c2f48758c…` 记入 `f5-inputs.json`）、git 历史（439 commits）、治理脚本表面（`scripts/kb/*.py` + `scripts/rl/*.py` + `sop-package/rules/*.yaml`）。
- **判据（冻结）**：收益侧与开销侧各四量；任一核心量不可导出 → 不能判定 F5 是否触发，结论记 `NOT_FALSIFIED_BY_THIS_ACCOUNTING`；代理量不得拼伪净额。
- **复算**：`python3 experiments/f5-cost-accounting-2026-12-18/run_f5.py`（确定性，读 `f5-inputs.json`）。

## 2. 结果

### 收益侧（`f5-results.json:benefit`）

| 编号 | 指标 | 值 | 可导出性 |
|---|---|---|---|
| B-1 | 总实验分钟 | **5,027.0 min**（train 5,005.5 / eval 20.9 / probe 0.4 / bank 0.2；2026-11-27..12-16） | 可导出 |
| B-2 | 避免的无效运行 | REJECTED **7** 事件（唯一决策 5）：budget_exhausted 4 / unsettled_previous 2 / already_consumed 1；VOID **5**（预留 190.0 min，实际墙钟 34.2 min） | **仅计数**；避免的分钟需反事实 → NOT_DERIVABLE |
| B-3 | 节省的实验分钟 | — | **NOT_DERIVABLE**（无对照臂 / 无反事实运行） |
| B-4 | 重复错误减少 | — | **NOT_DERIVABLE**（无「有/无框架」历史错误率对照） |

### 开销侧（`f5-results.json:cost`）

| 编号 | 指标 | 值 | 可导出性 |
|---|---|---|---|
| C-1 | 机制维护表面 | **67 文件 / 26,450 LOC** | 可导出 |
| C-2 | 治理类 commit 占比 | **81 / 439 = 18.45%** | 可导出（代理，非分钟） |
| C-3 | 每次决策额外开销 | — | **NOT_DERIVABLE**（无决策耗时日志；模型/token 时间未入账） |
| C-4 | 维护分钟 | — | **NOT_DERIVABLE**（无工时记录；git commit 数为代理，非分钟） |

## 3. 判定

**`NOT_FALSIFIED_BY_THIS_ACCOUNTING`**：收益侧（B-3/B-4）与开销侧（C-3/C-4）的四个核心量在机器层均不可导出，**不能**判定「开销超过收益」也不可宣称「收益超过开销」。

已冻结的缺失字段名（供后续补齐）：
`Decision.data.overhead_minutes`、`TrainingRun.data.wasted_minutes_counterfactual`、`EvaluationRun.data.decision_latency_minutes`、`Experiment.data.repeated_error_of`。

## 4. 边界与附带观察

- 成本台账不含代理推理、人工与验证时间（与 K84 §6 披露一致）；本轮把该缺口从「披露」升格为「逐字段列明」。
- 受控动作层 12 条动作仅覆盖 2026-12-14 单日（6 SETTLED / 5 VOID / 1 PENDING_SETTLEMENT）；不得外推全程。
- 代理量（commit 占比、LOC、VOID 预留分钟）逐条报告但**不**组成净额；不用「token 消耗」等未入账量当开销。
