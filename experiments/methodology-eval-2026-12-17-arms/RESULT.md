# RESULT · 四臂盲评配对：知识体系、方法论与二者兼有 vs 真正无知识（2026-12-17）

> 协议：`PREREG.md`（本目录）。零训练、零提交。
> 生成臂：`slow` = alibaba-token-plan/deepseek-v4.1-flash-1017:high（同模型、同 system、同题面、单次采样，20 次并行）；
> 盲评：`default` = minimax-code-cn/DeepSeek-Flash（5 次调用，每案四份提案匿名 A/B/C/D，拉丁方轮换，`responses/arm-assignment.json`）。
> 原始回答 `responses/<case>.<arm>.md`；盲评原文 `responses/<case>.judge.raw.txt`；解析 `responses/judge-parsed.json`；
> 客观引用召回 `responses/objective-citation-recall.json`；三组配对 `pairs-{methodology,knowledge,both}.json` 与 `compare-*.json`。

## 1. 一句话

四臂盲评均值：**none 84.5 < methodology 92.2 < knowledge 97.0 < both 98.0**（五个案例均呈同序或近似同序）。
知识臂带来大幅反例召回（judge 0.953 / 客观字面召回 0.876），方法论臂使盲评均值 **+7.7**（4 胜 1 负）但**不改善反例召回（全为 0）**、略增错误（+0.2）且引入 2 例引用无效；二者兼有 `both` 最高（+13.5，5/5 胜，错误均值 −0.8，引用 5/5 有效）。
仓库 `compare_decisions.py` 对三组对比均返回 **NOT_PROMOTABLE**：方法论组 `quality_gain_with_regression, pair_regression`；知识组与兼有组 `quality_gain_with_regression`（各有一案例 `errors` 上升或 `citations_verifiable` 下降）。
**结论（诚实）：在 n=5、单模型、单次采样下，图谱知识体系显著提高提案可核查性与反例处理（天花板效应，97.0/100）；通用方法论单独提高设计规范分（+7.7）但无任务证据时无法改善反例召回；知识+方法论组合最好（98.0，5/5 胜）。** 因单案例回归与判官天花板，未达仓库 `PROMOTABLE`；不宣称普遍有效性。

## 2. 逐案四臂（盲评 0–100 / 反例召回 / 错误数 / 引用有效）

| case | none | methodology | knowledge | both | gt_n |
|---|---|---|---|---|---|
| sprint | 92.5 / 0.000 / 0 / T | 90.0 / 0.000 / 1 / T | 100.0 / 0.765 / 1 / T | 100.0 / 0.706 / 1 / T | 17 |
| wheel | 71.2 / 0.000 / 1 / T | 92.5 / 0.000 / 1 / **F** | 95.0 / 1.000 / 0 / T | 100.0 / 1.000 / 0 / T | 10 |
| sumo | 85.0 / 0.000 / 2 / T | 90.0 / 0.000 / 1 / T | 90.0 / 1.000 / 1 / T | 95.0 / 1.000 / 0 / T | 7 |
| cliff | 85.0 / 0.000 / 1 / T | 92.5 / 0.000 / 1 / T | 100.0 / 1.000 / 1 / T | 95.0 / 1.000 / 0 / T | 6 |
| steps | 88.8 / 0.000 / 1 / T | 96.2 / 0.000 / 2 / **F** | 100.0 / 1.000 / 1 / **F** | 100.0 / 1.000 / 0 / T | 11 |

均值：

| 指标 | none | methodology | knowledge | both |
|---|---|---|---|---|
| blind_score（0–100） | 84.5 | 92.2 | 97.0 | 98.0 |
| judge 反例召回 | 0.000 | 0.000 | 0.953 | 0.941 |
| 客观字面 ID 召回 | 0.000 | 0.000 | 0.876 | 0.906 |
| errors（均值） | 1.00 | 1.20 | 0.80 | 0.20 |
| citations_valid | 5/5 | 3/5 | 4/5 | 5/5 |
| proposes_excluded | 0/5 | 0/5 | 0/5 | 0/5 |
| 输出字符数（均值） | 2868 | 3652 | 3892 | 4125 |

六维（0–4 均值，none / methodology / knowledge / both）：

