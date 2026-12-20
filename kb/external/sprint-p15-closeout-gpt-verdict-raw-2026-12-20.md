**SPRINT-P15-CLOSE-1**

# 收口裁决：CONFIRM

确认 p15 达成预注册本地执行门及官方竞争目标。建议结束本轮续训链，冻结当前榜首候选。对于更多 PPO 步数是否具有稳定边际收益，继续保留 OPEN。

## 1. 本轮事实

<grid columns={2} gap={3}>
  <grid-item>
    <card gap={1}>
      <caption>官方排名</caption>
      <title size="2xl" color="success" tabularNums={true}>#1 / 12</title>
      <caption>24/24 完赛</caption>
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>官方成绩</caption>
      <title size="2xl" tabularNums={true}>2.165089 s</title>
      <caption>领先第二名约 4.07 ms</caption>
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>相较 p14 官方改善</caption>
      <title size="xl" color="success">5.12 ms</title>
      <caption>约 0.236%</caption>
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>新增训练步数</caption>
      <title size="xl">50.69 M</title>
      <caption>45.05 min · MLX</caption>
    </card>
  </grid-item>
</grid>

<card gap={2}>
  <title>官方成绩迭代轨迹</title>
  <caption>单位：秒，越低越好</caption>
  <Chart content={{"chartType":"line","xKey":"version","series":[{"dataKey":"time","label":"官方成绩"}],"yAxisMin":2.16,"yAxisMax":2.18,"data":[{"version":"p13","time":2.17737},{"version":"p14","time":2.170207},{"version":"p15","time":2.16508851}]}}/>
  <row>
    <caption>p13 → p15 累计改善</caption>
    <spacer/>
    **12.28 ms（0.564%）**
  </row>
</card>

本轮具有明确的实际竞争价值，而不仅是本地代理指标改善。

## 2. 预注册判据对照

