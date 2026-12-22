# K118 · brood R1 GPT 收口结算（BROOD-R1-CLOSE-1，2026-12-22）

> SOP v2 §1 收口讨论产物。裁决原文逐字落盘：
> `duck-rl/docs/brood-r1-closeout-gpt-verdict-v1-2026-12-22.raw.txt`（sha256 `93c6519ed3b581fe…`）
> + 整理 md `…verdict-v1-2026-12-22.md`（sha256 `59c3745646efb663…`）；咨询包
> `brood-r1-closeout-gpt-consult-packet-v1-2026-12-22.md`（sha256 `a57fdce5b6d3327c…`，按发送字节冻结，后文更正以本篇 errata 为准）。
> 会话 chatgpt.com/c/6b2a3a86-dc20-83e8-9245-e7fe633690ea（gpt-6-2）；我方 R2 回执已投递同会话。
> 证据级 **CROSS_MODEL_CHALLENGED**（origin=EXTERNAL）；归档冻结 REPORTED_FROZEN；独立审计 **PENDING**——三态分列，不互写。

## 0. 裁决摘要

**CLOSED_WITH_OPEN_HYPOTHESES**：执行线 CLOSED、不 RETAKE；B′ 预注册预算 EXHAUSTED；r19 操作性假设
FALSIFIED_WITHIN_SCOPE；r20 晋级判据 NOT_MET（combination_mechanism INCONCLUSIVE）；A′ 提交治理
APPROVE_WITH_CONDITIONS；性能验收 NOT_PASSED 维持；新训练/新实验/新提交/自动回滚/自动重启全部 NOT_AUTHORIZED。
重启须同时满足：新结构假设、新预注册、新预算、独立于既往选臂的评测设计、用户明确授权。

## 1. 对既有结论的影响（裁决 §3/§4.4 修订，全部采纳）

| 原表述 | 修订后 | 级别 |
|---|---|---|
| 「选臂偏差实证」 | 「观察到与选臂乐观偏差一致的跨带回落（17.19 pp），足以否定以探索带成绩作泛化依据；偏差独立贡献量未识别」 | REVISE |
| 「参数级旋钮已穷尽」 | 「本轮已授权、已预注册的参数搜索预算耗尽」；"参数修改无法再提高"未证明 | REVISE |
| raid「净贡献 ≈ +42 pct」 | 配置内消融差值（raid_value_in_tested_configuration=SUPPORTED；generalized causal effect NOT_ESTABLISHED） | QUALIFY |
| r19 acquire FALSIFIED | 三层：已冻结十臂内 FALSIFIED_WITHIN_SCOPE；acquire 类调整泛化效应 INCONCLUSIVE；acquire 非瓶颈 NOT_ESTABLISHED | REVISE |
| r20 笼统 FALSIFIED | promotion_criterion=NOT_MET + tested_combination_success=FALSIFIED_WITHIN_SCOPE + combination_mechanism=INCONCLUSIVE | REVISE |
| 本地 55.47% vs 线上背离 | 跨环境观测差异（round 口径 55.47% vs 真人 27.78% ≈ 27.69 pp），不得解释为已识别策略退化量 | QUALIFY |

## 2. 事实勘误（裁决 C1-01..03，均系我方包文起草错误；包字节不改，以本节为准）

- **C1-01**：包 §0「门表如实全 FAIL」→ 正确为 **G1 PASS / G2 FAIL / G3 FAIL / G4 FAIL**。
- **C1-02**：包 §3「1444 < 1407」系数学错误 → **1444 > 1407（+37）**；但 v4 稳定竞技能力优于 v3 无证据
  （provisional、7 场、真人对手仅 3 个且各 2 次；真人轮胜率 10/36=27.78%）。
- **C1-03 / CLOSE-05 已核源**：v13 G4「24–39」为 record 口径显示 quirk（both-lose 平局不计入 W–L 显示，
  与 ACCEPTANCE.md 头注 medium 列 12–3 vs 12–4 同款）。完整三元组：**探索带 24-39-1（=64，38%=24/64）、
  校验带 25-38-1**；r20 b3 已完整（41-23=64）。证据源 brood-r1/ACCEPTANCE.md 门表（x15 行 41-21-2 同口径）。

## 3. 治理整改（GOV-01..05 全部登记）

