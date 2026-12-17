# K81 · 知识体系有效性五例盲评配对（F1/§5 首次真实执行）：NOT_PROMOTABLE，证据不足（2026-12-17）

> 授权：所有者 2026-12-17 完整授权，目标=评估合理知识体系与方法论对具身智能的意义。
> 零训练、零提交。证据等级：**MEASURED**（五个配对提案 + 匿名盲评，原始产物在 `experiments/methodology-eval-2026-12-17/`）。
> 遵循 `papers/methodology-sop.md` §7 F1 与 `docs/specs/2026-12-12-graph-decisions-design.md` §5；R10 主张分离要求受控对照 + 盲评才可标 SUPPORTED。

## 1. 设计与执行

- 5 个历史案例（sprint / wheel / sumo / cliff / steps），各自按 cutoff 时点用 `scripts/kb/query.py brief` 重建图谱简报（snapshot 一致）。
- 两臂同一事实集合、同一题面与 system：control=`briefs/<case>.plain.md`（线性 Markdown，同字段），graph=`briefs/<case>.digest.json`（结构化简报）。
  `inputs_digest` = 共享题面 sha256（两臂相等）；各臂 `material_digest` 单列。
- 生成模型：`slow` = `alibaba-token-plan/deepseek-v4.1-flash-1017:high`（同模型同预算，单次采样）；盲评模型：`default` = `minimax-code-cn/DeepSeek-Flash`（匿名 A/B，交替分配）。
- 六维 0–4（权重 20/20/20/15/15/10）→ 0–100 `blind_score`；盲评同时给 handled_ids、proposes_excluded、errors、citations_valid。
- 冻结：`experiments/methodology-eval-2026-12-17/PREREG.md`（sha 见 ART 记录）；配对 `pairs.json`；对照器 `scripts/kb/compare_decisions.py pairs.json`。

## 2. 结果：NOT_PROMOTABLE（证据不足）

| case | control 盲评 | graph 盲评 | Δ盲评 | control 召回 | graph 召回 | Δerr(C−G) | cit C/G |
|---|---|---|---|---|---|---|---|
| cliff | 100.0 | 96.2 | −3.8 | 1.000 | 0.833 | 0→1 | T/T |
| sprint | 92.5 | 97.5 | +5.0 | 0.765 | 0.647 | 0→1 | T/T |
| steps | 87.5 | 90.0 | +2.5 | 1.000 | 1.000 | 0→0 | T/T |
| sumo | 95.0 | 91.3 | −3.7 | 1.000 | 1.000 | 0→1 | T/T |
| wheel | 97.5 | 100.0 | +2.5 | 0.800 | 1.000 | 1→0 | F/T |

- 均值 Δ盲评 **+0.5**（中位 +2.5；graph 3 胜 2 负）；均值 Δ召回 **−0.017**；`compare_decisions.py` → `NOT_PROMOTABLE`，reasons `quality_gain_with_regression`, `pair_regression`。
- 客观引用召回（字面 ID 命中真值清单）：control 44/51、graph 44/51（`responses/objective-citation-recall.json`）。

## 3. 结论与边界

- 本轮**未观测到结构化图谱简报相对同事实普通文档的提案质量增量**；对「合理知识体系/方法论提高具身智能优化效果」这一主张，证据 **NOT_ESTABLISHED**（既不宣称有效，也不宣称无效）。
- 仅检验「结构呈现增量」，非「有无知识」的增量（control 臂含全部事实）；n=5、单生成模型、单盲评模型、单次采样、盲评分近天花板（94.5/95.0）；历史材料为 cutoff 截断的 reconstruction。
- 这是 F1/§5 五例隔离配对流程首次真实执行（非夹具）；负面/未过门如实入账，不重跑挑选。

## 4. 产物

- 协议：`experiments/methodology-eval-2026-12-17/PREREG.md`
- 材料：`briefs/<case>.json`（brief）、`.digest.json`、`.plain.md`、`.case.json`（goal + 真值 adverse/exclusion id）
- 回答与盲评：`responses/<case>.{control,graph}.md`、`responses/<case>.judge.raw.txt`、`responses/arm-assignment.json`、`responses/judge-parsed.json`、`responses/timestamps-*.json`
- 配对与判定：`pairs.json`、`compare_result.json`、`RESULT.md`