<card gap={3}>
  <title>双面板配对改善及 95% CI</title>
  <caption>负值代表 p15 更快，单位 ms</caption>
  <svg viewBox="0 0 340 140" width="100%">
    {#each [-10,-8,-6,-4,-2,0] as v}
      <line x1={80+(v+10)*23} x2={80+(v+10)*23} y1="18" y2="112" stroke={v===0?"#dc2626":"#888888"} strokeOpacity={v===0?0.8:0.2} strokeDasharray={v===0?"4 3":"0"}/>
      <text x={80+(v+10)*23} y="129" fill="currentColor" textAnchor="middle" fontSize="10">{v}</text>
    {/each}
    {#each [{name:"8–39",mean:-5.1,lo:-8.31,hi:-4.28,y:44},{name:"40–71",mean:-5.49,lo:-7.18,hi:-4.83,y:87}] as d}
      <text x="0" y={d.y+4} fontSize="12" fill="currentColor">{d.name}</text>
      <line x1={80+(10+d.lo)*23} x2={80+(10+d.hi)*23} y1={d.y} y2={d.y} stroke="#16a34a" strokeWidth="2.5"/>
      <line x1={80+(10+d.lo)*23} x2={80+(10+d.lo)*23} y1={d.y-5} y2={d.y+5} stroke="#16a34a" strokeWidth="2"/>
      <line x1={80+(10+d.hi)*23} x2={80+(10+d.hi)*23} y1={d.y-5} y2={d.y+5} stroke="#16a34a" strokeWidth="2"/>
      <circle cx={80+(10+d.mean)*23} cy={d.y} r="4.5" fill="#16a34a"/>
      <text x={80+(10+d.mean)*23} y={d.y-11} textAnchor="middle" fill="#16a34a" fontSize="11" fontWeight="600">{d.mean.toFixed(2)}</text>
    {/each}
  </svg>
  <divider/>
  <row><text>8–39 · 27W / 5L</text><spacer/><badge color="success">PASS</badge></row>
  <row><text>40–71 · 30W / 2L</text><spacer/><badge color="success">PASS</badge></row>
  <row><text>DNF 披露</text><spacer/><badge color="success">COMPLIANT</badge></row>
  <row><text>官方提交条件</text><spacer/><badge color="success">COMPLIANT</badge></row>
</card>

预注册判据全部满足。但必须区分：

- **执行门 PASS**：成立。
- **独立统计确认**：不成立，两个面板均已复用。
- **官方竞争目标达成**：成立。

## 3. 对既有结论的影响

| 对象 | 裁决 |
|---|---|
| K92 p15 IN_FLIGHT | `SUPERSEDED_BY_K103` |
| p14 历史榜单声明 | `RETAIN_HISTORICAL` |
| p15 竞争有效性 | `CONFIRMED` |
| 同配方继续训练具有收益 | `DOSE_SPECIFIC_SUPPORT` |
| 更多 PPO 步数普遍有效 | `OPEN` |
| 20 条历史证据引用漂移 | `OPEN_INTEGRITY_DEBT` |

建议修正以下表述：

> 「更多 PPO 步数继续改善 finish 一致性」

改为：

> 在 p14 冻结起点、既定配方及本次 45 min 续训与检查点选择协议下，p15 装配体取得双面板配对改善及官方成绩提升。

现有证据支持整体表现改善，但尚不足以单独确认 finish 一致性的改善机制。

20 条引用漂移应独立处理，优先恢复历史版本证据绑定，不允许批量替换哈希制造表面一致性。

## 4. 未解释残余与遗漏混杂

| ID | 未决假设或混杂 | 状态 |
|---|---|---|
| H01 | 更多步数是否具有可重复的边际收益 | OPEN |
| H02 | whole-run best 检查点选择产生的选择效应 | OPEN |
| H03 | 复用面板上的自适应过拟合 | OPEN |
| H04 | 单训练轨迹随机性与训练剂量效应未分离 | OPEN |
| H05 | finish 改善究竟来自速度、稳定性还是阶段衔接 | OPEN |

特别强调两个容易过度声明的地方：

- 官方 hidden 面板支持榜单成绩，但没有同面板的 p14 配对原始读数，不能计算独立的因果增益及置信区间。
- best-half 指标主要反映较优表现，不能单独证明尾部风险下降；24/24 完赛也不意味着真实 DNF 概率为零。

这些残余不影响本轮竞争目标的收口，但限制了研究结论的外推范围。

## 5. 下一步与停机规则

**不建议启动 p16。**

当前竞争目标已经达成，继续训练的新增价值主要是扩大领先安全边际，但会同时增加训练成本、检查点选择偏差及面板过拟合风险。

| 操作 | 裁决 |
|---|---|
| 冻结 `h777dr76ypoo` | APPROVE |
| 保留模型、优化器状态及装配体 | APPROVE |
| 修复历史证据引用漂移 | REQUIRED |
| 主动启动 p16 | HOLD |
| 追加官方提交 | NOT_NEEDED |

只有在出现以下条件之一时，才允许重新讨论 p16：

1. 官方榜首被超越。
2. 出现有明确机制依据的新改进假设。
3. 获得独立评测面板与新增训练授权。

上述条件仅触发重新评审，不自动构成训练授权。

---

## 最终归档裁决

<card gap={2}>
  <row><text weight="medium">本轮收口裁决</text><spacer/><badge color="success">CONFIRM</badge></row>
  <divider color="subtle"/>
  <row><text>竞争目标</text><spacer/><badge color="success">ACHIEVED</badge></row>
  <row><text>研究外推结论</text><spacer/><badge color="warning">OPEN</badge></row>
  <row><text>训练链状态</text><spacer/><badge color="secondary">CLOSED_AT_P15</badge></row>
  <row><text>p16 执行授权</text><spacer/><badge color="warning">HOLD</badge></row>
  <row><text>证据引用完整性</text><spacer/><badge color="warning">REMEDIATION_PENDING</badge></row>
</card>

**在竞争目标上收口，在科学解释上保留未决假设。不要将尚未穷尽研究空间，误认为必须继续消耗训练预算。**

审计边界：本裁决基于送审摘要，未独立复算原始 artifact 或验证官方回执哈希。