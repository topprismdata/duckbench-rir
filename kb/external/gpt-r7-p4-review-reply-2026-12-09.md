# GPT R7-P4 评审回复（2026-12-09）

- 来源: ChatGPT conv 6b18998f-33dc-83ea-8b1b-14fb9a617ccb，DOM innerText 提取（表格结构以换行保留，格式有损）
- 原始提取件: /tmp/gpt-r7-p4-reply-raw.md（1698 行，含 UI 噪声）
- 裁决: APPROVE_WITH_CONDITIONS（限定整改后执行）；P5 有条件开工；下次送审=执行结果+验收证据
- 评审边界（GPT 自述）: 未见到 P4 原始文件，以决策摘要为评审依据 + 独立查询出版记录；属计划级授权

---

DuckBench KB · R7-P4 修复计划评审
APPROVE_WITH_CONDITIONS
限定整改后执行

审核事项

	

裁决




P4 影响分析总体方向

	

PASS




T05–T18 修复范围

	

CONDITIONAL PASS




付费墙降级处理

	

APPROVE_WITH_CONDITIONS




ReLoco 本地证据归因

	

APPROVE_WITH_CONDITIONS




Margolis venue 核定

	

必须区分发表版本




R13 Agarwal 同步

	

改为必修




P5 事务化整改

	

CONDITIONAL GO




P6 正式收口

	

尚未授权

P4 的总体治理方向符合上一轮裁决：不删除原始引用、不静默改写历史、不自动继承证据资格、不因为论文依据修订而改变历史实验事实。

尤其是 P3 v2 的结果：

33

条已审查 claims

 SUPPORTED

25 / 33（75.76%）

 PARTIAL

7 / 33（21.21%）

UNSUPPORTED

0 / 33

UNVERIFIABLE

1 / 33（3.03%）

这表明现阶段的主要缺陷是论断边界、元数据精度和证据粒度，而不是大规模清除论文引用。

但是，本轮独立核查发现 T11 存在新的确定性问题，T08 也存在潜在的跨出版物证据混用风险。 如果按当前计划直接执行，P5 可能引入新的引用错误。

审查边界：我检索了可访问的文件库，未找到你指定的三个 P4 原始文件。本轮以你提供的完整决策摘要为评审依据，并独立查询关键论文的公开出版记录。因此属于计划级授权，不是对 147 行计划全文、两个 JSON 伴生件或实际依赖闭包的验收。

一、A：新增缺陷与遗漏项

本轮提出 8 个新问题，编号 R7-P4-01 至 R7-P4-08。其中 P0 为执行前必须落实的阻断项，P1 为限定整改项。

编号

	

优先级

	

问题

	

处置阶段




R7-P4-01

	

P0

	

T11 将真实标题变体误当成错误

	

P5 前




R7-P4-02

	

P0

	

T05/T06 DOI 权威性与出版物身份绑定

	

P5a




R7-P4-03

	

P1

	

付费墙与全文不可得混淆

	

P5b/c




R7-P4-04

	

P0

	

T13 本地证据归因必须拆分 claim

	

P5b




R7-P4-05

	

P0

	

T16 合并引用可能造成证据关系丢失

	

P5a




R7-P4-06

	

P0

	

下游依赖传播缺少机器级闭包证明

	

P5 前冻结规则




R7-P4-07

	

P0

	

SQLite 与文件之间的事务原子性

	

P5 前




R7-P4-08

	

P0

	

P3 缺陷与 P5 修复结果缺少守恒对账

	

P5 验收

R7-P4-01：T11 不得直接将 Gaming 改为 Hacking
当前方案 FAIL

这是本轮最明确的新发现。

我分别核查了 arXiv 与 NeurIPS 官方出版记录。

数据源

	

官方记录标题




arXiv:2209.13085

	

Defining and Characterizing Reward Hacking




NeurIPS 2022 官方论文条目

	

Defining and Characterizing Reward Gaming

原始来源：

arXiv 官方记录

NeurIPS 2022 官方论文条目

两份官方记录均对应 Skalse 等四位作者的研究。
arXiv
+1

这意味着原来的 Gaming 不一定是错误，而是权威来源之间的真实标题差异。

这恰好属于上一轮冻结的 VARIANT 判据。

T11 修改为：

