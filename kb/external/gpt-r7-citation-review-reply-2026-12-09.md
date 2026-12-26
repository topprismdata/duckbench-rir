我会把这轮评审分成引用身份核验、KC 架构取舍、错误引用处置和 claim 级证据门禁，并抽查你列出的高风险条目。





# DuckBench KB · KC 评估与第 7 轮引用核对评审

<card gap={2}>
  <row align="center">
    <title size="xl">APPROVE_WITH_CONDITIONS</title>
    <badge color="warning">有条件批准</badge>
  </row>
  <text color="secondary" size="sm">评审范围：引用治理、证据可信度、知识库架构与修复机制</text>
  <divider/>
  | 评审事项 | 裁决 |
  |---|---|
  | A. 第 7 轮核对方法 | 有条件批准，须补身份冲突判据 |
  | B. KC 吸收纪律、不采用工具 | **APPROVE** |
  | C. 高风险引用处置 | 不批准直接删除 |
  | D. Claim 级语义核验 | 必须纳入本轮审计 |
  | KB 三层存储架构 | 维持冻结 |
  | 正式审计启动 | 完成协议修订后 GO |
</card>

你的总体方向正确。不过，本次独立查询发现了一个非常重要的反例：**你怀疑可能是 GPT 捏造的四个 arXiv ID，实际上均能在 arXiv 官方网站找到对应论文，而且标题与所述主题一致。**

这不仅改变了对 K40 的判断，也直接证明第 7 轮核对协议需要修改：不能将 API 查询失败、索引缺失或者编号看起来可疑，直接等同于论文不存在。

## 一、六条高风险引用的独立核对

我直接检查了 arXiv 官方论文页面，以及 ICML、NeurIPS 官方论文集，而非仅依赖搜索引擎摘要。

| 引用 | 官方查询结果 | 初步裁决 |
|---|---|---|
| 2601.10365 | FastStair，2026-01-15 | <text color="success" weight="medium">存在、标题匹配</text> |
| 2605.09944 | Explicit Stair Geometry Conditioning，2026-05-11 | <text color="success" weight="medium">存在、标题匹配</text> |
| 2510.12346 | PolygMap，2025-10-14 | <text color="success" weight="medium">存在、标题匹配</text> |
| 2611.23916 | ReLoco，2026-11-18 | <text color="success" weight="medium">存在、标题匹配</text> |
| To the Max | ICML 2024，PMLR 235 | <text color="success" weight="medium">存在、作者匹配</text> |
| Agarwal 2021 | NeurIPS 2021 | <text color="warning" weight="medium">论文真实，venue 错误</text> |

### 1. K40 四篇论文

<box gap={3}>
  <row align="start">
    <col gap={1}>
      **FastStair: Learning to Run Up Stairs with Humanoid Robots**

      <caption>Yan Liu et al. · 2026 · arXiv:2601.10365</caption>
      采用规划器引导的多阶段强化学习、速度专精策略和 LoRA 融合，兼顾快速上楼与稳定性。
      <text size="sm"><Link url="https://arxiv.org/abs/2601.10365">arXiv 官方原文</Link> <Cite ref="turn463496view0"/></text>
    </col>
  </row>
  <divider/>
  <row align="start">
    <col gap={1}>
      **Explicit Stair Geometry Conditioning for Robust Humanoid Locomotion**

      <caption>Jianguo Zhang et al. · 2026 · arXiv:2605.09944</caption>
      以台阶高度、深度及相对航向角等显式几何参数作为 PPO 策略的条件输入。
      <text size="sm"><Link url="https://arxiv.org/abs/2605.09944">arXiv 官方原文</Link> <Cite ref="turn463496view1"/></text>
    </col>
  </row>
  <divider/>
  <row align="start">
    <col gap={1}>
      **PolygMap: A Perceptive Locomotion Framework for Humanoid Robot Stair Climbing**

      <caption>Bingquan Li et al. · 2025 · arXiv:2510.12346</caption>
      采用多传感器融合、楼梯多边形平面地图和落脚点规划。v1 发布于 2025-10-14，v2 更新于 2026-07-29，官方页面注明被 ICRA 2026 接收。
      <text size="sm"><Link url="https://arxiv.org/abs/2510.12346">arXiv 官方原文</Link> <Cite ref="turn463496view2"/></text>
    </col>
  </row>
  <divider/>
  <row align="start">
    <col gap={1}>
      **ReLoco: Unified Humanoid Locomotion and Fall Recovery via Behavior-Conditioned Motion Priors**

      <caption>Lequn Fu et al. · 2026 · arXiv:2611.23916</caption>
      通过行为条件化运动先验，在统一策略中实现移动、跌倒恢复及恢复后的指令跟踪。官方页面显示其 DataCite DOI 尚待注册。
      <text size="sm"><Link url="https://arxiv.org/abs/2611.23916">arXiv 官方原文</Link> <Cite ref="turn463496view3"/></text>
    </col>
  </row>
