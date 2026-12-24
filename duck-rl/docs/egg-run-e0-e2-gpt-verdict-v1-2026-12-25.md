# EGG-RUN-E0-E2-CLOSE-1｜五轮独立收口评审

**总体裁决：REVISE（保留预注册主终点 SUPPORTED，修订机制解释及下一阶段准入条件）。**

相较上一轮 K126，本轮研究取得了实质性进展。现在已经不只是知道速度指令被覆盖，而是初步量化了当前冻结策略的**速度—稳定性权衡边界（Speed–Stability Frontier）**。

但我认为，本轮最重要的发现并不是 vx042 在计时压力代理上提升了 40.6 个百分点，而是：

> 当前模型具备更快完赛的潜力，但释放这种速度潜力需要付出显著的护蛋稳定性代价。下一阶段的研究目标应该从寻找最优固定速度，转向寻找能够改善速度与稳定性权衡边界的控制机制。

<card gap={3}>
  <caption>CONFIRMATION · 128 paired seeds / 256 episodes per arm</caption>
  <grid columns={2}>
    <grid-item>
      <caption>S(4.65) 提升</caption>
      <title size="2xl" color="success" tabularNums={true}>+40.6 pp</title>
      <caption>95% CI [+34.0, +47.3] pp</caption>
    </grid-item>
    <grid-item>
      <caption>蛋裂率增量</caption>
      <title size="2xl" color="danger" tabularNums={true}>+14.5 pp</title>
      <caption>9.4% → 23.8%</caption>
    </grid-item>
    <grid-item>
      <caption>完赛时间中位数变化</caption>
      <title size="2xl" color="success" tabularNums={true}>−0.14 s</title>
      <caption>条件于观测到完赛</caption>
    </grid-item>
    <grid-item>
      <caption>house:hard 得分率变化</caption>
      <title size="2xl" color="danger" tabularNums={true}>−13.8 pp</title>
      <caption>90.0% → 76.2%</caption>
    </grid-item>
  </grid>
  <divider/>
  <row align="center">
    **计时压力假设**
    <spacer/>
    <text color="success" weight="medium">SUPPORTED</text>
  </row>
  <row align="center">
    **竞技优势**
    <spacer/>
    <text color="secondary" weight="medium">NOT ESTABLISHED</text>
  </row>
  <row align="center">
    **60 min 新训练**
    <spacer/>
    <text color="warning" weight="medium">HOLD</text>
  </row>
  <row align="center">
    **官方提交**
    <spacer/>
    <text color="danger" weight="medium">BLOCKED</text>
  </row>
</card>

**建议下一轮开展 E3：零训练闭环控制机制消融与竞技压力代理标定，而不是立即启动 PPO 训练。**

评审边界：本次依据你提供的冻结读数、实验设计、提交编号和代码路径进行数值及研究方法独立审查，未直接读取两个 Git commit、原始逐局轨迹、预注册文件及 Addendum 原件，也未重新执行实验。因此，涉及代码真实行为、预注册时间顺序及证据身份的判断均以所提供事实为前提。以下新增门槛属于下一轮建议，不追溯修改已经冻结的判据。

---

# R1｜E0 输入有效性与运行时等价性

**裁决：REVISE — G0 在已验证的推理范围内具备通过基础，但存在一项必须澄清的证据表述冲突。**

## 1.1 当前证据链质量

| 证据 | 证明内容 | 评审 |
|---|---|---|
| 2 configs + 12 arms 合同检查 | 静态配置语义明确 | PASS |
| 显式 SPEED_INPUT_CONTRACT | 速度权威来源可审计 | PASS |
| 显式 EVAL_OPPONENTS | 消除隐式继承问题 | PASS |
| Python egg 信号移植 | 支持动态控制语义 | PASS，限定已测路径 |
| TS/Python parity 8 ep | 跨运行时一致性抽样 | PASS，有限覆盖 |
| +0.01 变异导致 8 处失败 | 校验器具有真实检测能力 | PASS |
| 固定指令误差 ≤1.2e-8 | 目标速度有效到达 | PASS |
| dyn 最大误差 3e-8 | 动态公式数值一致 | PASS |
| dyn 373 go-tick 无错误 | 状态依赖控制实际生效 | PASS |
| 等价路径逐轨迹身份 | 需要明确对比矩阵 | 待澄清 |

其中，变异测试尤其有价值。它证明 parity 检查并非仅仅因为两个执行器共享了相同的空值或者默认值而通过。

## 1.2 R1-01：等价路径描述存在潜在矛盾

你提供的原文是：

> base feed038 vs nofeed-cmd0.38、vs feed-fixed 0.30、vs feed-fixed 0.65 —— 32/32 traj sha256 逐字节相同/组。

按字面理解，这意味着有效 feed 分别为 0.38、0.30、0.65 的策略可以产生全部相同的轨迹。

这与 K126 及本轮 E1 的读数明显不一致。

我怀疑实际含义是：固定 feed 为 0.38，同时改变被覆盖的 command 为 0.30 或 0.65。如果如此，结果合理，但必须明确写出来。

建议补充如下证据矩阵：

| 配置 | feed.vx | command.vx | 有效 vx | 预期轨迹 |
|---|---:|---:|---:|---|
| BASE | 0.38 | 原值 | 0.38 | 参照 |
| EQ-01 | 无 | 0.38 | 0.38 | 相同 |
| EQ-02 | 0.38 | 0.30 | 0.38 | 相同 |
| EQ-03 | 0.38 | 0.65 | 0.38 | 相同 |
| NC-01 | 0.30 | 固定 | 0.30 | 应出现差异 |
| NC-02 | 0.65 | 固定 | 0.65 | 应出现差异 |

如果实际对照是不同有效 feed 却得到全部相同轨迹，那么必须暂停 G0 判定，核查轨迹哈希的计算对象与候选加载路径。

**严重性：P1，待澄清。** 如果只是摘要使用了容易误解的命名，属于记录级整改，无须重跑全部 E0–E2。

## 1.3 仍未覆盖的运行时风险

新增 Python egg runtime 是正确方向，但 8 ep 和 373 ticks 仍然属于抽样证明，而非完整语义证明。

建议在下一轮补足以下范围。

| 检查对象 | 当前证据 | 补充要求 |
|---|---|---|
| go 状态中间 tick | 已验证 | 保留 |
| reset 首 tick | 未明确 | 防止上一局状态残留 |
| 左右 slot 切换 | 未明确 | 检查信号归属及坐标语义 |
| egg_dx / egg_dy | 未明确完整覆盖 | 不只验证 egg_off |
| clamp 上下边界 | 未明确 | 边界及边界邻域测试 |
| 状态切换 tick | 未明确 | 防止使用上一帧信号 |
| terminal / cracked tick | 未明确 | 确认事件与采样时序 |
| 实际训练 rollout 路径 | 未直接证明 | 开训前无更新干跑 |

特别是未来如果使用 `egg_off` 的变化率控制，哪怕一个 tick 的信号延迟，都可能改变控制效果。

## 1.4 G0 最终判定

建议拆为两个子门：

```yaml
G0_INFERENCE:
  status: CONDITIONAL_PASS
  pending: R1-01_EQUIVALENCE_MATRIX

G0_TRAINING:
  status: PENDING
  required:
    - actual_rollout_input_probe
    - optimizer_updates_equal_zero
    - training_export_eval_semantic_parity
```