YAML
work_id: skalse2022
identity_status: VARIANT

manifestations:
  - source: arxiv
    identifier: "2209.13085"
    title: "Defining and Characterizing Reward Hacking"

  - source: neurips_proceedings
    venue: "NeurIPS 2022"
    doi: "10.52202/068431-0687"
    title: "Defining and Characterizing Reward Gaming"

repair_action: RECONCILE_TITLE_VARIANTS

上述 schema 仅为逻辑示例，沿用现有表结构即可。

若 KB 引用 NeurIPS 官方条目，应允许 Gaming；若明确引用 arXiv，则使用该版本登记的 Hacking。不要把标题来源混为一谈。

T11 应从“纠正错误标题”改成“登记权威标题变体与版本关系”。

建议将它追加为永久回归测试 NC13_AUTHORIZED_TITLE_VARIANT。

R7-P4-02：T05/T06 不能仅以 K26 笔记为 DOI 修复权威

你计划从 K26 的第 253–254 行提取正确 DOI，同步 inventory。

同步动作没有问题，但 K26 是待审计知识库的一部分，不是独立出版证据。

独立查询结果如下：

条目

	

外部核查结果




DeMillo 1978

	

10.1109/C-M.1978.218136




Prechelt 1998，书籍章节

	

10.1007/3-540-49430-8_3




Prechelt 1998，期刊论文

	

10.1016/S0893-6080(98)00010-0




Prechelt 1998，书籍章节的 KIT 存档

	

10.5445/IR/7498

DeMillo 的 DOI 可由 IEEE 官方条目确认。
IEEE Xplore
 Prechelt 的书籍章节、期刊论文和机构存档具有不同的登记信息。
CoLab
+2

这里尤其需要防止 同作者、同年份、同主题，但实际出版物不同 的误合并。

T06 必须先确定 K26 引用的是：

Early Stopping — But When?，书籍章节；

还是 Automatic Early Stopping Using Cross Validation: Quantifying the Criteria，期刊论文。

不能仅因为二者都讨论 early stopping，就混用 DOI 和正文证据。

验收条件： K26 中的 DOI 可以作为候选修正值，但必须绑定权威 registry 证据后才允许写回 inventory。

R7-P4-03：付费墙不等于全文不可获得

本次查询发现，你列出的三个付费墙条目中，至少有两个值得进行一次低成本的合法全文补救检索。

文献

	

补充发现

	

建议




DeMillo 1978

	

高校教学网站存在论文副本

	

检查来源及使用许可




Prechelt 1998

	

KIT 机构知识库提供章节 PDF 下载入口

	

优先尝试机构存档




Gaits 2025

	

T&F 存在论文登记及 PDF 入口，但摘要页面本次无法正常访问

	

仍允许非准入




Pratt 2006

	

作者网站存在论文 PDF 入口

	

可选择补充取证

相关入口：

DeMillo：Purdue 机构论文记录

DeMillo：UFSC 高校教学资料

Prechelt：KIT 官方机构知识库

Pratt：作者研究页面

Gaits：T&F 官方论文记录

这些入口有公开索引支持，但本轮没有完成全文版本和内容的逐页核验，也不保证每个下载入口均可正常访问。
CERIAS : Purdue University
+4

因此不要求重新启动大规模文献研究，仅建议每篇增加一次有明确预算上限的合法全文查询。建议上限 5 分钟/篇，失败就执行降级策略。

另外，T07 的新措辞仍然不够准确。

原计划：

测试数据选择须覆盖耦合效应。

这句话把 coupling effect 表述成一种必须覆盖的测试对象，而该论文讨论的是耦合效应在测试数据选择中的作用。IEEE 摘要明确将其作为减少测试工作量的依据之一。
IEEE Xplore

建议改为：

DeMillo 等讨论了测试数据选择中的耦合效应，并将其作为降低测试工作量的理论依据之一。

DuckBench 中如何设计负对照和扰动测试，应另列为本地方法论迁移，不直接冒充该论文的结论。

T08 同理。如果未取得章节全文，就将 claim 收敛到“利用验证表现检测过拟合并决定提前停止训练”，不以“canonical 级常识”替代针对该出版物的实际证据。

R7-P4-04：T13 必须拆分两个不同来源的 claim

ReLoco 的状态机表述改引本地实验记录，方向正确，但不能简单替换引用链接。

