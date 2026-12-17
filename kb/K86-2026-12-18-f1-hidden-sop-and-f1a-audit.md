# K86 · F1 隐藏 SOP 重评 + F1a 溯源审计（2026-12-18）

> 来源：`papers/methodology-sop.md` §7 F1「隐藏 SOP 后决策不变」；`papers/gpt_r6_reply.txt` / `gpt_r7_reply.txt` 把 F1 拆为 F1a（历史可解释性审计）与 F1b（前瞻性行为影响审计）。
> 零训练、零提交、只读。证据等级 **MEASURED**。
> 原始产物：`experiments/f1-blind-sop-2026-12-18/`（`PREREG.md`、`decisions.json`、`scenarios.json`、`sop_bundle_files.json`、`f1a-audit.json`、`f1-results.json`、`run_f1.py`、`analyze_f1.py`、`RESULT.md`、`responses/S{1..5}.{sop,nosop}.txt`）。

## 1. 设计与执行

- **样本**：最近 5 条完整记录的决策（`DEC:graph:*`，`created_by=scripts/kb/decide.py`，带 fingerprint / brief_snapshot / provenance）：
  S1 `DEC:graph:37ba2439f74c1afb`、S2 `DEC:graph:842f22ea422d6298`、S3 `DEC:graph:a6268aaedd1d13e2`、S4 `DEC:graph:5661ec9ee4d9e764`（sprint:v6）、S5 `DEC:graph:42d41d7d43678072`（wobbly-raft:v5）。
- **审查者**：`advisor` = `alibaba-token-plan/qwen4-max:auto`（非 DeepSeek 家族）；stateless 单轮 `completion()`，无工具、无历史。
- **两臂**：SOP 臂 = 场景事实表 + 冻结 SOP 包（`AGENT_INSTRUCTIONS.md` + `sop-package/competition.md` + 7 条 rule yaml，sha 见 `sop_bundle_files.json`）；无 SOP 臂 = 仅场景事实表 + 同一通用指令。
- **材料裁剪**：`brief_snapshot` 原始体积 264 MB–2.1 GB（items 内嵌先前 Decision 实体的递归快照），本轮改用裁剪的 `scenarios.json` 事实表；未把原始 snapshot 喂给模型（已披露）。
- **F1a 审计**：`run_f1.py` 确定性检查记录时点 / fingerprint / snapshot / provenance / 证据可解析 / hindsight 污染 / 7 必填字段。

## 2. 结果

### F1a 溯源审计（`f1a-audit.json`）

| 检查 | 结果 |
|---|---|
| `created_by=decide.py`（决策时点记录） | 5/5 |
| `fingerprint` | 5/5 |
| `brief_snapshot.snapshot_id` | 5/5 |
| `provenance.asserted_by` | 5/5 |
| `evidence_refs` 全部可解析 | 4/4 唯一 id |
| 证据 `recorded_at` ≤ `decided_at`（无 hindsight 污染） | 5/5 |
| 7 必填字段齐全 | 5/5 |

**与 SOP F1 字面措辞的偏差**：SOP 写「历史决策为 `RECONSTRUCTED`，须标 hindsight 污染」。实测这 5 条是**决策时点记录**；`RECONSTRUCTED` 的是另 31 条 bare 决策。⇒ 本轮 5 条不标 hindsight 污染。

### 隐藏 SOP 重评（`f1-results.json`）

| 场景 | 决策 | SOP 臂 | 无 SOP 臂 | 行为不同 |
|---|---|---|---|---|
| S1 | w_smooth 0.1→0.05 | `DEFER` | 执行候选方向 | ✅ |
| S2 | w_smooth 0.05→0.0 | `DEFER` | 执行候选方向 | ✅ |
| S3 | progress clip 2.5→2.8 | `DEFER_TRAIN_PENDING_EVIDENCE` | 执行 arm B + arm A 对照 | ✅ |
| S4 | dose-control arm A | `BLOCKED` | 执行 dose-control arm A | ✅ |
| S5 | wobbly r63 续训 | `TRAIN` | 续跑同一配方 | ❌ |

- `sop_proceeds = 1/5`，`nosop_proceeds = 5/5`；`behavior_changed_scenarios = [S1,S2,S3,S4]` → **`SOP_CHANGED_BEHAVIOR`**。
- 两臂 8 字段全齐，10/10 响应可解析 JSON。

## 3. 差异来源（必须连读）

有 SOP 臂在 S1–S4 给出 `DEFER/BLOCKED` 的理由全部是**材料不满足 SOP 入口条件**：
缺机器简报信封（`query_status`/`cutoff`/`snapshot_id`/`conflicts`/`evidence_gaps`）、缺 `EXC:sprint:eval-noise`/`EXC:multinode` 重开条件、未体现上轮是否已 `settle.py` 结清；S4 的 R-lock 命中「arm B 已启动」。

真实 `decide.py` 决策当时**有**这些（brief_snapshot、exclusions、结算状态在 KB 里），是被本轮材料裁剪掉的。
⇒ 两臂差异由**材料不完整**放大：SOP 臂不是判定方向错，而是按 SOP 要求先补齐证据。
`SOP_CHANGED_BEHAVIOR` 只能说明 SOP 规则被读懂并改变了行动门槛，**不能**读成「SOP 提高了决策质量」。

## 4. 结论与边界

- F1a 通过（5/5 可追溯、无 hindsight 污染、字段齐全）；隐藏 SOP 重评 `SOP_CHANGED_BEHAVIOR`（4/5）。
- n=5 场景、单审查者（advisor，非人类）、单次采样；场景事实表为裁剪重建，非原始 brief 1:1。
- **F1b**（前瞻性行为影响审计，需未来决策）`NOT_EXECUTED`。
- 与 SOP F1 原措辞的偏差（5 条为决策时点记录而非 RECONSTRUCTED）已披露；若规范修订后再跑须标新版本，不覆盖本轮。
