**WHEELR37-1**

# Wheel r37 θ-curriculum 链 · W1 正式收口裁决

**总体裁决：CLOSE_WITH_OPEN_HYPOTHESIS**

本轮应当正式收口，停止 r37 θ-curriculum 连续链的实验推进，保留 G2 的有效研究成果，但不确认 θ-curriculum 机制有效，不确认跨面板泛化，不批准候选晋级，不授权新训练。

这里必须区分三个不同层次的结论：

- **竞技表现层**：预注册终点候选相对历史基线的 G2 PASS 成立。
- **干预效果层**：相对有效的匹配步数 E0，S/H 池存在改善证据，但 F 池方向反转，未建立稳定的跨面板收益。
- **机制解释层**：G1 未执行，角度改善、轮缘速度改善及 washout 后机制保留均未得到验证，机制假设仍为 OPEN。

本次评审依据咨询包提供的读数、预注册条款及审计结果进行逻辑与研究方法复核，不声称独立读取仓内原始 JSON、复算逐种子数据或核验文件哈希。

---

## 一、SOP §2.1：本轮事实

### 1.1 核心实验结果

<card gap={3}>
  <caption>预注册主候选 · ckpt-75005952 · 75M 终点</caption>
  <grid columns={2}>
    <grid-item>
      <caption>G2 · 历史基线</caption>
      <title size="2xl" color="success" tabularNums={true}>−116.88 ms</title>
      <text color="success" size="sm">PASS</text>
    </grid-item>
    <grid-item>
      <caption>G2 · 匹配步数 E0</caption>
      <title size="2xl" tabularNums={true}>−68.75 ms</title>
      <text size="sm" color="secondary">未达实质门槛</text>
    </grid-item>
    <grid-item>
      <caption>G3-H · 匹配步数 E0</caption>
      <title size="2xl" color="success" tabularNums={true}>−359.38 ms</title>
      <text size="sm">方向门 PASS</text>
    </grid-item>
    <grid-item>
      <caption>G3-F · 匹配步数 E0</caption>
      <title size="2xl" color="danger" tabularNums={true}>+246.25 ms</title>
      <text color="danger" size="sm">方向门 FAIL</text>
    </grid-item>
  </grid>
  <divider/>
  <text weight="medium" size="sm">全量配对均值与 paired-t 95% CI</text>
  <svg viewBox="0 0 340 210" width="100%">
    {#each [-800,-400,0,400,800] as tick}
      <line x1={107+(tick+850)/1700*218} x2={107+(tick+850)/1700*218} y1="17" y2="174" stroke={tick===0?"#888888":"#888888"} strokeOpacity={tick===0?0.85:0.15} strokeDasharray={tick===0?"4 3":"0"}/>
      <text x={107+(tick+850)/1700*218} y="190" fontSize="9" fill="currentColor" textAnchor="middle">{tick}</text>
    {/each}
    {#each [{name:"G2 历史基线",m:-116.88,l:-201,u:-32.7,c:"#25835b"},{name:"G2 匹配 E0",m:-68.75,l:-123.8,u:-13.7,c:"#64748b"},{name:"G3-H",m:-359.38,l:-768.1,u:49.4,c:"#25835b"},{name:"G3-F",m:246.25,l:-278.3,u:770.8,c:"#c24141"}] as d,i}
      <text x="2" y={35+i*40} fontSize="11" fill="currentColor">{d.name}</text>
      <line x1={107+(d.l+850)/1700*218} x2={107+(d.u+850)/1700*218} y1={31+i*40} y2={31+i*40} stroke={d.c} strokeWidth="2.5"/>
      {#each [d.l,d.u] as e}
        <line x1={107+(e+850)/1700*218} x2={107+(e+850)/1700*218} y1={26+i*40} y2={36+i*40} stroke={d.c} strokeWidth="1.5"/>
      {/each}
      <circle cx={107+(d.m+850)/1700*218} cy={31+i*40} r="4.5" fill={d.c}/>
    {/each}
    <text x="216" y="205" fontSize="10" fill="currentColor" textAnchor="middle">配对时间差 Δ（ms），负值为改善</text>
  </svg>
  <caption>第一腿使用历史基线，其余三腿使用匹配步数 E0；不同参照不得直接合并为同一个效应估计。</caption>
</card>

实验最重要的发现不是 G2 PASS 本身，而是**历史基线改善、匹配对照改善、独立面板泛化和机制有效性四者发生了分离**。

这说明原有分层门禁设计具有实际价值。如果实验仅在 G2 收口，就可能把一个局部有效的候选错误认定为稳定有效的训练方法。

### 1.2 连续链的训练轨迹

<card gap={2}>
  <text weight="medium">θ-curriculum 边界 TS 读数</text>
  <svg viewBox="0 0 340 205" width="100%">
    <rect x="36" y="28" width="218" height="125" fill="#64748b" opacity="0.07"/>
    <rect x="254" y="28" width="27.5" height="125" fill="#d97706" opacity="0.10"/>
    <rect x="281.5" y="28" width="27.5" height="125" fill="#25835b" opacity="0.10"/>
    {#each [5.1,5.2,5.3,5.4,5.5] as t}
      <line x1="36" x2="309" y1={153-(t-5.1)/0.4*125} y2={153-(t-5.1)/0.4*125} stroke="currentColor" opacity="0.12"/>
      <text x="29" y={157-(t-5.1)/0.4*125} fontSize="9" fill="currentColor" textAnchor="end">{t.toFixed(1)}</text>
    {/each}
    <line x1="36" x2="309" y1={153-(5.32-5.1)/0.4*125} y2={153-(5.32-5.1)/0.4*125} stroke="#888888" strokeDasharray="5 3"/>
    <text x="40" y="80" fill="currentColor" fontSize="9">历史 TS 基线 5.32</text>
    <polyline points="90.6,53 145.2,114.72 199.8,105.34" fill="none" stroke="#64748b" strokeWidth="2"/>
    <polyline points="281.7,97.53 309,72.53" fill="none" stroke="#64748b" strokeWidth="2"/>
    {#each [{x:15,y:5.42},{x:30,y:5.2225},{x:45,y:5.2525},{x:67.5,y:5.2775},{x:75,y:5.3575}] as p}
      <circle cx={36+p.x/75*273} cy={153-(p.y-5.1)/0.4*125} r="4" fill="#64748b"/>
      <text x={36+p.x/75*273} y={143-(p.y-5.1)/0.4*125} fontSize="9" textAnchor="middle" fill="currentColor">{p.y.toFixed(3)}</text>
    {/each}
    <circle cx={36+41.500672/75*273} cy={153-(5.1475-5.1)/0.4*125} r="4.5" fill="#d97706"/>
    <text x="188" y="148" fontSize="9" fill="#d97706" textAnchor="middle">TS-best</text>
    <line x1="254.4" x2="254.4" y1="28" y2="153" stroke="#888888" strokeDasharray="3 3"/>
    <text x="248" y="45" fontSize="9" fill="currentColor" textAnchor="end">60M 缺测</text>
    {#each [0,15,30,45,60,75] as t}
      <text x={36+t/75*273} y="169" fontSize="9" textAnchor="middle" fill="currentColor">{t}M</text>
    {/each}
    <text x="145" y="18" fontSize="10" textAnchor="middle" fill="currentColor">E1 角度课程</text>
    <text x="269" y="18" fontSize="9" textAnchor="middle" fill="#d97706">衰减</text>
    <text x="307" y="18" fontSize="9" textAnchor="middle" fill="#25835b">洗脱</text>
    <text x="170" y="191" fontSize="10" textAnchor="middle" fill="currentColor">环境步数</text>
  </svg>
  <caption>TS 开发池 best-8-of-16 读数。60M 缺测处不插值；75M 终点存在一次 DNF。</caption>
</card>

轨迹支持以下描述性事实：

1. E1 中间阶段曾出现较好的 TS 竞技成绩。
2. 最佳 TS checkpoint 并非预注册的最终 checkpoint。
3. 衰减及 washout 结束后，终点 TS 表现弱于若干中间阶段。
4. 终点在 TS 池出现完赛率和全量均值恶化。

但是，不能据此认定 washout 导致了能力遗忘，也不能认定角度惩罚在 E1-c 阶段达到了最优强度。连续链中训练步数、θ 阈值、λ、策略历史和训练随机性相互耦合，尚不具备独立归因条件。

---

## 二、SOP §2.2：预注册判据对照

### 2.1 逐门裁决

| 门禁 | 冻结要求 | 实际结果 | GPT 裁决 |
|---|---|---|---|
| 训练剂量 | 步数差≤0.35% | 0.306% | PASS |
| G1 机制门 | 角度、速度、工作区、保留率 | 未执行 | NOT_RUN |
| G2 主门 | Δ≤−84ms，t-CI 上界低于0 | −116.88ms，上界−32.7ms | PASS |
| G2 第二腿 | 匹配 E0 并报 | −68.75ms | 并报合规，未达实质门槛 |
| G3-H | Δ低于0 | −359.38ms | PASS |
| G3-F | Δ低于0 | +246.25ms | FAIL |
| TS 末测 | 开发池回归检查 | 均值及尾部恶化 | 不利证据 |
| 现役晋级门 | 独立晋级合同 | 本轮未建立 | NOT_ESTABLISHED |
| 官方提交 | 需相应授权 | 未提交 | 合规 |

### 2.2 G2 PASS 是否成立？

**CONFIRM，成立。**

主候选在预注册的 32 个种子全量配对评估中：

- 点估计改善 116.88ms，超过 84ms 门槛 32.88ms；
- paired-t CI 上界为 −32.7ms；
- bootstrap CI 同样排除零；
- 32/32 完赛；
- 未发生见到 S 池结果后替换主候选的行为。

但应注意一个统计表述边界：G2 合同要求的是**点估计达到84ms实质门槛，同时置信区间排除零**，并不要求置信区间整体超过84ms。

因此可以说满足预注册 G2 合同，不能说已经以95%置信度证明真实改善至少84ms。

### 2.3 第二腿的处理是否正确？

**CONFIRM，并报处置正确。**

匹配步数 E0 的改善量为68.75ms，两种 CI 均排除零，但点估计未达到84ms实质门槛。

这条腿对于理解干预效果，比单纯与历史基线比较更重要，因为它控制了额外训练剂量。

在三个 checkpoint 使用相同 S 池及 DNF 计分口径的前提下，可以进行如下算术分解：

<card gap={3}>
  <text weight="medium">历史基线改善的描述性分解</text>
  <row align="center">
    <box flex={1} gap={1}>
      <caption>E0 继续训练对应改善</caption>
      <title size="xl" tabularNums={true}>48.13 ms</title>
    </box>
    <title size="lg">+</title>
    <box flex={1} gap={1}>
      <caption>θ 链相对 E0 增量</caption>
      <title size="xl" tabularNums={true}>68.75 ms</title>
    </box>
  </row>
  <box direction="row" height={24} radius="sm" clip={true} gap={0}>
    <box background="#94a3b8" width="41.18%"/>
    <box background="#25835b" width="58.82%"/>
  </box>
  <row>
    <caption>41.2%</caption>
    <spacer/>
    <caption>58.8%</caption>
  </row>
  <divider/>
  <row align="center">
    **总观察改善**
    <spacer/>
    <title size="xl" tabularNums={true}>116.88 ms</title>
  </row>
  <caption>这是同池配对均值的算术恒等分解，不是已经识别的因果贡献比例。</caption>
</card>

如果忽略 E0，就可能把继续训练本身带来的48.13ms改善也全部归功于 θ-curriculum。

需要强调：第二腿未达门槛，不构成对原 G2 PASS 的追溯否决。否则就是事后改变冻结合同。

### 2.4 G3-H 与 G3-F 的处理

**CONFIRM，顺序及停机判定正确。**

H 门冻结要求仅为配对均值方向为负，而不是 CI 排除零。因此 H PASS 合法，随后访问 F 合法。

H 的 paired-t CI 含零、bootstrap CI 不含零，说明结论对统计方法存在一定敏感性。两种结果必须并列报告，不能事后选择有利的 CI 作为正式判据。

F 的点估计为正，因此直接违反冻结方向门。即使 F 的置信区间跨零，也不能将 FAIL 改判为 INCONCLUSIVE。

这里要区分：

| 判断对象 | 裁决 |
|---|---|
| F 是否满足冻结合同 | 明确 FAIL |
| F 是否统计显著地变差 | 未建立 |
| 是否证明真实总体效应必然为负 | 未建立 |
| 是否可以继续晋级 | 不可以 |

**门禁失败是确定的，关于总体真实效应的统计判断仍有不确定性。**

---

## 三、SOP §2.3：对既有结论的影响

### 3.1 θ-curriculum 是否可以称为机制有效？

不可以。

本轮至少涉及四个不同的研究命题，必须分别结算。

| 命题 | 裁决 | 依据 |
|---|---|---|
| 75M 终点相对历史基线达到 G2 | CONFIRM | 冻结门通过 |
| θ 链相对匹配 E0 在 S 池有改善 | CONFIRM | 同池配对读数及 CI |
| 当前 θ 链通过预注册泛化合同 | FALSIFY | G3-F FAIL |
| θ 惩罚通过角度及轮缘速度机制改善竞技表现 | INCONCLUSIVE / OPEN | G1 未执行 |

这里的 FALSIFY 仅针对**本候选满足预注册泛化合同这一命题**，不是对所有 θ-curriculum 方法的普遍否证。

建议将知识库中的核心结论冻结为：

> 在固定初始化、seed 741 和预注册75M训练预算下，θ-curriculum 连续链终点候选通过相对历史基线的 G2 研究门，并在 S/H 池相对匹配步数 E0 获得方向性改善；但在最终保留 F 池违反方向门，未满足预注册跨面板泛化合同。由于 G1 未执行，角度及轮缘速度机制和 washout 保留假设仍未得到验证。

### 3.2 §6.5 稳健资格门与 select-best 选择偏置

<card gap={3}>
  <text weight="medium">TS 开发池与 S 冻结门的候选排序</text>
  <svg viewBox="0 0 340 205" width="100%">
    <text x="70" y="17" fontSize="11" textAnchor="middle" fill="currentColor">TS 排名</text>
    <text x="270" y="17" fontSize="11" textAnchor="middle" fill="currentColor">S 全量配对排名</text>
    {#each [{a:1,b:1,c:"#d97706"},{a:2,b:3,c:"#b45353"},{a:3,b:2,c:"#25835b"}] as d}
      <line x1="83" y1={47+(d.a-1)*58} x2="257" y2={47+(d.b-1)*58} stroke={d.c} strokeWidth="2.5" opacity="0.8"/>
      <circle cx="83" cy={47+(d.a-1)*58} r="5" fill={d.c}/>
      <circle cx="257" cy={47+(d.b-1)*58} r="5" fill={d.c}/>
    {/each}
    <text x="71" y="44" fontSize="11" textAnchor="end" fill="currentColor">5.1475</text>
    <text x="71" y="102" fontSize="11" textAnchor="end" fill="currentColor">5.1825</text>
    <text x="71" y="160" fontSize="11" textAnchor="end" fill="currentColor">5.3575</text>
    <text x="269" y="44" fontSize="11" fill="currentColor">−123.1</text>
    <text x="269" y="102" fontSize="11" fill="currentColor">−116.9</text>
    <text x="269" y="160" fontSize="11" fill="currentColor">+28.1</text>
    <text x="70" y="191" fontSize="10" textAnchor="middle" fill="currentColor">best-8 (s)</text>
    <text x="270" y="191" fontSize="10" textAnchor="middle" fill="currentColor">Δ均值 (ms)</text>
  </svg>
  <row align="center">
    <box size="10px" radius="full" background="#d97706"/>
    <text size="sm">旧规则 select-best</text>
  </row>
  <row align="center">
    <box size="10px" radius="full" background="#b45353"/>
    <text size="sm">§6.5 稳健资格门冠军</text>
  </row>
  <row align="center">
    <box size="10px" radius="full" background="#25835b"/>
    <text size="sm">预注册75M终点</text>
  </row>
  <caption>仅比较这三个已登记候选；两侧使用不同统计量，因此不是同指标排名相关性检验。</caption>
</card>

本轮选择治理总体正确，特别是没有因为旧规则 select-best 在 S 池表现更好，就将其替换为正式候选。

但需要修订两个容易过度解释的结论。

**第一，§6.5 稳健资格门不是泛化保证。**

`finished==16` 只说明候选在16个指定开发种子上全部完赛。它能够约束开发阶段的完赛表现，却不能保证未见种子的尾部风险。

而且通过资格门后仍然优先最小化 `result`，全量 mean 和 worst 只是后续排序键。这个规则本质上仍然以 best-half 成绩为主，并不是完整意义上的稳健风险优化。

建议正式名称改为：

**开发池完赛资格约束（Development-panel Completion Eligibility Gate）。**

**第二，本轮不能普遍否证 TS 池的选择能力。**

资格门冠军从 TS 池表现良好变成 S 池均值为正、尾部更差，是一个有价值的选择失效实例。但它同时可能受到以下因素影响：开发池样本量较小、99次重复候选选择、指标不一致、候选之间高度相关，以及种子难度差异。

目前可以确认的是：

> TS 选择出的开发池资格门冠军，未能在本次 S 池复现相应的全量配对优势。

不能确认 TS 池总体没有选择能力，也不能确认旧 select-best 比新资格门更优。后者同样是经过开发池选择的候选，而且没有经过本轮完整 H/F 确认。

### 3.3 E0 对照有效性更正

**裁决：CONFIRM 对照有效性；REVISE 对照命名。**

三条证据构成了较强的相互补充关系。

| 证据 | 解决的问题 | 评审 |
|---|---|---|
| Q1 manifest 差异定位 | 运行时究竟哪些源码不同 | 支持 |
| Q2 历史源码恢复及逐 hunk 审计 | 差异是否影响 baseline 路径 | 支持 |
| Q3 重建曲线复现 | baseline 行为是否实际发生漂移 | 强支持 |
| 三条腿逐种子相同 | 最终统计是否受 E0 身份替换影响 | 强支持 |

据此，应当撤销原始 E0 只能作为旁证的旧结论，恢复其作为本轮有效匹配对照的地位。

但是，不能称其为严格的“同代码字节对照”，因为三个源码文件的字节确实不同。

建议使用以下正式术语：

**经运行路径等价审计与行为复现验证的匹配对照（Behaviorally Equivalent Matched Control）。**

这一证据强度足以支持本轮冻结统计口径下的 E0 比较，不等于证明所有内部训练状态、优化器状态及未观测行为完全一致。

残余风险如下：

- 35个共同步数上的四项指标完全一致，不等于完整训练轨迹逐位一致。
- 序列化字节不同不直接否定行为等价，但不能据此宣称 checkpoint 字节级可复现。
- 60M TS 缺测影响阶段边界诊断，不直接推翻终点配对对照。
- 33个共同点与35个共同点属于不同快照口径，应同时保留来源及时间，不应覆盖原审计记录。

原 E0 无效的旧判断应以 erratum 更正，而不是静默删除。

---

## 四、SOP §2.4：未解释残余与过度声明审计

### 4.1 F 池的反向结果是本轮最重要的未解释残余

F 池有一个值得重点研究的现象：64个种子中，候选在40个种子上更快，却在全量均值上落后246.25ms。

<card gap={3}>
  <text weight="medium">G3-F · 胜负频率与平均收益分离</text>
  <row align="center">
    <title size="2xl" color="success">62.5%</title>
    <spacer/>
    <title size="2xl" color="danger">37.5%</title>
  </row>
  <box direction="row" height={28} radius="sm" clip={true} gap={0}>
    <box background="#25835b" width="62.5%"/>
    <box background="#c24141" width="37.5%"/>
  </box>
  <row>
    <caption>40 个种子更快</caption>
    <spacer/>
    <caption>24 个种子更慢</caption>
  </row>
  <divider/>
  <row align="center">
    <text>全量平均时间差</text>
    <spacer/>
    <title size="xl" color="danger">+246.25 ms</title>
  </row>
  <grid columns={2}>
    <grid-item>
      <caption>θ 链 DNF</caption>
      <title size="xl">2/64</title>
    </grid-item>
    <grid-item>
      <caption>E0 DNF</caption>
      <title size="xl">1/64</title>
    </grid-item>
  </grid>
</card>

这意味着当前策略可能存在收益与损失不对称：较多场景中的小幅改善，被少数场景中的较大损失抵消。

但仅凭现有聚合数据，还不能判断这些损失究竟主要来自 DNF、非 DNF 慢速尾部、初始状态差异，还是某种特定运动模式。

尤其需要修正 DNF 敏感性分析的解释：

**剔除参照 DNF 后得到 +381.3ms，并不能证明排除 DNF 影响后候选仍然更差。**

因为此操作只移除了对候选有利的参照 DNF，却保留了候选自身的两次 DNF。

该分析可以作为单侧敏感性诊断，但不能称为 DNF 中性分析。

建议基于现有逐种子产物补充一张完整的分解表：

| 分解对象 | 用途 |
|---|---|
| 全64种子，DNF=15s | 唯一正式冻结判据 |
| 双方均完赛子集 | 诊断完赛条件下的时间差 |
| 仅候选 DNF | 量化候选失效贡献 |
| 仅参照 DNF | 量化参照失效贡献 |
| 双方均 DNF | 完赛失败重合情况 |
| 配对差中位数、P90、最差值 | 识别尾部损失结构 |

双方均完赛子集存在结果条件化选择问题，因此仍然只能用于诊断，不能替换正式 F 门。

### 4.2 应保留 OPEN 的研究假设

| ID | 假设 | 状态 |
|---|---|---|
| H-θ-01 | 单侧角度惩罚确实提升稳态轮缘角度 | OPEN |
| H-θ-02 | 角度改善进一步带来轮缘速度改善 | OPEN |
| H-θ-03 | washout 后仍保留至少70%的角度增益 | OPEN |
| H-θ-04 | F 池反向主要由尾部失效而非普遍退化驱动 | OPEN |
| H-θ-05 | 终局回退与 λ 衰减或 washout 有关 | OPEN |
| H-θ-06 | 更强的开发池选择指标可以改善候选泛化 | OPEN |
| H-θ-07 | θ-curriculum 在其他训练 seed 或初始化下仍有增量收益 | OPEN |

这些假设应登记为研究资产，而不是待立即执行的训练任务。

### 4.3 本轮尚未充分控制的混杂

除了 DNF 和选择偏置之外，我认为还存在三个重要限制。

**训练随机性与评估随机性没有完全分离。** 32或64个评估种子只能衡量固定 checkpoint 在不同评估种子上的表现，不能替代多个独立训练 seed。当前结果不能推广为训练算法的平均干预效果。

**课程阶段与训练时间完全耦合。** θ 阈值按步数递增，随后 λ 衰减，最后 washout。因此无法区分某一阈值的作用、累计训练作用、课程顺序作用以及前序策略状态的路径依赖。

**H/F 面板异质性尚未解释。** H 与 F 结果反向，可能涉及有限样本波动、种子初始状态分布差异或策略与环境状态的交互。不能直接断言 F 池存在分布外场景，除非有独立的环境特征证据。

### 4.4 必须修订的措辞

| 不建议使用 | 正式替代措辞 |
|---|---|
| θ-curriculum 机制有效 | θ 链候选在部分面板存在改善证据，机制未验证 |
| G2 PASS 证明训练方法有效 | 预注册终点相对历史基线通过 G2 |
| H 池显著改善 | H 方向门通过，两种 CI 结论存在差异 |
| F 池证明策略显著变差 | F 点估计反向，违反冻结方向门 |
| F 池不泛化 | 未通过本轮预注册 F 池泛化合同 |
| TS 选择能力被否证 | 本轮出现开发池选择优势未复现的实例 |
| 稳健冠军 | 开发池完赛资格门冠军 |
| E0 同代码对照 | 经审计验证的行为等价匹配对照 |
| washout 导致能力丧失 | washout 终点出现回退，原因未识别 |
| 剔除 DNF 后仍然更差 | 单侧剔除参照 DNF 后均值进一步恶化 |

---

## 五、SOP §2.5：下一步与停机规则

### 5.1 当前执行授权

<card gap={2}>
  <row align="center">
    **r37 θ-curriculum 连续链**
    <spacer/>
    <badge color="danger">STOP</badge>
  </row>
  <divider/>
  {#each [{name:"保留历史基线 G2 PASS",status:"CONFIRMED",c:"success"},{name:"现有产物静态分析",status:"ALLOWED",c:"success"},{name:"知识库及审计记录更正",status:"ALLOWED",c:"success"},{name:"新增 G1 仿真评估",status:"HOLD",c:"secondary"},{name:"新训练 / 延长训练",status:"NOT_AUTHORIZED",c:"danger"},{name:"A/B 干预实验",status:"NOT_AUTHORIZED",c:"danger"},{name:"Actor / PPO 修改",status:"BLOCKED",c:"danger"},{name:"候选晋级 / 官方提交",status:"NOT_APPROVED",c:"danger"},{name:"利用 F 池调参后重称独立确认",status:"PROHIBITED",c:"danger"}] as item}
    <row align="center">
      <text size="sm">{item.name}</text>
      <spacer/>
      <text size="xs" color={item.c} weight="medium">{item.status}</text>
    </row>
  {/each}
</card>

**G3-F FAIL 是本链的终局停机条件，不是自动触发下一轮训练的条件。**

不能通过追加训练预算、调整 λ、缩短 washout、选择其他 checkpoint 或修改 F 门来挽救本轮裁决。

即使这些操作在未来具有研究价值，也必须作为新的实验申请，而不是 r37 的补救性延续。

### 5.2 最小成本动作的优先级

建议只做以下三个动作，按顺序执行。

**P1：利用已有产物完成 F 池尾部损失分解。**

不新增训练，不新增评估，只使用已有64个种子的配对数据，完成 DNF 与非 DNF 贡献分解、配对差分布以及最差种子贡献分析。

目的是解释为什么多数种子更快，而平均结果反向。

**P2：检查现有遥测是否足以补做 G1 的静态证据审计。**

如果已保存角度、轮缘速度、工作区占用率及 washout 前后轨迹，可以在不运行新仿真的前提下核对原 G1 合同。

如果原有数据不足，应保持 `G1=NOT_RUN`，不应使用替代指标拼凑一个 G1 PASS。

新增仿真评估与新增训练是不同的资源行为，但本次收口不自动授权任何新的执行预算。

即使将来 G1 PASS，也只能补充机制证据，不能撤销 G3-F FAIL。

**P3：完成知识库更正、面板生命周期登记及 GPT 欠账结算。**

更新 K75、K78 关联索引及决策台账，保留原始读数和历史判词，关闭 `DEC:wheel:r37:gpt-round-debt`。

完成上述动作后，r37 应进入归档状态，而非继续实验状态。

### 5.3 未来允许重开的条件

未来若重新研究 θ-curriculum，应满足新的授权与预注册合同，至少包括当前更强基线的匹配对照、机制门优先、独立训练重复、冻结候选选择规则、新的最终确认池，以及明确的训练预算和停机条件。

不建议直接在原 r37 链上继续追加训练。当前最有价值的资产是已经获得的正反证据，而不是这个 checkpoint 本身。

---

## 六、与 CAMPAIGN1216-1 / K78 的治理一致性

**裁决：CONSISTENT。**

本轮结论与 K78 的研究门和晋级门分离原则完全一致，也进一步说明有必要在治理层明确区分机制门、研究门、泛化门与晋级门。

<box border radius="lg" padding={3} gap={2}>
  <box border radius="md" padding={3} gap={1}>
    <row>
      **Mechanism Gate · G1**
      <spacer/>
      <text color="secondary" weight="medium" size="sm">NOT_RUN</text>
    </row>
    <caption>解释干预为何产生作用</caption>
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  <box border radius="md" padding={3} gap={1}>
    <row>
      **Research Gate · G2**
      <spacer/>
      <text color="success" weight="medium" size="sm">PASS</text>
    </row>
    <caption>相对冻结历史基线的研究收益</caption>
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  <box border radius="md" padding={3} gap={1}>
    <row>
      **Generalization Gate · G3**
      <spacer/>
      <text color="danger" weight="medium" size="sm">FAIL</text>
    </row>
    <caption>H 通过，最终保留 F 失败</caption>
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  <box border radius="md" padding={3} gap={1}>
    <row>
      **Promotion Gate**
      <spacer/>
      <text color="danger" weight="medium" size="sm">BLOCKED</text>
    </row>
    <caption>未建立相对现役策略的晋级资格</caption>
  </box>
  <caption>这是逻辑治理关系示意，不代表追溯修改原 r37 的门禁执行顺序。</caption>
</box>

### 6.1 建议补充至 SOP 的六条治理规则

| 建议规则 ID | 规则 |
|---|---|
| SOP-EXT-01 | 研究门 PASS 不自动传递为机制门、泛化门或晋级门 PASS |
| SOP-EXT-02 | 冻结方向门失败，不得因 CI 跨零而改判为 INCONCLUSIVE |
| SOP-EXT-03 | 主候选与诊断候选分离，见到验收池后不得替换主候选 |
| SOP-EXT-04 | 对照有效性更正须区分字节一致、路径等价、行为等价三个证据层级 |
| SOP-EXT-05 | DNF 敏感性分析须标注剔除方向，不能替换全量冻结统计 |
| SOP-EXT-06 | 多评估种子不能替代多训练 seed，不得混淆 checkpoint 泛化与算法泛化 |

### 6.2 面板生命周期登记

| 面板 | 本轮身份 | 后续约束 |
|---|---|---|
| 741 | 训练与标定 | 非独立验证 |
| TS 100–115 | 开发选择池 | 可作诊断，不作独立确认 |
| S 8–39 | 已使用研究验收池 | 保留历史裁决，不用于受其反馈影响的新候选独立确认 |
| H 128–191 | 已使用泛化确认池 | 保留原裁决及后续诊断用途 |
| F 256–319 | 已揭盲最终保留池 | 不得用于调整后重称独立确认 |
| 新确认池 | 尚未冻结 | 仅在新实验授权后建立 |

还应保留一个重要原则：面板被揭盲不追溯破坏原有合法裁决，但会限制其对未来受该结果影响的候选的独立确认资格。

---

## 七、最终机器可读裁决

以下建议作为本轮 GPT 总结讨论的正式归档字段：

```yaml
review_id: WHEELR37-1
review_date: 2026-12-17
experiment: r37_wheel_theta
round: W1

overall_verdict: CLOSE_WITH_OPEN_HYPOTHESIS
round_status: CLOSED

gates:
  G1_MECHANISM: NOT_RUN
  G2_HISTORICAL_BASELINE: PASS
  G2_MATCHED_E0:
    status: REPORT_ONLY
    delta_s: -0.06875
    practical_threshold_met: false
  G3_H: PASS
  G3_F: FAIL
  PROMOTION: NOT_APPROVED

primary_candidate:
  checkpoint: ckpt-75005952
  selection: PREREGISTERED_ENDPOINT
  replacement_allowed: false

control:
  original_E0_valid: true
  classification: BEHAVIORALLY_EQUIVALENT
  byte_identical_runtime: false
  previous_invalid_control_claim: REVISED

claims:
  historical_baseline_gain: CONFIRM
  matched_control_S_panel_gain: CONFIRM
  preregistered_generalization_contract: FALSIFY
  theta_mechanism_effectiveness: OPEN
  washout_mechanism_retention: OPEN
  universal_TS_selection_failure: NOT_ESTABLISHED
  training_algorithm_generalization: NOT_ESTABLISHED

authorization:
  existing_artifact_analysis: ALLOWED
  new_simulation_evaluation: HOLD
  new_training: NOT_AUTHORIZED
  candidate_promotion: NOT_APPROVED
  leaderboard_submission: NOT_APPROVED
  F_panel_retuning_as_independent: PROHIBITED

stop_rule:
  triggered: true
  trigger: G3_F_DIRECTION_FAIL
  continue_r37_chain: false
  reopening_requires_new_preregistration: true
  reopening_requires_new_authorization: true

governance:
  K78_consistency: CONSISTENT
  threshold_drift_required: false
  E0_erratum_required: true
  gpt_round_debt: CLOSE_ELIGIBLE
```

## 八、最终总结

本轮并不是一个毫无成果的失败实验，而是一个**获得局部正向结果、未通过终局泛化合同、机制仍待识别的完整研究实验**。

它留下了五项值得保留的研究资产：

- 预注册终点相对历史基线的有效 G2 PASS。
- 相对匹配 E0 的增量收益证据及继续训练贡献的区分。
- 开发池候选选择优势无法稳定复现的实际案例。
- H/F 面板反向及尾部风险暴露。
- 运行时代码漂移审计与有效对照恢复的方法论。

从研究治理角度看，F 门成功阻止了一个已经通过 G2、且容易被提前认定为成功的候选继续晋级。这正是多层验证体系应当发挥的作用。

**最终批准本轮研究收口，不批准候选晋级，不批准新训练。θ-curriculum 机制保留 OPEN；r37 实验链 STOP；GPT 总结讨论欠账具备关闭条件。**