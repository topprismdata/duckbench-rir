# EGG-RUN-CLOSE-1｜五轮独立收口评审

**总体裁决：REVISE（修订后收口）**

本轮最有价值的成果，不是将线上评级从 1238 提升到 1401，而是发现了两个相互独立、足以改变后续研发路线的问题：

- **实验有效性问题**：原 R1 的设计变量没有实际到达策略输入，原实验不能承担假设检验责任。
- **评价有效性问题**：即使修复输入并在本地取得约 90% 的得分率，现有代理仍然不能有效判断官方竞技能力。

第三个问题是平台部署状态异常，它应当独立于算法研究处理。

**建议批准本轮研究记录收口，保持 Egg Run 研究线开放；暂不批准新的 60 min 训练，不批准第三次提交。下一阶段优先进行零训练机制诊断与代理标定。**

评审边界：本次依据你提供的冻结读数、代码位置及实验记录摘要进行独立逻辑审查和数值复核，未直接读取仓库原件、重放轨迹或实时查询官方 API。因此下文区分已有证据、推论与新增建议，不将其冒充独立执行验证。新增数值门槛均为前瞻性建议，不追溯应用于已经完成的实验。

---

# R1｜实验前提与根因诊断

**裁决：CONFIRM，附两项表述修订。**

## 1.1 因果链是否成立

根据 K126 提供的代码路径及干预实验，根因链具有较高可信度。

<card gap={2}>
  <caption>R1 原设计与实际执行路径</caption>
  <svg viewBox="0 0 340 300" width="100%">
    <rect x="8" y="8" width="151" height="49" rx="7" fill="#888888" fillOpacity=".09" stroke="#888888" strokeOpacity=".5"/>
    <rect x="181" y="8" width="151" height="49" rx="7" fill="#888888" fillOpacity=".09" stroke="#888888" strokeOpacity=".5"/>
    <g fontSize="11" fill="currentColor" textAnchor="middle">
      <text x="83" y="26">CTRL · raw command</text>
      <text x="83" y="44" fontSize="14" fontWeight="bold">vx = 0.30</text>
      <text x="256" y="26">R1 · raw command</text>
      <text x="256" y="44" fontSize="14" fontWeight="bold">vx = 0.45</text>
    </g>
    <path d="M83 57 V72 H170 V86 M256 57 V72 H170" stroke="currentColor" strokeOpacity=".5" fill="none" strokeWidth="1.5"/>
    <path d="M165 81 L170 88 L175 81" stroke="currentColor" fill="none" strokeOpacity=".6"/>
    <rect x="48" y="89" width="244" height="52" rx="7" fill="#DC2626" fillOpacity=".09" stroke="#DC2626" strokeOpacity=".7"/>
    <text x="170" y="109" fontSize="12" fill="#dc5252" fontWeight="bold" textAnchor="middle">SkillLayer.feed 覆盖</text>
    <text x="170" y="128" fontSize="12" fill="currentColor" textAnchor="middle">go.feed.vx = 0.30</text>
    <path d="M170 141 V161 M165 155 L170 162 L175 155" fill="none" stroke="currentColor" strokeOpacity=".6"/>
    <rect x="48" y="164" width="244" height="43" rx="7" fill="#DC2626" fillOpacity=".08" stroke="#DC2626" strokeOpacity=".6"/>
    <text x="170" y="181" fontSize="11" fill="currentColor" textAnchor="middle">两臂策略实际接收</text>
    <text x="170" y="197" fontSize="13" fontWeight="bold" fill="currentColor" textAnchor="middle">obs[48] = 0.30</text>
    <path d="M170 207 V227 M165 221 L170 228 L175 221" fill="none" stroke="currentColor" strokeOpacity=".6"/>
    <rect x="48" y="230" width="244" height="57" rx="7" fill="#888888" fillOpacity=".09" stroke="#888888" strokeOpacity=".5"/>
    <text x="170" y="250" fontSize="12" fill="currentColor" fontWeight="bold" textAnchor="middle">32/32 轨迹哈希相同</text>
    <text x="170" y="270" fontSize="11" fill="currentColor" textAnchor="middle">独立变量未形成有效干预</text>
  </svg>
  <caption>依据 K126 代码路径与固定权重对照实验重构。</caption>
</card>

关键不是单独观察到轨迹相同，而是存在三类相互支持的证据。

| 证据 | 证明能力 | 裁决 |
|---|---|---|
| `program.py:459–461,504` | 存在覆盖机制 | CONFIRM |
| 改 command，32/32 轨迹哈希相同 | 当前路径对该参数不敏感 | CONFIRM |
| 改 feed 后结果大幅变化 | 策略对有效输入敏感 | CONFIRM |
| 删除 feed 后同值复现得分 | 支持覆盖机制解释 | CONFIRM |

这比单纯的代码阅读强得多，已经包括干预、非干预对照以及恢复性对照。

## 1.2 有没有更简单的解释？

存在替代解释，但目前均弱于 feed 覆盖解释。

| 替代解释 | 当前判断 |
|---|---|
| 策略根本不使用速度输入 | feed 扫描结果明显反驳 |
| command 被统一限幅 | 删除 feed 后不同 command 产生不同得分，不支持 |
| 环境随机性掩盖差异 | 逐局轨迹哈希一致使其解释力很弱 |
| 导出模型损坏 | 同权重修改 feed 即产生显著响应，不支持 |
| 训练与提交执行路径不同 | 仍需单独核验 |
| 两种配置仅得分相同但轨迹不同 | 删除 feed 对照尚不能完全排除 |

