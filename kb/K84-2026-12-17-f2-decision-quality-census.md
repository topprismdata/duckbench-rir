# K84 · F2 历史运行离线分类普查：四率中两率不可导出，推翻率集中在人工层（2026-12-17）

> 来源：`papers/methodology-sop.md` §7 F2（流程增加但决策质量不变）。
> 零训练、零提交；**只读**知识图谱，未写入任何 KB 记录（本文件与注册脚本除外）。
> 证据等级：**MEASURED**（率）+ **NOT_DERIVABLE**（两率）；原始产物 `experiments/f2-decision-quality-census-2026-12-17/`（`PREREG.md`、`f2-census.py`、`f2-results.json`、`RESULT.md`）。

## 1. 设计与执行

- 先冻结 PREREG（§2 数据源与总体、§3 四个指标的定义/排除规则/结论语义），再跑 `f2-census.py`（只读，约 33 s）。
- 总体跨 `kb/data/` 全部六平面统计（`domain/assets/experiments/evaluations/knowledge/learning`），
  与 `scripts/kb/register_k83_2026_12_17.py:existing_ids()` 同口径。
- **执行中发现并修正一处缺陷**（PREREG §6 追记，append-only）：首版只在 `knowledge.jsonl` 上建总体，
  漏掉 `domain.jsonl` 的 Decision、`knowledge.jsonl` 内的 Experiment/TrainingRun。
  修正后 Decision 54（非 53）、Experiment 37（非 29）、TrainingRun 26（非 21）。
  该修正同时**作废**了「`YIELDS_KNOWLEDGE` 的关系目标不存在」的推论：跨平面核对后 836 条关系悬空端点为 **0**。

## 2. 总体

Decision **54**（graph 22 / hand 31 / 非 knowledge 平面 1）、Experiment **37**、TrainingRun **26**、
EvaluationRun 48、CompetitionAttempt 34、Hypothesis 32、Counterexample 18、关系 836、成本台账 360 条。

## 3. 结果

| 指标 | 值 | 可导出性 |
|---|---|---|
| M-1 决策推翻率 | **7 / 54 = 0.1296** | 可导出 |
| ├ graph 层 | 0 / 22 = **0.0**（结构性） | 可导出 |
| ├ hand 层 | 7 / 31 = 0.2258 | 可导出 |
| └ 结算率 / 知识产出入边 | 11/54 = 0.2037 / 1/54 = 0.0185 | 可导出 |
| M-2 实验→可证伪假设链接率 | **12 / 37 = 0.3243**（未挂 25 个） | 可导出（代理） |
| M-3 重复失败率（下界） | sigterm 2/26 = 0.0769；duplicate attempt 1/34 = 0.0294 | 仅下界 |
| M-4 无效实验率 / Useful Experiment Rate | **NOT_DERIVABLE** | 缺字段 |

- 被推翻的 7 个决策全部在 hand 层（`DEC:e09:h-r2-p1-minimal`、`DEC:lever-map:audit-first-run`、
  `DEC:lever-map:consult-r1`、`DEC:sprint:r6-v6-freeze`、`DEC:wheel:r37:e0-rebuild-completed`、
  `DEC:wheel:r37:e0-rebuild-required`、`DEC:wheel:r37:gpt-round-debt`）。
- 时代切分（A `2026-12-11`：pre 0.1875 vs post 0.1053；B `2026-12-13`：pre 0.20 vs post 0.0417）
  **不可**读作「流程加厚降低错误」：post 期 graph 占比 57.9%/91.7%，而 graph 层按定义推翻率为 0，分层构成与时代完全混淆。
- M-4 缺的字段（冻结命名）：`Experiment.data.question_resolved ∈ {YES,NO,UNINFORMATIVE}`、
  `Experiment.data.informed_later_decision ∈ {YES,NO}`。37 个 Experiment 中仅 `EXP:A2` 带自由文本 `result`；
  48 个 EvaluationRun 的 `execution_status` 全为 ok/COMPLETED，只表示跑完、不表示问对。
  **禁止**用叙述材料人工归类替代（归类者与被评价对象同源，属自证）。

## 4. 结论

`NOT_FALSIFIED_BY_THIS_CENSUS`：本案产出可复算的率与两个治理盲区，但**不能**判定 F2 是否触发——
F2 的证伪需要「不使用框架」的对照臂，而历史运行全部在框架内产生。
据此**不**支持「机制有效」，也**不**支持「机制无效」。

## 5. 附带发现（两个治理盲区）

1. **机器注册决策层无回头修订通道**：graph 层 22 个决策只有 `SETTLES` 入边，从未被
   `REVISES`/`SUPERSEDES`/`REFUTES` 修订；推翻率恒 0 是结构性的，不是质量更高的证据。
2. **多数实验未挂可证伪假设**：25/37，导致「有用/无效」在机器层不可判定。

## 6. 成本台账（不含框架自身开销）

train 290 次 / 83.43 h；eval 62 次 / 0.35 h；probe 6；bank 2。
台账**不含**代理推理、人工与验证时间，故本案**不能**用于 F5（开销超过收益）。

## 7. 复算

```
python3 experiments/f2-decision-quality-census-2026-12-17/f2-census.py   # ~33 s，只读
```