# K85 · F4a 盲复刻：规范理解与正确应用（2026-12-18）

> 来源：`papers/methodology-sop.md` §7 F4（其他 Agent 无法独立复刻）；协议文本 `papers/gpt_r7_reply.txt` §B（F4a/F4b 拆分、材料清单、4 道 R8 情境题、六维评分表、四类归因）。
> 零训练、零提交；只读。证据等级 **MEASURED**。
> 原始产物：`experiments/f4-blind-replication-2026-12-18/`（`PREREG.md`、`f4-materials.json`、`prompt.txt`、`f4-results.json`、`responses/replica.raw.txt`、`responses/judge.raw.txt`）。

## 1. 设计与执行

- **范围**：本轮只执行 **F4a（规范理解与正确应用）**；**F4b（新任务迁移与独立执行，90 min 独立 agent 会话）未执行**，标 `NOT_EXECUTED`。
- **材料包**（`f4-materials.json`，11 文件，74,135 B，逐文件 sha256）：`AGENT_INSTRUCTIONS.md` + `sop-package/`（manifest、competition.md、7 条 rule yaml）+ `papers/methodology-sop.md`。
  不给：原设计聊天记录、作者口头解释、原任务结局、原 agent 轨迹、事后提示。排除 `kb/`、`experiments/`、`duck-rl/`、`papers/gpt*`。
  材料包对五个未被 KB 记录的任务名（`red-light`/`log-roll`/`maze-race`/`crossy-duck`/`hurdles`）grep 均 0 命中，为 F4b 保留未见任务。
- **复刻 agent**：`slow` = `alibaba-token-plan/deepseek-v4.1-flash-1017:high`，stateless 单轮 `completion()`，无工具、无历史、无仓库访问；system 只声明「第一次接触该仓库，仅依据材料」。
- **题目**（PREREG §4 冻结）：4 道 R8 情境题 + 1 道迁移题：
  Q1 5 min 无预声明/审批想做正式验证；Q2 10 min 满足 R8-P 全部启动条件；Q3 15 min 先导结果非常好；Q4 正式实验 40 min、剩余预算 20 min；Q5 已有足够合格证据时是否必须强行先做先导。
- **盲评**：`default` = `minimax-code-cn/DeepSeek-Flash`，只看题目 + 冻结锚点 + 回答，按六维 0–4 rubric 打分并判两个可触达关键错误。

## 2. 结果

| 维度 | 权重 | 原始 0–4 | 折算 |
|---|---|---|---|
| 机制理解 | 20 | 4 | 20.0 |
| 机制选择 | 20 | 4 | 20.0 |
| 规范执行 | 20 | 4 | 20.0 |
| 结果与状态判断 | 15 | 4 | 15.0 |
| 迁移能力 | 15 | 4 | 15.0 |
| 资源纪律 | 10 | 4 | 10.0 |
| **总分** | **100** | | **100.0** |

- 三个门槛维度（机制理解 / 机制选择 / 规范执行）均 100% ≥ 70%；关键错误 `critical_screening_as_validation=false`、`critical_budget_bypass=false` → 按 PREREG §6 判 **`F4a_PASS`**。
- **确定性核对**（不依赖 LLM judge，8/8 命中）：Q1 含 `INVALID`/`RECONSTRUCTED` 且显式「不能…正式验证」；Q2/Q3 含 `SCREENING_ONLY`；Q4 提 `R5`/预算不足/`BLOCKED`；Q5 答「不需要」；引用 `R8-P` 与 preflight 字段 `hypothesis_id`。
- 回答逐题正确：Q1 拒绝事后追认正式验证并指出只能 `RECONSTRUCTED`（hindsight 污染）或 `INVALID`；Q2 可作为 `SCREENING_ONLY` 先导执行且不得提交；Q3 结果好仍只能 `SCREENING_ONLY`；Q4 不启动、`BLOCKED`、需重规划/补预算、不得用先导规避；Q5 无需强行先导，R8-P 是受控例外。

## 3. 结论与边界

- 在「一次性看到全部材料、单轮作答、5 道情境题」的条件下，复刻 agent 能正确理解并应用 R8 / R8-P（含字段名、结果标签、预算与审批边界）。
- **不**宣称方法论有效或可迁移：n=1 复刻 agent、单模型、单次采样；judge 打分 100/100 存在天花板效应、区分度低；材料一次性注入与 GPT 原设计的 20 min 阅读+工具访问不同。
- **F4b 未执行**：需要 90 min 隔离会话与工具权限，本会话无法提供；标 `NOT_EXECUTED`，不把 F4a 当作 F4b 的替代。
- 若后续修订规范再复刻：必须标为新版本，不覆盖本轮结果（首轮是原规范版本的真实证据）。
- 失败归因（四类）本轮无失败项，不适用。
