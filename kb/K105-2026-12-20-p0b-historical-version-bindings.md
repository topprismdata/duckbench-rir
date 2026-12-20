# K105 · P0b 历史引用漂移的版本证据绑定（SPRINT-P15-CLOSE-1 REQUIRED，2026-12-20）

> 来源：`experiments/seesaw-rl-2026-12-19/K92-version-binding-2026-12-20.json`（sha `4ac5aad0…`）、
> `experiments/seesaw-rl-2026-12-19/RESULTS.pre-p15-append.sha964da850.md`（sha `964da850…`，与登记旧摘要逐字节相同）、
> 脚本 `experiments/seesaw-rl-2026-12-19/p0b_version_binding.py`。
> 依据：SPRINT-P15-CLOSE-1「20 条引用漂移应独立处理，优先恢复历史版本证据绑定，不允许批量替换哈希制造表面一致性」。

## 0. 结论

1. **20 条 K92 历史引用（21 个存储 sha 字段，含 1 个 EvidenceArtifact.data 重复）**：旧摘要
   `964da850…` **不是 git 历史里的 blob**（`4d89bf0` 是该文件首个提交，已是 35385 B 的 post-p15 版本
   `8314bd3b…`）；按内容锚点重建得到 `sha256(RESULTS.md[0:33436]) == 964da850…` 逐字节命中，快照落盘
   `RESULTS.pre-p15-append.sha964da850.md`。旧 sha 绑定到该快照，**不改任何旧实体**。
2. **9 条 K103/K104 追加漂移（11 个存储 sha 字段，含 2 个 data 重复）**：每个旧 sha 均绑定到 git commit 的
   对应 blob（`6ac2a18` K103 `e778f5f7…`、K104 `f15194b0…`、sumo RESULTS `0074b454…`；`6087cd0` sumo RESULTS
   `398aa5b0…`；`8cf65e0` K103 `86fc888a…`、K104 `bcb82f0d…`、sumo RESULTS `3858e36b…`；`94ccf6b` K103
   `f43b47ec…` 当前），本地逐 commit `git show` 复算命中。
3. **未做批量替换**：所有 K92 实体的 `sha256` 字段保持 `964da850…`（`refresh_refs.py --dry` 仍将其报告为
   drifted，属预期）；新实体按当前字节登记；版本绑定映射与计数口径写入 ledger。

## 1. 发生的漂移（独立核实）

| 类 | 文件 | 旧 sha（记录值） | 当前 sha | 次数口径 |
|---|---|---|---|---:|
| A | `experiments/seesaw-rl-2026-12-19/RESULTS.md` | `964da8505350…` | `8314bd3b0f01…` | 20 实体 / 21 字段 |
| B | `kb/K103-2026-12-20-sprint-p15-official-1.md` | `e778f5f7f028…` (6ac2a18) → `86fc888ae4f5…` (8cf65e0) → `f43b47ecba0e…` (current) | `f43b47ec…` | 5 实体 / 6 字段 |
| B | `kb/K104-2026-12-20-sumo-r5-closeout.md` | `f15194b099b0…` (6ac2a18) → `bcb82f0dff3e…` (8cf65e0, current) | `bcb82f0d…` | 1 实体 / 1 字段 + data 1 |
| B | `experiments/sumo-2026-12-20/RESULTS.md` | `0074b454b3b7…` (6ac2a18) → `398aa5b0141a…` (6087cd0) → `3858e36b7c9c…` (8cf65e0, current) | `3858e36b…` | 3 实体 / 3 字段 + data 1 |

- 计数口径：**occurrences** = 存储的 SHA-256 字段数（`source_refs[]` 条目 + `EvidenceArtifact.data.sha256`）；
  **distinct_entities** = 去重实体 id 数。A = 21/20；B = 11/9（5+1+3=9 实体，2 个 data 重复字段）。
- 9 条 B 实体：`ART:K103…`、`ATT:sprint:p15-finish-cont`、`RES:sprint:p15:official`、`LB:sprint:2026-12-20-p15`、
  `OBS:sprint:p15-k92-drift-2026-12-20`（K103）；`ART:K104…`（K104 与其 data）；`OBS:sumo:r5-selection-outcome…`、
  `CLM:sumo:r5-research-not-evaluable…`（sumo RESULTS）。`ART:K104…` 横跨 2 文件（共 2 实体-文件对 + 1 data 对）。

## 2. 重建证明（A 类）

- 当前 `RESULTS.md` 35385 B（sha `8314bd3b…`），插入段起点为 `## KB 登记（2026-12-20）`（byte 33437）；
  其后还追加了 `## sprint p15 门结果与提交（2026-12-20 06:30）`。
- 历史版本 = 当前字节 `[0:33436]`（即锚点前一个换行之前）：`sha256 == 964da8505350c904cac160cd814621b8e07a2b4aeb24f85802a085e16480e0a7` ✓（以脚本逐字节复算，不靠记忆）。
- 该字节已落盘为 `RESULTS.pre-p15-append.sha964da850.md`，sha 复算等于旧记录值。
- git 说明：`git rev-list --all` 中不含 `964da850` 对象；`4d89bf0`（首次提交）与后续提交的 `RESULTS.md` 均为
  `8314bd3b…`。因此「历史版本证据绑定」由重建快照承担，而非 git commit。

## 3. 对 KB 的影响（append-only，不批量重锚）

- 新增 KB 实体（`scripts/kb/register_k105_p0b_bindings_2026_12_20.py`）：
  - `ART:K105-2026-12-20-p0b-version-bindings`（K105 文档）
  - `ART:p0b-results-pre-p15-snapshot-2026-12-20`（重建快照，sha 964da850…）
  - `OBS:sprint:p15-p0b-version-binding-map-2026-12-20`（绑定映射与计数，`REVISES` A 类的 drift/debt 记录）
  - `CLM:sprint:p15-p0b-integrity-debt-closed-2026-12-20`（P0b 完成后旧债状态；不主张「零 drift」——旧 sha 仍留在旧实体中）
- 旧 K92 实体（20 个）字节未动；`refresh_refs --dry` 对 A 类仍报 20 条 drifted（预期，因未替换哈希——绑定在 ledger 与 OBS 中）。
- 新实体引用当前字节：`K103` `f43b47ec…`、`K104` `8e1e890a…`（含 §8 errata 后）、`sumo RESULTS` `6f8f9f4a…`（含 §7 后）。

## 4. 验证

- ledger 自校验：`A_k92_historical_results_drift.reconstruction_proof.matches_recorded == true`；
  `B` 每个 sha 经 `git show <commit>:<path>` 重算相等（脚本拒绝不匹配）。
- 快照 sha == 旧登记值（`sha256sum` 复算）。
- 相关 K92 / K103 / K104 实体列表、旧值完整保留。
