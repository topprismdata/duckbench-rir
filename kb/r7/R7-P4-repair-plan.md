# R7-P4 — 影响分析与修复计划（PROPOSED · NOT APPLIED）

- **阶段**: P4（R7-PROTOCOL §14；GPT 第 7 轮裁决执行序）
- **状态**: `PROPOSED` — 本阶段**只生成计划，不改写任何权威记录**（红线 3：P5 审核前不得自动应用）
- **生成时间**: 2026-12-09T05:19:45Z（执行程序 `date -u` 记录）
- **依据**: GPT 裁决 `kb/external/gpt-r7-citation-review-reply-2026-12-09.md`（APPROVE_WITH_CONDITIONS，红线 1–7）；`kb/r7/R7-PROTOCOL.md` §8/§9/§12/§15；P3 裁决 `kb/r7/claim-evidence-review.jsonl` + `kb/r7/R7-P3-claim-audit-report.md`
- **机读伴生件**: `kb/r7/dependency-impact-report.json`（依赖传播）、`kb/r7/correction-plan.json`（事务化修复计划）

---

## 0. 红线（本阶段约束）

1. **禁止**自动删除原始引用；原引用、否定证据、修订链全程保留（红线 1）。
2. **禁止**因引用出错而静默改写已运行实验的历史结果（红线 4）。
3. 本计划全部引用修订只用 `corrected_to`；**不使用** `alternative_evidence_for`（不继承旧 claim 验证状态，红线 2 / NC12）。
4. 时间戳、哈希一律由执行程序记录（红线 6）。
5. claim 措辞变更 → claim 核验失效（§8），P5 执行时须对变更 claim 做 P3 语义复审；身份字段变更（标题/DOI）→ 身份重验。

---

## 1. 范围与缺陷分类

审计标记 11 条（7 PARTIAL + 1 UNVERIFIABLE + 3 引用元数据缺陷），P4 另发现 2 条 inventory DOI 陈旧项与 1 条可选 venue 同步 → **14 个修复事务**。

| 类 | 定义 | 条目 |
|---|---|---|
| **A** claim 措辞 | claim 含摘要未明示成分（P3 PARTIAL），fail-closed 措辞收敛 | demillo1978, prechelt1998, papadopoulos2000, pratt2006, ascend2022, reloco, velocitytrack |
| **B** 证据层级 | UNVERIFIABLE：身份已锚、机制主张不可判；取全文前不得 decision_eligible | gaits |
| **C** 引用元数据 | 标题/venue/引用串缺陷（身份已确认，字段交 P5 修，§4 r7-v2） | skalse2022（标题）、agarwal2021（venue，2 次出现）、margolis2022（混写串） |
| **D** inventory DOI 陈旧 | inventory 持旧 DOI；K26 笔记已载修正值（P4 新发现） | demillo1978、prechelt1998 |

---

## 2. 逐条影响分析与修复

### 2.1 k26-demillo1978 — A + D
- **来源锚**: `kb/K26-steps-chain-rebuilt-on-windows.md:248-254`；`scripts/kb/verify_citations.py:85-90`
- **P3**: PARTIAL；未验证成分「有能力的程序员假设」（摘要仅含 coupling effect）
- **下游**: K26 steps 链方法论（验证协议笔记）；`verify_citations.py` 断言串须同步
- **D**: inventory `doi=10.1109/2.351001` 为 K26:254 标记 ✗ 的旧值；修正值 `10.1109/c-m.1978.218136`
- **修复**: T05（DOI 同步，corrected_to）+ T07（claim 删程序员假设成分 → 「测试数据选择须覆盖耦合效应（coupling effect）」；IEEE 全文付费墙 → 默认删成分，不强行取证）
- **relation**: corrected_to / claim 措辞（§8 语义复审）

### 2.2 k26-prechelt1998 — A + D
- **来源锚**: 同上 248-254；`verify_citations.py:34-39`
- **P3**: PARTIAL；「需要独立验证集」为章节标准内容但无摘要证据（Springer 章节无摘要）
- **D**: inventory `doi=10.1007/3-540-49406-9_6` ✗；修正值 `10.1007/3-540-49430-8_3`（K26:253）
- **修复**: T06（DOI 同步）+ T08（claim 加限定：「早停判据需独立于训练集的验证数据（章节标准内容；canonical 级证据，全文未得）」）