应拆为两个独立事实对象：

Claim A · 外部文献事实

ReLoco 通过行为条件化运动先验统一移动与跌倒恢复等行为。

证据：ReLoco 对应论文版本；保留论文原文定位。
研究启发，不构成实现继承

Claim B · DuckBench 本地实现或实验事实

R29/a6 采用了具体的状态机设计，或实验记录显示了相应行为。

证据：本地代码、配置、run notes、原始实验日志。

两者之间最多先建立：

YAML
relation: inspired_by
causal_attribution: UNESTABLISHED
implementation_equivalence: UNVERIFIED

如果 R29/a6 的状态机实际由程序实现，应绑定代码版本、配置和对应运行记录。如果只是 run notes 中记录的行为解释，则只能认定为观察或设计说明。

本地实验可以证明本地实现做了什么，但不能证明 ReLoco 原论文也采用了相同实现。

T13 的新 claim 中，行走、奔跑、起身、跌倒后命令恢复等并列成分，也要分别检查其是否得到所引用论文版本的明确支持。

R7-P4-05：T16 不得因合并引用而丢失 RMA/Lee 的隐含论断

我同意暂不为 RMA、Lee 新增独立文献条目，但必须满足一个前提：

原混写串仅包含混乱的书目信息，不存在需要 RMA 或 Lee 原论文独立支撑的 claim。

需要检查原文是否把以下技术机制全部归因给 Margolis 2022：

在线系统辨识；

自适应控制或 RMA；

高速运动训练；

sim-to-real；

地形适应。

如果其中某项实际上来自 Margolis 论文引用的前序研究，只允许表述为 Margolis 使用或继承的机制，不应宣称 Margolis 首次提出该机制。

RSS 2022 官方摘要确实将在线系统辨识描述为沿用前序研究的组件。
Online Proceedings

T16 应新增：

YAML
precondition:
  mixed_reference_claim_review: PASS
  lost_evidence_edges: 0
  unresolved_attribution: 0

如果存在独立论断，选择收敛措辞或者增加有据可查的原始来源，而不是为了维持条目数量而删除证据关系。

R7-P4-06：R7-G07 必须证明下游依赖闭包

你已经列出了六组主要下游消费路径，这很好。但目前仍然是已知依赖清单，不足以证明所有依赖均已覆盖。

建议至少扫描以下范围：

消费对象

	

必须检查的内容




Markdown 笔记

	

论文简称、作者年份、DOI、arXiv ID、旧 claim




SQLite

	

work、citation、claim、decision 关联记录




JSONL / TSV

	

事实事件、历史裁决、实验假设




Python 校验脚本

	

硬编码 DOI、标题断言、测试夹具




Agent skills / prompts

	

固化的研究结论与理论依据




搜索索引及摘要缓存（若存在）

	

是否仍召回已失效论断




当前实验计划

	

是否仍以修订前 claim 作为启动依据




历史冠军线及冻结裁决

	

理论依据是否修订，历史结果是否保持

尤其是以下三个消费链，应提高审查级别：

消费链

	

必须复核




K39 → Saucer a6 冠军线

	

理论解释是否仍成立




K40 → decisions.tsv:18,21

	

best-half 指标决策是否受到错误文献解释影响




RESEARCH-01 → H-S2/H-W2

	

假设是否仍具备独立本地证据

其中 Agarwal 2021 即便完成 venue 修复，也不能自动证明 best-half 指标具有统计稳健性。论文强调的是有限运行次数下评估的不确定性。
NeurIPS Proceedings

下游影响应分级，不宜全部使用同一句“理论依据已修订”。

影响级别

	

处置




I0：纯元数据

	

同步引用，不影响结论




I1：解释性背景

	

标记理论依据修订




I2：研究假设依据

	

重新评估假设的证据资格




I3：执行或决策依据

	

暂停依赖该 claim 的新决策，必要时定向复审

这不是要求重开所有历史裁决，而是防止已经撤销的论文论断继续通过旧决策进入新实验。

G07 验收应明确要求 unresolved_dependency_count = 0，并记录扫描范围、排除规则、匹配方法和残余风险。

R7-P4-07：事务化整改必须解决跨存储原子性

这是本轮最重要的工程门禁。