</box>

尤其是 `2510.12346`，编号看起来像人工顺序构造，但它确实有对应论文。需要区分的是，**论文首次发布于 2025 年，而非 2026 年**；2026 年是其修订和会议接收年份。

ReLoco 也提供了一个很好的负向测试场景：即便 DOI 注册查询失败，其 arXiv 记录仍然真实存在。

### 2. To the Max：并非虚构论文

ICML 官方论文集确认了这篇论文的身份。<Cite refs={["turn734218search0","turn734218academia48"]}/>

建议规范为：

```yaml
title: "To the Max: Reinventing Reward in Reinforcement Learning"
authors:
  - Grigorii Veviurko
  - Wendelin Böhmer
  - Mathijs de Weerdt
year: 2024
venue: ICML
series: Proceedings of Machine Learning Research
volume: 235
pages: 49455-49470
arxiv_id: "2402.01361"
```

### 3. Agarwal 2021：元数据错误，而非引用捏造

正确论文为 *Deep Reinforcement Learning at the Edge of the Statistical Precipice*，正式发表于 NeurIPS 2021，arXiv ID 为 `2108.13264`。

`psc-g.github.io` 是作者的个人网站，相关页面明确说明其为论文的博客解读。<Cite refs={["turn734218search5","turn734218search3","turn734218academia55"]}/>

因此应修复 `venue`，保留博客链接作为辅助资料，而不是删除整篇论文引用。

**本次抽查的六条引用均有真实论文实体支撑。** 但目前没有看到 K39/K40 的完整引用原文及关联 claims，因此不能宣称六条引用已经通过完整字段核验、语义核验，更不能替代全部 46 条引用的正式机器审计。

---

## 二、A：第 7 轮核对方案的方法论整改

现有方案存在五个需要修订的地方。其中最重要的是：**论文实体存在、引用身份正确、论文支持论断，是三个不同的命题。**

### A1. Registry 选择：增加 DataCite 和官方会议论文集

原有四个 registry 不具有相同的覆盖范围，不能采取简单多数投票。

| 数据源 | 定位 | 核验优先级 |
|---|---|---|
| arXiv API | 预印本身份核验 | P0 |
| arXiv 官方 abs 页面 | API 异常时的直接核验 | P0 |
| PMLR / NeurIPS / OpenReview / IEEE / ACM | 正式发表信息 | P0 |
| DataCite | arXiv DOI 等标识符 | P0 |
| Crossref | 正式出版 DOI 与元数据 | P0 |
| DBLP | 计算机科学会议及作者交叉核验 | P1 |
| Semantic Scholar | 候选发现、身份交叉核验 | P1 |
| OpenAlex | 补充发现、引用关系 | P2 |
| PubMed | 生物医学相关论文 | 按领域启用 |
| Web Search | 疑难引用的补救性检索 | Fallback |

arXiv DOI 由 DataCite 注册；Crossref 提供 DOI 注册机构查询接口，并不意味着其元数据接口覆盖全部 DOI。<Cite refs={["turn393998search0","turn393998search2","turn463496view0"]}/>

对于 DuckBench 这种强化学习和机器人研究知识库，我建议提升 DBLP、PMLR、OpenReview 的优先级，降低 PubMed 的优先级。

**不要求每篇论文被所有 registry 收录，也不将多个共享上游数据的聚合平台视为独立证据。**

### A2. 三态保留，但必须增加身份匹配维度

KC 的三态纪律值得保留，但目前的三个枚举不足以直接表达所有情况。

我不建议简单扩充为越来越多的单层状态，而建议进行正交分解。

