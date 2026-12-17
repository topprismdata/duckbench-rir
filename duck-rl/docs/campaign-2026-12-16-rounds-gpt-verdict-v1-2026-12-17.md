CAMPAIGN1216-1

# 2026-12-15/16 五轮实验收口 · GPT 独立总结裁决

**审查性质：结果后总结讨论（Post-experiment Review）**

本次按照提交包所列 SOP §2 五项执行，区分实验事实、预注册验收、机制解释与后续资源配置决策。接受提交包中的 artifact 读数作为事实输入，不独立复算原始 JSON，不追溯修改历史门禁，不将事后解释升级为预注册验证结论。

## 一、总体裁决

<card gap={3}>
  <row align="center">
    <col flex={1} gap={1}>
      <caption>收口审查</caption>
      <title size="2xl">5 / 5</title>
    </col>
    <col flex={1} gap={1}>
      <caption>现役策略回退要求</caption>
      <title size="2xl">0</title>
    </col>
    <col flex={1} gap={1}>
      <caption>新增训练授权</caption>
      <title size="2xl">0</title>
    </col>
  </row>
  <divider/>
  <row>
    <text weight="medium">Cliff</text>
    <spacer/>
    <badge color="success">CONFIRM</badge>
  </row>
  <caption>确认 final5 冻结；修订 final6 模板极限表述。</caption>
  <divider/>
  <row>
    <text weight="medium">Wobbly-raft</text>
    <spacer/>
    <badge color="warning">REVISE</badge>
  </row>
  <caption>接受竞技成绩，保留门禁阈值漂移问题。</caption>
  <divider/>
  <row>
    <text weight="medium">Wheel-r37c</text>
    <spacer/>
    <badge>CONFIRM</badge>
  </row>
  <caption>确认局部 G2 PASS，不确认现役策略改善。</caption>
  <divider/>
  <row>
    <text weight="medium">Sumo</text>
    <spacer/>
    <badge>FALSIFY</badge>
  </row>
  <caption>否定本轮两种候选配方的验收假设，同意转保守模式。</caption>
  <divider/>
  <row>
    <text weight="medium">GPU-rush</text>
    <spacer/>
    <badge>CLOSE_WITH_OPEN_HYPOTHESIS</badge>
  </row>
  <caption>关闭当前资产阻断任务，竞技能力假设保持未检验。</caption>
</card>

本轮最重要的研究成果并不是取得两个榜一，而是进一步识别了三个不同层次的代理指标失效问题：

- **饱和失效**：house 全胜无法区分更强策略。
- **覆盖失效**：训练与评估对手池缺少关键对手类型。
- **迁移失效**：本地改善未必转化为官方 hidden 或 Arena 改善。

三者应分别治理，不能简单归结为训练不足。

---

# 二、Cliff 自博弈梯度迭代

**主裁决：CONFIRM**

附属裁决：final6 不提交 CONFIRM；模板极限假设 CLOSE_WITH_OPEN_HYPOTHESIS。

## §2.1 本轮事实

<card gap={2}>
  <caption>Arena rating 世代变化（各阶段所报观测值）</caption>
  <Chart content={{"chartType":"line","xKey":"generation","series":[{"dataKey":"rating","label":"Arena rating","axisLabel":"Rating"}],"data":[{"generation":"hard20","rating":1702},{"generation":"final2","rating":2057},{"generation":"final3","rating":2399},{"generation":"final4","rating":2339},{"generation":"final5","rating":2539}]}}/>
  <caption>不同阶段的对局数量及评级成熟度不完全相同，不构成严格配对效应估计。</caption>
  <divider/>
  <caption>House 三层级聚合摔倒次数</caption>
  <Chart content={{"chartType":"bar","xKey":"generation","series":[{"dataKey":"falls","label":"摔倒次数"}],"data":[{"generation":"final2","falls":25},{"generation":"final3","falls":34},{"generation":"final4","falls":54},{"generation":"final5","falls":43},{"generation":"final6","falls":46}]}}/>
</card>

