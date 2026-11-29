# 二、Q1：下一根最值得投入机时的轴

我建议用三个维度评价候选路线，而不是只看潜在成绩收益：

\[
Priority=\frac{I\times P\times G}{C}
\]

其中：

- \(I\)：实验能够排除多少不确定性；
- \(P\)：获得有效突破的可能性；
- \(G\)：可能获得的性能收益；
- \(C\)：实验机时成本。

目前没有足够数据精确估计这些变量，因此以下采用相对等级，而不是制造虚假的概率精度。

## 2.1 候选路线排序

<box border radius="lg" padding={3} gap={3}>
  {#each [{n:1,t:"初始策略族 Sweep",info:"高",gain:"高",cost:"低–中",v:95,c:"#42988b"},{n:2,t:"策略可塑性恢复",info:"高",gain:"中–高",cost:"低",v:87,c:"#42988b"},{n:3,t:"奖励与运动能力课程",info:"高",gain:"高",cost:"中",v:80,c:"#42988b"},{n:4,t:"PPO内部更新效率",info:"高",gain:"中",cost:"低–中",v:70,c:"#829bb5"},{n:5,t:"合法观测空间扩展",info:"中–高",gain:"中–高",cost:"中–高",v:60,c:"#829bb5"},{n:6,t:"网络容量及深度",info:"中",gain:"未知",cost:"中",v:48,c:"#829bb5"},{n:7,t:"从零策略过夜6h续训",info:"低",gain:"低–未知",cost:"极高",v:22,c:"#b49b75"}] as a}
    <box gap={1}>
      <row align="center">
        <box background="surface-secondary" radius="md" size="26px" align="center" justify="center"><text weight="medium">{a.n}</text></box>
        **{a.t}**
      </row>
      <box height="10px" radius="sm" background="surface-tertiary">
        <box background={a.c} width={`${a.v}%`} height="10px"/>
      </box>
      <caption>信息量：{a.info} · 收益潜力：{a.gain} · 成本：{a.cost}</caption>
    </box>
  {/each}
  <caption>条形表示本轮相对研究优先级，是专家判断，不是实测成功概率。</caption>
</box>

## 2.2 第一优先：初始策略族 Sweep

这是我最支持的方向。

目前两个初始资产的区别已经足以引起重视：

| 初始策略 | 零训练成绩 | 潜在特点 |
|---|---:|---|
| hfw@1 | 5.68 s | 快速行走、跨障先验 |
| base-run-forward@2 | 4.52 s | 更强的前进运动先验 |

冠军可能并没有发明更好的 PPO，而是从更有潜力的运动模式开始训练。

但必须注意：

**起点成绩最好，不等于训练之后的上限最高。**

Steps 的历史成功恰恰说明，有提升空间的早期策略，有时比已经充分优化的库内策略更值得继承。

因此，我建议 sweep 的目标不是寻找最快初始策略，而是寻找**学习潜力最高的初始策略**。

候选应包括：

| 策略族 | 研究价值 |
|---|---|
| Fast-walk | 已建立充分基线 |
| Run-forward | 检验不同运动先验 |
| Hop / bound | 检验不同支撑与推进模式 |
| 自有从零策略的早期checkpoint | 检验尚未固化的运动模式 |
| 自有从零策略的成熟checkpoint | 检验稳定性与可塑性的权衡 |

不必遍历公开的102个 move。应按照动作模式聚类，每个有实际运动差异的族选择一个代表。

建议未来采用两级筛选：

- 零训练：验证前进方向、稳定性、步频、步幅及执行契约。
- 5分钟微调：比较初始水平、学习斜率、最终成绩及是否形成不同步态。

对于已经完成的历史 sweep，应直接复用结果，不重复消耗机时。

---

## 2.3 第二优先：你漏掉了一个重要理论——策略可塑性损失

我认为这是本轮最值得补充的研究方向。

2024年发表于 *Nature* 的《Loss of plasticity in deep continual learning》，以及 NeurIPS 2024 的《A Study of Plasticity Loss in On-Policy Deep Reinforcement Learning》，均讨论了深度网络在持续学习过程中逐渐失去适应新数据能力的问题。后者尤其值得关注，因为它直接研究 on-policy RL。<Cite refs={["turn590338search0","turn590338search5"]}/>

这与我们遇到的现象高度相关：

- 强库内策略微调容易进入平台；
- 增加采样量和训练时长不能明显改善；
- 不同初始化导致不同最终表现；
- 网络容量增加未必转化为有效学习能力。

当然，现有 DuckBench 证据尚不足以证明发生了可塑性损失。

但应该正式提出：

**H-P1：当前2.37策略的瓶颈，不仅是策略表达能力，还可能是已经学到的网络特征难以适应新的运动模式。**

### 不需要先训练的诊断

| 指标 | 目的 |
|---|---|
| 隐藏层激活有效秩 | 判断实际特征空间使用程度 |
| 低活跃神经元比例 | 判断部分网络是否失去有效响应 |
| Actor梯度范数 | 判断训练信号是否能够传播 |
| 实际参数更新幅度 | 判断优化器是否仍在有效改变策略 |
| PPO approximate KL | 判断策略更新是否被过度约束 |
| Clip fraction | 判断训练样本是否大量受到裁剪影响 |
| Critic explained variance | 判断价值函数是否提供有效学习信号 |
| Advantage分布 | 判断改进方向是否被噪声或估值误差淹没 |

这比直接做 LR restart + std 重胀更有价值。

因为 LR 和 std 是两种不同机制：

- LR 影响参数更新幅度；
- std 影响行为探索和采样分布。

同时修改两者，可以用于工程搜索，但无法判断究竟是哪一种机制发挥作用。

建议未来先做一个最小三臂实验：

| 实验臂 | 唯一干预 | 预算建议 |
|---|---|---:|
| P0 | 当前配方续训 | 5 min |
| P1 | 仅恢复学习率或优化器状态 | 5 min |
| P2 | 仅恢复探索方差 | 5 min |

如果现有历史实验能够提供合法的匹配对照，则不需要重新执行P0。

只有诊断证据支持可塑性损失时，才进一步研究部分网络重初始化、可塑性保持方法或特征更新机制。

---

## 2.4 第三优先：奖励课程，而非再增加速度奖励

高速运动领域的研究已经表明，课程学习可以帮助机器人逐步获得高速运动能力，而不是直接要求随机探索产生高速步态。例如《Rapid locomotion via reinforcement learning》使用逐步扩大的速度命令课程来发展运动能力。<Cite ref="turn590338search11"/>

但我不建议直接将这个方法套到目前2.37秒的策略上。

因为我们已经有过加速不足惩罚 H-S1 的负结果。

真正需要探索的是：

**先学习一种不同的运动能力，再将它用于完整 Sprint 任务。**

可以区分三个训练目标：

<box border radius="lg" padding={3} gap={2}>
  <svg viewBox="0 0 340 190" width="100%">
    <path d="M35 15V151H320" stroke="currentColor" strokeOpacity=".4" fill="none"/>
    <path d="M35 145C58 110 72 73 111 50S185 38 237 37S290 38 316 37" fill="none" stroke="#42988b" strokeWidth="3"/>
    <rect x="36" y="17" width="79" height="133" fill="#6493be" fillOpacity=".10"/>
    <rect x="115" y="17" width="130" height="133" fill="#42988b" fillOpacity=".08"/>
    <rect x="245" y="17" width="75" height="133" fill="#b49b75" fillOpacity=".10"/>
    <text x="75" y="31" textAnchor="middle" fontSize="12" fontWeight="600" fill="currentColor">起步</text>
    <text x="180" y="31" textAnchor="middle" fontSize="12" fontWeight="600" fill="currentColor">高速运动</text>
    <text x="281" y="31" textAnchor="middle" fontSize="12" fontWeight="600" fill="currentColor">完赛</text>
    <text x="75" y="170" fontSize="10" textAnchor="middle" fill="currentColor">加速能力</text>
    <text x="180" y="170" fontSize="10" textAnchor="middle" fill="currentColor">速度保持</text>
    <text x="281" y="170" fontSize="10" textAnchor="middle" fill="currentColor">稳定性</text>
  </svg>
  <caption>运动能力课程示意，不是实测速度曲线。训练课程分阶段，不代表部署程序必须使用三个节点。</caption>
</box>

我特别强调最后一句。

**训练目标的阶段化与推理程序的节点化，是两个独立设计维度。**

我们完全可以训练单一策略：

1. 首先形成高效推进步态；
2. 然后发展起步加速能力；
3. 最后优化全程计分及稳定性。

部署仍然保持一个节点。

这可能比现在强行复制冠军三节点结构更有希望。

---

## 2.5 第四优先：PPO 内部更新效率

这是我认为你漏掉的第二个关键技术轴。

你已经发现，从零训练的进展更接近 PPO 更新次数，而不是原始采样量。

那么应该继续区分：

- Rollout 数量；
- PPO outer iterations；
- 每轮 PPO epochs；
- Minibatch 数量；
- Actor 实际梯度更新次数；
- Critic 实际梯度更新次数。

当前的「PPO更新数」需要先明确究竟对应哪一种计数。

如果1.1k、3.3k、7.5k、11.7k指的是 outer iterations，那么每轮内部的有效梯度更新还可能存在新的优化空间。

研究方向应该是：

| 参数轴 | 研究问题 |
|---|---|
| PPO epochs | 每批采样是否得到充分利用 |
| Minibatch | 梯度估计是否具有更好的信噪比 |
| Target KL | 策略更新是否被过早限制 |
| Clip range | 有效优势样本是否被大量裁剪 |
| Actor/Critic更新比例 | 价值估计是否落后于策略 |
| Advantage normalization | 优势信号是否存在尺度问题 |

PPO 的采样阶段和内部梯度优化阶段具有不同作用，增加采样和增加内部更新不能简单等价。<Cite refs={["turn590338search6","turn590338academia40"]}/>

**如果冠军27分钟的训练确实来自相近初始资产，那么 PPO 的有效优化效率，是比单纯扩大环境数量更值得研究的解释。**

但冠军上游训练成本和真实起点不可见，因此这一点仍然是假设。

---

# 三、我不批准6小时过夜续训的理由

你给出的从零学习曲线已经足以进行简单的边际收益分析。

<card gap={3}>
  <title>从零训练成绩曲线</title>
  <Chart content={{"chartType":"line","xKey":"updates","xAxisScale":"linear","xAxisLabel":"PPO iterations","series":[{"dataKey":"time","label":"Sprint成绩","axisLabel":"秒","valueSuffix":" s"}],"data":[{"updates":1100,"time":4.18},{"updates":3300,"time":2.92},{"updates":7500,"time":2.55},{"updates":11700,"time":2.50}]}}/>
  <table>
    <table-row>
      <table-cell>更新区间</table-cell>
      <table-cell align="end">每千次更新改善</table-cell>
    </table-row>
    {#each [{r:"1.1k → 3.3k",v:1.26/2.2},{r:"3.3k → 7.5k",v:.37/4.2},{r:"7.5k → 11.7k",v:.05/4.2}] as a}
      <table-row>
        <table-cell>{a.r}</table-cell>
        <table-cell align="end">{a.v.toFixed(4)} s</table-cell>
      </table-row>
    {/each}
  </table>
</card>

根据这四个汇报数据点计算，最近区间相对于最早区间的单位更新收益已经衰减约48倍，与你报告的45倍方向一致。

假设：

- 165分钟完成11.7k iterations；
- 后续吞吐量保持不变；
- 再训练6小时；
- 最近区间的改善斜率保持不变。

那么预计可增加约25.5k iterations，按当前局部斜率线性计算，成绩可能达到约2.20秒。

但是，这种估算非常乐观，因为它假定已经明显衰减的收益不再继续衰减。

{@body const [hours,setHours]=DIL.useState(6)}
{@body const [factor,setFactor]=DIL.useState(0.25)}
{@body const extra=11700/165*60*hours}
{@body const improvement=extra*(0.05/4200)*factor}
<card gap={3}>
  <title>长时间续训收益情景分析</title>
  <caption>不是预测模型，仅用于检验预算对边际收益假设的敏感性。</caption>
  <row align="center">
    <label>追加训练时长</label>
    <spacer/>
    **{hours}小时**
  </row>
  <slider min={1} max={8} step={1} value={hours} onChange={setHours}/>
  <row align="center">
    <label>维持最近区间的收益效率</label>
    <spacer/>
    **{Math.round(factor*100)}%**
  </row>
  <slider min={0} max={1} step={0.05} value={factor} onChange={setFactor}/>
  <divider/>
  <grid columns={2} gap={2}>
    <grid-item>
      <caption>新增PPO iterations</caption>
      <title size="xl">{(extra/1000).toFixed(1)}k</title>
    </grid-item>
    <grid-item>
      <caption>情景终点成绩</caption>
      <title size="2xl">{(2.50-improvement).toFixed(3)} s</title>
    </grid-item>
  </grid>
  <caption>冠军基准2.17 s；当前warm-start资产2.37 s。</caption>
</card>

从科研角度，我认为165分钟的曲线已经完成了它最重要的任务：证明单纯增加训练时间虽然有效，但边际收益显著递减。

再增加360分钟，只是继续观察这条曲线，信息价值可能很低。

如果确实要研究长期训练，应该先完成可塑性和更新效率审计，再设计具有明确机制干预的长训实验。

**不建议在没有新假设的情况下继续烧机时。**

---

# 四、Q2：三节点结构是否应该彻底放弃？

我的裁决：

**暂时冻结三节点结构的训练实验，但不将多节点结构登记为普遍无效。**

你已经建立了非常强的局部负证据。

| 结构方案 | 成绩 | 相对于2.38单节点 |
|---|---:|---:|
| 单节点原策略 | 2.38 | 基线 |
| 同权重三节点，head 0.72 | 2.42 | +0.04 s |
| 同权重三节点，head 0.6 | 2.41 | +0.03 s |
| 独立训练三个节点 | 2.42 | +0.04 s |
| 结构内单策略适应 | 2.42 | +0.04 s |

三种适应方式都没有收回结构成本，足以停止当前路线。

但是，我不同意直接确认冠军拥有一个2.2x的单节点 base。

我们并不知道冠军三节点分别单独运行时的成绩。存在至少三种可能解释：

<box border radius="lg" padding={3} gap={3}>
  <box gap={1}>
    **假设 A：更强基础策略**

    冠军初始 move 已经具备明显优于我们的运动能力，三节点进一步优化。

    <caption>支持点：三个节点采用独立训练；初始权重身份不可见。</caption>
  </box>
  <divider/>
  <box gap={1}>
    **假设 B：阶段化训练产生不同能力**

    Launch、Drive、Finish 单独训练产生互补行为，组合后超过任一单策略。

    <caption>即使任何单节点都达不到2.2x，组合仍可能达到2.17。</caption>
  </box>
  <divider/>
  <box gap={1}>
    **假设 C：训练栈或执行接口不同**

    对方的节点切换语义、状态分布、训练条件或优化过程与我们的实现不同。

    <caption>目前缺乏足够证据排除。</caption>
  </box>
</box>

因此，你的「先到2.2x再谈结构」作为**工程资源分配策略**，我非常赞同。

但作为科学结论，还不能成立。

## 4.1 未来重新开启结构研究的条件

我建议满足以下任一条件才允许重启：

| 重启条件 | 判据 |
|---|---|
| 更强单策略 | 本地Best-half≤2.25 s |
| 阶段专门化能力 | 某一阶段净时间收益≥0.06 s |
| 结构成本消除 | 同权重切换成本≤0.005 s |
| 新外部证据 | 获得合法公开的新训练谱系或节点机制证据 |

为什么阶段收益设为0.06秒？

因为当前结构成本约0.03–0.04秒。必须有足够收益覆盖结构成本，同时保留改善余量。

### 一个尚未解释的关键异常

如果相同权重、相同观测与动作契约、相同命令、相同控制频率的策略被绑定到多个节点，理论上不应该仅因节点数量增加而产生明显行为变化。

你报告的0.03秒残余结构成本，本身值得研究。

未来可以通过零训练审计检查：

- 节点切换时是否存在控制周期变化；
- Host内部滤波状态是否连续；
- 历史观测及动作状态是否保持；
- 切换条件是否发生额外时间量化；
- 是否存在姿态命令或其他执行语义差异。

不需要再次训练三个策略来研究这些问题。

**先解释为什么结构有成本，再研究如何让结构创造收益。**

---

# 五、Q3：是否花30分钟研究 exploit？

我的建议是：**可以批准30分钟的只读安全研究，但不批准漏洞复现、可利用性开发或策略训练。**

我认可它的知识价值，但不认为它是当前 Sprint 冲冠的技术轴。

应当将其放入独立的研究支线：

`Simulator Integrity & Evaluation Validity`

而不是 Sprint Optimization。

## 5.1 应研究的内容

| 时间建议 | 研究内容 | 交付 |
|---|---|---|
| 10 min | 官方标记、公开规则及维护者说明 | 事件事实与来源 |
| 10 min | 观测契约、物理状态与计分之间的信任边界 | 威胁模型 |
| 10 min | 如何检测异常策略成绩及加强评价完整性 | 防御性审计清单 |

只需要理解这类问题的基本类别：

- 评价指标与真实物理任务之间的偏离；
- 观测、控制和评价接口之间的信任边界；
- 非预期物理行为；
- 对合法任务目标没有贡献的代理指标优化；
- 如何发现和防止评价失真。

本轮没有独立读取该 exploit 的官方说明，因此我不会推断 `trunk_speed` 具体通过什么机制产生2.22秒。

## 5.2 在知识库中如何登记

```yaml
id: HYP:sim-integrity:01
domain: SIMULATION_INTEGRITY
objective: 理解评价系统的信任边界
scope:
  mode: READ_ONLY_RESEARCH
  official_evaluator_modified: false
  competition_submission: prohibited
  exploit_implementation: prohibited
evidence:
  official_flag: REPORTED
  mechanism: UNVERIFIED
outputs:
  - integrity_review
  - threat_model
  - detection_checklist
```

这一方向与企业知识库哲学也有关：一个研究组织不仅需要学习如何取得优秀成绩，也需要学习如何判断成绩是否真实有效。

但预算必须隔离，不占用机器人训练额度。

---

# 六、如果由我重新设计下一轮研究

我不会一次启动七条路线。

我会采用三个阶段，并且在每个阶段设置选择门禁。

| 阶段 | 研究任务 | 建议预算 |
|---|---|---:|
| P0 | 现有起点sweep结果、训练栈及可塑性诊断 | 10分钟诊断计算 |
| P1 | 不同策略族的短训筛选 | 最多3×5分钟 |
| P2 | 最优新路线与当前配方进行配对验证 | 2×10分钟 |
| 合计 | 限额研究 | 35分钟训练＋10分钟诊断 |

以上是下一轮的候选预算方案，不是本轮执行授权，必须计入实际剩余预算或由L0明确重新审批。

## 成绩门禁

| 阶段目标 | 判据 |
|---|---|
| 超越当前路线 | ≤2.34 s |
| 进入实质竞争区 | ≤2.30 s |
| 打开结构研究条件 | ≤2.25 s |
| 冠军竞争区 | ≤2.20 s |
| 超越当前冠军 | 严格低于2.17 s |

开发评价可以继续使用8–39进行快速筛选，但不能将反复用于搜索的8–39当作独立验证。正式候选需要使用冻结的新评价种子、完整完赛统计和原有提交门禁。

此外，当前 run 间 SD≈0.002 秒虽然很小，也必须区分固定策略评价重复性与独立训练重复性。不能据此直接认为任何0.01秒改善都已经具有跨训练种子的统计支持。

---

# 七、知识库本轮应该新增什么？

这轮真正值得入库的不只是更多负结果，而是研究空间发生了变化。

| 知识ID建议 | 声明 | 当前状态 |
|---|---|---|
| CLM:R4:01 | 8k→16k batch具有有限收益 | 条件支持 |
| CLM:R4:02 | 16k→32k未产生进一步收益 | 限定负结果 |
| CLM:R4:03 | 已测warm-start配方形成局部平台 | 强工程证据 |
| CLM:R4:04 | 从零学习进展与PPO更新数具有较强关联 | 实测观察 |
| CLM:R4:05 | 从零训练边际收益显著递减 | 实测观察 |
| CLM:R4:06 | 已测三节点结构存在0.03–0.04秒成本 | 条件支持 |
| CLM:R4:07 | 已测act_rand微调产生负收益 | 限定负结果 |
| HYP:R4:P1 | 不同运动策略族具有不同优化上限 | 待验证 |
| HYP:R4:P2 | 策略可塑性损失造成warm平台 | 待验证 |
| HYP:R4:P3 | PPO内部有效更新效率存在瓶颈 | 待验证 |
| OBS:R4:01 | 冠军move权重及lineage不可观测 | 外部证据缺口 |

最重要的是不要把前三个待验证假设升级为已证实知识。

---

# 八、最终裁决

| 问题 | 裁决 |
|---|---|
| Q1 下一研究轴 | **初始策略族优先，其次可塑性、课程、PPO内部更新效率** |
| LR＋std组合 | 不直接组合，先隔离机制 |
| 网络扩宽及加深 | 降低优先级，先诊断有效容量 |
| Obs增列 | 有合法观测缺失证据后再研究 |
| 从零6小时续训 | 不推荐 |
| Q2 三节点结构 | 冻结当前路线，达到重启条件后重新研究 |
| 冠军是否拥有2.2x base | 合理假设，尚无证据 |
| Q3 exploit | 批准独立只读安全研究设计，不批准复现或利用 |
| 本轮新增训练授权 | **0分钟** |

本轮裁决以你提供的实验汇报为事实基础，并补充查阅了策略可塑性、运动课程及PPO更新机制相关研究。没有独立复算本轮原始实验数据、检查最新仓库训练日志或核验冠军权重谱系。路线优先级、预算和重启阈值均为研究设计建议。

最后，我认为第4轮最大的认识突破是：

**我们已经逐渐证明，训练效率、训练时间、初始策略能力与最终策略能力不是同一个东西。**

过去我们主要研究如何让训练更快。现在应该开始研究如何让训练进入一个原本无法到达的运动能力空间。

如果2.37秒已经接近当前步态族的局部极限，那么真正的突破可能不来自更充分地优化现有步态，而来自发现一种新的步态。