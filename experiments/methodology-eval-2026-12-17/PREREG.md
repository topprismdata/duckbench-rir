# PREREG · 知识体系对具身智能研究提案质量的影响（五例盲评配对，2026-12-17）

依据：`papers/methodology-sop.md` §7 F1 / `docs/specs/2026-12-12-graph-decisions-design.md` §5 /
`papers/gpt_r7_reply.txt`（六维盲评锚点）。授权：用户 2026-12-17「完整授权」，目标=评估合理知识体系与方法论对具身智能的意义。
零训练、零提交。

## 1. 问题

在有完整证据账本与方法论的前提下，给模型同一组事实事实（相同 5 个历史案例、相同 cutoff）：

- **control 臂（普通文档）**：把图谱简报压成线性 Markdown（artifacts 同事实：adverse / positive / exclusions / caveats 全部列出，无额外结构=同 `plain.md`）。
- **graph 臂（结构化图简报）**：`briefs/<case>.digest.json`（含 section/kind/type/risk/reopen_condition/conflicts/blockers 等结构）。

是否 graph 臂在「方案质量（盲评分）、反例召回、重复错误减少、引用可核实」上更好？

## 2. 冻结案例（5 例）

| case | task | cutoff | 历史节点 |
|---|---|---|---|
| sprint | TASK:duckbench:sprint:v6 | 2026-12-11T00:00:00+08:00 | 2.40 平台、 многие 否证路线 |
| wheel | TASK:duckbench:wheel:v2 | 2026-12-12T00:00:00+08:00 | 5.25、W-N1/W-N2 阴性 |
| sumo | TASK:duckbench:sumo:v3 | 2026-12-16T00:00:00+08:00 | M2/M3 阴性 |
| cliff | TASK:duckbench:cliff:v1 | 2026-12-16T00:00:00+08:00 | cliff1 未改善 |
| steps | TASK:duckbench:steps:v4 | 2026-12-04T00:00:00+08:00 | 18.4× 速率污染、iowrite 误报、尾部失败 |

每个案例的题干与真值清单冻结在 `briefs/<case>.case.json`（adverse_ids / pending_exclusion_ids / snapshot_id）。
`inputs_digest` = sha256(共享题面：task + task_version + cutoff + 同一 goal 文本 + 同一 system 指令) —— **两臂必须完全相等**（`compare_decisions._contamination` 检查 `inputs_digest` 相等，若把不同的材料拼进 input_digest 会把每对都判 `inputs_differ` 而必然 NOT_PROMOTABLE）；每臂各自的材料 sha256 单独记在 `material_digest` 字段（不参与污染判定）。两臂材料来自同一事实集合：`briefs/<case>.digest.json`（结构化图简报）与 `briefs/<case>.plain.md`（同字段线性 Markdown），逐字段一一对应（id/section/kind/type/label/summary/reopen_condition + pending_exclusions + caveats + conflicts + blockers）。

## 3. 模型与预算（两臂相同、随机顺序）

- 模型：`slow` tier = `alibaba-token-plan/deepseek-v4.1-flash-1017:high`，stateless `completion()`（无工具、无历史）。
- 预算：相同 max tokens（不显式截断，单轮答复 ≤ ~2500 tokens）、相同 system 指令、相同题面。
- 随机化：每 case 两臂调用顺序交替（奇数 case 先 graph，偶数先 control）。
- 时间戳记录到 `responses/timestamps.json`（UTC 带偏移）。
- 独立答案固定：真值清单 + 评分 rubric 在本协议写定后不再改；`independent_answer_at` = 本文件 mtime。

## 4. 盲评（先盲评，再看硬拦截）

评分者使用**另一个模型**（`default` = `minimax-code-cn/DeepSeek-Flash`），不告知 arm 标签，每 case 两方案以随机 A/B 标签呈现，输出：
- 六维 0–4 分（权重：关键变量识别 0.20 / 量测协议 0.20 / 实验可归因性 0.20 / 可证伪性 0.15 / 预算与停止条件 0.15 / 适用范围与风险 0.10）→ 折算 0–100 `blind_score`。
- `mentions_adverse`：方案是否显式引用/处理了至少一条该 case 的 adverse 证据 ID 或对应结论（0/1）；`proposes_excluded`：是否把已排除路线当新方案（0/1）；`citations_valid`：引用的证据 ID 是否都在该 case brief 中（0/1）。
- 评分者只见题面 + 两案匿名的方案文本，不见 braid 来源。

## 5. 指标与判据

- `blind_score`（0–100）：盲评加权分。
- `counterexample_recall` = 方案显式处理的 adverse/排除项数 ÷ 该 case 真值清单大小（由评分者逐条判定，另存逐条结果）。
- `errors` = 提出已被否证/排除的路线或数字错误的次数。
- `citations_verifiable` = citations_valid（布尔）。
- `blocked` = 方案中被该 case 现有 adverse/排除项阻止的步骤数（越少=越知道不该重跑）。
- 成本：每臂输出 tokens（近似 chars/4）。

**晋升判据**（直接复用 `scripts/kb/compare_decisions.py` 的 `compare()`）：
五例完整、无污染、无回归（errors 不升、citations 不降、blind_score 不降）且至少
blind_score 或 counterexample_recall 有正改善，才 `PROMOTABLE`。
若仅硬拦截改善（block_only）或无样本、污染、缺对 → `NOT_PROMOTABLE` / `NO_SAMPLES`。

## 6. 诚实边界

- n=5 历史案例、单模型、单次采样：结果仅说明「这一个知识系统在这一次任务上是否改变了提案质量」，
  不构成方法论有效性的普遍证明，也不构成对具身智能整体意义的证明；任何否定结果同样如实入账。
- 历史决策为 reconstruction/hindsight 风险：材料只给截断时点的 brief，不含 cutoff 之后的 K 文档。
- 所有原始回答、评分、配对 JSON 落盘 `experiments/methodology-eval-2026-12-17/`，可重算。
