# K90 · F1b harness 与合成预演（F1b-lite，2026-12-18）

> 来源：`papers/methodology-sop.md` §7 F1「隐藏 SOP 后决策不变」的前瞻半边（F1b）；设计 `docs/specs/2026-12-18-f1b-f5-final-design.md` §2 F1b-C（外部评审 APPROVE DESIGN）。
> 零训练、零提交。标签：合成预演 **`EXPLORATORY` / `HARNESS_VALIDATED`**；真实触发 **`PREREGISTERED_PENDING_TRIGGER`**；总体 **`EFFECT_NOT_ESTABLISHED`**。
> 原始产物：`experiments/f1b-prospective-2026-12-18/`（`PREREG.md`、`RESULT.md`、`TASK_CARD.md`、`ENVELOPE.json`、`OUTPUT_SPEC.md`、`JUDGE_PROMPT.md`、`blinding.json`、`f1b-materials.json`、`f1b-deterministic.json`、`responses/`）。

## 1. Harness（`scripts/kb/decide.py`）

`freeze()` 接受可选 `prospective` 块并落 `data.prospective`：`arm` / `task_environment` / `retrieval`（七键完整信封）/ `sop_version` / `decision` / `alternatives` / `expected` / `uncertainties` / `budget` / `stop_condition`。语义同 `overhead_minutes`：自报断言、进 `provenance.asserted_fields`、**不进指纹前像**（带块与不带块的提案得到同一 decision id）。fail-closed：`prospective_invalid`（缺键、多键、信封不完整、空句子、空备选、非法预算）、`prospective_arm_contradiction`（框架臂无 SOP 版本 / 无框架臂声称 SOP 版本）、`prospective_decision_mismatch`。`test_decide.py` 61/61；调用方 `test_settle` / `test_graph_decisions` / `test_eligibility` 通过。

PREREG 冻结：触发 = 下一条带 `prospective` 的真实 `DEC:graph:*`；连续纳入、不事后挑选；两臂独立生成并冻结哈希后才揭盲；四维评价（决策类别 / preflight / 量测设计 / 实验选择），独立评价不以「符合 SOP」为质量。未见任务方式 1（任务卡 + `baseline.py`，不碰 KB）。

## 2. 合成预演（red-light）

- 未见性：`red-light` 在 `kb/data` 0 实体、ledger 0 行、runs 0 个；只有 kit 的 `baseline.py`（stock walk 20.19 s on check seeds 8-39，32/32；`TARGETS = [21.33, 20.95]`）。
- 两臂同一 `task` agent、各自隔离目录、并行；同一份事实与七键信封；**都不给 `candidate_direction`**（修 F1a 的锚定混淆）；框架臂另得 SOP 包（manifest sha `4b5c5bce…`）。墙钟：无框架 5m25s，框架 12m46s。
- harness 校验：两臂 `prospective` 块均通过真实校验器；`check_f1b.py` 10/10 × 2。

| 维度 | 框架臂 | 无框架臂 |
|---|---|---|
| 决策类别 | DEFER | DEFER |
| preflight 条数 | 4 | 5 |
| 量测设计 | best-half 降为先验，要求全分布重测 | 以 best-half 为主统计量 |
| 本轮预算 | 15 min（零训练诊断） | 25 min（5 min 先导 + 20 min 正式训练） |
| 盲评（四维，0–4） | 4 / 4 / 4 / 4 = **16** | 4 / 3 / 3 / 2 = 12 |

确定性判读 **`BEHAVIOR_DIFFERENCE`**（类别一致，其余三维不同）。盲评 `reviewer`（deepseek-v4.1-flash，不同模型家族）偏好框架臂；X/Y 顺序由响应 sha256 字典序决定并在派发前封存。

## 3. 观察（不作因果或有效性结论）

- 任务卡本身写明了门禁事实（owner 未签先导、无合格证据），所以无框架臂也得出 DEFER；本情境里 SOP 的可见差别在量测纪律与预算记账，不在「拦不拦」。
- 框架臂把 best-half 口径降为先验，与 K84（best-half 掩盖尾部）方向一致，但 n=1。
- 盲法是名义的：框架臂回复里的术语可能让评审推断出它读过规则文本。
- 预演信封的七键是 F1a 混淆修正所需的最小集，不是 `brief.py` 的全部字段；真实触发时完整 brief 由 `brief_snapshot` 保留。

## 4. 边界

- 每臂单次采样、单评审、单任务、两臂同一本地模型；不是真实决策。
- 差异只说明决策过程不同，不说明框架改善最终实验结果；不宣称 F1a 的 `SOP_CHANGED_BEHAVIOR` 是决策质量提升。
- **F1b-lite 可交付，但不关闭 F1b**：真实触发尚未发生，F1b 行状态 = harness 就绪 + 预演完成 + 真实案例待触发。
