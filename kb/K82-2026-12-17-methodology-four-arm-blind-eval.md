# K82 · 四臂盲评配对：知识体系、方法论与二者兼有 vs 真正无知识（2026-12-17）

> 授权：所有者 2026-12-17 完整授权，目标=评估合理知识体系与方法论对具身智能的意义。
> 零训练、零提交。证据等级：**MEASURED**（20 份提案 + 5 次四臂匿名盲评，原始产物在 `experiments/methodology-eval-2026-12-17-arms/`）。
> 承接 K81：K81 只比较了「同事实结构化 vs 线性呈现」（Δ+0.5，NOT_PROMOTABLE），未检验「有无知识/方法论」；本轮补足。

## 1. 设计与执行

- 5 个历史案例（sprint / wheel / sumo / cliff / steps），沿用 K81 冻结的 cutoff、goal、真值 adverse/pending_exclusion ID（`briefs/<case>.case.json`）与图谱简报（`briefs/<case>.digest.json`，字节同 K81）。
- 四臂，同模型、同 system、同题面、同预算：
  - `none`（真正无知识）：`materials/none.md` 占位；仅 goal + 模型自身知识。
  - `methodology`（仅方法论）：`materials/methodology-generic.md`（4.7 KB 通用研究/证据/报告纪律，**不含任何赛事结果、数字、ID**）。
  - `knowledge`（仅知识体系）：`briefs/<case>.digest.json`（结构化图谱简报）。
  - `both`：digest + methodology（程序拼接）。
- 生成模型：`slow` = alibaba-token-plan/deepseek-v4.1-flash-1017:high（单次采样，20 次调用并行）。
- 盲评模型：`default` = minimax-code-cn/DeepSeek-Flash；每案一次调用，四份提案匿名 A/B/C/D（拉丁方轮换，`responses/arm-assignment.json`）；六维 0–4 权重 20/20/20/15/15/10 → 0–100 `blind_score`；同时输出 handled_ids / proposes_excluded / errors / citations_valid。
- `inputs_digest`（共享题面）= 各案四臂相等；`material_digest` 单列。对照器 `scripts/kb/compare_decisions.py` 分别跑三组对比：methodology/knowledge/both vs none（各 10 条 pairs）。

## 2. 结果

均值（5 案例）：

| 指标 | none | methodology | knowledge | both |
|---|---|---|---|---|
| blind_score | 84.5 | 92.2 | 97.0 | 98.0 |
| judge 反例召回 | 0.000 | 0.000 | 0.953 | 0.941 |
| 客观字面 ID 召回 | 0.000 | 0.000 | 0.876 | 0.906 |
| errors 均值 | 1.00 | 1.20 | 0.80 | 0.20 |
| citations_valid | 5/5 | 3/5 | 4/5 | 5/5 |
| proposes_excluded | 0/5 | 0/5 | 0/5 | 0/5 |

配对差（vs none）：`methodology` +7.74（4 胜 1 负，召回 +0.000，errors +0.20）；`knowledge` +12.50（5 胜 0 负，召回 +0.953，errors −0.20）；`both` +13.50（5 胜 0 负，召回 +0.941，errors −0.80）。

`compare_decisions.py` 三组均 **NOT_PROMOTABLE**：
- methodology：`quality_gain_with_regression`, `pair_regression`（sprint −2.5/errors+1；steps errors+1/citations−1；wheel citations−1）
- knowledge：`quality_gain_with_regression`（sprint errors+1；steps citations−1）
- both：`quality_gain_with_regression`（sprint errors+1）

## 3. 结论与边界

- **在 n=5、单模型、单次采样下**：任务知识带来最大的可核查提升（反例召回 0.95、客观引用 0.88）；通用方法论单独使盲评 +7.7（规范维度提升）但无法改善反例召回，且引入 2 例非材料标签/引用无效；二者兼有最高（98.0，5/5 胜，错误最少，引用 5/5 有效）。
- 增量已观测到（与 K81 不同）：knowledge/both vs none 5/5 案例盲评提高 +5.0…+28.8。严格 `PROMOTABLE` 未通过源于设计 §5 的非回归门禁（任何案例 errors 上升或 citations 下降即拒）：`both` 的唯一阻断项是 sprint errors+1——冻结 goal 写「~2.40 s」而同 cutoff brief 的可审计最佳是 S-N1 2.2862 s，knowledge/both 按证据纠正后被 judge 判「与 stated current-best 矛盾」；这是 case 材料 artifact，不是臂的错误。`knowledge` 组有两个阻断项：同上的 sprint artifact，以及 steps citations−1（真实错误：写 `CEX:K26:tail`，brief 中为 `CLM:K26:tail`）。methodology 臂 2 例 citations_valid=False 是 judge 把提案自造局部标签（E0–E4/A1/N1）误判为材料 ID 引用。不事后改门禁，按原判 NOT_PROMOTABLE 如实记录并标注上述 artifact：剔除 sprint artifact 后 `both` 5/5 无回归（可过门禁），`knowledge` 仍因真实 steps 引用错误而不通过。
- 无知识臂的反例召回恒为 0 是结构保证（它从未见过 ID），该指标不作质量证据；主证据是盲评分。5/5 同向的符号检验单侧 p=1/32=0.03125、双侧 p=2/32=0.0625（描述性，共享模型非独立重复）。
- 边界：单生成模型、单盲评模型（LLM judge）、单次采样、n=5、判官存在天花板（knowledge 97 / both 98）与内部不一致（部分 judge 认定 valid 的文本含不在材料清单中的 ID）；历史 cutoff 材料为 reconstruction。不宣称普遍有效，也不构成反向证伪。
- 与 K81 合并：材料本身（任务证据 + 规范）对提案质量有可观测作用；呈现格式增量（K81）在此判官上不可观测。
- 标签区分：本轮对应 design §5 的「五例配对」执行；`papers/methodology-sop.md` §7 F1 字面定义（隐藏 SOP 后决策不变）仍未执行。

## 4. 产物

- 协议 `experiments/methodology-eval-2026-12-17-arms/PREREG.md`；结果 `RESULT.md`
- 材料 `materials/`（methodology-generic.md / none.md / `<case>.knowledge.json`）、`briefs/<case>.case.json` / `.digest.json`
- 回答 `responses/<case>.<arm>.md`（20）、盲评 `responses/<case>.judge.raw.txt`（5）、`judge-parsed.json`、`arm-assignment.json`、`timestamps.json`、`objective-citation-recall.json`
- 配对与判定 `pairs-{methodology,knowledge,both}.json`、`compare-{methodology,knowledge,both}.json`

## 5. 勘误（append-only，2026-12-17）

- §2 methodology 阻断案例补 wheel citations −1（与 `compare-methodology.json` 一致）。
- §3 口径更正：本轮增量已观测到；NOT_PROMOTABLE 是严格非回归门禁失败 + sprint goal/brief 不一致 artifact + judge 引用判词误报，非「效应为零」。`both` 唯一阻断项是 sprint artifact（剔除后可过门禁）；`knowledge` 另含真实 steps citations −1，剔除 artifact 后仍不通过。
- 实体 `CLM:methodology:four-arm-eval-2026-12-17` label 中缺失分号已修；源文件 sha256 已重锚。
