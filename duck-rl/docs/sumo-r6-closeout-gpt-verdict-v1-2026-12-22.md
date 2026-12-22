# GPT 裁决（整理落盘）· SUMO-R6-CLOSE-1 · Sumo R6收口复核（2026-12-22）

> 会话：chatgpt.com/c/6b2a3adb-004c-83e8-ac38-ed089657d436；模型 `gpt-6-2`；总裁决见文内机器可读 JSON。
> 逐字原文：`sumo-r6-closeout-gpt-verdict-v1-2026-12-22.raw.txt`（sha256 `4b60218b33cf776b…`，本 md 正文为其逐字拷贝，未改写）。
> 证据级 CROSS_MODEL_CHALLENGED（origin=EXTERNAL）；独立审计 PENDING；三态分列不互写。
> 我方回执：【SUMO-R6-CLOSE-1-R2】已投递同会话（处置接受全部整改项，详见 kb/K11sumo*）。

{ "message": "我将按你给出的原始 W-L-D 独立复算积分，并把预注册判定、统计推断、路线停机和治理闭环分开裁决。" }# SUMO-R6-CLOSE-1｜独立收口裁决

**总裁决：CLOSED_WITH_OPEN_HYPOTHESES（执行关闭，机制假设保留）。**

同意 R6 停机、ba60-sense 维持 FAIL、不追加 fresh 池、不进行官方提交、保留 v13 现役。对停机强化③④原则上同意，但建议增加机制新颖性约束和重启授权边界。

本轮有三处需要修订的结论性表述，以及一处需要明确的路线计数问题，均不构成重新开屏的理由。

<card gap={3}>
  <row align="center">
    <title size="lg">Sumo R6</title>
    <spacer/>
    <badge color="success">CLOSED</badge>
  </row>
  <grid columns={2}>
    <grid-item>
      <caption>现役版本</caption>
      <title size="2xl">v13</title>
      <caption>1544 分（据报）</caption>
    </grid-item>
    <grid-item>
      <caption>可晋级候选</caption>
      <title size="2xl">0</title>
      <caption>维持现役部署</caption>
    </grid-item>
    <grid-item>
      <caption>主臂通过条件</caption>
      <title size="2xl" color="danger">0 / 3</title>
      <caption>ba60-sense FAIL</caption>
    </grid-item>
    <grid-item>
      <caption>追加种子预算</caption>
      <title size="2xl">0</title>
      <caption>保留 1148+ 未消费池</caption>
    </grid-item>
  </grid>
  <divider/>
  <row>
    <text color="secondary" size="sm">跨模型挑战</text>
    <spacer/>
    **CROSS_MODEL_CHALLENGED**
  </row>
  <row>
    <text color="secondary" size="sm">归档冻结</text>
    <spacer/>
    **REPORTED_FROZEN**
  </row>
  <row>
    <text color="secondary" size="sm">独立审计</text>
    <spacer/>
    **PENDING**
  </row>
  <row>
    <text color="secondary" size="sm">训练及提交授权</text>
    <spacer/>
    **NOT_AUTHORIZED**
  </row>
</card>

**证据边界：** 本次依据咨询包所列数据独立复算并进行方法论挑战，未直接读取仓库、原始逐 seed 结果、预注册文件及 SOP 全文，未重跑实验。因此，积分算术可以独立确认，配对统计量、冻结身份、首次消费和运行溯源仅按所报事实评审，不升级为独立审计通过。

---

## 一、SOP §2.1｜本轮事实独立复核

### 1.1 积分重新计算

按照官方积分语义：

\[
S=\frac{W+0.5D}{W+L+D}
\]

由原始 W-L-D 独立复算如下：

| 面板 | 候选 | W-L-D | 总积分 | 平均积分 |
|---|---|---:|---:|---:|
| camper | ba60 | 45-13-6 | 48 | 0.750000 |
| camper | sense | 39-16-9 | 43.5 | 0.679688 |
| hard | ba60 | 55-5-4 | 57 | 0.890625 |
| hard | sense | 53-7-4 | 55 | 0.859375 |

