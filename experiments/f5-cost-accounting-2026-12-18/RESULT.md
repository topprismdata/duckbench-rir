# RESULT · F5 净工程价值核算（2026-12-18）

> 协议：`PREREG.md`（本目录，冻结后未改）。零训练、零提交、只读。
> 产物：`f5-inputs.json`（冻结输入）、`run_f5.py`（确定性复算）、`f5-results.json`（结论）。
> 输入 sha 锚：`actions.sqlite3` sha256 记入 `f5-inputs.json`（`actions.db_sha256`）；`budget-ledger.jsonl` 360 条。
> 一句话：**核心收益量与成本量均不可导出** → `NOT_FALSIFIED_BY_THIS_ACCOUNTING`；可导出的代理量逐条报告，不拼伪净额。

## 1. 一句话结论

| 项 | 结果 |
|---|---|
| 判定 | **`NOT_FALSIFIED_BY_THIS_ACCOUNTING`** |
| 不可导出核心量 | `B3_saved_experiment_minutes`、`B4_repeated_error_reduction`、`C3_per_decision_overhead`、`C4_maintenance_minutes` |
| 可导出量 | B1 总实验分钟 **5,027.0**；B2 拒绝事件 **7**（5 个唯一决策）、VOID **5**（预留 190 min，实际墙钟 34.2 min）；C1 治理表面 **67 文件 / 26,450 LOC**；C2 治理 commit 占比 **81/439 = 18.45%** |

## 2. 收益侧（`f5-results.json:benefit`）

| 编号 | 指标 | 值 | 可导出性 |
|---|---|---|---|
| B-1 | 总实验分钟 | **5,027.0 min**（train 5,005.5 / eval 20.9 / probe 0.4 / bank 0.2；360 条 ledger；2026-11-27..12-16） | 可导出 |
| B-2 | 避免的无效运行 | REJECTED 事件 **7**（唯一决策 5）：budget_exhausted 4 / unsettled_previous 2 / already_consumed 1；VOID 动作 **5**（预留 190.0 min，实际墙钟 34.2 min） | **仅计数**；避免的分钟需反事实 → NOT_DERIVABLE |
| B-3 | 节省的实验分钟 | — | **NOT_DERIVABLE**（无对照臂 / 无反事实运行） |
| B-4 | 重复错误减少 | — | **NOT_DERIVABLE**（无「有/无框架」历史错误率对照） |

## 3. 开销侧（`f5-results.json:cost`）

| 编号 | 指标 | 值 | 可导出性 |
|---|---|---|---|
| C-1 | 机制维护表面 | **67 文件 / 26,450 LOC**（`scripts/kb/*.py` + `scripts/rl/*.py` + `sop-package/rules/*.yaml`） | 可导出 |
| C-2 | 治理类 commit 占比 | **81 / 439 = 18.45%**（`scripts/kb`+`scripts/rl`+`sop-package`+`papers`） | 可导出（代理，非分钟） |
| C-3 | 每次决策额外开销 | — | **NOT_DERIVABLE**（无决策耗时日志；模型/token 时间未入账） |
| C-4 | 维护分钟 | — | **NOT_DERIVABLE**（无工时记录；git commit 数为代理，非分钟） |

## 4. 与 F5 判据的关系（诚实边界）

- SOP §7 F5 证伪信号「开销超过收益」需要**净工程价值**两侧都可量化；本核算显示机器层**两侧四个核心量均不可导出**，故**不能判定 F5 是否触发**，既不可宣称「开销超过收益」也不可宣称「收益超过开销」。
- 不用代理量（commit 数、LOC、VOID 预留分钟）拼成净额，也不把「token 消耗」等未入账量当开销。
- 跨轮诚实注记：F2 普查（K84 §6）已披露成本台账不含框架自身开销；本轮把该缺口从「披露」升格为「逐字段列明 + 冻结字段名待补」：
  `Decision.data.overhead_minutes`、`TrainingRun.data.wasted_minutes_counterfactual`、`EvaluationRun.data.decision_latency_minutes`、`Experiment.data.repeated_error_of`。
- 补充观察（可导出，非判据）：受控动作层 12 条动作仅覆盖 2026-12-14 单日（6 SETTLED / 5 VOID / 1 PENDING），说明动作闸门只在局部窗口被使用；不得据此外推全程。

## 5. 复算

```
python3 experiments/f5-cost-accounting-2026-12-18/run_f5.py
```
输入冻结于 `f5-inputs.json`（从 `duck-rl/budget-ledger.jsonl`、`actions.sqlite3`、git 历史与脚本文件只读采集；未修改任何源）。