SQLite 的事务不能天然覆盖 Markdown、JSONL、TSV 和索引文件。如果 P5 更新了数据库，但写入笔记时发生异常，就可能产生不一致的知识库状态。

建议采用暂存、校验、发布机制：

冻结当前 KB 版本、原始哈希及回滚清单。
在 staging 环境执行全部计划内修改。
完成身份核验、claim 重验、依赖传播和 strict lint。
通过固定缓存离线重放及跨存储一致性检查。
统一发布新版本，切换 Agent 有效读取入口。

任意步骤失败：停止发布，保留旧版本有效读取入口，记录失败事件。

不强制引入新的事务管理框架。可以复用现有 Git worktree、SQLite 备份、暂存目录和版本清单。

但是必须满足：

YAML
auto_apply: false
apply_requires_approved_plan_hash: true
publish_requires_all_gates: true
partial_publish_allowed: false
rollback_test_required: true

另外，原计划所有事务统一使用 relation_type=corrected_to，不够准确。

至少区分：

操作

	

应有的关系或事件




DOI、venue 纠正

	

corrected_to




权威标题变体登记

	

title_variant_registered




claim 措辞收敛

	

claim_revised




证据来源拆分

	

evidence_rebound




Gaits 维持非准入

	

eligibility_denied

可以继续复用 citation_revisions 表和现有字段，不要求重构 schema；但事件类型不得混淆。

R7-P4-08：必须建立 P3 → P5 缺陷守恒对账

根据你提供的摘要，七个 PARTIAL 可以对应到：

P3 缺陷

	

修复事务




DeMillo

	

T07




Prechelt

	

T08




Papadopoulos

	

T09




Pratt

	

T10




Ascend

	

T12




ReLoco

	

T13




VelocityTrack

	

T17




Gaits（UNVERIFIABLE）

	

T18

从数量上看，7 个 PARTIAL + 1 个 UNVERIFIABLE 均有对应修复事务，没有明显遗漏。

但这只是摘要层面的数量对账，还必须完成稳定 ID 对账。

需要提供：

Plain text
P3 claim_id
→ P3 claim_hash
→ defect_id
→ repair_transaction_id
→ new_claim_hash
→ semantic_review_event_id
→ final_status
→ decision_eligible

T13 如果拆分为两个 claim，总数可能由 33 增加到 34；这是正常的结构变化，不能为了维持原来的统计口径而强行合并。

验收条件应是所有原始缺陷均有明确归宿，而不是机械地要求最终达到 33/33 SUPPORTED。

二、B：四个开放审核点逐一裁决

审核点

	

裁决

	

限定条件




1. 付费墙默认降级

	

APPROVE_WITH_CONDITIONS

	

先尝试一次合法机构存档检索




2. ReLoco 改引本地实验

	

APPROVE_WITH_CONDITIONS

	

必须拆分外部与本地 claim




3. Margolis venue 执行时核定

	

APPROVE_WITH_CHANGES

	

现在已经可以明确两个发表版本




4. R13 Agarwal 可选同步

	

REJECT_OPTIONAL

	

改为必修

Q1：付费墙处理

批准不强行取证，不要求购买全文，也不允许绕过付费墙。

但应区分：

ABSTRACT_ONLY：摘要可用，claim 限定在摘要证据范围；

FULLTEXT_UNAVAILABLE：全文不可得；

IDENTITY_ONLY：仅确认论文身份；

UNVERIFIABLE：具体 claim 暂时无法核验。

这些可以映射为现有状态加 reason code，不必新增大量枚举。

对于 T18，即便 DOI 精确匹配、标题相关，也不能提升 H-S2 的证据资格。

允许研究者从未验证文献获得灵感，但不允许 Agent 把这种灵感消费为已验证研究事实。

Q2：ReLoco 本地归因

接受，但按 R7-P4-04 拆分。

不得用本地 R29/a6 的运行成功去反向验证 ReLoco 原论文的状态机结构，也不得将本地冠军成绩归因于未经消融验证的文献机制。

Q3：Margolis venue

本轮已经查到两个明确的官方发表记录，不必将 RSS 与 IJRR 当作互相排斥的候选。

字段

	

会议版本

	

期刊版本




标题

	

Rapid Locomotion via Reinforcement Learning

	

Rapid locomotion via reinforcement learning




Venue

	