如果 `train.py` 的真实训练路径已由共享运行时代码完全覆盖，也应提供调用关系或无参数更新的实际 rollout 证明，不允许仅靠配置合同替代运行时证据。

**行动：补充矩阵和训练路径准入，不要求推翻当前已取得的推理实验成果。**

---

# R2｜E1 阈值、Pareto 前沿与机制解释

**裁决：REVISE。τ*=4.65 的选择原则成立，但部分机制假设的判读需要重新分层。**

## 2.1 本轮最重要的数据：速度与稳定性响应

<card gap={2}>
  <title>固定速度扫描：三个评价目标产生不同最优点</title>
  <caption>DISCOVERY · 64 seeds × 2 sides，固定 R1 权重。纵轴为百分比。</caption>
  <Chart content={{"chartType":"line","xKey":"vx","xAxisScale":"linear","xAxisLabel":"有效 vx","yAxisMin":0,"yAxisMax":100,"series":[{"dataKey":"fbd","label":"最终完赛率","valueSuffix":"%"},{"dataKey":"s","label":"S(4.65)","valueSuffix":"%"},{"dataKey":"hard","label":"house:hard","valueSuffix":"%"}],"data":[{"vx":0.3,"fbd":97.7,"s":0,"hard":30.5},{"vx":0.34,"fbd":98.4,"s":0,"hard":87.1},{"vx":0.36,"fbd":93,"s":3.9,"hard":87.5},{"vx":0.38,"fbd":89.1,"s":28.9,"hard":92.6},{"vx":0.4,"fbd":85.9,"s":53.9,"hard":82},{"vx":0.42,"fbd":79.7,"s":70.3,"hard":80.1},{"vx":0.44,"fbd":71.9,"s":70.3,"hard":72.7},{"vx":0.46,"fbd":71.1,"s":71.1,"hard":68},{"vx":0.48,"fbd":53.9,"s":53.1,"hard":54.7},{"vx":0.52,"fbd":32,"s":31.2,"hard":30.5}]}}/>
  <grid columns={3}>
    <grid-item>
      <caption>最终完赛最优</caption>
      <title size="lg">vx034</title>
      <caption>98.4%</caption>
    </grid-item>
    <grid-item>
      <caption>house 最优</caption>
      <title size="lg">vx038</title>
      <caption>92.6%</caption>
    </grid-item>
    <grid-item>
      <caption>计时扫描最优</caption>
      <title size="lg">vx046</title>
      <caption>71.1%</caption>
    </grid-item>
  </grid>
  <caption>以上为发现池离散扫描最高点，并非确认池的全局排名。dyn 未纳入固定速度横轴。</caption>
</card>

这说明上一轮将 house:hard 降级为辅助代理的决定是正确的。

因为不同评价目标不仅分数不同，而且**候选排序发生了实质性反转**。

同一个模型：

- 如果目标是安全完赛，偏好 vx034。
- 如果目标是击败 house:hard，偏好 vx038。
- 如果目标是在 4.65 s 内完赛，偏好更高速度。
- 如果目标是真人竞技，当前仍没有足够证据确定最优配置。

这已经不是简单的参数调优问题，而是多目标优化问题。

## 2.2 τ*=4.65 重冻是否恰当？

**CONFIRM，前提是 Addendum 1 的候选顺序及选择规则确实在观察后续数据前冻结。**

给出的计算符合上一轮建议的代理区分性准入规则：

| 候选阈值 | ref S(τ) | 是否落入 [0.10, 0.90] |
|---|---:|---|
| 4.55 s | 0.0078 | 否，严重地板效应 |
| 4.65 s | 0.289 | 是 |
| Confirmation 4.65 s | 0.285 | 保持良好区分性 |

发现池与确认池参考值仅相差约 0.4 pp，这对于代理测量的重复性是积极证据。

但是要严格区分：

- **统计区分性**：通过。
- **独立样本复现性**：获得支持。
- **对官方目标的预测效度**：未确认。
- **4.65 秒属于官方竞技临界值**：没有证明。

特别是之前官方对手的获胜时间包含大量低于 4.65 秒的读数，因此 4.65 更适合作为可学习、可区分的中间目标，而不是最终竞技标准。

## 2.3 当前真正的速度—稳定性前沿

