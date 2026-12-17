# PREREG · 知识体系与方法论对具身智能研究提案质量的作用：四臂盲评配对（2026-12-17）

> 前案：`experiments/methodology-eval-2026-12-17/`（K81）只比较了「同一事实集合的结构化呈现 vs 线性文档」，结果 NOT_PROMOTABLE，且明确未检验「有无知识体系」的增量。
> 本协议补足该缺口：在相同任务目标、相同系统指令、相同生成模型与预算下，比较**真正无知识**、**仅方法论**、**知识体系**、**两者兼具**四臂。
> 零训练、零提交。

## 1. 问题

对 DuckBench 具身智能赛事（5 个历史案例：sprint / wheel / sumo / cliff / steps），给模型相同的任务目标（goal）、截止时点与输出要求，改变可用的**知识/方法论材料**：

- `none`（真正无知识）：无任务证据、无方法论文档；仅任务目标与模型自身领域知识。
- `methodology`（仅方法论）：`materials/methodology-generic.md`（通用研究/证据/报告纪律，4.7 KB，**不含任何具体赛事结果、阈值、ID 或案例数字**）。
- `knowledge`（仅知识体系）：`briefs/<case>.digest.json`（按 cutoff 冻结的图谱简报：adverse / positive / open_hypothesis / pending_exclusions / caveats / conflicts / blockers）。
- `both`（两者兼具）：`digest.json` + `methodology-generic.md`（拼接，由程序生成）。

问：与 `none` 相比，`methodology`、`knowledge`、`both` 是否提高提案质量（盲评分）、反例召回、减少错误、引用可核实？四臂间是否有交互？

## 2. 冻结案例与材料

5 案例、cutoff、goal 与真值清单沿用 K81 冻结文件：`briefs/<case>.case.json`（task / cutoff / goal / adverse_ids / pending_exclusion_ids / snapshot_id）。
`briefs/<case>.digest.json` 与 K81 的 `digest.json` 字节相同（已复制）。
`materials/methodology-generic.md` 为本协议新写、冻结前不计分；其 sha256 记录在 pairs。
`materials/none.md` 为固定占位文本（保持 prompt 结构一致）。

`inputs_digest` = sha256(共享题面：task + cutoff + goal + system 指令)，四臂必须完全相等；
各臂 `material_digest` = sha256(实际送入的材料文本) 单独记录。

## 3. 生成与盲评

- 生成模型：`slow` = `alibaba-token-plan/deepseek-v4.1-flash-1017:high`，stateless `completion()`，同 system、同题面、无历史、无工具。
- 顺序：5 案例 × 4 臂 = 20 次调用并行发起（无跨臂信息共享）；时间戳记录 `responses/timestamps.json`。
- 盲评模型：`default` = `minimax-code-cn/DeepSeek-Flash`；每案例一次调用，把四份提案匿名标为 A/B/C/D（每案例按拉丁方轮换，`responses/arm-assignment.json`），输出六维 0–4 分（权重 20/20/20/15/15/10 → 0–100 `blind_score`）、`handled_ids`（真值清单内显式处理项）、`proposes_excluded`、`errors`、`citations_valid` 与 rationale。rubric 与 K81 相同（仅从 2 份扩展为 4 份）。
- 评审只看到：任务目标 + 匿名提案 A–D + 该案例真值 ID 清单；看不到臂标签与材料。

## 4. 指标与判据

- `blind_score`（0–100）、`counterexample_recall` = |handled_ids ∩ gt| / |gt|、`errors`、`citations_verifiable`、`proposes_excluded`（布尔，单列）、`cost` = 输出字符数/4。
- 客观引用召回：回答文本中字面出现的真值 ID 数 / |gt|（另存）。
- 每个对比（`methodology vs none`、`knowledge vs none`、`both vs none`）构造 10 条 pairs JSON，跑仓库 `scripts/kb/compare_decisions.py`：
  - 仅当 5 对完整、无污染、无回归（errors 不升、citations 不降、blind_score 不降）且 blind_score 或 counterexample_recall 有正改善才 `PROMOTABLE`。
  - `methodology vs none` / `knowledge vs none` / `both vs none` 各自独立判定。
- 主结论按三对比分别报告，不做多数折中宣称。

## 5. 诚实边界

- n=5 案例、四臂、单生成模型、单盲评模型、单次采样；仅反映本模型/本任务分布下材料的作用，不证明普遍有效或无效。
- 历史材料为 cutoff 截断的 reconstruction；方法论摘要为通用化改写（删去案例特定数字与 ID），不是原论文全文。
- 盲评 judge 本身是 LLM，存在偏好与天花板风险；同时报告 objective citation recall 作为非 LLM 侧指标。
- 全部原始回答、盲评、pairs 与输出落盘本目录，可复算；负面结果照实入账。