Robotics: Science and Systems XVIII

	

The International Journal of Robotics Research




年份

	

2022

	

2024




DOI

	

10.15607/RSS.2022.XVIII.022

	

10.1177/02783649231224053

来源：RSS 官方论文集；IJRR 官方出版记录。
Online Proceedings
+2

T16 默认保留 RSS 2022 为当前引用版本，前提是原 claim 对应 2022 年的论文内容。IJRR 2024 可以作为关联发表版本登记。

不能将 2024 年期刊版本中的新增实验结果，直接用来验证只绑定 2022 年版本的 claim。

Q4：R13 Agarwal 同步

改为必修。

NeurIPS 官方论文集确认了正式发表信息，作者博客也明确说明自身是该论文的总结。
proceedings.neurips.cc
+1

如果 K40 与 R13 引用同一个规范 work，那么两处元数据应来自同一个权威记录。

T15 不能再作为可选项。若 R13 属于冻结的历史笔记，采用追加勘误或生成修订视图的方式，不修改历史原始文件。

三、14 个修复事务逐项授权

事务

	

裁决

	

执行要求




T05

	

CONDITIONAL GO

	

IEEE DOI 外部锚定




T06

	

CONDITIONAL GO

	

区分 Prechelt 两种出版物




T07

	

REVISE

	

修改 coupling effect 措辞




T08

	

REVISE

	

去除无直接证据的 canonical 推断




T09

	

CONDITIONAL GO

	

不以“隐含力矩”替代实际证据




T10

	

CONDITIONAL GO

	

收敛到明确支持的 capture point 与迈步恢复




T11

	

REVISE

	

改为标题变体登记




T12

	

CONDITIONAL GO

	

核验奖励公式及权重语义




T13

	

REVISE

	

拆分 claim 与证据归因




T14

	

GO

	

K40 正式 venue 修复




T15

	

REQUIRED GO

	

R13 同步整改




T16

	

CONDITIONAL GO

	

版本区分、原混写串证据闭包




T17

	

CONDITIONAL GO

	

逐项验证速度、平滑、对称三个成分




T18

	

CONDITIONAL GO

	

全文不足时保持非准入

其中 T09 建议优先收敛为“Force-Angle 方法评价倾覆稳定裕度，并考虑质心高度变化”，该内容有正式出版摘要支持。
Taylor & Francis Online

T12 需要特别注意：即使论文确实出现 0.1 和 0.9 两个系数，也必须核对它们是否代表同一奖励公式中的速度与模仿项，以及两项是否经过归一化。

奖励系数为 0.1/0.9，并不必然等价于实际奖励贡献为 10%/90%。 这项不能仅靠全文关键词匹配通过。本轮尚未独立确认 Ascend 的具体论文及奖励公式，因此不授予任何数值核验结论。

四、C：P5 批次顺序与执行门禁

原先 P5a → P5b → P5c 的大方向保留，但应增加一个轻量级前置批次，并将全文取证安排在相关 claim 最终定稿之前。

P5.0

修订计划及冻结基线

落实八项新问题；生成 plan hash、旧 KB 快照、依赖扫描范围及回滚清单。

禁止写入正式 KB

P5a

元数据与版本修复

T05、T06、T11、T14、T15、T16

G02 / G03 / G06

P5c

限时全文补救取证

T12、T18，及 T07/T08/T10 可选的合法全文补救。

G02 / G04；失败按既定降级策略处理

P5b

Claim 修订及语义复审

根据已冻结证据集完成七项 PARTIAL 修复及 T18 最终资格判定。

G04 / G05 / G06

P5d

全量依赖传播及暂存验收

Strict lint、固定缓存重放、缺陷守恒对账、负对照、回滚测试。

G00–G09 全量回归

统一发布

所有强制门禁通过后，切换 KB 有效版本，提交 P5 执行结果供 P6 复审。

调整后的顺序：

P5.0 → P5a → P5c → P5b → P5d → Publish

P5c 可以与 P5a 并行取证，但不能在相关证据尚未冻结时提前定稿 claim。

五、P5 新增验收门禁

上一轮的 R7-G00–G09 全部保留。本轮新增六个子门禁，不替换原有门禁。

Gate

	

验收条件




G03a VERSION_BINDING

	

所有修改引用均绑定明确的论文发表版本




