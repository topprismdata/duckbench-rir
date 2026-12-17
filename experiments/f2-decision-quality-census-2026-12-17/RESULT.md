# RESULT · F2 历史运行离线分类普查（2026-12-17）

> 协议：`PREREG.md`（含 §6 追记）。复算：`python3 experiments/f2-decision-quality-census-2026-12-17/f2-census.py`（只读，约 33 s）。
> 机器可读结果：`f2-results.json`。零训练、零提交、未写入 KB。

## 0. 结论（先说边界）

**本案不能判定 F2 是否触发。** 结论记为 `NOT_FALSIFIED_BY_THIS_CENSUS`：

- 四个 SOP 指标中，**两个可导出**（决策推翻率、实验→假设链接率），**一个只能给下界**（重复失败率），**两个不可导出**（无效实验率、Useful Experiment Rate）；
- 即使全部可导出，F2 的证伪仍需「使用框架 vs 不使用框架」的对照臂，而历史运行**全部**在框架内产生，无对照臂；
- 因此本案**不**支持「机制有效」，也**不**支持「机制无效」；它产出的是**可复算的率**与**两个治理盲区**。

## 1. 总体（跨 `kb/data/` 全部平面）

| 总体 | n | 备注 |
|---|---|---|
| Decision | **54** | graph 22 / hand 31 / 非 knowledge 平面 1（`domain.jsonl`） |
| Experiment | **37** | `experiments.jsonl` 29 + `knowledge.jsonl` 8 |
| TrainingRun | **26** | `evaluations.jsonl` 21 + `knowledge.jsonl` 5 |
| EvaluationRun | 48 | `evaluations.jsonl` |
| CompetitionAttempt | 34 | `knowledge.jsonl` |
| Hypothesis / Counterexample | 32 / 18 | |
| 关系 | 836 | 跨平面核对悬空端点 **0** |
| 成本台账 | 360 | `duck-rl/budget-ledger.jsonl` |

> 首版只在 `knowledge.jsonl` 上建总体（Decision 53 / Experiment 29 / TrainingRun 21），是错的；
> 修正见 `PREREG.md` §6。该修正同时作废了「`YIELDS_KNOWLEDGE` 目标不存在」的推论。

## 2. M-1 决策推翻率（可导出）

`R_overturn = 7 / 54 = 0.1296`

| 层 | n | 推翻率 | 结算率（SETTLES 入边） | 入边关系普查 |
|---|---|---|---|---|
| graph（机器注册） | 22 | **0 / 22 = 0.0** | 11 / 22 = 0.50 | 仅 `SETTLES`×11 |
| hand（人工书写） | 31 | 7 / 31 = 0.2258 | 0 / 31 | `SUPPORTS`×20、`REVISES`×5、`SUPERSEDES`×2、`REFUTES`×1 |
| 非 knowledge 平面 | 1 | 0 / 1 | 0 / 1 | `YIELDS_KNOWLEDGE`×1 |

被推翻的 7 个决策（全部在 hand 层）：
`DEC:e09:h-r2-p1-minimal`、`DEC:lever-map:audit-first-run`、`DEC:lever-map:consult-r1`、
`DEC:sprint:r6-v6-freeze`、`DEC:wheel:r37:e0-rebuild-completed`、
`DEC:wheel:r37:e0-rebuild-required`（`REFUTES`+`SUPERSEDES`）、`DEC:wheel:r37:gpt-round-debt`（`SUPERSEDES`）。

辅助率：结算 11/54 = 0.2037；`YIELDS_KNOWLEDGE` 入边 1/54 = 0.0185（`DEC:KB-V30-2026-12-02`）。

**读法（重要）**：graph 层推翻率恒为 0 **不是**「机器决策质量更高」，而是**结构性的**——
机器注册决策只有 `SETTLES` 入边，从未被 `REVISES`/`SUPERSEDES`/`REFUTES` 回头修订。
换言之，**推翻/勘误机制目前只作用于人工层**；机器层一旦写错，现有关系层没有回头修订的通道。
这是一个治理盲区，不是质量证据。

## 3. 时代切分（仅敏感性，非主判据）

| 边界 | pre n（graph 占比） | pre 推翻率 | post n（graph 占比） | post 推翻率 |
|---|---|---|---|---|
| A `2026-12-11` | 16（0%） | 3/16 = 0.1875 | 38（57.9%） | 4/38 = 0.1053 |
| B `2026-12-13` | 30（0%） | 6/30 = 0.20 | 24（91.7%） | 1/24 = 0.0417 |

post 期推翻率下降**不能**读作「流程加厚降低了决策错误」：post 期的决策总体被 graph 层占据
（0% → 57.9% / 91.7%），而 graph 层按定义推翻率为 0。分层构成与时代**完全混淆**。
时代归属本身也由事后阅读确定（hindsight 污染，同 F1）。

