# ARCHIVE-ERRATA · GPT 评审 3 轮（2026-12-18，登记后追记）

> `ARCHIVE.md` 已以 sha256 入册（`ART:f5-cost-accounting-2026-12-18-gpt-review`），字节不可改；更正落在本文件。

## E1 · A3 落点更正

`ARCHIVE.md` 末节写「`experiments/f5-cost-accounting-2026-12-18/ADDENDUM.md` 增 A3」——**不准确**。
`ADDENDUM.md`（A1/A2）已登记 sha256 入册，字节未动；A3 实际落在**独立文件** `experiments/f5-cost-accounting-2026-12-18/ADDENDUM-A3.md`，并单独登记 `ART:f5-cost-accounting-2026-12-18-addendum-a3`。

## E2 · 「非独立复算」告示（评审自身局限）

`ARCHIVE.md` 称 R1 为「独立核算评审」——**易被读成独立验证**，须限定：
GPT R1 明文自述：**「本次评审基于提交的核算摘要，不构成对原始台账的独立复算」**。
评审者只拿到核算摘要（brief-r1.md），未接触 `budget-ledger.jsonl` / `actions.sqlite3` 原始记录。
⇒ 三轮 PASS 是**文档/核算程序评审**，不是 F5 的独立实验验证，也不代表净工程价值已获证实（R3 原话）。

## E3 · 两轮要点补全（与 ARCHIVE 并读）

- R1 缺失项：P1 有/无框架配对对照实验（相同任务/初始条件/预算/成功标准）、P2 决策增量开销记录（`Decision.data.overhead_minutes`，区分代理推理/人工审核/验证/等待，并扣除无框架时本来也会发生的开销）、P3 治理维护工时台账（开发/维护/故障修复，明确一次性投入与持续维护边界）；三者须同观察窗口、同产出质量标准、同资源计量口径。
- R1 对称证据标准原话：**「REJECTED 是拦截事实，不是已证实的因果收益；VOID 是浪费事实，不是已证实的治理增量成本。两侧应采用对称的证据标准。」**
- R2 三项限定（已在 `ADDENDUM-A3.md` 落盘）：7 事件 ↔ 5 唯一决策 ≠ 避免 7 次无效运行；3.7 min 尚不能归因治理增量成本；动作证据仅单日，不外推至 B1 完整观察期。
- R2 未来净值核算防重复计入：B3 实验节省与 B4 重复错误减少产生的节省不得重复计入。

## E4 · 对已入册结论的影响

无。三轮裁决（R1 PASS / PASS WITH QUALIFICATION / `NET_VALUE_NOT_ESTABLISHED`；R2 认可 A3；R3 最终 PASS）、四个 `NOT_DERIVABLE`、`NET_VALUE_NOT_ESTABLISHED` 判定均不变；本 errata 是文档落点与局限表述的更正。