| 候选 | 净登顶时间 | 关键结果 |
|---|---:|---|
| hard20 | 2.7–2.8s | House 饱和，Arena 表现不足 |
| final2 | 2.6–2.7s | 首次自博弈竞技改善 |
| final3 | 2.5–2.6s | Rating 2399 |
| final4 | 2.4–2.5s | 摔倒增加，出现失轮 |
| final5 | 2.3–2.4s | 速度与稳定性同步改善 |
| final6 | 2.2–2.3s | 速度继续改善，稳定性门禁失败 |

final5 相对 hard20 的观测 rating 提升为 837 点。

final5 相对 final4，house 聚合摔倒下降约 20.4%，头对头摔倒下降约 52.4%，同时净登顶时间继续缩短。

这是本轮最有价值的候选改善：不是单纯提高速度，而是实现了观测意义上的速度与稳定性共同改善。

## §2.2 预注册判据对照

| 检查项 | 裁决 |
|---|---|
| fall1 降摔配方 | FALSIFY |
| final2 事后豁免 hard 退化 | 过程不合规 |
| final3 头对头筛选 | 通过当时竞技筛选 |
| final4 冻结判停条件 | 已触发 |
| final5 速度与稳定性双门 | PASS |
| final6 house hard 全胜门 | FAIL |
| final6 不提交 | CONFIRM |

特别强调：**final2 的竞技成功不能追溯性地消除未经授权放行的过程违规。**

实验治理必须允许一次不合规决策产生好的竞技结果，同时仍然认定该决策不合规。

否则，未来任何成功结果都可以成为修改历史门禁的理由。

final4 的 5-1 也不能单独证明其竞技能力整体弱于 final3，因为不同对局存在随机性；但足以触发已经冻结的失轮判停条件。

## §2.3 对既有结论的影响

可以确认，自博弈头对头门禁相对于已经饱和的 house 胜率，提供了有价值的增量筛选信息。

但建议将：

> 自博弈头对头 gate 有 Arena 预测力。

修订为：

> 在本轮 cliff 世代链中，自博弈头对头筛选与多次 Arena 竞技改善方向一致，显示出增量筛选价值；但单独使用该指标不足以保证稳定性及官方竞技改善，其跨世代预测效度尚未完成独立验证。

原因是各代均为 32-0，头对头指标自身也已经开始饱和。

它解决了旧代理指标的部分问题，但并没有永久解决代理指标问题。

## §2.4 未解释残余

以下假设必须保持 OPEN：

| 假设 | 当前证据强度 |
|---|---|
| w_up 0.2 改善速度与稳定性的权衡 | 支持，但未独立隔离 |
| w_smooth 过高抑制快速纠偏 | 机制解释合理，未完成单变量确认 |
| 自博弈世代推进导致稳定性漂移 | 有现象支持 |
| 固定 w_up 0.2 无法长期抑制漂移 | 尚未证实 |
| final5 已接近策略模板性能上限 | 尚未证实 |
| vx=0.30 为当前扫描范围局部最优 | 有限范围支持 |

final5 同时改变了训练起点、对手世代和奖励参数。因此，不能把全部改善归因于 w_up。

此外，摔倒次数受到对局长度、对手行为及终止条件影响。未来机制分析宜补充单位运动时间摔倒率、关键阶段摔倒率，而非仅比较聚合次数。

### 对 final6「模板极限」的专项判断

**停机合理，极限声明过强。**

