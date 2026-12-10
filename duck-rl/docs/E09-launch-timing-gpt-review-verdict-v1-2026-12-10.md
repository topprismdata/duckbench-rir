<!-- message 1/2 -->

# E09 Sprint 起步时序干预 · 五轮递进独立评审

**评审对象：** E09 Launch Dynamics & Stable Operating Point — 零训练诊断设计  
**评审性质：** 新实验发射门，不重开 E09 战役方向裁决，不修改 E06/E07/K53 已冻结合同。  
**评审边界：** 仅依据本次提交的完整设计与实测数据进行逻辑、数学、统计及工程审查，不假定已经验证仓库源码。

## 一、总体裁决预览

<card gap={3}>
  <row align="center">
    <col flex={1} gap={1}>
      <caption>设计成熟度</caption>
      <title size="3xl" color="warning" tabularNums={true}>89/100</title>
    </col>
    <col flex={1} gap={1}>
      <caption>当前版本裁决</caption>
      <title size="2xl" color="warning">REVISE</title>
      <text color="secondary" size="sm">整改后可进入零训练实验</text>
    </col>
  </row>
  <divider/>
  {#each [{n:"证据链与假设可证伪性",v:91},{n:"干预方法学",v:82},{n:"统计门禁",v:93},{n:"对抗性与防作弊设计",v:91},{n:"工程执行就绪度",v:88}] as item}
    <box gap={1}>
      <row>
        <text size="sm">{item.n}</text>
        <spacer/>
        <text size="sm" weight="medium" tabularNums={true}>{item.v}/100</text>
      </row>
      <box height={6} radius="full" background="surface-tertiary">
        <box height={6} radius="full" background={item.v>=90?"#26966b":"#d6a044"} width={`${item.v}%`}/>
      </box>
    </box>
  {/each}
</card>

本次设计相较于继续扫描 KL、扭矩和奖励权重，有一个重要的研究范式进步：**从寻找更好的训练超参数，转向主动寻找能够改变起步动力学的因果干预。**

我认可这个方向，也认可零训练、有限搜索空间、同种子配对、一次冻结复核的整体架构。

但是，发现了一个必须在开工前修复的 P0 级逻辑错误：

> Task 3 中的延迟动作生效条件写反了。按照当前文字定义，10 ticks 和 20 ticks 的干预窗口实际上不会产生预期区别，而且会访问负时间索引。

如果直接按照设计实现，整个实验可能在测试通过、数据完整的情况下，仍然回答了错误的科学问题。

以下五轮评审逐层收敛，最终给出明确发射条件。

---

## R1｜证据链与假设可证伪性

<row align="center">
  <badge color="warning">REVISE</badge>
  <text color="secondary" size="sm">91/100 · 方向成立，部分因果表述需要收敛</text>
</row>

### 1.1 首米不变性是否足以证明结构性杠杆？

**支持结构性研究优先，但不足以证明首米只能通过结构性改变得到改善。**

<card gap={3}>
  <title size="md">固定训练剂量下的首米耗时</title>
  <caption>同池 M0 评估 · 越低越好</caption>
  {#each [{n:"sn3 基线",v:820,d:0},{n:"A1 · KL 0.01",v:824.375,d:4.375},{n:"B1 · KL 0.03",v:831.875,d:11.875}] as item}
    <box gap={1}>
      <row>
        <text weight="medium" size="sm">{item.n}</text>
        <spacer/>
        <text tabularNums={true} weight="medium">{item.v.toFixed(2)} ms</text>
      </row>
      <box height={22} background="surface-tertiary" radius="sm">
        <box height={22} width={`${item.v/900*100}%`} background={item.d===0?"#64748b":"#d6a044"} radius="sm"/>
      </box>
      <caption>{item.d===0?"当前基线":`相对基线慢 ${item.d.toFixed(2)} ms`}</caption>
    </box>
  {/each}
  <divider/>
  <caption>假设后程保持不变时的算术目标</caption>
  <row>
    <title size="2xl" color="success" tabularNums={true}>658.1 ms</title>
    <spacer/>
    <col align="end" gap={0}>
      **−161.9 ms**
      <caption>首米需要缩短约 19.7%</caption>
    </col>
  </row>
  <box height={22} radius="sm" background="surface-tertiary">
    <box height={22} width="73.12%" background="#26966b" radius="sm"/>
  </box>
  <caption>数据来源：本次送审同池 M0 重算；658.1 ms 为 all32 均值口径推导，不是榜单成绩预测。</caption>
</card>

现有实验证明了以下几点：

| 假设 | 裁决 |
|---|---|
| 本轮提高 KL 可以改善首米 | REJECTED_IN_TEST |
| 本轮固定训练剂量可以自然突破首米瓶颈 | NOT_SUPPORTED |
| 所有训练随机种子均无法改善首米 | 未证明 |
| 起步存在值得探索的结构性动力学杠杆 | SUPPORTED_AS_HYPOTHESIS |
| 现有步态已经达到首米物理极限 | 未证明 |

只有一组独立训练种子配对，32 个评估 seed 不能替代 32 次独立训练。

因此，建议冻结下列研究结论：

> 在已测试的 KL、训练剂量与初始化条件下，未观察到有效的首米改善。现有证据支持提高起步动力学结构性干预的研究优先级，而不是继续进行同类超参数扫描。

这是研究资源分配的裁决，不是对所有可能训练路径的数学证明。

### 1.2 P2 扭矩与摩擦锥证据

我同意停止当前硬件扭矩旋钮实验，但需要进一步区分三个概念。

<card gap={2}>
  <svg viewBox="0 0 340 240" width="100%">
    <defs>
      <marker id="e09r1arrow" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7Z" fill="#64748b"/></marker>
    </defs>
    {#each [{y:8,a:"增大电流限制",b:"scale 1 → 2 → 3",c:"#64748b"},{y:86,a:"PWM 峰值封顶",b:"额外驱动力受限",c:"#d97706"},{y:164,a:"滑移增加，首米不改善",b:"已测试旋钮缺乏收益",c:"#26966b"}] as r}
      <rect x="43" y={r.y} width="254" height="58" rx="7" fill={r.c} fillOpacity="0.09" stroke={r.c} strokeOpacity="0.7"/>
      <text x="170" y={r.y+23} textAnchor="middle" fontSize="13" fontWeight="600" fill="currentColor">{r.a}</text>
      <text x="170" y={r.y+43} textAnchor="middle" fontSize="11" fill="currentColor" opacity=".65">{r.b}</text>
    {/each}
    <path d="M170 67 V83 M170 145 V161" stroke="#64748b" strokeWidth="1.5" markerEnd="url(#e09r1arrow)"/>
  </svg>
  <caption>上述链条支持关闭已测试的扭矩旋钮，不代表所有接触力利用效率均已达到极限。</caption>
</card>

| P2 证据 | 可以推出 | 不可以推出 |
|---|---|---|
| dmetric 单调增加 | 计分进度没有明显回退 | 不存在负向接触冲量 |
| 电流限放宽无收益 | 当前策略对该旋钮不敏感 | 所有关节、所有时刻均不受执行器限制 |
| PWM 达到上限 | 测试条件下峰值输出受限 | 平均有效推进冲量已最大化 |
| 摩擦锥比达到 1 | 接触力达到摩擦边界 | 必然发生切向滑动 |
| 滑移比例 11.4%→13.3% | 额外扭矩伴随更多滑移 | 全部额外机械功均被滑移消耗 |

特别值得警惕的是：

**propulsion-limited 不等于 torque-limited，也不等于 traction-limited。**

即使硬件峰值扭矩已经封顶，仍然可能通过以下机制改善首米：支撑相位重分配、减少负向冲量、改善落脚位置、改变身体姿态与接触力方向、提高相同扭矩下的有效推进效率。

这正是 E09 新方向值得探索的原因。

### 1.3 A1 的历史配对是否可靠？

31 对共同完赛配对非常有价值，因为它把首米与后程贡献分离了。

<card gap={2}>
  <title size="md">A1 相对 sn3 的时间收益分解</title>
  <caption>31 对共同完赛 · Δ = A1 − sn3</caption>
  <svg viewBox="0 0 340 151" width="100%">
    <line x1="182" y1="16" x2="182" y2="122" stroke="currentColor" opacity=".3" strokeDasharray="3 3"/>
    <text x="8" y="38" fontSize="12" fill="currentColor">首米</text>
    <rect x="182" y="22" width="91" height="24" rx="3" fill="#dc8550"/>
    <text x="280" y="38" fontSize="12" fill="#dc8550" fontWeight="600">+3.87</text>
    <text x="8" y="76" fontSize="12" fill="currentColor">后程</text>
    <rect x="91" y="60" width="91" height="24" rx="3" fill="#26966b"/>
    <text x="85" y="76" textAnchor="end" fontSize="12" fill="#26966b" fontWeight="600">−3.87</text>
    <text x="8" y="114" fontSize="12" fill="currentColor">总时</text>
    <circle cx="182" cy="109" r="4.5" fill="#64748b"/>
    <text x="194" y="114" fontSize="12" fill="currentColor">0.00</text>
    <text x="91" y="143" fontSize="10" fill="currentColor" opacity=".6" textAnchor="middle">更快 (ms)</text>
    <text x="273" y="143" fontSize="10" fill="currentColor" opacity=".6" textAnchor="middle">更慢 (ms)</text>
  </svg>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>sn3 前终点跌倒</caption>
      <title size="xl" color="success">0/32</title>
    </grid-item>
    <grid-item>
      <caption>A1 前终点跌倒</caption>
      <title size="xl" color="danger">1/32</title>
    </grid-item>
  </grid>
</card>

结论是：A1 在共同完赛样本中没有观察到平均起步优势，其后程收益恰好被首米退化抵消。此外还发生了一次跌倒。

但是，31 对共同完赛是条件化子集，存在幸存者选择问题。既然 seed30 在越过首米后才跌倒，首米分析实际上可以使用完整的 32 对；后程和干净完赛分析才使用 31 对。

建议明确保留三个口径：首米 all32、共同完赛 n=31、完赛稳定性 all32。

均差为零也不代表统计等效；若要声称等效，必须另有预定义的等效区间和相应检验。本轮不需要增加这项研究任务。

### R1 修改要求

| 编号 | 优先级 | 修改 |
|---|---|---|
| R1-01 | P1 | 结构性杠杆表述由已证明事实改为优先研究假设 |
| R1-02 | P1 | 硬件 lever 已死限定为已测试的电流/扭矩放宽路径 |
| R1-03 | P1 | 区分推进不足、扭矩饱和与牵引效率 |
| R1-04 | P1 | 明确 all32 与共同完赛 n=31 的分析用途 |

**R1 裁决：REVISE。保留 E09 战役方向，不重跑 P2。**

---

## R2｜干预方法学

<row align="center">
  <badge color="warning">REVISE</badge>
  <text color="secondary" size="sm">82/100 · 存在 P0 级实现定义错误</text>
</row>

这是五轮中最关键的一轮。

### 2.1 单腿动作延迟是否是有效的因果干预？

是，但必须准确描述它识别的因果效应。

它可以回答：

**在固定 sn3 策略、原始 spawn 和比赛物理条件下，短时间改变单腿动作时序，是否能够使机器人更早完成首米，并在恢复原策略之后维持全程收益？**

它不能单独回答：

- 首米瓶颈一定是首次支撑时间。
- 某一条腿的物理支撑相位一定需要延迟。
- 动作延迟有效就意味着 PPO 能够自然学会同一机制。
- 动作延迟无效就意味着所有时序干预均无效。

动作延迟是干预变量，足底触地、支撑时长、净冲量和身体姿态则是可能的中介变量。不能把两者直接等同。

<card gap={2}>
  <title size="md">本轮因果干预模型</title>
  <svg viewBox="0 0 340 300" width="100%">
    <defs>
      <marker id="e09r2arrow" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7Z" fill="#64748b"/></marker>
    </defs>
    <rect x="9" y="8" width="152" height="42" rx="6" fill="#64748b" fillOpacity=".1" stroke="#64748b"/>
    <text x="85" y="25" textAnchor="middle" fontSize="12" fontWeight="600" fill="currentColor">固定原始策略 sn3</text>
    <text x="85" y="40" textAnchor="middle" fontSize="10" fill="currentColor" opacity=".7">当前观测 → 原始动作</text>
    <rect x="179" y="8" width="152" height="42" rx="6" fill="#d97706" fillOpacity=".1" stroke="#d97706"/>
    <text x="255" y="25" textAnchor="middle" fontSize="12" fontWeight="600" fill="currentColor">唯一外部干预</text>
    <text x="255" y="40" textAnchor="middle" fontSize="10" fill="currentColor" opacity=".7">单腿动作延迟</text>
    <path d="M85 50 V64 H170 V77 M255 50 V64 H170" fill="none" stroke="#64748b" markerEnd="url(#e09r2arrow)"/>
    <rect x="60" y="79" width="220" height="40" rx="6" fill="#d97706" fillOpacity=".08" stroke="#d97706"/>
    <text x="170" y="96" textAnchor="middle" fontSize="12" fontWeight="600" fill="currentColor">实际执行的关节动作变化</text>
    <text x="170" y="111" textAnchor="middle" fontSize="10" fill="currentColor" opacity=".65">必须可观测、可验证</text>
    <path d="M170 119 V141" stroke="#64748b" markerEnd="url(#e09r2arrow)"/>
    {#each [{x:5,w:106,t:"触地及支撑相位"},{x:117,w:106,t:"正负向接触冲量"},{x:229,w:106,t:"身体姿态与速度"}] as r}
      <rect x={r.x} y="143" width={r.w} height="37" rx="5" fill="#64748b" fillOpacity=".07" stroke="#64748b" strokeOpacity=".65"/>
      <text x={r.x+r.w/2} y="165" fontSize="10" textAnchor="middle" fill="currentColor">{r.t}</text>
      <path d={`M${r.x+r.w/2} 180 V191 H170`} fill="none" stroke="#64748b" opacity=".7"/>
    {/each}
    <path d="M170 191 V208" stroke="#64748b" markerEnd="url(#e09r2arrow)"/>
    <rect x="60" y="210" width="220" height="37" rx="6" fill="#26966b" fillOpacity=".08" stroke="#26966b"/>
    <text x="170" y="233" fontSize="12" fontWeight="600" textAnchor="middle" fill="currentColor">首米时间与释放后的状态</text>
    <path d="M170 247 V263" stroke="#64748b" markerEnd="url(#e09r2arrow)"/>
    <rect x="25" y="265" width="290" height="28" rx="6" fill="#26966b" fillOpacity=".12" stroke="#26966b"/>
    <text x="170" y="283" fontSize="11" fontWeight="600" textAnchor="middle" fill="currentColor">后程耗时 · 总时间 · 完赛稳定性</text>
  </svg>
  <caption>外部动作干预的总效应可通过配对实验识别；具体中介机制仍需遥测支持。</caption>
</card>

### 2.2 P0 缺陷：延迟窗口条件错误

原设计写道：

```python
if tick >= delay_ticks or tick >= active_ticks:
    return original_action
```

这意味着当 `delay_ticks=1, active_ticks=20` 时，只有 tick 0 会尝试被修改，而且引用的是 tick −1 的动作。

当 `delay_ticks=2` 时，也只有 tick 0、1 会尝试修改。

实际后果：

| 配置 | 预期生效窗口 | 原定义允许的修改窗口 |
|---|---:|---:|
| delay=1, active=10 | 200 ms | 20 ms |
| delay=1, active=20 | 400 ms | 20 ms |
| delay=2, active=10 | 200 ms | 40 ms |
| delay=2, active=20 | 400 ms | 40 ms |

即 active_ticks 因子的设计意义基本消失，8 个调度退化成最多 4 类，而且这些类别还存在非法历史索引。

**这是发射阻断项，不能仅靠说明文档备注解决。**

### 2.3 建议冻结的正确干预定义

推荐采用 episode 初始原策略动作填充历史缺口的约定。

设原策略在当前实际观测下生成：

\[
u_t=\pi(o_t)
\]

选中腿的执行动作定义为：

\[
\tilde u_t^{L}=
\begin{cases}
u_{\max(0,t-d)}^{L},&0\leq t<A\\
u_t^{L},&t\geq A
\end{cases}
\]

其他腿和头部保持当前策略输出。

下面是最小语义参考实现，不代表已适配仓库的正式代码。

```python
def apply_delay(tick, raw_action, leg, delay, active, history):
    # 存放当前 episode 的原始策略输出
    history.append(raw_action.copy())

    applied = raw_action.copy()

    if delay == 0 or tick >= active:
        return applied

    indices = LEG_INDICES[leg]
    source_tick = max(0, tick - delay)

    applied[indices] = history[source_tick][indices]
    return applied
```

{@body const [delay,setDelay]=DIL.useState("2")}
{@body const [active,setActive]=DIL.useState("10")}
{@body const [cursor,setCursor]=DIL.useState(7)}
<card gap={3}>
  <title size="md">交互检查：正确的动作延迟语义</title>
  <grid columns={2}>
    <grid-item>
      <label>延迟量</label>
      <segmented-control value={delay} onChange={setDelay} options={[{"label":"20 ms","value":"1"},{"label":"40 ms","value":"2"}]}/>
    </grid-item>
    <grid-item>
      <label>干预窗口</label>
      <segmented-control value={active} onChange={setActive} options={[{"label":"200 ms","value":"10"},{"label":"400 ms","value":"20"}]}/>
    </grid-item>
  </grid>
  <svg viewBox="0 0 340 165" width="100%">
    <rect x="14" y="24" width={Number(active)*14.6} height="112" rx="4" fill="#d97706" fillOpacity=".09"/>
    <text x="14" y="14" fontSize="10" fill="currentColor" opacity=".8">策略原始输出（源 tick）</text>
    {#each Array.from({length:21},(_,i)=>i) as t}
      <rect x={14+t*14.6} y="29" width="12.2" height="19" rx="2" fill="#64748b" fillOpacity=".23"/>
      <text x={20.1+t*14.6} y="42" fontSize="8" textAnchor="middle" fill="currentColor">{t}</text>
    {/each}
    <text x="14" y="72" fontSize="10" fill="currentColor" opacity=".8">选中腿实际执行（引用的源 tick）</text>
    {#each Array.from({length:21},(_,i)=>i) as t}
      <rect x={14+t*14.6} y="80" width="12.2" height="22" rx="2" fill={t<Number(active)&&t>0?"#d97706":"#64748b"} fillOpacity={t===cursor?1:.22}/>
      <text x={20.1+t*14.6} y="94" fontSize="8" textAnchor="middle" fill={t===cursor?"white":"currentColor"}>{t<Number(active)?Math.max(0,t-Number(delay)):t}</text>
    {/each}
    <line x1={14+Number(active)*14.6-1} x2={14+Number(active)*14.6-1} y1="19" y2="140" stroke="#26966b" strokeDasharray="4 3"/>
    <circle cx={20.1+cursor*14.6} cy="115" r="3" fill="#64748b"/>
    <text x="14" y="155" fontSize="10" fill="currentColor" opacity=".7">0 ms</text>
    <text x="160" y="155" fontSize="10" fill="currentColor" opacity=".7" textAnchor="middle">200 ms</text>
    <text x="320" y="155" fontSize="10" fill="currentColor" opacity=".7" textAnchor="end">400 ms</text>
  </svg>
  <row>
    <label>当前 tick</label>
    <spacer/>
    <text weight="medium" tabularNums={true}>{cursor}（{cursor*20} ms）</text>
  </row>
  <slider min={0} max={20} step={1} value={cursor} onChange={setCursor}/>
  <grid columns={2}>
    <grid-item>
      <caption>选中腿引用的动作</caption>
      <title size="lg">u[{cursor<Number(active)?Math.max(0,cursor-Number(delay)):cursor}]</title>
    </grid-item>
    <grid-item>
      <caption>其余关节引用的动作</caption>
      <title size="lg">u[{cursor}]</title>
    </grid-item>
  </grid>
  <caption>{cursor>=Number(active)?"已释放：所有关节恢复当前观测下的策略输出。":cursor===0?"初始历史填充：tick 0 本身不改变原动作。":"干预生效窗口：只替换选中腿的动作，不冻结其他关节。"}图中数字为源动作 tick，而非动作幅值。</caption>
</card>

使用这种定义有几个重要性质：不会产生负索引，不会从其他 episode 读取历史，不会递归延迟已经被覆盖的动作，并且在 tick=A 时明确释放。

注意，初始历史采用 `u[0]` 填充，是本次建议新增的设计决定，必须写进合同；不能在实验结果出来后换成零动作或站立目标。

### 2.4 当前观测仍在变化，算不算混杂？

**不算传统意义上的外部混杂，但它使本实验成为闭环干预总效应实验，而不是纯开环相位实验。**

候选轨迹上的原策略输出 \(u_t\)，来自候选自身的当前观测，而不是基线 episode 的原动作录像。

动作延迟之后，身体姿态和观测发生变化，另一条腿也会由原策略做出不同响应。这属于干预造成的下游反馈。

因此：

| 问题 | 要求 |
|---|---|
| 对侧腿是否必须与基线数值完全一致？ | 不需要 |
| 对侧腿是否必须与候选当前原策略输出一致？ | 必须 |
| 当前 observation/history 是否允许更新？ | 必须正常更新 |
| 是否允许从基线 episode 导入动作？ | 禁止 |
| 是否允许修改网络内部状态或其他控制器参数？ | 禁止 |

此外，窗口释放时可能出现较大的关节目标跳变。这既可能改善推进，也可能制造迟发跌倒。

必须记录释放前后至少两个控制 tick 的动作差、接触状态和关节目标跳变量。它不需要成为新的独立扫描维度，但应成为机制解释的一部分。

### 2.5 「第一有效支撑步」的测量定义需要纠正

累积正向冲量达到质量乘以 0.30 m/s，是一个合理的推进里程碑。

但数学上：

\[
J_x^+(t)=
\int_0^t\sum_i\max(F_{x,i}(\tau),0)\,d\tau
\]

\[
J_x^+(t)/m=0.30\ {\rm m/s}
\]

并不意味着机器人此时真的获得了 0.30 m/s 的净速度增量，更不能单独确定这是第一步还是第二步。

因为可能同时存在较大的负向接触冲量。

<card gap={2}>
  <title size="md">为什么正向冲量不等于净推进</title>
  <caption>示意算例，不是 DuckBench 实测值 · 冲量除以质量</caption>
  <svg viewBox="0 0 340 150" width="100%">
    <line x1="166" y1="10" x2="166" y2="130" stroke="currentColor" strokeDasharray="3 3" opacity=".35"/>
    <text x="5" y="31" fontSize="11" fill="currentColor">累积正向</text>
    <rect x="166" y="15" width="115" height="24" rx="3" fill="#26966b"/>
    <text x="286" y="31" fontSize="11" fontWeight="600" fill="#26966b">+0.30</text>
    <text x="5" y="72" fontSize="11" fill="currentColor">累积负向</text>
    <rect x="89.3" y="56" width="76.7" height="24" rx="3" fill="#dc8550"/>
    <text x="126" y="72" fontSize="10" textAnchor="middle" fill="white">−0.20</text>
    <text x="5" y="113" fontSize="11" fill="currentColor">净推进</text>
    <rect x="166" y="97" width="38.3" height="24" rx="3" fill="#64748b"/>
    <text x="211" y="113" fontSize="11" fill="currentColor">+0.10</text>
    <text x="334" y="145" textAnchor="end" fontSize="10" fill="currentColor" opacity=".65">m/s</text>
  </svg>
</card>

建议将该指标重命名为：

`first_positive_impulse_030_tick`

保留 0.30 m/s 阈值，不增加阈值扫描，但同时记录：

| 机制指标 | 作用 |
|---|---|
| 左右足触地及离地时刻 | 确定真实支撑相位 |
| 左右足正向冲量 | 衡量推进贡献 |
| 左右足负向冲量 | 衡量抵消及制动贡献 |
| 全身外力净冲量 | 动量守恒交叉检查 |
| 全身 CoM 速度变化 | 验证实际推进效果 |
| 首次支撑转换时刻 | 判断是否真的改变了步态时序 |

如果动作变化但支撑相位没有可辨识变化，即便时间改善，也只能报告动作延迟有效，不能宣布支撑时序机制已经证实。

### R2 修改要求

| 编号 | 优先级 | 修改 |
|---|---|---|
| R2-01 | **P0** | 修复延迟窗口条件与历史索引 |
| R2-02 | **P0** | 冻结初始历史填充、复制语义、释放边界与动作索引 |
| R2-03 | **P0** | 记录实际执行的动作差异，而不只是请求的 delay |
| R2-04 | P1 | 将因果结论限定为闭环短前缀干预的总效应 |
| R2-05 | P1 | 正向冲量里程碑与真实支撑相位分开测量 |
| R2-06 | P1 | 记录释放边界的动作跳变和状态变化 |

**R2 裁决：REVISE。三个 P0 项完成前不得运行正式 screen。**

---

## R3｜统计门禁

<row align="center">
  <badge color="success">APPROVE</badge>
  <text color="secondary" size="sm">93/100 · 保留现有门槛，明确统计解释</text>
</row>

### 3.1 8 个开发 seed + 24 个复核 seed 是否足够？

对于零训练诊断，足够作为第一阶段探索性实验；对于证明机制具有普遍性或达到可提交策略的稳定性要求，不足够。

现有设计的定位是 LOCAL_SIGNAL，因此没有必要一开始就扩大到数百个 seed。

24 对样本的配对 Student t 置信区间为：

\[
CI_{95\%}=\bar{\Delta}\pm
t_{0.975,23}\frac{s_\Delta}{\sqrt{24}}
\]

由于：

\[
\frac{2.069}{\sqrt{24}}\approx0.4223
\]

因此上界可写为：

\[
U_{95}=\bar{\Delta}+0.4223s_\Delta
\]

当首米均值恰好改善 20 ms 时，配对差标准差必须低于约 47.35 ms，才可以同时满足 CI 上界小于零。

{@body const [effect,setEffect]=DIL.useState(-25)}
{@body const [sd,setSd]=DIL.useState(30)}
{@body const half=2.06865761*sd/Math.sqrt(24)}
{@body const upper=effect+half}
<card gap={3}>
  <title size="md">首米统计门禁敏感度计算器</title>
  <caption>固定 n=24 · 双侧 95% 配对 t CI · 非实测数据</caption>
  <row>
    <label>配对平均差 Δ</label>
    <spacer/>
    **{effect} ms**
  </row>
  <slider min={-100} max={20} step={1} value={effect} onChange={setEffect}/>
  <row>
    <label>配对差标准差</label>
    <spacer/>
    **{sd} ms**
  </row>
  <slider min={0} max={100} step={1} value={sd} onChange={setSd}/>
  <svg viewBox="0 0 340 100" width="100%">
    <rect x="15" y="15" width={150/240*310} height="55" rx="3" fill="#26966b" fillOpacity=".07"/>
    <line x1="15" y1="55" x2="325" y2="55" stroke="currentColor" opacity=".35"/>
    <line x1={15+150/240*310} x2={15+150/240*310} y1="12" y2="67" stroke="#dc5555" strokeDasharray="4 3"/>
    <line x1={15+130/240*310} x2={15+130/240*310} y1="12" y2="67" stroke="#64748b" strokeDasharray="3 3"/>
    <line x1={15+(effect-half+150)/240*310} y1="35" x2={15+(effect+half+150)/240*310} y2="35" stroke={effect<=-20&&upper<0?"#26966b":"#dc8550"} strokeWidth="4" strokeLinecap="round"/>
    {#each [effect-half,effect+half] as v}
      <line x1={15+(v+150)/240*310} x2={15+(v+150)/240*310} y1="28" y2="42" stroke="currentColor" strokeWidth="1.5"/>
    {/each}
    <circle cx={15+(effect+150)/240*310} cy="35" r="5.5" fill={effect<=-20&&upper<0?"#26966b":"#dc8550"}/>
    {#each [-150,-100,-50,-20,0,50,90] as v}
      <text x={15+(v+150)/240*310} y="82" fontSize="9" textAnchor="middle" fill="currentColor" opacity=".65">{v}</text>
    {/each}
    <text x="325" y="96" textAnchor="end" fontSize="9" fill="currentColor">ms</text>
  </svg>
  <grid columns={2}>
    <grid-item>
      <caption>95% CI</caption>
      <title size="lg" tabularNums={true}>[{(effect-half).toFixed(1)}, {upper.toFixed(1)}]</title>
    </grid-item>
    <grid-item>
      <caption>首米子门禁</caption>
      <title size="lg" color={effect<=-20&&upper<0&&sd>0?"success":sd===0?"warning":"danger"}>{sd===0?(effect===0?"FAIL":"REVIEW"):effect<=-20&&upper<0?"PASS":"FAIL"}</title>
    </grid-item>
  </grid>
  <divider/>
  <row>
    <text size="sm">平均改善至少 20 ms</text>
    <spacer/>
    <icon name={effect<=-20?"check-circle":"x-circle"} color={effect<=-20?"success":"danger"}/>
  </row>
  <row>
    <text size="sm">95% CI 上界小于零</text>
    <spacer/>
    <icon name={upper<0?"check-circle":"x-circle"} color={upper<0?"success":"danger"}/>
  </row>
  <caption>零方差需单独检查量化与数据完整性。本计算器只判断首米子门，不包含后程、总时及稳定性门禁。</caption>
</card>

不同标准差下，观察到的均值必须至少满足下列幅度，才能通过首米门禁。

| 配对差标准差 | CI 半宽 | 所需平均提速 |
|---:|---:|---:|
| 10 ms | 4.2 ms | ≥20 ms |
| 30 ms | 12.7 ms | ≥20 ms |
| 50 ms | 21.1 ms | >21.1 ms |
| 75 ms | 31.7 ms | >31.7 ms |
| 100 ms | 42.2 ms | >42.2 ms |

这说明 24 个 seed 对于识别稳定的 20–40 ms 量级效果是合理的，但若干预导致较大的种子间差异，复核就很可能失败。

这个保守性是可以接受的。

### 3.2 20 ms 工程门槛是否合理？

合理。

以当前首米 820 ms 为基线：

<box gap={2}>
  <row>
    <text weight="medium" size="sm">首米算术差距</text>
    <spacer/>
    **161.9 ms**
  </row>
  <box height={24} radius="sm" background="surface-tertiary">
    <box height={24} radius="sm" width="12.36%" background="#26966b"/>
  </box>
  <row>
    <text color="success" size="sm">诊断门槛 20 ms</text>
    <spacer/>
    <caption>约占目标差距的 12.4%</caption>
  </row>
</box>

20 ms 相当于一个 50 Hz 控制周期，也是首米时间约 2.44% 的改善。

但需要注意，如果首米时间戳本身按控制周期量化，单个 seed 的 20 ms 改善可能只是跨过了一个采样边界。

建议不改变原 M0 主计时口径，附加保存首米前后两个采样点的 metric 与时间戳；若物理 substep 上已有等价的计分 metric，则可以另报更细粒度的越线时刻。

辅助计时不得替代原门禁，也不得在结果出来后选择更有利的计时方式。

另外，当前规则是：

\[
\bar{\Delta}_{1m}\leq-20\text{ ms},
\quad U_{95}(\Delta_{1m})<0
\]

它证明的是观察均值达到 20 ms 工程门槛，同时有统计证据支持改善方向。它并不证明真实总体改善量至少为 20 ms；后者需要 CI 上界也不超过 −20 ms。

本轮只做诊断，原规则足够，不建议加严。

### 3.3 后程与总时合取是否合理？

**完全同意保留三个独立的时间门禁。**

\[
\Delta_T=\Delta_{1m}+\Delta_{\rm post}
\]

虽然三个指标存在数学依赖，但它们分别解决不同的决策问题。

| 门禁 | 要防止的假阳性 |
|---|---|
| 首米改善 ≥20 ms | 总时改善其实来自后程 |
| 后程 CI 上界 ≤+20 ms | 起步提速以破坏巡航状态为代价 |
| 总时改善且 CI 上界小于零 | 局部优化未产生真实完赛收益 |
| 0 跌倒、全部完赛 | 快前缀掩盖迟发失稳 |

<card gap={2}>
  <title size="md">典型候选的门禁行为</title>
  <caption>示意均差，最终裁决仍取决于 CI 和完赛结果</caption>
  <table>
    <table-row>
      <table-cell>候选</table-cell>
      <table-cell align="end">首米</table-cell>
      <table-cell align="end">后程</table-cell>
      <table-cell align="end">总时</table-cell>
      <table-cell>方向判定</table-cell>
    </table-row>
    {#each [{n:"A",a:-40,b:5,c:-35,p:true},{n:"B",a:-50,b:35,c:-15,p:false},{n:"C",a:-30,b:30,c:0,p:false},{n:"D",a:-5,b:-40,c:-45,p:false},{n:"E",a:-30,b:15,c:-15,p:true}] as r}
      <table-row>
        <table-cell>{r.n}</table-cell>
        <table-cell align="end"><text color={r.a<0?"success":"danger"} tabularNums={true}>{r.a}</text></table-cell>
        <table-cell align="end"><text color={r.b>20?"danger":r.b>0?"warning":"success"} tabularNums={true}>{r.b>0?"+":""}{r.b}</text></table-cell>
        <table-cell align="end"><text tabularNums={true}>{r.c}</text></table-cell>
        <table-cell><text color={r.p?"success":"danger"} weight="medium" size="sm">{r.p?"可复核":"淘汰"}</text></table-cell>
      </table-row>
    {/each}
  </table>
  <caption>单位：ms。A、E 只表示均值方向满足筛选条件，不代表已经通过正式复核。</caption>
</card>

不过，当前后程门禁允许最多 20 ms 的非劣效容忍量。所以通过后应表述为“后程退化受到预设容忍界约束”，而不是“后程完全没有损失”。

### 3.4 多比较与复核池污染

8 个调度在开发池进行筛选，随后只冻结一个候选进入复核池，这在方法上是正确的。

如果复核样本与开发选择过程独立，且所有判据均预先冻结，则不需要在单一复核候选上额外应用 8 倍 Bonferroni 校正。

三个时间子门禁必须全部通过，也属于合取式判决，而非从多个显著结果中挑一个最有利结果。

但 16–39 曾用于历史评估，不能称作全新的统计盲集。特别是 E09 方向已经受到历史 sn3/A1/B1 表现影响，所以这里不能声称严格控制整个战役的家族错误率。

应明确区分：

| 层级 | 是否成立 |
|---|---|
| 本轮开发与复核不重叠 | 成立 |
| 本轮只允许一个冻结候选 | 成立，需机器守卫 |
| 16–39 是从未曝光的盲集 | 不成立 |
| 严格控制整个 E09 研究的累计假阳性率 | 不成立 |
| 支持探索性 LOCAL_SIGNAL | 成立 |

不需要为此增加新的 seed 池或重启实验设计。后续只有在产生合法策略后，才需要真正独立的复核。

### 3.5 零跌倒的统计含义

24 个复核 seed 全部完赛是必要的硬门，但不能证明真实跌倒概率为零。

在独立同分布的二项模型假设下，0/24 次跌倒对应真实失败概率的单侧 95% 精确上界约为：

\[
1-0.05^{1/24}=11.7\%
\]

开发池是候选选择的一部分，不应简单把开发 8 个 seed 与复核 24 个 seed 合并后宣称获得无偏的 0/32 稳定性证据。

这也进一步证明 LOCAL_SIGNAL 与合法策略晋升必须保持分离。

### R3 修改要求

R3 不改变任何数值门槛、样本量或主要统计量。只要求补充统计解释、计时量化说明、零方差处理，以及探索性复核的适用边界。

**R3 裁决：APPROVE。20 ms、8+24 seeds、配对 t CI、三重时间门禁全部保留。**

---

## R4｜对抗性评审：如何防止实验被 game

<row align="center">
  <badge color="warning">REVISE</badge>
  <text color="secondary" size="sm">91/100 · 防线方向正确，部分需要机器化</text>
</row>

我从一个试图获得漂亮实验结果、但不真正解决起步机制的执行者视角审查整个方案。

### 4.1 十种最可能出现的假阳性

| 攻击或失败路径 | 现有防线 | 审查结果 |
|---|---|---|
| 延迟实际没有生效 | applied-action 摘要 | 需要强化 |
| 10 与 20 ticks 实际等价 | 首末 tick 测试 | 当前定义存在 P0 缺陷 |
| 选择更快的历史 checkpoint | policy SHA-256 | 基本充分 |
| 修改动作裁剪前数据，但执行值不变 | 未明确 | 缺失 |
| 使用 seed30 跌倒信息选择干预窗口 | 文字禁止 | 需要机器隔离 |
| 复核失败后换第二候选 | 冻结单候选 | 需要持久化执行锁 |
| 删除异常或跌倒 seed | seed 完整性检查 | 充分，需真实负测 |
| 把快速跌倒当作更短总时 | DNF 硬门 | 充分 |
| 正向冲量增加但实际净推进没有改善 | 动量守卫 | 需要正负冲量分离 |
| 将干净完赛的奖励排序当作 fall 罚因果证据 | UNRESOLVED | 需要明确可识别性边界 |

### 4.2 no-op 防线必须覆盖三个层级

这是很容易漏掉的问题。

控制接口接收到不同动作，不一定意味着物理引擎真的执行了不同控制量。例如，动作经过裁剪、映射或执行器饱和后，可能变得完全相同。

<card gap={2}>
  <title size="md">干预生效的三层证据</title>
  <row align="center">
    <box background="surface-secondary" radius="md" size="40px" align="center" justify="center">
      <icon name="code" size="xl"/>
    </box>
    <box flex={1} gap={1}>
      **L1 · 调度层**

      <caption>选中腿的动作源 tick 与当前 tick 不同。</caption>
    </box>
  </row>
  <box padding={{left:5}}>
    <icon name="arrow-down" color="secondary"/>
  </box>
  <row align="center">
    <box background="surface-secondary" radius="md" size="40px" align="center" justify="center">
      <icon name="sliders-horizontal" size="xl"/>
    </box>
    <box flex={1} gap={1}>
      **L2 · 控制接口层**

      <caption>最终传递给控制器的目标值确实改变，且变化发生在指定腿、指定窗口。</caption>
    </box>
  </row>
  <box padding={{left:5}}>
    <icon name="arrow-down" color="secondary"/>
  </box>
  <row align="center">
    <box background="surface-secondary" radius="md" size="40px" align="center" justify="center">
      <icon name="footprints" size="xl"/>
    </box>
    <box flex={1} gap={1}>
      **L3 · 动力学层**

      <caption>执行器输出、支撑相位、接触冲量或实际状态产生可辨识变化。</caption>
    </box>
  </row>
</card>

最低需要 L1+L2，才可以承认进行了非 no-op 控制干预。

L3 用于解释动力学机制。如果 L2 发生改变，但未观察到动力学变化，那么这可以成为真实的负结果，而不是必须删除的样本。

建议每个 seed 保存：

```text
scheduled_ticks
source_tick_min
source_tick_max
raw_action_changed_ticks
applied_target_changed_ticks
first_effective_change_tick
last_effective_change_tick
max_abs_applied_delta
off_target_changed_ticks
post_release_filter_changed_ticks
```

其中对侧和释放后的变化检查，始终与候选轨迹自身的当前原策略输出进行比较。

对于偶然出现的个别 no-op seed，不能事后排除，必须保留在配对分析中；若冻结候选整体未产生可验证的实际控制差异，则拒绝晋升。

### 4.3 奖励审计存在一个重要的可识别性边界

我认为这是除了延迟窗口错误以外，本次最值得强调的科学问题。

如果只移除前置跌倒附加项：

\[
R_{\rm alt}(\tau)=R_{\rm current}(\tau)
+\sum_t\gamma^t C_t\,\mathbf 1_{\rm fell}(t)
\]

那么对于任意两条完全没有跌倒的轨迹：

\[
R_{\rm alt}(\tau_1)=R_{\rm current}(\tau_1)
\]

\[
R_{\rm alt}(\tau_2)=R_{\rm current}(\tau_2)
\]

因此它们的奖励排序不可能因为移除该跌倒项而反转。

<card gap={2}>
  <title size="md">Fall 罚离线诊断的识别边界</title>
  <table>
    <table-row>
      <table-cell>配对轨迹</table-cell>
      <table-cell>能回答的问题</table-cell>
    </table-row>
    <table-row>
      <table-cell>干净完赛 vs 干净完赛</table-cell>
      <table-cell>现行奖励是否偏好更快的已采样轨迹</table-cell>
    </table-row>
    <table-row>
      <table-cell>干净完赛 vs 跌倒</table-cell>
      <table-cell>跌倒附加项如何影响已采样轨迹的奖励排序</table-cell>
    </table-row>
    <table-row>
      <table-cell>更快起步 vs 更保守起步</table-cell>
      <table-cell>只能在具有合适可比轨迹时分析收益和风险</table-cell>
    </table-row>
    <table-row>
      <table-cell>为什么 PPO 学会保守起步</table-cell>
      <table-cell><text color="warning" weight="medium">离线轨迹重打分不足以识别</text></table-cell>
    </table-row>
  </table>
</card>

建议 Task 2 分离两个诊断问题：

**H-R1：现行奖励是否偏好更快的干净完赛轨迹？**

**H-R2：前置跌倒附加项是否改变含跌倒轨迹的相对回报排序？**

H-R1 可以由本轮干净完赛轨迹支持或反驳，H-R2 则需要含跌倒的有效可比轨迹。

即使 H-R2 出现明确的排序反转，也只能证明奖励项在这些已采样轨迹上的直接算术作用，不能证明 PPO 的保守起步正是该项造成的。

另外，即使所有干净完赛轨迹均正确排序，也不能排除 fall 罚通过训练时的探索风险影响策略选择。

所以，本轮可能得到：

```text
H-R1 = SUPPORTED_ON_SAMPLED_TRAJECTORIES
H-R2 = UNRESOLVED_NO_COMPARABLE_FALL
PPO_CAUSAL_ATTRIBUTION = NOT_IDENTIFIED
```

这是完全合法的科学结果。

不应因为 screen 没有跌倒而人为制造跌倒轨迹，也不应因此增加训练任务。A1 seed30 已知是在首米之后跌倒，只能作为既有历史证据，不得进入本轮候选选择逻辑。

### 4.4 复核冻结必须从“文字承诺”变成“执行状态机”

<card gap={2}>
  <svg viewBox="0 0 340 346" width="100%">
    <defs>
      <marker id="r4arr" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7Z" fill="#64748b"/></marker>
    </defs>
    {#each [{y:5,t:"READY",s:"预检与输入哈希通过"},{y:69,t:"SCREEN_COMPLETED",s:"仅 8–15 seeds"},{y:133,t:"CANDIDATE_FROZEN",s:"候选 + 证据 + 代码哈希"},{y:197,t:"CONFIRM_CONSUMED",s:"开始复核前原子登记"}] as r,i}
      <rect x="12" y={r.y} width="211" height="47" rx="6" fill="#64748b" fillOpacity=".08" stroke="#64748b" strokeOpacity=".7"/>
      <text x="117.5" y={r.y+18} textAnchor="middle" fontSize="11" fontWeight="600" fill="currentColor">{r.t}</text>
      <text x="117.5" y={r.y+35} textAnchor="middle" fontSize="10" fill="currentColor" opacity=".7">{r.s}</text>
      {#if i<3}<path d={`M117.5 ${r.y+47} V${r.y+62}`} stroke="#64748b" markerEnd="url(#r4arr)"/>{/if}
    {/each}
    <path d="M223 92 H243" stroke="#64748b" markerEnd="url(#r4arr)"/>
    <rect x="245" y="72" width="89" height="42" rx="5" fill="#64748b" fillOpacity=".1" stroke="#64748b"/>
    <text x="289.5" y="89" textAnchor="middle" fontSize="9" fontWeight="600" fill="currentColor">NO SIGNAL</text>
    <text x="289.5" y="104" textAnchor="middle" fontSize="9" fill="currentColor">无合格候选</text>
    <path d="M117.5 244 V260 H59 V272 M117.5 260 H172 V272 M172 260 H285 V272" fill="none" stroke="#64748b" markerEnd="url(#r4arr)"/>
    {#each [{x:5,t:"LOCAL",u:"SIGNAL",c:"#26966b"},{x:118,t:"CONFIRM",u:"FAIL",c:"#dc5555"},{x:231,t:"UNRESOLVED",u:"证据异常",c:"#d97706"}] as r}
      <rect x={r.x} y="274" width="106" height="43" rx="5" fill={r.c} fillOpacity=".09" stroke={r.c}/>
      <text x={r.x+53} y="291" textAnchor="middle" fontSize="10" fontWeight="600" fill={r.c}>{r.t}</text>
      <text x={r.x+53} y="306" textAnchor="middle" fontSize="10" fill={r.c}>{r.u}</text>
    {/each}
    <text x="170" y="338" fontSize="10" textAnchor="middle" fill="#dc5555">终态禁止重新选择候选、重新消费复核池</text>
  </svg>
</card>

`CONFIRM_CONSUMED` 必须在执行第一条复核 episode 之前写入，而不是在整个 confirm 完成之后。

否则中途看到失败结果，主动终止进程，再以“尚未产生正式报告”为由重跑，将成为非常容易利用的漏洞。

冻结记录至少应绑定：

| 冻结字段 | 目的 |
|---|---|
| campaign_id / experiment_id | 防止换目录后绕过复核锁 |
| selected_tuple | 防止候选替换 |
| selection_rule_hash | 防止修改选择逻辑 |
| policy_sha256 | 防止 checkpoint 替换 |
| screen_evidence_sha256 | 防止事后篡改开发结果 |
| replay_code_hash | 防止复核代码变化 |
| physics/config/program hashes | 保持环境同一性 |
| screen/confirm seed manifests | 防止调整样本集合 |
| acceptance_spec_hash | 防止门槛事后变化 |

`confirm` 应只接受冻结记录引用，不允许从 CLI 重新输入 leg、delay 或 active_ticks。

如果实验中途崩溃，在现有一次复核纪律下，最安全的默认状态是 UNRESOLVED。若希望支持断点续跑，必须在运行之前冻结恢复协议，只允许完成原候选尚未执行的 episode，不允许覆盖、替换或重跑已经执行的 seed。

### 4.5 UNRESOLVED 会不会变成逃逸舱口？

会，除非把“没有足够证据”和“证据充分但结果失败”严格分开。

建议增加机器可读原因码：

| 结果 | 触发条件 |
|---|---|
| `LOCAL_SIGNAL` | 复核全部硬门通过，干预生效证据完整 |
| `NO_SIGNAL_IN_GRID` | 8 个开发调度有效完成，但无一满足筛选条件 |
| `CONFIRM_FAIL` | 冻结候选有效完成复核，但任一硬门失败 |
| `UNRESOLVED_INPUT_IDENTITY` | 输入身份不完整 |
| `UNRESOLVED_REPLAY_DRIFT` | 回放不等价 |
| `UNRESOLVED_TELEMETRY` | 必需遥测失效 |
| `UNRESOLVED_INCOMPLETE` | 数据缺失或运行中断 |

我特意将 `CONFIRM_FAIL` 与 `NO_SIGNAL_IN_GRID` 分开。前者只说明唯一冻结的候选未得到复核支持，并不能说明其余七个候选均不存在真实效果。

零方差也不能统一归入 UNRESOLVED：

- 24 对首米差全部为 0：直接 FAIL。
- 24 对差完全一致且非零：检查计时量化、seed 独立性、重复数据和预设统计处理，不能直接使用退化区间宣称高置信度。
- 奖励分项不存在变化，或者没有可比跌倒轨迹：对应奖励假设 UNRESOLVED。
- 时间和稳定性已经明确失败：即使奖励假设仍然悬而未决，也不能把整个实验从 FAIL 改为 UNRESOLVED。

### R4 修改要求

| 编号 | 优先级 | 修改 |
|---|---|---|
| R4-01 | **P0** | no-op 检查延伸至最终执行控制目标 |
| R4-02 | **P0** | 原子化候选冻结与复核消费锁 |
| R4-03 | **P0** | screen 选择器不得读取复核池数据 |
| R4-04 | P1 | 奖励假设拆分为 H-R1/H-R2 |
| R4-05 | P1 | FAIL、NO_SIGNAL、UNRESOLVED 使用独立原因码 |
| R4-06 | P1 | 明确零方差和复核中断处理 |

**R4 裁决：REVISE。不允许以增加 seed、改变候选或调整门槛作为失败后的自动恢复手段。**

---

## R5｜执行就绪与最终发射裁决

<row align="center">
  <badge color="warning">REVISE</badge>
  <text color="secondary" size="sm">88/100 · 工程架构可保留，补齐发射阻断项</text>
</row>

### 5.1 Task 1：M0 回放与接触遥测

**架构批准，验收测试需要补强。**

非常赞同不另建回放引擎。DuckBench 此前已经积累了大量评估口径，增加第二条 replay path 会产生非常高的隐性维护与证据风险。

但必须注意物理 substep 中力、状态与积分时间的对应关系。

世界系全身动量守恒检查应使用：

\[
\Delta p_x=m(v_{{\rm CoM},x}^{end}
-v_{{\rm CoM},x}^{start})
\]

\[
J_{{\rm ext},x}
=\sum_k F_{{\rm ext},x,k}\Delta t_k
\]

\[
\epsilon_x=\Delta p_x-J_{{\rm ext},x}
\]

这里的外力必须覆盖所有影响整鸭水平动量的外部作用，而不只是足底接触力。

需要区分鸭子与环境接触、鸭子内部自接触，以及可能存在的其他外部作用力。内部自接触不能被重复计为整鸭外力。

建议至少在物理 substep 边界明确记录以下时间关系：

<card gap={2}>
  <title size="md">物理遥测采样合同</title>
  <svg viewBox="0 0 340 130" width="100%">
    <defs>
      <marker id="r5arr" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7Z" fill="#64748b"/></marker>
    </defs>
    <rect x="8" y="12" width="92" height="45" rx="6" fill="#64748b" fillOpacity=".1" stroke="#64748b"/>
    <text x="54" y="30" textAnchor="middle" fontSize="11" fontWeight="600" fill="currentColor">substep 前</text>
    <text x="54" y="45" textAnchor="middle" fontSize="10" fill="currentColor">pₓ(k)</text>
    <path d="M100 34 H123" stroke="#64748b" markerEnd="url(#r5arr)"/>
    <rect x="125" y="12" width="90" height="45" rx="6" fill="#d97706" fillOpacity=".1" stroke="#d97706"/>
    <text x="170" y="30" textAnchor="middle" fontSize="11" fontWeight="600" fill="currentColor">物理解算</text>
    <text x="170" y="45" textAnchor="middle" fontSize="10" fill="currentColor">Fₓ(k) · Δt</text>
    <path d="M215 34 H238" stroke="#64748b" markerEnd="url(#r5arr)"/>
    <rect x="240" y="12" width="92" height="45" rx="6" fill="#64748b" fillOpacity=".1" stroke="#64748b"/>
    <text x="286" y="30" textAnchor="middle" fontSize="11" fontWeight="600" fill="currentColor">substep 后</text>
    <text x="286" y="45" textAnchor="middle" fontSize="10" fill="currentColor">pₓ(k+1)</text>
    <path d="M54 57 V74 H286 V57 M170 57 V88" fill="none" stroke="#64748b"/>
    <rect x="55" y="89" width="230" height="31" rx="5" fill="#26966b" fillOpacity=".1" stroke="#26966b"/>
    <text x="170" y="108" textAnchor="middle" fontSize="11" fontWeight="600" fill="currentColor">动量变化与积分冲量交叉检查</text>
  </svg>
  <caption>这是采样语义要求，具体引擎中何时取得有效接触力，需要由源码及标定测试确认。</caption>
</card>

不能默认物理引擎 step 返回后的接触数据必然与刚才积分的力严格对应。这需要由执行端验证，尤其要防止读到上一 substep 缓存的接触力，或重新计算后不对应原积分的接触力。

原有动量残差门槛：

\[
|\epsilon_x|\leq
\max(0.02,\;0.10|\Delta p_x|)
\quad {\rm N\cdot s}
\]

本轮予以保留，但需要附带报告绝对残差、相对残差、总质量及正负冲量绝对量。若 0.02 N·s 的绝对容忍下限相对于实际动量变化过大，即使数值过门，也不能支持精细的冲量机制归因。

建议补充四项测试：

| 测试 | 验收目标 |
|---|---|
| `test_substep_force_time_alignment` | 检查力与积分区间对应关系 |
| `test_all_external_contacts_momentum` | 检查非足部外力及自接触排除 |
| `test_observer_does_not_mutate_state` | 证明观察器不会修改物理状态 |
| `test_metric_crossing_bracket` | 保持原首米口径及越线采样点 |

不只 seeds 8–9 的 golden fixture 需要一致，实际 screen 和 confirm 中的基线重放也应逐 seed 与可认证的历史 M0 基线结果对账。复核池的对账应在候选冻结后执行。

**Task 1：APPROVE_WITH_REQUIRED_FIXES。**

### 5.2 Task 2：离线奖励审计

总体方案合理，尤其认可直接复用 `train.reward_fn`，而不是复制一套容易发生漂移的奖励实现。

但离线 scorer 必须确保它与实际训练时传入奖励函数的 transition 状态完全等价。

特别是以下内容：终止时刻是 transition 前还是后、`fell` 的触发时刻、当前时间的计数方式、终止项是否已经积分、γ 的实际来源，以及终止后是否错误地产生额外 reward。

训练奖励积分：

\[
r_k=DT\sum_i w_i f_i(s_k,a_k,s_{k+1})
\]

折扣回报：

\[
G=\sum_{k=0}^{T-1}\gamma^k r_k
\]

从前置跌倒项中移除剩余时间分量时，只允许修改明确指定的奖励分项：

\[
r'_k=r_k+
w_{\rm time}\max(0,RACE_S-t_k)
\mathbf 1_{\rm fell}(k)
\]

上式成立的前提是源码中的分项符号和量纲与设计一致，不能仅凭公式外观确定实现正确。

本轮已有 −17 与 −2 的测试非常好，但还建议增加一个固定真实 transition 的线上/离线算术对账，确保不是仅让自制 fixture 与自制 scorer 相互印证。

| 新增测试 | 目的 |
|---|---|
| `test_native_reward_trace_parity` | 与原训练奖励调用逐项对账 |
| `test_terminal_counted_exactly_once` | 防止终止罚重复积分 |
| `test_fall_removal_clean_invariance` | 干净轨迹在备选奖励下必须保持不变 |
| `test_early_fall_removal_only_target_term` | 独立 time 项与其他分量保持原值 |

这里不需要新的训练，只需要构造或重放有效 transition。

若奖励诊断没有足够可比样本，可以报告奖励假设 UNRESOLVED，但不应该阻断本来有效的时序动力学诊断。反之，若 scorer 算术或身份绑定有误，则不得将其结果作为任何奖励机制证据。

**Task 2：APPROVE_WITH_REQUIRED_FIXES。**

### 5.3 Task 3：有界时序实验

实验网格不扩大。

| 因子 | 取值 |
|---|---|
| 干预腿 | left / right |
| 延迟 | 1 / 2 ticks |
| 窗口 | 10 / 20 ticks |
| 调度数量 | 8 |
| 开发 seed | 8–15 |
| 复核 seed | 16–39 |
| 复核候选数量 | 1 |

为了防止窗口实现错误，建议使用人工可辨认的动作序列进行精确 TDD，而不是仅检查动作“似乎发生了变化”。

例如原始动作源 tick 为：

```text
raw = [0, 1, 2, 3, 4, 5, 6, 7, ...]
```

设 delay=2、active=5，选中腿预期动作源为：

```text
applied = [0, 0, 0, 1, 2, 5, 6, 7, ...]
```

这是最小而有效的正对照。

还必须构造 active=10 与 active=20 的比较测试，使两个调度在 tick 10–19 具有可验证的语义差异。不能只测窗口前两个 tick。

对动作索引 `[0:5]` 与 `[9:14]`，除了引用源码行号外，还应在预检中输出实际关节映射，并断言两组分别包含 5 个对应腿关节，且与未选中输出无交集。当前我没有访问源码，因此不能独立确认这两个区间实际对应哪一条腿。

**Task 3：整改前 HOLD，整改后可执行。**

---

# 二、最终修订后的执行方案

## 6.1 冻结实验预算

<card gap={3}>
  <grid columns={2}>
    <grid-item>
      <caption>正式实验 episode 上限</caption>
      <title size="3xl" tabularNums={true}>136</title>
    </grid-item>
    <grid-item>
      <caption>新增训练步数</caption>
      <title size="3xl" color="success" tabularNums={true}>0</title>
    </grid-item>
  </grid>
  <divider/>
  {#each [{n:"历史三臂重放上限",v:24,c:"#64748b"},{n:"8 个时序干预 × 8 seeds",v:64,c:"#d69b36"},{n:"冻结候选与基线复核",v:48,c:"#438e82"}] as r}
    <row>
      <text size="sm">{r.n}</text>
      <spacer/>
      **{r.v}**
    </row>
  {/each}
  <box direction="row" gap={0} height={22} radius="md" clip={true}>
    <box width={`${24/136*100}%`} background="#64748b"/>
    <box width={`${64/136*100}%`} background="#d69b36"/>
    <box width={`${48/136*100}%`} background="#438e82"/>
  </box>
  <caption>136 为正式 screen/confirm 上限，不包含明确登记的 TDD、golden、静态支撑及其他仪器标定测试。合规缓存复用可减少实际重放次数。</caption>
</card>

不增加训练臂，不增加时序网格，不增加复核候选，也不要求重跑电流消融。

建议单独登记 preflight 测试的 episode 数量，防止借 TDD 名义开展额外的候选筛选。

## 6.2 修订后的执行顺序

<box gap={1}>
  {#each [{n:"P0 · SPEC FREEZE",t:"冻结语义与输入身份",d:"修复延迟公式、冻结 seed 集、统计规则、奖励口径、候选选择器及复核状态机。",c:"#d97706"},{n:"P1 · INSTRUMENTATION",t:"Task 1 回放仪器验收",d:"接触力符号、substep 对齐、全身动量守恒、golden 无漂移。",c:"#64748b"},{n:"P2 · REWARD PROBE",t:"Task 2 奖励算术验收",d:"线上离线一致、终止项只计一次、干净轨迹备选奖励不变。",c:"#64748b"},{n:"P3 · FILTER PREFLIGHT",t:"Task 3 干预接线验收",d:"精确 tick 序列、动作映射、no-op、最终控制目标、释放边界。",c:"#64748b"},{n:"P4 · SCREEN",t:"8–15 开发池",d:"历史三臂与 8 个调度。若无合格候选，直接结束。",c:"#64748b"},{n:"P5 · FREEZE",t:"冻结唯一候选",d:"选择规则机械执行，持久化所有哈希及复核消费锁。",c:"#d97706"},{n:"P6 · CONFIRM",t:"16–39 复核池",d:"基线与候选各 24 个 episode，不允许替换候选。",c:"#64748b"},{n:"P7 · CLOSEOUT",t:"证据收口及机制裁决",d:"LOCAL_SIGNAL / NO_SIGNAL / CONFIRM_FAIL / UNRESOLVED，不提交权重。",c:"#26966b"}] as r,i}
    <row align="start" gap={3}>
      <col align="center" width="28px" gap={1}>
        <box background={r.c} radius="full" size="25px" align="center" justify="center">
          <text color="#ffffff" weight="medium" size="xs">{i}</text>
        </box>
        {#if i<7}<box height={46} width="2px" background="surface-tertiary"/>{/if}
      </col>
      <box flex={1} gap={1} padding={{bottom:3}}>
        <caption>{r.n}</caption>
        **{r.t}**
        <text color="secondary" size="sm">{r.d}</text>
      </box>
    </row>
  {/each}
</box>

这里的 P0–P7 仅代表本次零训练诊断内部执行步骤，不替换 E09 原战役的 P3/P4 阶段定义。

## 6.3 最小发射清单

以下六项为最终发射阻断项，全部通过才允许进入正式 screen。

{@body const items=[["BLK-01","延迟干预定义修正","负索引、active 窗口、初始填充、精确源 tick、释放边界。"],["BLK-02","实际执行动作取证","非 no-op、腿部索引验证、最终执行目标、未选中关节不被过滤器修改。"],["BLK-03","M0 与遥测预检","golden 一致、substep 时间对齐、外力符号和全身动量守卫。"],["BLK-04","奖励积分预检","原生 reward 对账、DT/γ 正确、终止项及单一 fall 分量隔离。"],["BLK-05","候选冻结及复核隔离","复核池不参与选择、原子消费锁、拒绝替换和重刷。"],["BLK-06","判决规则冻结","计时口径、零方差、DNF、缺失数据、FAIL 与 UNRESOLVED 原因码。"]]}
{@body const [done,setDone]=DIL.useState([false,false,false,false,false,false])}
<card gap={3}>
  <row align="center">
    <col flex={1} gap={1}>
      <caption>发射前检查清单</caption>
      <title size="2xl" tabularNums={true}>{done.filter(Boolean).length}/6</title>
    </col>
    <title size="lg" color={done.every(Boolean)?"success":"warning"}>{done.every(Boolean)?"READY":"HOLD"}</title>
  </row>
  <box height={7} radius="full" background="surface-tertiary">
    <box height={7} radius="full" background="#26966b" width={`${done.filter(Boolean).length/6*100}%`}/>
  </box>
  {#each items as item,i}
    <checkbox checked={done[i]} onChange={v=>setDone(old=>old.map((x,j)=>j===i?v:x))}>
      <box gap={1}>
        **{item[0]} · {item[1]}**
        <caption>{item[2]}</caption>
      </box>
    </checkbox>
  {/each}
  <divider/>
  <button block variant="outline" onClick={()=>GenUI.copy(items.map((x,i)=>`${done[i]?"[PASS]":"[PENDING]"} ${x[0]} ${x[1]} — ${x[2]}`).join("\n"))}><icon name="copy" size="sm"/> 复制发射检查清单</button>
  <caption>此清单供执行端登记验收进度；手动勾选不代表已经完成独立证据验证。</caption>
</card>

---

# 三、预期实验结果与后续研究决策

这次实验最大的价值不只是能否提速 20 ms，而是可以把下一阶段的研究路径分开。

<card gap={2}>
  <svg viewBox="0 0 340 420" width="100%">
    <defs>
      <marker id="e09farr" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7Z" fill="#64748b"/></marker>
    </defs>
    <rect x="78" y="5" width="184" height="35" rx="6" fill="#64748b" fillOpacity=".1" stroke="#64748b"/>
    <text x="170" y="27" textAnchor="middle" fontSize="12" fontWeight="600" fill="currentColor">E09 零训练时序实验</text>
    <path d="M170 40 V54" stroke="#64748b" markerEnd="url(#e09farr)"/>
    <path d="M170 55 L253 89 L170 123 L87 89 Z" fill="#64748b" fillOpacity=".06" stroke="#64748b"/>
    <text x="170" y="86" fontSize="11" textAnchor="middle" fill="currentColor">首米获得可信</text>
    <text x="170" y="101" fontSize="11" textAnchor="middle" fill="currentColor">提速信号？</text>
    <path d="M87 89 H48 V134" fill="none" stroke="#64748b" markerEnd="url(#e09farr)"/>
    <text x="60" y="82" fontSize="10" fill="currentColor">否</text>
    <rect x="5" y="137" width="113" height="69" rx="6" fill="#64748b" fillOpacity=".08" stroke="#64748b"/>
    <text x="61.5" y="155" fontSize="11" fontWeight="600" textAnchor="middle" fill="currentColor">网格无信号</text>
    <text x="61.5" y="173" fontSize="10" textAnchor="middle" fill="currentColor">关闭本轮搜索</text>
    <text x="61.5" y="189" fontSize="10" textAnchor="middle" fill="currentColor">不宣称物理极限</text>
    <path d="M170 123 V140" stroke="#64748b" markerEnd="url(#e09farr)"/>
    <text x="179" y="134" fontSize="10" fill="currentColor">是</text>
    <path d="M223 141 L320 180 L223 219 L126 180 Z" fill="#64748b" fillOpacity=".06" stroke="#64748b"/>
    <path d="M170 140 H223" fill="none" stroke="#64748b"/>
    <text x="223" y="177" fontSize="11" textAnchor="middle" fill="currentColor">后程与稳定性</text>
    <text x="223" y="192" fontSize="11" textAnchor="middle" fill="currentColor">同时通过？</text>
    <path d="M126 180 H122 V235 H81 V250" fill="none" stroke="#64748b" markerEnd="url(#e09farr)"/>
    <text x="110" y="229" fontSize="10" fill="currentColor">否</text>
    <rect x="5" y="253" width="151" height="69" rx="6" fill="#d97706" fillOpacity=".08" stroke="#d97706"/>
    <text x="80.5" y="272" fontSize="11" fontWeight="600" textAnchor="middle" fill="currentColor">起步与后程耦合</text>
    <text x="80.5" y="290" fontSize="10" textAnchor="middle" fill="currentColor">保留释放状态证据</text>
    <text x="80.5" y="307" fontSize="10" textAnchor="middle" fill="currentColor">另审策略交接假设</text>
    <path d="M223 219 V250" stroke="#64748b" markerEnd="url(#e09farr)"/>
    <text x="232" y="239" fontSize="10" fill="currentColor">是</text>
    <rect x="172" y="253" width="163" height="69" rx="6" fill="#26966b" fillOpacity=".09" stroke="#26966b"/>
    <text x="253.5" y="272" fontSize="12" fontWeight="600" textAnchor="middle" fill="#26966b">LOCAL_SIGNAL</text>
    <text x="253.5" y="290" fontSize="10" textAnchor="middle" fill="currentColor">存在可利用的局部干预</text>
    <text x="253.5" y="307" fontSize="10" textAnchor="middle" fill="currentColor">继续核验动力学中介</text>
    <path d="M253.5 322 V341" stroke="#64748b" markerEnd="url(#e09farr)"/>
    <rect x="172" y="344" width="163" height="61" rx="6" fill="#64748b" fillOpacity=".07" stroke="#64748b"/>
    <text x="253.5" y="362" fontSize="11" fontWeight="600" textAnchor="middle" fill="currentColor">合法策略转化</text>
    <text x="253.5" y="379" fontSize="10" textAnchor="middle" fill="currentColor">独立训练与新留出</text>
    <text x="253.5" y="394" fontSize="10" textAnchor="middle" fill="currentColor">另立合同、另行审批</text>
  </svg>
  <caption>示意研究决策路径。仪器或数据异常单独进入 UNRESOLVED；任何路径均不自动启动训练或官方提交。</caption>
</card>

## 7.1 结果解释矩阵

| 实验结果 | 科学结论 | 后续研究优先级 |
|---|---|---|
| 首米改善，净推进增加，支撑相位改变，全程过门 | 支持起步时序与有效推进机制 | 最高 |
| 首米改善，全程过门，但支撑相位没有明显改变 | 动作时序干预有效，中介机制未识别 | 高，先解释 |
| 首米改善，但释放后反复失稳 | 存在局部快速起步轨迹，原策略恢复存在问题 | 条件式研究起步策略与交接 |
| 正向冲量增加，负向冲量同步增加 | 推进利用效率未有效改善 | 研究接触力方向与抵消机制 |
| 全部调度有效执行，但首米无改善 | 当前单腿延迟网格不支持提速假设 | 关闭本轮网格 |
| 奖励排序反转，但动作干预无收益 | 发现奖励项对采样轨迹偏好的影响 | 另行评审奖励因果实验 |
| 证据不完整 | 无法形成有效判决 | 只整改证据缺口 |

不建议在本次实验之前确定究竟下一步应该采用阶段化 reward、课程学习、历史观测网络还是起步专用策略。这些都是手段，不是当前已经证明的机制。

---

# 四、五轮最终裁决汇总

| 轮次 | 审查内容 | 评分 | 裁决 |
|---|---|---:|---|
| R1 | 证据链与结构性假设 | 91 | <text color="warning" weight="medium">REVISE</text> |
| R2 | 干预方法与因果识别 | 82 | <text color="warning" weight="medium">REVISE</text> |
| R3 | 统计及样本门禁 | 93 | <text color="success" weight="medium">APPROVE</text> |
| R4 | 对抗性与防作弊 | 91 | <text color="warning" weight="medium">REVISE</text> |
| R5 | 工程执行就绪度 | 88 | <text color="warning" weight="medium">REVISE</text> |
| **综合** | **E09 零训练诊断设计** | **89** | **REVISE** |

<card gap={3}>
  <title size="lg">最终发射裁决</title>
  <row>
    <text>E09 战役研究方向</text>
    <spacer/>
    <text color="success" weight="medium">GO</text>
  </row>
  <divider/>
  <row>
    <text>最小整改与 TDD 实现</text>
    <spacer/>
    <text color="success" weight="medium">GO</text>
  </row>
  <row>
    <text>当前原稿正式实验</text>
    <spacer/>
    <text color="danger" weight="medium">NO-GO</text>
  </row>
  <row>
    <text>六项阻断项通过后的实验</text>
    <spacer/>
    <text color="success" weight="medium">CONDITIONAL GO</text>
  </row>
  <divider/>
  <row>
    <text>新增训练</text>
    <spacer/>
    <text color="danger" weight="medium">NO-GO</text>
  </row>
  <row>
    <text>权重替换、官方提交与发布</text>
    <spacer/>
    <text color="danger" weight="medium">NO-GO</text>
  </row>
</card>

## 五、可直接下发的执行裁决

<WritingBlock id="73921" variant="document"># E09-LAUNCH-TIMING — R5 REVIEW VERDICT

**Decision:** REVISE / CONDITIONAL EXECUTION GO  
**Engineering score:** 89/100  
**Campaign direction:** APPROVED  
**Scope:** Zero-training diagnostic only

## Required amendments before formal execution

1. 修正延迟窗口语义。采用 `0 <= tick < active_ticks` 生效窗口，动作源为 `max(0, tick-delay_ticks)`，初始历史以本 episode 的原始 `u[0]` 填充。
2. 冻结实际关节索引、动作复制语义、最终执行控制目标及释放边界，增加精确动作源序列和 no-op 负对照测试。
3. 验证物理 substep 力与积分时间对齐、世界系外接触符号、全身动量守恒及 M0 golden 等价性。将累积正向冲量里程碑与实际支撑相位分开报告。
4. 验证原生训练奖励与离线积分一致性。分离干净完赛奖励偏好与跌倒附加项排序效应，不将离线重打分解释为 PPO 策略形成的因果证据。
5. 实现唯一候选原子冻结、复核池访问隔离及不可重复消费守卫。正式 confirm 前冻结输入、代码、门禁、候选及 screen 证据哈希。
6. 冻结计时口径、零方差处理、DNF、缺失数据、复核失败与 UNRESOLVED 原因码。

## Frozen experimental budget

- 8 intervention schedules.
- Screen: seeds 8–15.
- Confirm: seeds 16–39, one frozen candidate.
- Formal screen/confirm: maximum 136 episodes.
- Training: 0 steps.
- No additional parameter sweep.
- No current-limit rerun.
- No official submission or weight replacement.

## Acceptance

保留原提案 20 ms 工程门槛、配对双侧 95% Student t CI、后程非劣效界、全程时间改善及零前终点跌倒硬门。

开发池和复核池的样本量、选择规则与统计阈值不得根据观察结果进行修改。

通过仅代表 LOCAL_SIGNAL，不构成合法竞赛策略，不代表获得榜单收益或已证明具体动力学中介机制。

## Authorization

立即授权最小整改及 TDD 实现。

六项发射阻断项完成并有机器可读验收证据后，授权按照冻结方案执行 screen，以及符合条件时的一次 confirm。

不需要重新评审 E09 战役方向。若修改搜索空间、统计门槛、初始状态、比赛物理或训练配置，必须另行送审。

E09 原 P3/P4 合同保持未启动。所有已冻结及已发布工件保持不变。</WritingBlock>

---

## 六、我的最终研究判断

E09 这次真正值得投入的地方，是终于开始区分三个此前容易混为一谈的问题：

**机器人有没有更多力量、机器人有没有更有效地使用力量，以及机器人有没有在正确的时间使用力量。**

<grid columns={3} gap={2}>
  <grid-item>
    <box border radius="lg" padding={3} gap={2}>
      <icon name="zap" size="2xl" color="secondary"/>
      **力量上限**
      <caption>Force Capacity</caption>
      <divider/>
      <text color="secondary" size="sm">已测试旋钮关闭</text>
      <caption>电流限制、PWM 封顶</caption>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="lg" padding={3} gap={2}>
      <icon name="gauge" size="2xl" color="secondary"/>
      **力量效率**
      <caption>Force Utilization</caption>
      <divider/>
      <text color="warning" size="sm">尚待辨识</text>
      <caption>滑移、净冲量、抵消</caption>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="lg" padding={3} gap={2}>
      <icon name="timer" size="2xl" color="success"/>
      **力量时序**
      <caption>Force Timing</caption>
      <divider/>
      <text color="success" size="sm">本轮研究重点</text>
      <caption>支撑、转换、闭环恢复</caption>
    </box>
  </grid-item>
</grid>

前两个战役消耗了大量训练与评估资源，却没有突破首米 820 ms。本轮通过最多 136 个正式零训练 episode，有机会直接检验现有策略附近是否存在一种更有效的起步行为。

如果找到，即使只获得 20–40 ms，也具有很高的研究价值，因为它为下一阶段训练提供了一个真实存在、可重放、可证伪的动力学目标，而不是又一个未经验证的奖励设想。

如果找不到，同样有价值，但结论必须限定在当前干预网格内。

**最终决定：保留研究方向、实验预算和统计合同。批准最小整改，不批准原稿直接发射。六项阻断项完成后，按修订合同执行。**

---

<!-- message 2/2 -->

## R5｜执行就绪与最终发射裁决

<row align="center">
  <badge color="warning">REVISE</badge>
  <text color="secondary" size="sm">88/100 · 工程架构可保留，补齐发射阻断项</text>
</row>

### 5.1 Task 1：M0 回放与接触遥测

**架构批准，验收测试需要补强。**

非常赞同不另建回放引擎。DuckBench 此前已经积累了大量评估口径，增加第二条 replay path 会产生非常高的隐性维护与证据风险。

但必须注意物理 substep 中力、状态与积分时间的对应关系。

世界系全身动量守恒检查应使用：

\[
\Delta p_x=m(v_{{\rm CoM},x}^{end}
-v_{{\rm CoM},x}^{start})
\]

\[
J_{{\rm ext},x}
=\sum_k F_{{\rm ext},x,k}\Delta t_k
\]

\[
\epsilon_x=\Delta p_x-J_{{\rm ext},x}
\]

这里的外力必须覆盖所有影响整鸭水平动量的外部作用，而不只是足底接触力。

需要区分鸭子与环境接触、鸭子内部自接触，以及可能存在的其他外部作用力。内部自接触不能被重复计为整鸭外力。

建议至少在物理 substep 边界明确记录以下时间关系：

<card gap={2}>
  <title size="md">物理遥测采样合同</title>
  <svg viewBox="0 0 340 130" width="100%">
    <defs>
      <marker id="r5arr" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7Z" fill="#64748b"/></marker>
    </defs>
    <rect x="8" y="12" width="92" height="45" rx="6" fill="#64748b" fillOpacity=".1" stroke="#64748b"/>
    <text x="54" y="30" textAnchor="middle" fontSize="11" fontWeight="600" fill="currentColor">substep 前</text>
    <text x="54" y="45" textAnchor="middle" fontSize="10" fill="currentColor">pₓ(k)</text>
    <path d="M100 34 H123" stroke="#64748b" markerEnd="url(#r5arr)"/>
    <rect x="125" y="12" width="90" height="45" rx="6" fill="#d97706" fillOpacity=".1" stroke="#d97706"/>
    <text x="170" y="30" textAnchor="middle" fontSize="11" fontWeight="600" fill="currentColor">物理解算</text>
    <text x="170" y="45" textAnchor="middle" fontSize="10" fill="currentColor">Fₓ(k) · Δt</text>
    <path d="M215 34 H238" stroke="#64748b" markerEnd="url(#r5arr)"/>
    <rect x="240" y="12" width="92" height="45" rx="6" fill="#64748b" fillOpacity=".1" stroke="#64748b"/>
    <text x="286" y="30" textAnchor="middle" fontSize="11" fontWeight="600" fill="currentColor">substep 后</text>
    <text x="286" y="45" textAnchor="middle" fontSize="10" fill="currentColor">pₓ(k+1)</text>
    <path d="M54 57 V74 H286 V57 M170 57 V88" fill="none" stroke="#64748b"/>
    <rect x="55" y="89" width="230" height="31" rx="5" fill="#26966b" fillOpacity=".1" stroke="#26966b"/>
    <text x="170" y="108" textAnchor="middle" fontSize="11" fontWeight="600" fill="currentColor">动量变化与积分冲量交叉检查</text>
  </svg>
  <caption>这是采样语义要求，具体引擎中何时取得有效接触力，需要由源码及标定测试确认。</caption>
</card>

不能默认物理引擎 step 返回后的接触数据必然与刚才积分的力严格对应。这需要由执行端验证，尤其要防止读到上一 substep 缓存的接触力，或重新计算后不对应原积分的接触力。

原有动量残差门槛：

\[
|\epsilon_x|\leq
\max(0.02,\;0.10|\Delta p_x|)
\quad {\rm N\cdot s}
\]

本轮予以保留，但需要附带报告绝对残差、相对残差、总质量及正负冲量绝对量。若 0.02 N·s 的绝对容忍下限相对于实际动量变化过大，即使数值过门，也不能支持精细的冲量机制归因。

建议补充四项测试：

| 测试 | 验收目标 |
|---|---|
| `test_substep_force_time_alignment` | 检查力与积分区间对应关系 |
| `test_all_external_contacts_momentum` | 检查非足部外力及自接触排除 |
| `test_observer_does_not_mutate_state` | 证明观察器不会修改物理状态 |
| `test_metric_crossing_bracket` | 保持原首米口径及越线采样点 |

不只 seeds 8–9 的 golden fixture 需要一致，实际 screen 和 confirm 中的基线重放也应逐 seed 与可认证的历史 M0 基线结果对账。复核池的对账应在候选冻结后执行。

**Task 1：APPROVE_WITH_REQUIRED_FIXES。**

### 5.2 Task 2：离线奖励审计

总体方案合理，尤其认可直接复用 `train.reward_fn`，而不是复制一套容易发生漂移的奖励实现。

但离线 scorer 必须确保它与实际训练时传入奖励函数的 transition 状态完全等价。

特别是以下内容：终止时刻是 transition 前还是后、`fell` 的触发时刻、当前时间的计数方式、终止项是否已经积分、γ 的实际来源，以及终止后是否错误地产生额外 reward。

训练奖励积分：

\[
r_k=DT\sum_i w_i f_i(s_k,a_k,s_{k+1})
\]

折扣回报：

\[
G=\sum_{k=0}^{T-1}\gamma^k r_k
\]

从前置跌倒项中移除剩余时间分量时，只允许修改明确指定的奖励分项：

\[
r'_k=r_k+
w_{\rm time}\max(0,RACE_S-t_k)
\mathbf 1_{\rm fell}(k)
\]

上式成立的前提是源码中的分项符号和量纲与设计一致，不能仅凭公式外观确定实现正确。

本轮已有 −17 与 −2 的测试非常好，但还建议增加一个固定真实 transition 的线上/离线算术对账，确保不是仅让自制 fixture 与自制 scorer 相互印证。

| 新增测试 | 目的 |
|---|---|
| `test_native_reward_trace_parity` | 与原训练奖励调用逐项对账 |
| `test_terminal_counted_exactly_once` | 防止终止罚重复积分 |
| `test_fall_removal_clean_invariance` | 干净轨迹在备选奖励下必须保持不变 |
| `test_early_fall_removal_only_target_term` | 独立 time 项与其他分量保持原值 |

这里不需要新的训练，只需要构造或重放有效 transition。

若奖励诊断没有足够可比样本，可以报告奖励假设 UNRESOLVED，但不应该阻断本来有效的时序动力学诊断。反之，若 scorer 算术或身份绑定有误，则不得将其结果作为任何奖励机制证据。

**Task 2：APPROVE_WITH_REQUIRED_FIXES。**

### 5.3 Task 3：有界时序实验

实验网格不扩大。

| 因子 | 取值 |
|---|---|
| 干预腿 | left / right |
| 延迟 | 1 / 2 ticks |
| 窗口 | 10 / 20 ticks |
| 调度数量 | 8 |
| 开发 seed | 8–15 |
| 复核 seed | 16–39 |
| 复核候选数量 | 1 |

为了防止窗口实现错误，建议使用人工可辨认的动作序列进行精确 TDD，而不是仅检查动作“似乎发生了变化”。

例如原始动作源 tick 为：

```text
raw = [0, 1, 2, 3, 4, 5, 6, 7, ...]
```

设 delay=2、active=5，选中腿预期动作源为：

```text
applied = [0, 0, 0, 1, 2, 5, 6, 7, ...]
```

这是最小而有效的正对照。

还必须构造 active=10 与 active=20 的比较测试，使两个调度在 tick 10–19 具有可验证的语义差异。不能只测窗口前两个 tick。

对动作索引 `[0:5]` 与 `[9:14]`，除了引用源码行号外，还应在预检中输出实际关节映射，并断言两组分别包含 5 个对应腿关节，且与未选中输出无交集。当前我没有访问源码，因此不能独立确认这两个区间实际对应哪一条腿。

**Task 3：整改前 HOLD，整改后可执行。**

---

# 二、最终修订后的执行方案

## 6.1 冻结实验预算

<card gap={3}>
  <grid columns={2}>
    <grid-item>
      <caption>正式实验 episode 上限</caption>
      <title size="3xl" tabularNums={true}>136</title>
    </grid-item>
    <grid-item>
      <caption>新增训练步数</caption>
      <title size="3xl" color="success" tabularNums={true}>0</title>
    </grid-item>
  </grid>
  <divider/>
  {#each [{n:"历史三臂重放上限",v:24,c:"#64748b"},{n:"8 个时序干预 × 8 seeds",v:64,c:"#d69b36"},{n:"冻结候选与基线复核",v:48,c:"#438e82"}] as r}
    <row>
      <text size="sm">{r.n}</text>
      <spacer/>
      **{r.v}**
    </row>
  {/each}
  <box direction="row" gap={0} height={22} radius="md" clip={true}>
    <box width={`${24/136*100}%`} background="#64748b"/>
    <box width={`${64/136*100}%`} background="#d69b36"/>
    <box width={`${48/136*100}%`} background="#438e82"/>
  </box>
  <caption>136 为正式 screen/confirm 上限，不包含明确登记的 TDD、golden、静态支撑及其他仪器标定测试。合规缓存复用可减少实际重放次数。</caption>
</card>

不增加训练臂，不增加时序网格，不增加复核候选，也不要求重跑电流消融。

建议单独登记 preflight 测试的 episode 数量，防止借 TDD 名义开展额外的候选筛选。

## 6.2 修订后的执行顺序

<box gap={1}>
  {#each [{n:"P0 · SPEC FREEZE",t:"冻结语义与输入身份",d:"修复延迟公式、冻结 seed 集、统计规则、奖励口径、候选选择器及复核状态机。",c:"#d97706"},{n:"P1 · INSTRUMENTATION",t:"Task 1 回放仪器验收",d:"接触力符号、substep 对齐、全身动量守恒、golden 无漂移。",c:"#64748b"},{n:"P2 · REWARD PROBE",t:"Task 2 奖励算术验收",d:"线上离线一致、终止项只计一次、干净轨迹备选奖励不变。",c:"#64748b"},{n:"P3 · FILTER PREFLIGHT",t:"Task 3 干预接线验收",d:"精确 tick 序列、动作映射、no-op、最终控制目标、释放边界。",c:"#64748b"},{n:"P4 · SCREEN",t:"8–15 开发池",d:"历史三臂与 8 个调度。若无合格候选，直接结束。",c:"#64748b"},{n:"P5 · FREEZE",t:"冻结唯一候选",d:"选择规则机械执行，持久化所有哈希及复核消费锁。",c:"#d97706"},{n:"P6 · CONFIRM",t:"16–39 复核池",d:"基线与候选各 24 个 episode，不允许替换候选。",c:"#64748b"},{n:"P7 · CLOSEOUT",t:"证据收口及机制裁决",d:"LOCAL_SIGNAL / NO_SIGNAL / CONFIRM_FAIL / UNRESOLVED，不提交权重。",c:"#26966b"}] as r,i}
    <row align="start" gap={3}>
      <col align="center" width="28px" gap={1}>
        <box background={r.c} radius="full" size="25px" align="center" justify="center">
          <text color="#ffffff" weight="medium" size="xs">{i}</text>
        </box>
        {#if i<7}<box height={46} width="2px" background="surface-tertiary"/>{/if}
      </col>
      <box flex={1} gap={1} padding={{bottom:3}}>
        <caption>{r.n}</caption>
        **{r.t}**
        <text color="secondary" size="sm">{r.d}</text>
      </box>
    </row>
  {/each}
</box>

这里的 P0–P7 仅代表本次零训练诊断内部执行步骤，不替换 E09 原战役的 P3/P4 阶段定义。

## 6.3 最小发射清单

以下六项为最终发射阻断项，全部通过才允许进入正式 screen。

{@body const items=[["BLK-01","延迟干预定义修正","负索引、active 窗口、初始填充、精确源 tick、释放边界。"],["BLK-02","实际执行动作取证","非 no-op、腿部索引验证、最终执行目标、未选中关节不被过滤器修改。"],["BLK-03","M0 与遥测预检","golden 一致、substep 时间对齐、外力符号和全身动量守卫。"],["BLK-04","奖励积分预检","原生 reward 对账、DT/γ 正确、终止项及单一 fall 分量隔离。"],["BLK-05","候选冻结及复核隔离","复核池不参与选择、原子消费锁、拒绝替换和重刷。"],["BLK-06","判决规则冻结","计时口径、零方差、DNF、缺失数据、FAIL 与 UNRESOLVED 原因码。"]]}
{@body const [done,setDone]=DIL.useState([false,false,false,false,false,false])}
<card gap={3}>
  <row align="center">
    <col flex={1} gap={1}>
      <caption>发射前检查清单</caption>
      <title size="2xl" tabularNums={true}>{done.filter(Boolean).length}/6</title>
    </col>
    <title size="lg" color={done.every(Boolean)?"success":"warning"}>{done.every(Boolean)?"READY":"HOLD"}</title>
  </row>
  <box height={7} radius="full" background="surface-tertiary">
    <box height={7} radius="full" background="#26966b" width={`${done.filter(Boolean).length/6*100}%`}/>
  </box>
  {#each items as item,i}
    <checkbox checked={done[i]} onChange={v=>setDone(old=>old.map((x,j)=>j===i?v:x))}>
      <box gap={1}>
        **{item[0]} · {item[1]}**
        <caption>{item[2]}</caption>
      </box>
    </checkbox>
  {/each}
  <divider/>
  <button block variant="outline" onClick={()=>GenUI.copy(items.map((x,i)=>`${done[i]?"[PASS]":"[PENDING]"} ${x[0]} ${x[1]} — ${x[2]}`).join("\n"))}><icon name="copy" size="sm"/> 复制发射检查清单</button>
  <caption>此清单供执行端登记验收进度；手动勾选不代表已经完成独立证据验证。</caption>
</card>

---

# 三、预期实验结果与后续研究决策

这次实验最大的价值不只是能否提速 20 ms，而是可以把下一阶段的研究路径分开。

<card gap={2}>
  <svg viewBox="0 0 340 420" width="100%">
    <defs>
      <marker id="e09farr" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7Z" fill="#64748b"/></marker>
    </defs>
    <rect x="78" y="5" width="184" height="35" rx="6" fill="#64748b" fillOpacity=".1" stroke="#64748b"/>
    <text x="170" y="27" textAnchor="middle" fontSize="12" fontWeight="600" fill="currentColor">E09 零训练时序实验</text>
    <path d="M170 40 V54" stroke="#64748b" markerEnd="url(#e09farr)"/>
    <path d="M170 55 L253 89 L170 123 L87 89 Z" fill="#64748b" fillOpacity=".06" stroke="#64748b"/>
    <text x="170" y="86" fontSize="11" textAnchor="middle" fill="currentColor">首米获得可信</text>
    <text x="170" y="101" fontSize="11" textAnchor="middle" fill="currentColor">提速信号？</text>
    <path d="M87 89 H48 V134" fill="none" stroke="#64748b" markerEnd="url(#e09farr)"/>
    <text x="60" y="82" fontSize="10" fill="currentColor">否</text>
    <rect x="5" y="137" width="113" height="69" rx="6" fill="#64748b" fillOpacity=".08" stroke="#64748b"/>
    <text x="61.5" y="155" fontSize="11" fontWeight="600" textAnchor="middle" fill="currentColor">网格无信号</text>
    <text x="61.5" y="173" fontSize="10" textAnchor="middle" fill="currentColor">关闭本轮搜索</text>
    <text x="61.5" y="189" fontSize="10" textAnchor="middle" fill="currentColor">不宣称物理极限</text>
    <path d="M170 123 V140" stroke="#64748b" markerEnd="url(#e09farr)"/>
    <text x="179" y="134" fontSize="10" fill="currentColor">是</text>
    <path d="M223 141 L320 180 L223 219 L126 180 Z" fill="#64748b" fillOpacity=".06" stroke="#64748b"/>
    <path d="M170 140 H223" fill="none" stroke="#64748b"/>
    <text x="223" y="177" fontSize="11" textAnchor="middle" fill="currentColor">后程与稳定性</text>
    <text x="223" y="192" fontSize="11" textAnchor="middle" fill="currentColor">同时通过？</text>
    <path d="M126 180 H122 V235 H81 V250" fill="none" stroke="#64748b" markerEnd="url(#e09farr)"/>
    <text x="110" y="229" fontSize="10" fill="currentColor">否</text>
    <rect x="5" y="253" width="151" height="69" rx="6" fill="#d97706" fillOpacity=".08" stroke="#d97706"/>
    <text x="80.5" y="272" fontSize="11" fontWeight="600" textAnchor="middle" fill="currentColor">起步与后程耦合</text>
    <text x="80.5" y="290" fontSize="10" textAnchor="middle" fill="currentColor">保留释放状态证据</text>
    <text x="80.5" y="307" fontSize="10" textAnchor="middle" fill="currentColor">另审策略交接假设</text>
    <path d="M223 219 V250" stroke="#64748b" markerEnd="url(#e09farr)"/>
    <text x="232" y="239" fontSize="10" fill="currentColor">是</text>
    <rect x="172" y="253" width="163" height="69" rx="6" fill="#26966b" fillOpacity=".09" stroke="#26966b"/>
    <text x="253.5" y="272" fontSize="12" fontWeight="600" textAnchor="middle" fill="#26966b">LOCAL_SIGNAL</text>
    <text x="253.5" y="290" fontSize="10" textAnchor="middle" fill="currentColor">存在可利用的局部干预</text>
    <text x="253.5" y="307" fontSize="10" textAnchor="middle" fill="currentColor">继续核验动力学中介</text>
    <path d="M253.5 322 V341" stroke="#64748b" markerEnd="url(#e09farr)"/>
    <rect x="172" y="344" width="163" height="61" rx="6" fill="#64748b" fillOpacity=".07" stroke="#64748b"/>
    <text x="253.5" y="362" fontSize="11" fontWeight="600" textAnchor="middle" fill="currentColor">合法策略转化</text>
    <text x="253.5" y="379" fontSize="10" textAnchor="middle" fill="currentColor">独立训练与新留出</text>
    <text x="253.5" y="394" fontSize="10" textAnchor="middle" fill="currentColor">另立合同、另行审批</text>
  </svg>
  <caption>示意研究决策路径。仪器或数据异常单独进入 UNRESOLVED；任何路径均不自动启动训练或官方提交。</caption>
</card>

## 7.1 结果解释矩阵

| 实验结果 | 科学结论 | 后续研究优先级 |
|---|---|---|
| 首米改善，净推进增加，支撑相位改变，全程过门 | 支持起步时序与有效推进机制 | 最高 |
| 首米改善，全程过门，但支撑相位没有明显改变 | 动作时序干预有效，中介机制未识别 | 高，先解释 |
| 首米改善，但释放后反复失稳 | 存在局部快速起步轨迹，原策略恢复存在问题 | 条件式研究起步策略与交接 |
| 正向冲量增加，负向冲量同步增加 | 推进利用效率未有效改善 | 研究接触力方向与抵消机制 |
| 全部调度有效执行，但首米无改善 | 当前单腿延迟网格不支持提速假设 | 关闭本轮网格 |
| 奖励排序反转，但动作干预无收益 | 发现奖励项对采样轨迹偏好的影响 | 另行评审奖励因果实验 |
| 证据不完整 | 无法形成有效判决 | 只整改证据缺口 |

不建议在本次实验之前确定究竟下一步应该采用阶段化 reward、课程学习、历史观测网络还是起步专用策略。这些都是手段，不是当前已经证明的机制。

---

# 四、五轮最终裁决汇总

| 轮次 | 审查内容 | 评分 | 裁决 |
|---|---|---:|---|
| R1 | 证据链与结构性假设 | 91 | <text color="warning" weight="medium">REVISE</text> |
| R2 | 干预方法与因果识别 | 82 | <text color="warning" weight="medium">REVISE</text> |
| R3 | 统计及样本门禁 | 93 | <text color="success" weight="medium">APPROVE</text> |
| R4 | 对抗性与防作弊 | 91 | <text color="warning" weight="medium">REVISE</text> |
| R5 | 工程执行就绪度 | 88 | <text color="warning" weight="medium">REVISE</text> |
| **综合** | **E09 零训练诊断设计** | **89** | **REVISE** |

<card gap={3}>
  <title size="lg">最终发射裁决</title>
  <row>
    <text>E09 战役研究方向</text>
    <spacer/>
    <text color="success" weight="medium">GO</text>
  </row>
  <divider/>
  <row>
    <text>最小整改与 TDD 实现</text>
    <spacer/>
    <text color="success" weight="medium">GO</text>
  </row>
  <row>
    <text>当前原稿正式实验</text>
    <spacer/>
    <text color="danger" weight="medium">NO-GO</text>
  </row>
  <row>
    <text>六项阻断项通过后的实验</text>
    <spacer/>
    <text color="success" weight="medium">CONDITIONAL GO</text>
  </row>
  <divider/>
  <row>
    <text>新增训练</text>
    <spacer/>
    <text color="danger" weight="medium">NO-GO</text>
  </row>
  <row>
    <text>权重替换、官方提交与发布</text>
    <spacer/>
    <text color="danger" weight="medium">NO-GO</text>
  </row>
</card>

## 五、可直接下发的执行裁决

<WritingBlock id="73921" variant="document"># E09-LAUNCH-TIMING — R5 REVIEW VERDICT

**Decision:** REVISE / CONDITIONAL EXECUTION GO  
**Engineering score:** 89/100  
**Campaign direction:** APPROVED  
**Scope:** Zero-training diagnostic only

## Required amendments before formal execution

1. 修正延迟窗口语义。采用 `0 <= tick < active_ticks` 生效窗口，动作源为 `max(0, tick-delay_ticks)`，初始历史以本 episode 的原始 `u[0]` 填充。
2. 冻结实际关节索引、动作复制语义、最终执行控制目标及释放边界，增加精确动作源序列和 no-op 负对照测试。
3. 验证物理 substep 力与积分时间对齐、世界系外接触符号、全身动量守恒及 M0 golden 等价性。将累积正向冲量里程碑与实际支撑相位分开报告。
4. 验证原生训练奖励与离线积分一致性。分离干净完赛奖励偏好与跌倒附加项排序效应，不将离线重打分解释为 PPO 策略形成的因果证据。
5. 实现唯一候选原子冻结、复核池访问隔离及不可重复消费守卫。正式 confirm 前冻结输入、代码、门禁、候选及 screen 证据哈希。
6. 冻结计时口径、零方差处理、DNF、缺失数据、复核失败与 UNRESOLVED 原因码。

## Frozen experimental budget

- 8 intervention schedules.
- Screen: seeds 8–15.
- Confirm: seeds 16–39, one frozen candidate.
- Formal screen/confirm: maximum 136 episodes.
- Training: 0 steps.
- No additional parameter sweep.
- No current-limit rerun.
- No official submission or weight replacement.

## Acceptance

保留原提案 20 ms 工程门槛、配对双侧 95% Student t CI、后程非劣效界、全程时间改善及零前终点跌倒硬门。

开发池和复核池的样本量、选择规则与统计阈值不得根据观察结果进行修改。

通过仅代表 LOCAL_SIGNAL，不构成合法竞赛策略，不代表获得榜单收益或已证明具体动力学中介机制。

## Authorization

立即授权最小整改及 TDD 实现。

六项发射阻断项完成并有机器可读验收证据后，授权按照冻结方案执行 screen，以及符合条件时的一次 confirm。

不需要重新评审 E09 战役方向。若修改搜索空间、统计门槛、初始状态、比赛物理或训练配置，必须另行送审。

E09 原 P3/P4 合同保持未启动。所有已冻结及已发布工件保持不变。</WritingBlock>

---

## 六、我的最终研究判断

E09 这次真正值得投入的地方，是终于开始区分三个此前容易混为一谈的问题：

**机器人有没有更多力量、机器人有没有更有效地使用力量，以及机器人有没有在正确的时间使用力量。**

<grid columns={3} gap={2}>
  <grid-item>
    <box border radius="lg" padding={3} gap={2}>
      <icon name="zap" size="2xl" color="secondary"/>
      **力量上限**
      <caption>Force Capacity</caption>
      <divider/>
      <text color="secondary" size="sm">已测试旋钮关闭</text>
      <caption>电流限制、PWM 封顶</caption>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="lg" padding={3} gap={2}>
      <icon name="gauge" size="2xl" color="secondary"/>
      **力量效率**
      <caption>Force Utilization</caption>
      <divider/>
      <text color="warning" size="sm">尚待辨识</text>
      <caption>滑移、净冲量、抵消</caption>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="lg" padding={3} gap={2}>
      <icon name="timer" size="2xl" color="success"/>
      **力量时序**
      <caption>Force Timing</caption>
      <divider/>
      <text color="success" size="sm">本轮研究重点</text>
      <caption>支撑、转换、闭环恢复</caption>
    </box>
  </grid-item>
</grid>

前两个战役消耗了大量训练与评估资源，却没有突破首米 820 ms。本轮通过最多 136 个正式零训练 episode，有机会直接检验现有策略附近是否存在一种更有效的起步行为。

如果找到，即使只获得 20–40 ms，也具有很高的研究价值，因为它为下一阶段训练提供了一个真实存在、可重放、可证伪的动力学目标，而不是又一个未经验证的奖励设想。

如果找不到，同样有价值，但结论必须限定在当前干预网格内。

**最终决定：保留研究方向、实验预算和统计合同。批准最小整改，不批准原稿直接发射。六项阻断项完成后，按修订合同执行。**