- **GOV-01/02**（授权-候选 SHA 绑定、submit 调用次数=1 的调用级证据）：**INDEPENDENT_AUDIT_PENDING** 核验项；
  不得凭部署成功补认。
- **GOV-03**：`previous_entry_archived=true / previous_entry_restore_guaranteed=false / rollback_capability=NOT_ESTABLISHED`。
- **GOV-04**：`v13 original_byte_identity=LOST / canonical_identity=AVAILABLE (eefcc694b228) /
  observed_gate_equivalence=REPORTED / full_behavioral_equivalence=NOT_ESTABLISHED`。
- **GOV-05**：K108–K113 **六个**节点注册债——本轮 T4 补注册（K117「五个」计数勘误见 K119 §3）。

## 4. 部署侧观察项（裁决 §5.4，原样登记）

`OBS-R1-LADDER-01`：PASSIVE_OBSERVATION；entry u8872m104rom；snapshot 1444 / 1–5–1 / 真人 6 场 0–5–1、
真人对手 3 个、真人轮 10/36；window match3→7 rating Δ−68（描述性 −17/场；分段 −23/−37/−4）。
`stable_rating_established=false`、`persistent_decline_established=false`、`linear_extrapolation_authorized=false`、
`automatic_restart=false`、`automatic_submission=false`。未来仅在第 10/20/30 场做只读快照，不建自动监控。
「对方先食 crumb」模板 loss 记 `crumb_first_loss_summary_recurrence=5/5`、`diagnostic_specificity=UNKNOWN`、
`causal_attribution=NOT_ESTABLISHED`。

## 5. 结构级假设台账（执行 DEFERRED，全部 OPEN，不随执行线销毁）

HYP:B2 对手偷取（M2 NOT_EVALUABLE）/ 摔倒结构治理 / 底盘 A/B 深改 / acquire 结构性机制 /
raid 跨分布稳定收益（OPEN）/ 参数交互额外收益（INCONCLUSIVE）。任一未决假设不自动构成重启理由。

## 6. 门禁层级与面板角色点名（SOP §7.8-2）

本轮门全部为**替换门（G4 vs 现役程序 duel）+ 速度/稳健外部锚门（G2/G3）**；无机制门（G1=覆盖死门）。
面板角色：house-hard duel（开发/选择）；校验带 40-71（在延迟 sprint 面板已消费、对本批选臂未读——非盲，
K92/K103 在案）；线上 ladder（部署侧，不构成任何本地门）。低层 PASS 不传递：G4 合并 55.47% 含选臂样本，
非无偏泛化估计，独立校验带 46.88% 单列保留。

## 7. 欠账与自检

- validate 基线 20 errors / 63 warnings 先存，本轮零新增；不得写为 validate 全绿。
- 本篇引用裁决原文 ART+sha256 ✓（SOP §6）；过强措辞已按 §1 降级（SOP §7.8-1）✓。

## 追记（2026-12-22，R2 终裁 ACKNOWLEDGED——咨询闭环）

R2 回执逐字落盘：`duck-rl/docs/brood-r1-closeout-gpt-verdict-v1-2026-12-22.r2-reply.raw.txt`。
终裁：**ACKNOWLEDGED — CLOSED_WITH_OPEN_HYPOTHESES**，原裁决维持、无新增阻断、无须第三轮。

- **CLOSE-05 量化闭环**：依据补充原始计数，b3 `41-23-0` 与 x15 `41-21-2` 胜轮数**严格相等**（41=41，
  both-lose 记 0 分），`strictly_better_than_baseline=false`、`rounding_ambiguity=RESOLVED`——非舍入表观持平。
- 数值复核（GPT 侧）：v13 探索 24-39-1=37.5000%、校验 25-38-1=39.0625%、合并 49-77-2=38.2813%；
  **v13 跨带差仅 1.5625 pp，x15 为 17.1875 pp**——进一步支持对 x15 选臂乐观偏差的警惕（描述性，
  因果贡献量仍未识别，不追加实验）。
- CLOSE-04（授权绑定/调用次数）**DEFERRED_TO_INDEPENDENT_AUDIT**，不因咨询闭环消项。
- 咨询环 **CLOSED**（consultation_loop=closed）；允许按本篇口径完成 K118 登记。