<box border radius="lg" padding={3} gap={3}>
  <title size="md">引用可信度的四维状态模型</title>
  <box background="surface-secondary" radius="md" padding={3}>
    **L1 · 实体存在性**

    <row wrap="wrap">
      <badge color="success">VERIFIED</badge>
      <badge color="danger">NOT_FOUND</badge>
      <badge>BLOCKED</badge>
    </row>
    <caption>论文标识符或论文实体能否获得权威证据</caption>
  </box>
  <box background="surface-secondary" radius="md" padding={3}>
    **L2 · 引用身份一致性**

    <row wrap="wrap">
      <badge>EXACT</badge>
      <badge>VARIANT</badge>
      <badge>MISMATCH</badge>
      <badge>AMBIGUOUS</badge>
    </row>
    <caption>标题、作者、版本、年份、venue 与原引用是否一致</caption>
  </box>
  <box background="surface-secondary" radius="md" padding={3}>
    **L3 · Claim 语义支持性**

    <row wrap="wrap">
      <badge>DIRECT</badge>
      <badge>PARTIAL</badge>
      <badge>INDIRECT</badge>
      <badge>UNSUPPORTED</badge>
      <badge>CONTRADICTED</badge>
      <badge>UNASSESSED</badge>
    </row>
    <caption>论文是否真正支持 KB 中的具体论断</caption>
  </box>
  <box background="surface-secondary" radius="md" padding={3}>
    **L4 · 证据时效性**

    <row wrap="wrap">
      <badge>FRESH</badge>
      <badge>STALE</badge>
    </row>
    <caption>验证是否仍适用于当前引用及 claim 的内容版本</caption>
  </box>
  <svg viewBox="0 0 320 55" width="100%" height="55px">
    <path d="M160 2 V20 M155 15 L160 20 L165 15" fill="none" stroke="currentColor" strokeWidth="1.5"/>
    <rect x="60" y="25" width="200" height="28" rx="6" fill="#64748b" fillOpacity=".13" stroke="#64748b"/>
    <text x="160" y="43" textAnchor="middle" fontSize="12" fontWeight="600" fill="currentColor">派生：决策证据准入状态</text>
  </svg>
</box>

例如，如果某个 arXiv ID 实际对应一篇量子物理论文，而 KB 将其描述为机器人强化学习论文，那么：

```yaml
existence_status: VERIFIED
identity_status: MISMATCH
semantic_status: UNASSESSED
decision_eligible: false
reason: IDENTIFIER_POINTS_TO_DIFFERENT_WORK
```

这不是 NOT_FOUND。它是一个比查询不到更明确的错误：**引用标识符指向了错误实体。**

### A3. 标题匹配不能仅依赖字符串相似度

建议冻结以下规则：

| 情况 | 裁决 |
|---|---|
| ID、规范化标题、作者、版本及发表信息一致 | EXACT |
| 大小写、标点、Unicode、作者缩写差异 | VARIANT |
| 预印本与正式发表标题不同，有权威关联证据 | VARIANT |
| 作者顺序随论文版本改变，有版本证据 | VARIANT |
| ID 正确但 venue 或年份字段错误 | MISMATCH，元数据级 |
| ID 指向另一篇不同论文 | MISMATCH，实体级 |
| 仅标题相似，无法确认作者与标识符 | AMBIGUOUS |

字符串预处理可以使用 Unicode NFKC、casefold、空白规范化和标点处理。

模糊匹配只应用于**发现候选论文**，不得直接用于最终确认。即便标题相似度达到 99%，也不能自动忽略作者或标识符冲突。

PolygMap 就适合作为版本变化测试夹具，因为官方页面存在两个版本，作者顺序也需要按具体版本核对。

### A4. NOT_FOUND 的判定必须有完整协议

建议将查询级状态和论文级聚合状态分开。

| 查询结果 | 查询级状态 |
|---|---|
| 返回合法且匹配的论文记录 | HIT |
| 返回合法响应，但无匹配记录 | MISS |
| HTTP 429、403、503、超时 | BLOCKED |
| HTTP 200，但响应是验证码或错误页面 | BLOCKED |
| 返回数据解析失败 | BLOCKED |
| Registry 不覆盖该类论文 | NOT_APPLICABLE |
| 查询参数或标识符格式错误 | INVALID_QUERY |

arXiv API 本身存在错误类型和 Atom 响应格式要求，因此不能只根据 HTTP 状态码判断是否查询成功。<Cite ref="turn393998search12"/>

论文级 NOT_FOUND 必须满足：

- 标识符格式检查通过；
- 适用的权威数据源正常返回；
- 已完成精确 ID、标题、作者组合检索；
- 对高风险条目完成官方页面和 Web 补救检索；
- 不存在尚未解决的关键查询阻塞；
- 全部检索范围与否定证据均已留档。

NOT_FOUND 的准确含义是：**在规定的检索范围和核验协议下未找到该论文，而不是已经证明这篇论文不存在。**

### A5. 46 条引用应当先区分实体数与出现次数

如果 Agarwal 2021 被 8 篇实验笔记引用，它只需要一个规范论文实体，但需要 8 个独立的引用位置及相应的 claim 核验记录。

建议分开统计：

| 统计口径 | 含义 |
|---|---|
| `work_count` | 去重后的论文实体数 |
| `citation_occurrence_count` | 引用出现次数 |
| `claim_link_count` | 论文与具体论断的关联次数 |
| `verification_event_count` | 实际发生的核验事件数 |

不能因为论文实体完成了核验，就自动宣告所有引用该论文的实验笔记通过审计。