<card gap={3}>
  <title>两个面板均出现观测积分下降</title>
  <row align="center">
    <box size="10px" background="#94a3b8" radius="sm"/>
    <caption>ba60 基线</caption>
    <box size="10px" background="#d97757" radius="sm"/>
    <caption>ba60-sense</caption>
  </row>
  {#each [{name:"camper",a:75,b:67.96875,d:"−7.0313 pp"},{name:"hard",a:89.0625,b:85.9375,d:"−3.1250 pp"}] as p}
    <box gap={1}>
      <row align="center">
        **{p.name}**
        <spacer/>
        <text color="danger" weight="medium" tabularNums={true}>{p.d}</text>
      </row>
      {#each [p.a,p.b] as v,i}
        <row align="center" gap={2}>
          <box flex={1} height={21} background="surface-tertiary" radius="sm" clip>
            <box width={`${v}%`} height={21} background={i===0?"#94a3b8":"#d97757"} radius="sm"/>
          </box>
          <box width="70px">
            <text size="sm" textAlign="end" tabularNums={true}>{v.toFixed(2)}%</text>
          </box>
        </row>
      {/each}
    </box>
  {/each}
  <caption>积分率按满分 1 折算，pp 为百分点，并非相对变化率。</caption>
</card>

精确差值：

- camper：−4.5/64 = **−0.0703125**
- hard：−2/64 = **−0.0312500**

与所报结果一致。另需将 hard 越界量精确记为 **0.00125**，而非直接使用展示精度相减所得的 0.0012。

从 W-L-D 构成看，camper 少胜 6 轮、增加 3 负与 3 平；hard 少胜 2 轮、增加 2 负、平局不变。两面板均未观察到积分收益。

### 1.2 路线计数存在口径问题

§1.1 实际列出七行，而正文反复使用「六条路线」，Q1 又使用「六路线 + ba60-sense」。

一种合理的解释是：

| 分类 | 数量 |
|---|---:|
| 评分勘误及修正屏（基础设施纠正） | 1 |
| 研究路线族（含 ba60-sense） | 6 |
| 路账总行数 | 7 |

但这只是我建议采用的归类方式，尚未由原始冻结名册证实。

建议 K119 一并明确 `route_family_id`，区分勘误、研究路线族和具体实验臂。不要把 eg1 / league1 / bc1 的三个实验臂与单一机制族混用计数。

**裁决：计数需要更正或解释，但不影响无候选晋级这一执行结论。**

### 1.3 预注册与种子消费

所报预注册时间早于最早运行约 21.154 秒，时间顺序成立。四组运行共享相同 seed 区间用于配对比较，也不构成四次独立消费。

但需保留一个证据层级限制：mtime 早于运行和 cache 零命中，并不能单独证明历史上绝无其他运行。完整结论仍依赖 seed registry、运行名册和冻结内容身份。

本轮接受 `REPORTED_SINGLE_CONSUMPTION`，不提升为 `INDEPENDENTLY_VERIFIED`。

---

## 二、SOP §2.2｜预注册判据与 FAIL 纪律

### Q2 裁决：同意维持 FAIL，不改判 INCONCLUSIVE

| 冻结条件 | 精确实测或所报值 | 判定 |
|---|---:|---|
| camper Δ > 0 | −0.0703125 | FAIL |
| P(Δ>0) ≥ 0.95 | 0.1065 | FAIL |
| hard Δ ≥ −0.03 | −0.0312500 | FAIL |
| 三条件合取 | 0/3 | **FAIL** |

这里需要严格区分三个层面：

<card gap={2}>
  <title>效应估计与冻结门槛</title>
  <caption>点为积分差，横线为所报 95% CI</caption>
  <svg viewBox="0 0 340 178" width="100%">
    {#each [-.2,-.15,-.1,-.05,0,.05,.1] as v}
      <line x1={69+(v+.2)*840} x2={69+(v+.2)*840} y1="26" y2="142" stroke="currentColor" opacity={v===0?.5:.1} strokeDasharray={v===0?"4 3":"0"}/>
      <text x={69+(v+.2)*840} y="158" fontSize="9" textAnchor="middle" fill="currentColor" opacity=".7">{v===0?"0":v.toFixed(2)}</text>
    {/each}
    <text x="237" y="15" fontSize="10" textAnchor="middle" fill="currentColor">零效应</text>
    <text x="4" y="55" fontSize="11" fill="currentColor">camper</text>
    <text x="4" y="112" fontSize="11" fill="currentColor">hard</text>
    {#each [{y:51,l:-.1875,h:.0469,p:-.0703125},{y:108,l:-.1484,h:.0781,p:-.03125}] as a}
      <line x1={69+(a.l+.2)*840} x2={69+(a.h+.2)*840} y1={a.y} y2={a.y} stroke="#d97757" strokeWidth="2.5"/>
      {#each [a.l,a.h] as e}
        <line x1={69+(e+.2)*840} x2={69+(e+.2)*840} y1={a.y-5} y2={a.y+5} stroke="#d97757" strokeWidth="1.5"/>
      {/each}
      <circle cx={69+(a.p+.2)*840} cy={a.y} r="4.5" fill="#d97757"/>
      <text x={69+(a.p+.2)*840} y={a.y-10} fontSize="10" textAnchor="middle" fill="#d97757">{a.p.toFixed(5)}</text>
    {/each}
    <line x1="211.8" x2="211.8" y1="81" y2="134" stroke="#bf932e" strokeWidth="1.5" strokeDasharray="3 3"/>
    <text x="207" y="137" fontSize="9" textAnchor="end" fill="#bf932e">hard 门 −0.03</text>
    <text x="69" y="174" fontSize="9" fill="currentColor" opacity=".6">候选较差</text>
    <text x="321" y="174" textAnchor="end" fontSize="9" fill="currentColor" opacity=".6">候选较好</text>
  </svg>
  <caption>两区间均跨零；这限制总体效应推断，不改变预注册筛选结果。</caption>
</card>

**第一，决策层：确定 FAIL。** 冻结规则规定的是点估计与概率门槛的合取，不存在临界值酌情豁免。

**第二，统计层：尚不能确认总体真实效应为负。** 两个 CI 均跨零，因此不得把 FAIL 写成已经证明 sense 必然损害对战表现。

**第三，执行层：确定停机。** 继续采样与是否具有统计不确定性是两个不同问题。存在不确定性，不等于必须花费预算消除不确定性。

### 2.1 hard 的越界实际上小于最小积分分辨率

这是本轮值得单独登记的方法论发现。

64 轮、每轮最小积分变化 0.5，则面板平均积分差最小非零步长为：

\[
q=\frac{0.5}{64}=0.0078125
\]

而本轮越界量为：

\[
0.03125-0.03=0.00125=0.16q
\]

<card gap={2}>
  <title>hard 门槛附近的可达积分差</title>
  <svg viewBox="0 0 340 106" width="100%">
    <rect x="19" y="39" width="146" height="18" rx="3" fill="#dc775e" opacity=".13"/>
    <rect x="165" y="39" width="156" height="18" rx="3" fill="#16a34a" opacity=".11"/>
    <line x1="19" x2="321" y1="48" y2="48" stroke="currentColor" opacity=".4"/>
    <line x1="165" x2="165" y1="23" y2="72" stroke="#bf932e" strokeWidth="1.5" strokeDasharray="3 2"/>
    <text x="165" y="13" fontSize="10" fill="#bf932e" textAnchor="middle">冻结门槛 −0.03</text>
    {#each [{x:49,v:"−0.03906"},{x:149,v:"−0.03125"},{x:249,v:"−0.02344"}] as a,i}
      <circle cx={a.x} cy="48" r={i===1?5:3.5} fill={i===2?"#16a34a":"#d97757"}/>
      <text x={a.x} y="85" textAnchor="middle" fontSize="10" fill="currentColor">{a.v}</text>
    {/each}
    <text x="149" y="99" fontSize="9" textAnchor="middle" fill="#d97757">本轮实测</text>
    <text x="249" y="99" fontSize="9" textAnchor="middle" fill="#16a34a">最近通过点</text>
  </svg>
  <caption>在当前样本量和计分规则下，−0.03 本身不是可达观测值。</caption>
</card>

因此，本轮 hard 落在最接近门槛的失败格点；最近可通过格点为 −0.0234375。

这说明门槛存在离散化效应，并不说明判定错误。

我建议登记：

`PROTOCOL_NOTE: DISCRETE_SCORE_THRESHOLD`

它是方法论附注，不是 OTHER 裁决，更不是重开的理由。未来预注册可以同时写出名义阈值与实际可达格点。

此外，即使反事实地完全豁免 hard 条件，camper 仍然两项失败。因此，hard 临界越界并非决定本轮停机的关键条件。

### 2.2 关于 SOP §7.1 的引用

你方所引「均值方向为正」与本轮 camper 实测方向为负并不完全对应，不建议机械套用该句作为唯一裁决依据。

本轮最直接且充分的依据是冻结的三条件合取规则。即使 SOP 对临界情形未作明确描述，也足以判定 FAIL。

另需注意，`p_delta_gt_0` 应保留其估计方法及原始字段名。如果它来自配对 bootstrap 正差比例，不应直接称为经典显著性检验 p 值，也不应未经说明解释成贝叶斯后验概率。

---

## 三、SOP §2.3｜对既有结论的影响

### Q1 裁决：CLOSED，不 RETAKE

同意全部已列路线在本轮执行范围内关闭。但我要求收窄以下三项结论。

| 原结论 | 独立复核 |
|---|---|
| 微调层已无正效应候选 | **REVISE**：已测试集合中无满足晋级条件的候选 |
| 感知信号本身可学 | **QUALIFY**：所报有限 holdout 上存在离线预测改善 |
| 六路线互相印证 | **QUALIFY**：多路线均未晋级，不等于独立重复验证同一零效应假设 |
| v13 保持现役 | CONFIRM（部署决策） |
| fresh 池不追加 | CONFIRM |
| sense 权重阴性归档 | CONFIRM |

### 3.1 不接受“微调空间已经耗尽”的科学性结论

本轮可以证明的是：

> 在 R6 已登记的候选集合、对手面板、预算和冻结准入规则下，没有候选获得晋级资格。

不能进一步证明：

> 在 v13 底盘上，任何参数、规则及感知改进均不存在正效应。

尤其本轮存在 push-release 的弱正向读数，以及若干未测交互作用。关闭实验路线是资源配置决策，不是对整个策略空间的数学否证。

### 3.2 还需明确 ba60 与现役 v13 的身份关系

咨询包明确了 ba60-sense 对 ba60 的比较，也明确了 v13 来自 12-20 CTRL.final，但未在本包中提供二者完整的权重身份映射。

除非已有独立证据证明 ba60 与 v13 的策略、权重和运行配置等价，否则本轮主臂只能直接支持：

`ba60-sense 未通过相对于 ba60 的准入门`

不能直接写成：

`ba60-sense 已被证明劣于线上 v13`

这一缺口不影响不提交的决定，因为候选连自身预注册基线都未通过。建议作为归档身份说明补齐，无须新实验。

---

## 四、SOP §2.4｜holdout 背离及未解释残余

### Q3 裁决：UNRESOLVED，不批准 fresh 池仲裁屏

我不同意为解释本轮背离而追加 1148+。

核心原因是：**离线预测改善与在线积分改善不是同一个估计目标，二者没有逻辑上的单调蕴含关系。**

<card gap={2}>
  <title>感知改善到比赛积分的传导链</title>
  <svg viewBox="0 0 340 294" width="100%">
    {#each [{y:5,t:"对手速度估计",s:"外部 holdout：+13.4% / +9.8%",c:"#16a34a"},{y:65,t:"预测位置与决策边界",s:"误差传播、状态分布尚未确认",c:"#a18a53"},{y:125,t:"动作选择与闭环稳定性",s:"动作变化是否有益尚未确认",c:"#a18a53"},{y:185,t:"接触、站稳与终局转换",s:"胜负转换机制尚未确认",c:"#a18a53"},{y:245,t:"最终官方积分",s:"camper −0.0703 / hard −0.03125",c:"#d97757"}] as a,i}
      <rect x="23" y={a.y} width="294" height="43" rx="7" fill={a.c} fillOpacity=".075" stroke={a.c} strokeOpacity=".55"/>
      <text x="170" y={a.y+16} fontSize="12" fontWeight="500" textAnchor="middle" fill="currentColor">{a.t}</text>
      <text x="170" y={a.y+32} fontSize="10" textAnchor="middle" fill={a.c}>{a.s}</text>
      {#if i<4}
        <path d={`M170 ${a.y+44} v12 m-4 -4 l4 4 l4 -4`} stroke="currentColor" strokeOpacity=".45" fill="none" strokeWidth="1.2"/>
      {/if}
    {/each}
  </svg>
  <caption>首尾指标具有所报观测结果，中间三个传导环节仍缺少机制证据。</caption>
</card>

这里至少存在五个竞争解释，不能提前选定任何一个作为根因。

| 假设 | 当前状态 | 可用既有证据核查 |
|---|---|---|
| H1：训练与对战状态分布移位 | OPEN | 状态与速度分布对照 |
| H2：平均 MAE 改善，但关键状态误差恶化 | OPEN | 按临界状态分层误差 |
| H3：新增感知导致原策略动作失配 | OPEN | 同状态动作差异 |
| H4：噪声放大导致闭环决策抖动 | OPEN | 动作方向切换与时序统计 |
| H5：本轮面板负向部分来自抽样波动 | OPEN | 既有配对差值分布 |

以上均限定在既有日志和已归档轨迹可支持的范围。没有对应数据则保持 UNKNOWN，不为补齐分析而重新运行。

### 4.1 对 0.07 m 噪声解释的挑战

0.07 m 与 0.03 m 的比值约为 2.33，量级上确实值得关注。

但只有在噪声与门余量处于相同坐标定义、预测时域、状态条件和统计口径下，该比较才具有直接解释力。

更重要的是，**0.03 m 的物理门余量与 hard 的 −0.03 积分非劣门是两个完全不同量纲的对象**，不能混用。

建议保留：

`NOISE_MARGIN_MISMATCH: PLAUSIBLE_NOT_IDENTIFIED`

不得登记为已确认失败机理。

### 4.2 外部 holdout 的证据强度不宜高估

外部 holdout 仅列 seeds 200–201。即使其中包含大量逐帧数据，也不意味着有同等数量的独立环境样本。

因此，+13.4% / +9.8% 可以作为离线改善线索，但不能单独证明跨对手、跨状态分布和跨 seed 稳健泛化。

还需明确这些百分比的分母、绝对 MAE、聚合权重及 holdout 是否已被用于选择外推规则。若曾用来选择参数，它应降级为开发验证证据，而非完全独立确认集。

### 4.3 为什么不做一次 fresh 仲裁屏

即使追加一屏得到正向结果，也未必能区分分布移位、动作失配、噪声放大和抽样波动。

它更可能回答「再抽一批结果是否不同」，而不是「为什么预测改善没有转化为积分」。

而且，若允许每个失败候选在存在未解释残余时再获得一次 fresh 屏，事实上就取消了首屏失败的停机约束。

**仲裁屏预期提供的机制辨识价值不足，不值得消耗未消费种子。**

### 4.4 push-release 与 sense 联合臂

允许登记为 `UNTESTED_INTERACTION`，不建议把它视为下一轮默认候选。

两个单独未晋级的机制理论上可能存在正协同，但「尚未做过组合」本身不是新机制假设。重开至少需要提出可解释、可证伪的交互机制，并给出其区别于单臂效应的预测。

---

## 五、SOP §2.5｜下一步与停机规则

### Q4 裁决：APPROVE_WITH_AMENDMENTS

③预算上限合理；④时期冷却合理，但两者目前均存在需要补足的治理边界。

### 5.1 预算上限：同意一机制一次探索屏

建议正式采用以下约束：

| 条款 | 建议冻结规则 |
|---|---|
| 同一机制探索屏 | ≤1 |
| 同机制失败后的补屏 | 0 |
| 临界差线追加样本 | 禁止 |
| 修改阈值后复判 | 禁止 |
| 重命名或小幅改参重新开屏 | 禁止 |
| fresh seed | 必须未消费 |
| 单屏候选臂数 | 事前冻结 |
| 单屏对手、样本量及计算预算 | 事前冻结 |
| 晋级后的独立确认 | 另行预注册并授权 |
| 官方提交 | 单独授权 |

这里最重要的修订是：不能只限制「轮数」，同时必须限制一轮内的候选臂数量、总 episodes 和计算预算，否则可以把原本多个探索轮合并到一个无限扩大的屏中。

还应保留一个极窄的技术例外：若存在可证明的执行无效，例如评分实现错误、冻结载荷不符或运行不完整，可以登记 `INVALID_RUN` 并申请重新授权。它不是因结果不理想而允许的补屏，也不能由执行方自行决定重跑。

### 5.2 时期冷却：同意，但不建议仅以榜位被反超为触发条件

榜位事件本身存在对手活跃度、赛程变化和短期随机性等混杂。单次被反超不足以自动恢复研发。

建议采用以下状态机：

<card gap={2}>
  <svg viewBox="0 0 340 328" width="100%">
    <rect x="80" y="5" width="180" height="39" rx="7" fill="#64748b" fillOpacity=".1" stroke="#94a3b8"/>
    <text x="170" y="21" fontSize="12" fontWeight="600" textAnchor="middle" fill="currentColor">R6 CLOSED</text>
    <text x="170" y="35" fontSize="10" textAnchor="middle" fill="currentColor">v13 维持部署</text>
    <path d="M170 44 V61 m-4 -4 l4 4 l4 -4" stroke="currentColor" opacity=".5" fill="none"/>
    <rect x="80" y="63" width="180" height="38" rx="7" stroke="#64748b" fill="#64748b" fillOpacity=".07"/>
    <text x="170" y="86" fontSize="12" textAnchor="middle" fill="currentColor">守擂观察期</text>
    <path d="M170 101 V119 m-4 -4 l4 4 l4 -4" stroke="currentColor" opacity=".5" fill="none"/>
    <path d="M170 120 L283 150 L170 180 L57 150 Z" fill="#a18a53" fillOpacity=".08" stroke="#a18a53"/>
    <text x="170" y="146" fontSize="11" textAnchor="middle" fill="currentColor">出现有效重评事件？</text>
    <text x="170" y="160" fontSize="9" textAnchor="middle" fill="currentColor">榜位 / 环境 / 新机制证据</text>
    <path d="M57 150 H22 V82 H78 m-4 -4 l4 4 l-4 4" fill="none" stroke="currentColor" opacity=".5"/>
    <text x="30" y="119" fontSize="10" fill="currentColor">否</text>
    <path d="M170 180 V199 m-4 -4 l4 4 l4 -4" stroke="currentColor" opacity=".5" fill="none"/>
    <text x="179" y="193" fontSize="10" fill="currentColor">是</text>
    <rect x="64" y="201" width="212" height="42" rx="7" fill="#64748b" fillOpacity=".07" stroke="#94a3b8"/>
    <text x="170" y="218" fontSize="11" textAnchor="middle" fill="currentColor">仅允许重评，不启动实验</text>
    <text x="170" y="233" fontSize="10" textAnchor="middle" fill="currentColor">新机制 + 新预注册 + 新种子</text>
    <path d="M170 243 V278 m-4 -4 l4 4 l4 -4" stroke="currentColor" opacity=".5" fill="none"/>
    <text x="179" y="264" fontSize="10" fill="currentColor">用户明确授权</text>
    <rect x="64" y="280" width="212" height="39" rx="7" fill="#16a34a" fillOpacity=".075" stroke="#16a34a"/>
    <text x="170" y="296" fontSize="11" textAnchor="middle" fill="currentColor">允许新轮次探索屏</text>
    <text x="170" y="310" fontSize="10" textAnchor="middle" fill="currentColor">一次性预算，失败即关闭</text>
    <path d="M276 222 H318 V82 H262 m4 -4 l-4 4 l4 4" fill="none" stroke="currentColor" opacity=".45" strokeDasharray="4 3"/>
    <text x="309" y="175" textAnchor="end" fontSize="9" fill="currentColor">未授权</text>
  </svg>
</card>

可触发重评的事件建议包括：持续且具有实际意义的榜位或积分退化、赛事规则或物理环境改变、出现新的可验证机制证据，以及用户主动要求重新评估。

具体持续窗口和退化阈值应在观察规则中事前定义。本次咨询不擅自设定数值。

**触发重评 ≠ 授权研发 ≠ 授权训练 ≠ 授权提交。**

### 5.3 建议增加第五条：机制新颖性门

这是目前③④仍不能解决的主要问题。

新机制必须能够回答：

1. 旧候选失败的哪一个具体瓶颈将被改变？
2. 新机制改变的是观测、动作、目标函数、训练分布还是闭环控制？
3. 相对于已关闭机制，能够给出什么不同的可证伪预测？
4. 如果预测不成立，是否存在明确且不可事后修改的退出条件？

仅仅改变系数、外推时域、阈值、随机种子、候选名字或者拼接两个失败模块，不自动满足新颖性要求。

一机制一次屏并不过紧，前提是这里的「一机制」有明确、稳定、可追溯的身份定义。

---

## 六、治理债与正式收口条件

本轮建议登记以下咨询意见编号，供 K119 或后续治理节点使用。

| 编号 | 事项 | 级别 | 是否阻断执行关闭 |
|---|---|---|---|
| R6-C01 | 六路线与七行路账计数统一 | P2 | 否 |
| R6-C02 | hard 精确越界 0.00125 及离散格点 | P2 | 否 |
| R6-C03 | 收窄微调空间耗尽声明 | P2 | 否 |
| R6-C04 | holdout 外推与泛化结论降级 | P2 | 否 |
| R6-C05 | ba60 与 v13 身份关系说明 | P2 | 否 |
| R6-C06 | K108–K113 六节点补注册 | 治理必修 | 否，但阻断治理闭环 |
| R6-C07 | K117 五个→六个勘误 | 治理必修 | 否，但阻断治理闭环 |
| R6-C08 | 补充机制身份与单屏总预算规则 | 重启前必修 | 否 |

K108 至 K113 包含首尾，确为六个节点。

既有 validate 基线 20 errors / 63 warnings，在本轮据报零新增的情况下可以作为存量债独立管理，但不能写为 validate 全绿，也不能以本次咨询替代后续独立核验。

推荐最终状态为：

- 实验执行：`CLOSED`
- 科学机制：`OPEN_HYPOTHESES_RETAINED`
- 治理闭环：`PENDING_REGISTRATION_AND_ERRATA`
- 独立审计：`PENDING`

---

## 七、正式机器可读裁决

```json
{
  "review_id": "SUMO-R6-CLOSE-1",
  "review_date": "2026-12-22",
  "review_type": "SOP_V2_ROUND_CLOSE_CONSULTATION",
  "evidence_grade": "CROSS_MODEL_CHALLENGED",
  "origin": "EXTERNAL",
  "overall_verdict": "CLOSED_WITH_OPEN_HYPOTHESES",
  "execution_verdict": "CLOSED",
  "retake": false,
  "q1": {
    "verdict": "CLOSED",
    "scope": "ALL_REPORTED_R6_ROUTES",
    "route_family_count": "PENDING_ROSTER_CLARIFICATION",
    "eligible_candidates": 0
  },
  "q2": {
    "verdict": "FAIL",
    "reclassify_inconclusive": false,
    "protocol_note": "DISCRETE_SCORE_THRESHOLD",
    "protocol_note_changes_verdict": false,
    "camper_delta_exact": -0.0703125,
    "camper_p_delta_gt_0_reported": 0.1065,
    "hard_delta_exact": -0.03125,
    "hard_threshold": -0.03,
    "hard_threshold_breach_exact": 0.00125,
    "score_delta_resolution": 0.0078125,
    "nearest_passing_hard_delta": -0.0234375,
    "criteria_passed": 0,
    "criteria_total": 3,
    "population_harm_established": false
  },
  "q3": {
    "verdict": "UNRESOLVED",
    "fresh_arbitration_screen": "NOT_AUTHORIZED",
    "additional_fresh_seed_budget": 0,
    "next_fresh_seed_floor_reported": 1148,
    "offline_signal": "LIMITED_POSITIVE_EVIDENCE",
    "online_transfer": "NOT_DEMONSTRATED",
    "causal_mechanism": "NOT_IDENTIFIED",
    "push_release_sense_interaction": "UNTESTED",
    "existing_artifact_analysis_only": true
  },
  "q4": {
    "verdict": "APPROVE_WITH_AMENDMENTS",
    "exploratory_screens_per_mechanism_max": 1,
    "same_mechanism_rescreen_max": 0,
    "post_failure_topup_max": 0,
    "per_screen_total_budget_freeze_required": true,
    "mechanism_identity_required": true,
    "mechanism_novelty_gate_required": true,
    "cooldown": "DEFENDING_OBSERVATION",
    "leaderboard_event": "REEVALUATION_ONLY",
    "automatic_restart": false,
    "invalid_run_requires_separate_authorization": true
  },
  "deployment": {
    "incumbent": "v13",
    "entry_id": "daf6gtwlixh1",
    "score_reported": 1544,
    "decision": "RETAIN_INCUMBENT",
    "ba60_v13_identity": "NOT_ESTABLISHED_IN_PACKET",
    "ba60sense_disposition": "ARCHIVE_NEGATIVE_RESULT",
    "new_submission_authorized": false
  },
  "restart_requirements": [
    "NEW_FALSIFIABLE_MECHANISM",
    "MECHANISM_NOVELTY_REVIEW",
    "NEW_PREREGISTRATION",
    "UNCONSUMED_SEED_POOL",
    "FROZEN_TOTAL_BUDGET",
    "EXPLICIT_USER_AUTHORIZATION"
  ],
  "authorization": {
    "new_training": false,
    "new_screen": false,
    "fresh_seed_consumption": false,
    "official_submission": false
  },
  "governance": {
    "registration_debt_count": 6,
    "registration_debt": [
      "K108",
      "K109",
      "K110",
      "K111",
      "K112",
      "K113"
    ],
    "k117_count_erratum_required": true,
    "validation_baseline_errors_reported": 20,
    "validation_baseline_warnings_reported": 63,
    "new_validation_issues_reported": 0,
    "governance_closure": "PENDING_REGISTRATION_AND_ERRATA",
    "archive_freeze": "REPORTED_FROZEN",
    "independent_audit": "PENDING"
  },
  "verification_scope": {
    "aggregate_score_arithmetic": "INDEPENDENTLY_RECOMPUTED",
    "paired_statistics": "REPORTED_NOT_RECOMPUTED",
    "preregistration_identity": "REPORTED_NOT_VERIFIED",
    "single_seed_consumption": "REPORTED_NOT_VERIFIED",
    "repository_inspection": false,
    "experiment_rerun": false
  }
}
```

## 八、最终收口意见

**R6 可以结束，而且应当结束。**

本轮最有价值的结果不是发现了一个略低于门槛的候选，而是再次说明：在当前策略底盘下，局部预测指标改善不能直接作为端到端竞技收益的替代证据。

hard 差 0.00125 不值得回捞，push-release 的 0.938 不值得追线，未测组合也不构成自动重开的理由。已经观察到的负向结果应当完整保留，尚未辨识的机制继续作为开放假设存在。

建议完成 KB 六节点补注册、K117 勘误和上述口径修订后，将 sumo 正式转入守擂观察状态。**保留 v13，保护 1148+ 种子池，不再为解释 R6 的遗留不确定性消耗新的实验预算。**