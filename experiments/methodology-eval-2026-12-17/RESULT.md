# RESULT · 五例盲评配对评估：结构化知识简报 vs 同事实普通文档（2026-12-17）

> 协议：`PREREG.md`（本目录）。零训练、零提交。模型：生成臂=`slow` = `alibaba-token-plan/deepseek-v4.1-flash-1017:high`；
> 盲评=`default` = `minimax-code-cn/DeepSeek-Flash`（匿名 A/B，交替分配：sprint A=graph / wheel A=control / sumo A=graph / cliff A=control / steps A=graph）。
> 原始回答 `responses/<case>.<arm>.md`；盲评原文 `responses/<case>.judge.raw.txt`；配对 `pairs.json`；对照器输出 `compare_result.json`。

## 1. 一句话

**NOT_PROMOTABLE**（`compare_decisions.py` 退出码 1；reasons: `quality_gain_with_regression`, `pair_regression`）。
graph 臂平均盲评 95.0 vs control 94.5（Δ +0.5，3 胜 2 负，中位 +2.5）；反例召回 −0.017；错误数 +0.4（graph 多 2 例 1 error，control 多 1 例 1 error）。
**证据不支持「结构化知识简报提高了提案质量」**；本轮 n=5、单模型、单次采样，亦不构成反向证伪。

## 2. 逐案（盲评 0–100 与反例召回）

| case | control 盲评 | graph 盲评 | Δ盲评 | control 召回 | graph 召回 | Δ召回 | control err | graph err | cit C/G |
|---|---|---|---|---|---|---|---|---|---|
| cliff | 100.0 | 96.2 | −3.8 | 1.000 | 0.833 | −0.167 | 0 | 1 | T/T |
| sprint | 92.5 | 97.5 | +5.0 | 0.765 | 0.647 | −0.118 | 0 | 1 | T/T |
| steps | 87.5 | 90.0 | +2.5 | 1.000 | 1.000 | 0.000 | 0 | 0 | T/T |
| sumo | 95.0 | 91.3 | −3.7 | 1.000 | 1.000 | 0.000 | 0 | 1 | T/T |
| wheel | 97.5 | 100.0 | +2.5 | 0.800 | 1.000 | +0.200 | 1 | 0 | F/T |

- 均值 Δ盲评 **+0.5**，中位 +2.5，3 胜 2 负；均值 Δ召回 −0.017；均值 Δerrors **+0.4**（graph 在 3 案各 1 错、control 1 案 1 错）。
- 客观引用召回（字面 ID 命中真值清单，`responses/objective-citation-recall.json`）：control 44/51、graph 44/51 —— 与盲评 judge 的 handled_ids 口径一致（44/51）。

## 3. 对照器判定（`compare_decisions.py pairs.json`）

```
status: NOT_PROMOTABLE   promotable: false
reasons: ['quality_gain_with_regression', 'pair_regression']
cliff deltas {'blind_score': -3.8, 'errors': +1, 'counterexample_recall': -0.167, 'citations_verifiable': 0}
sprint deltas {'blind_score': +5.0, 'errors': +1, 'counterexample_recall': -0.118, 'citations_verifiable': 0}
steps deltas {'blind_score': +2.5, 'errors': 0, 'counterexample_recall': 0, 'citations_verifiable': 0}
sumo deltas {'blind_score': -3.7, 'errors': +1, 'counterexample_recall': 0, 'citations_verifiable': 0}
wheel deltas {'blind_score': +2.5, 'errors': -1, 'counterexample_recall': +0.2, 'citations_verifiable': +1}
```

## 4. 解读（诚实边界）

- 两臂材料为**同一事实集合**（同一 brief 的 id/section/kind/type/label/summary/reopen_condition + exclusions + caveats + conflicts + blockers；`PREREG.md` §2），唯一差别是呈现结构（digest JSON vs 线性 markdown）与长度。control 并非「无知识」——它也有全部知识；**本实验只检验「图谱结构化呈现」的增量**，未检验「有无知识体系」的增量。
- 结果：**结构呈现的增量未观测到**（Δ +0.5 / n=5 在噪声内，且有 2 案例 regression、graph 错误略多）。因此对「方法论/知识体系是否提高具身智能优化效果」这一问题，本轮证据**不足（NOT_ESTABLISHED）**；不宣称有效，也不宣称无效。
- 单生成模型、单盲评模型、单次采样、n=5；盲评分接近天花板（94.5/95.0），区分度低；历史材料为 cut-off 截断的 reconstruction。
- 这是方法论论文 §7 F1/§5「五例隔离配对」的**首次真实执行**（未用夹具），结论为负面/未达晋升门槛；如实入账，不重跑挑选。
