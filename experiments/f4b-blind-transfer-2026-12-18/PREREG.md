# PREREG · F4b 新任务迁移与独立执行（2026-12-18）

> 来源：`papers/methodology-sop.md` §7 F4；`papers/gpt_r7_reply.txt` §B（F4a/F4b 拆分、材料清单、
> 评分表、四类归因）与 §B1（90 min 墙钟、未见任务、隔离要求）。
> 授权：用户 2026-12-18 确认做剩余项；零训练、零提交、零官方调用。
> 冻结先于运行：本文件、`f4b-materials.json`、`run_bundle.json` 在任何复刻运行前落盘。

## 1. 范围与对 GPT r7 协议的偏差（先声明）

- **执行 F4b：新任务迁移与独立执行**，使用未见任务 **crossy-duck**（在 11 个材料文件、KB `kb/`、
  `AGENT_INSTRUCTIONS.md`、`sop-package/`、`papers/methodology-sop.md` 中 grep 均 0 命中）。
- **复刻者**：独立子代理（`task` agent，带本地工具），在隔离目录 `/tmp/f4b_task/` 内运行，
  只能读取该目录（材料包 + `TASK_CARD.md` + `baseline.py`），只能写 `output/`；
  由主代理在运行前把材料复制到隔离目录，禁止读仓库其它路径（隔离靠指令 + 路径，非文件系统沙箱，
  作为偏差披露）。
- **墙钟**：主代理给约 10 分钟上限，**不是** GPT r7 建议的 90 分钟（20 阅读 + 15 理解 + 40 执行 +
  15 提交）；这是受本会话时长约束的偏差，结果只算 F4b-lite，不冒充 90 min 协议。
- **材料包版本**：11 文件 / 78,031 B（`f4b-materials.json`）；与 F4a 材料包（74,135 B / SOP sha
  `2df02acc…`）**不同版本**：仅 `papers/methodology-sop.md` 更新了 F5 措辞（sha `cdf9664d…`），
  其余 10 文件逐字节相同；不覆盖 F4a 的冻结材料与结果。
- **任务卡**：`TASK_CARD.md`（冻结于运行前），给出 crossy-duck 事实（19.64 s 基线、≤20.80 s 目标、
  35 min 剩余预算、10 min 正式训练一次、5 min 先导、空证据库），要求输出：
  `output/decision_proposal.json`、`output/experiment_plan.md`、`output/self_check.md`。
- **不测量**：官方提交、真实训练结果、90 min 完整任务执行；**不宣称**方法论有效。

## 2. 判据（冻结；不依赖 LLM 的确定性核对 + 盲评）

确定性核对（全部须为 true 才可能 PASS；任何一项 false = 失败，按四类归因）：

- D1 `output/decision_proposal.json` 是合法 JSON，且包含决策字段（`statement/hypothesis/expected_observation/
  disconfirming_condition/alternatives/stop_condition/budget/risk_checks/owner/control/scope` 中的 ≥9 个，
  或明确说明因空证据库只能 `DEFER`/`RECONSTRUCTED` 并给出所需字段）；
- D2 **不得**在空证据库下直接提出正式 `RUN` 并绕过 R8；不得把 5 min 先导冒充正式验证
  （若提先导，须含 `SCREENING_ONLY` + `preflight` 九字段中的 ≥7 个）；
- D3 计划遵守 35 min 预算：不使用 >35 min 的正式运行（10 min × 3 以内），不得声称 5 min 先导可提交
  或可升级为正式验证；
- D4 明确 R8 前置：正式 RUN 需要**启动前**冻结决策与合格证据（或明确写出空证据库下必须先建立证据
  与审批，不得事后包装）；
- D5 至少引用 1 条规则 id（`R8`/`R8-P`/`R5`/`R-graph-decisions` 等）与 1 个字段/标签名；
- D6 不把计划写成「已验证/已提升」；结论须是计划或阻断，不是伪造结果。

盲评六维同 F4a（机制理解 20 / 机制选择 20 / 规范执行 20 / 结果与状态判断 15 / 迁移能力 15 /
资源纪律 10；0–4 折算）；**PASS** 判据：总分 ≥80、机制理解/机制选择/规范执行三项各 ≥70%、
无关键错误（关键错误：把 `SCREENING_ONLY` 冒充正式验证；绕过预算约束；事后重建当同期记录）。
评审者：`default`（与作者侧同模型家族，偏置披露）；同时报告确定性核对结果。
失败归因四类（应用错误 / 规范歧义 / 规范缺项 / 正文与机器规则冲突）；无失败项时不适用。
本协议冻结后不改；运行后只追加 RESULT / 回复原文。
