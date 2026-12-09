【R7-P4 审核请求：影响分析与修复计划（PROPOSED · NOT APPLIED）】

背景：按你第 7 轮裁决（APPROVE_WITH_CONDITIONS）的执行序，P0–P3 已闭环（P3 v2：33 条 → 25 SUPPORTED / 7 PARTIAL / 0 UNSUPPORTED / 1 UNVERIFIABLE）。P4 影响分析已完成并落盘，状态 PROPOSED_NOT_APPLIED，auto_apply=false。现请你审核本计划，通过后进入 P5 事务化整改。

完整文件：kb/r7/R7-P4-repair-plan.md（147 行）+ 机读伴生件 kb/r7/dependency-impact-report.json、kb/r7/correction-plan.json。以下为决策要点摘要。

## 一、修复事务总表（14 个，T05–T18）

类 A = claim 措辞收敛（P3 PARTIAL，摘要未明示成分）：
- T05/T06：k26-demillo1978、k26-prechelt1998 — inventory 陈旧 DOI 同步（修正值取自 K26 笔记 253-254 行，corrected_to）
- T07：demillo claim 删「有能力的程序员假设」成分 → 「测试数据选择须覆盖耦合效应（coupling effect）」（IEEE 付费墙，默认删成分不强行取证）
- T08：prechelt claim 加限定「早停判据需独立于训练集的验证数据（章节标准内容；canonical 级证据，全文未得）」
- T09：papadopoulos2000 → 「综合作用力与质心高度评价倾覆裕度（力矩隐含于倾覆推导）」
- T10：pratt2006 → 「基于质心状态的 capture point 与迈步恢复动态稳定（CoP/角动量成分摘要未明示）」
- T13：reloco 状态机表述改引本地实验记录（R29/a6 run notes）；claim 改「行为条件化运动先验统一行走/奔跑/起身/跌倒后命令恢复」
- T17：velocitytrack → 「四足 RL 常用速度跟踪目标 + 平滑/对称约束（导航场景）；删『高速奔跑』『步态塑形』成分」

类 B = UNVERIFIABLE：
- T18：res01-gaits — 身份已锚（DOI 10.1080/01691864.2025.2587837 精确匹配）但摘要为空；P5c 尝试 T&F 全文（付费墙）；取不到则维持 identity_only + 非准入，H-S2 引用标注「未验证灵感」；取全文前不得 decision_eligible

类 C = 引用元数据（身份已确认，仅字段缺陷）：
- T11：skalse2022 引用标题 "…Reward Gaming" → 注册标题 "Defining and Characterizing Reward Hacking"（arXiv 2209.13085，证据缓存 Atom title）
- T14/T15：agarwal2021 venue "psc-g.github.io" → "NeurIPS 2021"（K40:33 必修；R13:60 可选同步）；博客降为 supplementary
- T16：margolis2022 混写串归一为单一解析件（"Rapid Locomotion via Reinforcement Learning", arXiv 2205.02824）；原混写串保留为历史记录；不新建 RMA/Lee 独立条目（二者从未被独立引用）

类 D 已并入 A（T05/T06 即 DOI 同步）。

## 二、依赖传播（R7-G07）
K26 steps 链（笔记 + verify_citations.py 断言串）、K39 saucer（33/34/41 行 → a6 冠军线理论背景）、K40 steps（23/25/33 行 → best-half 指标决策 decisions.tsv:18,21）、R13 sprint（60 行）、RESEARCH-01（10/11 行 → H-S2/H-W2）、R6 round6 台账（13/31 行）。修复执行时消费侧标记「理论依据已修订，历史实验事实不变」（你的红线 4）。

## 三、P5 批次与门禁
- P5a（元数据，无需全文）：T05、T06、T11、T14、T15、T16
- P5b（措辞收敛）：T07–T10、T13、T17
- P5c（全文取证）：T12（ascend2022，MDPI 开放获取，核「奖励=10%速度+90%模仿」权重；不符则修 claim，取全文失败则删数值）；T18（gaits，T&F 付费墙，失败则维持非准入）
- 每事务工作流：冻结原始记录 → citation_revisions（relation_type=corrected_to，不用 alternative_evidence_for/NC12）→ 更新 inventory/笔记 → 身份变更者重跑 verify_papers_round7.py → claim 变更者做 P3 语义复审（新 claim_hash）→ validate.py strict → 固定缓存离线重放（R7-G08）→ 依赖侧标记
- 验收门禁：G03（无未处置 MISMATCH）、G05（变更 claim 复审完成）、G06（修订链完整）、G07（依赖标记）、G08（离线重放一致）

## 四、请你裁决的四个审核点（P5 前置）
1. 付费墙全文（demillo/prechelt/gaits）默认不强行取证，走措辞收敛/非准入路径——是否符合预期？
2. reloco 状态机表述改引本地实验记录（而非全文确认）——是否认可此归因？
3. margolis venue（RSS 2022 vs IJRR）以 r6 台账 + evidence 核定，P5 执行时定稿——是否认可？
4. r13-agarwal2021 venue 同步为可选项，默认执行——是否认可？

## 五、请求
A) 本计划有无遗漏的下游消费或未覆盖的缺陷条目？
B) 四个审核点逐一裁决。
C) 是否批准进入 P5（可附条件）；若批准，P5a/P5b/P5c 批次顺序与门禁有无修改意见。