### 2.3 k39-papadopoulos2000 — A
- **来源锚**: `kb/K39-saucer-abstract-mechanism-2026-12-03.md:33`
- **P3**: PARTIAL；「力矩」仅隐含于倾覆推导，摘要未明示
- **下游**: saucer 机制研究线（saucer 冠军提交 r29/saucer-gate-a6 的理论背景）
- **修复**: T09 → 「综合作用力与质心高度评价倾覆裕度（力矩隐含于倾覆推导）」

### 2.4 k39-pratt2006 — A
- **来源锚**: K39:34
- **P3**: PARTIAL；CoP/身体角动量未明示（capture point 基于 CoM 状态，LIPM 推导忽略角动量）
- **修复**: T10 → 「基于质心状态的 capture point 与迈步恢复动态稳定（CoP/角动量成分摘要未明示）」

### 2.5 k39-skalse2022 — C（CITED_TITLE_MISMATCH）
- **来源锚**: K39:41
- **P3**: 语义 SUPPORTED；身份缺陷：引用标题 "…Reward Gaming" ≠ 注册标题
- **证据**: arXiv 2209.13085 注册标题 = **"Defining and Characterizing Reward Hacking"**（证据缓存 `kb/r7/evidence/03c2a2ae…`，Atom `<title>`）
- **下游**: reward 设计检验（mass-weighted peak 是否误导优化）→ r35 saucer 奖励实验线
- **修复**: T11 → title_cited 修正为注册标题，corrected_to；**按 GPT 红线不自动替换**，须本计划审核通过后执行

### 2.6 k40-ascend2022 — A（待全文）
- **来源锚**: `kb/K40-steps-abstract-mechanism-2026-12-03.md:23`
- **P3**: PARTIAL；「奖励 = 10% 目标速度 + 90% 模仿」权重数值未在全文摘要出现
- **下游**: steps 训练线；GPT D2 适用性边界已记协议 §10
- **修复**: T12 → Sensors 为 MDPI 开放获取：P5c 取全文核权重；不符则修 claim 为实际权重；取全文失败则删数值 → 「PPO + 模仿学习奖励」

### 2.7 k40-reloco — A
- **来源锚**: K40:25
- **P3**: PARTIAL；「状态机 RUN→FALL→GET_UP→RUN」与摘要机制（behavior-conditioned 专家池）不符
- **修复**: T13 → 状态机表述改引本地实验记录（R29/a6 run notes）；claim 改「行为条件化运动先验统一行走/奔跑/起身/跌倒后命令恢复」

### 2.8 k40-agarwal2021 — C（venue）
- **来源锚**: K40:33（`venue_cited=psc-g.github.io`）；另一次出现 `kb/R13-SPRINT-LONG-01.md:60`
- **P3/GPT**: 论文真实（NeurIPS 2021, arXiv 2108.13264），venue 字段错误；博客链接保留为辅助资料
- **下游**: best-half 指标决策（`duck-rl/home/runs/steps_train_v8/pstack/decisions.tsv:18,21`）与泛化 forensics
- **修复**: T14 → K40 出现处 venue → "NeurIPS 2021"；博客降为 supplementary；T15（可选）r13 出现处 venue "arXiv" 同步为 "NeurIPS 2021 (arXiv:2108.13264)"

### 2.9 r6-margolis2022 — C（混写串）
- **来源锚**: `r29/literature/verified-citations-round6.md:13,31`
- **P3**: 语义 SUPPORTED（解析件与 claim 一致）；引用串混写 RMA(Kumar 2021) / Lee 2020 / Margolis Rapid Locomotion
- **证据**: arXiv 2205.02824 注册标题 = **"Rapid Locomotion via Reinforcement Learning"**（证据缓存 `kb/r7/evidence/0b0d8e7a…`）；摘要明示 (i) adaptive curriculum (ii) online system identification
- **下游**: round6 引用台账（r29 文献核验链）
- **修复**: T16 → 引用串归一为单一解析件（title "Rapid Locomotion via Reinforcement Learning", Margolis et al., 2022, arXiv 2205.02824）；venue 以 r6 台账/evidence 核定（RSS 2022 vs IJRR，P5 核定）；原混写串保留为历史记录；**不新建** RMA/Lee 独立条目（二者从未被独立引用，避免范围蔓延）

