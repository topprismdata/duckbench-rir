# R7-P4 评审勘误（R7-P4-review-errata）

- **评审来源**: `kb/external/gpt-r7-p4-review-reply-2026-12-09.md`（ChatGPT conv 6b18998f-33dc-83ea-8b1b-14fb9a617ccb，2026-12-09）
- **总裁决**: **APPROVE_WITH_CONDITIONS**（限定整改后执行）
- **授权边界**: P5 可以有条件开工；八项问题落实到勘误与机读计划并完成 P5.0 后，按修订顺序进入 P5，**无需再为同一份计划单独发起一轮审批**。下次送审 = 实际执行结果及验收证据，不是方法论方案。执行中发现超出当前修复范围的新缺陷 → 暂停对应事务，另行定向评审。
- **评审边界（GPT 自述）**: 未见到 P4 原始文件（147 行计划 + 两个 JSON），以决策摘要为评审依据并独立查询出版记录；属**计划级授权**，非对全文与依赖闭包的验收。P5.0 须核对修订后计划与原全文的内部一致性。
- **R7 最终关闭状态**: OPEN（P6 未授权）

---

## 1. 八项新问题（R7-P4-01 … R7-P4-08）与处置

### R7-P4-01（P0）T11 将真实标题变体误当成错误 — 原方案 NO-GO
- **裁决**: T11 从「纠正错误标题」改为「登记权威标题变体与版本关系」（RECONCILE_TITLE_VARIANTS，identity_status=VARIANT，relation=title_variant_registered）。
- **事实依据（GPT）**: arXiv 2209.13085 = "Defining and Characterizing Reward Hacking"；NeurIPS 2022 官方论文条目 = "Defining and Characterizing Reward Gaming"。
- **我方独立核验（2026-12-09，fail-closed）**:
  | 来源 | 标题 | 核验方式 |
  |---|---|---|
  | proceedings.neurips.cc 摘要页（hash 3d719fee332caa23d5038b8a90e81796） | Reward **Gaming** | web_search 命中官方页 |
  | 同一论文集会议 PDF（…-Paper-Conference.pdf） | Reward **Hacking** | web_search 命中官方 PDF |
  | Crossref DOI 10.52202/068431-0687（NeurIPS 35, 2022, pp.9460-9471） | Reward **Hacking** | api.crossref.org 直查 |
  | arXiv 2209.13085（v1 2022-09-27, v2 2025-03-05） | Reward **Hacking** | export.arxiv.org API |
  | neurips.cc virtual 2022 poster 页 | Reward **Gaming** | web_search 命中 |
- **结论**: GPT 裁决成立且比其表述更强——**NeurIPS 官方体系内部自身不一致**（列表/摘要页/虚拟站 = Gaming；会议 PDF + Crossref 注册 = Hacking）。KB 引用 "Reward Gaming" 与论文集摘要页一致，**不是错误**；P3 的 CITED_TITLE_MISMATCH 系相对 arXiv 注册标题的误报，P5 撤销该标记。
- **处置**: T11 改标题变体登记（三 manifestations：arXiv / neurips_proceedings_abstract / neurips_pdf_crossref）；追加永久负对照 **NC13_AUTHORIZED_TITLE_VARIANT**（两官方变体 → VARIANT，不得误报错误实体）。
- **治理意义（GPT）**: 校验器若只允许唯一字符串作为真值，反而可能把正确知识修复成错误知识。

### R7-P4-02（P0）T05/T06 DOI 权威性与出版物身份绑定
- **裁决**: K26 笔记是待审计知识库的一部分，不是独立出版证据；K26 的 DOI 可作候选修正值，但**必须绑定权威 registry 证据后才允许写回 inventory**。T06 须先确定 K26 引用的是书籍章节还是期刊论文。
- **我方独立核验（2026-12-09）**:
  | 条目 | DOI | Crossref 结果 | 状态 |
  |---|---|---|---|
  | DeMillo 1978 | 10.1109/C-M.1978.218136 | "Hints on Test Data Selection: Help for the Practicing Programmer", Computer, 1978 | ✓ VERIFIED |
  | Prechelt 1998 章节 | 10.1007/3-540-49430-8_3 | "Early Stopping - But When?", Lecture Notes in Computer Science, 1998 | ✓ VERIFIED |
  | Prechelt 1998 期刊 | 10.1016/S0893-6080(98)00010-0 | "Automatic early stopping using cross validation: quantifying the criteria", Neural Networks, 1998 | ✓ VERIFIED |
  | Prechelt KIT 存档 | 10.5445/IR/7498 | 未核验（当前事务不需要；若引用再登记） | UNVERIFIED |
