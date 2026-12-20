SUMO-R5-CLOSE-1

# DuckBench Sumo HE · R5 收口裁决

**总裁决：CLOSE_WITH_OPEN_HYPOTHESIS。**

本轮实验正式收口，不进入 FINAL，不提交新 entry，不启动追加训练。保留现役 ba60，维持训练 HOLD。

但对咨询包中的研究结论需要作一项实质性修订：

> 「raw host 是否有益，本轮未被问到」应改为「本轮已经实际检验 raw host 配方，观察到明显不利的描述性结果，但由于预注册完整性条件未满足，正式研究判据不可裁决。」

**NOT_EVALUABLE 不等于没有获得信息。** 它限制的是正式研究结论的签发，而不是要求我们忽略已经观察到的实验结果。

本次收口依据你提供的实测读数及此前冻结合同进行独立算术复核与研究解释；未直接读取此次仓内原始比赛工件、完整 RESULT 文件及 SOP 原文，因此不将其表述为逐轮原始数据审计。

---

## 一、本轮事实（Facts）

### 1.1 训练执行：完成，但等墙钟不等于等训练量

| 指标 | CTRL | R1 |
|---|---:|---:|
| 宿主 | walk-stand | raw |
| Seed | 1201 | 1201 |
| Backend | MLX | MLX |
| Train seconds | 3,601.5 | 3,602.3 |
| Steps | 28,516,352 | 24,076,288 |
| 平均 SPS | 7,918 | 6,684 |
| Backend fallback | 无 | 无 |
| 停止原因 | minutes | minutes |

