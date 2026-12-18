# ADDENDUM · F5 P2 决策开销字段的写入器（2026-12-18，登记后追记）

> `PREREG.md` / `RESULT.md` / `K87` / `f5-results.json` / `ADDENDUM.md` / `ADDENDUM-A3.md`
> 已以 sha256 入册，字节不可改；本文件登记**新增能力**，不改冻结字节，也不改写既有判定。
> 触发：K87 §3 把 `Decision.data.overhead_minutes` 列为「已冻结的缺失字段名（供后续补齐）」，
> 当时**无写入器**。本追记记录该字段现已有校验写入器，以及它的边界。

## A1 · 写入器是什么

`scripts/kb/decide.py` 的 `freeze()` 现接受可选的 `overhead_minutes` 提案字段，
在校验通过后写入冻结记录 `data.overhead_minutes`（无该字段时记录里**不出现**该键）。

接受的形态：

| 输入 | 记录结果 |
|---|---|
| 标量 `12` | `{"total": 12.0}` |
| 四类映射 `{agent_reasoning, human_review, verification, waiting}` | 各类别 + `total`（缺省为类别和） |
| 映射 + `no_framework_baseline_minutes` | 上述 + `net_incremental_minutes = total − baseline` |

四类是 F5 评审 P2 要求的开销类别；`no_framework_baseline_minutes` 承载 P2 的第二半边
（**扣除无框架时本来也会发生的开销**），使记录能表达**净增量**开销而不只是毛值。

## A2 · 拒绝什么（fail-closed，不静默丢弃）

| 输入 | 拒绝码 |
|---|---|
| 非数值 / 负数 / NaN / Inf / 布尔 / 未知键 | `overhead_minutes_invalid` |
| 声明的 `total` 与类别和不一致（>1e-9） | `overhead_total_mismatch` |

即：毛值必须等于它所拆分的类别之和；一个自相矛盾的开销标注会被拒绝，而不是被接受或忽略。

## A3 · 语义边界（必须连读）

- **不进指纹**：`overhead_minutes` 不在 `DECISION_FIELDS`，也不在指纹前像里——
  记录一个决策花了多少时间**不改变该决策授权什么**，事后补记不需要重新冻结。
- **是断言不是计算**：`provenance.asserted_fields` 在提供该字段时列出 `overhead_minutes`
  （与 `round_plan` 同为提案者自报），**不**列入 `computed_fields`。
- **只记录，不测量**：数值是提案者自报的分钟数，不是仪表读数；`no_framework_baseline_minutes`
  同样是自报值，扣减结果的可靠性完全取决于该自报值。
- **不回填**：既有冻结决策**没有**该标注，本追记不追溯补写任何历史决策。
- **对 F5 判定的影响：无。** K87 判定 `NET_VALUE_NOT_ESTABLISHED`（四核心量机器层不可导出）
  **不变**——写入器只使**未来**的决策可以携带开销标注；历史决策仍然没有标注，故 C-3/C-4
  （每次决策额外开销 / 维护分钟）对历史记录**仍是 NOT_DERIVABLE**。

## A4 · 验证

`scripts/kb/test_decide.py`：**56 passed / 41 subtests passed**（`python3 -m pytest test_decide.py`）。
新增用例：

- `test_overhead_minutes_is_optional_and_excluded_from_fingerprint`——带标注与不带标注的提案
  得到**相同** decision id；无标注记录不含该键；标注在 `asserted_fields` 而不在 `computed_fields`；
  `verify()` 仍授权。
- `test_overhead_minutes_scalar_is_recorded_as_total`——标量记为 `{"total": …}`。
- `test_overhead_minutes_baseline_yields_net_incremental`——baseline 2.0 / 毛值 6.0 ⇒
  `net_incremental_minutes = 4.0`。
- `test_overhead_minutes_refuses_a_total_contradicting_the_category_sum`——`overhead_total_mismatch`。
- `test_overhead_minutes_refuses_malformed_values`——13 个畸形输入全部拒绝且不落库。

## A5 · 未做（诚实缺口）

- 没有「有/无框架」对照臂 ⇒ `no_framework_baseline_minutes` 只能靠自报，无法机器验证（P2 第二半边仍缺证据）。
- 没有工时台账 ⇒ 维护分钟（C-4）依旧不可导出（P3 未做）。
- 本追记不声称任何开销数字；它只声称**写入器存在且被测试覆盖**。