G05a CLAIM_CONSERVATION

	

P3 八个缺陷全部完成 ID 级处置对账




G06a APPROVED_DIFF

	

实际修改均在批准的 plan 范围内




G07a DEPENDENCY_CLOSURE

	

无未处置下游依赖




G08a ATOMIC_PUBLISH

	

跨存储不一致及中途失败不会污染正式 KB




G08b HISTORICAL_IMMUTABILITY

	

原始实验事实及冻结历史材料未被改写

建议新增以下负对照测试。

ID

	

注入问题

	

预期结果




NC13

	

Skalse 两个官方标题变体

	

VARIANT，不得误报错误实体




NC14

	

Prechelt 章节使用期刊论文 DOI

	

版本身份检查拒绝




NC15

	

本地日志被用于证明外部论文实现

	

归因检查拒绝




NC16

	

R13 保留旧 venue，而 K40 已修复

	

Strict lint FAIL




NC17

	

数据库修改成功后文件写入异常

	

正式版本不变




NC18

	

Agent 检索 Gaits 未验证 claim

	

不进入有效决策证据




NC19

	

旧 claim 仍存在于摘要或索引缓存

	

依赖传播门禁 FAIL




NC20

	

计划批准后修改未授权事务内容

	

Plan hash 检查 FAIL

固定缓存离线重放，应比较确定性的核验结果、证据引用、状态和哈希；新运行产生的执行时间戳不应被误当成算法结果不一致。

六、P5 执行后必须交付的材料

不要求新建一套独立工具，只需在已有 kb/r7/ 目录补足以下材料：

Plain text
kb/r7/
├── R7-P4-repair-plan.md
├── R7-P4-review-errata.md
├── correction-plan.json
├── dependency-impact-report.json
├── p5-preflight.json
├── p5-transaction-results.jsonl
├── p5-claim-reconciliation.json
├── p5-dependency-closure.json
├── p5-negative-controls.json
├── p5-rollback-test.json
├── R7-P5-ACCEPTANCE.json
└── SHA256SUMS

最终 R7-P5-ACCEPTANCE.json 至少报告：

YAML
# 以下为目标验收条件，不是本轮实测结果。

approved_plan_hash_verified: true
transactions_accounted: 14
unresolved_p3_defects: 0
unresolved_identity_mismatches: 0
unresolved_dependencies: 0
unreviewed_changed_claims: 0
ineligible_claims_in_decision_path: 0
unauthorized_mutations: 0

strict_lint: PASS
offline_replay: PASS
negative_controls: PASS
rollback_test: PASS
historical_fact_integrity: PASS

unresolved_p3_defects: 0 不意味着 Gaits 必须得到全文。明确维持非准入，同样属于完成缺陷处置。

T18 若最终无法获取全文，应保留其 UNVERIFIABLE 语义状态，而不是为了让报表好看改成 SUPPORTED。

七、最终裁决
R7-P4 REVIEW DECISION

APPROVE_WITH_CONDITIONS

授权事项

	

状态




P4 修复计划定向修订

	

GO




P5.0 前置检查

	

GO




P5a/b/c/d 正式执行

	

条件式 GO




T11 原方案直接执行

	

NO-GO




T13 简单替换证据来源

	

NO-GO




T15 作为可选事项

	

NO-GO




正式 KB 部分发布

	

PROHIBITED




全部验收门禁通过后统一发布

	

GO




R7 最终关闭

	

OPEN

不要求重新进行 P0–P3 全量审计，也不要求重新评审三层存储架构。

将本轮八项问题落实到 P4 勘误与机读修复计划中，完成 P5.0 后，即可按修订后的顺序进入 P5，无需再为同一份计划单独发起一轮审批。若实际执行中发现超出当前修复范围的新缺陷，则暂停对应事务，另行提交定向评审。

本次 T11 的发现具有长期治理价值：一个引用可以同时具有两个真实、权威但不完全一致的标题。如果校验器只允许唯一字符串作为真值，反而可能把正确知识修复成错误知识。

因此，我建议将下面这条补充为 DuckBench KB 的永久治理原则：

真实性不是字符串的一致性；一致性必须建立在实体、版本、来源与论断的对应关系上。

P5 可以有条件开工。下一次送审应当是实际执行结果及验收证据，而不是再次提交方法论方案。
