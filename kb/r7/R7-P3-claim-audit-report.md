# R7 P3 — Claim 语义审计报告

日期：2026-12-09（v2 修订：证据增强后复判）｜ 阶段：P3（GPT 评审执行序 P0–P6 之第三步）
范围：R7-v2 身份核验后待 claim 级核验的 33 条（AMBIGUOUS 24 + CONTENT_MATCH_NO_ID 9），K39/K40 优先。
纪律：P3 只审计不改库；整改方案留待 P4（只生成修复计划），P5 事务化执行。

## 方法

1. 从 `paper_inventory_round7.json` 提取 33 条的 claim 原文（claim_cited）、citation 字符串、解析来源与摘要证据。
2. 汇总为审计单 `/tmp/p3-audit-sheet.md`（33 条全量）。
3. 逐条判定：claim 各成分是否被所引论文的标题/摘要证据支持。
   - 判定级：SUPPORTED / PARTIAL / UNSUPPORTED / UNVERIFIABLE。
   - 证据标准：摘要明示 > 标题精确匹配+公认核心贡献（canonical，须注明）；仅标题不足以确认具体机制主张时判 UNVERIFIABLE。
4. 产出：`claim-evidence-review.jsonl`（33 行，本目录）。

## 结果总览（v2）

| 判定 | 条数 | 占比 |
|---|---|---|
| SUPPORTED | 25 | 75.8% |
| PARTIAL | 7 | 21.2% |
| UNSUPPORTED | 0 | 0% |
| UNVERIFIABLE | 1 | 3.0% |

**K39（13 条优先项）：11 SUPPORTED / 2 PARTIAL / 0 UNSUPPORTED。**
**K40（4 条优先项）：2 SUPPORTED / 2 PARTIAL / 0 UNSUPPORTED。**
K40 fabrication 假设（R7 K40）再次确认 REFUTED：所引论文均真实存在且主题相关。

### v1 → v2 变化（P3 证据增强轮）

- **升级（PARTIAL → SUPPORTED）**：k39-caron2015 —— 补取 arXiv 全文摘要（1366 字符），CWC 三条件全部明示（Coulomb 摩擦、ZMP 在支撑域内、yaw torque 界）。
- **证据增强（判定不变）**：k39-yoshida2006（补读全文摘要尾部：stepping + resolved momentum control 明示）；k39-skalse2022（补取 arXiv 摘要全文；同时发现引用标题失配，见「其他观察」）。
- **降级（SUPPORTED → PARTIAL，fail-closed）**：k26-demillo1978、k26-prechelt1998 —— v1 凭 canonical 标题判 SUPPORTED，但 claim 具体成分（「有能力的程序员假设」「需要独立验证集」）未出现在可得证据中，v2 按成分级规则降级。
- **身份锚定**：7 条新增 DOI 锚（astrom2000、orin2013、spong1995、nosek2018、papadopoulos2000、pratt2006、gaits），记于 jsonl `identity_anchor_doi` 字段。

## PARTIAL 明细（7 条）

| entry | 已证实成分 | 未证实成分 | 整改建议（P4 输入） |
|---|---|---|---|
| k26-demillo1978 | 耦合效应（coupling effect） | 「有能力的程序员假设」成分 | 取全文确认程序员假设成分；或 claim 删去该成分 |
| k26-prechelt1998 | 早停主题 | 「需要独立验证集」具体断言 | 取章节全文确认验证集判据表述 |
| k39-papadopoulos2000 | 作用力、质心高度敏感 | 「力矩」仅隐含于倾覆推导，摘要未明示 | claim 措辞改「作用力与质心高度」或全文确认 |
| k39-pratt2006 | capture point/region + 迈步恢复 | CoP、身体角动量未明示（capture point 基于 CoM 状态） | claim 改「基于质心状态的 capture point 与迈步恢复」；角动量成分需全文确认 |
| k40-ascend2022 | PPO + 模仿学习 | 「10% 目标速度 + 90% 模仿」权重数值 | 取 Sensors 全文确认权重；不符则修 claim |
| k40-reloco | locomotion + get-up + command resumption（含 running） | 「状态机 RUN→FALL→GET_UP→RUN」表述 | 状态机若为实验实现细节应改引实验记录；若指论文机制需全文确认 |
| res01-velocitytrack | 速度跟踪 RL 控制器 | 「高速奔跑」与「步态塑形」两成分 | claim 删去两成分或全文确认 |

## UNVERIFIABLE（1 条）

| entry | 原因 | 处置 |
|---|---|---|
| res01-gaits | 摘要为空（0 字符）；DOI 10.1080/01691864.2025.2587837 已锚定身份（标题精确匹配），但标题（无运动参考四足步态、pace 涌现）不足以确认「相位或频率项推动更高步频」机制主张 | 取全文确认前，该 claim 不得标记 decision_eligible |

## 其他观察（不影响判定）

- r6-margolis2022：citation 字符串混写两篇 Margolis 论文（RMA 与 Rapid Locomotion）；解析件（Rapid Locomotion via RL）与 claim 内容（自适应课程+在线系统辨识）一致。建议 citation 拆分为单一引用。
- k40-agarwal2021：citation 的 venue 字段（psc-g.github.io）可疑，但解析为真实 NeurIPS 2021 论文（Deep RL at the Edge of the Statistical Precipice），claim 内容获摘要支持。
- k39-skalse2022：citation 标题「Reward Gaming」与解析论文标题「Reward Hacking…」（arXiv 2209.13085）失配（CITED_TITLE_MISMATCH）。按 GPT 红线不自动替换引用串，列入 P4/P5 整改项。
- 5 条 title_only_canonical 判定（k39-astrom2000、k39-orin2013、k39-spong1995、k26-parnas1972、k26-prechelt1998）摘要为空或不可得，判定依据为标题精确匹配+论文公认核心贡献，DOI 锚定已逐条注明于 jsonl evidence_basis。

## 结论与下一步

- **无 UNSUPPORTED**：33 条中没有任何一条所引论文与 claim 矛盾或完全不支持；无需撤回或重写 claim 语义。
- 8 条（7 PARTIAL + 1 UNVERIFIABLE）进入 **P4 影响分析**：仅生成修复计划（措辞微调 / 全文补证 / citation 拆分），不得自动应用（GPT 条件：整改 P4 前不得自动应用；历史实验结果不因引用错误静默改写）。
- decision_eligible 维持 0（fail-closed），与 R7-v2 收口一致。

产物：
- `kb/r7/claim-evidence-review.jsonl`（33 行判定记录，v2：含 evidence_tier、abstract_chars_read、identity_anchor_doi、remediation_note 字段）
- 审计单：/tmp/p3-audit-sheet.md（可复现：scripts/kb/build_citation_inventory.py + verify_papers_round7.py）