---

## 三、B：KC「吸收纪律、不采用工具」正式批准

我查阅了 Knowledge Compiler 的官方仓库、README 和版本发布说明。你关注的验证时效、严格校验、事实纠正、弃用链及原始证据保护机制均有对应实现或规范说明。<Cite refs={["turn734218search6","turn734218search8","turn393998search1","turn393998search4"]}/>

不过，本次是文档级评估，没有对你指定的 v1.3.2 commit 进行源码执行测试，因此不授予 KC 工具级生产验收结论。

### B1. KC 与 DuckBench KB 的架构区别

| 维度 | Knowledge Compiler | DuckBench KB |
|---|---|---|
| 权威知识组织 | Markdown Wiki | SQLite 结构化事实 |
| 原始输入 | raw/ | 原始日志、实验记录、证据 |
| 知识消费 | Wiki 检索与链接 | SQL、JSONL、Markdown |
| 一致性治理 | vault-lint | 约束、事务、审计脚本 |
| 更新机制 | 笔记与链接修订 | 事实事件与派生视图 |
| 可视化 | WebGL 图谱 | 非核心需求 |
| 实验数值与配对统计 | 非核心专用能力 | 核心能力 |

KC 并非技术上不能与 SQLite 共存，但如果引入它作为第二个可编辑的事实权威层，就会增加同步、冲突解决及溯源成本。

结合此前冻结的三层存储方向，以及 DuckBench 对实验事实、配对结果、失败签名和门禁裁决的精确查询需求，我不批准重新组织成 Wiki-first 架构。

### B2. 建议吸收七项纪律

| KC 机制 | DuckBench 对应实现 | 裁决 |
|---|---|---|
| `verification freshness` | 引用及 claim 版本绑定 | ADOPT |
| `vault-lint --strict` | `kb-lint --strict` | ADOPT |
| `vault-correct` | 计划、审核、事务化修复 | ADOPT |
| `superseded_by` | 引用修订与弃用关系 | ADOPT_WITH_CHANGES |
| `raw/` 不可变证据 | 内容寻址证据缓存 | ADOPT |
| Epistemic edges | claim 与证据的类型化关系 | ADOPT |
| Markdown Wiki、3D 图谱 | 不新增权威层 | DEFER |

### B3. 建议保留的目标架构