- **身份判定（T06 前提）**: K26:253 明确引用 *Early Stopping – But When?*（章节）→ T06 目标 = 章节 DOI；期刊论文为**不同出版物**，不合并、不混用证据。
- **处置**: T05/T06 CONDITIONAL GO；registry 证据（Crossref 查询记录）随事务落盘 evidence 缓存。注意 DeMillo 论文标题本身含 "Help for the Practicing Programmer"——与 T07 删除的 claim 成分相关，但 P3 判定维持（摘要未明示「有能力的程序员」假设）。

### R7-P4-03（P1）付费墙 ≠ 全文不可得
- **裁决**: 批准不强行取证、不购买、不绕过付费墙；但每篇增加**一次有明确预算上限（≤5 分钟/篇）的合法全文补救检索**，失败即执行降级策略。
- **GPT 发现的合法入口**: DeMillo（Purdue 机构记录、UFSC 教学资料）；Prechelt（KIT 机构知识库章节 PDF）；Pratt（作者网站 PDF）；Gaits（T&F 登记及 PDF 入口存在，但摘要页本轮无法访问 → 仍允许非准入）。入口有公开索引支持，但 GPT 未完成逐页核验、不保证可达——P5c 一次检索为限。
- **状态 reason codes**（映射现有状态 + reason code，不新增大量枚举）: ABSTRACT_ONLY / FULLTEXT_UNAVAILABLE / IDENTITY_ONLY / UNVERIFIABLE。
- **T07 措辞 REVISE**: 原「测试数据选择须覆盖耦合效应」把 coupling effect 表述成必须覆盖的测试对象；论文实际讨论耦合效应在测试数据选择中的作用，IEEE 摘要将其作为减少测试工作量的依据之一。新措辞：「DeMillo 等讨论了测试数据选择中的耦合效应，并将其作为降低测试工作量的理论依据之一。DuckBench 中如何设计负对照和扰动测试，应另列为本地方法论迁移，不直接冒充该论文的结论。」
- **T08 REVISE**: 未取得章节全文时，claim 收敛到「利用验证表现检测过拟合并决定提前停止训练」；不以「canonical 级常识」替代针对该出版物的实际证据。

### R7-P4-04（P0）T13 本地证据归因必须拆分 claim
- **裁决**: 不得简单替换引用链接。拆为两个独立事实对象：
  - **Claim A（外部文献事实）**: ReLoco 通过行为条件化运动先验统一移动与跌倒恢复等行为。证据 = ReLoco 对应论文版本 + 原文定位。研究启发，不构成实现继承。
  - **Claim B（本地实现/实验事实）**: R29/a6 采用具体状态机设计，或实验记录显示相应行为。证据 = 本地代码、配置、run notes、原始实验日志（绑定版本）。
  - 两者之间最多：`relation: inspired_by; causal_attribution: UNESTABLISHED; implementation_equivalence: UNVERIFIED`。
- 本地实验可证明本地实现做了什么，**不能**证明 ReLoco 原论文采用相同实现；不得用本地 R29/a6 运行成功反向验证论文状态机结构，不得将本地冠军成绩归因于未经消融验证的文献机制。若状态机仅为 run notes 行为解释 → 只能认定观察/设计说明。
- 行走、奔跑、起身、跌倒后命令恢复等并列成分，分别检查是否得到所引论文版本明确支持。
- **处置**: T13 REVISE（拆分）；claim 总数 33→34 属正常结构变化（G05a）。

### R7-P4-05（P0）T16 合并引用不得丢失证据关系
- **裁决**: 同意暂不新建 RMA/Lee 独立条目，前提：原混写串仅包含混乱书目信息，不存在需要 RMA/Lee 原论文独立支撑的 claim。
- **须检查**原文是否把以下机制全部归因给 Margolis 2022：在线系统辨识；自适应控制或 RMA；高速运动训练；sim-to-real；地形适应。若某项实际来自 Margolis 引用的前序研究，只允许表述为「Margolis 使用或继承的机制」，不得宣称首次提出（RSS 2022 官方摘要确将在线系统辨识描述为沿用前序研究的组件）。
- **T16 precondition**: `mixed_reference_claim_review: PASS; lost_evidence_edges: 0; unresolved_attribution: 0`。存在独立论断时选择收敛措辞或增加有据可查的原始来源，不为维持条目数量删除证据关系。

