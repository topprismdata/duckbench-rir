# PREREG · F5 净工程价值核算（2026-12-18）

> 来源：`papers/methodology-sop.md` §7 F5「开销超过收益」——`净工程价值核算：节省的实验分钟、无效运行减少、重复错误减少 vs 维护分钟、每次决策额外开销`。
> 授权：用户 2026-12-18「继续做 F5」。
> 零训练、零提交；只读。

## 1. 问题

F5 是证伪信号：**若方法开销超过收益，则「适合资源受限环境」的主张被削弱**。
必须分别核算 **收益侧** 与 **开销侧**，并诚实报告哪些量**不可导出**。

## 2. 冻结数据源（全部只读）

| 源 | 内容 | 冻结 |
|---|---|---|
| `duck-rl/budget-ledger.jsonl` | 360 条运行成本（train/eval/probe/bank），分钟 | 见 `f5-inputs.json` |
| `~/.local/state/duckbench-rir/graph-decisions/actions.sqlite3` | 受控动作 12 条（SETTLED 6 / VOID 5 / PENDING 1）、events 52 条、settlements 12 条 | db sha256 记入 |
| git 历史 | 439 commits，其中 `scripts/kb`+`scripts/rl`+`sop-package`+`papers` 81 commits（18.45%） | `gov_commit_share` |
| `scripts/kb/*.py` + `scripts/rl/*.py` + `sop-package/rules/*.yaml` | 67 文件 / 26,450 LOC | `governance_surface` |

## 3. 冻结指标與判据

### 收益侧（benefit）

| 编号 | 指标 | 来源 | 可导出性 |
|---|---|---|---|
| B-1 | 总实验分钟（已花） | ledger = **5,027.0 min**（train 5,005.5 / eval 20.9 / probe 0.4 / bank 0.2） | 可导出 |
| B-2 | **避免的无效运行**：受控动作 REJECTED（预算/证据门拒）7 条、VOID 5 条（190 min） | actions.sqlite3 events | 可导出为计数；**避免的分钟不可导出**（需反事实） |
| B-3 | **节省的实验分钟** | 无对照臂/无反事实运行 → **NOT_DERIVABLE** | — |
| B-4 | **重复错误减少** | 需对比「有/无框架」的历史错误率 → 无对照臂 → **NOT_DERIVABLE** | — |

### 开销侧（cost）

| 编号 | 指标 | 来源 | 值 |
|---|---|---|---|
| C-1 | 机制维护表面 | 67 文件 / 26,450 LOC | 可导出 |
| C-2 | 治理类 commit 占比 | 81 / 439 = **18.45%** | 可导出（下界代理） |
| C-3 | 每次决策的额外开销 | **NOT_DERIVABLE**（无决策耗时日志；session token/推理时间未入账） | — |
| C-4 | 维护分钟 | **NOT_DERIVABLE**（无工时记录；git commit 数仅为代理，非分钟） | — |

### 判据（冻结）

- **若收益侧任一核心量（节省分钟、重复错误减少、每次决策开销、维护分钟）不可导出 → 不能判定 F5 是否触发**，结论记 **`NOT_FALSIFIED_BY_THIS_ACCOUNTING`**，并列出缺字段清单。
- 可导出的量逐条报告：B-1、B-2（计数）、C-1、C-2；不得把「可导出的代理量」拼成伪净额。
- **禁止**用 git commit 数或 LOC 当「分钟」；**禁止**用「token 消耗」等未入账推算当实际开销。

## 4. 诚实边界

- 成本台账不含框架自身开销（agent 推理/人工/验证时间），故本核算**不能**给出净工程价值的正负号；
- 无「不使用框架」对照臂，收益侧的反事实量不存在；
- 结论：`NOT_FALSIFIED_BY_THIS_ACCOUNTING`，不宣称「开销超过收益」也不宣称「收益超过开销」；
- 冻结字段名（供后续补齐）：`Decision.data.overhead_minutes`、`TrainingRun.data.wasted_minutes_counterfactual`、`EvaluationRun.data.decision_latency_minutes`。
