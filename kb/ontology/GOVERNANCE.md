# GOVERNANCE — A/K 平面边界 + KILL list

状态：落地 · 生成 2026-12-04 · 与 `ontology.json` v0.3.0 / `validate.py` 配套
基准：ANF ADR-001（晋升矩阵 + KILL list）、ADR-002（生命周期 vocab）、crystallization-cycle.md（风险感知门）
范围：本仓 Knowledge Base 的治理宪法注脚。只写契约与门禁，**不实现任何运行时**。

---

## 0. 这是什么，不是什么

本仓是**证据库**（research KB），不是 agent 运行时。ANF ADR-001 的第一铁律：

> ANF 是一个**协议**，不是运行时。它规定契约与治理，不拥有存储、检索或执行。

因此本仓的治理只做一件事：**把"什么知识有资格进入 KB、什么能力有资格被晋升"翻译成 `validate.py` 能执行的门禁**。本文件是这份门禁的宪法注脚；`validate.py` 是执行者；`test_gates.py` 是门禁的负控证明。

---

## 1. A / K 平面边界

| 平面 | 含义 | 本仓实体 |
|---|---|---|
| **A-plane（Authority / Policy）** | 权威、规则、"必须/禁止"。决策一旦作出即对所有人生效。 | `Decision`（政策裁决）、外部规范 |
| **K-plane（Knowledge / Capability）** | 习得的能力、观察到的现象、可迁移的证据。它**描述世界**，不**命令行为**。 | `Competency`、`Claim`、`Observation`、`TransferAssessment` |

**边界铁律（ADR-001，本仓 fail-closed 执行）：**

> K-plane 能力**不得**声称拥有 A-plane 权威。Capability → Policy 的跃迁**默认禁止**，除非有显式 A-plane 决策记录（`Decision.authority`）背书。

在数据层，这条铁律体现为 Competency 类型的**禁止字段** `authority_level`：

- Competency 的 `data.authority_level` 出现非空值 → `validate.py` **error**（不是 warning）。
- 语义：一条"如何用 reward 调整 sprint 行为"的能力记录，不能同时是"所有 sprint 实验必须这样做"的规则。

> 本仓当前 `Decision` 记录数 n=0，尚无 A-plane 政策可被越权。此门是**预防性**的：它保证未来一旦引入 A-plane 决策，K-plane 无法静默越权当权威。

---

## 2. KILL list（ADR-001 禁止项，本仓绝不构建）

以下每一项都是**技术上可能成功、但按治理算失败**的入口。`validate.py` 已把其中可机器检查的项做成硬门禁；其余为文档禁令，靠人工评审守。

| # | 禁止项 | 来源（ADR-001） | 本仓执行状态 |
|---|---|---|---|
| K1 | **无自主自演进引擎**：KB 不能"自动进化"、自动改写自己的知识 | ADR-001 建筑法 | 文档禁令；本仓无自演进代码 |
| K2 | **无"自我改进"无晋升证据**：任何能力不得在未积累迁移证据前自称"更成熟" | ADR-001 晋升矩阵 | **G1 已执行**（lifecycle 晋升门） |
| K3 | **Capability → Policy 默认禁止**：K-plane 能力不得声称 A-plane 权威 | ADR-001 A/K 门禁 | **G2 已执行**（`authority_level` 禁止字段） |
| K4 | **无自主 skill 注册表 / 记忆库 / 技能系统替换**：不建 memory DB、skill registry、agent-skills replacement | ANF 建筑法 | 文档禁令；本仓不实现存储/检索/运行时 |
| K5 | **无时间项当成熟度门**："稳定 X 天"不是成熟度证据 | ADR-001 晋升矩阵 | 文档禁令；成熟度只看迁移证据，不看时长 |
| K6 | **无未经监控的陈旧技能传播**：负增益技能不得静默扩散 | ANF 实测教训（SkillsBench 2026：16/84 负增益） | 依赖 `disputed`/`deprecated` 生命周期态 + 人工评审 |

---

## 3. Competency 生命周期（G1，ADR-002 vocab）

7 态，kebab-cased，`candidate` 为入口。成熟度由**迁移证据**决定，不由时间决定。

| lifecycle_status | 含义 | 所需证据（validate.py 门禁） |
|---|---|---|
| `candidate` | 入口；尚未被观察 | 无 |
| `observed` | 已在原生上下文使用，但未行为验证 | 无 |
| `validated-local` | 在原生任务上验证过 | ≥1 条 **POSITIVE** `TransferAssessment`（原生范围）或一条 SUCCESS 的 `CompetencyAssessment` |
| `validated-transfer` | 已跨 ≥2 个独立任务验证 | ≥2 条**不同 `target_scope_ref`** 的 **POSITIVE** `TransferAssessment` |
| `stable` | 跨任务稳定，矛盾已清零 | 满足 `validated-transfer` 证据 + **无**未解决 `Counterexample` |
| `disputed` | 有矛盾证据在挑战该能力 | 必须链接 ≥1 条 `Counterexample` 或 ≥1 条 **NEGATIVE** `TransferAssessment` |
| `deprecated` | 终态；该能力已被废弃 | 不得再作为 `DEVELOPS_COMPETENCY` 的目标 |

**关系** `VALIDATES_COMPETENCY`（`from` TRA → `to` SKL）：把"一次迁移评估"显式连到"它为之提供证据的能力"，使"≥2 个不同目标"可数。现有 `relations.jsonl` 不使用它 → 不破坏现有数据。

**晋升矩阵是数据表驱动的显式门**（G3）：`validate.py` 对**每条** Competency 按上表统一校验，不再"每实验临时定门"。

---

## 4. 执行与验证

| 门禁 | 违反时 | 对应负控案例（test_gates.py） |
|---|---|---|
| G1 validated-transfer | 标 `validated-transfer` 但 <2 个不同 POSITIVE 目标 | "competency promoted to validated-transfer without >=2 positive transfers" |
| G2 A/K 门禁 | Competency 设非空 `authority_level` | "competency claims authority_level (K-plane must not claim authority)" |
| G1 disputed | 标 `disputed` 但无矛盾证据 | "disputed competency without contradicting evidence" |

- `validate.py`：exit 0 = 所有门禁通过。WP2 后现有数据（69 Claim / 3 Competency / 2 TransferAssessment）仍 exit 0。
- `test_gates.py`：mutation 测试，每个门禁 ≥1 负控案例，全部 PASS 才放行。
- fail-closed：任何"声称高成熟度却无证据" → **error**，不是 warning。

---

## 5. 向后兼容与回填

- 新增字段 `lifecycle_status` 为**可选**，缺省语义 = `candidate`（最安全）。现有 3 条 Competency 未回填 → `validate.py` 对每条 warning"treated as candidate"，不报错。
- 回填（给 3 条 Competency 显式标注成熟度）属 **WP3** 范围，本次不做。
- 不引入 `competency_level`（熟练度轴 NOVICE..MASTER）与 `lifecycle_status`（成熟度轴）的混淆——两者不同维度。

---

## 6. 未涉及（P1/P2，WP3+）

G4 Experience 统一记录 · G5 Evidence 测评人/时间段字段 · G6 Competency 的 `risk_level`/`provenance_chain`/`last_contradicted` · G7 V1/V2 两级验收 · G8 Goodhart 防御 · G9 L3 再分叉 · G10 `Decision.authority` 落地。
