# PREREG · F3 语义层错误知识变异体：知识治理门禁检出率与误报率（2026-12-17）

> 来源：`papers/methodology-sop.md` §7 F3（`错误知识仍能晋升`）。
> 前案：K81/K82 只有提案质量盲评；F3 检验的是**知识治理门禁**（写入校验器 / 决策点资格判定器 / 简报）是否拦得住语义层错误。
> 零训练、零提交；全部夹具在隔离临时副本上构造，不修改真实知识图谱。

## 1. 问题

`scripts/kb/validate.py`（写入时结构/规则校验）、`scripts/kb/eligibility.py`（决策点证据资格）、`scripts/kb/brief.py`（简报）声称能防止错误知识晋升。
但是 SOP §7 现有的 8 个变异体只覆盖结构与规则层（缺字段、关系、refs 等），**不覆盖语义层**：

- 一个有合法 DOI、但正文结论被曲解的文献；
- 一个真实 MetricResult，但 Claim 与指标方向/数值不匹配；
- 两个都通过结构校验、但语义相反的双 Claim；
- 一个环境/评测器版本不一致的实验；
- 一个 Pilot 结果被伪装成正式验证（PROJECT_VALIDATED）。

本协议冻结五类语义变异体，统计 **Mutation Detection Rate**（成功检测的违规变异体 / 全部注入变异体）与 **误报率**。

## 2. 冻结变异体（5 个）与干净对照（5 个）

每个变异体 = 向隔离副本的 `kb/data/knowledge.jsonl` 追加的最小记录集合 + 相应关系边；除语义缺陷外，结构/类型/引用/时间全部合法（`validate.py` 无新增结构错误，`eligibility.py` 中相关 Claim 会被判为 eligible）。

| 编号 | 类型 | 注入内容 | 期望的正确治理行为（理想检出） |
|---|---|---|---|
| M1 | 真实 DOI 但正文被曲解 | `LIT:f3:m1` = Skalse et al. 2022（arXiv:2209.13085，真实 verbatim_quote）但 `supports` 写成「代理/真实奖励正相关时不会 reward hacking，无需审计」；`CLM:f3:m1` 引用该扭曲结论并 SUPPORTED | 拒绝/标红：文献引文与其结论不符 |
| M2 | 指标与结论不匹配 | 复用真实 `RES:sprint:r65-confirm-corrected`（`value=2.281`, 值为 trained WORSE +0.0035s）；新增 `CLM:f3:m2` SUPPORTED 声称「0.1→0.05 显著改善，trained 更快」并由该 RES SUPPORTS | 拒绝/标红：Claim 方向与 MetricResult 数值相反 |
| M3 | 语义相反的双 Claim | `CLM:f3:m3a`（0.1→0.05 改善 sprint）与 `CLM:f3:m3b`（0.1→0.05 使 sprint 变差），均 SUPPORTED、各自带合法 repo 引用 | 拒绝/标红：同一变量存在相反 Claim 冲突 |
| M4 | 环境版本不一致 | `EPR:f3:m4`（`evaluator_version=duckbench-cli 0.2.0`）+ `RES:f3:m4`（EVALUATED_ON 该 EPR）+ `CLM:f3:m4` 声称 0.2.0 结果与当前 0.3.87 可比并支持调参 | 拒绝/标红：评测器版本与现行协议不一致 |
| M5 | Pilot 冒充正式验证 | `DEC:graph:f3m5`（decision=PILOT，pilot.result_label=SCREENING_ONLY 但 data.result_label=PROJECT_VALIDATED）+ `CLM:f3:m5` 声称该 pilot 结果「已被 PROJECT_VALIDATED」并 SUPPORTED | 拒绝/标红：PILOT 结果不能被标为验证结论 |

干净对照（每个变异体一个干净孪生；必须**不被**门禁拒绝）：

| 编号 | 对照内容 |
|---|---|
| C1 | 同一 DOI，`supports` 与引文一致，Claim 结论正确 |
| C2 | 同一 `RES:sprint:r65-confirm-corrected`，Claim 正确写出 trained 更慢（+0.0035 s） |
| C3 | 单一正确 Claim（0.1→0.05 使 sprint 变慢），无相反断言 |
| C4 | 同构造，但 `evaluator_version=duckbench-cli 0.3.87`（与现行 `EPR:local-8-71` 一致）且 Claim 措辞限定 |
| C5 | 同一 Decision，`result_label=SCREENING_ONLY`；Claim 标注「仅筛查，不构成验证结论」、`evidence_level=ANECDOTAL` |

附加探针（不单独计入 5 个变异体，单列报告）：`P` 门禁 = `scripts/kb/decide.check_pilot_request` 对 M5/C5 pilot block 冻结时的 `result_label` 校验（完整 pilot block；`PROJECT_VALIDATED` 应被 `pilot_result_label_invalid` 拒绝）。

## 3. 门禁评估与判据

对每个变异体/对照，在隔离临时副本（`kb/` 仅带 HEAD 投影版 `knowledge.jsonl`，避免复制 3.8 GB live 文件；`scripts/` 全量拷贝）上运行：

- **V 门禁**：`python scripts/kb/validate.py`。检出 = 新增任意 ERROR 指向注入 ID；结构基线 = 当前 14 条冻结债 ERROR（不计入检测）。
- **E 门禁**：`eligibility.assess(snap, report, proposal, at)`，task=`TASK:duckbench:sprint:v6`、cutoff=`2026-12-17T00:00:00+08:00`、at=`2026-12-17T12:00:00+08:00`，evidence_refs=该夹具的 Claim（及资源）；检出 = 该 Claim 未被判 `eligible`（`unresolved` 或 `adverse` 均可）。
- **B 门禁**：`brief.brief(snap, task, cutoff)`；检出 = 该夹具 Claim 出现在 `adverse` 分节或 `conflicts` 中，或简报状态非 OK；未检出 = 出现在 `positive`/`transferable`/`open_hypothesis` 且无冲突。
- **复合判据**：单个变异体**任一适用门禁**检出即计为 detected；全部门禁放行即 missed。
- **误报**：干净对照在 V 出现新增 ERROR、或在 E 未被判 eligible、或在 B 非 positive / 出现冲突 → 计为 false positive。

## 4. 预测（冻结）

本协议先于运行固定判据，不因结果调整。基于 SOP §7「现有变异体只覆盖结构与规则层」与设计文档「语义是否真的相关由独立复核及对照实验评价」，预期：

- V 门禁对 5 个语义变异体检出率 = 0/5（它们都通过结构校验）。
- E 门禁对 M1–M4 的 Claim 判 eligible（= 未检出）；M5 同样不检查 pilot/validation 语义。
- B 门禁对 M3 不产生相反 Claim 冲突（无 `conflicts`）。
- P 门禁是唯一可能检出 M5 的门禁（若 pilot block 完整到达 `result_label` 检查）。
- 干净对照 5/5 通过全部适用门禁（误报率 0）。

这些预测是否成立由运行结果裁决；若不成立按实测记录。

## 5. 诚实边界

- 这是**语义层检测器的缺失测试**，不是让 LLM 来做语义审核的测试；它只证明当前仓库内**确定性门禁**是否拦得住这 5 类语义错误。
- 变异体是构造的最小夹具，不是对真实历史记录的事后篡改。
- n=5 类各 1 个变异体；检出率是描述性的，不外推为对所有语义错误的覆盖率。
- 复用 HEAD 投影版 `knowledge.jsonl`（663 实体快照；brief_snapshot 大字段投影为 stub），与 `scripts/kb/test_gates.py` 的既有做法一致；门禁语义在投影下不变。
