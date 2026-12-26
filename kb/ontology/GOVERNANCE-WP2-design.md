# WP2 设计：ANF 治理契约最小扩展（G1/G2/G3）

状态：待批准（设计稿，未落地）· 生成 2026-12-04
范围：kb/ontology/ontology.json（存储格式）+ scripts/kb/validate.py（退出码行为）+ 新增 1 个枚举 / 1 个关系 / 1 份治理文档
基准：ANF ADR-001（晋升矩阵 + KILL list）、ADR-002（生命周期 vocab）、crystallization-cycle.md（风险感知门）

---

## 1. 意图与 why

WP1 映射确认：本仓在 Evidence / Evaluation 上已超 ANF 基线，但 **Capability / Lifecycle / Governance** 三个契约有 P0 缺口。WP2 把 ANF 的三条法律（生命周期成熟度、A/K 平面门禁、晋升矩阵）翻译成 duckbench 能**可执行**的契约，而不是又一份文档。

核心动机（来自 ANF 实测教训）：SkillsBench 2026 显示 16/84 已策展技能产生**负增益**；未经监控的陈旧技能传播是已测量的失败模式，不是假设。本仓目前"Competency 没有成熟度状态、'≥2 任务'迁移门写在自由文本里、K-plane 能力可被静默越权当权威规则"——这三点正是失败模式的入口。

## 2. 目标 / 非目标 / 反目标

**目标**
- G1：Competency 具备 ANF 标准生命周期状态；validated-transfer 门可执行（≥2 独立正迁移），而非文本。
- G2：K-plane 能力无法静默获得 A-plane 权威（`authority_level` 为禁止字段）；KILL list 可被 validate.py 拦。
- G3：晋升矩阵在 validate.py 里是数据表驱动的显式门，不是每实验临时定门。

**非目标**
- 不建存储/检索/运行时（ADR-001 建筑法）：只加契约字段与门，不实现任何"自动晋升引擎"。
- 不碰 Evidence / Evaluation 契约（已超基线，保持不动）。
- 不回填现有 3 条 Competency 数据（WP3 范围）。
- 不引入 competency_level（熟练度轴 NOVICE..MASTER）与 lifecycle_status 的混淆——两者不同维度。

**反目标（技术上成功但算失败）**
- 把"晋升"做成 agent 可自动完成的流水线（违反 A/K 门禁）。
- 用时间项（"稳定 X 天"）当成熟度门（ADR-001 明确禁止）。
- 让 validate.py 对新增门只报 warning（应 fail-closed 为 error）。

## 3. 约束

- 向后兼容：现有 69 条 Claim / 3 条 Competency / 2 条 TransferAssessment 在 WP2 后仍通过 validate.py（exit 0）。新增字段全为可选或禁止性，不要求现有记录改动。
- fail-closed：任何"声称高成熟度却无证据"的情况 → error，不是 warning。
- 忠于 ANF vocab：lifecycle 用 ADR-002 标准 kebab-cased，不另造词。
- 一个门对应一个 test_gates.py 负控案例（项目既有纪律，mutation 4/4）。
- ANF 只写契约不写运行时：门是"校验契约是否被违反"，不是"自动把能力晋升到某处"。

## 4. 方案（已选定）

### G1：Competency 生命周期 + validated-transfer 门

**ontology.json**
- 新增枚举 `competency_lifecycle`：
  `["candidate", "observed", "validated-local", "validated-transfer", "stable", "disputed", "deprecated"]`
  （ADR-002 标准 7 态；`candidate` 为入口，`observed` = 已在原生上下文使用但未行为验证）
- Competency 类型新增可选字段 `lifecycle_status`（**可选**，缺省语义 = `candidate`）。
  可选而非必填：让现有 3 条记录无需改动即可通过；缺省按最安全的 `candidate` 处理并 warning。

**validate.py 新增"promotion matrix"段**（数据表驱动）：