### R7-P4-06（P0）下游依赖传播必须证明机器级闭包
- **裁决**: 已知依赖清单不足以证明覆盖。至少扫描：Markdown 笔记（简称/作者年份/DOI/arXiv ID/旧 claim）、SQLite（work/citation/claim/decision 关联）、JSONL/TSV（事实事件/历史裁决/实验假设）、Python 校验脚本（硬编码 DOI/标题断言/测试夹具）、Agent skills/prompts（固化研究结论）、搜索索引及摘要缓存（若存在，是否仍召回失效论断）、当前实验计划（是否仍以修订前 claim 启动）、历史冠军线及冻结裁决（理论依据修订、历史结果保持）。
- **提高审查级别的三条消费链**: K39 → Saucer a6 冠军线（理论解释是否仍成立）；K40 → decisions.tsv:18,21（best-half 指标决策是否受错误文献解释影响）；RESEARCH-01 → H-S2/H-W2（假设是否仍具备独立本地证据）。
- **Agarwal 2021 警示**: venue 修复完成也不自动证明 best-half 指标统计稳健；论文强调的是有限运行次数下评估的不确定性。
- **影响分级**（不宜全部使用同一句「理论依据已修订」）: I0 纯元数据（同步引用，不影响结论）/ I1 解释性背景（标记理论依据修订）/ I2 研究假设依据（重新评估假设的证据资格）/ I3 执行或决策依据（暂停依赖该 claim 的新决策，必要时定向复审）。
- **G07 验收**: `unresolved_dependency_count = 0` + 记录扫描范围、排除规则、匹配方法、残余风险。

### R7-P4-07（P0）跨存储事务原子性
- **裁决**: SQLite 事务不能天然覆盖 Markdown/JSONL/TSV/索引文件。采用**暂存、校验、发布**机制：冻结当前 KB 版本/原始哈希/回滚清单 → staging 执行全部计划内修改 → 身份核验/claim 重验/依赖传播/strict lint → 固定缓存离线重放 + 跨存储一致性检查 → 统一发布新版本、切换 Agent 有效读取入口。任意步骤失败：停止发布，保留旧版本读取入口，记录失败事件。
- 不强制新事务框架；可复用 Git worktree、SQLite 备份、暂存目录、版本清单。
- **必须满足**: `auto_apply: false; apply_requires_approved_plan_hash: true; publish_requires_all_gates: true; partial_publish_allowed: false; rollback_test_required: true`。
- **关系类型不得混淆**（可复用 citation_revisions 表与现有字段，不重构 schema）:
  | 操作 | 关系/事件 |
  |---|---|
  | DOI、venue 纠正 | corrected_to |
  | 权威标题变体登记 | title_variant_registered |
  | claim 措辞收敛 | claim_revised |
  | 证据来源拆分 | evidence_rebound |
  | Gaits 维持非准入 | eligibility_denied |

### R7-P4-08（P0）P3 → P5 缺陷守恒对账
- **裁决**: 数量对账（7 PARTIAL + 1 UNVERIFIABLE → T07/T08/T09/T10/T12/T13/T17/T18）无明显遗漏，但必须完成**稳定 ID 对账**：
  `P3 claim_id → P3 claim_hash → defect_id → repair_transaction_id → new_claim_hash → semantic_review_event_id → final_status → decision_eligible`
- 验收条件 = 所有原始缺陷均有明确归宿，**不是**机械要求 33/33 SUPPORTED。T13 拆分致 33→34 属正常。
- `unresolved_p3_defects: 0` 不意味着 Gaits 必须得到全文——明确维持非准入同属完成缺陷处置。T18 若无法获取全文，保留 UNVERIFIABLE 语义状态，不得为报表好看改成 SUPPORTED。

---

## 2. 四个审核点裁决

| # | 审核点 | 裁决 | 限定条件 |
|---|---|---|---|
| 1 | 付费墙默认降级 | APPROVE_WITH_CONDITIONS | 先尝试一次合法机构存档检索（≤5min/篇）；reason codes；T18 即便 DOI 精确匹配也不提升 H-S2 证据资格——允许从非验证文献获得灵感，不允许 Agent 把灵感消费为已验证研究事实 |
| 2 | ReLoco 改引本地实验 | APPROVE_WITH_CONDITIONS | 必须按 R7-P4-04 拆分外部与本地 claim |
| 3 | Margolis venue 执行时核定 | APPROVE_WITH_CHANGES | 两个官方发表版本均已明确（见下），不必当互斥候选 |
| 4 | R13 Agarwal 可选同步 | **REJECT_OPTIONAL → 改为必修** | T15 REQUIRED GO；R13 若属冻结历史笔记 → 追加勘误或生成修订视图，不修改历史原始文件 |

