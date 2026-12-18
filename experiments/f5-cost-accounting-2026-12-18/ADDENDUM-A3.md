# ADDENDUM-A3 · F5 证据语义限定（2026-12-18，GPT 三轮评审 F5REV1→F5REV3 定稿，最终裁定 PASS）

> `ADDENDUM.md`（A1/A2）已登记 sha256 入册，字节不可改；本次 A3 单独成文件，不修改 `ADDENDUM.md`、`PREREG.md`、`RESULT.md`、`f5-results.json`、`K87`。
> 评审原文：`experiments/f5-cost-accounting-2026-12-18/gpt-review/`（`round1.txt` / `round2.txt` / `round3.txt` / `brief-r1..r3.md` / `ARCHIVE.md`）。

## A3 · 证据语义限定（两侧对称标准）

- B1 **5,027.0 min** = 实验资源实际消耗（描述性；非收益、非治理增量成本）
- B2 **7 个 REJECTED 事件 / 5 个唯一决策** = 拦截事实（潜在收益代理；不等于避免了 7 次无效运行，无因果反事实）
- C1 **67 文件 / 26,450 LOC** = 治理规模代理（非维护成本）
- C2 **81/439 = 18.45% commits** = 治理开发活动代理（非工时占比、非开销占比）
- VOID **190.0 min** = 预算预留（非实际消耗）；**3.7 min** = 可测实际浪费（尚不能归因为治理增量成本）；**34.2 min** = 墙钟占用（含等待，不可与实跑相加）
- 受控动作证据仅覆盖 **2026-12-14 单日**，不得外推至 B1 的完整观察期
- **REJECTED 是拦截事实，不是已证实的因果收益；VOID 是浪费事实，不是已证实的治理增量成本；两侧对称证据标准**
- 判定不变：`NET_VALUE_NOT_ESTABLISHED`；四个核心量 `NOT_DERIVABLE` 维持；未来净值核算须防 B3 实验节省与 B4 重复错误减少的节省被重复计入

## SOP F5 行定稿状态句（评审 R2 给出、R3 批准）

**「F5：NET_VALUE_NOT_ESTABLISHED；四个核心量不可导出，现有证据不足以判定开销是否超过收益，既未证伪，亦未证实净收益。」**

## 三轮裁决（详见 gpt-review/ARCHIVE.md）

| 轮 | 标记 | 裁决 |
|---|---|---|
| R1 | F5REV1 | 核算方法 PASS / 证据分类 PASS WITH QUALIFICATION / 实质判定 `NET_VALUE_NOT_ESTABLISHED`；列缺失 P1 对照实验 / P2 决策增量开销 / P3 治理维护工时 |
| R2 | F5REV2 | 认可 A3 + 三项限定（5 唯一决策 ≠ 避免 7 次；3.7 min 不能归因治理增量成本；单日证据不外推）；判定与四个 NOT_DERIVABLE 不变；给出 SOP 定稿句 |
| R3 | F5REV3 | **最终裁定 PASS**；A3 与 SOP 行可直接定稿；无遗留 blocker；无需改冻结字节；批准不代表净工程价值已获证实 |