<box border radius="lg" padding={2}>
  <svg viewBox="0 0 340 400" width="100%">
    <rect x="40" y="10" width="260" height="66" rx="8" fill="#64748b" fillOpacity=".10" stroke="#64748b"/>
    <text x="170" y="32" textAnchor="middle" fontSize="12" fontWeight="600" fill="currentColor">L0 · 原始证据层 / JSONL</text>
    <text x="170" y="49" textAnchor="middle" fontSize="10" fill="currentColor">实验日志 · Registry 响应 · 论文版本</text>
    <text x="170" y="63" textAnchor="middle" fontSize="10" fill="#64748b">Immutable / SHA-256</text>
    <path d="M170 76 V103 M165 97 L170 103 L175 97" stroke="currentColor" fill="none" strokeWidth="1.3"/>
    <rect x="40" y="103" width="260" height="91" rx="8" fill="#0d9488" fillOpacity=".09" stroke="#0d9488"/>
    <text x="170" y="123" textAnchor="middle" fontSize="12" fontWeight="600" fill="currentColor">L1 · SQLite 权威事实层</text>
    {#each ["Work / Citation / Claim","Verification / Evidence / Revision","实验数据 · 门禁 · 裁决 · 版本关系"] as item,i}
      <text x="170" y={141+i*15} textAnchor="middle" fontSize="10.5" fill="currentColor">{item}</text>
    {/each}
    <path d="M170 194 V218 M165 212 L170 218 L175 212" stroke="currentColor" fill="none" strokeWidth="1.3"/>
    <rect x="20" y="218" width="300" height="62" rx="8" fill="#d97706" fillOpacity=".07" stroke="#d97706" strokeDasharray="5 3"/>
    <text x="170" y="237" textAnchor="middle" fontSize="12" fontWeight="600" fill="currentColor">KC-inspired Governance</text>
    <text x="170" y="254" textAnchor="middle" fontSize="10.5" fill="currentColor">Strict Lint · Freshness · Correction</text>
    <text x="170" y="268" textAnchor="middle" fontSize="10" fill="currentColor">Fail-closed · Claim 准入门禁</text>
    <path d="M170 280 V304 M165 298 L170 304 L175 298" stroke="currentColor" fill="none" strokeWidth="1.3"/>
    <rect x="40" y="304" width="260" height="65" rx="8" fill="#64748b" fillOpacity=".10" stroke="#64748b"/>
    <text x="170" y="325" textAnchor="middle" fontSize="12" fontWeight="600" fill="currentColor">L2 · Markdown 知识消费层</text>
    <text x="170" y="343" textAnchor="middle" fontSize="10.5" fill="currentColor">K39 / K40 · 实验笔记 · Agent Context</text>
    <text x="170" y="357" textAnchor="middle" fontSize="10" fill="#64748b">引用事实状态来自 SQLite</text>
    <text x="170" y="390" textAnchor="middle" fontSize="10" fill="#64748b">不引入第二个可编辑的事实权威中心</text>
  </svg>
</box>

这是逻辑架构映射，不是要求对现有物理文件布局进行迁移。

KC 最值得借鉴的不是知识的组织形式，而是**知识的信任状态必须可以计算、验证和撤销**。

### B4. Freshness 机制需要比 KC 更细粒度

你提出：

```text
verified_at >= generated_at
```

作为第一层门禁，我批准。但不能将其作为唯一判据。

例如，K40 修改了一个章节标题，所有 15 篇论文并没有因此变成不存在；反过来，某个程序修改了 claim，却没有更新时间戳，原有校验就可能被绕过。

建议采用内容哈希绑定：

```text
bibliographic_fresh =
    verified_citation_hash == current_citation_hash
    AND verified_at >= citation_revision_at
    AND evidence_integrity_pass
    AND freshness_policy_pass

semantic_fresh =
    reviewed_claim_hash == current_claim_hash
    AND reviewed_paper_version == cited_paper_version
    AND reviewed_evidence_hash == current_evidence_hash
    AND freshness_policy_pass
```

这样可以实现精准失效，而不是全局失效。

| 变更行为 | 论文身份核验 | Claim 核验 |
|---|---|---|
| 修改笔记排版 | 保留 | 保留 |
| 修改论文标题或作者 | 失效 | 暂停准入 |
| 修改 claim 内容 | 保留 | 失效 |
| 修改论文引用版本 | 重验相关字段 | 重验 |
| 论文撤回 | 保留历史身份 | 暂停准入、复审 |
| 证据文件哈希变化 | 失效 | 失效 |

还需要区分 `checked_at` 与 `verified_at`。一次失败的查询可以更新 `checked_at`，但绝不能刷新上次成功核验的 `verified_at`。

---

## 四、C：错误引用的修复流程

### 不批准「API 查无记录 → NOT_FOUND → 删除」

正确的工作流应当如下：

<box border radius="lg" padding={2}>
  <svg viewBox="0 0 340 465" width="100%">
    <rect x="75" y="8" width="190" height="32" rx="6" fill="#64748b" fillOpacity=".12" stroke="#64748b"/>
    <text x="170" y="28" textAnchor="middle" fontSize="11.5" fill="currentColor">冻结原始引用与上下文</text>
    <path d="M170 40 V58" stroke="currentColor" fill="none"/>
    <rect x="75" y="58" width="190" height="32" rx="6" fill="#64748b" fillOpacity=".12" stroke="#64748b"/>
    <text x="170" y="78" textAnchor="middle" fontSize="11.5" fill="currentColor">权威标识符精确查询</text>
    <path d="M170 90 V106" stroke="currentColor"/>
    <path d="M170 106 L235 140 L170 174 L105 140 Z" fill="#64748b" fillOpacity=".06" stroke="#64748b"/>
    <text x="170" y="137" textAnchor="middle" fontSize="10.5" fill="currentColor">记录是否</text>
    <text x="170" y="151" textAnchor="middle" fontSize="10.5" fill="currentColor">匹配？</text>
    <path d="M105 140 H68 V196 M235 140 H272 V196" stroke="currentColor" fill="none"/>
    <text x="81" y="132" fontSize="10" textAnchor="middle" fill="#16a34a">是</text>
    <text x="259" y="132" fontSize="10" textAnchor="middle" fill="#d97706">否 / 不明</text>
    <rect x="5" y="196" width="126" height="42" rx="6" fill="#16a34a" fillOpacity=".08" stroke="#16a34a"/>
    <text x="68" y="213" textAnchor="middle" fontSize="10.5" fill="currentColor">身份核验</text>
    <text x="68" y="228" textAnchor="middle" fontSize="10" fill="currentColor">VERIFIED</text>
    <rect x="203" y="196" width="132" height="42" rx="6" fill="#d97706" fillOpacity=".08" stroke="#d97706"/>
    <text x="269" y="213" textAnchor="middle" fontSize="10.5" fill="currentColor">官方网页 + Web 搜索</text>
    <text x="269" y="228" textAnchor="middle" fontSize="10" fill="currentColor">补救检索</text>
    <path d="M269 238 V254" stroke="currentColor"/>
    <rect x="197" y="254" width="143" height="65" rx="6" fill="#64748b" fillOpacity=".06" stroke="#64748b"/>
    <text x="268" y="271" textAnchor="middle" fontSize="10.5" fill="currentColor">保留准确错误类型</text>
    <text x="268" y="287" textAnchor="middle" fontSize="10" fill="currentColor">MISMATCH / NOT_FOUND</text>
    <text x="268" y="302" textAnchor="middle" fontSize="10" fill="currentColor">BLOCKED / 找回原文</text>
    <path d="M68 238 V340 M268 319 V340 H68" stroke="currentColor" fill="none"/>
    <rect x="40" y="340" width="260" height="35" rx="6" fill="#64748b" fillOpacity=".09" stroke="#64748b"/>
    <text x="170" y="361" textAnchor="middle" fontSize="11" fill="currentColor">制定修复计划 / Claim 重新核验</text>
    <path d="M170 375 V392" stroke="currentColor"/>
    <rect x="40" y="392" width="260" height="34" rx="6" fill="#0d9488" fillOpacity=".10" stroke="#0d9488"/>
    <text x="170" y="413" textAnchor="middle" fontSize="11" fill="currentColor">事务化提交 + Strict Lint</text>
    <text x="170" y="447" textAnchor="middle" fontSize="10.5" fill="#64748b">原引用、否定证据、修订链全程保留</text>
  </svg>
</box>

尤其要修正你提出的 `superseded_by` 使用范围。

假如一篇虚构论文声称 A 方法能将速度提升 20%，你找到另一篇真实论文，证明 B 方法能提升 15%，不能直接将两篇论文连接起来并保留原 claim。

应当区分四类关系：

| 关系 | 适用场景 |
|---|---|
| `corrected_to` | 同一论文的错误元数据修复 |
| `same_work_as` | 已确认的同一论文不同标识符 |
| `superseded_by` | 有明确替代关系的旧引用或旧记录 |
| `alternative_evidence_for` | 为同一研究问题找到新的候选证据 |

`alternative_evidence_for` 不应自动继承旧 claim 的验证状态。

**如果找不到任何论文支撑原论断，就撤销该论断的外部证据资格，而不是为了保留论断强行找一篇相关论文。**

原始 KB 历史记录不删除，但不合格引用必须从 Agent 的有效研究证据检索路径中隔离。

---

## 五、D：必须增加 Claim 级语义审计

这是本轮最重要的新增工作。从 DuckBench 的实际研究决策来看，真实论文被错误解读，可能比虚构引用更难发现，因为它能通过常规身份核验。

### D1. 五层论文证据审查

| 门禁 | 核验对象 | 核验问题 |
|---|---|---|
| G1 EXISTENCE | 论文 | 论文是否存在？ |
| G2 IDENTITY | 引用 | 引用的是不是这篇论文？ |
| G3 ENTAILMENT | Claim | 论文是否支持这个论断？ |
| G4 APPLICABILITY | 实验假设 | 该结论能否迁移到 DuckBench？ |
| G5 LOCAL_EVIDENCE | 本地实验 | 迁移后是否得到实验证据支持？ |

G1–G4 可以通过文献审计推进；G5 必须由本地实验完成，不能通过论文替代。

### D2. 以 K40 四篇论文作为实际示例

以下只是根据官方摘要进行的初步适用性评估，并非对 K40 未提供的原文 claim 作出的裁决。

| 论文 | 可以启发的研究 | 不得直接推导 |
|---|---|---|
| FastStair | 分阶段训练、速度专精、稳定性约束 | DuckBench 的启动奖励必然提速 |
| Stair Geometry Conditioning | 几何条件化、航向感知 | 无几何观测的策略一定能复现收益 |
| PolygMap | 感知地图、落脚点规划 | 纯本体感知 PPO 可直接获得相同效果 |
| ReLoco | 行为条件化、运动与恢复统一建模 | DuckBench 的特定跌倒惩罚权重最优 |
| To the Max | 非累加奖励目标的理论与学习方法 | PPO 奖励逐步取最大值即可提升竞速 |
| Agarwal 2021 | 小样本 RL 评估的不确定性、稳健统计 | best-12 指标天然无偏或具有泛化保证 |

对 FastStair 等四篇论文，我依据的是官方摘要中的方法与研究对象。<Cite refs={["turn463496view0","turn463496view1","turn463496view2","turn463496view3"]}/> 另外两篇分别涉及 max-reward 强化学习和 RL 统计评估。<Cite refs={["turn734218search0","turn734218search5"]}/>

例如，对此前 Steps 中的 launch reward、yaw drift 和 near-finish DNF 问题，FastStair 可以提供研究方向，但不能证明某个奖励权重或课程长度有效。这仍然需要配对实验与冻结门禁来检验。

### D3. Claim 语义评分建议

我建议使用 0–4 的离散等级，但不使用平均分掩盖关键错误。

| 分值 | 含义 | 准入范围 |
|---|---|---|
| 4 | 论文直接、明确支持该 claim | 文献事实 |
| 3 | 有条件支持，限定条件完整保留 | 限定事实 |
| 2 | 仅存在机制类比或间接支持 | 研究假设 |
| 1 | 主题相关，但不支持具体 claim | 背景资料 |
| 0 | 无关或明确矛盾 | 禁止作为证据 |

`UNASSESSED` 单独处理，不计为 0，也不参与事实准入。

每个涉及定量收益、因果机制、算法优势、泛化能力或超参数选择的 claim，都必须绑定原文中的章节、公式、图表或实验结果。

对于只能获得摘要的论文，可以验证摘要明确表达的事实，但不能据此确认正文中的具体数值、消融实验与理论条件。

---

## 六、SQLite 最小增量改造

不建议借此机会重构整个 KB。

在现有 schema 基础上补齐以下五类逻辑实体即可；如果已有对应表，就扩展而不是新建重复表。

| 逻辑实体 | 核心字段 |
|---|---|
| `works` | work_id、title、authors、DOI、arxiv_id、version |
| `citation_occurrences` | citation_id、work_id、note_id、raw_text、revision_hash |
| `verification_events` | event_id、subject_id、status、registry、checked_at、verified_at |
| `claim_evidence` | claim_id、claim_hash、work_id、paper_version、locator、semantic_status |
| `citation_revisions` | old_id、new_id、relation_type、reason、review_event_id |

证据缓存至少包括以下字段：

```yaml
verification_event:
  event_id: "<unique-id>"
  subject_id: "<citation-id>"
  registry: arxiv
  endpoint: "<requested-url>"
  query_mode: exact_identifier
  checked_at: "<RFC3339 UTC>"
  verified_at: null

  http_status: null
  query_status: BLOCKED
  existence_status: BLOCKED
  identity_status: AMBIGUOUS

  evidence:
    raw_response_path: "<content-addressed-path>"
    sha256: "<computed-sha256>"
    content_type: "<response-content-type>"

  verifier_version: "<git-commit>"
  matching_policy_version: "r7-v1"
  citation_revision_hash: "<sha256>"
  reason_code: "<machine-readable-reason>"
```

以上是建议 schema 示例，不是实际执行结果。

所有时间戳必须由执行程序记录，不能由 LLM 编造。证据中的 HTTP 响应、请求参数、返回正文、校验器版本必须能够关联起来。

对于受版权限制的全文，不必为了取证而强行复制整篇论文；可以保存合法取得的文件、版本哈希、来源定位和必要证据片段。

---

## 七、第 7 轮审计正式门禁

建议将本轮命名为：

`KB-R7-CITATION-INTEGRITY`

并在执行前冻结以下验收条件。

| Gate | 验收条件 | 失败处置 |
|---|---|---|
| R7-G00 范围冻结 | 46/46 原始引用建立清单、位置及哈希 | FAIL |
| R7-G01 核验覆盖 | 全部引用有明确状态，无静默跳过 | FAIL |
| R7-G02 证据完整 | 所有核验事件绑定可核查证据或错误日志 | FAIL |
| R7-G03 身份一致 | 所有有效引用不存在未处置 MISMATCH | FAIL |
| R7-G04 Fail-closed | BLOCKED、STALE 不进入有效证据检索 | FAIL |
| R7-G05 语义核验 | 所有涉及研究决策的有效 claims 完成审查 | FAIL |
| R7-G06 修订完整 | 错误引用保留原记录、修订理由及替代关系 | FAIL |
| R7-G07 依赖传播 | 错误证据关联的笔记、结论和决策已标记 | FAIL |
| R7-G08 幂等与完整性 | 固定缓存离线重放结果一致，无孤立记录 | FAIL |
| R7-G09 负对照 | 全部预注册的错误夹具被正确拦截 | FAIL |

这里有一个重要区别：**审计完成率达到 100%，不意味着论文 VERIFIED 率必须达到 100%。**

允许真实存在的 BLOCKED 和 NOT_FOUND，但它们必须被正确隔离，不得进入正式决策证据。

### 必须运行的负对照测试

| ID | 人工注入情形 | 预期结果 |
|---|---|---|
| NC01 | 真实 ID + 错误标题 | MISMATCH |
| NC02 | 真实标题 + 错误 ID | MISMATCH 或未确认身份 |
| NC03 | API 返回 HTTP 429 | BLOCKED |
| NC04 | HTTP 200 + HTML 验证码 | BLOCKED |
| NC05 | 全部适用检索正常但无结果 | NOT_FOUND |
| NC06 | 真实论文 + 虚构实验收益 | UNSUPPORTED |
| NC07 | 修改 claim，不修改时间戳 | STALE |
| NC08 | 修改已缓存证据一个字节 | Integrity FAIL |
| NC09 | 论文撤回后仍存在于 Registry | 身份存在，决策准入禁止 |
| NC10 | PubMed 未收录真实 RL 论文 | 不影响权威正证据 |
| NC11 | 弃用关系形成循环 | Strict Lint FAIL |
| NC12 | 以真实相关论文替换错误引用，但未复核原 claim | 决策准入禁止 |

另外，六条本次查到的高风险论文可以用作真实正对照，特别是 PolygMap 的特殊编号、ReLoco 的 DOI 待注册状态，以及 Agarwal 的 venue 错误。

---

## 八、批准后的执行顺序

<list connector="solid" marker="number" gap={2}>
  <list-item>
    **P0 — 冻结审计协议**

    固定 46 条引用清单、状态模型、身份匹配规则、适用 registry、证据缓存规范。
  </list-item>
  <list-item>
    **P1 — 校验器预验收**

    运行正负对照。确认错误不会被误判为 VERIFIED，再接入真实 KB。
  </list-item>
  <list-item>
    **P2 — 论文身份全量核对**

    精确标识符优先，官方网页补救，标题与作者检索兜底。全程保留原始响应。
  </list-item>
  <list-item>
    **P3 — Claim 语义审计**

    优先 K39、K40，以及已被训练计划、奖励设计和冻结裁决引用的论断。
  </list-item>
  <list-item>
    **P4 — 影响分析与修复计划**

    建立错误引用到实验笔记、研究假设及历史决策的依赖关系。只生成修复计划，暂不改写权威记录。
  </list-item>
  <list-item>
    **P5 — 事务化整改**

    审核修复计划，提交引用修订、状态更新和 claim 重验结果，重新生成受影响的知识消费内容。
  </list-item>
  <list-item>
    **P6 — 最终收口**

    执行严格 lint、固定缓存离线重放、哈希核验、全量对账及独立复审。
  </list-item>
</list>

建议新增的交付文件：

```text
KB-R7/
├── R7-PROTOCOL.md
├── citation-inventory.jsonl
├── verification-events.jsonl
├── claim-evidence-review.jsonl
├── dependency-impact-report.json
├── correction-plan.json
├── negative-control-report.json
├── R7-ACCEPTANCE.json
├── evidence/
└── SHA256SUMS
```

其中整改方案在 P4 之前不得自动应用。对已运行的实验也不得因为引用出错而静默改写历史结果。

论文引用错误可以改变实验的理论依据，但不会自动改变已发生的物理实验事实。反过来，实验结果真实存在，也不能替错误的论文论断背书。

---

## 九、最终裁决

<card gap={2}>
  <title size="lg">R7 REVIEW DECISION</title>
  <divider/>
  | 项目 | 状态 |
  |---|---|
  | KC 工具本体引入 | NO-GO |
  | KC 治理纪律引入 | GO |
  | 三层存储架构重建 | NO-GO |
  | 审计协议修订 | GO |
  | 引用身份核验 | CONDITIONAL GO |
  | Claim 级核验 | REQUIRED |
  | 自动删除原始引用 | PROHIBITED |
  | 自动替换论文并继承 claim | PROHIBITED |
  | R7 审计关闭 | OPEN |
  <divider/>
  <text weight="medium">APPROVE_WITH_CONDITIONS — PROTOCOL_REVISION_REQUIRED</text>
</card>

本轮评审没有获取全部 46 条引用、SQLite 实体和 K39/K40 全文，也没有执行 registry API 原始响应落盘，因此不构成 R7 正式验收。

但六条高风险引用的官方抽查已经给出了一个重要结论：目前没有证据表明这六条引用是捏造的。K39/K40 真正需要重点检查的，很可能是论文元数据准确性、论文解读及跨研究环境迁移中的过度推论。

从更长远的角度看，我认为 KC 对 DuckBench KB 最大的启发，是将知识库由一个**能够记忆研究结论的系统**，升级为一个**能够判断自身研究结论在什么条件下仍然值得相信的系统**。

这比增加知识图谱、向量检索或者更多实验笔记更有价值，也与我们一直采用的实验门禁和证据治理原则一致。

**知识可以积累，信任必须持续取证；历史不可改写，证据资格可以撤销。** 这应当成为 DuckBench KB 第 7 轮之后的长期治理原则。



---

