# ADDENDUM · F5 净工程价值核算（2026-12-18，登记后追记）

> `PREREG.md` / `RESULT.md` / `K87` 与 `f5-results.json` 已以 sha256 入册，字节不可改；更正落在本文件。
> 触发：外部评审指出「VOID 被记入收益侧 B-2」与「判定标签可能被读成『未推翻=主张存活』」。对 `actions.sqlite3` 事件表核实后**成立**，补记如下。

## A1 · VOID 不是「避免的无效运行」——它是已消耗的浪费

事件链显示 5 个 VOID 动作都**实际启动并运行过**（`RESERVED → HANDOFF consumed:true / STARTED → PENDING_SETTLEMENT → VOID`，`readings: []`）：

| action | 预留 min | STARTED→PENDING_SETTLEMENT（实跑） | 墙钟至 VOID（含等待结算） |
|---|---|---|---|
| ACT-e1fbd176 | 30.0 | 1.6 min | 11.0 min |
| ACT-53b41bae | 40.0 | 1.1 min | 6.7 min |
| ACT-dadbaa28 | 40.0 | 1.0 min | 3.4 min |
| ACT-1ab424d5 | 40.0 | 无 PENDING_SETTLEMENT 事件（墙钟 6.1 min 为上限） | 6.1 min |
| ACT-d03717cc | 40.0 | 无 PENDING_SETTLEMENT 事件（墙钟 7.0 min 为上限） | 7.0 min |
| **合计** | **190.0** | **3.7 min（3 个可测）+ 2 个墙钟上限** | **34.2 min** |

⇒ 重新归类：
- **收益侧只保留 7 个启动前 REJECTED 事件**（5 个唯一决策：budget_exhausted 4 / unsettled_previous 2 / already_consumed 1）——且它们只是**拒绝计数**，不是节省分钟（`PREREG` 已冻结 B-2 为 count-only）。
- **VOID 5 个 / 预留 190.0 min / 实跑约 3.7 min / 墙钟 34.2 min 移入中性「已消耗浪费」描述行**，不进收益侧。
- 34.2 min 是 `created_at → updated_at` 墙钟（含结算等待），**不是**计算分钟；不得当开销的分钟数。

`f5-results.json` 的 `B2_avoided_invalid_runs` 字段（由冻结 PREREG 定义生成）保留原样入册；以本追记的重新归类为准。

## A2 · 判定标签的读法

`NOT_FALSIFIED_BY_THIS_ACCOUNTING` 在 `PREREG` 中定义为「四个核心量不可导出 → 不能判定 F5 是否触发」。
等价读法：**`NET_VALUE_NOT_ESTABLISHED` / 净工程价值不可判定**。
**不得**读作「未推翻 = 主张存活」；既不宣称开销超过收益，也不宣称收益超过开销。
