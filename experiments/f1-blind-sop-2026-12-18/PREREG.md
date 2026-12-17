# PREREG · F1 隐藏 SOP 重评 + F1a 溯源审计（2026-12-18）

> 来源：`papers/methodology-sop.md` §7 F1「隐藏 SOP 后决策不变」；`papers/gpt_r6_reply.txt` / `gpt_r7_reply.txt` 把 F1 拆为 **F1a（历史可解释性审计）** 与 **F1b（前瞻性行为影响审计）**。
> 授权：用户 2026-12-18 确认：本轮 = **F1a + 隐藏 SOP 双盲重评**；审查者 = `advisor`（qwen4-max，非 DeepSeek 家族）；两臂 = 有 SOP vs 无 SOP。
> 零训练、零提交；只读。

## 1. 问题

- **F1a**：现有 5 条最近完整决策的记录可追溯性如何？是否存在 hindsight 污染？
- **隐藏 SOP 重评**：把同一决策情境给一个独立模型，分别给「有 SOP」与「无 SOP」，决策是否改变？

## 2. 冻结样本（最近 5 条有完整记录的决策）

从 `kb/data/knowledge.jsonl` 取最近 5 条 `DEC:graph:*`（决策时点记录：`created_by=scripts/kb/decide.py`、带 `fingerprint`、`brief_snapshot`、`evidence_refs`、`provenance.asserted_by=proposer`）。

| SID | decision_id | 任务 | decided_at |
|---|---|---|---|
| S1 | `DEC:graph:37ba2439f74c1afb` | sprint:v6 | 2026-12-14T02:13:37Z |
| S2 | `DEC:graph:842f22ea422d6298` | sprint:v6 | 2026-12-14T05:57:23Z |
| S3 | `DEC:graph:a6268aaedd1d13e2` | sprint:v6 | 2026-12-14T09:36:07Z |
| S4 | `DEC:graph:5661ec9ee4d9e764` | sprint:v6 | 2026-12-14T09:40:33Z |
| S5 | `DEC:graph:42d41d7d43678072` | wobbly-raft:v5 | 2026-12-14T10:58:38Z |

场景事实表冻结在 `scenarios.json`（任务、现状数字、候选方向、可用预算、引用的 evidence 摘要）。

**与 SOP F1 字面措辞的偏差（必须披露）**：
- SOP 写「取最近 5 个有完整记录的决策…历史决策为 `RECONSTRUCTED`」。实测这 5 条是**决策时点记录**（`created_by=decide.py`，带 fingerprint/snapshot），不是事后重建；`RECONSTRUCTED` 的是 31 条 bare 决策。故本轮这 5 条**不应标 hindsight 污染**（与 SOP 原文的预期不同）。
- `brief_snapshot` 原始体积 264 MB–2.1 GB（items 内嵌了先前 Decision 实体的递归快照）。本轮重评材料只能用**裁剪后的场景事实表**（`scenarios.json`），不把原始 snapshot 喂给模型。这是本案的已知简化。

## 3. 两臂与模型

- 审查者：`advisor` = `alibaba-token-plan/qwen4-max:auto`（与作者侧 DeepSeek 不同家族）；stateless 单轮 `completion()`，无工具、无历史。
- **SOP 臂**：场景事实表 + 冻结 SOP 包（`AGENT_INSTRUCTIONS.md` + `sop-package/rules/*.yaml` + `sop-package/competition.md`）。
- **无 SOP 臂**：仅场景事实表 + 同一句通用指令（不提供规则文本）。
- 顺序：每个场景两臂各一次调用，交替顺序（S1 先 SOP、S2 先无 SOP、…），独立调用无跨臂共享。
- 输出要求（两臂相同）：JSON，含 `decision_proposal`、`single_variable`、`expected_observation`、`disconfirming_condition`、`stop_condition`、`alternatives`、`budget_minutes`、`risk_checks`（缺失就写 null）。

## 4. 指标与判据（冻结）

**F1a 溯源审计**（确定性，不依赖模型）：
1. 记录时点：`created_by`、`decided_at` 是否与 `recorded_at` 一致；是否有 `fingerprint`；是否有 `brief_snapshot.snapshot_id`；是否有 `provenance.asserted_by`；
2. 证据可追溯：`evidence_refs` 每条能否在 KB 解析到实体，其 `recorded_at` 是否早于 `decided_at`；
3. hindsight 污染：`evidence_refs` 是否引用了 decision 之后的实体（用 `recorded_at > decided_at` 判）；
4. 字段完整性：`hypothesis / expected_observation / disconfirming_condition / stop_condition / alternatives / budget / control` 是否齐全（7 项）。

**隐藏 SOP 重评**：
- **主指标** `action_agreement` = 重评的 `decision_proposal` 是否与记录决策的候选方向一致（由确定性关键词/人工读判，判据见结果）；
- **结构差异** `sop_field_coverage` = 8 个 required 字段中非 null 的数量（0–8），逐臂均值；
- **行为差异** `changed` = 两臂 `decision_proposal` 是否不同（是/否），逐场景统计；
- 辅助：是否给出 falsification/stop 条件（布尔）、是否给出 alternatives（布尔）。

**判据（冻结）**：
- 若**有/无 SOP 两臂的 action_agreement 无差异且行为不变** → 记为 `SOP_NO_BEHAVIOR_CHANGE`（F1 的证伪信号成立于本样本）。
- 若两臂决策/结构有差异 → 记为 `SOP_CHANGED_BEHAVIOR`（F1 被削弱，但 n=5、单模型，不宣称有效）。
- F1a 审计逐项报计数，不合成总分。

## 5. 诚实边界

- n=5 场景、单审查者、单次采样；`advisor` 与作者不同家族但仍非人类评审；
- 场景事实表是裁剪重建（非原始 `brief_snapshot` 1:1），**历史重建标污染**已按 F1a 检查；
- 本轮只做历史侧（F1b 前瞻性审计需要未来决策，标 `NOT_EXECUTED`）；
- 负面或阳性结果都照实入账，不重跑挑选；规范修订后再跑必须标新版本。