### 2.10 res01-velocitytrack — A
- **来源锚**: `kb/RESEARCH-01.md:10`（另 15,27 行假设引用）
- **P3**: PARTIAL；论文为导航场景速度跟踪；「高速奔跑」「步态塑形」两成分未明示（smoothness 约束 ≠ 步态塑形）
- **下游**: H-S2/H-W2 假设、`kb/SESSION-LOG.md:8`
- **修复**: T17 → 「四足 RL 常用速度跟踪目标 + 平滑/对称约束（导航场景）；删『高速奔跑』『步态塑形』成分」

### 2.11 res01-gaits — B（UNVERIFIABLE）
- **来源锚**: RESEARCH-01:11
- **P3**: 身份已锚（DOI 10.1080/01691864.2025.2587837，标题精确匹配）但摘要为空；「相位或频率项推动更高步频」机制主张不可判
- **下游**: H-S2（步频/相位奖励假设）——**取全文前不得 decision_eligible**，只能作背景资料（D3 分值 1）
- **修复**: T18 → P5c 尝试 T&F 全文（付费墙；按 §11 仅保存合法取得文件/版本哈希/必要片段）；取不到则维持 identity_only + 非准入，H-S2 引用标注「未验证灵感」

---

## 3. 依赖传播摘要（R7-G07）

| 线 | 受影响权威记录 | 下游消费 |
|---|---|---|
| K26 steps 链 | K26 笔记、verify_citations.py | 验证协议方法论 |
| K39 saucer | K39:33,34,41 | saucer 机制假设、reward 设计检验、a6 冠军线背景 |
| K40 steps | K40:23,25,33 | steps 训练线、best-half 指标决策（decisions.tsv:18,21）、泛化 forensics |
| R13 sprint | R13:60 | sprint 少运行不确定性论断 |
| RESEARCH-01 | RESEARCH-01:10,11 | H-S2/H-W2 假设、SESSION-LOG:8 |
| R6 round6 台账 | verified-citations-round6.md:13,31 | r29 文献核验链 |

修复执行时须在上表消费侧标记「理论依据已修订，历史实验事实不变」（红线 4/§15.7）。

---

## 4. P5 事务化规格（审核通过后执行）

每事务按 §9 工作流：冻结原始记录 → 写 `citation_revisions`（relation_type=corrected_to）→ 更新 inventory/笔记字段 → 身份字段变更者重跑 `scripts/kb/verify_papers_round7.py` → claim 变更者做 P3 语义复审（新 claim_hash → claim-evidence-review 行更新）→ `scripts/kb/validate.py` strict lint → 固定缓存离线重放（R7-G08）→ 依赖侧标记。

**批次**：
- **P5a（元数据，无需全文）**: T05–T06（DOI）、T11（skalse 标题）、T14/T15（agarwal venue）、T16（margolis 归一）
- **P5b（措辞收敛）**: T07–T10、T13、T17
- **P5c（全文取证）**: T12（MDPI OA，可行）、T18（T&F 付费墙，失败则维持非准入）

**验收门禁**: R7-G03（无未处置 MISMATCH）、G05（变更 claim 复审完成）、G06（修订链完整）、G07（依赖标记）、G08（离线重放一致）。

---

## 5. 审核点（P5 前置）

1. 付费墙全文（demillo/prechelt/gaits）默认**不强行取证**，走措辞/非准入路径——是否符合预期？
2. reloco 状态机表述改引本地实验记录（而非全文确认）——是否认可归因？
3. margolis venue（RSS 2022 vs IJRR）以 r6 台账 + evidence 核定，P5 执行时定稿。
4. r13-agarwal2021 venue 同步为可选项，默认执行。

---

## 6. 交付物

- `kb/r7/R7-P4-repair-plan.md`（本文）
- `kb/r7/dependency-impact-report.json`
- `kb/r7/correction-plan.json`