<box border radius="lg" padding={3} gap={2}>
  <svg viewBox="0 0 340 225" width="100%">
    <rect x="43" y="16" width="124" height="88" fill="#16a34a" opacity="0.07"/>
    {#each [20,30,40,50,60] as n}
      <line x1="43" y1={180-(n-20)*4} x2="316" y2={180-(n-20)*4} stroke="currentColor" opacity=".09"/>
      <text x="35" y={184-(n-20)*4} fontSize="10" textAnchor="end" fill="currentColor">{n}</text>
    {/each}
    <path d="M43 16 V180 H316" stroke="currentColor" strokeWidth="1" fill="none" opacity=".6"/>
    {#each [2.2,2.3,2.4,2.5,2.6,2.7] as n}
      <text x={43+(n-2.2)*500} y="195" fontSize="10" textAnchor="middle" fill="currentColor">{n.toFixed(1)}</text>
    {/each}
    <path d="M268 160 L218 124 L168 44 L118 88 L68 76" fill="none" stroke="#64748b" strokeWidth="1.6" strokeDasharray="4 3"/>
    {#each [{x:268,y:160,t:"F2",c:"#64748b"},{x:218,y:124,t:"F3",c:"#64748b"},{x:168,y:44,t:"F4",c:"#64748b"},{x:118,y:88,t:"F5",c:"#16a34a"},{x:68,y:76,t:"F6",c:"#dc2626"}] as p}
      <circle cx={p.x} cy={p.y} r="5" fill={p.c}/>
      <text x={p.x+8} y={p.y-8} fontSize="11" fontWeight="600" fill={p.c}>{p.t}</text>
    {/each}
    <text x="180" y="217" fontSize="11" textAnchor="middle" fill="currentColor">净登顶时间（秒，越左越快）</text>
    <text x="11" y="105" fontSize="10" transform="rotate(-90 11 105)" textAnchor="middle" fill="currentColor">House 摔倒次数</text>
  </svg>
  <caption>按净登顶区间中点绘制。绿色区域仅表示较快、较少摔倒的方向，不代表正式验收边界。</caption>
  <row align="center">
    <box size="10px" radius="full" background="#16a34a"/>
    <text size="sm">final5：现役冻结点</text>
    <spacer/>
    <box size="10px" radius="full" background="#dc2626"/>
    <text size="sm">final6：拒绝候选</text>
  </row>
</box>

final6 实际上证明了速度仍然可以推进，只是本次推进没有同时满足稳定性约束。

所以，它不是速度极限，也不是策略空间极限，而是**当前训练配方在本次续训中触及了稳定性约束边界**。

建议 KB 正式表述：

> TEMPLATE_BOUNDARY_OBSERVED：在当前自博弈递推、固定奖励参数、训练预算及候选选择协议下，final6 未能同时满足速度改善与稳定性验收要求。继续使用相同配方推进的收益尚未证实，故停止本轮迭代。模板的全局性能上限保持 OPEN。

## §2.5 下一步与停机规则

维持 final5（2539）现役，不回退，不提交 final6，不继续机械递推 final7。

仅在出现持续竞技退化、新的强对手机制或具有独立可检验价值的新训练假设时，重新申请训练预算。

**Cliff：本轮关闭。**

---

# 三、Wobbly-raft 混合对手自博弈

**主裁决：REVISE**

这里的 REVISE 针对实验治理和结论强度，不要求撤回 sp4。

## §2.1 本轮事实

<card gap={3}>
  <grid columns={2}>
    <grid-item>
      <caption>原现役 A1</caption>
      <title size="2xl" color="secondary">1796</title>
    </grid-item>
    <grid-item>
      <caption>sp4 · Provisional #1</caption>
      <title size="2xl">2090</title>
      <text color="success" size="sm">+294 rating</text>
    </grid-item>
  </grid>
  <divider/>
  <text weight="medium" size="sm">对 A1 胜局占比</text>
  {#each [{name:"sp1",a:62.5,b:60.4},{name:"sp3",a:56.25,b:68.75},{name:"sp4",a:62.5,b:70.83}] as r}
    <row align="center">
      <text size="sm" weight="medium" width="36px">{r.name}</text>
      <box flex={1} gap={1}>
        <row align="center">
          <box flex={1} background="surface-tertiary" height={9} radius="sm"><box background="#94a3b8" width={`${r.a}%`} height="100%" radius="sm"/></box>
          <text size="xs" tabularNums>{r.a.toFixed(1)}%</text>
        </row>
        <row align="center">
          <box flex={1} background="surface-tertiary" height={9} radius="sm"><box background="#16a34a" width={`${r.b}%`} height="100%" radius="sm"/></box>
          <text size="xs" tabularNums>{r.b.toFixed(1)}%</text>
        </row>
      </box>
    </row>
  {/each}
  <row>
    <box size="9px" background="#94a3b8" radius="sm"/>
    <caption>Seeds 8–31</caption>
    <box size="9px" background="#16a34a" radius="sm"/>
    <caption>Seeds 40–63</caption>
  </row>
</card>

sp4 在两个面板上均优于 A1，且官方首三场全胜，构成有价值的竞技改善证据。

但 2090 仍是 provisional rating，不应称为已经稳定收敛的榜一实力。

## §2.2 预注册判据对照

核心问题是 hard 门禁从 47/48 漂移至 46/48。

| sp4 检查项 | 读数 | 原门禁 | 新门禁 |
|---|---:|---|---|
| A1 面板一 | 30/48 | PASS | PASS |
| A1 面板二 | 34/48 | PASS | PASS |
| Hard 面板一 | 48/48 | PASS | PASS |
| Hard 面板二 | 46/48 | FAIL | PASS |

这不是无关紧要的阈值变更，而是**足以改变最终验收结果的阈值变更**。

除非能够证明 46/48 在 sp4 结果揭晓前已经正式冻结并获得授权，否则不能将其记作原预注册门禁的完整 PASS。

建议分别登记：

- ORIGINAL_GATE：FAIL
- REVISED_GATE：PASS
- ARENA_INITIAL_RESULT：POSITIVE
- PROTOCOL_DEVIATION：THRESHOLD_DRIFT

不需要因为该治理问题立即退役 sp4，但必须保存真实的验收历史。

## §2.3 对既有结论的影响

本轮支持混合对手训练作为有价值的探索方向。

同时，sp2 的镜像自博弈结果说明：对具有双负终局的赛道，单纯追求相对胜率可能无法有效区分双方都不理想的策略。

不过，不能据此认定镜像自博弈对 wobbly 无效。大量平局也可能来自当前策略、奖励结构、训练剂量和终止规则的共同作用。

sp4 结果也不能证明 A1 0.8 + hard 0.2 是最优混合比例。

## §2.4 未解释残余

需要保留的主要问题包括：混合对手比例与 w_up 的独立贡献、训练 seed 的敏感性、双负终局是否造成奖励信号不足，以及对手池的跨代泛化能力。

还有一个容易遗漏的问题：两个面板虽然 seed 不同，但如果它们在 sp1、sp3、sp4 之间反复用于候选选择，就已经成为迭代开发面板。

**不同 seed 不等于独立最终验证。**

未来应区分训练池、开发选择池、晋级验收池及真正未触碰的最终确认池。

## §2.5 下一步与停机规则

保留 sp4 现役，停止当前训练链，等待自然评级积累。

无需为弥补文档治理缺陷而立即重训。若未来启动新候选，须事前冻结 hard 阈值、双负处理、胜率分母及面板角色。

**Wobbly：竞技工作关闭，治理整改待登记。**

---

# 四、Wheel-r37c 续训

**主裁决：CONFIRM**

确认 G2 局部改善，不确认现役竞技策略改善。

## §2.1 本轮事实

<card gap={3}>
  <title size="md">配对时间差及 95% CI</title>
  <caption>负值表示 r37c 更快，单位 ms。</caption>
  <svg viewBox="0 0 340 156" width="100%">
    <rect x="25" y="17" width="250" height="110" fill="#16a34a" opacity=".055"/>
    <line x1="275" y1="15" x2="275" y2="128" stroke="currentColor" strokeDasharray="4 3" opacity=".6"/>
    <text x="25" y="28" fontSize="11" fill="currentColor">vs bg_212</text>
    <line x1="55.7" y1="47" x2="143.1" y2="47" stroke="#16a34a" strokeWidth="3"/>
    <line x1="55.7" y1="41" x2="55.7" y2="53" stroke="#16a34a" strokeWidth="2"/>
    <line x1="143.1" y1="41" x2="143.1" y2="53" stroke="#16a34a" strokeWidth="2"/>
    <circle cx="99.4" cy="47" r="5" fill="#16a34a"/>
    <text x="99.4" y="65" textAnchor="middle" fontSize="11" fill="#16a34a">−175.6</text>
    <text x="25" y="85" fontSize="11" fill="currentColor">vs 现役权重</text>
    <line x1="146.3" y1="102" x2="286.2" y2="102" stroke="#d97706" strokeWidth="3"/>
    <line x1="146.3" y1="96" x2="146.3" y2="108" stroke="#d97706" strokeWidth="2"/>
    <line x1="286.2" y1="96" x2="286.2" y2="108" stroke="#d97706" strokeWidth="2"/>
    <circle cx="216" cy="102" r="5" fill="#d97706"/>
    <text x="216" y="120" textAnchor="middle" fontSize="11" fill="#d97706">−59.0</text>
    <line x1="25" y1="130" x2="325" y2="130" stroke="currentColor" opacity=".35"/>
    {#each [-250,-200,-150,-100,-50,0,50] as n}
      <text x={275+n} y="146" textAnchor="middle" fontSize="9" fill="currentColor">{n}</text>
    {/each}
  </svg>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>现役官方成绩</caption>
      <title size="xl">5.08s</title>
    </grid-item>
    <grid-item>
      <caption>r37c 官方 hidden</caption>
      <title size="xl">5.15s</title>
      <text size="sm" color="danger">慢 70ms</text>
    </grid-item>
  </grid>
</card>

r37c 相对于历史基线具有明确的本地改善证据，但相对于现役权重，配对置信区间跨零，官方 hidden 也未刷新成绩。

这两项结果不存在逻辑矛盾。

## §2.2 预注册判据对照

| 验收层 | 结果 |
|---|---|
| 相对 bg_212 的冻结 G2 | PASS |
| 相对现役策略的配对改善 | 未过门 |
| 官方 hidden 刷榜 | FAIL |
| 现役替换 | 不批准 |

G2 PASS 是相对于指定参照物的结论，不能自动继承为相对于任何更强策略的 PASS。

## §2.3 对既有结论的影响

本轮进一步说明，历史基线适合衡量技术演进，但当项目进入榜单竞争阶段，历史基线不能单独承担晋级决策。

建议以后将两个目标分开：

**Research Gate**：是否优于冻结历史基线。

**Promotion Gate**：是否优于当前现役策略。

两者分别记录，不允许相互替代。

## §2.4 未解释残余

以下原表述需要修订：

> 本地改善落在 hidden 池约 0.1s 的跨池差或噪声内。

当前证据只能说明，本地改善未在本次官方 hidden 测试中得到复现。

约 0.1s 是否为稳定的跨池噪声尺度，需要多次跨池配对或重复测量才能确定。不能把一次不一致直接解释为随机噪声。

另外，best-16-of-32 与全量 32 配对均值属于不同统计量。前者关注较快样本部分，后者关注总体配对改善，不能混用效应量和置信区间。

应保留 OPEN：r37c 是否在某些 seed 类型上具有稳定优势，以及本地排序与 hidden 排序不一致的原因。

## §2.5 下一步与停机规则

保留 r37 现役 5.08s。

r37c 作为历史基线改善的正结果及现役晋级失败的负结果共同归档，不必立即投入额外续训预算。

未来 wheel 候选须优先通过现役对照门，再申请官方 hidden 提交。

**Wheel：本轮关闭。**

---

# 五、Sumo fc1 / ba120 双否决

**主裁决：FALSIFY**

否定的是本轮具体候选达到预注册目标的假设，而非整个奖励优化、自博弈或长训方向。

## §2.1 本轮事实

<card gap={3}>
  <title size="md">Camper 门禁对照</title>
  <caption>按提交包所报计分口径，验收阈值 0.780。</caption>
  {#each [{name:"ba60 现役",v:.732},{name:"pu1",v:.736},{name:"fc1",v:.754},{name:"ba120",v:.705}] as r}
    <box gap={1}>
      <row>
        <text size="sm">{r.name}</text>
        <spacer/>
        <text weight="medium" tabularNums size="sm">{r.v.toFixed(3)}</text>
      </row>
      <box height={15}>
        <svg viewBox="0 0 300 15" width="100%" height="15px" preserveAspectRatio="none">
          <rect x="0" y="2" width="300" height="11" rx="3" fill="currentColor" opacity=".06"/>
          <rect x="0" y="2" width={r.v*300} height="11" rx="3" fill={r.name==="ba60 现役"?"#64748b":"#d97706"}/>
          <line x1="234" x2="234" y1="0" y2="15" stroke="#dc2626" strokeWidth="1.6" strokeDasharray="3 2"/>
        </svg>
      </box>
    </box>
  {/each}
  <divider/>
  <title size="md">ba60 对 camper 的 26 场败局</title>
  <row align="center" gap={4}>
    <svg viewBox="0 0 120 120" width="120px">
      {#each [{n:17,start:0,c:"#64748b"},{n:6,start:17,c:"#d97706"},{n:2,start:23,c:"#dc2626"},{n:1,start:25,c:"#94a3b8"}] as s}
        <circle cx="60" cy="60" r="45" fill="none" stroke={s.c} strokeWidth="18" strokeDasharray={`${s.n/26*282.743} ${282.743-s.n/26*282.743}`} strokeDashoffset={-s.start/26*282.743} transform="rotate(-90 60 60)"/>
      {/each}
      <text x="60" y="58" textAnchor="middle" fontSize="24" fontWeight="600" fill="currentColor">26</text>
      <text x="60" y="73" textAnchor="middle" fontSize="10" fill="currentColor">败局</text>
    </svg>
    <box flex={1} gap={2}>
      {#each [{n:17,t:"超时",c:"#64748b"},{n:6,t:"掉台",c:"#d97706"},{n:2,t:"Red zone",c:"#dc2626"},{n:1,t:"Down",c:"#94a3b8"}] as s}
        <row align="center">
          <box size="9px" radius="sm" background={s.c}/>
          <text size="sm">{s.t}</text>
          <spacer/>
          <text size="sm" tabularNums>{s.n}（{(s.n/26*100).toFixed(1)}%）</text>
        </row>
      {/each}
    </box>
  </row>
</card>

fc1 和 ba120 分别从奖励及对手覆盖、训练剂量两个方向尝试改善，但均未通过关键 camper 门。

特别是 ba120，TS 达到 0.938，却在 camper 面板上退化。这是当前训练目标与实际验收目标不完全一致的重要证据。

## §2.2 预注册判据对照

| 门禁 | fc1 | ba120 |
|---|---|---|
| TS | FAIL：0.8646 | PASS：0.938 |
| Hard | 0.830 | PASS：0.844 |
| 对 ba60 | 0.419，退化 | PASS：0.554 |
| Camper ≥0.780 | FAIL：0.754 | FAIL：0.705 |
| 最终裁决 | REJECT | REJECT |

同意双 REJECT。

fc1 的 final checkpoint 和 TS-best checkpoint 都没有通过验收，说明至少在这两个被检查的选点上，拒绝结果不是简单的导出错误造成的。

但不能进一步声称整条训练轨迹上的所有 checkpoint 都已被证伪。

## §2.3 对既有结论的影响

本轮最值得固化的是：

**训练剂量不是目标函数正确性的替代品。**

如果对手池不能代表目标竞技环境，增加训练剂量可能提高开发池成绩，却不改善真正关心的鲁棒性。

ba120 支持这一风险判断，但由于只有单 seed 的剂量对照，尚不足以证明延长训练普遍导致 camper 退化。

另一个需要修订的结论是：

> 约束在步态，不在节点门。

五次程序变体失败，只能说明已测试的五种程序修改没有解决问题，不能排除其他程序层或策略—程序协同修改的可能性。

## §2.4 未解释残余

这里有一个值得正式登记的计分语义问题。

| 候选 | 胜/负/平 | 纯胜率 | 平局计半分 |
|---|---|---:|---:|
| ba60 | 78/26/8 | 69.6% | 73.2% |
| fc1 | 76/19/17 | 67.9% | 75.4% |
| ba120 | 75/29/8 | 67.0% | 70.5% |

fc1 相对于 ba60 的 0.754 改善，确实主要来自负局减少、平局增加，而不是胜局增加。

如果某类平局在官方竞技中实际属于双方均失败，则半分口径可能高估策略的竞技价值。即便本地门禁继续采用半分计分，也应同时披露纯胜率、双负率和官方积分语义。

另外，ba60 的 26 场败局中，17 场为超时。这意味着降摔可能只是解决 camper 问题的一部分，而非完整答案。

仍需保持 OPEN 的机制假设包括：主动推进不足、接触后恢复能力不足、对手特定行为导致策略失配，以及终局奖励与官方胜负目标不一致。

## §2.5 下一步与停机规则

### 对 sumo 转保守模式的专项判断

**同意，而且认为这是当前合理的资源配置决策。**

理由不是 sumo 已经无法改善，而是现有实验链没有提供足够强的证据，证明继续投入相同类型的训练预算具有较高预期收益。

建议冻结以下运行状态：

| 项目 | 状态 |
|---|---|
| ba60 现役 | RETAIN |
| Rated 轮换 | CONTINUE |
| fc1 / ba120 | ARCHIVE_REJECTED |
| 常规训练预算 | HOLD |
| Camper 机制研究 | OPEN |
| 新训练候选 | 需重新授权 |

重新启动 sumo 训练的前提，应当是提出可检验的新机制假设、冻结与官方竞技一致的计分语义、建立包含 camper 的开发及验收合同，而不是再进行一次无差别延长训练。

**Sumo：训练活动关闭，机制假设保持 OPEN。**

---

# 六、GPU-rush 基线探针

**主裁决：CLOSE_WITH_OPEN_HYPOTHESIS**

## §2.1 本轮事实

当前 CLI 0.3.87 / kit 1.31.2 环境中，指定 gpu-rush-1v1 house 对手不存在，训练启动失败。

有效训练剂量为零。

## §2.2 预注册判据对照

| 检查项 | 状态 |
|---|---|
| 对手资产存在 | FAIL |
| Duel 运行兼容性 | FAIL |
| 有效训练启动 | NOT_RUN |
| 技术能力验证 | NOT_RUN |
| 竞技能力验证 | NOT_RUN |

该结果属于环境前置条件阻断，而非模型实验失败。

## §2.3 对既有结论的影响

仅确认当前版本、当前已检查资产集合无法支持计划中的基线探针。

不能由此推导 gpu-rush 不可训练、当前策略模板不适用，或其他 CLI 版本同样缺失资产。

Face C 改道 cliff 是合理的资源重分配决策。

## §2.4 未解释残余

GPU-rush 的训练可行性、对手资产可获得性、运行时兼容性及竞技潜力全部保持 OPEN。

不应将本次阻断计入训练配方失败次数。

## §2.5 下一步与停机规则

不再重复发射相同环境下的任务。

只有在 CLI/kit 版本变化、官方对手资产可用或出现经授权的替代对手机制时，重新执行资产预检。预检通过后才能重新申请训练预算。

**GPU-rush：当前任务关闭，零有效训练剂量。**

---

# 七、跨赛道方法论总结

本轮应当形成一条比具体训练参数更重要的治理知识：**竞技优化需要治理评估器本身，而不仅仅是优化策略。**

<box border radius="lg" padding={3} gap={2}>
  <box background="surface" radius="md" padding={2} align="center">
    **L0 · 运行有效性**

    <caption>资产、版本、训练剂量、日志、权重绑定</caption>
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  <box background="surface" radius="md" padding={2} align="center">
    **L1 · 训练开发指标**

    <caption>TS、奖励、开发池、checkpoint 选择</caption>
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  <box background="surface" radius="md" padding={2} align="center">
    **L2 · 机制与鲁棒性护栏**

    <caption>摔倒、速度、终局类型、关键对手覆盖</caption>
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  <box background="surface" radius="md" padding={2} align="center">
    **L3 · 现役晋级门**

    <caption>冻结现役、配对比较、独立确认池</caption>
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  <box border radius="md" padding={2} align="center">
    **L4 · 官方竞技验证**

    <caption>Arena / Hidden / Rating 成熟度</caption>
  </box>
</box>

每一层都提供不同性质的证据。低层 PASS 不能替代高层 PASS，高层成功也不能追溯性地消除低层治理违规。

| 赛道 | 暴露的主要问题 | 应固化的治理原则 |
|---|---|---|
| Cliff | 胜率饱和 | 增加连续型性能与稳定性指标 |
| Wobbly | 阈值漂移 | 验收合同必须事前冻结 |
| Wheel | 历史基线与现役错位 | 研究门与晋级门分离 |
| Sumo | 对手池覆盖不足 | 对手机制覆盖优先于剂量增加 |
| GPU-rush | 前置资产缺失 | 资产预检先于训练发射 |

尤其建议将**评估面板的生命周期管理**纳入下一版 SOP。一个面板如果被反复用于策略选择，即使从未参与梯度训练，也会通过人工或自动候选筛选形成适应性过拟合。

---

# 八、过度声明整改清单

以下措辞建议通过 append-only errata 处理，不修改旧 ART 锚点。

| 原声明 | 建议修订 |
|---|---|
| final6 达到模板极限 | 当前配方触及稳定性约束边界 |
| 自博弈 gate 有 Arena 预测力 | 在本轮链中显示增量筛选价值 |
| wobbly 完整预注册 PASS | 修订门通过，原门存在阈值漂移 |
| wobbly 榜一 | Provisional 榜一 |
| Wheel 改善落在 0.1s 噪声内 | 本地改善未在本次 hidden 复现 |
| Sumo 长训导致 camper 退化 | 本次单 seed 长训候选出现退化 |
| Sumo 约束在步态而非程序 | 已测试程序变体未解决问题 |
| GPU-rush 不可训练 | 当前运行环境资产阻断 |

这些整改不要求重新训练，也不要求重新生成历史实验数据。

# 九、正式收口记录

以下为建议追加至 K77 的机器可读裁决记录。字段命名为本次建议格式，不声称是仓库既有 schema。

```yaml
review_id: CAMPAIGN1216-1
review_date: 2026-12-17
review_type: POST_EXPERIMENT_GPT_SUMMARY
rounds_reviewed: 5
evidence_basis: SUBMITTED_ARTIFACT_SUMMARY
raw_artifact_recomputation: NOT_PERFORMED

rounds:
  cliff:
    verdict: CONFIRM
    incumbent: final5
    observed_rating: 2539
    final6_submission: REJECT
    template_limit: OPEN_HYPOTHESIS
    stopping_decision: APPROVED
    final2_protocol_deviation: RETAIN

  wobbly_raft:
    verdict: REVISE
    incumbent: sp4
    observed_rating: 2090
    rating_status: PROVISIONAL
    original_gate: FAIL
    revised_gate: PASS
    threshold_drift: RETAIN
    incumbent_rollback_required: false

  wheel_r37c:
    verdict: CONFIRM
    historical_baseline_gate: PASS
    incumbent_promotion_gate: NOT_PASSED
    official_hidden_improvement: NOT_ACHIEVED
    incumbent: r37

  sumo:
    verdict: FALSIFY
    fc1: REJECT
    ba120: REJECT
    incumbent: ba60
    conservative_mode: APPROVED
    camper_mechanism: OPEN_HYPOTHESIS
    training_budget: HOLD

  gpu_rush:
    verdict: CLOSE_WITH_OPEN_HYPOTHESIS
    execution_status: BLOCKED_ASSET
    effective_training_minutes: 0
    competitive_hypothesis: UNTESTED

governance:
  gpt_summary_discussion: COMPLETE
  historical_artifact_rewrite: PROHIBITED
  errata_policy: APPEND_ONLY
  new_training_authorization: NONE
  repository_record_update: PENDING
```

# 十、最终裁决

**CAMPAIGN1216-1：CLOSE_WITH_OPEN_HYPOTHESIS**

批准本次五轮实验总结讨论收口。维持现役策略，不新增训练预算，不要求任何赛道立即回退。

同意 cliff final6 停机，但不同意将其定义为已经证实的模板极限；同意 sumo 转保守模式，但不同意将其定义为赛道优化空间已经耗尽。

本轮 SOP 总结讨论义务已经履行。待仓库追加 GPT 裁决引用、阈值漂移记录及上述 errata 后，可将 `CLM:campaign:2026-12-16-rounds-gpt-debt` 标记为 CLOSED。

审查限制：本次未独立读取原始 artifact、完整 SOP 文件或历史门禁冻结时间戳，也未实际修改仓库。因此，讨论义务完成与仓库治理债务销账必须分别记录。

**本轮最值得保留的研究原则：停止一个实验，不等于证伪一个研究方向；取得一个榜一，也不等于验证了一套完整的方法论。**