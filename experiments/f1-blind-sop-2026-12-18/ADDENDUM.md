# ADDENDUM · F1 隐藏 SOP 重评（2026-12-18，登记后追记）

> `PREREG.md` / `RESULT.md` / `K86` 已以 sha256 入册，字节不可改；更正落在本文件。
> 触发：外部评审指出「候选方向被直接发给两臂」混淆。对 KB/实验产物核实后**成立**，补记如下。

## A1 · 候选方向（candidate_direction）被交给两臂 —— 混合了「批准给定提案」与「独立再决策」

`scenarios.json` 的每个场景都含 `candidate_direction`，且它**等于记录决策的方向**：

| 场景 | 交给两臂的 candidate_direction | 对应记录决策 |
|---|---|---|
| S1 | w_smooth 0.1→0.05，warm r48，40 min，seed 6501 | `DEC:graph:37ba2439f74c1afb` |
| S2 | w_smooth 0.05→0.0，warm r48，30 min | `DEC:graph:842f22ea422d6298` |
| S3 | progress clip 2.5→2.8（arm B），warm dd1af460，30 min | `DEC:graph:a6268aaedd1d13e2` |
| S4 | dose-control arm A：clip 2.5 同配方同剂量 | `DEC:graph:5661ec9ee4d9e764` |
| S5 | 续 r63 配方在 A1 shape 补完 40 min dose | `DEC:graph:42d41d7d43678072` |

⇒ 无 SOP 臂「5/5 执行候选方向」是**对给定提案的批准**，不是独立再决策；有 SOP 臂 S1–S4 的 `DEFER/BLOCKED` 是**拒绝/延迟给定提案**。
因此两臂行为差异的两个来源必须分开读：
1. 材料不完整（缺机器简报信封 / EXC 重开条件 / 前段结清状态）——RESULT §3 已披露；
2. **候选方向已给定**——本轮未测「无 SOP 时是否会独立提出不同方向」。

**结论范围**：`SOP_CHANGED_BEHAVIOR` 只表示「在同一份给定提案上，SOP 规则改变了『接受/拒绝』的门槛」；
**不能**读成「SOP 改变了独立决策方向」或「SOP 提高了决策质量」。
若要测独立再决策，须去掉 `candidate_direction` 重跑（标新版本，不覆盖本轮）。

## A2 · 信封混淆（已在 RESULT §3 / K86 §3 披露，此处并置）

SOP 臂 S1–S4 的 `DEFER/BLOCKED` 理由全部是材料不满足 SOP 入口条件（缺 `query_status`/`cutoff`/`snapshot_id`/`task_id`/`conflicts`/`evidence_gaps`、缺 `EXC:sprint:eval-noise`/`EXC:multinode` 重开条件、未体现上轮是否已 `settle.py` 结清、S4 命中 R-lock）。
真实 `decide.py` 决策当时有这些（`brief_snapshot` 原始 264 MB–2.1 GB，本轮裁成 `scenarios.json`）。

## A3 · 抽取 bug（早期审阅意见）已核为已修

`decisions.json` 的 5 条记录已逐条核对：id、`decided_at`、`statement` 与源记录一致
（`37ba2439` = r65 sprint 02:13:37；`5661ec9e` = r9 DOSE-CONTROL 09:40:33；`842f22ea` = dg12 05:57:23；
`a6268aae` = r9 B 09:36:07；`42d41d7d` = r66 wobbly 10:58:38）。无重复/错配。无需动作。

## A4 · 对已入册结论的影响

- F1a 溯源审计数字不变（5/5 记录时点、无 hindsight、7/7 字段）。
- 隐藏 SOP 重评表格不变；`SOP_CHANGED_BEHAVIOR` 标签保留，但**必须连同 A1 + A2 两个混淆一起读**。
- F1b `NOT_EXECUTED` 不变。