<card gap={3}>
  <title>相同墙钟预算下的实际训练量</title>
  <caption>单位：百万 steps</caption>
  {#each [{n:"CTRL",v:28.516352,c:"#6488B2"},{n:"R1",v:24.076288,c:"#C48B47"}] as a}
    <box gap={1}>
      <row align="center">
        **{a.n}**
        <spacer/>
        <text weight="medium" tabularNums>{a.v.toFixed(2)} M</text>
      </row>
      <box height={23} background="surface-tertiary" radius="sm" clip>
        <box height={23} width={`${a.v/28.516352*100}%`} background={a.c} radius="sm"/>
      </box>
    </box>
  {/each}
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>R1 少训练</caption>
      <title size="2xl">4,440,064</title>
      <caption>steps</caption>
    </grid-item>
    <grid-item>
      <caption>相对 CTRL</caption>
      <title size="2xl" color="warning">−15.57%</title>
      <caption>实际训练步数</caption>
    </grid-item>
  </grid>
</card>

这是咨询包中遗漏的一个重要解释变量。

A2_FIXED_WALL_CLOCK 的设计没有被违反。相反，吞吐量差异本来就是固定资源预算下完整工程配方性能的一部分。

但必须区分：

- **工程问题：** 同样60分钟预算，哪种配方交付的策略更好？可以比较。
- **机制问题：** 相同优化步数下，raw 宿主是否具有更高的策略表达能力？本轮无法识别。

不能把训练步数差异从工程结果中扣除，也不能忽略它对机制归因的影响。

### 1.2 SELECTION 得分复核

四组 W-L-D 与 half-points 算术全部成立。

| 面板 | 策略 | W-L-D | hp / 144 | 得分率 |
|---|---|---|---:|---:|
| camper | CTRL | 50-13-9 | 109 | 75.69% |
| camper | R1 | 26-21-25 | 77 | 53.47% |
| camper | ba60 | — | 97 | 67.36% |
| hard | CTRL | 57-12-3 | 117 | 81.25% |
| hard | R1 | 41-19-12 | 94 | 65.28% |
| hard | ba60 | — | 117 | 81.25% |

<card gap={3}>
  <title>SELECTION · 两臂与现役基线</title>
  <caption>得分率，虚线为冻结绝对准入门槛</caption>
  <row align="center" wrap="wrap" gap={3}>
    {#each [{n:"CTRL",c:"#6488B2"},{n:"R1",c:"#C48B47"},{n:"ba60",c:"#939BA5"}] as l}
      <row align="center" gap={1}><box size="10px" radius="sm" background={l.c}/><caption>{l.n}</caption></row>
    {/each}
  </row>
  <svg viewBox="0 0 340 243" width="100%">
    {#each [0,25,50,75,100] as v}
      <line x1={48+2.72*v} x2={48+2.72*v} y1="28" y2="220" stroke="currentColor" strokeOpacity=".09"/>
      <text x={48+2.72*v} y="238" fontSize="10" fill="currentColor" opacity=".6" textAnchor="middle">{v}%</text>
    {/each}
    {#each [{n:"camper",y:29,a:[109,77,97],g:113},{n:"hard",y:135,a:[117,94,117],g:121}] as p}
      <text x="4" y={p.y-13} fontSize="12" fontWeight="600" fill="currentColor">{p.n}</text>
      <text x={48+272*p.g/144} y={p.y-13} fontSize="10" textAnchor="middle" fill="#B47E36">{(p.g/144*100).toFixed(2)}%</text>
      {#each p.a as v,i}
        <text x="41" y={p.y+i*26+13} textAnchor="end" fontSize="10" fill="currentColor">{["CTRL","R1","ba60"][i]}</text>
        <rect x="48" y={p.y+i*26} width={272*v/144} height="18" rx="3" fill={["#6488B2","#C48B47","#939BA5"][i]}/>
        <text x={53+272*v/144} y={p.y+i*26+13} fontSize="10.5" fill="currentColor">{v}</text>
      {/each}
      <line x1={48+272*p.g/144} x2={48+272*p.g/144} y1={p.y-5} y2={p.y+74} stroke="#B47E36" strokeDasharray="4 3" strokeWidth="1.5"/>
    {/each}
  </svg>
  <caption>柱末数字为 hp。hard 存在完整性异常，仅作描述性展示。</caption>
</card>

### 1.3 实际效应量比是否过门更值得保留

| 差值 | camper | hard |
|---|---:|---:|
| CTRL − ba60 | +12 hp | 0 hp |
| R1 − ba60 | −20 hp | −23 hp |
| R1 − CTRL | **−32 hp** | **−23 hp** |
| R1 − CTRL 得分率 | **−22.22 pp** | **−15.97 pp** |
| CTRL 距绝对门槛 | −4 hp | −4 hp |
| R1 距绝对门槛 | −36 hp | −27 hp |

hard 差值同样只作描述性统计，不作为有效研究检验。

这组结果说明，CTRL 与 R1 不是两个同样接近门槛的失败方案。两者具有明显不同的后续研究价值。

---

## 二、预注册判据对照（Preregistered criteria）

### 2.1 部署判据与研究判据必须分开签发

| 判据 | CTRL.final | R1.final | 收口处理 |
|---|---|---|---|
| G1 camper | 109 < 113 | 77 < 113 | FAIL |
| G2 hard 数值门 | 117 < 121 | 94 < 121 | 数值未达标 |
| G3 vs ba60 | 未提供 | 未提供 | 不独立判定 |
| G4 falls | 基线数据不足 | 基线数据不足 | 不独立判定 |
| G5 timeout | 资料不足 | 资料不足 | 不独立判定 |
| hard 完整性 | 3 anomalies | 1 anomaly | INVALID |
| final+TS-best 双绿 | 不可能 | 不可能 | NOT_ELIGIBLE |
| 研究配对 | 异常 | 异常 | NOT_EVALUABLE |

这里建议将咨询包的 G2 表述再精确一点：**原始 hp 数值未达标，同时面板完整性不成立。**

不能因为数值本来就不够而吞掉 INVALID，也不能因为 INVALID 而忽略原始得分已经低于门槛。

### 2.2 无入选臂是确定性结论

即使暂时完全不使用 hard 面板，结论依然成立。

<card gap={2}>
  <svg viewBox="0 0 340 240" width="100%">
    {#each [{x:7,n:"CTRL.final",v:"109 / 144"},{x:183,n:"R1.final",v:"77 / 144"}] as a}
      <rect x={a.x} y="5" width="150" height="51" rx="7" stroke="#8C99A5" fill="#8C99A5" fillOpacity=".06"/>
      <text x={a.x+75} y="24" fontSize="12" fontWeight="600" textAnchor="middle" fill="currentColor">{a.n}</text>
      <text x={a.x+75} y="43" fontSize="13" textAnchor="middle" fill="currentColor">{a.v}</text>
      <path d={`M${a.x+75} 56 V73 m-4 -5 l4 5 l4 -5`} stroke="#999" fill="none"/>
      <rect x={a.x} y="75" width="150" height="36" rx="6" stroke="#C65750" fill="#C65750" fillOpacity=".07"/>
      <text x={a.x+75} y="97" fontSize="12" fontWeight="600" textAnchor="middle" fill="#C65750">G1 FAIL</text>
    {/each}
    <path d="M82 111 V126 H258 V111 M170 126 V142 M166 137 L170 142 L174 137" fill="none" stroke="#999"/>
    <rect x="55" y="144" width="230" height="35" rx="6" stroke="#89929C" fill="#89929C" fillOpacity=".06"/>
    <text x="170" y="166" fontSize="12" fontWeight="600" fill="currentColor" textAnchor="middle">candidate_set = []</text>
    <path d="M170 179 V197 M166 192 L170 197 L174 192" fill="none" stroke="#999"/>
    <rect x="38" y="199" width="264" height="35" rx="6" stroke="#31966C" fill="#31966C" fillOpacity=".06"/>
    <text x="170" y="221" fontSize="12" fontWeight="600" fill="#31966C" textAnchor="middle">FINAL UNOPENED · 不提交</text>
  </svg>
  <caption>仅凭两个 final 的 G1 失败，即已足够确定不存在 eligible arm，无需 TS-best 或 hard 补救。</caption>
</card>

因此，以下结论可以无条件维持在本轮冻结合同范围内：

- `selected=null` 正确。
- `candidate_set=[]` 正确。
- FINAL 不开启正确。
- 不替换现役 entry 正确。
- 不需要修复 hard 后重新执行 SELECTION 来决定本轮是否提交。

最后一点非常重要。**异常调查有研究价值，但已经没有改变本轮部署决策的必要性。**

### 2.3 研究判据

冻结合同明确规定：

```text
pair invalid
→ NOT_EVALUABLE
```

不能事后因为 camper 结果明显、hard 两臂方向一致，便豁免该规则。

因此维持：

```text
G_research_CTRL_vs_R1 = NOT_EVALUABLE

camper diagnostic = MIXED_OR_DEGRADED
hard diagnostic   = INVALID
```

禁止将研究裁决升级为 `CONFIRM` 或 `FALSIFY`。

---

## 三、对既有结论的影响（Impact）

建议将历史知识库中的结论分为以下七项，而不是统一记为「未获得结论」。

| 命题 | 收口裁决 | 含义 |
|---|---|---|
| 本轮候选满足部署合同 | **FALSIFY** | 两臂 final 均未通过 G1 |
| 本轮不提交、保留 ba60 | **CONFIRM** | 冻结决策表正确执行 |
| 固定60分钟 raw 配方显示工程优势 | **REVISE** | 本轮描述性证据明显不支持 |
| raw 宿主具有因果上的策略优势 | **INCONCLUSIVE** | 配对完整性失败，且单 seed |
| raw 可以降低 camper 摔倒次数 | **INCONCLUSIVE** | 本轮观察到下降，尚未证明可重复 |
| camper 历史瓶颈已经解决 | **FALSIFY**（限本轮达标主张） | 两臂均未达到冻结目标 |
| camper 接触与回中机制解释 | **OPEN** | 缺少机制诊断证据 |

K76/K77 保持原有历史结论，不追溯修改。

### 3.1 CTRL 是值得保留的正向信号

CTRL 对 camper 相比 ba60：

\[
109-97=12\ \mathrm{hp}
\]

即得分率提高 **8.33 个百分点**。

hard 原始得分持平，但存在完整性异常。

这说明重新训练 walk-stand 配方本身，至少在此次 camper 面板中产生了值得调查的改善信号。

但不允许写成：

> CTRL 已经稳定优于 ba60，只是准入阈值设置过高。

因为仍然缺少多训练 seed、有效 hard 结果、配对不确定性分析以及 FINAL 验证。

### 3.2 R1 最重要的新发现：少摔不等于更能赢

<card gap={3}>
  <title>Camper · 稳定性与比赛得分发生背离</title>
  <grid columns={2}>
    <grid-item>
      <caption>每轮摔倒次数</caption>
      <title size="2xl" color="success">−53.85%</title>
      <caption>13 次 → 6 次</caption>
    </grid-item>
    <grid-item>
      <caption>比赛得分率</caption>
      <title size="2xl" color="danger">−22.22 pp</title>
      <caption>75.69% → 53.47%</caption>
    </grid-item>
  </grid>
  <divider/>
  <row align="center" gap={3}>
    {#each [{n:"胜",c:"#31966C"},{n:"负",c:"#CA625A"},{n:"平",c:"#A0A9B5"}] as a}
      <row align="center" gap={1}><box size="10px" radius="sm" background={a.c}/><caption>{a.n}</caption></row>
    {/each}
  </row>
  {#each [{n:"CTRL",v:[50,13,9]},{n:"R1",v:[26,21,25]}] as a}
    <box gap={1}>
      <text weight="medium" size="sm">{a.n}</text>
      <box direction="row" height={32} radius="sm" clip gap={0}>
        {#each a.v as v,i}
          <box width={`${v/72*100}%`} background={["#31966C","#CA625A","#A0A9B5"][i]} justify="center" align="center">
            <text color="#FFFFFF" weight="medium" size="sm">{v}</text>
          </box>
        {/each}
      </box>
    </box>
  {/each}
  <caption>均为72轮。摔倒次数是事件计数，不能直接当作发生摔倒的轮次比例。</caption>
</card>

camper 面板中，R1 相比 CTRL：

| 指标 | 变化 |
|---|---:|
| 胜轮 | −24 |
| 负轮 | +8 |
| 平轮 | +16 |
| 摔倒次数 | −7 |
| hp | −32 |

从聚合得分恒等式来看：

\[
\Delta hp=2\times(-24)+16=-32
\]

这是一个很有研究价值的信号。

**R1 在 camper 上表现出了更少摔倒、更多平局、更少胜利的组合。**

这与“策略可能更加保守、主动推进不足或争夺中心能力不足”的机制假设相容，但尚不能区分这些解释，更不能直接宣称已经证明 R1 在消极避战。

这里也不能将聚合变化解释为具体24场胜局逐一变成其他结果，必须使用相同 seed × side 的配对转移矩阵才能做这种判断。

---

## 四、未解释残余与遗漏的混杂（Open issues）

我认为本轮应保留以下六项，其中前三项优先级最高。

### OPEN-01：raw push 的有效前进指令差异

这是本轮最值得优先追查的机制假设。

此前 R3 已经确认，程序中的静态参数与不同宿主实际接收到的指令并不完全相同。

| 节点 | CTRL | R1 |
|---|---|---|
| push 静态 `params.vx` | 0.19 | 0.19 |
| push 动态 `feed.vx` | 未显式提供 | 未显式提供 |
| 有效 push `vx` | 0.19 | 0 |
| push `wz` | 动态 | 动态 |

因此，R1 不仅改变了宿主，也改变了策略在关键 push 状态下实际获得的前进指令条件。

<card gap={2}>
  <title>待验证的机制解释</title>
  <svg viewBox="0 0 340 235" width="100%">
    <rect x="42" y="4" width="256" height="37" rx="6" stroke="#6488B2" fill="#6488B2" fillOpacity=".08"/>
    <text x="170" y="27" fontSize="12" fontWeight="600" fill="currentColor" textAnchor="middle">raw push 有效 vx = 0</text>
    <path d="M170 41 V58 M166 53 L170 58 L174 53" stroke="#929292" fill="none" strokeDasharray="3 3"/>
    <rect x="42" y="60" width="256" height="37" rx="6" stroke="#B98B42" strokeDasharray="4 3" fill="#B98B42" fillOpacity=".05"/>
    <text x="170" y="83" fontSize="11.5" textAnchor="middle" fill="currentColor">主动推进或接触施压不足？</text>
    <path d="M170 97 V113 H84 V130 M170 113 H256 V130" fill="none" stroke="#929292" strokeDasharray="4 3"/>
    <rect x="6" y="131" width="156" height="37" rx="6" stroke="#B98B42" strokeDasharray="4 3" fill="#B98B42" fillOpacity=".05"/>
    <rect x="178" y="131" width="156" height="37" rx="6" stroke="#B98B42" strokeDasharray="4 3" fill="#B98B42" fillOpacity=".05"/>
    <text x="84" y="154" fontSize="11" fill="currentColor" textAnchor="middle">风险接触减少？</text>
    <text x="256" y="154" fontSize="11" fill="currentColor" textAnchor="middle">争胜能力下降？</text>
    <path d="M84 168 V188 M80 183 L84 188 L88 183 M256 168 V188 M252 183 L256 188 L260 183" stroke="#929292" fill="none" strokeDasharray="4 3"/>
    <rect x="6" y="190" width="156" height="38" rx="6" stroke="#31966C" fill="#31966C" fillOpacity=".06"/>
    <rect x="178" y="190" width="156" height="38" rx="6" stroke="#CA625A" fill="#CA625A" fillOpacity=".06"/>
    <text x="84" y="213" fontSize="11.5" fontWeight="600" textAnchor="middle" fill="#31966C">实测：摔倒 −7 次</text>
    <text x="256" y="213" fontSize="11.5" fontWeight="600" textAnchor="middle" fill="#CA625A">实测：胜轮 −24</text>
  </svg>
  <caption>顶部为此前已识别的指令差异，底部为本轮观察结果。虚线及中间节点为未经验证的因果假设。</caption>
</card>

但 `vx=0` 不代表机器人实际物理速度必然为0。raw 策略仍可能通过学习产生向前运动。

应保留的假设是：

> 关键接触状态下缺失显式前进条件，可能改变了 raw 策略学习到的推进、稳定性和争胜行为之间的权衡。

不能写成已经证明的根因。

### OPEN-02：hard anomalies 究竟是比赛异常，还是验证合同过严？

本轮4条异常都属于：

```text
non-timeout at t >= 19.5
reason = red_zone
```

必须认真区分两个命题：

\[
reason=timeout\Rightarrow t\geq19.5
\]

与

\[
t\geq19.5\Rightarrow reason=timeout
\]

二者并不等价。

如果官方规则允许比赛在最后0.5秒内因 red_zone 正常结束，则第二条并不成立。

尤其既有规则包含15–20秒的场地收缩机制，末段出现 red_zone 在逻辑上并不意外。

因此，这4条异常可能反映：

- 官方确实产生了违反预期的终局记录；
- CLI 终局时间与判定时刻的表达存在差异；
- 当前冻结完整性校验包含过强的反向蕴含。

**保持本轮 INVALID 和 NOT_EVALUABLE 不变，但将验证合同是否过严登记为 OPEN。**

下一轮前应以官方规则及实际终局实现为依据核对，不得事后删除这4条异常并重签本轮研究结论。

另需纠正咨询包中的归属：3条属于 CTRL.hard，1条属于 R1.hard，并非 R1.hard 出现3条。

### OPEN-03：异常编号与正式 SELECTION seed 范围不一致

这是咨询包中需要立即核对的一处数据语义问题。

正式 SELECTION 的 seed 范围为132–167，但所报异常编号是：

```text
CTRL: 39 / 41 / 48
R1:   28
```

这些数字均不在正式 seed 范围内。

它们很可能是 episode ordinal、结果列表位置或其他局部编号，而不是实际 seed。

收口档案不得继续未经核验地称为 seed。建议从已有记录补出：

```text
arm
checkpoint
panel
episode_ordinal
actual_seed
swapped
official_reason
end.t
```

若只是 ordinal 误称，修正文档即可；若实际运行 seed 确实超出132–167，则属于更严重的池身份偏差，必须单独登记，相关面板的描述性解释也需要重新限定。

这项核对只需要读取现有工件，不需要重新模拟。

### OPEN-04：训练吞吐量与学习成熟度

R1 少了444万训练步数，是客观存在的差异。

尚不能排除：

- 相同墙钟下 raw 需要更多学习步数才能稳定；
- 两套宿主的每步训练开销不同；
- 串行运行顺序造成机器热状态或资源差异；
- 不同有效指令条件造成学习难度不同。

不能据此推断额外补训15.57%就能恢复性能，更不能直接追加训练。

### OPEN-05：R5-DEV-02 的 SELECTION 预暴露

140–141 两个 seed、4轮探针意味着正式 SELECTION 已不是严格意义上的完全未暴露样本。

<card gap={2}>
  <row align="center">
    **SELECTION seed 暴露范围**
    <spacer/>
    <title size="lg">2 / 36</title>
  </row>
  <grid columns={12} gap={1}>
    {#each Array.from({length:36},(_,i)=>132+i) as s}
      <grid-item>
        <box radius="sm" background={s===140||s===141?"#C48B47":"surface-tertiary"} height="26px" align="center" justify="center">
          <text size="xs" color={s===140||s===141?"#FFFFFF":"secondary"}>{s}</text>
        </box>
      </grid-item>
    {/each}
  </grid>
  <row align="center" gap={3}>
    <row align="center" gap={1}><box size="10px" background="#C48B47" radius="sm"/><caption>探针预暴露</caption></row>
    <row align="center" gap={1}><box size="10px" background="surface-tertiary" radius="sm"/><caption>未报告探针预暴露</caption></row>
  </row>
  <caption>涉及5.56%的 SELECTION seed，不等于每个面板均实际预跑了这4轮。</caption>
</card>

建议保留：

```text
R5-DEV-02
ACCEPT_AS_DISCLOSED_PRE_EXPOSURE
```

但应明确这是**接受偏差并披露**，不是证明它没有影响。

尤其 CTRL 距离门槛仅4 hp，而4轮的理论得分跨度可达8 hp。因此不能仅凭暴露比例较小就判断其对门槛结论一定无关。

如果已有记录能够说明探针之后没有修改参数、策略、checkpoint 选择或阈值，建议一并归档。

不得重新抽取替代 seed，不得剔除140–141后重新申请提交资格。

### OPEN-06：单训练 seed 与配对不确定性

本轮有72轮面板，但每个面板只有36个 seed 配对单位，且每臂只有一个训练 seed。

必须区分两种不确定性：

| 不确定性来源 | 本轮可否估计 |
|---|---|
| 固定 checkpoint 下的评估 seed 波动 | 有原始逐轮数据即可估计 |
| 同一训练配方不同训练 seed 的波动 | 无法估计 |
| 相同 seed 下不同宿主的随机流一致性 | 不能假定 |
| 未见 FINAL 上的泛化性能 | 无法估计 |

可以按照原预注册，以 seed 为单位、保留双 side 配对，做10,000次 bootstrap 诊断，报告95%区间。

但目前只有聚合数据，不能据此捏造配对置信区间或统计显著性。

---

## 五、下一步与停机规则（Next steps & stopping rules）

### 5.1 本轮立即停机

<card gap={3}>
  <row align="center">
    <title size="lg">R5 执行终态</title>
    <spacer/>
    <badge color="success">CLOSED</badge>
  </row>
  {#each [{n:"CTRL 正式训练",v:"已完成，额度已消费"},{n:"R1 正式训练",v:"已完成，额度已消费"},{n:"SELECTION",v:"终局，无入选臂"},{n:"FINAL",v:"UNOPENED"},{n:"真实提交",v:"0 次"},{n:"新增训练 / Smoke",v:"HOLD"},{n:"现役 entry",v:"pvl1vjvewbyn · v8"}] as a}
    <row align="center">
      <text color="secondary" size="sm">{a.n}</text>
      <spacer/>
      <text weight="medium" size="sm">{a.v}</text>
    </row>
  {/each}
  <divider/>
  <caption>榜面按送审快照为1531、#5，非本次独立实时查询结果。</caption>
</card>

此前 R5 的执行授权已经按本轮目的使用完毕，不可滚动继承。

FINAL 虽然没有被消费，但也不能将其解释为仍然拥有一次可以任意调用的模拟预算。

### 5.2 允许继续做的只有存量工件诊断

建议将下列工作作为本轮归档完善，而不是新实验启动条件：

| 优先级 | 存量分析 | 目的 |
|---|---|---|
| P0 | 核实4条 anomaly 的实际 seed / ordinal | 排除池身份错误 |
| P0 | 核实官方末段 red_zone 的终局语义 | 区分比赛异常与验证器异常 |
| P1 | camper 同 seed × side 的 W/L/D 转移矩阵 | 判断胜利减少的具体去向 |
| P1 | 双方 timeout、red_zone、fell_off、down 分桶 | 判断损失来自哪种终局 |
| P1 | 已有轨迹中的接触、推进、回中及终帧 Δd | 检验机制解释 |
| P2 | 已有训练曲线按 wall-clock 与 steps 双轴比较 | 判断成熟度差异 |
| P2 | 有效 camper 面板的 seed 配对 bootstrap | 描述评估不确定性 |

全部限定为已有工件的离线分析。若轨迹或必要字段不存在，登记 `NOT_EVALUABLE`，不为填补诊断字段重新消费正式池。

### 5.3 R6 不应以「两个面板都只差4 hp」作为重开理由

这是我对下一阶段最重要的修订意见。

4 hp 等于：

- 两轮负转胜；
- 四轮负转平；
- 四轮平转胜；
- 或其他等价组合。

它是一个**结果差距，不是机制解释**。

尤其两个面板恰好都差4 hp，并不能推出它们共享同一个瓶颈。也不能据此降低门槛、修改阈值或选择一个更有利的训练 seed。

R6 应当先解释以下问题之一。

| 研究方向 | 当前优先级 | 重开前需要的证据 |
|---|---|---|
| CTRL 为什么在 camper 上高于 ba60 | 高 | 配对终局及行为差异具有可解释方向 |
| raw push 前进条件缺失 | 高 | 已有轨迹支持推进、接触或回中不足 |
| hard 末段判据问题 | 高，规则核验 | 官方终局语义与现有合同确实存在差异 |
| raw 学习步数不足 | 中 | 已有学习曲线支持尚未收敛的解释 |
| 简单延长训练 | 不支持 | 目前没有独立机制依据 |
| 同配方换 seed 碰运气 | 不支持 | 不构成新机制 |

如果存量分析能够支持 raw push 假设，那么下一轮可以讨论一个更窄的、可证伪的问题：

> 在 raw 宿主、路由、奖励、训练预算以及其他指令条件冻结的情况下，仅恢复 push 节点明确的前进条件，是否能够改善 camper 争胜能力，同时不损害稳定性及 hard 表现？

这是潜在的新机制实验，而非本轮已批准的代码修改。

在取得新证据、新预注册和新授权前，不允许直接实施。

---

## 六、机器可读收口裁决

```json
{
  "review_marker": "SUMO-R5-CLOSE-1",
  "review_id": "DUCKBENCH-SUMO-HE-R5-CLOSE",
  "review_date": "2026-12-20",
  "verdict": "CLOSE_WITH_OPEN_HYPOTHESIS",
  "review_scope": "ROUND_CLOSE_DISCUSSION",
  "evidence_scope": {
    "submitted_experimental_summary_reviewed": true,
    "prior_frozen_contract_considered": true,
    "aggregate_arithmetic_recomputed": true,
    "raw_repository_artifacts_independently_accessed": false,
    "raw_episode_records_independently_audited": false,
    "sop_original_text_independently_accessed": false,
    "live_leaderboard_independently_verified": false,
    "new_training_calls": 0,
    "new_simulation_calls": 0,
    "new_submission_calls": 0
  },
  "execution_outcome": {
    "route": "A2_FIXED_WALL_CLOCK",
    "training_seed": 1201,
    "backend": "MLX",
    "CTRL_steps": 28516352,
    "R1_steps": 24076288,
    "R1_step_deficit": 4440064,
    "R1_step_deficit_pct": 15.57,
    "fixed_wall_clock_design_violated": false,
    "equal_optimization_steps": false,
    "training_attempts_consumed": 2,
    "selected": null,
    "candidate_set": [],
    "selection_terminal": true,
    "final_pool_consumed": false,
    "final_task_state": "UNOPENED",
    "real_submission_count": 0,
    "incumbent_entry": "pvl1vjvewbyn",
    "incumbent_version": 8
  },
  "selection_results": {
    "CTRL_final": {
      "camper_hp": 109,
      "hard_hp": 117,
      "camper_falls": 13,
      "hard_falls": 8,
      "hard_anomalies": 3,
      "G1": "FAIL",
      "G2_numeric_threshold": "FAIL",
      "hard_integrity": "INVALID",
      "eligible": false
    },
    "R1_final": {
      "camper_hp": 77,
      "hard_hp": 94,
      "camper_falls": 6,
      "hard_falls": 9,
      "hard_anomalies": 1,
      "G1": "FAIL",
      "G2_numeric_threshold": "FAIL",
      "hard_integrity": "INVALID",
      "eligible": false
    },
    "ba60": {
      "camper_hp": 97,
      "hard_hp": 117
    }
  },
  "descriptive_effects": {
    "CTRL_minus_ba60_camper_hp": 12,
    "CTRL_minus_ba60_hard_hp": 0,
    "R1_minus_CTRL_camper_hp": -32,
    "R1_minus_CTRL_hard_hp": -23,
    "R1_minus_CTRL_camper_score_pp": -22.22,
    "R1_minus_CTRL_hard_score_pp": -15.97,
    "R1_minus_CTRL_camper_wins": -24,
    "R1_minus_CTRL_camper_losses": 8,
    "R1_minus_CTRL_camper_draws": 16,
    "R1_minus_CTRL_camper_falls": -7,
    "hard_effects_descriptive_only": true,
    "statistical_significance_claimed": false
  },
  "preregistered_disposition": {
    "deployment_decision": "CONFIRM_NO_SUBMISSION",
    "both_final_checkpoints_fail_G1": true,
    "no_selection_independent_of_hard_anomalies": true,
    "G_research_CTRL_vs_R1": "NOT_EVALUABLE",
    "camper_diagnostic": "MIXED_OR_DEGRADED",
    "hard_diagnostic": "INVALID",
    "research_verdict_override_permitted": false,
    "post_hoc_gate_relaxation_permitted": false
  },
  "knowledge_disposition": {
    "K76": "UNCHANGED",
    "K77": "UNCHANGED",
    "current_candidate_deployment_readiness": "FALSIFY",
    "raw_fixed_budget_engineering_advantage": "DESCRIPTIVELY_NOT_SUPPORTED",
    "raw_host_causal_benefit": "INCONCLUSIVE",
    "raw_host_universal_inferiority": "NOT_ESTABLISHED",
    "CTRL_camper_improvement": "POSITIVE_DESCRIPTIVE_SIGNAL",
    "camper_mechanism": "OPEN",
    "lower_falls_imply_higher_score": "NOT_SUPPORTED_IN_THIS_RUN",
    "raw_host_question_was_not_tested": "REVISE"
  },
  "deviations": {
    "R5-DEV-01": "PREVIOUSLY_DISPOSITIONED",
    "R5-DEV-02": {
      "status": "ACCEPT_AS_DISCLOSED_PRE_EXPOSURE",
      "affected_seeds": [140, 141],
      "probe_rounds": 4,
      "selection_seed_fraction": 0.055556,
      "strictly_unexposed_selection_claim_permitted": false,
      "absence_of_effect_established": false,
      "retrospective_seed_replacement_permitted": false
    }
  },
  "open_hypotheses": [
    "RAW_PUSH_EFFECTIVE_VX_AND_CONTACT_INITIATIVE",
    "LATE_RED_ZONE_OFFICIAL_REASON_VS_VALIDATOR_SEMANTICS",
    "ANOMALY_IDENTIFIER_SEED_VS_ORDINAL",
    "FIXED_WALL_CLOCK_THROUGHPUT_AND_LEARNING_MATURITY",
    "SELECTION_PROBE_PRE_EXPOSURE_EFFECT",
    "TRAINING_SEED_AND_PAIRED_EVALUATION_UNCERTAINTY"
  ],
  "archive_followup": {
    "existing_artifact_analysis_only": true,
    "verify_actual_anomaly_seed_side_mapping": true,
    "verify_official_late_red_zone_semantics": true,
    "paired_outcome_transition_analysis_recommended": true,
    "contact_and_recentering_diagnostics_if_available": true,
    "paired_bootstrap_diagnostic_only": true,
    "missing_diagnostics_trigger_new_simulation": false
  },
  "stop_rules": {
    "round_closed": true,
    "deployment_blockers_to_round_closure": [],
    "training": "HOLD",
    "additional_smoke_budget": 0,
    "additional_training_authorized": false,
    "selection_replay_authorized": false,
    "final_pool_consumption_authorized": false,
    "entry_replacement_authorized": false,
    "incumbent_retained": true,
    "prior_execution_authorization_reusable": false,
    "R6_requires_new_mechanism": true,
    "R6_requires_new_preregistration": true,
    "R6_requires_new_authorization": true,
    "four_hp_gap_alone_sufficient_to_reopen": false
  }
}
```

---

## 七、建议写入知识库的最终结论

> **SUMO-R5-CLOSE-1：CLOSE_WITH_OPEN_HYPOTHESIS。** 固定60分钟、MLX、单训练 seed 1201 的 CTRL 与 R1 正式实验均完成。两个 final checkpoint 均未通过 camper 绝对准入门，故不存在合格候选，FINAL 未开启，未提交，现役 ba60 保留。
>
> CTRL 在 camper 上较 ba60 提高12 hp，体现值得进一步解释的正向信号。R1 相比 CTRL 在 camper 上减少7次摔倒，但减少24个胜轮、增加16个平轮，得分下降32 hp；hard 原始得分下降23 hp。上述结果不支持当前 raw 配方在固定预算下具有工程优势，但受 hard 完整性异常、训练步数差异、单训练 seed 和 SELECTION 预暴露偏差限制，预注册研究结论保持 NOT_EVALUABLE，不据此否证 raw 宿主的一般潜力。
>
> 保留 raw push 有效前进条件、接触与争胜能力、末段 red_zone 判据语义、训练成熟度等开放假设。后续仅允许现有工件离线诊断，不追加训练、不重放正式评估、不消费 FINAL。R6 必须具备新机制证据、新预注册及新授权后方可重开。

**本轮最大的研究收获，不是 CTRL 离门槛只差4 hp，而是稳定性改善与比赛争胜能力在 raw 配方上出现了明显背离。** 这比继续追逐4 hp 更值得成为下一轮机制研究的起点。