最后两项值得保留。

**特别注意：相同得分不等于相同轨迹，推理路径验证也不自动等于训练路径验证。**

## 1.3 R1 原假设如何改判

建议将原来的速度假设拆分为四项。

| 假设 | 本轮判定 |
|---|---|
| H1：原 R1 将策略输入从 0.30 改为 0.45 | FALSIFIED |
| H2：提高有效速度指令能改善固定权重的本地表现 | SUPPORTED |
| H3：以更高有效速度指令训练可获得更优策略 | UNTESTED |
| H4：该训练方案能提高官方竞技能力 | UNTESTED |

因此，原 R1 不是失败的速度训练实验，而是**未实现预期干预的实验**。

建议保留原 CTRL/R1 权重、日志及全部历史记录，不删除，也不将两者直接视为独立重复实验。训练观测同构并不证明优化器状态、采样轨迹和最终参数逐字节相同。

## 1.4 对应行动

新增研究治理规则 `INTERVENTION_REACHABILITY_GATE`，适用于后续所有 DuckBench 训练臂。

开训前至少验证：

- 设计变量确实到达实际策略观测。
- CTRL 与实验臂在目标字段上形成预期差异。
- 非目标字段的初始状态及配置保持一致。
- 训练、导出、本地评估、提交运行时语义一致。
- 同值等价路径执行逐局轨迹哈希核验，而非仅比较最终得分。

**R1 收口：根因确认；撤销原 R1 的速度训练假设检验资格，不撤销其模型资产价值。**

---

# R2｜TS 与 ladder 落差、代理效度

**裁决：REVISE。这是本轮最重要的研究结论。**

## 2.1 K126 实际发现了一条非单调响应曲线

<card gap={2}>
  <title>固定 R1 权重下的速度指令响应</title>
  <caption>house:hard · seeds 200–215 · 每档 32 episodes，纵轴为得分率</caption>
  <Chart content={{"chartType":"line","xKey":"vx","xAxisScale":"linear","xAxisLabel":"有效 feed.vx","yAxisMin":0,"yAxisMax":100,"series":[{"dataKey":"score","label":"得分率","valueSuffix":"%"}],"data":[{"vx":0.15,"score":6.25},{"vx":0.3,"score":39.0625},{"vx":0.38,"score":90.625},{"vx":0.42,"score":81.25},{"vx":0.45,"score":78.125},{"vx":0.48,"score":68.75},{"vx":0.52,"score":28.125},{"vx":0.56,"score":21.875},{"vx":0.65,"score":0}]}}/>
  <grid columns={2}>
    <grid-item>
      <caption>原始有效指令 0.30</caption>
      <title size="xl" tabularNums={true}>39.06%</title>
    </grid-item>
    <grid-item>
      <caption>扫描最高点 0.38</caption>
      <title size="xl" color="success" tabularNums={true}>90.63%</title>
    </grid-item>
    <grid-item>
      <caption>绝对提升</caption>
      <title size="xl" color="success">+51.56 pp</title>
    </grid-item>
    <grid-item>
      <caption>0.65 档蛋裂率</caption>
      <title size="xl" color="danger">100%</title>
    </grid-item>
  </grid>
</card>

这条曲线证明的是：

> 当前冻结策略在不同有效速度指令下，存在显著的性能差异及高速失稳现象。

但它没有证明 0.38 是真实全局最优值，更没有证明 0.38 是官方 ladder 的最优值。

0.38 是已扫描离散点中的最高点，且使用了发现池进行选择。fresh 0–31 的结果支持其本地表现可以复现，但不消除目标环境错配。

更准确的机制假设应当是：

**当前策略可能存在速度、稳定性与完赛概率之间的权衡，而进一步研究应寻找更优的权衡边界，而不只是提高 vx。**

## 2.2 TS 1.000 为什么没有预测价值

这里必须区分三个层次。

| 评价环境 | 主要能回答的问题 | 当前效度 |
|---|---|---|
| easy + medium TS | 是否具备基础完赛能力 | 有限，明显饱和 |
| house:hard | 改动是否改善本地得分及稳定性 | 有效，但有范围限制 |
| 官方真人对手 | 是否具备实际竞技优势 | 目标效度最高，当前样本不足 |

TS 满分不是错误数据，它是一个出现天花板效应的指标。

另一个需要修正的表述是：训练期 TS 满分而修正后的 feed038 fresh easy/medium 均约 0.906，这两组结果并不矛盾，因为指令、评估池及可能的执行环境不同。不能跨配置直接推断策略退化。

## 2.3 官方逐 episode 数据重新计量

