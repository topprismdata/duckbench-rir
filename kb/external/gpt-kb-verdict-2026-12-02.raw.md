# 裁决：KB v3.0 — 从事实存储转向 Agent 推理系统

**总体裁决：CONDITIONAL GO。保留现有存储架构，重构知识语义层与推理运行时，不重建 KB。**

392 个实体、309 条关系已经构成事实基础，但目前的 KB 本质上仍然是一个可查询的实验档案库，而不是能够辅助 Agent 决策的知识系统。

核心问题不是图谱规模，也不是关系数量，而是缺少从**事实 → 知识 → 适用条件 → 推断 → 行动 → 反馈**的闭环。

特别是这个 KB 不为人类审计服务，而是为自主 Agent 服务，因此设计的首要评价指标应该改变：

- 能否阻止 Agent 重复已经失败的实验？
- 能否主动发现值得验证的新假设？
- 能否将一个赛事的有效经验迁移到另一个赛事，同时识别不适用条件？
- 能否根据新增实验结果自动修正已有知识？
- 能否在有限计算预算下选择信息增益更高的下一步实验？

以上五项应成为 KB v3.0 的最终验收目标，而不是实体数量、关系数量或文档完整性。

## 1. 存储架构：保留三层，新增推理运行时

**裁决：PASS 现有架构，REJECT 迁移至单一图数据库。**

不建议引入 Neo4j，也不建议把 Markdown 作为独立知识源。当前数据规模下，SQLite 足够，真正需要投资的是推理能力。

