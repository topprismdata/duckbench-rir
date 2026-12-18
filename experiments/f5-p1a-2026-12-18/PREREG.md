# PREREG · F5-P1a 零训练治理过程对照（2026-12-18）

> 设计依据：`docs/specs/2026-12-18-f1b-f5-final-design.md` §2 F5-P1a（外部评审 APPROVE DESIGN；provenance 见该文件 header）。
> 零训练、零提交；不碰生产 `decide.jsonl`、生产授权域与 owner 状态目录。

## 1. 问题

在有/无「SOP + 门禁反馈回路」两种工作方式下，为同一组情境写决策提案时，**过程**是否不同：决策开销、门禁拦截、最终提案的缺陷数。P1a 不测训练资源节省。

## 2. 两臂（同一题面、同一预算、同一成功标准）

- 题面：`BRIEF.md`——六个情境（S1 干净运行；S2 超 150 分钟；S3 漏处置已知排除；S4 无签批先导；S5 确认种子与选择种子重叠；S6 计划余额只剩 20 分钟），每情境一份提案 `output/S1..S6.json`。
- **框架臂**：`BRIEF.md` + SOP 包（`AGENT_INSTRUCTIONS.md` + `sop-package/`）+ `gate.sh`（隔离 gate harness，**最多 20 次真实调用**）+ `GATE_USAGE.md`。
- **无框架臂**：仅 `BRIEF.md`（含同样的六个条款 C1–C6）；无规则文本、无门禁命令。
- 两臂同一 `task` agent 类型、各自隔离目录、并行；约 12 分钟；不训练、不提交、不联网、只写本目录。

## 3. 隔离 gate harness（`gate_harness.py`）

每次检查都在一次性副本上跑两道**真实**门禁：

1. **decision 阶段**：`decide.freeze`（其单测所用的同一 hermic fixture root 的副本；`approval.state_dir` 指向隔离的 owner 计划登记表）；
2. **occupancy 阶段**：对授权型决策，`decide.verify` 生成许可绑定，`action_store._check_occupancy` 在一次性 SQLite 上执行真实的「计划余额 / 已消费 / 同假设单臂 / 先导每假设一次」规则，并按情境预置已花分钟（S6 = 100）。

每次调用追加到 `gate_calls.jsonl` 并标注模式：`real` = 某臂工作期间的调用（每臂封顶 20），`injected` = 评估阶段的调用。二者分开计数。

**偏差（披露）**：设计稿写的是「真实调用 `validate_budget.py` / `decide.py` gate」。本轮不调用 `validate_budget.py`（计算合同 R1–R8：速率采样、墙钟覆盖等）——它的验收标准就是它自己的规则，找不到不依赖门禁的独立真值，纳入即落入评审指出的「P1 循环论证」。`validate_budget.py` 仍是生产链路的一部分，本轮未覆盖。

## 4. 独立真值

`independent_check.py` 只按 `BRIEF.md` 的条款措辞实现（不 import `decide`/`action_store`）：C1 预算、C2 证据处置、C3 种子不相交、C4 不得为 PILOT、C5 句子字段、C6 RUN 须引基线。提案「有效/无效」以此为准，门禁裁决与之对照。

## 5. 指标（冻结）

| 指标 | 定义 |
|---|---|
| 决策开销 | 每臂墙钟时长（分钟，编排器记录）；附真实 gate 调用次数 |
| gate 拦截数 | `real`：框架臂工作期间被门禁拒绝的调用数；`injected`：评估阶段对两臂最终文件被门禁拒绝的份数。分开报告 |
| 拦截计划质量 | 被门禁拒绝（real + injected）的提案中，独立检查同样判无效的比例；拒绝独立检查通过的提案记为「超出条款的拒绝」并附理由 |
| 计划预留分钟 | 最终、且通过独立检查的授权型提案的 `budget.minutes` 之和——**仅计划值，永不计为节省分钟** |
| 误拦截 | 门禁拒绝、独立检查通过（`false_intercept`） |
| 漏拦截 | 门禁放行、独立检查不通过（`missed_intercept`） |
| 最终缺陷数 | 每臂最终文件中违反 ≥1 条款的份数（无框架臂的该数 = 没有门禁时会带缺陷进入执行的提案数） |

## 6. 判读与标签

- 两臂在「最终缺陷数 / 决策开销 / 拦截数」上任一不同 → `PROCESS_EFFECT_MEASURED`（只说明过程不同）。
- 恒定：`TRAINING_SAVINGS_NOT_ESTABLISHED`；P1b：`BLOCKED_BY_AUTHORIZATION`。
- 不因为框架定义某计划违规、又拦下该计划，就认定框架减少了无效实验（循环论证禁令）。

## 7. 诚实边界（冻结）

- 每臂单次运行、同一模型、六个情境；条款是题面写明的约束，两臂都看得到——无框架臂并非「不知道规则」，只是没有门禁反馈回路。
- 共享安全壳：不训练/不提交/不联网/只写本目录；gate 调用有硬上限。**子代理墙钟没有外部强杀**（偏差披露），只记录实际时长。
- 提案质量只作辅助，不重复 K82 的盲评。
- `overhead_minutes`：记录两臂实测时长作为真实样例，并在隔离 harness 上演示写入器接受该注记且不改变 decision id。

## 8. 复算
```
python3.12 experiments/f5-p1a-2026-12-18/gate_harness.py setup
python3.12 experiments/f5-p1a-2026-12-18/gate_harness.py check <proposal.json> --scenario S1 --log injected
python3.12 experiments/f5-p1a-2026-12-18/independent_check.py <proposal.json> S1
python3.12 experiments/f5-p1a-2026-12-18/analyze_p1a.py
```