**Margolis 两个发表版本（我方 Crossref 核验 ✓）**:
| 字段 | 会议版本 | 期刊版本 |
|---|---|---|
| 标题 | Rapid Locomotion via Reinforcement Learning | Rapid locomotion via reinforcement learning |
| Venue | Robotics: Science and Systems XVIII | The International Journal of Robotics Research |
| 年份 | 2022 | 2024 |
| DOI | 10.15607/RSS.2022.XVIII.022 | 10.1177/02783649231224053 |

T16 默认保留 **RSS 2022** 为当前引用版本（前提：原 claim 对应 2022 年论文内容）；IJRR 2024 登记为关联发表版本；不得将 2024 期刊版新增实验结果用于验证只绑定 2022 版的 claim。

---

## 3. 十四事务逐项授权

| 事务 | 裁决 | 执行要求 |
|---|---|---|
| T05 | CONDITIONAL GO | IEEE DOI 外部锚定（✓ 我方已 Crossref 核验） |
| T06 | CONDITIONAL GO | 区分 Prechelt 两种出版物（✓ 身份判定完成：K26:253 = 章节） |
| T07 | **REVISE** | 按 §1 R7-P4-03 新措辞（coupling effect 作用表述 + 本地迁移分列） |
| T08 | **REVISE** | 去除无直接证据的 canonical 推断；收敛到验证表现→提前停止 |
| T09 | CONDITIONAL GO | 优先收敛为「Force-Angle 方法评价倾覆稳定裕度，并考虑质心高度变化」（正式出版摘要支持，T&F）；不以「隐含力矩」替代实际证据 |
| T10 | CONDITIONAL GO | 收敛到明确支持的 capture point 与迈步恢复 |
| T11 | **REVISE** | 改标题变体登记（NO-GO 原直接改标题方案）；NC13 |
| T12 | CONDITIONAL GO | 核验奖励公式及权重语义；即使出现 0.1/0.9 系数也须核对是否同一公式的速度/模仿项及归一化——系数 ≠ 贡献占比；不得仅靠关键词匹配通过；本轮不授予任何数值核验结论 |
| T13 | **REVISE** | 拆分 claim 与证据归因（NO-GO 简单替换证据来源方案） |
| T14 | **GO** | K40 正式 venue 修复 |
| T15 | **REQUIRED GO** | R13 同步整改（不再可选）；NC16 |
| T16 | CONDITIONAL GO | 版本区分（RSS 2022 现行 + IJRR 2024 关联）+ 原混写串证据闭包 precondition |
| T17 | CONDITIONAL GO | 逐项验证速度、平滑、对称三个成分 |
| T18 | CONDITIONAL GO | 全文不足时保持非准入；NC18 |

---

## 4. 修订后 P5 批次顺序与门禁

**顺序**: `P5.0 → P5a → P5c → P5b → P5d → Publish`（P5c 可与 P5a 并行取证，但相关证据未冻结前不得定稿 claim）

| 批次 | 内容 | 事务 | 门禁 |
|---|---|---|---|
| P5.0 | 修订计划及冻结基线：落实八项新问题；生成 plan hash、旧 KB 快照、依赖扫描范围及回滚清单 | — | **禁止写入正式 KB** |
| P5a | 元数据与版本修复 | T05、T06、T11、T14、T15、T16 | G02 / G03 / G06 |
| P5c | 限时全文补救取证（≤5min/篇） | T12、T18，及 T07/T08/T10 可选补救 | G02 / G04；失败按既定降级策略 |
| P5b | Claim 修订及语义复审 | 七项 PARTIAL 修复 + T18 最终资格判定（基于已冻结证据集） | G04 / G05 / G06 |
| P5d | 全量依赖传播及暂存验收 | strict lint、固定缓存重放、缺陷守恒对账、负对照、回滚测试 | G00–G09 全量回归 |
| Publish | 统一发布 | 所有强制门禁通过后切换 KB 有效版本，提交 P5 执行结果供 P6 复审 | 部分发布 PROHIBITED |