| lifecycle_status | 所需证据 |
|---|---|
| candidate | 无（入口） |
| observed | 无 |
| validated-local | ≥1 条 POSITIVE TransferAssessment（原生范围）或 SUCCESS 的 CompetencyAssessment |
| validated-transfer | ≥2 条**不同 target_scope** 的 POSITIVE TransferAssessment |
| stable | 满足 validated-transfer 证据 + 无未解决矛盾（disputed 已清零） |
| disputed | 必须链接 ≥1 条 Counterexample（矛盾证据） |
| deprecated | 终态；不得作为任何 SUPPORTS/DEVELOPS 的目标 |

**新增关系** `VALIDATES_COMPETENCY`（from TRA → to SKL）：把"这次迁移评估为某能力的可迁移性提供证据"显式连起来，使"≥2 不同目标"可数。现有 relations.jsonl 不使用它 → 不破坏现有数据。

### G2：A/K 平面门禁 + KILL list

**ontology.json**
- Competency 类型新增**禁止字段** `authority_level`。语义：K-plane 能力不得声称拥有 A-plane 权威。
- validate.py 门：Competency 的 data 中出现非空 `authority_level` → **error**（"K-plane capability must not claim authority；Capability→Policy 默认禁止，ADR-001"）。
  这把"静默 K→A 越权"变成硬错误，而非纸面规则。

**新增文档** `kb/ontology/GOVERNANCE.md`：记录 A/K 平面边界 + KILL list（直接引用 ADR-001 的禁止项：无自主自演进、无"自我改进"无晋升证据、Capability→Policy 默认禁止等），作为本仓的治理宪法注脚。

### G3：统一晋升矩阵

G1 的 promotion matrix 段本身就是可执行的矩阵。额外：把"每实验临时定门"替换为这张表——validate.py 对**每条** Competency 按统一表校验，不再各自为政。

## 5. 对现有代码的触碰面

- `kb/ontology/ontology.json`：+1 enum、Competency +2 字段（lifecycle_status 可选 / authority_level 禁止）、+1 relation。version 0.2.0 → 0.3.0（新增字段/关系 = 次版本）。
- `scripts/kb/validate.py`：+promotion matrix 段（G1）、+authority_level 门（G2）、+disputed/deprecated 门。
- `scripts/kb/test_gates.py`：+3 负控案例（validated-transfer 证据不足 / authority_level 越权 / disputed 无矛盾链接）。
- 新增 `kb/ontology/GOVERNANCE.md`。
- **不改动**任何 kb/data/*.jsonl 现有记录。

## 6. 验证计划

- `python3 scripts/kb/validate.py`：WP2 后仍 exit 0（现有数据）。
- `python3 scripts/kb/test_gates.py`：mutation 4/4 → 5/4... 即 7 个案例全 PASS（原有 6 + 新增 3，去重后）。
  实际：原有 6 案例 + 新增 3 = 9 案例，全 PASS。
- 正向冒烟：临时给 SKL:reward-audit 加 lifecycle_status=validated-transfer 且补 2 条不同目标的 VALIDATES_COMPETENCY + POSITIVE → validate.py 应 exit 0（在 tmp 里验证，不写回真实数据）。
- 反向：把同一个 Competency 标 validated-transfer 但不加迁移关系 → 应 error。

## 7. 留给 builder 的决策（我的选择）

- lifecycle_status 选**可选**（backward-compatible），缺省 candidate。→ 我的选择：若你希望强制所有 Competency 显式标注，可改为必填并回填 3 条记录（WP3）。
- 新关系选 `VALIDATES_COMPETENCY`（TRA→SKL）而非复用现有关系。→ 我的选择：语义最清晰。
- authority_level 用"禁止字段"而非"需人工审批字段"。→ 我的选择：本仓无 Decision 记录（n=0），先做硬禁止；后续若有 A-plane 政策记录再补审批门。

## 8. 未涉及（P1/P2，本次不做）

G4 Experience 统一记录 · G5 Evidence 测评人/时间段字段 · G6 Competency 的 risk_level/provenance_chain/last_contradicted · G7 V1/V2 两级验收 · G8 Goodhart 防御 · G9 L3 再分叉 · G10 Decision.authority 落地。这些留在 WP3/WP4。