## 4. M-2 实验→可证伪假设链接率（代理，非目标量）

`R_linked = 12 / 37 = 0.3243`；未挂假设的实验 **25** 个：

`EXP:cliff:selfplay-chain`、`EXP:gpu-rush:baseline-probe`、`EXP:raft:hard`、`EXP:sprint:dg14-blackbox-es`、
`EXP:sprint:hinge-x-duration-2x2`、`EXP:sprint:sn1`、`EXP:sprint:sn2a`、`EXP:sprint:sprintf20`、
`EXP:sprint:sprintf50`、`EXP:sprint:sprintf80`、`EXP:steps:s2b`、`EXP:steps:v8-early-paired`、
`EXP:steps:v8-late-paired`、`EXP:sumo:ba120`、`EXP:sumo:camper-gate-sweep`、`EXP:sumo:fc1`、
`EXP:sumo:m2`、`EXP:sumo:m3`、`EXP:turntable:turn20`、`EXP:turntable:turnscore`、
`EXP:wheel:r37-chain`、`EXP:wheel:r37c-followup`、`EXP:wheel:wn1`、`EXP:wheel:wn2`、
`EXP:wobbly:selfplay-chain-2026-12-16`

**不**把补集 `25/37 = 0.6757` 报成无效实验率：未挂假设的实验未必无效（建立基线、计量成本、
装配扫描等目的本就不是检验假设）。它只是「无法判定有用性」的上界代理。

## 5. M-3 重复失败率（下界）

| 签名 | 率 | 实例 |
|---|---|---|
| TrainingRun `termination_reason=sigterm` | 2 / 26 = 0.0769 | `RUN:wheel:r37-e0-original`、`RUN:wheel:r37-e0-rebuild` |
| CompetitionAttempt `duplicate_attempt` | 1 / 34 = 0.0294 | `ATT:saucer:r37_saucer_a6` |

机器层只有这两类失败签名，故为**下界**：真正的「重复已知失败」还包括被自然终止但结论无效的运行，
而这类运行在机器层没有标签（见 §6）。`RUN:wheel:r37-e0-*` 两例是**同一目标的连续两次截断**，
按 PREREG §3 的排除规则需比对 `effective_parameters` 是否变化；指纹已写入 `f2-results.json`，
本案**不**自动判定其属于「必要复现」还是「重复失败」。

## 6. M-4 无效实验率 / Useful Experiment Rate：`NOT_DERIVABLE`

KB 机器层**没有** per-run「该运行是否回答了其预注册研究问题」的标签：

- 37 个 Experiment 中仅 **1** 个（`EXP:A2`）带 `result`，且为自由文本；
- 48 个 EvaluationRun 的 `execution_status` 全为 `ok`(33) / `COMPLETED`(14) / `completed`(1)——只表示**跑完了**，不表示**问对了**；
- 成本台账 360 条只有 `seconds`，无结局字段。

缺失字段（冻结命名，供后续补齐）：

- `Experiment.data.question_resolved ∈ {YES, NO, UNINFORMATIVE}`
- `Experiment.data.informed_later_decision ∈ {YES, NO}`

**禁止**用叙述材料（K 文档正文、GPT 判决原文）人工归类来替代：归类者与被评价对象同源（本仓 agent），
那会产生不可复算、不可审计的率，属自证。

## 7. 成本台账（无结局标签，仅成本）

| kind | n | 秒 | 小时 |
|---|---|---|---|
| train | 290 | 300,331.0 | 83.43 |
| eval | 62 | 1,253.7 | 0.35 |
| probe | 6 | 24.3 | 0.01 |
| bank | 2 | 11.3 | 0.00 |

训练耗时占绝对主导（83.43 h vs 评测 0.35 h）。F5（开销超过收益）需要把框架自身的代理推理/人工/验证时间计入，
本案台账**不含**这部分，故不能用于 F5。

## 8. 本案产出的两个治理盲区（非 F2 判定，是附带发现）

1. **机器注册决策层无回头修订通道**：graph 层 22 个决策只有 `SETTLES` 入边，推翻率恒 0 是结构性的（§2）。
2. **多数实验未挂可证伪假设**：25/37（§4），导致「有用/无效」在机器层不可判定（§6）。

## 9. 复算与核对

```
python3 experiments/f2-decision-quality-census-2026-12-17/f2-census.py   # ~33 s，只读
```

输出 `f2-results.json`，含每个率的分子/分母、被推翻决策 id、未挂假设实验 id、
截断运行指纹、成本分层、以及 `verdict = NOT_FALSIFIED_BY_THIS_CENSUS`。