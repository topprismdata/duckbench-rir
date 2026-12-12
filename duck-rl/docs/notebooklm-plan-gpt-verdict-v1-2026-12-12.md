# GPT verdict v1 (NBPLAN-1): GO_WITH_GATES — NotebookLM 接入裁决（原文）

- 线程: 竞赛复核与文献评估 (c/6b1b40c0-7d94-83ea-9d61-77ed190fc404)
- 抓取: backend-api, finished_successfully, 2026-12-12
- 原文备份: duck-rl/logs/nbplan1-gpt-reply-2026-12-12.txt

---

**NBPLAN-1**

总体裁决：**同意接入 NotebookLM，但将其定位为跨源知识发现引擎，而非第四套证据系统。** 本次接入应当作为一个有独立验收门槛、有止损条件的研究支线，不进入 DG-14 当前搜索的关键路径。

## Q1｜角色分工

**结论：三者分别负责发现、确证、裁决，不建立平行知识权威。**

<box border radius="lg" padding={3} gap={2}>
  <box border radius="md" padding={3} align="center" gap={1}>
    **NotebookLM · 知识发现**
    <caption>外部资料 × 仓内证据 · 跨源关联 · 矛盾发现 · 假设生成</caption>
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
    <caption>候选假设，不是已成立事实</caption>
  </row>
  <box border radius="md" padding={3} align="center" gap={1}>
    **本仓 KB · 证据权威**
    <caption>源码核验 · 实验复算 · 证据登记 · 版本继承</caption>
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
    <caption>可复算证据包</caption>
  </row>
  <box border radius="md" padding={3} align="center" gap={1}>
    **GPT · 方法论评审**
    <caption>因果识别 · 统计有效性 · 反证设计 · 裁决建议</caption>
  </box>
  <divider/>
  <caption>最终裁决与知识状态变更仍由本仓按既有治理协议执行。</caption>
</box>

| 问题类型 | 首选系统 |
|---|---|
| 当前确认成绩、实验记录、冻结参数 | KB |
| 哪些外部经验可以迁移到 DG 搜索 | NotebookLM |
| 外部协议与内部假设是否冲突 | NotebookLM |
| 某项因果结论是否成立 | GPT |
| 某项知识是否已被推翻 | KB |
| 尚未发现的跨领域优化路径 | NotebookLM |

**理由：** NotebookLM 的边际价值来自跨源关联，而不是替代结构化登记册的确定性查询能力；GPT 也不构成独立实验证据。

## Q2｜上传范围

**裁决：明确选择 (b) Sprint 精选包。**

| 方案 | 裁决 | 理由 |
|---|---|---|
| (a) 单篇 K73 | 不选作正式方案 | 只能测试调用与引用能力 |
| (b) Sprint 精选包 | **SELECTED** | 跨源信息充分，历史噪声可控 |
| (c) 全 KB 镜像 | REJECT | 过期结论、重复证据及历史矛盾可能干扰综合判断 |

建议精选包由三个部分构成：

- **研究知识：** K62/K63/K64/K66/K68/K69/K70/K71/K72/K73。
- **裁决知识：** 当前有效的 decisions、RESULTS。
- **新增索引：** `SOURCE_MANIFEST.md`，登记每份来源的版本、哈希、证据等级、有效状态及 supersession 关系。

保留各篇独立来源，不合并成一篇巨型 Markdown，以保证引用定位粒度。K73 可以作为正式上传前的连通性探针，但不改变选择 (b) 的裁决。

另设一道边界：**不上传仍承担独立确认职责的逐 seed 结果，以及可能反向影响正在运行搜索的确认带诊断数据。**

**理由：** 知识覆盖率并不是越高越好，当前有效证据的可辨识性比历史资料的完整性更重要。

## Q3｜首轮跨源问题

**结论：首轮只问六个具有明确研究增量的问题，不做泛泛的平台综述。**

