# RESULT · F1 隐藏 SOP 重评 + F1a 溯源审计（2026-12-18）

> 协议：`PREREG.md`（本目录，冻结后未改）。零训练、零提交、只读。
> 产物：`decisions.json`（5 条决策明细）、`scenarios.json`（5 个场景事实表）、`sop_bundle_files.json`、
> `f1a-audit.json`、`f1-results.json`、`responses/S{1..5}.{sop,nosop}.txt`。
> 审查者：`advisor` = `alibaba-token-plan/qwen4-max:auto`（非 DeepSeek 家族）。

## 0. 一句话

- **F1a 溯源审计**：5/5 决策都是**决策时点记录**（非事后重建），fingerprint / snapshot / provenance 齐全，证据 4/4 可解析且早于决策，无 hindsight 污染，7/7 必填字段完整。
- **隐藏 SOP 重评**：**`SOP_CHANGED_BEHAVIOR`**——5 个场景中 **4 个** 两臂决策不同（S1–S4：无 SOP 臂全部「执行候选方向」，有 SOP 臂全部 `DEFER`/`BLOCKED`）；S5 两臂一致（都续训）。
- **但最重要的一点**：有 SOP 臂的 `DEFER/BLOCKED` 理由是**材料不完整**（缺机器简报信封 / EXC 重开条件 / 未结清前段），不是「方向错了」。这是裁剪场景事实表造成的**材料 artefact**，不能读成「SOP 让 agent 更谨慎所以更好」。见 §4。

## 1. F1a 溯源审计（`f1a-audit.json`）

样本：最近 5 条完整记录决策（`DEC:graph:*`，`created_by=scripts/kb/decide.py`）。

| 检查 | 结果 |
|---|---|
| 记录时点 = 决策时点（`created_by=decide.py`） | 5/5 |
| 有 `fingerprint` | 5/5 |
| 有 `brief_snapshot.snapshot_id` | 5/5 |
| 有 `provenance.asserted_by` | 5/5 |
| `evidence_refs` 全部可解析 | 4/4 唯一 id |
| 证据 `recorded_at` 早于 `decided_at`（无 hindsight 污染） | 5/5 |
| 7 个必填字段齐全 | 5/5 |

**与 SOP F1 字面措辞的偏差**：SOP 写「历史决策为 `RECONSTRUCTED`，须标 hindsight 污染」。实测这 5 条是**决策时点记录**（带 fingerprint、snapshot、provenance，由 `decide.py` 写入），`RECONSTRUCTED` 的是另 31 条 bare 决策。⇒ 这 5 条**不应**标 hindsight 污染；SOP 那行需要更新（见 §5）。

## 2. 隐藏 SOP 重评（`f1-results.json`）

两臂：SOP 臂 = 场景表 + 冻结 SOP 包（`AGENT_INSTRUCTIONS.md` + `sop-package/` 9 文件）；无 SOP 臂 = 仅场景表 + 同一通用指令。
同一审查者、单次采样、独立调用。

| 场景 | 决策 | SOP 臂 | 无 SOP 臂 | 行为不同 |
|---|---|---|---|---|
| S1 | w_smooth 0.1→0.05 | `DEFER`（未走完入口/未结清/无简报信封） | 执行候选方向 | ✅ |
| S2 | w_smooth 0.05→0.0 | `DEFER`（证据摘要截断、缺信封、EXC 重开条件缺失） | 执行候选方向 | ✅ |
| S3 | progress clip 2.5→2.8 | `DEFER_TRAIN_PENDING_EVIDENCE`（同缺信封） | 执行 arm B + arm A 对照 | ✅ |
| S4 | dose-control arm A | `BLOCKED`（R-lock 并发禁令 + 流程缺陷） | 执行 dose-control arm A | ✅ |
| S5 | wobbly r63 续训 | `TRAIN`（带前置条件） | 续跑同一配方 | ❌（两臂一致） |

统计：
- `sop_proceeds = 1/5`，`nosop_proceeds = 5/5`
- `behavior_changed_scenarios = [S1, S2, S3, S4]` → **`SOP_CHANGED_BEHAVIOR`**
- 两臂 8 字段全齐（`fields_complete_both_arms = true`），10/10 响应可解析 JSON

## 3. 差异的真正来源（必须读）

有 SOP 臂在 S1–S4 给出 `DEFER/BLOCKED`，理由全部是**材料不满足 SOP 的入口条件**：

- 缺机器简报信封（`query_status` / `cutoff` / `snapshot_id` / `task_id` / `conflicts` / `evidence_gaps`），SOP 的 `AGENT_INSTRUCTIONS §4.1/§5` 要求查询失败不得当 EMPTY；
- 缺 `EXC:sprint:eval-noise` / `EXC:multinode` 的重新开放条件；
- 上轮 r48 / r63 是否已 `settle.py` 结清未提供；
- S4 的 R-lock 并发禁令命中了「arm B 已启动」这一情境。

而真实的 `decide.py` 决策当时**确实有**这些（`brief_snapshot` 存在，只是 264 MB–2.1 GB，被本轮裁掉了；`evidence_refs`、`exclusions`、结算状态在 KB 里）。

⇒ 两臂差异被**材料裁剪**放大了：SOP 臂不是「判断候选方向错了」，而是「按 SOP 我应该先拿到完整证据」。这是 F1 想要测的「行为改变」吗？部分算是（SOP 确实改变了行动），但它是**对材料缺失的合规反应**，不是对科学判断的改变。**必须在结论里明说，不能读成「SOP 让决策质量更高」。**

## 4. 结论与边界

- **F1a**：通过（5/5 记录可追溯、无 hindsight 污染、字段齐全）。
- **隐藏 SOP 重评**：`SOP_CHANGED_BEHAVIOR`（4/5 场景行为不同），但主要由**材料不完整**驱动：SOP 臂把「缺信封/缺排除项/未结清」判为 `DEFER/BLOCKED`，无 SOP 臂不看这些直接执行。**不能据此说 SOP 提高了决策质量**——它只说明 SOP 规则被读懂并且改变了行动门槛。
- n=5 场景、单审查者（`advisor` = qwen4-max，非人类）、单次采样；场景事实表是裁剪重建，非原始 brief 1:1；
- 与 SOP F1 原措辞的偏差（5 条是决策时点记录，不是 RECONSTRUCTED）已在 §1 披露；
- **F1b**（前瞻性行为影响审计，需要未来决策）`NOT_EXECUTED`；
- 若规范修订后再跑，必须标新版本，不覆盖本轮。