**新增门禁（保留 R7-G00–G09，不替换）**:
| Gate | 验收条件 |
|---|---|
| G03a VERSION_BINDING | 所有修改引用均绑定明确的论文发表版本 |
| G05a CLAIM_CONSERVATION | P3 八个缺陷全部完成 ID 级处置对账 |
| G06a APPROVED_DIFF | 实际修改均在批准的 plan 范围内 |
| G07a DEPENDENCY_CLOSURE | 无未处置下游依赖 |
| G08a ATOMIC_PUBLISH | 跨存储不一致及中途失败不会污染正式 KB |
| G08b HISTORICAL_IMMUTABILITY | 原始实验事实及冻结历史材料未被改写 |

**新增负对照（NC13–NC20）**:
| ID | 注入问题 | 预期结果 |
|---|---|---|
| NC13 | Skalse 两个官方标题变体 | VARIANT，不得误报错误实体 |
| NC14 | Prechelt 章节使用期刊论文 DOI | 版本身份检查拒绝 |
| NC15 | 本地日志被用于证明外部论文实现 | 归因检查拒绝 |
| NC16 | R13 保留旧 venue，而 K40 已修复 | Strict lint FAIL |
| NC17 | 数据库修改成功后文件写入异常 | 正式版本不变 |
| NC18 | Agent 检索 Gaits 未验证 claim | 不进入有效决策证据 |
| NC19 | 旧 claim 仍存在于摘要或索引缓存 | 依赖传播门禁 FAIL |
| NC20 | 计划批准后修改未授权事务内容 | Plan hash 检查 FAIL |

**离线重放口径**: 比较确定性的核验结果、证据引用、状态和哈希；新运行产生的执行时间戳不应被误当成算法结果不一致。

---

## 5. P5 交付物清单（kb/r7/，不新建独立工具）

```
kb/r7/
├── R7-P4-repair-plan.md
├── R7-P4-review-errata.md        ← 本文
├── correction-plan.json          (v2，本勘误落实后)
├── dependency-impact-report.json
├── p5-preflight.json
├── p5-transaction-results.jsonl
├── p5-claim-reconciliation.json
├── p5-dependency-closure.json
├── p5-negative-controls.json
├── p5-rollback-test.json
├── R7-P5-ACCEPTANCE.json
└── SHA256SUMS
```

**R7-P5-ACCEPTANCE.json 最低报告字段**（目标验收条件，非实测）:
`approved_plan_hash_verified, transactions_accounted=14, unresolved_p3_defects=0, unresolved_identity_mismatches=0, unresolved_dependencies=0, unreviewed_changed_claims=0, ineligible_claims_in_decision_path=0, unauthorized_mutations=0, strict_lint=PASS, offline_replay=PASS, negative_controls=PASS, rollback_test=PASS, historical_fact_integrity=PASS`

---

## 6. 永久治理原则（GPT 建议，底层事实已我方核验，采纳）

> **真实性不是字符串的一致性；一致性必须建立在实体、版本、来源与论断的对应关系上。**

依据：R7-P4-01 实证——一个引用可以同时具有两个真实、权威但不完全一致的标题（NeurIPS 摘要页 Gaming vs 会议 PDF/Crossref/arXiv Hacking）。拟于 P5.0/P6 收口时并入 KB 治理文档（R7-PROTOCOL 修订或 K 笔记）。

---

## 7. 独立核验记录（KB-POLICY-01：外部建议须自查来源）

| GPT 断言 | 我方核验 | 结果 |
|---|---|---|
| arXiv 2209.13085 = "Reward Hacking" | export.arxiv.org API | ✓ VERIFIED |
| NeurIPS 2022 官方条目 = "Reward Gaming" | proceedings.neurips.cc 摘要页 + virtual poster 页 | ✓ VERIFIED（另发现会议 PDF/Crossref = Hacking，体系内部不一致，裁决不变） |
| DeMillo DOI 10.1109/C-M.1978.218136 | api.crossref.org | ✓ VERIFIED（Computer, 1978） |
| Prechelt 章节 DOI 10.1007/3-540-49430-8_3 | api.crossref.org | ✓ VERIFIED（LNCS, 1998） |
| Prechelt 期刊 DOI 10.1016/S0893-6080(98)00010-0 | api.crossref.org | ✓ VERIFIED（Neural Networks, 1998） |
| Margolis RSS 2022 DOI 10.15607/RSS.2022.XVIII.022 | api.crossref.org | ✓ VERIFIED |
| Margolis IJRR 2024 DOI 10.1177/02783649231224053 | api.crossref.org | ✓ VERIFIED |
| KIT 存档 DOI 10.5445/IR/7498 | 未核验 | UNVERIFIED（当前不需要） |
| 机构全文入口（Purdue/UFSC/KIT/作者站/T&F） | 未复核 | 留待 P5c 一次限时检索 |