<card gap={2}>
  <title>完赛速度与蛋裂风险</title>
  <caption>DISCOVERY；左下方向更优。时间为成功完赛条件下的中位数。</caption>
  <svg viewBox="0 0 350 282" width="100%">
    {#each [0,20,40,60,80] as v}
      <line x1="39" y1={238-v*2.55} x2="332" y2={238-v*2.55} stroke="currentColor" strokeOpacity=".11" strokeDasharray="3 3"/>
      <text x="30" y={242-v*2.55} textAnchor="end" fontSize="10" fill="currentColor" opacity=".65">{v}%</text>
    {/each}
    {#each [4.2,4.4,4.6,4.8,5,5.2] as v}
      <line x1={39+(v-4.2)*293} y1="34" x2={39+(v-4.2)*293} y2="238" stroke="currentColor" strokeOpacity=".08"/>
      <text x={39+(v-4.2)*293} y="254" fontSize="10" textAnchor="middle" fill="currentColor" opacity=".7">{v.toFixed(1)}</text>
    {/each}
    <path d="M39 34 V238 H332" stroke="currentColor" strokeOpacity=".4" fill="none"/>
    <text x="5" y="15" fontSize="10" fill="currentColor">蛋裂率 ↑</text>
    <text x="185" y="276" fontSize="11" fill="currentColor" textAnchor="middle">完赛时间中位数（秒）</text>
    <path d="M56.6 66.6 L97.6 122.5 L115.2 166.3 L132.8 166.3 L144.5 192.1 L162.1 206.1 L185.5 210.2 L208.9 220.2 L232.4 233.9 L296.8 232.1" fill="none" stroke="#7296bd" strokeWidth="1.5" strokeDasharray="4 3"/>
    {#each [{x:5.08,y:2.3,n:"030",dx:0,dy:-10},{x:4.86,y:1.6,n:"034",dx:9,dy:-12},{x:4.78,y:7,n:"036",dx:12,dy:-8},{x:4.70,y:10.9,n:"038",dx:5,dy:-20},{x:4.62,y:12.5,n:"040",dx:-13,dy:17},{x:4.56,y:18,n:"042",dx:-16,dy:1},{x:4.52,y:28.1,n:"044",dx:12,dy:-9},{x:4.46,y:28.1,n:"046",dx:-13,dy:14},{x:4.40,y:45.3,n:"048",dx:15,dy:-7},{x:4.26,y:67.2,n:"052",dx:15,dy:-7},{x:4.72,y:8.6,n:"dyn",dx:3,dy:15}] as p}
      <circle cx={39+(p.x-4.2)*293} cy={238-p.y*2.55} r={p.n==="042"||p.n==="038"?5:3.6} fill={p.n==="042"?"#dc8050":p.n==="038"?"#26946f":p.n==="dyn"?"#9363ba":"#7296bd"} stroke="#ffffff" strokeWidth=".8"/>
      <text x={39+(p.x-4.2)*293+p.dx} y={238-p.y*2.55+p.dy} fontSize="10" textAnchor="middle" fill={p.n==="042"?"#dc8050":p.n==="038"?"#26946f":p.n==="dyn"?"#9363ba":"currentColor"}>{p.n}</text>
    {/each}
    <path d="M79 194 L52 221 M52 209 V221 H64" fill="none" stroke="#26946f" strokeWidth="1.5"/>
    <text x="77" y="185" fontSize="10" fill="#26946f" textAnchor="middle">期望方向</text>
  </svg>
  <row justify="center" gap={3}>
    <row align="center" gap={1}><box background="#26946f" size="9px" radius="full"/><caption>参考 vx038</caption></row>
    <row align="center" gap={1}><box background="#dc8050" size="9px" radius="full"/><caption>候选 vx042</caption></row>
    <row align="center" gap={1}><box background="#9363ba" size="9px" radius="full"/><caption>dyn</caption></row>
  </row>
  <caption>虚线连接固定速度扫描点，仅展示响应趋势，不代表已验证的 Pareto 集。</caption>
</card>

需要注意，你报告的 Pareto 非支配集合没有完整给出目标向量和方向。

如果使用的是最大化 S(4.65)、最大化 fbd、最小化 crack，那么给出的集合可以由展示数据解释；如果加入完赛时间中位数或 house 得分，则非支配集合可能改变。

例如 vx052 虽然大量蛋裂，但条件完赛时间为 4.26 秒；如果把该时间作为独立最小化目标，它就不能因为其他指标差而自动排除。

建议正式记录：

```yaml
pareto_definition:
  objectives:
    - maximize_S_tau
    - maximize_finish_by_deadline
    - minimize_egg_crack_rate
  dominance: weak_all_strict_at_least_one
  comparison_values: unrounded
  scope: DISCOVERY_ONLY
  uncertainty_adjusted: false
```

以上目标向量需由执行方确认是否与实际实现一致，不能直接替代原有定义。

## 2.4 H-E01：速度潜力的判读需要修订

现有判读：

> 所有 vx>0.38 臂 fbd 都低于参考，所以速度潜力 NOT supported。

这里存在假设与指标语义不完全一致的问题。

建议拆分为：

| 子假设 | 当前判定 |
|---|---|
| H-E01a：提高有效 vx 可改善限时完整完赛概率 | SUPPORTED |
| H-E01b：提高有效 vx 可改善最终完赛概率 | NOT SUPPORTED |
| H-E01c：提高有效 vx 可无代价改善速度与稳定性 | NOT SUPPORTED |
| H-E01d：固定模型仍有可利用的竞技速度潜力 | OPEN |

如果旧预注册 H-E01 明确将 fbd 作为主要操作化定义，原来的 NOT SUPPORTED 必须保留。但知识库不能将其扩大解释为“冻结策略没有速度潜力”。

这是需要修订的机制解释，而不是修改事后判据。

## 2.5 H-E02：不建议简单改成 egg_off 阈值假设

这里存在三个独立问题。

**第一，vx 单调性和 egg_off 风险关系不是同一个假设。**

0.30→0.34 蛋裂率由 2.3% 降至 1.6%，按 128 局计算，大致相当于 3 次下降至 2 次。它足以破坏严格的样本单调序列，但不足以否定总体风险随速度上升的趋势。

而且从 0.34 至 0.52，蛋裂率呈明显的非下降趋势。

**第二，蛋裂前峰值与完赛 p95 不属于同口径统计量。**

`1.077 > 0.602` 是值得进一步调查的描述性信号，但它同时混合了：

- 峰值与分位数差异；
- 失败轨迹与成功轨迹的条件选择；
- 轨迹长度差异；
- 裂蛋触发时刻可能出现的机械性定义关系。

如果判决器本身就依赖蛋相对位置越界，那么临近蛋裂观察到高 egg_off 可能只是终局定义的直接结果，而非可供控制器使用的提前预警。

**第三，风险信号必须具有可操作的提前量。**

因此建议新增以下机制假设：

| 假设 | 内容 |
|---|---|
| H-E05a | 同一速度与赛段下，较高 egg_off 是否预测未来短时间的蛋裂风险 |
| H-E05b | egg_off 增长率是否在当前偏移量之外提供增量预测价值 |
| H-E05c | 存在提前可观测、可恢复的风险状态，而不是仅在不可逆失稳后出现信号 |
| H-E05d | 在该风险状态短暂减速，是否能降低蛋裂且保留大部分限时收益 |

其中 H-E05d 最重要，因为它是可以通过实际干预检验的，而不是仅仅建立相关性。

## 2.6 H-E03：起步假设存在数值口径问题

这里需要单独登记 **R2-01**。

你提供：

- 起步占比 `t25 = 0.21`；
- Confirmation 的 t25 中位数约 1.42 秒；
- 完赛时间中位数约 4.56–4.70 秒。

如果使用简单的中位时间比：

\[
1.42/4.56 \approx 31.1\%
\]

\[
1.42/4.70 \approx 30.2\%
\]

这与 21% 存在明显差距。

当然，DISCOVERY 与 CONFIRMATION 不同，逐局比率的聚合也不等于聚合时间之比，因此现在不能直接认定计算错误。需要给出 t25 占比的分母、赛段定义、统计样本以及聚合计算方式。

此外，`1.42 vs 1.42（−0.012）` 如果声称是两个分别按百分之一秒四舍五入的中位数之差，也需要核实。它可能实际是配对差的中位数或均值，而非两臂中位数之差。

从当前数据更可靠的推论是：

**提高 vx 后，新增的完赛速度收益可能主要发生在起步之后，但尚不能认定起步阶段不是相对真人对手的瓶颈。**

这两个问题必须分开。

## 2.7 H-E04：dyn 是否改善前沿

现有 DISCOVERY 数据：

| 指标 | vx036 | dyn | vx038 |
|---|---:|---:|---:|
| fbd | 93.0% | 91.4% | 89.1% |
| crack | 7.0% | 8.6% | 10.9% |
| S(4.65) | 3.9% | 28.9% | 28.9% |
| 时间中位数 | 4.78 | 4.72 | 4.70 |

dyn 与 vx036 并不是完全相同的 fbd，且 dyn 的 S(4.65) 高出约 25 pp。

相对于 vx038，dyn 在发现池保持相同的 S(4.65)，同时 fbd 更高、蛋裂率更低。

因此：

- 不支持宣称 dyn 已被证明优于固定指令；
- 同样不支持宣称动态控制方向没有价值；
- 当前这条具体 dyn 公式未被选为计时主候选，不代表闭环控制机制被证伪。

**行动：保留原预注册判定，但将动态控制方向登记为 OPEN，作为下一轮主要机制研究对象。**

---

# R3｜E2 确认实验到底证明了什么

**裁决：CONFIRM 主终点；REVISE 竞技准入判据。**

## 3.1 主终点效果具有较强证据

<card gap={3}>
  <title>独立确认池：vx042 与 feed038</title>
  <caption>256 episodes / arm</caption>
  <row gap={4}>
    <row align="center" gap={1}><box size="10px" background="#8799b5" radius="sm"/><caption>feed038</caption></row>
    <row align="center" gap={1}><box size="10px" background="#258d79" radius="sm"/><caption>vx042</caption></row>
  </row>
  {#each [{n:"S(4.65)",a:28.5,b:69.1,d:"+40.6 pp",good:true},{n:"最终完赛率",a:90.6,b:76.2,d:"−14.5 pp",good:false},{n:"蛋裂率（越低越好）",a:9.4,b:23.8,d:"+14.5 pp",good:false},{n:"house:hard 得分率",a:90,b:76.2,d:"−13.8 pp",good:false}] as m}
    <box gap={1}>
      <row align="center">
        **{m.n}**
        <spacer/>
        <text color={m.good?"success":"danger"} weight="medium" tabularNums={true}>{m.d}</text>
      </row>
      {#each [m.a,m.b] as v,i}
        <row align="center" gap={2}>
          <box flex={1}>
            <box background="surface-tertiary" height="13px" radius="sm">
              <box background={i===0?"#8799b5":"#258d79"} width={`${v}%`} height="13px" radius="sm"/>
            </box>
          </box>
          <box width="51px" align="end"><text size="sm" tabularNums={true}>{v.toFixed(1)}%</text></box>
        </row>
      {/each}
    </box>
  {/each}
  <divider/>
  <caption>差值采用回报中的未舍入口径；仅主终点已提供配对置信区间。</caption>
</card>

如果按报告的三位小数和每臂 256 局反推整数计数，预计为：

| 事件 | feed038 | vx042 | 差值 |
|---|---:|---:|---:|
| 4.65 秒内完整完赛 | 73 | 177 | +104 |
| 4.65 秒后完整完赛 | 159 | 18 | −141 |
| 蛋裂 | 24 | 61 | +37 |
| 合计 | 256 | 256 | 0 |

这些整数是根据读数反推，最终以原始事件计数为准。

<card gap={2}>
  <title>从最终完赛结果重新分解</title>
  <caption>完整跑完且在 4.65 s 内 / 超过 4.65 s / 蛋裂</caption>
  {#each [{n:"feed038",v:[73,159,24]},{n:"vx042",v:[177,18,61]}] as r}
    <box gap={1}>
      **{r.n}**
      <row gap={0}>
        {#each r.v as v,i}
          <box width={`${100*v/256}%`} background={["#258d79","#98a8c1","#d47458"][i]} height="39px" justify="center" align="center">
            <text color="#ffffff" weight="medium" size="sm">{v}</text>
          </box>
        {/each}
      </row>
    </box>
  {/each}
  <row wrap="wrap" gap={3}>
    {#each [{c:"#258d79",n:"限时成功"},{c:"#98a8c1",n:"晚到完赛"},{c:"#d47458",n:"蛋裂"}] as v}
      <row align="center" gap={1}><box background={v.c} radius="sm" size="10px"/><caption>{v.n}</caption></row>
    {/each}
  </row>
</card>

这一分解揭示了一个非常重要的事实：

**vx042 的主要作用是将大量晚到完赛转化为更早完赛，同时伴随更多蛋裂。**

从边际计数上看限时成功增加了 104 局，最终完赛减少了 37 局。但不能据此断定具体哪 104 局完成了转换，因为还缺少 episode 级配对迁移矩阵。

## 3.2 强烈建议补充配对迁移矩阵

这项分析应当优先复用现有数据，不需要新增训练或重新使用确认池进行模型筛选。

| feed038 → vx042 | 限时成功 | 晚到完赛 | 蛋裂 |
|---|---:|---:|---:|
| 限时成功 | ? | ? | ? |
| 晚到完赛 | ? | ? | ? |
| 蛋裂 | ? | ? | ? |

这九个格子比再增加一次 bootstrap 更有机制解释价值。

尤其关注：

- 原本已经能够限时成功的局，有多少被 vx042 破坏？
- 新增蛋裂主要来自原本晚到的局，还是原本已经很快的局？
- 有没有一些局在 vx038 蛋裂，但 vx042 反而成功？
- 新增蛋裂是否集中在某个 slot、种子特征或赛段？

如果新增蛋裂只集中在一小类可识别状态，就存在通过闭环控制改善总体前沿的现实机会。

该分析属于确认实验之后的探索性机制解释，不得重新包装为预注册确认结果。

## 3.3 必须修正截尾术语

你报告：

- vx042 截尾 61/256；
- ref 截尾 24/256。

这恰好与两臂蛋裂数一致。

如果所谓截尾是因为蛋裂后无法继续观察潜在完赛时间，那么它属于**竞争终局事件（competing event）**，而非普通随机右截尾。

这不是统计术语上的小问题。

如果将蛋裂当作普通的独立截尾处理，可能高估高速候选的潜在完赛能力，因为蛋裂与高速失稳有直接关系。

建议将结果合同明确拆成：

```yaml
terminal_event:
  - FINISH_INTACT
  - EGG_CRACK
  - RIVAL_FINISHED
  - ADMIN_TIMEOUT
  - OTHER_TERMINATION

timing_observability:
  own_finish_observed: boolean
  competing_event_observed: boolean
  administrative_censoring: boolean
```

主终点继续使用全部 episode 作分母，蛋裂直接计失败。

另外，DISCOVERY 中 vx040 的 fbd 与 crack 相加为 0.984，vx042 为 0.977，vx052 为 0.992，显然存在不能仅用舍入解释的剩余事件。应补充这些 episode 的真实终止原因，不能默认它们均为普通超时。

## 3.4 是否需要修改 S(τ)？

我的建议明确：**不要废弃 S(τ)，也不要追溯修改本轮评价定义；下一轮将其纳入约束型多目标晋级判据。**

原指标：

\[
S(\tau)=P(T_{\mathrm{finish}}\leq\tau,\ \mathrm{intact})
\]

已经包含蛋裂惩罚，因为蛋裂不会计为成功。

问题是，它将“完整但晚到”和“直接蛋裂”两种失败都记为零。

对于严格截止时间任务，这可能完全合理；但在竞技任务中，对手也会摔倒、蛋裂或晚到，保留完整完赛能力可能具有额外价值。

因此，不建议简单地增加一个未经标定的惩罚系数：

\[
S(\tau)-\lambda P(\mathrm{crack})
\]

因为没有证据告诉我们 λ 应该是多少，不同 λ 可能直接改变候选排序。

更合适的是约束优化：

\[
\max_{\pi} S_{\pi}(4.65)
\]

满足：

\[
C_{\pi}-C_{\mathrm{ref}}\leq\epsilon_C
\]

\[
F_{\pi}-F_{\mathrm{ref}}\geq-\epsilon_F
\]

以及独立的竞技代理和工程回归要求。

其中 C 为蛋裂率，F 为最终完整完赛率。

需要注意，如果某个评价环境中只有蛋裂和完整完赛两个终局，那么 C 与 F 完全互补，不应将其视为两个独立的统计证据。

## 3.5 对照上一轮建议的训练晋级门

以下仅为反事实对照，不改变本轮预注册结论。

| 上轮建议门槛 | 本轮 vx042 | 判定 |
|---|---:|---|
| S(τ) 提升 ≥5 pp | +40.6 pp | PASS |
| 配对 CI 下界 >0 | +34.0 pp | PASS |
| 蛋裂增量上界 ≤+2 pp | 点估计 +14.5 pp | FAIL |
| house 回归不超过 5 pp | −13.8 pp | FAIL |

因此 vx042 的正式身份应当是：

```yaml
candidate: vx042
timing_pressure_hypothesis: SUPPORTED
speed_mechanism_reference: ACCEPTED
stability_noninferiority: NOT_ESTABLISHED
competitive_promotion: NOT_QUALIFIED
official_submission: NOT_AUTHORIZED
```

**vx042 是非常有研究价值的高速参照臂，但还不是晋级候选。**

---

# R4｜TRAIN-ADMISSION-GATE 与下一轮设计

**裁决：REVISE。暂不建议启动单臂 60 min 训练。**

## 4.1 G0–G6 逐门裁决

| Gate | 当前状态 | 依据及缺口 |
|---|---|---|
| G0 输入有效性 | <text color="warning" weight="medium">CONDITIONAL</text> | 推理证据充分，等价矩阵及训练 rollout 待补 |
| G1 测量有效性 | <text color="warning" weight="medium">PARTIAL</text> | S 有效；竞争终局、t25、剩余事件口径待闭合 |
| G2 代理区分性 | <text color="success" weight="medium">PASS</text> | 4.65 s 在独立池维持区分性，限定 Tier2 |
| G3 机制证据 | <text color="warning" weight="medium">PARTIAL</text> | 已证实速度稳定性权衡，未识别可干预瓶颈 |
| G4 数据隔离 | <text color="success" weight="medium">PASS*</text> | 本轮分池合理；下一候选需新池 |
| G5 训练预注册 | <text color="danger" weight="medium">NOT MET</text> | E0–E2 预注册不能替代训练预注册 |
| G6 owner 授权 | <text color="danger" weight="medium">NOT MET</text> | 现有授权范围为零训练标定 |

G4 的 PASS 依据本轮报告的种子分离事实，未独立核验种子清单及冻结时间。

结论是：**即使 R1-01 只是表述问题，当前也不满足新训练准入条件。**

## 4.2 为什么我不建议现在直接训练

目前至少存在三种可能的真实瓶颈。

<box gap={3}>
  <row align="start">
    <box background="surface-secondary" radius="lg" size="36px" align="center" justify="center"><icon name="gauge" size="xl"/></box>
    <box flex={1} gap={1}>
      **机制 A：固定指令过于粗糙**

      同样的 vx042 在安全状态和临近失稳状态持续使用。通过状态依赖减速，可能无需训练即可减少蛋裂。
    </box>
  </row>
  <row align="start">
    <box background="surface-secondary" radius="lg" size="36px" align="center" justify="center"><icon name="activity" size="xl"/></box>
    <box flex={1} gap={1}>
      **机制 B：现有控制策略的恢复能力不足**

      蛋偏移可以提前观察，但固定权重即使收到减速指令也不能充分恢复。此时训练可能具备明确价值。
    </box>
  </row>
  <row align="start">
    <box background="surface-secondary" radius="lg" size="36px" align="center" justify="center"><icon name="brain" size="xl"/></box>
    <box flex={1} gap={1}>
      **机制 C：策略观测或动作能力不足**

      如果风险出现时已不可逆，或者所需控制信息没有进入策略，单纯增加 PPO 训练时长可能无法解决问题。
    </box>
  </row>
</box>

这三种机制对应的正确研发路线完全不同。

现在开训，相当于未经鉴别就默认问题属于机制 B。

本轮零训练总耗时约 30 min，已经获得远超过单纯观察训练曲线的机制信息。下一轮再投入一次有严格预算的零训练消融具有合理性。

---

## 4.3 推荐下一轮：EGG-E3-CLOSED-LOOP-1

建议下一轮明确命名为：

**E3：速度—稳定性前沿推进与闭环控制机制验证**

范围：

- 零训练；
- 固定 `mv_6e559ee516b8`；
- 零官方提交；
- 零 API 写；
- 建议目标预算 45–60 min，硬上限 90 min；
- owner 单独批准后执行。

### E3-A：历史轨迹机制取证

优先复用 E0–E2 已产生的轨迹，若已有产物仅保存 summary 而缺少逐 tick 信息，必须明确登记后按冻结配置补录。

研究重点是蛋裂发生前的状态，而不是蛋裂瞬间。

建议分析裂蛋前 400、200、100、50 ms 四个观察窗口，结合真实模拟步长转换为 tick，不假定固定频率。

| 信号 | 研究问题 |
|---|---|
| egg_off | 风险是否提前出现 |
| egg_dx、egg_dy | 风险主要来自纵向还是横向 |
| Δegg_off/Δt | 快速恶化是否比静态偏移更有预测价值 |
| 实际前进速度 | 高风险是否与真实速度相关 |
| t25/t50/t75 | 失稳主要集中在哪一赛段 |
| 身体姿态、角速度（如可观测） | 是否存在更早的失稳信号 |
| 当前 feed.vx | 控制输入到风险变化的延迟 |

正负样本应按有效速度、赛段、slot、暴露时间分层，避免把临近终局的失败轨迹与任意成功 tick 直接比较。

不得把同一条轨迹的数百个 tick 当成数百个独立样本。

### E3-B：最小动态控制消融

我建议暂时不要再大量搜索 `clamp(a-b*egg_off)` 里的系数，而是检验几个结构上不同的控制机制。

| Arm | 控制逻辑 | 角色 |
|---|---|---|
| B0 | 固定 vx038 | 稳定参考 |
| B1 | 固定 vx042 | 高速参考 |
| B2 | 固定 vx040 | 中间参考 |
| B3 | 现有 dyn | 历史动态参考 |
| D1 | vx042 + 偏移阈值减速 | 最小闭环 |
| D2 | D1 + 恢复滞回 | 检验控制抖动 |
| D3 | D1 + 偏移增长率预警 | 检验提前干预 |
| D4 | 与 D1 匹配的非状态依赖减速 | 区分闭环收益与单纯平均降速 |

D2、D3 必须先验证部署运行时支持相应状态和时序表达；如果需要修改运行时语义，则独立形成工程候选，不得假设现有提交格式支持。

核心设计如下：

<card gap={2}>
  <title>建议的最小闭环控制状态机</title>
  <caption>概念设计，阈值须通过发现池标定后冻结。</caption>
  <svg viewBox="0 0 340 262" width="100%">
    <rect x="82" y="8" width="176" height="43" rx="8" fill="#8498b5" fillOpacity=".12" stroke="#8498b5"/>
    <text x="170" y="26" fontSize="12" textAnchor="middle" fill="currentColor" fontWeight="bold">观测当前风险</text>
    <text x="170" y="41" fontSize="10" textAnchor="middle" fill="currentColor">egg_off · 增长率 · 赛段</text>
    <path d="M170 51 V67 M165 61 L170 68 L175 61" fill="none" stroke="currentColor" strokeOpacity=".6"/>
    <path d="M170 69 L266 103 L170 137 L74 103 Z" fill="#d59a38" fillOpacity=".09" stroke="#d59a38"/>
    <text x="170" y="100" textAnchor="middle" fill="currentColor" fontSize="11">达到风险</text>
    <text x="170" y="114" textAnchor="middle" fill="currentColor" fontSize="11">触发条件？</text>
    <path d="M74 103 H64 V157 M59 151 L64 158 L69 151" fill="none" stroke="#26946f" strokeWidth="1.5"/>
    <path d="M266 103 H276 V157 M271 151 L276 158 L281 151" fill="none" stroke="#d47458" strokeWidth="1.5"/>
    <text x="43" y="127" fill="#26946f" fontSize="11">否</text>
    <text x="286" y="127" fill="#d47458" fontSize="11">是</text>
    <rect x="5" y="160" width="133" height="50" rx="8" fill="#26946f" fillOpacity=".10" stroke="#26946f"/>
    <text x="71" y="179" fontSize="12" textAnchor="middle" fill="#26946f" fontWeight="bold">高速巡航</text>
    <text x="71" y="196" fontSize="11" textAnchor="middle" fill="currentColor">vx = 0.42</text>
    <rect x="202" y="160" width="133" height="50" rx="8" fill="#d47458" fillOpacity=".10" stroke="#d47458"/>
    <text x="268" y="179" fontSize="12" textAnchor="middle" fill="#d47458" fontWeight="bold">短暂减速恢复</text>
    <text x="268" y="196" fontSize="11" textAnchor="middle" fill="currentColor">vx = v_safe</text>
    <path d="M268 210 V236 H71 V211 M66 218 L71 210 L76 218" stroke="currentColor" strokeOpacity=".5" fill="none" strokeWidth="1.2"/>
    <rect x="107" y="224" width="126" height="23" rx="4" fill="#888888" fillOpacity=".13"/>
    <text x="170" y="239" textAnchor="middle" fontSize="10" fill="currentColor">低于恢复阈值后返回</text>
  </svg>
  <caption>可从 vx038 或更低固定速度选择安全档；触发阈值、恢复阈值及保持时间均不得由确认池反调。</caption>
</card>

这里最重要的其实是 D4。

如果 D1 只是因为平均速度更低而减少蛋裂，那么固定中间速度或者等时长的开环减速也可能达到相同效果。

只有经过匹配的开环对照，才能判断**根据蛋状态选择减速时机本身是否具备增量价值**。

D4 的匹配规则必须由发现池事先确定，不允许使用同一确认局 D1 的未来触发时间作为 D4 的输入。

### E3-C：竞技压力代理标定

建议与机制消融并行推进 Tier3，但不要求立即拥有可下载的真人模型。

优先级如下：

| 优先级 | 对手 | 目的 |
|---|---|---|
| 1 | 冻结 feed038 | 稳定型对手 |
| 2 | 冻结 vx042 | 均衡高速对手 |
| 3 | 冻结 vx046 | 高速高风险对手 |
| 4 | 不同来源的合法可用快速策略 | 降低同源偏差 |
| 5 | 合法可获取的官方对手代理 | 提升外部效度 |

已有 feed038 sparring 得分 0.699 是值得保留的信号，但由于它和候选共享模型权重、控制底盘与策略结构，不能当作独立真人竞争力证明。

建议增加一个特别有价值的基线：**feed038 自对战对称性检查**。核验双侧评分、种子交换、双方失败和平局计量规则。若赛制为非零和计分，不应机械要求总得分等于 1。

### E3-D：建立时间压力曲线，而非单点崇拜

继续保留 4.65 秒作为与 E2 可比较的主要观察点，同时预注册辅助时间带。

| 时间压力 | 角色 |
|---|---|
| 4.30 s | 极限压力 |
| 4.45 s | 高速压力 |
| 4.55 s | 强竞争压力 |
| 4.65 s | 继承主观察点 |
| 4.75 s | 中等压力 |
| 4.85 s | 稳定完赛压力 |

建议输出完整的：

\[
S_\pi(t)=P(T_{\mathrm{finish}}\leq t,\mathrm{intact})
\]

这是一条完整完赛的累积发生曲线，能够保留蛋裂的竞争风险，而不是只比较成功样本的时间中位数。

如果 vx042 在 4.65 秒非常强，但 4.45–4.55 秒几乎没有优势，那么训练目标可能还需要进一步向真实竞争速度带移动。

如果它在多个时间带均有优势，而稳定性损失集中在可识别的少数状态，那么闭环控制更值得优先投入。

---

## 4.4 E3 数据分池建议

建议继续使用上一轮的冻结纪律，以下为新种子区间提案，须先与全仓历史种子清单核对。

| 池 | 建议 seeds | 数量 | 用途 |
|---|---|---:|---|
| HISTORY | 5000–5255 | 256 | 仅探索及机制解释 |
| DISCOVERY | 6000–6063 | 64 | 参数、触发条件标定 |
| SELECTION | 6064–6127 | 64 | 冻结唯一动态候选 |
| CONFIRMATION | 6128–6255 | 128 | 独立确认 |

现有 E2 确认池可以转为历史机制研究材料，但使用后不再承担任何新候选的独立确认责任。

确认池继续采用双侧配对、seed 级 bootstrap 10,000 次，提前冻结 RNG。新增多臂比较应限制主检验数量，避免从多个动态候选中事后挑选显著结果。

如果希望以很严格的蛋裂非劣效界限进行正式确认，需要在 DISCOVERY 测量配对不一致率，再决定 128 seeds 是否足够。不能假设 256 episodes 天然具有证明 2 pp 非劣效性的功效。

## 4.5 E3 预注册判据建议

我建议分为两个不同的门，避免再次将机制研究与竞技晋级混为一谈。

### Gate M：闭环机制成立

相对固定 vx042，检验动态控制能否降低高速代价。

| 指标 | 建议门槛 |
|---|---|
| 蛋裂率变化 | ≤−5 pp，且配对 CI 上界 <0 |
| S(4.65) 变化 | 非劣效下界 ≥−5 pp |
| 与匹配开环对照比较 | 同等计时约束下展示额外护蛋收益 |
| 输入与状态合同 | 全部通过 |
| 结果适用范围 | 冻结权重及指定代理 |

若 S(4.65) 仍约 65%–70%，同时有明显蛋裂下降，便形成了有价值的机制进展，即使尚未取得正式晋级资格。

### Gate P：竞技候选准入

相对 feed038，使用更严格的约束。

| 指标 | 建议门槛 |
|---|---|
| S(4.65) | Δ≥+5 pp，配对 CI 下界 >0 |
| 蛋裂风险 | 增量单侧 95% 上界 ≤+2 pp |
| house:hard | 回归不超过 5 pp |
| Tier3 对手组合 | 预注册聚合得分具有正向改善证据 |
| 单一对手灾难性回归 | 不允许超过预注册容忍界限 |
| 平台状态 | 官方提交前另行解除阻塞 |

Gate M 与 Gate P 应分别登记。M 通过而 P 失败，仍然可以构成成功的机制研究，但不能提交。

以上门槛都是本次提出的设计建议，特别是 5 pp 的机制非劣效界限和 Tier3 聚合规则，需要执行方在预注册前完成可测性及预算评估。

## 4.6 明确停机与训练复开条件

<card gap={2}>
  <title>下一阶段决策树</title>
  <svg viewBox="0 0 340 310" width="100%">
    <rect x="56" y="5" width="228" height="37" rx="7" fill="#8799b5" fillOpacity=".13" stroke="#8799b5"/>
    <text x="170" y="28" fontSize="12" textAnchor="middle" fill="currentColor" fontWeight="bold">E3 零训练机制消融</text>
    <path d="M170 42 V58 M165 52 L170 59 L175 52" stroke="currentColor" strokeOpacity=".5" fill="none"/>
    <rect x="65" y="61" width="210" height="37" rx="7" stroke="#c08b35" fill="#c08b35" fillOpacity=".08"/>
    <text x="170" y="84" fontSize="11" textAnchor="middle" fill="currentColor">能否提前识别失稳风险？</text>
    <path d="M65 79 H44 V119 M39 113 L44 120 L49 113 M170 98 V119 M165 113 L170 120 L175 113" stroke="currentColor" strokeOpacity=".5" fill="none"/>
    <text x="29" y="105" fontSize="10" fill="currentColor">否</text>
    <text x="180" y="111" fontSize="10" fill="currentColor">是</text>
    <rect x="3" y="122" width="99" height="52" rx="7" fill="#888888" fillOpacity=".09" stroke="#888888" strokeOpacity=".6"/>
    <text x="52" y="142" textAnchor="middle" fontSize="10.5" fill="currentColor">复查观测能力</text>
    <text x="52" y="157" textAnchor="middle" fontSize="10.5" fill="currentColor">不盲目训练</text>
    <rect x="118" y="122" width="218" height="52" rx="7" fill="#c08b35" fillOpacity=".08" stroke="#c08b35"/>
    <text x="227" y="143" textAnchor="middle" fontSize="11" fill="currentColor">闭环减速能否改善</text>
    <text x="227" y="158" textAnchor="middle" fontSize="11" fill="currentColor">速度—稳定性前沿？</text>
    <path d="M227 174 V193 H85 V213 M80 207 L85 214 L90 207 M227 193 H257 V213 M252 207 L257 214 L262 207" fill="none" stroke="currentColor" strokeOpacity=".5"/>
    <text x="98" y="207" fontSize="10" fill="currentColor">否</text>
    <text x="268" y="207" fontSize="10" fill="currentColor">是</text>
    <rect x="4" y="216" width="161" height="52" rx="7" fill="#d08244" fillOpacity=".10" stroke="#d08244"/>
    <text x="84" y="236" textAnchor="middle" fontSize="11" fill="currentColor">验证恢复能力瓶颈</text>
    <text x="84" y="253" textAnchor="middle" fontSize="11" fill="currentColor">申请定向训练设计</text>
    <rect x="176" y="216" width="160" height="52" rx="7" fill="#26946f" fillOpacity=".10" stroke="#26946f"/>
    <text x="256" y="236" textAnchor="middle" fontSize="11" fill="currentColor">验证 Tier3 竞技表现</text>
    <text x="256" y="253" textAnchor="middle" fontSize="11" fill="currentColor">优先保留零训练方案</text>
    <text x="170" y="294" fontSize="10.5" textAnchor="middle" fill="currentColor" opacity=".7">任何新训练或提交仍须独立授权</text>
  </svg>
</card>

下一轮停止条件：

| 触发条件 | 处置 |
|---|---|
| 有效输入不符合设计 | 立即停止 |
| TS/Python 状态语义不一致 | 立即停止 |
| 未解释终局事件或计时错误 | 停止确认阶段 |
| 风险信号仅在不可逆时刻出现 | 关闭当前阈值控制假设 |
| D1–D3 不优于匹配开环控制 | 不宣称闭环机制有效 |
| 机制提升但竞技门失败 | 记录机制成功，不提交 |
| 所有候选均不达门 | 结束本轮，不追加公式 |
| 90 min 硬预算耗尽 | 停止，不自动扩容 |
| 置信区间无法证明非劣效 | INCONCLUSIVE，不放宽门槛 |
| 平台异常未澄清 | 保持零官方提交 |

如果 E3 证明风险可以提前识别，但现有冻结策略在收到有效减速指令后依然缺乏恢复能力，那么我会支持下一轮进入专门的训练设计评审。

此时训练假设应从：

> 将固定 vx 提高至 0.42，训练 60 min。

改成：

> 针对已识别的高速失稳及恢复不足，验证训练能否在保留限时完赛能力的同时，降低完整轨迹蛋裂风险。

两者的研究价值有本质差异。

---

# R5｜总体裁决、既有结论影响与残余问题

**总体裁决：REVISE。允许在完成记录及测量口径整改后收口，不要求无理由重跑整个 E0–E2。**

## 5.1 本轮对 K126 及上一轮结论的影响

| 既有结论 | 本轮影响 |
|---|---|
| K126 feed 覆盖根因 | 强化支持 |
| 原 R1 未形成有效速度训练干预 | 保持 |
| 固定策略对有效 vx 敏感 | 独立新池进一步支持 |
| 原训练 TS 饱和 | 不改变 |
| house:hard 不能独立承担晋级 | 获得更强证据 |
| 当前模型存在速度潜力 | 获得限定性支持 |
| 高速稳定性是关键研究问题 | 从推测升级为量化权衡证据 |
| 0.38 是最佳竞技速度 | 仍未证明 |
| dyn 已优于固定速度 | 仍未证明 |
| dyn 研究路线应关闭 | 不支持关闭 |
| 4.65 可作为计时压力代理 | CONFIRM |
| vx042 是正式竞技晋级候选 | REJECT |
| 直接启动 60 min 新训练 | 暂不支持 |
| 平台 retired 异常 | 独立保持 OPEN |

## 5.2 必须整改项

| ID | 等级 | 整改要求 |
|---|---|---|
| E3-R01 | P1 | 补充 E0 等价路径 feed/command/effective 输入矩阵 |
| E3-R02 | P1 | 分离蛋裂竞争终局与普通截尾，闭合各臂剩余事件 |
| E3-R03 | P2 | 核实 t25 占比 0.21 及 −0.012 的统计口径 |
| E3-R04 | P2 | 明确 Pareto 目标向量及未舍入比较规则 |
| E3-R05 | P2 | 将 H-E01 原判据与广义速度潜力解释分离 |
| E3-R06 | P2 | H-E02 区分 vx 单调性、偏移风险与提前可恢复性 |
| E3-R07 | P2 | 更正 dyn 与 vx036 的“同 fbd”表述 |
| E3-R08 | P2 | 补充 3×3 配对迁移矩阵及副指标配对不确定性 |

P1 不必自动触发整轮重跑。若原始证据能够确认仅为摘要问题，可通过更正记录关闭；如果发现实际执行或计量错误，则必须按影响范围重新判定对应结果。

## 5.3 残余未解释项

| 假设 | 状态 |
|---|---|
| 蛋裂主要由哪种方向的偏移引起 | OPEN |
| egg_off 是否具有足够提前量 | OPEN |
| 高风险轨迹是否可通过减速恢复 | OPEN |
| 当前策略高速收益集中在哪个赛段 | OPEN |
| vx042 的突破是否能迁移至 4.45–4.55 s | OPEN |
| dyn 是否被当前线性公式结构限制 | OPEN |
| 固定权重的真实速度稳定性上界 | OPEN |
| 同源 sparring 能否预测真人竞技 | OPEN |
| 新训练能否推进 Pareto 前沿 | UNTESTED |
| 平台部署生命周期机制 | OPEN |

---

# 最终五轮裁决总表

| 轮次 | 裁决 | 结论 |
|---|---|---|
| R1 输入有效性 | REVISE | 推理路径条件通过，补等价证据及训练路径 |
| R2 机制与阈值 | REVISE | τ*=4.65 合理，机制解释需分层 |
| R3 确认实验 | CONFIRM | 保留主终点 SUPPORTED，不授予竞技晋级 |
| R4 训练准入 | REVISE | 先执行 E3 机制与代理消融 |
| R5 研究收口 | REVISE | 完成整改后收口，研究线开放 |

## 机器可读正式裁决

```json
{
  "review_id": "EGG-RUN-E0-E2-CLOSE-1",
  "review_date": "2026-12-25",
  "protocol": "SOP_V2",
  "overall_verdict": "REVISE",
  "close_disposition": "CLOSE_AFTER_EVIDENCE_AND_RECORD_CORRECTIONS",
  "research_line": "OPEN",
  "review_scope": {
    "reported_commits": [
      "fd68eb46",
      "3266b970"
    ],
    "evidence": "SUPPLIED_FROZEN_RESULTS",
    "independent_repository_inspection": false,
    "independent_execution": false,
    "preregistration_chronology_verified": false
  },
  "round_verdicts": {
    "R1": "REVISE",
    "R2": "REVISE",
    "R3": "CONFIRM",
    "R4": "REVISE",
    "R5": "REVISE"
  },
  "primary_endpoint": {
    "metric": "S_tau",
    "tau_seconds": 4.65,
    "candidate": "vx042",
    "reference": "feed038",
    "paired_seeds": 128,
    "episodes_per_arm": 256,
    "candidate_score": 0.691,
    "reference_score": 0.285,
    "delta": 0.406,
    "ci95": [0.340, 0.473],
    "verdict": "SUPPORTED",
    "scope": "TIER2_TIMING_PRESSURE_ONLY",
    "retrospective_threshold_change": false
  },
  "secondary_findings": {
    "finish_by_deadline_delta": -0.145,
    "crack_rate_delta": 0.145,
    "conditional_finish_median_delta_seconds": -0.14,
    "house_hard_delta": -0.138,
    "feed038_sparring_score": 0.699,
    "stability_noninferiority": "NOT_ESTABLISHED",
    "competitive_superiority": "NOT_ESTABLISHED",
    "competitive_promotion": "NOT_QUALIFIED"
  },
  "gate_status": {
    "G0_INFERENCE": "CONDITIONAL_PASS",
    "G0_TRAINING": "PENDING",
    "G1": "PARTIAL",
    "G2": "PASS_TIER2_ONLY",
    "G3": "PARTIAL",
    "G4": "PASS_REPORTED_CURRENT_ROUND",
    "G5": "NOT_MET",
    "G6": "NOT_MET"
  },
  "mechanism_findings": {
    "effective_speed_response": "SUPPORTED",
    "speed_stability_tradeoff": "SUPPORTED",
    "early_crack_predictability": "OPEN",
    "closed_loop_recoverability": "OPEN",
    "startup_bottleneck": "UNRESOLVED",
    "dynamic_control_superiority": "NOT_ESTABLISHED",
    "training_frontier_improvement": "UNTESTED"
  },
  "required_corrections": {
    "P1": [
      "E3-R01",
      "E3-R02"
    ],
    "P2": [
      "E3-R03",
      "E3-R04",
      "E3-R05",
      "E3-R06",
      "E3-R07",
      "E3-R08"
    ]
  },
  "next_recommended_phase": {
    "id": "EGG-E3-CLOSED-LOOP-1",
    "type": "ZERO_TRAINING_MECHANISM_ABLATION",
    "frozen_model": "mv_6e559ee516b8",
    "stable_reference": "feed038",
    "fast_reference": "vx042",
    "target_budget_minutes": 60,
    "proposed_hard_cap_minutes": 90,
    "requires_separate_owner_approval": true,
    "execution_authorized": false
  },
  "platform": {
    "incident": "EGG-PLATFORM-01",
    "status": "OPEN",
    "root_cause": "UNKNOWN",
    "deployment_gate": "BLOCKED"
  },
  "authorization": {
    "new_training": "NOT_AUTHORIZED",
    "additional_submission": "NOT_AUTHORIZED",
    "additional_api_writes": "NOT_AUTHORIZED",
    "max_training_minutes": 0,
    "max_submit_calls": 0,
    "automatic_retries": false
  }
}
```

# 给执行 Agent 的回执

<WritingBlock id="84162" variant="standard">【EGG-RUN-E0-E2-CLOSE-1｜REVISE 后收口】

一、接受 E2 原预注册主终点 SUPPORTED：vx042 相对 feed038 的 S(4.65) 提升 +0.406，95% CI [+0.340,+0.473]。该结论严格限定为冻结权重下的 Tier2 计时压力代理，不扩大解释为竞技优势、模型总体改进或提交资格。

二、接受速度—稳定性权衡已获得量化证据。vx042 登记为高速机制参照臂，feed038 保留稳定参照臂。禁止因计时主终点通过而忽略 fbd、蛋裂率及 house 回归。

三、完成 E3-R01..08 整改，优先关闭两项 P1：

1. E3-R01：提供 E0 等价路径的 feed.vx、command.vx、实际 obs、轨迹哈希完整矩阵，澄清不同 feed 值与不同被覆盖 command 值的区别。
2. E3-R02：闭合所有臂终局计量，分离蛋裂竞争事件、对手先到及普通行政截尾；补充未由 fbd/crack 解释的剩余事件。

其余整改包括 t25 比率及差值口径、Pareto 目标向量、H-E01/H-E02 机制解释、dyn 对照描述、3×3 配对迁移矩阵和副指标配对不确定性。

不改原预注册门、不修改原始历史结论、不将事后分析冒充确认性证据。若仅为记录问题，可定点整改收口；若发现真实计量或执行错误，按影响范围重新送审。

四、下一轮仅先编制 EGG-E3-CLOSED-LOOP-1 设计书，聚焦：

- 历史风险信号提前量与可恢复性；
- 固定 vx038/vx040/vx042、原 dyn 及最小动态闭环消融；
- 匹配平均降速或减速时长的非状态依赖开环对照；
- 4.30–4.85 s 时间压力曲线；
- 冻结对手组合与 Tier3 代理效度；
- 独立 Gate M 机制成立门与 Gate P 竞技晋级门；
- 新种子隔离、配对统计、预注册、预算及停机规则。

固定权重 mv_6e559ee516b8，建议目标预算 60 min、硬上限 90 min。该预算为设计提案，非执行授权。

五、当前 G0–G6 不满足全部训练准入条件。禁止启动 train.py 新训练、禁止任何官方提交及 API 写入。EGG-PLATFORM-01 保持 OPEN，平台异常独立隔离。

本轮完成记录整改与下一轮设计后提交 owner 审批，不自行扩展实验范围。
</WritingBlock>

---

**最后，我建议调整 Egg Run 整条研究线的技术目标。**

最初我们试图回答的是：怎样让鸭子跑得更快？现在通过 E0–E2，已经知道冻结模型可以跑得更快，甚至在发现池的部分成功轨迹中能够达到 4.26 秒的完赛中位数，但对应着 67.2% 的蛋裂率。

接下来真正值得研究的问题是：

**能否让鸭子在安全时充分使用高速能力，在即将失稳时提前恢复，而不是整场比赛都为最危险的那几个瞬间牺牲速度？**

如果零训练闭环能够做到，就节省训练成本并获得可解释的控制机制。如果做不到，也能够据此识别真正需要强化学习解决的问题。届时的 60 min 训练将不再是一次盲目的参数尝试，而是一次有明确机制依据、明确反事实对照和明确停机条件的研究实验。