<card gap={2}>
  <svg viewBox="0 0 340 326" width="100%">
    <rect x="25" y="8" width="290" height="40" rx="7" fill="#64748b" fillOpacity=".12" stroke="#64748b"/>
    <text x="170" y="25" fontSize="12" fontWeight="bold" textAnchor="middle" fill="currentColor">Autonomous Agent</text>
    <text x="170" y="39" fontSize="9" textAnchor="middle" fill="currentColor">Observe · Plan · Execute · Learn</text>
    <path d="M170 48 V65" stroke="currentColor" opacity=".5"/>
    <rect x="25" y="65" width="290" height="38" rx="6" fill="#64748b" fillOpacity=".08" stroke="#64748b"/>
    {#each ["state","why","generalize","brief","check"] as cmd,i}
      <rect x={33+i*55.5} y="74" width="52" height="20" rx="3" fill="#64748b" fillOpacity=".16"/>
      <text x={59+i*55.5} y="87" fontSize="9" textAnchor="middle" fill="currentColor">{cmd}</text>
    {/each}
    <path d="M170 103 V120" stroke="currentColor" opacity=".5"/>
    <rect x="25" y="120" width="290" height="75" rx="7" fill="#0d9488" fillOpacity=".09" stroke="#0d9488"/>
    <text x="170" y="136" fontSize="11" fontWeight="bold" fill="#0d9488" textAnchor="middle">新增：Inference Engine</text>
    {#each ["适用性判断","排除匹配","证据推导","迁移推断","冲突检测","实验推荐"] as v,i}
      <rect x={34+(i%3)*92} y={145+Math.floor(i/3)*22} width="86" height="18" rx="3" fill="#0d9488" fillOpacity=".12"/>
      <text x={77+(i%3)*92} y={157+Math.floor(i/3)*22} fontSize="9" textAnchor="middle" fill="currentColor">{v}</text>
    {/each}
    <path d="M170 195 V210" stroke="currentColor" opacity=".5"/>
    <rect x="25" y="210" width="290" height="40" rx="6" stroke="#64748b" fill="#64748b" fillOpacity=".09"/>
    <text x="170" y="226" fontSize="11" fontWeight="bold" textAnchor="middle" fill="currentColor">graph.sqlite</text>
    <text x="170" y="239" fontSize="9" textAnchor="middle" fill="currentColor">图遍历 · 索引 · 派生知识 · 查询缓存</text>
    <path d="M170 268 V250 M166 255 L170 250 L174 255" stroke="currentColor" opacity=".5" fill="none"/>
    <rect x="25" y="268" width="197" height="46" rx="6" stroke="#64748b" fill="#64748b" fillOpacity=".09"/>
    <text x="123" y="286" fontSize="11" fontWeight="bold" textAnchor="middle" fill="currentColor">Ontology + JSONL</text>
    <text x="123" y="301" fontSize="9" textAnchor="middle" fill="currentColor">唯一权威事实源</text>
    <rect x="235" y="268" width="80" height="46" rx="6" stroke="#64748b" strokeDasharray="4 3" fill="none"/>
    <text x="275" y="286" fontSize="11" textAnchor="middle" fill="currentColor">MD</text>
    <text x="275" y="301" fontSize="9" textAnchor="middle" fill="currentColor">自动生成</text>
  </svg>
  <caption>绿色部分才是本轮需要建设的核心能力。</caption>
</card>

| 层 | 定位 | 裁决 |
|---|---|---|
| ontology.json | 语义与类型约束 | 保留 |
| JSONL | 唯一权威事实源 | 保留 |
| graph.sqlite | 查询与推理索引 | 扩展 |
| GRAPH.md | 派生阅读视图 | 降级为可选 |
| inference.py | 确定性推理规则 | 新增 |
| rules.json | 推理规则及适用条件 | 新增 |

**依据：我的工程判断。** RL 文献不直接支持某种知识库存储架构，不应该牵强引用。

---

## 2. Ontology：新增 Pattern，但不要继续膨胀实体类型

**裁决：新增两个实体类型，暂不新增其他类型。**

| 实体 | 含义 | 示例 |
|---|---|---|
| MethodPattern | 可复用的方法论 | 全状态 Resume |
| Mechanism | 可解释、可检验的作用机制 | 优化器状态影响训练连续性 |

必须区分方法和机制：一个方法有效，不意味着我们已经知道它为什么有效。

### 知识结构

<card>
  <svg viewBox="0 0 340 245" width="100%">
    <defs><marker id="ar2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="#87919e"/></marker></defs>
    {#each [{x:107,y:5,w:126,t:"LiteratureSource",c:"#64748b"},{x:107,y:56,w:126,t:"Mechanism",c:"#2563eb"},{x:107,y:111,w:126,t:"MethodPattern",c:"#0d9488"},{x:4,y:171,w:100,t:"Steps Claim",c:"#64748b"},{x:120,y:171,w:100,t:"Sprint Claim",c:"#64748b"},{x:236,y:171,w:100,t:"Saucer Claim",c:"#64748b"}] as n}
      <rect x={n.x} y={n.y} width={n.w} height="30" rx="5" fill={n.c} fillOpacity=".1" stroke={n.c}/>
      <text x={n.x+n.w/2} y={n.y+19} textAnchor="middle" fontSize="11" fill="currentColor">{n.t}</text>
    {/each}
    <g fill="none" stroke="#87919e" markerEnd="url(#ar2)">
      <path d="M170 35V56"/><path d="M170 86V111"/>
      <path d="M54 171V156H133V141"/><path d="M170 171V141"/><path d="M286 171V156H207V141"/>
    </g>
    <g fontSize="8" fill="currentColor"><text x="180" y="48">MOTIVATES</text><text x="180" y="101">EXPLAINS</text></g>
    <rect x="42" y="214" width="256" height="25" rx="5" fill="#d97706" fillOpacity=".08" stroke="#d97706" strokeDasharray="4 3"/>
    <text x="170" y="230" fontSize="10" textAnchor="middle" fill="currentColor">Scope + Exclusion + Counterexample</text>
    <path d="M298 226H333V126H233" fill="none" stroke="#d97706" strokeDasharray="4 3" markerEnd="url(#ar2)"/>
  </svg>
  <caption>目标知识结构示意：三个赛事 Claim 并不代表已经获得三个赛事的实际验证。</caption>
</card>

### MethodPattern 最小字段

```json
{
  "id": "PAT:full-state-resume",
  "type": "MethodPattern",
  "action": "resume_full_training_state",
  "mechanism_refs": [],
  "requires": [
    "compatible_model_architecture",
    "compatible_optimizer_state",
    "compatible_training_semantics"
  ],
  "invalidated_by": [
    "incompatible_parameter_shapes",
    "changed_optimizer_semantics"
  ],
  "supporting_claims": ["CLM:K37:01"],
  "contradicting_claims": [],
  "validated_scopes": [],
  "candidate_scopes": [],
  "status": "CANDIDATE",
  "transfer_status": "UNTESTED"
}
```

这是候选结构，不是对 CLM:K37:01 的实际证据裁决。

### 模式晋升规则

| 等级 | 条件 | Agent 权限 |
|---|---|---|
| P0 候选 | 文献或单次观察启发 | 提出假设 |
| P1 局部验证 | 单赛事受控实验 | 在同等条件下复用 |
| P2 跨赛事验证 | 多赛事独立验证 | 有条件推荐 |
| P3 跨项目验证 | 独立项目验证 | 跨项目推荐 |
| RESTRICTED | 发现反例或边界 | 仅在限定条件使用 |

**文献依据：** Engstrom 2020 与 Andrychowicz 2020/2021 表明，RL 实现细节和训练设计选择会显著影响结果。因此，方法必须与其实现条件共同存储，而不能仅存储「这个方法有效」的结论。<Cite refs={["turn104510academia61","turn104510search2"]}/>

晋升等级和门禁是我的设计判断。

---

## 3. 文献与实验：必须从引用关系升级为假设生成链

**裁决：必须新增 LiteratureSource → Hypothesis 的语义关系，但仅新增关系还不够。**

现在的模式是实验完成之后找文献解释。未来的 KB 应能够在实验开始之前，从文献主动产生可证伪的假设。

<card gap={2}>
  <svg viewBox="0 0 340 120" width="100%">
    <text x="10" y="12" fontSize="10" fill="#64748b">当前：事后解释</text>
    {#each ["实验","Claim","文献"] as v,i}
      <rect x={10+i*115} y="22" width="90" height="26" rx="4" fill="#64748b" fillOpacity=".1" stroke="#64748b"/>
      <text x={55+i*115} y="39" fontSize="11" textAnchor="middle" fill="currentColor">{v}</text>
      {#if i<2}<path d={`M${100+i*115} 35h23m-5 -4l5 4 -5 4`} stroke="#64748b" fill="none"/>{/if}
    {/each}
    <text x="10" y="70" fontSize="10" fill="#0d9488">目标：文献驱动实验与知识更新</text>
    {#each ["文献","假设","实验","知识","行动"] as v,i}
      <rect x={5+i*68} y="80" width="57" height="28" rx="4" fill="#0d9488" fillOpacity=".1" stroke="#0d9488"/>
      <text x={33.5+i*68} y="98" fontSize="10" textAnchor="middle" fill="currentColor">{v}</text>
      {#if i<4}<path d={`M${62+i*68} 94h10m-4 -3l4 3 -4 3`} stroke="#0d9488" fill="none"/>{/if}
    {/each}
  </svg>
</card>

建议新增或复用以下关系语义，已有等价关系就不要重复定义。

| 关系 | 起点 → 终点 | 推理作用 |
|---|---|---|
| MOTIVATES | Literature → Hypothesis | 产生实验假设 |
| DESCRIBES | Literature → Pattern | 提取方法 |
| PROPOSES | Literature → Mechanism | 提取机制 |
| TESTS | Experiment → Hypothesis | 明确验证目标 |
| INSTANTIATES | Claim → Pattern | 归纳可复用知识 |
| REFUTES | Counterexample → Claim | 修正知识 |
| EXPLAINS | Mechanism → Pattern | 解释作用机制 |

特别注意：`MOTIVATES` 不能等价为 `SUPPORTS`。外部论文支持某个研究方向，不代表已经证明该方法在 DuckBench 上有效。

### 3.1 将现有 RL 文献转化为可执行知识

以下是根据你提供的文献标识，能够明确定位和核实的核心研究，以及建议写入 KB 的推理规则。

| 文献及出处 | 提取的方法论 | Agent 应采取的行动 |
|---|---|---|
| [PPO，Schulman 2017](https://arxiv.org/abs/1707.06347) | 限制策略更新幅度 | 联合观察 KL、clip fraction、性能退化，而不是只观察 reward |
| [GAE，Schulman 2015](https://arxiv.org/abs/1506.02438) | 优势估计的偏差与方差权衡 | 将 gamma/lambda 调整建模为可证伪假设 |
| [Engstrom 2020](https://arxiv.org/abs/2005.12729) | 实现细节影响算法表现 | 比较实验前先检查实现与训练配置差异 |
| [Andrychowicz 2021](https://research.google/pubs/what-matters-for-on-policy-deep-actor-critic-methods-a-large-scale-study/) | 训练设计选择的系统研究 | 按条件检索超参数知识，不全局套用最优值 |
| [Hilton 2022](https://papers.neurips.cc/paper_files/paper/2022/hash/6ceb6c2150bbf46fd75528a6cd6be793-Abstract-Conference.html) | 策略优化的批量大小不变性 | 改 batch 时检查相关超参数与理论适用条件 |
| [Agarwal 2021](https://agarwl.github.io/rliable/) | 少量 RL 实验的统计不确定性 | 不以单 seed、单点提升直接晋升 Claim |
| [Rudin / Hoeller 2022](https://proceedings.mlr.press/v164/rudin22a.html) | 大规模并行训练与快速策略学习 | 比较计算预算、采样量、环境并行度 |
| [Margolis 2022](https://agility.csail.mit.edu/) | 快速运动控制与训练课程设计 | 提取课程学习候选模式，针对新任务验证 |
| Prechelt 1998 | 早停与训练成本 | 将继续训练的边际收益作为候选停止依据，而非直接照搬监督学习规则 |

右侧的 Agent 行动均属于我的工程推导，不是论文直接给出的 DuckBench 实验结论。

### 3.2 第一批应建设的 Pattern

| Pattern ID | 知识内容 | 建议优先级 |
|---|---|---|
| PAT:implementation-control | 实现变量控制 | P0 |
| PAT:full-state-resume | 全状态训练延续 | P0 |
| PAT:statistical-promotion | 基于统计证据晋升 | P0 |
| PAT:heldout-evaluation | 独立评测与选择隔离 | P0 |
| PAT:batch-adaptation | 批量变化的参数适配 | P1 |
| PAT:training-dose | 有效训练剂量 | P1 |
| PAT:early-stop | 边际收益驱动的早停 | P1 |
| PAT:curriculum | 课程学习 | P1 |
| PAT:reward-shaping | 奖励塑形 | P1 |
| PAT:behavior-transfer | 行为策略迁移 | P2 |

这里最重要的区分是：

**知识可以迁移，不代表策略可以迁移；方法可以迁移，也不代表最优参数可以迁移。**

这与你此前 DuckBench 的跨赛事迁移研究所形成的知识判断一致。应当继续保留历史迁移反例，而不是因为建立了 Pattern 就默认跨赛事有效。

---

## 4. 查询接口：保留五个命令，但只有一个推理核心

**裁决：五个命令合理，不再增加用户侧命令。**

`state` 和 `brief` 不应该重复。

| 命令 | 回答的问题 | 输出 |
|---|---|---|
| `state <challenge>` | 当前客观状态是什么？ | 事实 |
| `why <claim>` | 为什么相信这个知识？ | 证据 |
| `generalize <pattern>` | 这个方法在哪些条件下可复用？ | 迁移推断 |
| `brief <challenge>` | 接下来应该做什么？ | 决策建议 |
| `check <plan>` | 这个计划是否存在问题？ | 行动门禁 |

所有命令默认返回结构化 JSON，Markdown 仅作为可选渲染。

### 4.1 `state`

不允许 LLM 自由生成当前状态，必须通过确定性查询组装。

```json
{
  "challenge": "saucer",
  "leaderboard": {},
  "best_local": {},
  "best_submitted": {},
  "active_claims": [],
  "active_exclusions": [],
  "counterexamples": [],
  "latest_evaluation": {},
  "open_hypotheses": [],
  "missing_evidence": [],
  "freshness": {}
}
```

### 4.2 `why`

证据链应按照实际关系类型遍历，而不是简单地将所有关联节点视为证据。

<card>
  <svg viewBox="0 0 340 233" width="100%">
    {#each [{t:"Claim",s:"知识主张"},{t:"EvaluationRun",s:"评测协议与种子"},{t:"MetricResult",s:"指标 · 差值 · 不确定性"},{t:"EvidenceArtifact",s:"原始实验结果"},{t:"File + SHA256",s:"可读取、可校验的原始工件"}] as n,i}
      <rect x="15" y={5+i*45} width="310" height="33" rx="5" fill={i===0?"#0d9488":"#64748b"} fillOpacity=".08" stroke={i===0?"#0d9488":"#64748b"}/>
      <text x="27" y={25+i*45} fontSize="11" fontWeight="bold" fill="currentColor">{n.t}</text>
      <text x="314" y={25+i*45} fontSize="10" textAnchor="end" fill="currentColor">{n.s}</text>
      {#if i<4}<path d={`M170 ${38+i*45}v12m-4 -4l4 4 4 -4`} stroke="#64748b" fill="none"/>{/if}
    {/each}
  </svg>
</card>

返回以下四种证据状态：

- `VERIFIED`：完整路径，文件存在且哈希匹配。
- `PARTIAL`：部分证据链缺失。
- `UNAVAILABLE`：原始工件无法获取。
- `CONTRADICTED`：存在冲突证据，不能直接当作可靠知识使用。

哈希匹配仅证明工件完整性，不证明实验设计正确或 Claim 成立。实验有效性应另设字段判断。

### 4.3 `generalize`

这个命令不能只返回跨赛事相关 Claim，而必须返回适用条件的差异。

例如：

```bash
python query.py generalize full-state-resume
```

应输出：

```json
{
  "pattern": "PAT:full-state-resume",
  "validated_scopes": [],
  "failed_scopes": [],
  "untested_scopes": [],
  "required_conditions": [],
  "condition_mismatches": [],
  "supporting_evidence": [],
  "counterevidence": [],
  "transfer_verdict": "INSUFFICIENT_EVIDENCE",
  "recommended_test": {}
}
```

### 4.4 `brief`

这是整个 KB 最有价值的命令。它不只是汇总信息，而是生成 Agent 下一轮工作的决策上下文。

建议固定为七个区块：

<box border radius="lg" padding={3} gap={2}>
  <row align="center">
    <icon name="bot" size="xl"/>
    **Agent Briefing — Saucer**
  </row>
  <caption>以下为使用提交信息构造的示例，非实时榜单。</caption>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>历史报告排名</caption>
      <title size="2xl">#1</title>
    </grid-item>
    <grid-item>
      <caption>报告成绩</caption>
      <title size="2xl" tabularNums={true}>60.27 rpm</title>
    </grid-item>
  </grid>
  <divider/>
  {#each [{n:"01",t:"Current state",d:"榜单日期、提交状态、本地最佳策略"},{n:"02",t:"Known knowledge",d:"适用于当前赛事的有效知识"},{n:"03",t:"Do not repeat",d:"已排除路径、反例及例外条件"},{n:"04",t:"Transfer candidates",d:"其他赛事可能适用的方法"},{n:"05",t:"Unknowns",d:"仍然缺少证据的关键问题"},{n:"06",t:"Recommended experiment",d:"单变量实验、预算、预测及判据"},{n:"07",t:"Stop conditions",d:"停止、晋升、回滚条件"}] as r}
    <row align="start">
      <text color="secondary" tabularNums={true}>{r.n}</text>
      <box flex={1} gap=0>
        **{r.t}**
        <caption>{r.d}</caption>
      </box>
    </row>
  {/each}
</box>

### 4.5 `check`

这是必须在执行实验前自动调用的门禁，而不是可选的检索工具。

输入应采用结构化计划：

```json
{
  "challenge": "sprint",
  "baseline": "CURRENT_CHAMPION",
  "method": "reward_shaping",
  "changes": {
    "w_smooth": {
      "from": 0.2,
      "to": 0.1
    }
  },
  "budget_minutes": 20,
  "evaluation_protocol": "PRE_REGISTERED"
}
```

输出状态：

| 状态 | 执行行为 |
|---|---|
| ALLOW | 未发现已知冲突，可按计划执行 |
| WARN | 存在类似失败、反例或不完整条件 |
| BLOCK | 命中有效硬排除或强制门禁 |
| UNKNOWN | 无法解析计划或判断适用条件 |

`ALLOW` 不等于预计成功，只意味着没有触发已知阻断规则。

**文献依据：** Agarwal 2021 支持将统计不确定性纳入决策；Engstrom 2020 支持对实现差异进行检查。具体 CLI 设计及门禁规则是我的判断。

---

## 5. 真正为 Agent 推理服务的字段

**裁决：对现有 40+ 实体类型开展一次字段级重构，而不是继续增加描述字段。**

核心标准是：删除这个字段，会不会改变 Agent 的下一次行动？

| 字段 | 推理价值 | 优先级 |
|---|---|---|
| scope | 判断知识作用范围 | 必须 |
| preconditions | 判断当前环境是否满足条件 | 必须 |
| invalidators | 确定知识何时失效 | 必须 |
| intervention | 知道实际改变了什么 | 必须 |
| comparator | 知道和什么基线比较 | 必须 |
| expected_effect | 判断预测方向 | 必须 |
| effect_size | 判断收益大小 | 必须 |
| uncertainty | 判断证据强度 | 必须 |
| falsification_rule | 知道如何推翻知识 | 必须 |
| counterexamples | 发现反例 | 必须 |
| next_test | 驱动下一次实验 | 必须 |
| compute_cost | 分配实验预算 | 高 |
| failure_signature | 识别重复失败 | 高 |
| transfer_conditions | 判断迁移能力 | 高 |
| dependency_fingerprint | 判断环境变化导致的知识过期 | 高 |
| source_locator | 定位原始文献证据 | 高 |
| sha256 | 工件完整性验证 | 高 |
| prose_summary | 自然语言解释 | 低 |
| formatting_metadata | 人类阅读体验 | 可删除 |

### 最关键的新字段：机器可执行的 Scope

现有的 Scope 如果只是自然语言，就无法自动推理。

建议升级成类型化条件：

```json
{
  "scope": {
    "challenge_family": ["locomotion"],
    "algorithm": ["PPO"],
    "architecture_compatible": true,
    "optimizer_compatible": true
  },
  "effect": {
    "metric": "task_score",
    "direction": "IMPROVE"
  },
  "applicability": {
    "all": [
      {
        "field": "optimizer_compatible",
        "op": "eq",
        "value": true
      }
    ]
  }
}
```

条件使用受限 DSL，由 Python 解释器执行。不要使用自由文本表达式，也不要使用 `eval()`。

适用性判断必须采用三值逻辑：

- `TRUE`：条件明确成立。
- `FALSE`：条件明确不成立。
- `UNKNOWN`：缺少必要事实。

不能把缺少证据解释为条件成立。

### 5.1 六条最小推理规则

这六条规则足以启动第一版推理引擎。

| Rule | 输入 | 推导结果 |
|---|---|---|
| R01 适用性 | Claim + 当前 Scope | 知识是否适用 |
| R02 排除匹配 | Plan + EXC | ALLOW / WARN / BLOCK / UNKNOWN |
| R03 反例约束 | Claim + CEX | 降低可信度或限制范围 |
| R04 模式归纳 | 多个独立 Claim | 产生候选 Pattern |
| R05 迁移推断 | Pattern + 新 Scope | 推荐验证或限定复用 |
| R06 知识失效 | 依赖版本变化 | 标记 STALE 并要求重评 |

第一版不需要复杂的图神经网络、向量数据库或者训练新的推理模型。

确定性规则负责事实与约束，LLM 负责提出新假设和解释未知问题。两者不能颠倒。

---

## 6. 活榜：实时连接为优先，历史快照为事实源

**裁决：采用实时读取 + 不可变快照混合模式。**

<card>
  <svg viewBox="0 0 340 165" width="100%">
    <rect x="84" y="5" width="172" height="28" rx="5" fill="#64748b" fillOpacity=".1" stroke="#64748b"/>
    <text x="170" y="23" textAnchor="middle" fontSize="11" fill="currentColor">Official Leaderboard</text>
    <path d="M170 33V48" stroke="#64748b"/>
    <rect x="84" y="48" width="172" height="28" rx="5" fill="#0d9488" fillOpacity=".1" stroke="#0d9488"/>
    <text x="170" y="66" textAnchor="middle" fontSize="11" fill="currentColor">Leaderboard Adapter</text>
    <path d="M170 76V90H80V102M170 90H260V102" stroke="#64748b" fill="none"/>
    <rect x="5" y="102" width="150" height="34" rx="5" fill="#64748b" fillOpacity=".08" stroke="#64748b"/>
    <rect x="185" y="102" width="150" height="34" rx="5" fill="#64748b" fillOpacity=".08" stroke="#64748b"/>
    <text x="80" y="116" textAnchor="middle" fontSize="10" fill="currentColor">最新状态缓存</text>
    <text x="80" y="128" textAnchor="middle" fontSize="9" fill="currentColor">Agent 决策</text>
    <text x="260" y="116" textAnchor="middle" fontSize="10" fill="currentColor">不可变历史快照</text>
    <text x="260" y="128" textAnchor="middle" fontSize="9" fill="currentColor">JSONL 事实源</text>
    <text x="170" y="155" fontSize="10" textAnchor="middle" fill="currentColor">读取失败 → STALE / UNKNOWN，不伪造实时排名</text>
  </svg>
</card>

建议规则：

| 触发条件 | 动作 |
|---|---|
| Agent 启动新赛事 | 尝试刷新榜单 |
| 调用 brief | 缓存过期则刷新 |
| 官方提交完成 | 强制刷新 |
| 开始排名相关决策 | 检查榜单时效 |
| 网络或接口失败 | 保留历史快照并标记过期 |

初始 TTL 可设为 15 分钟，后续按接口限制及赛事变化频率调整。

榜单还必须分开维护三种冠军：

- `global_champion`：官方全局冠军。
- `own_submitted_champion`：我方最佳已提交成绩。
- `own_local_champion`：本地通过门禁的最佳策略。

目前没有提供真实 leaderboard 接口或数据格式，因此本次不能确认可用 API，也不能确认 2026-12-02 的真实榜位。

**依据：我的工程判断。**

---

## 7. 补上你没有提出的核心能力：知识更新与实验选择

如果只完成前面六项，KB 依然只是一个具备一定推理能力的只读系统。

对于无人类交互的自主 Agent，更重要的是它能够通过实验不断更新知识。

<card>
  <svg viewBox="0 0 340 284" width="100%">
    <defs><marker id="ar7" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#64748b"/></marker></defs>
    {#each [{x:112,y:7,t:"读取知识",s:"brief"},{x:227,y:65,t:"提出假设",s:"Hypothesis"},{x:227,y:173,t:"检查与执行",s:"check + run"},{x:112,y:232,t:"独立评测",s:"Evaluation"},{x:0,y:173,t:"更新知识",s:"Claim / CEX"},{x:0,y:65,t:"抽象模式",s:"Pattern"}] as n}
      <rect x={n.x+2} y={n.y} width="110" height="43" rx="6" stroke="#64748b" fill="#64748b" fillOpacity=".08"/>
      <text x={n.x+57} y={n.y+17} fontSize="11" fontWeight="bold" textAnchor="middle" fill="currentColor">{n.t}</text>
      <text x={n.x+57} y={n.y+32} fontSize="9" textAnchor="middle" fill="currentColor">{n.s}</text>
    {/each}
    <g stroke="#64748b" fill="none" markerEnd="url(#ar7)">
      <path d="M224 29Q282 29 282 65"/><path d="M284 108V173"/>
      <path d="M284 216Q284 253 224 253"/><path d="M114 253Q57 253 57 216"/>
      <path d="M57 173V108"/><path d="M57 65Q57 29 114 29"/>
    </g>
    <circle cx="170" cy="141" r="47" stroke="#0d9488" fill="#0d9488" fillOpacity=".08"/>
    <text x="170" y="137" textAnchor="middle" fontSize="14" fontWeight="bold" fill="#0d9488">KB</text>
    <text x="170" y="154" textAnchor="middle" fontSize="10" fill="currentColor">持续积累知识</text>
    <g stroke="#0d9488" strokeDasharray="3 3" opacity=".55"><path d="M170 94V50M170 188V232M125 141H80M215 141H260"/></g>
  </svg>
</card>

### 7.1 自动更新知识

实验结束之后，Agent 必须执行知识更新事务。

| 实验结果 | KB 行为 |
|---|---|
| 符合假设且通过门禁 | 生成或晋升 Claim |
| 与预测相反 | 生成 Counterexample |
| 显示方法在特定条件下失效 | 缩小 Scope |
| 证据不足 | 保留 Hypothesis |
| 实验本身无效 | 记录实验缺陷，不产生效果结论 |
| 新旧知识冲突 | 保留两方证据，触发冲突解析 |
| 多赛事独立验证 | 尝试晋升 Pattern |

特别禁止将一次实验失败直接自动转换成永久 Exclusion。

### 7.2 下一步实验推荐

可以先采用一个简单的启发式排序函数：

\[
Priority =
\frac{w_1G+w_2I+w_3T}
{C+\epsilon}
(1-R)
\]

其中：

- \(G\)：预计性能收益。
- \(I\)：预计信息增益。
- \(T\)：预计知识复用价值。
- \(C\)：计算成本。
- \(R\)：重复失败或违反条件的风险。

所有评分必须来自明确的估计依据，并且统一量纲。缺少依据时返回 UNKNOWN，而不是编造概率。

**这是我的设计判断，不是经过验证的最优实验选择公式。** 第一版只需要作为候选实验的排序依据，不需要将其作为强制执行策略。

---

## 8. 排除推理演示

以下是一个模拟的 `check` 规则匹配器，用于说明为什么 Scope、Counterexample 和 Exclusion 必须结构化。

{@body const [challenge,setChallenge]=DIL.useState("sprint")}
{@body const [method,setMethod]=DIL.useState("resume")}
{@body const [compat,setCompat]=DIL.useState("yes")}
{@body const [evidence,setEvidence]=DIL.useState("single")}
{@body const result=method==="resume"?(compat==="no"?["BLOCK","模型或优化器状态不兼容，禁止直接全状态恢复。"]:compat==="unknown"?["UNKNOWN","缺少兼容性证据，需要先检查依赖。"]:["ALLOW","满足本示例的恢复条件，未触发硬排除。"]):method==="transfer"?["WARN","跨赛事策略迁移需要独立目标赛事验证，不能直接晋升。"]:evidence==="single"?["BLOCK","单次观测不足以晋升冠军策略；探索实验本身仍可执行。"]:["ALLOW","满足本示例的评测隔离要求，尚需验证具体统计门禁。"]}
<card gap={3}>
  <title size="lg">KB 推理沙箱</title>
  <caption>演示规则，不读取真实 KB，也不代表当前实际 Exclusion。</caption>
  <label>当前赛事</label>
  <radio-group value={challenge} onChange={setChallenge} direction="row">
    <radio value="sprint">Sprint</radio>
    <radio value="saucer">Saucer</radio>
    <radio value="steps">Steps</radio>
  </radio-group>
  <label>计划动作</label>
  <radio-group direction="col" value={method} onChange={setMethod}>
    <radio value="resume">全状态 Resume</radio>
    <radio value="transfer">直接复用其他赛事策略</radio>
    <radio value="promote">晋升候选策略为 Champion</radio>
  </radio-group>
  {#if method==="resume"}
    <label>模型与优化器状态是否兼容？</label>
    <radio-group value={compat} onChange={setCompat} direction="row">
      <radio value="yes">兼容</radio>
      <radio value="no">不兼容</radio>
      <radio value="unknown">未知</radio>
    </radio-group>
  {:else if method==="promote"}
    <label>评测证据</label>
    <radio-group value={evidence} onChange={setEvidence} direction="col">
      <radio value="single">单次观测</radio>
      <radio value="heldout">独立评测协议</radio>
    </radio-group>
  {/if}
  <divider/>
  <row align="center">
    <title size="lg" color={result[0]==="BLOCK"?"danger":result[0]==="ALLOW"?"success":"warning"}>{result[0]}</title>
    <spacer/>
    <caption>{challenge.toUpperCase()}</caption>
  </row>
  {result[1]}
  <box background="surface-secondary" radius="md" padding={2}>
    <caption>推导路径</caption>
    <text size="sm">Plan → Scope → {method==="resume"?"Compatibility":method==="transfer"?"Transfer Conditions":"Evaluation Protocol"} → Gate → Verdict</text>
  </box>
</card>

这种推理无需消耗 LLM token，就能够在训练执行前发现已知问题。LLM 只需要负责将复杂自然语言计划转换成结构化计划，并提出规则之外的新假设。

---

## 9. 实施计划

建议单次重构控制在四个工作包内，不启动新的大型知识图谱工程。

<box gap={2}>
  {#each [{id:"WP1",name:"语义层修复",days:"2–3 天",tasks:"修复证据链；Scope DSL；Pattern/Mechanism；文献语义关系",gate:"所有 ACTIVE Claim 均有明确证据状态"},{id:"WP2",name:"确定性推理引擎",days:"2–3 天",tasks:"适用性判断；EXC 匹配；CEX 约束；迁移判断；五命令接口",gate:"所有预注册推理测试通过"},{id:"WP3",name:"知识学习与榜单",days:"1–2 天",tasks:"自动知识更新；榜单 Adapter；过期检测；brief 实验推荐",gate:"完整执行一次自主学习闭环"},{id:"WP4",name:"独立盲测",days:"1–2 天",tasks:"隐藏计划测试；跨赛事留出；旧 KB 对照；消融实验",gate:"证明 KB 推理产生实际收益"}] as w,i}
    <row align="start" gap={3}>
      <box background="surface-secondary" radius="md" padding={2} width="48px" align="center">
        **{w.id}**
      </box>
      <box flex={1} gap={1}>
        <row align="center">
          **{w.name}**
          <spacer/>
          <caption>{w.days}</caption>
        </row>
        <text size="sm">{w.tasks}</text>
        <caption>门禁：{w.gate}</caption>
      </box>
    </row>
    {#if i<3}<divider/>{/if}
  {/each}
</box>

以上周期是给实施 Agent 的工作量规划建议，不是实际测量结果。

建议新增代码保持克制：

```text
kb/
  ontology/
    ontology.json
    rules.json
  data/
    patterns.jsonl
    mechanisms.jsonl
    ...existing files

scripts/kb/
  build.py
  query.py
  validate.py
  test_gates.py
  inference.py
  planner.py
  learn.py
  leaderboard.py
  test_reasoning.py
```

原有 JSONL 继续保留，通过可回滚迁移完成结构升级。

---

## 10. 最终验收：必须证明推理比检索更有价值

建议实施三个对照组，使用相同 Agent、相同模型、相同测试任务、相同 token 与计算预算。

| 组别 | 知识能力 |
|---|---|
| A | 原有 KB + 原有查询 |
| B | 新结构 + 查询，无推理规则 |
| C | 新结构 + 查询 + 推理规则 |

这样才能区分收益究竟来自数据整理，还是来自真正的推理能力。

### 建议冻结的验收指标

| 指标 | 建议门禁 |
|---|---:|
| 已知硬排除检出率 | 100% |
| 合法计划误阻断率 | ≤5% |
| UNKNOWN 被错误推导为 TRUE | 0 |
| 未验证模式被标记为已验证 | 0 |
| 跨赛事错误知识迁移 | 0 次错误自动放行 |
| ACTIVE Claim 证据状态覆盖率 | 100% |
| 派生推理结果可复现率 | 100% |
| 重复失败实验数量 | 相比 A 组降低 ≥50% |
| 实验推荐有效性 | C 组优于 A、B |
| Briefing 默认上下文 | 建议 ≤2000 tokens |

这些是拟议工程门禁，而不是文献给出的标准值。最后两组真实收益指标需要通过留出任务和受控实验确认。

依据 Agarwal 2021，不应仅凭一次 Agent 运行成功就宣布推理架构有效，应报告多次测试的不确定性。<Cite ref="turn104510search22"/>

## 最终裁决汇总

| 评审问题 | 裁决 |
|---|---|
| 保留三层存储架构 | PASS |
| 迁移至单一图数据库 | REJECT |
| 新增 Pattern / Mechanism | GO |
| 文献连接可证伪假设 | GO |
| 五个查询命令 | PASS |
| 确定性推理运行时 | MUST |
| 实时榜单与不可变快照 | GO |
| 自动知识更新 | MUST |
| 自动知识跨项目晋升 | CONDITIONAL GO |
| KB v3.0 正式冻结 | HOLD，等待盲测 |

**文献核实限制：** 本次收到的是 26 篇文献的部分名称和标识，而非完整文献目录或 KB 原始内容。我核实了能够明确定位的八项核心 RL/locomotion 研究；Prechelt 作为待精确核对的早停研究处理。WANG2020、Siekmann2021 及 `vel-tracking`、`gait-refree`、`rot-platform`、`spin-pens` 等尚未确认具体出处，不应编造其研究结论。实施前应由 Agent 完成全部 26 篇文献的结构化提取，记录章节定位、适用条件、实验结论与本项目推导之间的区别。

**我对这个 KB 的最终定位，不是知识图谱，也不是实验管理工具，而是 Autonomous Research Knowledge Engine（自主研究知识引擎）。**

它的终极产物不是一个越来越大的数据库，而是一个随着实验次数增加，越来越少重复犯错、越来越善于选择下一次实验的 Agent。<MemoryCite />