<card gap={3}>
  <title>终局事件分布</title>
  <caption>官方 placement，每个候选 24 episodes</caption>
  {#each [{name:"v5 · feed038",a:8,b:13,c:1,d:1,e:1},{name:"v6 · dyn",a:7,b:15,c:0,d:2,e:0}] as r}
    <box gap={1}>
      <row align="center">
        **{r.name}**
        <spacer/>
        <caption>{r.a+r.d} 胜 / {r.b+r.c} 负 / {r.e} 平</caption>
      </row>
      <row gap={0}>
        {#each [{n:r.a,c:"#239675"},{n:r.b,c:"#d97757"},{n:r.c,c:"#b53b47"},{n:r.d,c:"#6397d8"},{n:r.e,c:"#a3a3a3"}] as s}
          {#if s.n>0}
            <box background={s.c} width={`${s.n/24*100}%`} height="32px" align="center" justify="center">
              <text color="#ffffff" size="xs" weight="medium">{s.n}</text>
            </box>
          {/if}
        {/each}
      </row>
    </box>
  {/each}
  <row wrap="wrap" gap={3}>
    {#each [{c:"#239675",n:"我方先到"},{c:"#d97757",n:"对手先到"},{c:"#b53b47",n:"我方蛋裂"},{c:"#6397d8",n:"对手蛋裂"},{c:"#a3a3a3",n:"同时完赛"}] as s}
      <row align="center" gap={1}>
        <box size="10px" radius="2xs" background={s.c}/>
        <caption>{s.n}</caption>
      </row>
    {/each}
  </row>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>合计败局中对手先到</caption>
      <title size="2xl" tabularNums={true}>96.55%</title>
      <caption>28 / 29</caption>
    </grid-item>
    <grid-item>
      <caption>我方观测蛋裂率</caption>
      <title size="2xl" tabularNums={true}>2.08%</title>
      <caption>1 / 48</caption>
    </grid-item>
  </grid>
</card>

按你给出的互斥事件分类，重新计算：

| 指标 | feed038 | dyn |
|---|---:|---:|
| Match 战绩 | 1–3–0 | 1–3–0 |
| Episode 战绩 | 9–14–1 | 9–15–0 |
| Episode 得分 | 9.5/24 | 9/24 |
| Episode 得分率 | 39.58% | 37.50% |
| 真人对手得分 | 4.5/18 | 4/18 |
| 真人对手得分率 | 25.00% | 22.22% |
| 对手先到占败局 | 92.86% | 100% |
| 我方先到时间中位数 | 4.64 s | 4.62 s |

有一个特别值得写进 K126 的事实：**去掉 Arena medium 后，两候选面对三位真人对手均为 0–3–0。**

因此，本轮不能仅仅描述为“线上取得 1–3”，还需要明确这唯一的一胜来自基础代理对手。

## 2.4 速度差距是真实瓶颈吗？

<card gap={2}>
  <title>官方先到事件的时间分布</title>
  <caption>横线为观测范围，圆点为中位数；时间越短越好</caption>
  <svg viewBox="0 0 340 204" width="100%">
    {#each [4.2,4.6,5,5.4,5.8,6] as t}
      <line x1={105+(t-4.2)*122} x2={105+(t-4.2)*122} y1="18" y2="174" stroke="currentColor" strokeOpacity=".12" strokeDasharray="3 3"/>
      <text x={105+(t-4.2)*122} y="191" fontSize="10" fill="currentColor" opacity=".65" textAnchor="middle">{t.toFixed(1)}</text>
    {/each}
    {#each [{n:"v5 我方",lo:4.52,hi:4.74,m:4.64,c:"#239675"},{n:"v5 对手",lo:4.28,hi:4.72,m:4.52,c:"#d97757"},{n:"v6 我方",lo:4.56,hi:4.82,m:4.62,c:"#239675"},{n:"v6 对手",lo:4.34,hi:5.90,m:4.58,c:"#d97757"}] as r,i}
      <text x="4" y={33+i*40} fontSize="11" fill="currentColor">{r.n}</text>
      <line x1={105+(r.lo-4.2)*122} x2={105+(r.hi-4.2)*122} y1={29+i*40} y2={29+i*40} stroke={r.c} strokeWidth="4" strokeLinecap="round" opacity=".65"/>
      <circle cx={105+(r.m-4.2)*122} cy={29+i*40} r="5" fill={r.c}/>
      <text x={105+(r.m-4.2)*122} y={18+i*40} fontSize="10" fill={r.c} fontWeight="bold" textAnchor="middle">{r.m.toFixed(2)}</text>
    {/each}
    <line x1="105" x2="325" y1="174" y2="174" stroke="currentColor" strokeOpacity=".4"/>
  </svg>
  <caption>单位：秒。仅统计双方各自先到的事件，并非完整完赛时间分布。</caption>
</card>

这里需要防止一个容易被忽略的统计错误：**条件选择偏差与竞争风险截尾。**

当前的 4.64 s 是我方获胜条件下的先到时间中位数，4.52 s 是对手获胜条件下的先到时间中位数。

两者不是同一组 episode 中双方完整完赛时间的配对差。

因此：

- 不能直接宣称 feed038 平均慢 0.12 s。
- 不能宣称 dyn 只慢 0.04 s。
- 不能根据 4.62 与 4.64 就认定 dyn 更快。
- 不能根据 dyn 零蛋裂就认定其比 feed038 更稳定。

尤其当对手先到导致 episode 提前结束时，我方潜在蛋裂也可能没有机会被观察。

当前能确认的是**已观测败局的直接终局原因主要为对手先到**，而不是已经完整识别了造成速度不足的底层物理机制。

## 2.5 house:hard 是否失格？

我的裁决是：**取消其单独担任竞技晋级门的资格，保留其工程回归与基础稳定性评价资格。**

| 用途 | 资格 |
|---|---|
| feed/command 有效性诊断 | 保留 |
| 基础运行与回归检查 | 保留 |
| 蛋裂及失稳压力测试 | 保留，需控制截尾 |
| 训练过程监控 | 保留，降级为辅助指标 |
| 预测真人 ladder 胜率 | 不具备当前证据支持 |
| 单独决定官方提交 | REJECT |
| 单独决定训练臂成功 | REJECT |

严格地说，目前还不足以证明 house:hard 与 ladder 的所有候选排序均不相关。但已经足以证明，**house:hard 高分不是官方竞争能力的充分条件。**

## 2.6 四场评级能说明什么？

以每个候选四场、胜一场计算，即便暂时假设四场独立同分布，胜率 25% 的 Wilson 95% 区间也约为：

<card gap={2}>
  <caption>单候选 placement 胜率 · 仅作样本量示意</caption>
  <title size="2xl">25.0%</title>
  <svg viewBox="0 0 320 68" width="100%">
    <rect x="12" y="24" width="296" height="8" rx="4" fill="#888888" opacity=".18"/>
    <rect x={12+296*.0456} y="24" width={296*(.6994-.0456)} height="8" rx="4" fill="#6997d1"/>
    <circle cx={12+296*.25} cy="28" r="6" fill="#2563ad" stroke="#ffffff" strokeWidth="1.5"/>
    <g fontSize="10" fill="currentColor" textAnchor="middle">
      <text x={12+296*.0456} y="15">4.6%</text>
      <text x={12+296*.6994} y="15">69.9%</text>
      {#each [0,25,50,75,100] as t}
        <text x={12+296*t/100} y="53" opacity=".65">{t}%</text>
      {/each}
    </g>
  </svg>
  <caption>实际对手并非随机同分布抽样，因此该区间不能直接解释为真实 ladder 胜率置信区间。</caption>
</card>

本次两个候选对手名称相同，有一定对照价值，但对局种子、先后手、对手版本及时间状态尚未证明完全匹配。

1401 与 1381 之间的 20 分：

- 是已发生的评级差异；
- 不是已确认的竞技实力差异；
- 更不能将 24 个 episode 当成 24 个独立 match 来扩大统计效力。

**比较裁决：INCONCLUSIVE。**

后续可以选择 feed038 作为工程参考基线，因为结构更简单、容易复现，而不是因为已经证明其竞技能力优于 dyn。

---

# R3｜平台异常与部署状态隔离

**裁决：REVISE。停止盲提的决定正确，但“服务端异常”定性应降级。**

## 3.1 分离四种状态

| 状态 | v3 | v5 | v6 |
|---|---|---|---|
| Entry | `njz57x89dwxu` | `j1n4jo4rzuwq` | `zujkg2v9sifx` |
| 提交已受理 | 是 | 是 | 是 |
| 已产生对局 | 是 | 是 | 是 |
| 已产生评级 | 1239 | 1401 | 1381 |
| 观察时状态 | active | retired | retired |
| 当前部署 | 是 | 否 | 否 |

v4 的当前状态未在本轮冻结事实中完整提供，不应推断。

此次异常最准确的描述是：

> 官方已受理 v5/v6 并完成 placement 与评级更新，但复核时两者均处于 retired 状态，公开榜单及 current 指向旧 v3。平台所示替换原因与提交时间顺序存在表面不一致，具体生命周期机制尚未确认。

## 3.2 哪些事情仍然不知道

可能性包括平台晋级规则、赛季或任务作用域、异步状态同步、自动保留机制、后台回滚、展示缓存，以及实际服务端缺陷。

当前不能确定其中任何一个就是根因。

此外，“当前指向旧 v3”与“发生过从 v6 到 v3 的回退”也不是同一件事。除非保存了中间 active 状态快照，否则只能确认当前状态不符合预期，不能确认完整回退过程。

## 3.3 对应行动

建议独立登记：

```yaml
incident_id: EGG-PLATFORM-01
classification: PLATFORM_STATE_DISCREPANCY
root_cause: UNKNOWN
submission_acceptance: CONFIRMED
placement_execution: CONFIRMED
rating_update: CONFIRMED
expected_activation: NOT_OBSERVED_AT_RECHECK
observed_active_entry: njz57x89dwxu
observed_retired_entries:
  - j1n4jo4rzuwq
  - zujkg2v9sifx
activation_history: UNVERIFIED
public_activate_route: NOT_FOUND_IN_REVIEWED_API
deployment_gate: BLOCKED
additional_submit_calls_allowed: 0
```

后续保留只读检查，保存 UTC 时间、原始响应、entry 身份、版本、状态、替换原因、current 指针、榜单快照及对应 match ID。必要时通过官方支持渠道确认规则。

在平台问题解决前，v3 的后续 daily 对局只能归属于 v3，绝不能计入 v5/v6 的后续表现，也不能用它们评价新权重。

**不再第三次提交：CONFIRM。平台已确认存在服务端 Bug：REJECT。**

---

# R4｜下一步实验设计与停机规则

**裁决：REVISE。暂缓 K126 提议的直接单臂训练。**

我认为当前最大风险，是修复一个实验错误之后，立即进入另一个评价目标错误的训练周期。

继续训练 60 min 很可能获得一个更擅长击败 house:hard 的策略，但仍然无法击败真正的 ladder 对手。

## 4.1 建议的研发顺序

<card gap={1}>
  {#each [{id:"E0",name:"语义与执行路径准入",desc:"训练、导出、评估和提交输入一致",tag:"零训练",c:"#239675"},{id:"E1",name:"速度与稳定性机制诊断",desc:"测量完整时间、位移、蛋偏移及失稳",tag:"零训练",c:"#239675"},{id:"E2",name:"建立竞技速度代理",desc:"真人对手速度带、固定挑战者、独立留出",tag:"零训练",c:"#239675"},{id:"E3",name:"冻结训练预注册方案",desc:"唯一干预、基线、阈值、种子与停机规则",tag:"另行审批",c:"#c58a28"},{id:"E4",name:"单臂 60 min 机制试验",desc:"验证训练能否推进速度与稳定性边界",tag:"未授权",c:"#888888"},{id:"E5",name:"官方提交与部署验证",desc:"竞技门通过且平台状态问题解决",tag:"阻塞",c:"#c94c4c"}] as r,i}
    <row align="center" gap={3}>
      <box background={r.c+"18"} radius="lg" size="40px" align="center" justify="center">
        <text color={r.c} weight="medium">{r.id}</text>
      </box>
      <box flex={1} gap=0>
        **{r.name}**
        <caption>{r.desc}</caption>
      </box>
      <text color={r.c} size="xs" weight="medium">{r.tag}</text>
    </row>
    {#if i<5}
      <box width="40px" align="center">
        <icon name="arrow-down" color="secondary" size="sm"/>
      </box>
    {/if}
  {/each}
</card>

## 4.2 E0：修复并冻结速度输入合同

不建议禁止所有 feed，因为 dyn 本身就需要动态 feed。真正需要禁止的是**无声明的双重速度来源**。

建议明确两种合法模式：

| 模式 | 权威输入源 |
|---|---|
| `COMMAND_AUTHORITATIVE` | command.vx，禁止 feed.vx 覆盖 |
| `FEED_AUTHORITATIVE` | feed.vx，command 不承担实验变量角色 |

准入条件：

- 固定输入 0.30、0.38、0.45 三档，实际观测与设计值在预定浮点容差内一致。
- 同值等价路径至少使用原 32 局验证逐局轨迹身份，前提是执行环境支持确定性。
- 动态模式按实际状态逐步重算期望 feed，核验实际观测。
- 训练与评估均输出有效输入的统计摘要，不能只记录配置文本。
- `EVAL_OPPONENTS` 显式列出，不依赖隐式继承。

任何一项失败，停止后续训练准备。

## 4.3 E1：先搞清楚究竟差在哪里

我建议把下一轮核心研究问题由“如何提高 vx”改为：

> 当前冻结策略能否在可接受的蛋裂风险下，将有效完赛时间推进到具备真人竞争力的区间？如果不能，瓶颈发生在起步、稳态、控制还是稳定性约束？

需要新增以下测量。

| 指标 | 用途 |
|---|---|
| `effective_vx` | 实际策略输入 |
| `actual_forward_velocity` | 指令是否转化为真实速度 |
| `t_25/t_50/t_75/t_finish` | 将速度差分解到各赛段 |
| `egg_off` P50/P95/max | 判断高速稳定性 |
| `crack_time/position` | 定位失稳阶段 |
| `distance_remaining_at_rival_finish` | 衡量输局真实差距 |
| `termination_reason` | 区分完赛、蛋裂与提前截尾 |
| `finish_by_deadline` | 统一时间与稳定性评价 |

如果环境允许，应增加单跑或固定非干扰对手条件下的完整完赛测量。若不允许，必须明确记录截尾，不把未观测完赛时间填成终局时间。

### 建议的零训练扫描

保留 R1 导出权重 `mv_6e559ee516b8` 不变。

| 组 | 候选 |
|---|---|
| 历史对照 | 0.30 |
| 参考基线 | 0.38 |
| 局部细扫 | 0.34、0.36、0.40、0.42、0.44、0.46、0.48 |
| 失稳参照 | 0.52 |
| 动态参照 | 当前 dyn 原式 |

暂不引入大量新动态公式，避免在小样本上继续扩大选择空间。

最关键的是形成**完赛速度—蛋裂风险的 Pareto 前沿**，而不是再生成一张单纯的胜率排行榜。

## 4.4 E2：重新建立竞技代理

建议采用三级代理结构。

<card gap={3}>
  <row align="center">
    <box flex={1} gap={1}>
      **Tier 1｜工程回归**

      <caption>easy / medium / hard</caption>
      <caption>基础能力、运行正确性、明显退化</caption>
    </box>
    <icon name="shield-check" size="2xl" color="secondary"/>
  </row>
  <divider/>
  <row align="center">
    <box flex={1} gap={1}>
      **Tier 2｜计时压力代理**

      <caption>固定截止时间及独立完整完赛测量</caption>
      <caption>不依赖 house 对手先到能力</caption>
    </box>
    <icon name="timer" size="2xl" color="secondary"/>
  </row>
  <divider/>
  <row align="center">
    <box flex={1} gap={1}>
      **Tier 3｜竞技对手代理**

      <caption>合法可获得的快速对手或冻结自建挑战者</caption>
      <caption>检验对抗、相互作用与实际得分</caption>
    </box>
    <icon name="trophy" size="2xl" color="secondary"/>
  </row>
</card>

建议在 Tier 2 建立如下时间压力梯度。它们是根据本轮读数提出的工程探针，不是已经确认的官方分位数。

<card gap={2}>
  <title>建议的零训练计时压力梯度</title>
  <caption>截止时间内完整、未蛋裂地到线才计成功</caption>
  {#each [{t:4.80,n:"基础能力",p:1},{t:4.65,n:"当前竞争边缘",p:.75},{t:4.55,n:"主要压力区",p:.5833},{t:4.45,n:"高速挑战",p:.4167},{t:4.30,n:"极限压力",p:.1667}] as r}
    <row align="center" gap={2}>
      <box width="52px"><text weight="medium" tabularNums={true}>{r.t.toFixed(2)} s</text></box>
      <box flex={1}>
        <box height="12px" radius="sm" background="surface-tertiary">
          <box height="12px" radius="sm" background={r.t===4.55?"#d28a36":"#7396ba"} width={`${r.p*100}%`}/>
        </box>
      </box>
      <box width="92px"><caption>{r.n}</caption></box>
    </row>
  {/each}
  <caption>条长表示相对 4.20 s 的时间余量，不代表实测成功率。</caption>
</card>

定义核心指标：

\[
S(\tau)=P(T_{\rm finish}\leq\tau,\ \text{未蛋裂})
\]

该指标同时要求速度和稳定性，避免出现两个典型误判：

- 蛋不裂但跑得太慢，得分虚高；
- 少数成功局极快、大量局蛋裂，却因为只计算成功时间而显得优秀。

建议将 `S(4.55)` 作为第一版主要候选指标，但必须在新的确认池启用前，利用发现池检查是否存在严重地板或天花板效应。若失去区分性，应在接触确认池前重新冻结。

还应强调：计时压力代理不等于真人对抗代理。在存在碰撞、交互或对手影响的情况下，Tier 2 只能检验机制，不能独立承担官方提交门。

## 4.5 数据分池与统计纪律

此前使用的 200–215 和 0–31 已经被观察、分析并用于形成候选判断，不能再次冠以 fresh holdout。

建议新建：

| 数据池 | 建议规模 | 职责 |
|---|---:|---|
| 历史池 | 已有全部 | 回归与历史复现 |
| DISCOVERY | 64 个新 seeds | 扫描、机制定位 |
| SELECTION | 64 个新 seeds | 选择唯一候选 |
| CONFIRMATION | 128 个新 seeds | 冻结后一次性确认 |

若赛制支持双侧，每个 seed 双侧配对，确认池即每候选 256 episodes。

统计单位优先采用 seed，双方位置作为同一 seed 下的配对观测，不将所有 episode 当作独立样本。建议采用 seed 级配对 bootstrap，10,000 次，随机种子提前冻结。

上述规模是工程起始预算，并非已经完成统计功效分析。应使用发现池的配对差异方差验证其是否足以检测预期效果。

## 4.6 新训练的明确准入条件

以下是建议新增的 **TRAIN-ADMISSION-GATE**。

| Gate | 必须满足的条件 |
|---|---|
| G0 输入有效性 | E0 全部通过，无隐式覆盖 |
| G1 测量有效性 | 完赛、蛋裂、截尾可区分，时间基准一致 |
| G2 代理区分性 | 至少一个目标时间压力指标在参考基线上成功率处于 10%–90%，或已有其他可测连续差距 |
| G3 机制证据 | 确认速度与稳定性的具体瓶颈，并提出可被证伪的训练干预 |
| G4 数据隔离 | discovery、selection、confirmation 冻结且无交叉 |
| G5 预注册 | 训练预算、初始权重、唯一干预、主指标、阈值、比较基线全部冻结 |
| G6 授权 | owner 独立批准该训练候选 |

G0–G6 全部满足，才建议启动训练。

平台异常不必阻塞经授权的离线研究，但必须独立阻塞正式提交。

## 4.7 如果获准单臂 60 min，怎样判成功？

建议保留单臂方案，但将其定位为**继续训练的机制探索试验**，而不是充分的训练因果证明。

建议预注册以下起始判据：

| 指标 | 建议门槛 |
|---|---|
| 主要指标 | 相对冻结基线，目标截止时间成功率提升 ≥5 pp |
| 统计方向 | seed 配对差异 95% CI 下界 >0 |
| 蛋裂风险 | 蛋裂率增量的单侧 95% 上界 ≤+2 pp |
| house:hard 回归 | 得分率下降不超过 5 pp |
| 输入合同 | 零违反 |
| 训练预算 | 单臂 60 min，不自动延长 |
| 官方提交 | 不包含在训练授权内 |

以上数值为建议值，需在开训前结合基线分布、可达精度与样本量冻结。

**关键修正：没有同期等预算继续训练 CTRL 的单臂方案，只能证明候选相对冻结基线是否改善，不能隔离速度干预、额外训练时长与训练随机性的贡献。**

如果目标是严格验证 H3，应增加同期配对 CTRL，必要时进行多训练种子复现。单个训练 seed 下再多评估 seed，也不能替代训练重复。

## 4.8 明确停机规则

| 触发条件 | 处理 |
|---|---|
| 输入合同失效 | 立即停止，实验无效 |
| 无法获得可解释的时间与截尾测量 | 暂停训练准入 |
| 代理重新出现地板或天花板效应 | 返回代理设计，不开训 |
| 零训练方案已满足拟定目标 | 优先验证零训练候选，不自动开训 |
| 60 min 结束未达门槛 | 停止，不加时、不换阈值 |
| 主指标改善但稳定性越界 | 不晋级 |
| 点估计改善但统计证据不足 | INCONCLUSIVE，不晋级 |
| 平台部署身份未澄清 | 禁止新增官方提交 |
| 新机制、新预算或新候选 | 必须重新预注册与授权 |

---

# R5｜本轮总体裁决与知识库收口

**总体裁决：REVISE。**

不选择 CONFIRM，是因为 K126 虽然正确识别了参数覆盖问题，但后续官方实测已经要求改变原先建议的评价和训练路径。

不选择 FALSIFY，是因为被否定的是原 R1 干预实现及代理充分性，而不是整个 Egg Run 技术路线。

不选择 INCONCLUSIVE，是因为本轮已经获得足以改变研发决策的确定性证据，并非所有结论都无法判定。

## 5.1 对既有结论的影响

| 既有结论 | 新裁决 | 处理 |
|---|---|---|
| R1 实际训练了 vx=0.45 | REJECT | 撤销 |
| R1 证明更高速度训练失败 | REJECT | 改为未检验 |
| K126 feed 覆盖根因 | CONFIRM | 正式登记 |
| 固定权重对有效 vx 敏感 | CONFIRM | 保留 |
| 0.38 是当前扫描最优点 | CONFIRM | 限定本地扫描池 |
| 0.38 是官方最优速度 | REJECT | 无证据 |
| dyn 比固定指令更优 | REJECT | 未确立 |
| TS 满分代表可提交 | REJECT | 取消充分条件 |
| house:hard 可独立承担竞技晋级 | REJECT | 降级 |
| 官方主要观测败因为对手先到 | CONFIRM | 限定已观察样本 |
| 已证明底层物理瓶颈是速度不足 | REVISE | 保留机制假设 |
| v5/v6 官方受理并产生评级 | CONFIRM | 保留 |
| 平台服务端 Bug 已确认 | REVISE | 改为状态差异待查 |
| 不再盲目第三次提交 | CONFIRM | 维持 |
| 直接开始新单臂训练 | REJECT | 先完成 E0–E2 |

## 5.2 建议新增知识库记录

建议作为 K126 的后续独立记录，使用仓库下一个可用编号，不覆盖 K126 的历史原文。

建议标题：

`Egg Run — Intervention Validity, Proxy Failure and Ladder Close-out`

建议正式登记五项长期有效的研究纪律：

| 编号 | 知识结论 |
|---|---|
| EGG-C01 | 配置变化不等于策略实际输入变化，必须验证干预可达性。 |
| EGG-C02 | 训练内满分不代表目标环境竞争力，饱和代理不得独立承担晋级。 |
| EGG-C03 | 固定策略的有效速度指令呈非单调性能响应，当前存在高速失稳证据。 |
| EGG-C04 | 先到事件条件时间不等于无条件配对完赛时间，必须处理截尾。 |
| EGG-C05 | 提交受理、评级更新、部署激活和持续竞技是四个独立状态。 |

其中 EGG-C01、C02、C04、C05 建议作为跨赛题治理规则，而非 Egg Run 特例。

## 5.3 尚未解释的残余假设

| 假设 | 状态 | 下一步证据 |
|---|---|---|
| H-E01：R1 权重仍有未利用的指令速度潜力 | OPEN | 密集局部扫描 |
| H-E02：高速失稳主要来自蛋偏移控制 | OPEN | 偏移、速度、蛋裂时间序列 |
| H-E03：竞争差距主要来自起步阶段 | OPEN | 分段计时 |
| H-E04：dyn 能改善速度稳定性前沿 | OPEN | 配对计时与稳定性评估 |
| H-E05：继续训练可推进当前前沿 | UNTESTED | 有效干预训练 |
| H-E06：house 对候选排序仍有部分预测力 | OPEN | 多候选跨代理验证 |
| H-E07：平台存在自动替换或回退机制 | OPEN | 官方生命周期说明、状态历史 |

---

# 最终五轮裁决总表

| 评审轮次 | 裁决 | 对应行动 |
|---|---|---|
| R1 根因与实验前提 | <text color="success" weight="medium">CONFIRM</text> | 原 R1 改记无效干预，训练假设未检验 |
| R2 代理与评级效度 | <text color="warning" weight="medium">REVISE</text> | house 降级，候选优劣不判 |
| R3 平台异常处置 | <text color="warning" weight="medium">REVISE</text> | 保持停提，根因改为未知 |
| R4 下一步与停机 | <text color="warning" weight="medium">REVISE</text> | 先零训练标定，后训练审批 |
| R5 总体研究收口 | <text color="warning" weight="medium">REVISE</text> | 记录修订后收口，研究线开放 |

## 机器可读裁决

```json
{
  "review_id": "EGG-RUN-CLOSE-1",
  "review_date": "2026-12-24",
  "protocol": "SOP_V2",
  "review_mode": "INDEPENDENT_LOGICAL_REVIEW",
  "evidence_scope": "SUPPLIED_FROZEN_FACTS",
  "independent_artifact_execution": false,
  "overall_verdict": "REVISE",
  "close_disposition": "CLOSE_AFTER_RECORD_CORRECTIONS",
  "research_line": "OPEN",
  "round_verdicts": {
    "R1": "CONFIRM",
    "R2": "REVISE",
    "R3": "REVISE",
    "R4": "REVISE",
    "R5": "REVISE"
  },
  "findings": {
    "feed_override_root_cause": "CONFIRMED_ON_SUPPLIED_EVIDENCE",
    "original_r1_intervention": "INVALID",
    "original_speed_training_hypothesis": "UNTESTED",
    "fixed_weight_feed_sensitivity": "CONFIRMED",
    "feed038_local_improvement": "SUPPORTED",
    "feed038_global_optimality": "NOT_ESTABLISHED",
    "dyn_superiority": "NOT_ESTABLISHED",
    "ladder_candidate_comparison": "INCONCLUSIVE",
    "observed_ladder_loss_mode": "RIVAL_FINISHED_DOMINANT",
    "physical_speed_bottleneck": "OPEN",
    "house_hard_regression_utility": "RETAINED",
    "house_hard_standalone_promotion_gate": "REJECTED"
  },
  "ladder_episode_recount": {
    "feed038": {
      "wins": 9,
      "losses": 14,
      "draws": 1,
      "score": 9.5,
      "episodes": 24
    },
    "dyn": {
      "wins": 9,
      "losses": 15,
      "draws": 0,
      "score": 9,
      "episodes": 24
    },
    "combined_losses": 29,
    "combined_rival_finished_losses": 28,
    "combined_observed_self_cracks": 1
  },
  "platform": {
    "classification": "PLATFORM_STATE_DISCREPANCY",
    "root_cause": "UNKNOWN",
    "observed_active_entry": "njz57x89dwxu",
    "feed038_entry": "j1n4jo4rzuwq",
    "dyn_entry": "zujkg2v9sifx",
    "feed038_observed_status": "RETIRED",
    "dyn_observed_status": "RETIRED",
    "activation_history_verified": false,
    "deployment_gate": "BLOCKED"
  },
  "required_record_corrections": [
    "EGG-C01",
    "EGG-C02",
    "EGG-C03",
    "EGG-C04",
    "EGG-C05"
  ],
  "next_recommended_phase": "ZERO_TRAINING_MECHANISM_AND_PROXY_CALIBRATION",
  "recommended_reference_baseline": "feed038",
  "reference_selection_basis": "SIMPLICITY_NOT_PROVEN_SUPERIORITY",
  "authorization": {
    "new_training": "NOT_AUTHORIZED",
    "additional_official_submission": "NOT_AUTHORIZED",
    "max_additional_training_minutes": 0,
    "max_additional_submit_calls": 0,
    "owner_separate_approval_required": true
  },
  "reopen_training_conditions": [
    "INTERVENTION_REACHABILITY_VERIFIED",
    "MEASUREMENT_VALIDITY_VERIFIED",
    "COMPETITIVE_PROXY_CALIBRATED",
    "FALSIFIABLE_MECHANISM_IDENTIFIED",
    "FRESH_POOLS_FROZEN",
    "PREREGISTRATION_APPROVED",
    "OWNER_AUTHORIZED"
  ]
}
```

## 给执行 Agent 的最终指令

<WritingBlock id="58321" variant="standard">【EGG-RUN-CLOSE-1｜REVISE 后收口】

接受 K126 对 feed override 的根因诊断。原 R1 改记 INVALID_INTERVENTION，速度训练假设 UNTESTED，保留全部历史权重、实验及提交记录。

按 EGG-C01..C05 完成记录级整改。house:hard 保留工程回归及辅助评估资格，取消其独立训练晋级与提交门资格。feed038 作为工程参考基线，不宣称优于 dyn。

v5/v6 均保留真实提交及 placement 事实，平台状态登记为 PLATFORM_STATE_DISCREPANCY，根因 UNKNOWN。v3 后续 daily 对局独立归档，禁止混入新候选证据。

本轮记录整改完成后收口，Egg Run 研究线保持 OPEN。

下一候选优先设计 E0–E2 零训练机制诊断与竞技代理标定方案，重点核验有效输入、分段计时、蛋裂风险、终局截尾、速度稳定性 Pareto 前沿和独立评估池。先提交设计与预算供 owner 审批。

当前不授权新训练、不授权第三次官方提交、不授权自动重试。单臂 60 min 方案须完成新准入门及独立预注册后另行申请。

不得回改历史判据，不得将已观察的 seeds 重新标记为 fresh holdout，不得将本轮建议冒充既有预注册门。</WritingBlock>

**最终研究建议：下一轮最值得投入的不是 GPU 训练时间，而是建立一个能够区分“跑得稳”和“跑得赢”的评价体系。** 本轮已经证明现有策略中存在可通过零训练释放的性能，但尚未证明这些性能足以转化为真人竞技优势。在这个区别得到可靠测量之前，新增训练的研究收益仍然难以判断。