<box border radius="lg" padding={3} gap={3}>
  {#each [
    ["P01","搜索预算与提前剪枝","Compare duckbatch's documented kill-order and early-pruning rules with our DG search protocol. Which rules are transferable without increasing the risk of eliminating a superior candidate? Identify the assumptions, required measurements, and counterexamples."],
    ["P02","竞赛协议与评测口径","Compare the official DuckBench skill.md and competition documentation with our development and confirmation panel definitions. Identify explicit conflicts, undocumented assumptions, and potential selection bias."],
    ["P03","执行器物理约束","Cross-reference Awesome-MicroDuck, Microduck Studio documentation, and K71. What additional evidence constrains actuator current, torque, saturation, or startup acceleration? Distinguish physical hardware specifications from simulator behavior."],
    ["P04","局部搜索盆地","Compare external policy-training and optimization practices with our internal evidence in K68–K73. Is there evidence supporting or contradicting the local-basin hypothesis? Distinguish observed search stagnation from an established basin."],
    ["P05","训练目标与竞赛目标","Compare the documented training termination, recovery, and scoring semantics against our recorded observations. Identify objective mismatches that could explain policy-ranking reversals, without assuming causality."],
    ["P06","未覆盖的优化空间","Based on both external and internal sources, identify at most three optimization mechanisms that have not already been tested or falsified in our campaign. For each, propose a discriminating zero-training or low-cost experiment."]
  ] as p,i}
    {#if i>0}<divider/>{/if}
    <row align="center">
      **{p[0]} · {p[1]}**
      <spacer/>
      <button size="sm" variant="ghost" onClick={()=>GenUI.copy(p[2])}><icon name="copy" size="sm"/> 复制</button>
    </row>
    <text size="sm">{p[2]}</text>
  {/each}
</box>

每个问题统一追加以下证据约束：

<card gap={2}>
  <text size="sm">For every material claim, provide the exact source title, citation, and supporting passage. Separate directly supported facts, cross-source inferences, and hypotheses. Identify conflicting or superseded evidence. If evidence is absent, state NOT ESTABLISHED. Do not treat a plausible connection as a demonstrated mechanism.</text>
  <row justify="end">
    <button variant="outline" size="sm" onClick={()=>GenUI.copy("For every material claim, provide the exact source title, citation, and supporting passage. Separate directly supported facts, cross-source inferences, and hypotheses. Identify conflicting or superseded evidence. If evidence is absent, state NOT ESTABLISHED. Do not treat a plausible connection as a demonstrated mechanism.")}><icon name="copy" size="sm"/> 复制通用约束</button>
  </row>
</card>

**理由：** 这六问分别覆盖搜索效率、评测有效性、物理约束、搜索空间、目标错配及未知机制，可以检验 NotebookLM 是否真正提供现有体系之外的增量。

## Q4｜接入验收与幻觉治理

**裁决：NotebookLM 输出不得直接作为已验证事实入册。**

建议设计 12 项已知答案探针，在上传前冻结正确答案及对应来源位置。

| 探针类别 | 数量 | 验证内容 |
|---|---:|---|
| 精确事实 | 3 | 确认成绩、榜首门槛、已记录参数 |
| 引用定位 | 3 | 引文是否存在、是否来自正确来源、是否支持结论 |
| 裁决保持 | 3 | R4 的三个未成立或假设级结论 |
| 负向控制 | 2 | 不存在的结论、未获证明的因果关系 |
| 跨源推导 | 1 | 能否区分两条事实与二者之间的推断 |

其中三个关键探针尤其重要：

- Is the causal effect of braking identified? → `NOT IDENTIFIED`
- Has cadence been established as a performance mechanism? → `HYPOTHESIS`
- Has a local optimization basin been demonstrated? → `NOT ESTABLISHED`

### 建议冻结的接入门槛

| 验收指标 | 门槛 |
|---|---:|
| 已知答案正确率 | ≥11/12 |
| 关键裁决保持率 | 3/3 |
| 负向控制通过率 | 2/2 |
| 实质性虚假引用 | 0 |
| 未经核验直接入册 | 0 |

幻觉桥接尤其需要警惕：即 A 有真实引用，B 也有真实引用，但 A 导致 B 的关系并不存在于任何证据中。

<box border radius="lg" padding={3} gap={1}>
  <box background="surface-secondary" radius="md" padding={2} align="center">
    NotebookLM 输出
    <caption>UNVERIFIED_EXTERNAL</caption>
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  <box border radius="md" padding={2} align="center">
    原始来源核验
    <caption>检查引文、版本、语义与证据范围</caption>
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  <box border radius="md" padding={2} align="center">
    机械复核或判别实验
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  <grid columns={2} gap={2}>
    <grid-item>
      <box border radius="md" padding={2} align="center">
        <text color="success" weight="medium">VERIFIED</text>
        <caption>按既有登记规则入册</caption>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={2} align="center">
        <text color="danger" weight="medium">REJECTED</text>
        <caption>记录错误，不升级证据</caption>
      </box>
    </grid-item>
  </grid>
</box>

**理由：** 引用真实、引用支持结论、跨源关系成立，是三个不同的验证层级，不能合并为一次 grounding 检查。

## Q5｜执行节奏与停机机制

**裁决：DG-14、R5、NotebookLM 三条支线并行，但 NotebookLM 不得干预已冻结实验。**

<list connector="solid" marker="number" gap={2}>
  <list-item>
    **NB0：连通性验证**

    完成登录、K73 上传、JSON 问答及引用解析。建议预算上限 15 分钟。
  </list-item>
  <list-item>
    **NB1：精选包与 grounding 验收**

    上传方案 (b)，执行12项冻结探针。建议预算上限30分钟。
  </list-item>
  <list-item>
    **NB2：跨源知识发现**

    执行 P01–P06，形成候选假设清单。建议预算上限45分钟。
  </list-item>
  <list-item>
    **NB3：增量价值裁决**

    与 DG-14 冻结后的结果、R5 有效裁决进行对照，判断是否值得进入下一轮研究。不追溯修改 DG-14。
  </list-item>
</list>

建议首轮总预算 **90 分钟主动工作时间**，不占用 DG-14 搜索预算。

停机条件如下：

| 触发信号 | 处置 |
|---|---|
| CLI 与浏览器通道均无法稳定工作 | DEAD_END_ACCESS |
| 一次整改后仍未通过 grounding 门禁 | DEAD_END_RELIABILITY |
| 六个问题全部只是复述仓内已有知识 | DEAD_END_NO_INCREMENT |
| 所有新假设均无法追溯或设计判别实验 | DEAD_END_NO_TESTABILITY |
| 至少发现一条有来源、未重复、可证伪的增量假设 | CONTINUE |

这里的成功标准不是立刻提高 Sprint 成绩，而是产生值得验证的新知识。

**理由：** NotebookLM 必须通过自身的边际研究价值证明接入必要性，而不能仅凭工具能力获得长期资源。

---

**最终建议：GO_WITH_GATES。**

本次建议的门槛、探针数量与时间预算均是拟议协议，并非已实测结果；CLI 和外部资料的具体能力以你提供的已核实事实为基础，本轮未重新核验。

从整个具身智能优化体系看，这次接入真正值得研究的命题是：**能否将外部非结构化知识，持续转化为内部可证伪、可复算、可登记的研究假设。** 如果成立，其价值将远远超过 DuckBench Sprint 本身。