| 维度 | none | methodology | knowledge | both |
|---|---|---|---|---|
| key_variables | 3.00 | 3.40 | 3.80 | 3.60 |
| measurement_protocol | 3.20 | 3.80 | 3.80 | 4.00 |
| attributable | 3.80 | 4.00 | 3.80 | 4.00 |
| falsifiable | 3.80 | 4.00 | 4.00 | 4.00 |
| budget_stop | 3.80 | 3.80 | 4.00 | 4.00 |
| scope_risk | 2.40 | 2.80 | 4.00 | 4.00 |

配对差（vs none，均值 / 中位 / 胜–负）：

| 对比 | Δblind | 中位 | 胜–负 | Δ召回 | Δerrors |
|---|---|---|---|---|---|
| methodology − none | +7.74 | +7.4 | 4–1 | 0.000 | +0.20 |
| knowledge − none | +12.50 | +11.2 | 5–0 | +0.953 | −0.20 |
| both − none | +13.50 | +10.0 | 5–0 | +0.941 | −0.80 |

## 3. 对照器判定

- `pairs-methodology.json` → `NOT_PROMOTABLE`，reasons `quality_gain_with_regression`, `pair_regression`（sprint −2.5 且 errors+1；steps errors+1 且 citations −1）。
- `pairs-knowledge.json` → `NOT_PROMOTABLE`，reasons `quality_gain_with_regression`（sprint errors+1；steps citations −1）。
- `pairs-both.json` → `NOT_PROMOTABLE`，reasons `quality_gain_with_regression`（sprint errors+1）。
- 三组均 5 对完整、无污染（`inputs_digest` 各案例四臂相等，`material_digest` 单列）；未晋升的原因是任一案例出现 `errors` 上升或 `citations_verifiable` 下降，按设计 §5 不允许。

## 4. 解读（诚实边界）

- **无知识臂**只拿到 goal，依赖模型自身领域知识；它在结构上仍写出了看似详尽的协议（均值 84.5），但完全无法引用任务证据（反例/排除项召回 0.000，因为不存在这些信息）。这个设计检验的是「是否拥有可追溯的任务知识/规范」，不是模型聪明程度。
- **方法论只给通用规范**（`materials/methodology-generic.md`，4.7 KB，无任何赛事数字或 ID）：盲评 +7.7，主要来自 measurement_protocol / attributable / falsifiable / scope_risk 的规范提升；但它让模型明确写出「材料未提供任务级证据 ID」，因此反例召回为 0；它也不提供任务特定基线，sprint 出现基线矛盾（−2.5）且两案引用无效（模型引用了不在材料中的 E0–E4/A1 等标签）。
- **知识只给图谱简报**：盲评 97.0，反例召回 0.953、客观字面召回 0.876；错误均值 0.8，仍有一例引用无效（steps 引用了不存在的 tail 证据 ID）和一例 false errors（步骤 judge rationale 指出错误）。
- **二者兼有**：盲评 98.0（5/5 胜 none），错误最少（0.2），引用 5/5 有效，客观召回最高（0.906）。存在天花板（4 个 100 或接近 100），判官区分度受限。
- `compare_decisions.py` 的 PROMOTABLE 判据要求**任意一案例**不得有 errors 上升或 citations 下降；本轮 n=5 里每个对比都有一例触发（且 judge 存在 1 例 false error：sprint knowledge/both 的「baseline contradiction」），所以严格门禁下为 NOT_PROMOTABLE，而非「效应为零」。这是判据的保守性与小样本判官噪声的交互，已如实记录。
- **单生成模型、单盲评模型、单次采样、判官为 LLM、n=5、历史 cutoff 材料为 reconstruction**；不证明普遍有效性，也不构成反向证伪。未做多轮采样或第二个独立模型复验。

## 5. 与前案 K81 的区别

K81 比较的是「同事实集合的结构化 JSON vs 线性 Markdown」→ Δ+0.5，NOT_PROMOTABLE；本轮 E2 比较的是「无材料 vs 仅规范 vs 仅知识 vs 二者」→ 三对比均显示正盲评增益，但同样受严格非回归门禁与判官噪声影响为 NOT_PROMOTABLE。两案合并说明：**材料本身（任务证据 + 规范）对提案质量有可观测作用；呈现格式的增量（K81）在本判官上不可观测。**
