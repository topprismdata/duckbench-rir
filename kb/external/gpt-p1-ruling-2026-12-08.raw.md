# GPT P1 评审回复
会话: 6b0fabda-7200-83ea-ab8e-bce1c1e23c8d
抓取: backend-api Bearer, 2026-12-08T07:47:16.313Z

===== MSG 1 =====
# SUMO P1 计划 · 五轮批判性评审

**评审对象：** `SUMO_P1_PLAN.md`  
**评审日期：** 2026-12-08  
**评审范围：** S0–S5 战术搜索、G-SUMO-PROXY、统计设计、提交治理、执行纪律。  
**评审方式：** 五轮递进式独立审查，后一轮以前一轮提出的修订为前提，最终形成统一执行合同。

首先肯定 P0 带来的实质性进展：UNBOUND 的问题已经从宽泛的「节点切换截断」收敛到具体的「跌倒进入 recover 时终止训练 episode」。这是一个重要的证据修正，后续不能再沿用此前过于宽泛的 H01 假设。

但 P1 计划目前存在几个足以导致实验结论失效的问题。其中最严重的两个是：

- **你试图解决 House-to-Player 迁移失败，却依然使用纯 House/Stand 对手池作为新竞技门禁。**
- **部分 T1–T4 战术的代码修改方向与设计意图不一致，甚至可能存在不可达分支。**

如果不修复这两点，即使全部 G0–G6 通过，也可能再次得到一个本地高分、官方垫底的策略。

本次评审依据你提交的计划全文和 P0 摘要，不将尚未独立读取的源码、运行日志和完整合同视为已复验材料。

---

# Round 1 / 5：战术语义与可执行性审查

<row>
  <text weight="medium">本轮裁决</text>
  <spacer/>
  <badge color="danger">REWORK_REQUIRED</badge>
</row>

## R1-01：T2 的 push 退出条件存在方向错误

**严重度：P0**

原条件：

\[
d_{\mathrm{old}}=\min(0.30,r-0.14)
\]

新条件：

\[
d_{\mathrm{new}}=\min(0.25,r-0.10)
\]

你将其描述为「退出放宽，接战后多停留一拍」。

实际并非如此。

| 时间 | Ring | 原退出阈值 | T2 退出阈值 | 实际效果 |
|---:|---:|---:|---:|---|
| 0–15s | 0.50 | 0.30 | 0.25 | 提前撤退 |
| 16s | 0.46 | 0.30 | 0.25 | 提前撤退 |
| 17s | 0.42 | 0.28 | 0.25 | 提前撤退 |
| 18s | 0.38 | 0.24 | 0.25 | 延迟撤退 |
| 19s | 0.34 | 0.20 | 0.24 | 延迟撤退 |
| 20s | 0.30 | 0.16 | 0.20 | 延迟撤退 |

<card gap={2}>
  <title size="md">T2 实际退出边界</title>
  <Chart content={{"chartType":"line","xKey":"t","xAxisLabel":"比赛时间（秒）","series":[{"dataKey":"old","label":"Stock 退出阈值"},{"dataKey":"new","label":"T2 退出阈值"}],"data":[{"t":0,"old":0.3,"new":0.25},{"t":5,"old":0.3,"new":0.25},{"t":10,"old":0.3,"new":0.25},{"t":15,"old":0.3,"new":0.25},{"t":16,"old":0.3,"new":0.25},{"t":17,"old":0.28,"new":0.25},{"t":17.75,"old":0.25,"new":0.25},{"t":18,"old":0.24,"new":0.25},{"t":19,"old":0.2,"new":0.24},{"t":20,"old":0.16,"new":0.2}]}}/>
  <caption>前期更保守，约 17.75s 后反而更加激进，与原设计描述不一致。</caption>
</card>

**修订要求：**

T2 首轮保留 stock push 退出条件，只修改接战资格。

原因是机会进攻的核心假设应当是「更好的接战选择」，而不是同时混入更长的进攻驻留时间。

若需要研究延迟退出，另立 T2b，不在首轮发射。

此外，距离阈值改变不能直接推导出「多停留一拍」。驻留时间必须从实际轨迹测量。

## R1-02：T3 残局分支可能完全不可达

**严重度：P0**

Stock 接战条件包含 `t < 14`，而 T3 希望在 `t >= 17` 时重新允许接战。

如果只是把新条件附加到原表达式，可能得到：

```text
t < 14 AND t >= 17
```

该分支永远不成立。

另外，`cd > 0.15` 并不能单独证明我方处于近心劣势。它最多说明 `cd` 所描述的量超过某个阈值。

即使 `cd` 确实是自身到中心的距离，也还需要对手到中心的距离，才能判断胜负态势。

**修订要求：**

先定义实际可用的近心领先量：

\[
L=d_{\mathrm{opp}}-d_{\mathrm{self}}
\]

若 DSL 无法合法计算该量，就不能将 T3 描述为「按近心领先或落后决策」。

允许降级为纯时间驱动的残局策略，但必须在筛选之前重新命名、重新登记研究假设并冻结，而不能静默采用近似表达式。

T3 应包含两个互斥的逻辑入口：

```text
early_push = stock_early_conditions

late_push = late_time
            AND confirmed_trailing
            AND sufficient_safety_margin
            AND valid_engagement_geometry

allow_push = early_push OR late_push
```

这是语义伪代码，不是已经验证可由 kit 编译的 DSL。

## R1-03：T1 的迟滞设计没有充分证据

**严重度：P1**

把 `face → home` 的阈值从 0.12 改为 0.16，确实会改变节点驻留行为，但不一定减少抖动。

需要同时知道：

- `home → face` 的入口条件。
- `face → home` 的所有退出条件。
- 同一 tick 中多个条件成立时的优先级。
- `cd` 的真实物理语义。

迟滞必须由入口和出口共同形成，而不是只改变一个阈值就宣称实现迟滞。

**修订：**T1 首轮只收紧接战距离和时间窗，其他状态转换保持 S0。迟滞改动待 H05 基线测量后另行实验。

## R1-04：T4 实际上可能只是 T1 的另一组参数

**严重度：P1**

T1 和 T4 都在做更保守的接战选择。T4 新增的 `fresh`、`ob`、`outward` 条件，与 stock 已有条件也高度重合。

这不足以构成一个真正独立的反击型战术族。

反击的关键区别应当是：**对手正在主动接近时，我方才触发攻击。**

`fresh` 表示信息新鲜度，不等于对手接近速度；`ob` 表示相对方位，也不等于对手进攻意图。

如果现有 DSL 无法观察对手接近趋势，T4 应改名为 `Alignment-Gated Push`（方位门控进攻），不能宣称实现了反击控制器。

## R1-05：缺少一个极具诊断价值的战术负对照

**严重度：P1**

建议增加：

**S6 / T0：No-Push Center Baseline**

固定 M1 权重、库动作和恢复能力，禁止主动进入 push，其余尽量保持不变。

这个策略不是为了直接争冠，而是为了测量：

> 当前主动接战机制，究竟为我方创造了收益，还是制造了额外失败？

如果 No-Push 在多个对手族上超过 Stock，就说明现有主动接战至少在这些条件下存在负收益。

若它表现很差，也可以排除「只守中心就能获胜」的简单假设。

### Round 1 修订后的战术矩阵

| 实验 | 战术 | 首轮主要干预 |
|---|---|---|
| S0 | Stock | 不变 |
| S1 | Center Defender | 收紧接战时机与距离 |
| S2 | Opportunistic Push | 收紧接战资格，退出保持 stock |
| S3 | Endgame Controller | 合法、可达的独立残局入口 |
| S4 | Counterattack / Alignment-Gated | 依据实际 DSL 能力命名 |
| S5 | Medium program | 兼容性条件实验 |
| S6 | No-Push | 禁止主动接战，诊断负对照 |

所有候选都必须先通过**静态语义验证和实际状态可达性验证**，而不仅是 TS validator 编译通过。

**本轮结论：常量草案不能直接冻结。完成 R1-01 至 R1-05 后，战术搜索设计可以进入下一轮。**

---

# Round 2 / 5：对手分布与竞技代理有效性审查

<row>
  <text weight="medium">本轮裁决</text>
  <spacer/>
  <badge color="danger">REWORK_REQUIRED</badge>
</row>

这是五轮评审中最重要的一轮。即使 Round 1 全部完成，如果对手分布没有修正，P1 仍然不能实现原始研究目标。

## R2-01：P1-01 没有真正解决 House-to-Player 迁移问题

**严重度：P0**

当前对手池：

| 对手 | 权重 | 竞技预测价值 |
|---|---:|---|
| house:easy | 25% | 可能较低 |
| house:medium | 25% | 已出现饱和迹象 |
| house:hard | 25% | 基础能力回归 |
| stand | 25% | 功能诊断，而非充分竞技对照 |

问题在于，你给予 `stand` 和 `house:hard` 相同的主选拔权重。

假设出现以下结果：

| 对手 | S0 得分率 | 候选得分率 | Δ |
|---|---:|---:|---:|
| easy | 0.90 | 1.00 | +0.10 |
| medium | 0.90 | 0.95 | +0.05 |
| hard | 0.90 | 0.85 | −0.05 |
| stand | 0.80 | 1.00 | +0.20 |
| 等权平均 | 0.875 | 0.950 | **+0.075** |

这是一个假想反例，不是实测数据。

该候选能够通过当前 G1、G3、G4 的点估计门槛，但它实际上降低了面对最强 House 对手的表现，而且完全没有证明对玩家策略的迁移能力。

**这是一个门禁设计漏洞，而不是统计样本不足的问题。增加种子数量不能解决它。**

## R2-02：将对手池分为三个职责不同的集合

必须修改 §1 固定资产和 §4 评估协议。

<box border radius="lg" padding={3} gap={3}>
  <box gap={1}>
    **Pool A · Diagnostic**

    <caption>功能验证、动作诊断、基础回归</caption>
    <row wrap="wrap">
      <box border radius="md" padding={2}>stand</box>
      <box border radius="md" padding={2}>house:easy</box>
      <box border radius="md" padding={2}>house:medium</box>
    </row>
  </box>
  <divider/>
  <box gap={1}>
    **Pool B · Competitive Proxy**

    <caption>用于 screening 和 confirmation 主选拔</caption>
    <row wrap="wrap">
      <box border radius="md" padding={2}>house:hard</box>
      <box border radius="md" padding={2}>M1</box>
      <box border radius="md" padding={2}>M2</box>
      <box border radius="md" padding={2}>M3</box>
      <box border radius="md" padding={2}>独立战术对手</box>
    </row>
  </box>
  <divider/>
  <box gap={1}>
    **Pool C · Held-out Tactics**

    <caption>只在最终验收使用，不参与候选选择和参数设计</caption>
    <row wrap="wrap">
      <box border radius="md" padding={2}>未参与搜索的战术族 A</box>
      <box border radius="md" padding={2}>未参与搜索的战术族 B</box>
    </row>
  </box>
</box>

执行约束：

| 对手池 | 用于训练 | 用于候选选择 | 用于最终验证 |
|---|---|---|---|
| A | 否 | 否 | 基础回归 |
| B | P1 不训练 | 是 | 是 |
| C | 否 | 否 | 是 |

Pool B 内的 M1/M2/M3 应作为一个历史 RL 策略族，而不是三个完全独立的战术族。

否则，这三个高度相关的 checkpoint 会在等权计算中获得不合理的三倍权重。

建议 Pool B 按以下初始族权重冻结：

| 对手族 | 权重 |
|---|---:|
| House hard | 25% |
| 历史 RL 策略族 M1/M2/M3 | 25% |
| 独立中心控制型 | 25% |
| 独立主动进攻型 | 25% |

这些权重是我的预注册设计建议，不是已知的官方玩家分布。

## R2-03：不需要重新建设 League

继续维持你之前的原则。

- 复用 kit 原生 `OPPONENT` 和 `submissions/<label>`。
- 复用本地已有 M1/M2/M3 完整提交物。
- 增加少量合法、固定的战术对照程序。
- 不建设自动联赛调度器、动态 Elo 服务或复杂对手生成系统。

对于独立战术对手，允许使用官方库 moves 或历史 policy 加不同战术程序。但必须经过 G0 验证，并冻结完整策略哈希。

Pool B、Pool C 的对照程序不能直接使用正在参评的 S1–S6 候选作为唯一对手。

否则会出现候选集既是选手又是考试题的循环依赖。

## R2-04：修复 G5 的定义

**严重度：P0**

原计划：

> final 种子池独立，对手构成不变。

这只能检验种子泛化，不能检验对手泛化。

必须拆成：

| Gate | 验证对象 |
|---|---|
| G5a | 同一对手池、独立种子泛化 |
| G5b | 独立战术族、独立种子泛化 |

只有 G5a 通过，最多能够声明：

`IN_DISTRIBUTION_GENERALIZATION_PASS`

只有 G5a 和 G5b 都通过，才可以声明：

`PROVISIONAL_COMPETITIVE_PROXY_PASS`

即使两者通过，也不能声明已经验证了真实 player-board 预测能力。

## R2-05：对手池缺失时如何避免新的死循环？

如果 M2/M3 不具备完整可运行的提交资产，或者独立战术对手无法合法构建：

允许继续执行有限的 House-only 战术研究，但必须明确：

```yaml
evaluation_scope: HOUSE_ONLY_DIAGNOSTIC
competitive_proxy: BLOCKED
submission_eligible: false
md0_status: BLOCKED
```

不允许为了完成计划，把缺失的对手偷偷替换成更多 House seeds。

**本轮结论：原对手池必须重构，否则 P1 只能作为 House 战术探索，不能作为竞技晋级实验。**

---

# Round 3 / 5：统计门禁、种子池及选择偏差审查

<row>
  <text weight="medium">本轮裁决</text>
  <spacer/>
  <badge color="warning">CONDITIONAL_PASS</badge>
</row>

总体认可 400–407、410–441、500–563 三阶段种子隔离思路。但当前统计设计仍然需要修订。

## R3-01：8 seeds screening 不适合作为否定性门禁

你的 screening 规模是每对手 8 seeds × 2 换边。

它适合回答：

> 哪两个候选值得投入更多评估资源？

不适合回答：

> 战术层是否存在独立优化价值？

在 8 seeds 下，小幅改善可能被抽样波动掩盖。特别是 Sumo 的结果是胜、平、负离散值，而且换边结果可能高度相关。

下面是配对增益检测的近似功效计算。假设独立统计单位是每个 seed 的跨对手族、双出生位加权平均差值，显著性水平采用双侧 5%，功效目标为 80%。

{@body const [sd,setSd]=DIL.useState(0.20)}
{@body const [effect,setEffect]=DIL.useState(0.05)}
{@body const required=Math.ceil(Math.pow((1.96+0.842)*sd/effect,2))}
<card gap={3}>
  <title size="md">配对评估样本量规划器</title>
  <row align="center">
    <label>配对差值标准差</label>
    <spacer/>
    **{sd.toFixed(2)}**
  </row>
  <slider min={0.05} max={0.5} step={0.01} value={sd} onChange={setSd}/>
  <row align="center">
    <label>希望检测的得分改善</label>
    <spacer/>
    **{effect.toFixed(3)} pts/round**
  </row>
  <slider min={0.025} max={0.15} step={0.005} value={effect} onChange={setEffect}/>
  <divider/>
  <caption>近似所需独立配对种子数量</caption>
  <title size="2xl" color="default">{required}</title>
  {#each [{n:8,t:"Screening"},{n:32,t:"Confirmation"},{n:64,t:"Final"}] as r}
    <row align="center">
      <box width="104px">
        <text size="sm">{r.t}</text>
      </box>
      <box height="10px" radius="full" background="#88888820" flex={1}>
        <box height="10px" radius="full" background={r.n>=required?"#269477":"#899CB2"} width={`${Math.min(100,r.n/required*100)}%`}/>
      </box>
      <text size="sm" tabularNums={true}>{r.n}</text>
    </row>
  {/each}
  <caption>正态近似，仅用于预算规划；实际功效取决于离散结果分布、配对相关性和统计方法，不代替正式 bootstrap 验证。</caption>
</card>

例如，目标改善为 0.05：

| 配对标准差 | 近似所需 seeds |
|---:|---:|
| 0.10 | 32 |
| 0.15 | 71 |
| 0.20 | 126 |
| 0.30 | 283 |

因此，32 seeds 和 64 seeds 是否足够，不能在没有配对方差估计的情况下提前宣布。

强化学习可靠评估研究也强调，有限实验次数下的聚合指标必须伴随不确定性估计。<Cite refs={["turn815412academia24","turn815412search3"]}/>

## R3-02：Screening 不使用 G1 作为硬淘汰线

原 §7：

> screening 全部变体 G1 不达标 → 战术层无独立价值。

**拒绝该条款。**

必须修改为：

```text
SCREENING:
    排除 G0 失败及明显退化候选；
    按冻结的跨对手族配对得分排名；
    最多选两个候选进入 confirmation。

若没有候选显示足够研究潜力：
    停止当前战术搜索；
    结论 = NO_SUPPORTED_CANDIDATE_FOUND；
    不得结论 = TACTICAL_LAYER_HAS_NO_VALUE。
```

这是从统计上的「未发现证据」到科学上的「证明不存在」的区别。

## R3-03：G1/G2 阈值原则上合理，但需要明确声明范围

保留原建议：

- G1：配对平均改善 ≥0.05 pts/round。
- G2：配对改善的 95% CI 下界大于 0。

但这两个条件联合通过，只能证明：

> 观察到的改善达到 0.05，且存在统计证据表明真实改善大于零。

不能证明真实改善至少为 0.05。

如果希望证明后者，就必须要求 CI 下界也达到 0.05，这会显著增加评估成本。

我建议 P1 继续采用原 G1/G2 组合，不必过度提高门槛。

## R3-04：Bootstrap 必须保留正确的依赖结构

原方案只写了「逐种子配对差 bootstrap」，不够明确。

建议冻结如下计算定义。

设：

- \(i\)：seed。
- \(j\)：对手族。
- \(o\)：该族内部对手。
- \(b\)：两个出生位。
- \(Y\)：比赛得分，取 0、0.5、1。

先计算候选与 S0 的配对差：

\[
D_{i,o,b}=Y^{cand}_{i,o,b}-Y^{S0}_{i,o,b}
\]

对双出生位求平均，对对手族内部求平均，最后按冻结的对手族权重聚合，得到每个 seed 的 \(D_i\)。

\[
\widehat{\Delta}=\frac{1}{N}\sum_{i=1}^{N}D_i
\]

如果各对手复用相同 seed，应以完整 seed block 为单位进行 bootstrap，保留该 seed 内所有相关对局。

不要把以下数据当作彼此独立的样本：

- 同一 seed 的两个出生位。
- 同一 seed 下多个对手。
- 候选与基线的同条件对局。

建议 bootstrap 10,000 次，固定 bootstrap RNG seed，保存原始配对矩阵。

这是具体实施建议，不需要额外引入大型统计框架。

## R3-05：G3/G4 是回归保护，不是已经证明的非劣效

| Gate | 原门槛 | 裁决 |
|---|---|---|
| G3 | 任意对手族降幅 ≤0.10 | 保留为经验风险上限 |
| G4 | House hard 降幅 ≤0.05 | 保留为经验风险上限 |

需要额外输出每个对手族的配对差及 CI。

如果某对手族的点估计通过，但区间仍包含大幅退化，必须标记：

`NONINFERIORITY_UNESTABLISHED`

不能宣称已经统计证明「无实质性退化」。

是否进一步升级为正式非劣效门，应在实验前依据资源和风险预算决定；不能看见候选结果后再选择。

## R3-06：Final 必须重新执行核心门禁

当前方案只在 final 阶段检查 G5 增益方向一致。

这太宽松。

例如：

- Confirmation：Δ = +0.08，CI 排除零。
- Final：Δ = +0.001，CI 大幅跨零。

按照「方向一致」规则，仍然可以通过。但这样的结果不足以支持消耗珍贵的正式提交额度。

**修订：**

Confirmation 最终选定唯一候选 S*，然后冻结其完整工件。

Final 在未见种子上重新执行 G1/G2/G3/G4，并执行独立对手族 G5b 和 G6。

G5b 初始要求建议为：

- 留出战术族整体点估计改善大于零。
- 任一留出族点估计降幅不超过 0.10。
- 报告配对 CI，不隐瞒不确定性。

Final 失败后不得回到同一个 final pool 选择第二名候选。

## R3-07：修订种子池及成本计算

| 阶段 | 种子池 | 候选数量 | 决策职责 |
|---|---|---:|---|
| Dry-run | 预先指定独立小池 | 全部 | 合法性、分支覆盖 |
| Screening | 400–407 | 全部 | 粗筛 |
| Confirmation | 410–441 | 最多 2 | 选定唯一 S* |
| Final A | 500–563 | 1 | 独立种子核心门 |
| Final B | 500–563 | 1 | 独立对手族泛化 |

原有种子编号可保留，但还需要核对：

1. seed 是否实际传入环境 RNG，而不是只用于日志命名。
2. 是否存在 seed 截断、取模或映射碰撞。
3. 这些种子是否曾被其他相关战术实验使用。
4. 双出生位是否真正交换初始位置与对应角色。
5. `--opponent` 重复参数是否实际累计，而不是仅保留最后一个。

连续编号本身不是问题，关键是实际独立性和没有被用于适应性选择。

**本轮结论：保留三阶段框架，修改统计单位、筛选职责和最终门禁。样本量必须标记为待功效验证，不能承诺足够。**

---

# Round 4 / 5：工件一致性、S5 兼容性和提交治理审查

<row>
  <text weight="medium">本轮裁决</text>
  <spacer/>
  <badge color="warning">CONDITIONAL_PASS</badge>
</row>

## R4-01：S0 与候选使用不同评估入口，存在潜在混杂

**严重度：P0**

你的命令模板中：

- S0 使用 `--submission`。
- S1–S4 使用 `--program + --policy`。

即使 P0 已证明冻结 M1 训练绑定与提交绑定一致，也不能自动证明这两个评估入口在修改后的程序上完全等价。

必须在正式 screening 之前做一个入口等价性实验。

| 对照 | Program | Policy | 入口 |
|---|---|---|---|
| ID-A | 冻结 S0 | M1 | `--submission` |
| ID-B | 冻结 S0 | M1 | `--program + --policy` |

比较：

- 编译后 program。
- 节点与 move pin 绑定。
- 库动作参数。
- 实际 observation schema。
- 逐节点轨迹。
- 最终比赛结果。

如果两条路径在确定性条件下不一致，必须先解决差异。

更推荐的办法是：**所有候选先导出为完整 submission 工件，然后统一使用 `--submission` 评估。**

这样 G6 不再只是最后一次形式检查，而是从一开始就约束真正的参评对象。

## R4-02：G0 缺少战术语义验收

TS validator 通过只能说明 DSL 语法和部分结构合法，不能证明战术按预期运行。

建议拆分：

| 子门 | 验证内容 |
|---|---|
| G0a | Schema、DSL、validator |
| G0b | Policy、节点、库 pins 完整性 |
| G0c | 允许修改范围的 structural diff |
| G0d | 战术分支可达性与触发优先级 |
| G0e | 完整比赛合法运行 |
| G0f | 评估入口及导出一致性 |

对于 T3，至少需要证明其晚期接战分支在构造满足条件的测试状态中可以触发，而不是仅仅在代码文本中存在。

若自然比赛中未触发，也应报告实际覆盖率，不得把零覆盖策略宣称为已验证战术。

## R4-03：S5 取消预判基本正确，但存在语义误述

你写道：

> medium 程序节点集与 M1 训练节点不重合。

按照你自己给出的节点列表，它们至少共享 `home` 和 `find` 两个名称。

因此应修改为：

> 节点集合部分重合，但缺少 M1 的 face/push 对应节点；完整绑定关系和动作语义不兼容，预期不能进行等价的零训练移植。

更重要的是：即使两个程序都有名为 `home` 的节点，也不能证明其 command、observation 分布和行为目标一致。

S5 四查顺序调整为：

| 顺序 | 检查项 |
|---:|---|
| 1 | Program schema、节点集合及节点语义 |
| 2 | Command/feed、move 绑定与控制职责 |
| 3 | Observation 维度、顺序、归一化及坐标语义 |
| 4 | 完整导出、validator 与实际运行 |

**61 维相同只是必要条件，不是充分条件。**

如果 S5 需要将 `shove → push`、`seek → face` 等节点重新映射，就已经不是原始 Medium program 的直接移植。

本轮建议取消 S5 候选资格，并保留 Medium 作为独立对手或战术参考，前提是其工件合法且可运行。

不需要为了凑齐 S0–S5 而强行实现 S5。

## R4-04：平台三规则必须前移，但不能阻塞本地研究

原计划只要求第一次正式提交之前关闭 §F-1。

我的修订是：

| 时间点 | 要求 |
|---|---|
| P1 发射前 | 完成一次有界的平台规则查询 |
| 本地 screening/confirmation | 平台规则未知不阻塞 |
| Final 前 | 明确正式提交所需前置条件 |
| 第一次正式提交前 | 提交规则与授权必须关闭 |

公开赛事索引可以确认 duckscript 是比赛提交物，并通过 CLI 提交，但不能据此确认版本评级继承、历史最佳保留或稳定对局数。<Cite refs={["turn815412search2","turn815412search8"]}/>

因此这三条仍然是 OPEN，不能认为本轮已经从公开来源核实。

还需要补充第四条和第五条：

| ID | 平台规则 |
|---|---|
| F-1a | 是否继承历史评级 |
| F-1b | 榜单保留最佳还是最新版本 |
| F-1c | 如何判断评级具有足够解释价值 |
| F-1d | 新旧版本是否同时参赛、回滚是否可能 |
| F-1e | 请求失败、超时或重复请求是否消耗提交额度 |

F-1c 如果平台没有明确规定，不必无限追问。可以制定独立的观察合同，例如固定最大等待窗口和最低对局证据要求。

但必须区分平台明确规定的条件与自己设置的研究条件。

## R4-05：三次提交应为条件式额度，不是线性任务

原三次提交映射方向合理，但不能预设第二次一定是联合优化。

<box border radius="lg" padding={3} gap={3}>
  <svg viewBox="0 0 340 302" width="100%">
    <rect x="70" y="8" width="200" height="35" rx="5" fill="#5088C2" fillOpacity=".12" stroke="#5088C2"/>
    <text x="170" y="30" textAnchor="middle" fontSize="11" fill="currentColor">提交 #1：最佳战术候选</text>
    <path d="M170 43 V64" stroke="currentColor" opacity=".5"/>
    <rect x="90" y="64" width="160" height="35" rx="5" stroke="#8794A5" fill="#8794A5" fillOpacity=".08"/>
    <text x="170" y="86" textAnchor="middle" fontSize="11" fill="currentColor">正式比赛证据</text>
    <path d="M170 99 V118 H56 V137 M170 118 V137 M170 118 H284 V137" fill="none" stroke="currentColor" opacity=".5"/>
    {#each [{x:4,t:"显著改善",a:"联合优化",c:"#249478"},{x:118,t:"无清晰改善",a:"重新诊断",c:"#C58B36"},{x:232,t:"显著退化",a:"停止盲目提交",c:"#C65A4C"}] as n}
      <rect x={n.x} y="137" width="104" height="56" rx="5" stroke={n.c} fill={n.c} fillOpacity=".10"/>
      <text x={n.x+52} y="157" fontSize="10.5" textAnchor="middle" fill={n.c}>{n.t}</text>
      <text x={n.x+52} y="178" fontSize="10" textAnchor="middle" fill="currentColor">{n.a}</text>
    {/each}
    <path d="M56 193 V213 H170 V230 M170 193 V230 M284 193 V213 H170" fill="none" stroke="currentColor" strokeOpacity=".4"/>
    <rect x="55" y="230" width="230" height="55" rx="5" fill="#8794A5" fillOpacity=".10" stroke="#8794A5"/>
    <text x="170" y="250" textAnchor="middle" fontSize="11" fontWeight="bold" fill="currentColor">重新审议 #2 / #3</text>
    <text x="170" y="271" textAnchor="middle" fontSize="10" fill="currentColor">新证据 + 新候选 + 新验收</text>
  </svg>
</box>

第一次提交之后，不能仅凭 Elo 上升或下降几十点就调整战术。应结合对手构成、对局数量、胜平负及版本生效状态解释反馈。

如提交回执不明确，先查询已有提交状态，不允许自动重试提交命令。

**本轮结论：S5 建议取消直接移植；统一完整工件评估入口；提交治理方向正确，但当前不授权正式提交。**

---

# Round 5 / 5：整体验收、研究逻辑与执行合同收口

<row>
  <text weight="medium">最终设计裁决</text>
  <spacer/>
  <badge color="warning">APPROVE_WITH_CONDITIONS</badge>
</row>

经过前四轮审查，P1 的总体研究路线成立，但原计划不能直接发射。

最终批准的范围是：

**零训练、固定 M1、以战术层独立干预为核心的有限搜索实验。**

不批准正式提交，不批准降低原 M-D0 门禁，也不批准自动进入 P2/P3 训练。

## R5-01：修正 P0 知识条目的两个表述

### 关于 UNBOUND

当前证据表明：

- 普通训练节点切换不会截断 episode。
- 跌倒进入 recover 时终止，并支付 −10。
- 不进行 bootstrap。
- 20s 超时已支付 decision reward。

这说明 H01 的真实问题已经从一般节点边界收窄为：

**训练将跌倒定义为失败终止，而正式比赛可能允许恢复后继续竞争。**

它究竟是合理的失败近似，还是训练与部署目标错配，取决于正式比赛中的恢复价值和跌倒后的实际胜率。

建议以后测量：

\[
P(\mathrm{win}\mid\mathrm{recover\ entered})
\]

如果跌倒后恢复仍然能够赢得相当比例的比赛，则训练的终止规则可能过度悲观。

如果跌倒后几乎必败，那么当前 −10 截断可能是合理的任务近似。

P1 不修改该机制。

### 关于 `w_draw=0`

「平局训练不可见」这一说法需要收窄。

零终局即时奖励不等于平局轨迹在训练中不可见。该轨迹仍然可能影响 value target、优势估计及后续梯度，具体取决于 learner 实现。

建议修改为：

`DRAW_TERMINAL_REWARD_ZERO`

不应登记为：

`DRAW_TRAJECTORY_INVISIBLE`

P1 保持 Gamma 和奖励完全不变。

## R5-02：明确战术搜索的科学声明边界

本轮要验证的不是：

> 所有 duckscript 战术层优化是否存在价值。

而是：

> 在固定 M1 policy、固定合法动作绑定及预注册对手分布下，指定战术干预集合是否能够产生可复现的竞技代理收益。

因此实验结果必须允许以下五种状态。

| 结果 | 含义 |
|---|---|
| PASS | 达到本地竞技代理门 |
| FAIL | 有效测量，但没有达到冻结门槛 |
| INCONCLUSIVE | 证据不足或不确定性过高 |
| INVALID | 工件、配对、执行或测量无效 |
| BLOCKED | 前置资产或合同不可获得 |

不允许将 `INCONCLUSIVE`、`INVALID`、`BLOCKED` 简单归并成战术失败。

## R5-03：预算「充裕」尚未成立

原计划成本计算只覆盖原四对手池和部分阶段，没有覆盖新的独立战术对手、基线复测、Final 及额外一致性验证。

以修订后 Pool B 包含 6 个实际对手、S0 加五个候选为例：

| 阶段 | 计算 | 对局数 |
|---|---|---:|
| Screening | 6 策略 × 6 对手 × 16 场 | 576 |
| Confirmation | 3 策略 × 6 对手 × 64 场 | 1,152 |
| Final A | 2 策略 × 6 对手 × 128 场 | 1,536 |
| Final B | 2 策略 × 2 对手 × 128 场 | 512 |
| 合计 | 不含诊断和 dry-run | **3,776** |

按你提供的 0.4 秒/round 估算，纯对局执行约 25.17 分钟。

这不包含进程启动、模型加载、序列化、日志和统计分析开销。

{@body const [opps,setOpps]=DIL.useState("6")}
{@body const [cand,setCand]=DIL.useState("5")}
{@body const [sec,setSec]=DIL.useState(0.4)}
{@body const r0=(Number(cand)+1)*Number(opps)*16}
{@body const r1=(Math.min(2,Number(cand))+1)*Number(opps)*64}
{@body const r2=2*Number(opps)*128}
{@body const r3=2*2*128}
{@body const total=r0+r1+r2+r3}
<card gap={3}>
  <title size="md">P1 修订版评估预算估算器</title>
  <grid columns={2}>
    <grid-item>
      <label>Pool B 实际对手数</label>
      <select value={opps} onChange={setOpps} options={[{"label":"4","value":"4"},{"label":"5","value":"5"},{"label":"6","value":"6"},{"label":"7","value":"7"},{"label":"8","value":"8"}]}/>
    </grid-item>
    <grid-item>
      <label>战术候选数量</label>
      <select value={cand} onChange={setCand} options={[{"label":"3","value":"3"},{"label":"4","value":"4"},{"label":"5","value":"5"},{"label":"6","value":"6"}]}/>
    </grid-item>
  </grid>
  <row align="center">
    <label>单场平均评估耗时</label>
    <spacer/>
    **{sec.toFixed(2)} s**
  </row>
  <slider min={0.1} max={1.5} step={0.05} value={sec} onChange={setSec}/>
  <divider/>
  {#each [{n:"Screening",r:r0},{n:"Confirmation",r:r1},{n:"Final A",r:r2},{n:"Final B",r:r3}] as r}
    <row align="center">
      <text size="sm">{r.n}</text>
      <spacer/>
      <caption>{r.r.toLocaleString()} rounds</caption>
      <text weight="medium" tabularNums={true}>{(r.r*sec/60).toFixed(2)} min</text>
    </row>
  {/each}
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>总对局数</caption>
      <title size="xl">{total.toLocaleString()}</title>
    </grid-item>
    <grid-item>
      <caption>纯评估执行时间</caption>
      <title size="xl">{(total*sec/60).toFixed(2)} min</title>
    </grid-item>
  </grid>
  <caption>固定两个留出战术对手。假设最终选定一个候选；所有阶段含 S0。未计 Pool A、启动和分析开销。</caption>
</card>

此前 Round 6 曾经出现预算耗尽后的重复检查死循环。因此本轮不允许仅凭「零训练」推断「零预算成本」或「预算充裕」。

必须在发射前明确本轮实际授权额度，且至少为最终验证预留资源。

## R5-04：补充机理证据，否则只会得到另一个黑箱赢家

原交付物只有 `summary.json` 和得分门禁。

这不足以回答为什么新战术有效。

至少补充以下逐场诊断：

| 指标 | 对应研究问题 |
|---|---|
| 首次进入 push 时间 | 接战时机 |
| push 进入次数 | 进攻频率 |
| push 驻留时间 | 进攻执行机会 |
| push 退出原因 | 撤退逻辑 |
| home/face 切换次数 | 状态抖动 |
| 首次跌倒时间 | 平衡失败 |
| recover 后胜平负 | 恢复能力与训练终止语义 |
| 自身出圈次数 | 风险控制 |
| 对手出圈次数 | 进攻收益 |
| 15s 时的近心差 | 残局初始优势 |
| 终局近心差 | 残局实际收益 |
| T3/T4 特有分支覆盖率 | 战术是否真正执行 |

如果某变量没有原生轨迹接口，不要因此建设大型 telemetry 系统。

优先使用已有 evaluator 输出和有限的诊断 replay。缺失指标标记 `UNAVAILABLE`，并明确其对结论的限制。

## R5-05：建立 Anti-Loop 最小退出合同

本轮不再新增复杂 Agent 状态机工程，直接在计划中冻结以下执行规则：

```yaml
execution_contract:
  training: FORBIDDEN
  official_submission: FORBIDDEN_UNTIL_SEPARATE_APPROVAL

  screening:
    max_runs_per_candidate: 1
    max_promoted_candidates: 2
    threshold_changes_after_results: FORBIDDEN

  confirmation:
    max_candidates: 2
    max_finalists: 1

  final:
    max_candidates: 1
    reuse_for_tuning: FORBIDDEN
    fallback_to_runner_up_on_same_pool: FORBIDDEN

  blocked:
    duplicate_unchanged_checks: FORBIDDEN
    record_blocker_once: true
    close_affected_work_package: true

  stop_conditions:
    - insufficient_authorized_budget
    - required_opponent_pool_unavailable
    - invalid_artifact_or_evaluation_contract
    - no_supported_candidate_found
    - final_gate_failed

  prohibited_conclusions:
    - tactical_layer_has_no_value
    - house_only_equals_player_board
    - local_proxy_equals_md0
```

遇到 `INVALID` 时，可以在修复确定性执行缺陷后申请重跑，但必须保留原始无效运行记录，不能把正常 FAIL 重新标记为 INVALID 以获取第二次筛选机会。

---

# 六、修改后的正式 G-SUMO-PROXY 合同

这是五轮评审后统一的门禁版本，替代原 §4。

| Gate | 冻结验收条件 | 适用阶段 |
|---|---|---|
| G0a | DSL/schema/validator 合法 | Dry-run |
| G0b | M1 权重、节点及库 pins 完整性 | Dry-run |
| G0c | 仅发生授权的战术改动 | Dry-run |
| G0d | 关键分支可达、语义符合假设 | Dry-run |
| G0e | 完整比赛运行合法 | Dry-run |
| G0f | 统一评估入口、完整工件一致 | Dry-run |
| G1 | Pool B 等族权重配对改善 ≥0.05 | Confirmation / Final A |
| G2 | 配对改善 95% CI 下界 >0 | Confirmation / Final A |
| G3 | 任一对手族点估计降幅 ≤0.10 | Confirmation / Final A |
| G4 | House hard 点估计降幅 ≤0.05 | Confirmation / Final A |
| G5a | 独立种子重新通过 G1–G4 | Final A |
| G5b | 留出战术族整体改善 >0，单族降幅 ≤0.10 | Final B |
| G6 | 评估工件与待提交完整工件一致 | Final |
| G7 | 平台规则、预算、提交额度、回执合同关闭 | 提交前另审 |

特别说明：

- Screening 不是 G1/G2 正式验收。
- G3/G4/G5b 当前为点估计风险保护门，应同时报告 CI。
- G7 是提交治理门，不属于纯本地性能证明。
- 原 M-D0 继续独立保留为 BLOCKED。
- 上述阈值均为实验前设计建议，而非经过本轮数据标定的最优阈值。

---

# 七、修改后的最终执行顺序

以下是我批准的 P1 执行顺序。

{@body const phases=[{n:"Phase 0",name:"P1.1 合同修订",items:["修正 T1–T4 战术语义及命名","登记 S6 No-Push 负对照","完成 S5 四查，不能等价移植则取消","冻结 Pool A/B/C、族权重及完整工件哈希","冻结统计方法、种子池、成本上限"]},{n:"Phase 1",name:"Dry-run 与入口等价性",items:["验证 S0 两种评估入口等价性","统一使用完整 submission 工件","执行 structural diff 与节点绑定检查","执行关键战术分支可达性测试","实测单场及批次评估成本"]},{n:"Phase 2",name:"Screening",items:["使用 seeds 400–407","评估 S0/S1/S2/S3/S4/S6","计算 Pool B 跨族配对差","最多选择两个候选","冻结晋级决策，不调参"]},{n:"Phase 3",name:"Confirmation",items:["使用 seeds 410–441","S0 与最多两个候选执行配对评估","执行 G1/G2/G3/G4","选定唯一 S* 或终止研究","冻结 S* 完整工件"]},{n:"Phase 4",name:"Final",items:["使用独立 seeds 500–563","Final A 重新执行 G1–G4","Final B 验证留出战术族","执行 G5a/G5b/G6","保存原始对局矩阵和诊断证据"]},{n:"Phase 5",name:"提交前独立审议",items:["生成完整 P1 验收报告","关闭平台 F-1a 至 F-1e","核对原 M-D0 的 BLOCKED 状态","单独审议是否授权第一次提交"]}]}
{@body const [checked,setChecked]=DIL.useState([])}
<card gap={3}>
  <row align="center">
    <title size="md">P1.1 执行清单</title>
    <spacer/>
    <caption>{checked.length}/{phases.reduce((a,p)=>a+p.items.length,0)}</caption>
  </row>
  <box height="6px" radius="full" background="#88888820" clip={true}>
    <box height="6px" radius="full" background="#249478" width={`${checked.length/phases.reduce((a,p)=>a+p.items.length,0)*100}%`}/>
  </box>
  {#each phases as phase,i}
    <box gap={1}>
      <caption>{phase.n}</caption>
      **{phase.name}**
      {#each phase.items as item,j}
        <checkbox checked={checked.includes(`${i}-${j}`)} onChange={v=>setChecked(old=>v?[...old,`${i}-${j}`]:old.filter(k=>k!==`${i}-${j}`))}>
          <text size="sm">{item}</text>
        </checkbox>
      {/each}
    </box>
    {#if i<phases.length-1}<divider/>{/if}
  {/each}
  <button block variant="outline" onClick={()=>GenUI.copy(phases.map((p,i)=>`## ${p.n} — ${p.name}\n`+p.items.map((t,j)=>`- [${checked.includes(`${i}-${j}`)?"x":" "}] ${t}`).join("\n")).join("\n\n"))}><icon name="copy" size="sm"/> 复制完整执行清单</button>
</card>

---

# 八、最终整改台账

| ID | 整改项 | 优先级 | 发射前关闭 |
|---|---|---|---|
| R1-01 | T2 退出阈值方向错误 | P0 | 必须 |
| R1-02 | T3 残局分支可达性及领先量 | P0 | 必须 |
| R1-03 | T1 未证实的迟滞改动 | P1 | 必须 |
| R1-04 | T4 战术语义与命名错配 | P1 | 必须 |
| R1-05 | 增加 No-Push 负对照 | P1 | 必须 |
| R2-01 | 排除纯 House 主选拔设计 | P0 | 必须 |
| R2-02 | 冻结 Pool A/B/C | P0 | 必须 |
| R2-03 | 使用原生对手基础设施 | P1 | 必须 |
| R2-04 | G5a/G5b 分离 | P0 | 必须 |
| R2-05 | 对手缺失时降级合同 | P0 | 必须 |
| R3-01 | Screening 功效边界 | P0 | 必须 |
| R3-02 | 禁止从粗筛失败推断无价值 | P0 | 必须 |
| R3-03 | G1/G2 声明边界 | P1 | 必须 |
| R3-04 | Bootstrap 配对单位 | P0 | 必须 |
| R3-05 | 非劣效声明边界 | P1 | 必须 |
| R3-06 | Final 重新执行核心门 | P0 | 必须 |
| R3-07 | 种子及 evaluator 合同 | P0 | 必须 |
| R4-01 | 评估入口等价性 | P0 | Dry-run |
| R4-02 | G0 语义与可达性 | P0 | Dry-run |
| R4-03 | S5 兼容性修正 | P1 | 必须 |
| R4-04 | 平台五规则 | P1 | 提交前 |
| R4-05 | 三次提交条件化 | P1 | 提交前 |
| R5-01 | P0 知识表述修正 | P1 | 必须 |
| R5-02 | 科学声明及五态结果 | P0 | 必须 |
| R5-03 | 完整预算核算 | P0 | 必须 |
| R5-04 | 战术机理诊断证据 | P1 | 发射前定义 |
| R5-05 | Anti-Loop 退出合同 | P0 | 必须 |

整改总计：27 项。部分条目存在依赖关系，不代表需要实现 27 个独立工具。

---

# 九、最终评分与裁决

以下评分是设计审查的主观专业评价，不是运行验收结果。

<card gap={3}>
  {#each [{n:"战术研究方向",a:8.5,b:9.2},{n:"战术语义正确性",a:5.5,b:9.0},{n:"对手迁移设计",a:4.0,b:8.5},{n:"统计与种子协议",a:6.5,b:9.0},{n:"工件可追溯性",a:8.0,b:9.5},{n:"提交治理",a:7.5,b:9.0},{n:"预算与停止机制",a:6.5,b:9.0}] as r}
    <box gap={1}>
      <row align="center">
        <text weight="medium" size="sm">{r.n}</text>
        <spacer/>
        <caption>{r.a.toFixed(1)} → {r.b.toFixed(1)}</caption>
      </row>
      <box height="7px" radius="sm" background="#88888815">
        <box height="7px" radius="sm" width={`${r.a*10}%`} background="#9AA5B3"/>
      </box>
      <box height="7px" radius="sm" background="#88888815">
        <box height="7px" radius="sm" width={`${r.b*10}%`} background="#5088C2"/>
      </box>
    </box>
  {/each}
  <row wrap="wrap">
    <row align="center">
      <box size="9px" background="#9AA5B3" radius="sm"/>
      <caption>原计划</caption>
    </row>
    <row align="center">
      <box size="9px" background="#5088C2" radius="sm"/>
      <caption>修订后设计预期</caption>
    </row>
  </row>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>原计划设计评分</caption>
      <title size="2xl">6.64 / 10</title>
    </grid-item>
    <grid-item>
      <caption>修订方案设计预期</caption>
      <title size="2xl">9.03 / 10</title>
    </grid-item>
  </grid>
  <caption>七个维度等权平均。修订后评分为条件性预期，不能登记为已取得的验收分数。</caption>
</card>

最终裁决：

| 事项 | 状态 |
|---|---|
| P0 审计摘要 | ACCEPTED_AS_REPORTED |
| P1 总体研究方向 | APPROVED |
| 原 P1 计划直接发射 | NOT_APPROVED |
| P1.1 合同修订 | APPROVED |
| 固定 M1 零训练战术搜索 | CONDITIONAL_GO |
| S5 强制移植 | NO-GO |
| 新竞技代理门 | CONDITIONAL_GO |
| 原 M-D0 | BLOCKED |
| 新 policy 训练 | NOT_AUTHORIZED |
| 正式提交 | NOT_AUTHORIZED |

建议将最终裁决直接归档为：

```yaml
review_id: SUMO-P1-GPT-R5
review_date: 2026-12-08
review_rounds: 5

verdict: APPROVE_WITH_CONDITIONS
review_scope: DESIGN_ONLY

approved_direction:
  - fixed_m1_tactical_search
  - native_opponent_evaluation
  - paired_seed_and_side_comparison
  - independent_tactical_family_holdout
  - bounded_zero_training_experiment

required_revision: SUMO_P1_PLAN_v1.1.md

launch_status: BLOCKED_PENDING_PRECONDITIONS
training_status: NOT_AUTHORIZED
submission_status: NOT_AUTHORIZED
md0_status: BLOCKED

review_findings:
  total: 27
  closure_required: true

next_action:
  - revise_plan
  - freeze_candidate_semantics
  - freeze_opponent_and_seed_contracts
  - verify_budget
  - review_launch_preconditions

evidence_boundary:
  p0_contract: SUMMARY_REVIEWED
  source_code: NOT_INDEPENDENTLY_VERIFIED
  runtime_artifacts: NOT_INDEPENDENTLY_VERIFIED
  statistical_power: NOT_YET_CALIBRATED
  player_board_predictive_validity: UNESTABLISHED
  platform_submission_rules: OPEN
```

## 十、本轮最重要的三个修订

如果执行 Agent 只能优先处理三件事，我要求按以下顺序：

**第一，修正评估尺子。** 不要再次从纯 House 对手中选出一个自认为很强的策略。

**第二，修正战术语义。** T2 常量方向、T3 分支可达性、T4 反击定义必须与实际执行一致。

**第三，保留独立最终验证。** 不允许 Screening、Confirmation 和 Final 演化成反复寻找有利种子的过程。

本次五轮是对设计的连续批判性审查，并不是对五个已经实施的整改版本进行独立复验。上述 27 项尚未被我确认关闭，P0 全文、源码和运行工件也未独立核验。

**最终结论：APPROVE_WITH_CONDITIONS。**

先修订 P1.1，再做最小 dry-run。本轮最大的潜在成果，是发现一条不依赖新增 RL 训练、能够直接提高完整 Sumo 策略竞争力的路径。而不是再次证明 M1 能够击败 House。

===== MSG 2 =====
---

# Round 2 / 5：对手分布与竞技代理有效性审查

<row>
  <text weight="medium">本轮裁决</text>
  <spacer/>
  <badge color="danger">REWORK_REQUIRED</badge>
</row>

这是五轮评审中最重要的一轮。即使 Round 1 全部完成，如果对手分布没有修正，P1 仍然不能实现原始研究目标。

## R2-01：P1-01 没有真正解决 House-to-Player 迁移问题

**严重度：P0**

当前对手池：

| 对手 | 权重 | 竞技预测价值 |
|---|---:|---|
| house:easy | 25% | 可能较低 |
| house:medium | 25% | 已出现饱和迹象 |
| house:hard | 25% | 基础能力回归 |
| stand | 25% | 功能诊断，而非充分竞技对照 |

问题在于，你给予 `stand` 和 `house:hard` 相同的主选拔权重。

假设出现以下结果：

| 对手 | S0 得分率 | 候选得分率 | Δ |
|---|---:|---:|---:|
| easy | 0.90 | 1.00 | +0.10 |
| medium | 0.90 | 0.95 | +0.05 |
| hard | 0.90 | 0.85 | −0.05 |
| stand | 0.80 | 1.00 | +0.20 |
| 等权平均 | 0.875 | 0.950 | **+0.075** |

这是一个假想反例，不是实测数据。

该候选能够通过当前 G1、G3、G4 的点估计门槛，但它实际上降低了面对最强 House 对手的表现，而且完全没有证明对玩家策略的迁移能力。

**这是一个门禁设计漏洞，而不是统计样本不足的问题。增加种子数量不能解决它。**

## R2-02：将对手池分为三个职责不同的集合

必须修改 §1 固定资产和 §4 评估协议。

<box border radius="lg" padding={3} gap={3}>
  <box gap={1}>
    **Pool A · Diagnostic**

    <caption>功能验证、动作诊断、基础回归</caption>
    <row wrap="wrap">
      <box border radius="md" padding={2}>stand</box>
      <box border radius="md" padding={2}>house:easy</box>
      <box border radius="md" padding={2}>house:medium</box>
    </row>
  </box>
  <divider/>
  <box gap={1}>
    **Pool B · Competitive Proxy**

    <caption>用于 screening 和 confirmation 主选拔</caption>
    <row wrap="wrap">
      <box border radius="md" padding={2}>house:hard</box>
      <box border radius="md" padding={2}>M1</box>
      <box border radius="md" padding={2}>M2</box>
      <box border radius="md" padding={2}>M3</box>
      <box border radius="md" padding={2}>独立战术对手</box>
    </row>
  </box>
  <divider/>
  <box gap={1}>
    **Pool C · Held-out Tactics**

    <caption>只在最终验收使用，不参与候选选择和参数设计</caption>
    <row wrap="wrap">
      <box border radius="md" padding={2}>未参与搜索的战术族 A</box>
      <box border radius="md" padding={2}>未参与搜索的战术族 B</box>
    </row>
  </box>
</box>

执行约束：

| 对手池 | 用于训练 | 用于候选选择 | 用于最终验证 |
|---|---|---|---|
| A | 否 | 否 | 基础回归 |
| B | P1 不训练 | 是 | 是 |
| C | 否 | 否 | 是 |

Pool B 内的 M1/M2/M3 应作为一个历史 RL 策略族，而不是三个完全独立的战术族。

否则，这三个高度相关的 checkpoint 会在等权计算中获得不合理的三倍权重。

建议 Pool B 按以下初始族权重冻结：

| 对手族 | 权重 |
|---|---:|
| House hard | 25% |
| 历史 RL 策略族 M1/M2/M3 | 25% |
| 独立中心控制型 | 25% |
| 独立主动进攻型 | 25% |

这些权重是我的预注册设计建议，不是已知的官方玩家分布。

## R2-03：不需要重新建设 League

继续维持你之前的原则。

- 复用 kit 原生 `OPPONENT` 和 `submissions/<label>`。
- 复用本地已有 M1/M2/M3 完整提交物。
- 增加少量合法、固定的战术对照程序。
- 不建设自动联赛调度器、动态 Elo 服务或复杂对手生成系统。

对于独立战术对手，允许使用官方库 moves 或历史 policy 加不同战术程序。但必须经过 G0 验证，并冻结完整策略哈希。

Pool B、Pool C 的对照程序不能直接使用正在参评的 S1–S6 候选作为唯一对手。

否则会出现候选集既是选手又是考试题的循环依赖。

## R2-04：修复 G5 的定义

**严重度：P0**

原计划：

> final 种子池独立，对手构成不变。

这只能检验种子泛化，不能检验对手泛化。

必须拆成：

| Gate | 验证对象 |
|---|---|
| G5a | 同一对手池、独立种子泛化 |
| G5b | 独立战术族、独立种子泛化 |

只有 G5a 通过，最多能够声明：

`IN_DISTRIBUTION_GENERALIZATION_PASS`

只有 G5a 和 G5b 都通过，才可以声明：

`PROVISIONAL_COMPETITIVE_PROXY_PASS`

即使两者通过，也不能声明已经验证了真实 player-board 预测能力。

## R2-05：对手池缺失时如何避免新的死循环？

如果 M2/M3 不具备完整可运行的提交资产，或者独立战术对手无法合法构建：

允许继续执行有限的 House-only 战术研究，但必须明确：

```yaml
evaluation_scope: HOUSE_ONLY_DIAGNOSTIC
competitive_proxy: BLOCKED
submission_eligible: false
md0_status: BLOCKED
```

不允许为了完成计划，把缺失的对手偷偷替换成更多 House seeds。

**本轮结论：原对手池必须重构，否则 P1 只能作为 House 战术探索，不能作为竞技晋级实验。**

---

# Round 3 / 5：统计门禁、种子池及选择偏差审查

<row>
  <text weight="medium">本轮裁决</text>
  <spacer/>
  <badge color="warning">CONDITIONAL_PASS</badge>
</row>

总体认可 400–407、410–441、500–563 三阶段种子隔离思路。但当前统计设计仍然需要修订。

## R3-01：8 seeds screening 不适合作为否定性门禁

你的 screening 规模是每对手 8 seeds × 2 换边。

它适合回答：

> 哪两个候选值得投入更多评估资源？

不适合回答：

> 战术层是否存在独立优化价值？

在 8 seeds 下，小幅改善可能被抽样波动掩盖。特别是 Sumo 的结果是胜、平、负离散值，而且换边结果可能高度相关。

下面是配对增益检测的近似功效计算。假设独立统计单位是每个 seed 的跨对手族、双出生位加权平均差值，显著性水平采用双侧 5%，功效目标为 80%。

{@body const [sd,setSd]=DIL.useState(0.20)}
{@body const [effect,setEffect]=DIL.useState(0.05)}
{@body const required=Math.ceil(Math.pow((1.96+0.842)*sd/effect,2))}
<card gap={3}>
  <title size="md">配对评估样本量规划器</title>
  <row align="center">
    <label>配对差值标准差</label>
    <spacer/>
    **{sd.toFixed(2)}**
  </row>
  <slider min={0.05} max={0.5} step={0.01} value={sd} onChange={setSd}/>
  <row align="center">
    <label>希望检测的得分改善</label>
    <spacer/>
    **{effect.toFixed(3)} pts/round**
  </row>
  <slider min={0.025} max={0.15} step={0.005} value={effect} onChange={setEffect}/>
  <divider/>
  <caption>近似所需独立配对种子数量</caption>
  <title size="2xl" color="default">{required}</title>
  {#each [{n:8,t:"Screening"},{n:32,t:"Confirmation"},{n:64,t:"Final"}] as r}
    <row align="center">
      <box width="104px">
        <text size="sm">{r.t}</text>
      </box>
      <box height="10px" radius="full" background="#88888820" flex={1}>
        <box height="10px" radius="full" background={r.n>=required?"#269477":"#899CB2"} width={`${Math.min(100,r.n/required*100)}%`}/>
      </box>
      <text size="sm" tabularNums={true}>{r.n}</text>
    </row>
  {/each}
  <caption>正态近似，仅用于预算规划；实际功效取决于离散结果分布、配对相关性和统计方法，不代替正式 bootstrap 验证。</caption>
</card>

例如，目标改善为 0.05：

| 配对标准差 | 近似所需 seeds |
|---:|---:|
| 0.10 | 32 |
| 0.15 | 71 |
| 0.20 | 126 |
| 0.30 | 283 |

因此，32 seeds 和 64 seeds 是否足够，不能在没有配对方差估计的情况下提前宣布。

强化学习可靠评估研究也强调，有限实验次数下的聚合指标必须伴随不确定性估计。<Cite refs={["turn815412academia24","turn815412search3"]}/>

## R3-02：Screening 不使用 G1 作为硬淘汰线

原 §7：

> screening 全部变体 G1 不达标 → 战术层无独立价值。

**拒绝该条款。**

必须修改为：

```text
SCREENING:
    排除 G0 失败及明显退化候选；
    按冻结的跨对手族配对得分排名；
    最多选两个候选进入 confirmation。

若没有候选显示足够研究潜力：
    停止当前战术搜索；
    结论 = NO_SUPPORTED_CANDIDATE_FOUND；
    不得结论 = TACTICAL_LAYER_HAS_NO_VALUE。
```

这是从统计上的「未发现证据」到科学上的「证明不存在」的区别。

## R3-03：G1/G2 阈值原则上合理，但需要明确声明范围

保留原建议：

- G1：配对平均改善 ≥0.05 pts/round。
- G2：配对改善的 95% CI 下界大于 0。

但这两个条件联合通过，只能证明：

> 观察到的改善达到 0.05，且存在统计证据表明真实改善大于零。

不能证明真实改善至少为 0.05。

如果希望证明后者，就必须要求 CI 下界也达到 0.05，这会显著增加评估成本。

我建议 P1 继续采用原 G1/G2 组合，不必过度提高门槛。

## R3-04：Bootstrap 必须保留正确的依赖结构

原方案只写了「逐种子配对差 bootstrap」，不够明确。

建议冻结如下计算定义。

设：

- \(i\)：seed。
- \(j\)：对手族。
- \(o\)：该族内部对手。
- \(b\)：两个出生位。
- \(Y\)：比赛得分，取 0、0.5、1。

先计算候选与 S0 的配对差：

\[
D_{i,o,b}=Y^{cand}_{i,o,b}-Y^{S0}_{i,o,b}
\]

对双出生位求平均，对对手族内部求平均，最后按冻结的对手族权重聚合，得到每个 seed 的 \(D_i\)。

\[
\widehat{\Delta}=\frac{1}{N}\sum_{i=1}^{N}D_i
\]

如果各对手复用相同 seed，应以完整 seed block 为单位进行 bootstrap，保留该 seed 内所有相关对局。

不要把以下数据当作彼此独立的样本：

- 同一 seed 的两个出生位。
- 同一 seed 下多个对手。
- 候选与基线的同条件对局。

建议 bootstrap 10,000 次，固定 bootstrap RNG seed，保存原始配对矩阵。

这是具体实施建议，不需要额外引入大型统计框架。

## R3-05：G3/G4 是回归保护，不是已经证明的非劣效

| Gate | 原门槛 | 裁决 |
|---|---|---|
| G3 | 任意对手族降幅 ≤0.10 | 保留为经验风险上限 |
| G4 | House hard 降幅 ≤0.05 | 保留为经验风险上限 |

需要额外输出每个对手族的配对差及 CI。

如果某对手族的点估计通过，但区间仍包含大幅退化，必须标记：

`NONINFERIORITY_UNESTABLISHED`

不能宣称已经统计证明「无实质性退化」。

是否进一步升级为正式非劣效门，应在实验前依据资源和风险预算决定；不能看见候选结果后再选择。

## R3-06：Final 必须重新执行核心门禁

当前方案只在 final 阶段检查 G5 增益方向一致。

这太宽松。

例如：

- Confirmation：Δ = +0.08，CI 排除零。
- Final：Δ = +0.001，CI 大幅跨零。

按照「方向一致」规则，仍然可以通过。但这样的结果不足以支持消耗珍贵的正式提交额度。

**修订：**

Confirmation 最终选定唯一候选 S*，然后冻结其完整工件。

Final 在未见种子上重新执行 G1/G2/G3/G4，并执行独立对手族 G5b 和 G6。

G5b 初始要求建议为：

- 留出战术族整体点估计改善大于零。
- 任一留出族点估计降幅不超过 0.10。
- 报告配对 CI，不隐瞒不确定性。

Final 失败后不得回到同一个 final pool 选择第二名候选。

## R3-07：修订种子池及成本计算

| 阶段 | 种子池 | 候选数量 | 决策职责 |
|---|---|---:|---|
| Dry-run | 预先指定独立小池 | 全部 | 合法性、分支覆盖 |
| Screening | 400–407 | 全部 | 粗筛 |
| Confirmation | 410–441 | 最多 2 | 选定唯一 S* |
| Final A | 500–563 | 1 | 独立种子核心门 |
| Final B | 500–563 | 1 | 独立对手族泛化 |

原有种子编号可保留，但还需要核对：

1. seed 是否实际传入环境 RNG，而不是只用于日志命名。
2. 是否存在 seed 截断、取模或映射碰撞。
3. 这些种子是否曾被其他相关战术实验使用。
4. 双出生位是否真正交换初始位置与对应角色。
5. `--opponent` 重复参数是否实际累计，而不是仅保留最后一个。

连续编号本身不是问题，关键是实际独立性和没有被用于适应性选择。

**本轮结论：保留三阶段框架，修改统计单位、筛选职责和最终门禁。样本量必须标记为待功效验证，不能承诺足够。**

---

# Round 4 / 5：工件一致性、S5 兼容性和提交治理审查

<row>
  <text weight="medium">本轮裁决</text>
  <spacer/>
  <badge color="warning">CONDITIONAL_PASS</badge>
</row>

## R4-01：S0 与候选使用不同评估入口，存在潜在混杂

**严重度：P0**

你的命令模板中：

- S0 使用 `--submission`。
- S1–S4 使用 `--program + --policy`。

即使 P0 已证明冻结 M1 训练绑定与提交绑定一致，也不能自动证明这两个评估入口在修改后的程序上完全等价。

必须在正式 screening 之前做一个入口等价性实验。

| 对照 | Program | Policy | 入口 |
|---|---|---|---|
| ID-A | 冻结 S0 | M1 | `--submission` |
| ID-B | 冻结 S0 | M1 | `--program + --policy` |

比较：

- 编译后 program。
- 节点与 move pin 绑定。
- 库动作参数。
- 实际 observation schema。
- 逐节点轨迹。
- 最终比赛结果。

如果两条路径在确定性条件下不一致，必须先解决差异。

更推荐的办法是：**所有候选先导出为完整 submission 工件，然后统一使用 `--submission` 评估。**

这样 G6 不再只是最后一次形式检查，而是从一开始就约束真正的参评对象。

## R4-02：G0 缺少战术语义验收

TS validator 通过只能说明 DSL 语法和部分结构合法，不能证明战术按预期运行。

建议拆分：

| 子门 | 验证内容 |
|---|---|
| G0a | Schema、DSL、validator |
| G0b | Policy、节点、库 pins 完整性 |
| G0c | 允许修改范围的 structural diff |
| G0d | 战术分支可达性与触发优先级 |
| G0e | 完整比赛合法运行 |
| G0f | 评估入口及导出一致性 |

对于 T3，至少需要证明其晚期接战分支在构造满足条件的测试状态中可以触发，而不是仅仅在代码文本中存在。

若自然比赛中未触发，也应报告实际覆盖率，不得把零覆盖策略宣称为已验证战术。

## R4-03：S5 取消预判基本正确，但存在语义误述

你写道：

> medium 程序节点集与 M1 训练节点不重合。

按照你自己给出的节点列表，它们至少共享 `home` 和 `find` 两个名称。

因此应修改为：

> 节点集合部分重合，但缺少 M1 的 face/push 对应节点；完整绑定关系和动作语义不兼容，预期不能进行等价的零训练移植。

更重要的是：即使两个程序都有名为 `home` 的节点，也不能证明其 command、observation 分布和行为目标一致。

S5 四查顺序调整为：

| 顺序 | 检查项 |
|---:|---|
| 1 | Program schema、节点集合及节点语义 |
| 2 | Command/feed、move 绑定与控制职责 |
| 3 | Observation 维度、顺序、归一化及坐标语义 |
| 4 | 完整导出、validator 与实际运行 |

**61 维相同只是必要条件，不是充分条件。**

如果 S5 需要将 `shove → push`、`seek → face` 等节点重新映射，就已经不是原始 Medium program 的直接移植。

本轮建议取消 S5 候选资格，并保留 Medium 作为独立对手或战术参考，前提是其工件合法且可运行。

不需要为了凑齐 S0–S5 而强行实现 S5。

## R4-04：平台三规则必须前移，但不能阻塞本地研究

原计划只要求第一次正式提交之前关闭 §F-1。

我的修订是：

| 时间点 | 要求 |
|---|---|
| P1 发射前 | 完成一次有界的平台规则查询 |
| 本地 screening/confirmation | 平台规则未知不阻塞 |
| Final 前 | 明确正式提交所需前置条件 |
| 第一次正式提交前 | 提交规则与授权必须关闭 |

公开赛事索引可以确认 duckscript 是比赛提交物，并通过 CLI 提交，但不能据此确认版本评级继承、历史最佳保留或稳定对局数。<Cite refs={["turn815412search2","turn815412search8"]}/>

因此这三条仍然是 OPEN，不能认为本轮已经从公开来源核实。

还需要补充第四条和第五条：

| ID | 平台规则 |
|---|---|
| F-1a | 是否继承历史评级 |
| F-1b | 榜单保留最佳还是最新版本 |
| F-1c | 如何判断评级具有足够解释价值 |
| F-1d | 新旧版本是否同时参赛、回滚是否可能 |
| F-1e | 请求失败、超时或重复请求是否消耗提交额度 |

F-1c 如果平台没有明确规定，不必无限追问。可以制定独立的观察合同，例如固定最大等待窗口和最低对局证据要求。

但必须区分平台明确规定的条件与自己设置的研究条件。

## R4-05：三次提交应为条件式额度，不是线性任务

原三次提交映射方向合理，但不能预设第二次一定是联合优化。

<box border radius="lg" padding={3} gap={3}>
  <svg viewBox="0 0 340 302" width="100%">
    <rect x="70" y="8" width="200" height="35" rx="5" fill="#5088C2" fillOpacity=".12" stroke="#5088C2"/>
    <text x="170" y="30" textAnchor="middle" fontSize="11" fill="currentColor">提交 #1：最佳战术候选</text>
    <path d="M170 43 V64" stroke="currentColor" opacity=".5"/>
    <rect x="90" y="64" width="160" height="35" rx="5" stroke="#8794A5" fill="#8794A5" fillOpacity=".08"/>
    <text x="170" y="86" textAnchor="middle" fontSize="11" fill="currentColor">正式比赛证据</text>
    <path d="M170 99 V118 H56 V137 M170 118 V137 M170 118 H284 V137" fill="none" stroke="currentColor" opacity=".5"/>
    {#each [{x:4,t:"显著改善",a:"联合优化",c:"#249478"},{x:118,t:"无清晰改善",a:"重新诊断",c:"#C58B36"},{x:232,t:"显著退化",a:"停止盲目提交",c:"#C65A4C"}] as n}
      <rect x={n.x} y="137" width="104" height="56" rx="5" stroke={n.c} fill={n.c} fillOpacity=".10"/>
      <text x={n.x+52} y="157" fontSize="10.5" textAnchor="middle" fill={n.c}>{n.t}</text>
      <text x={n.x+52} y="178" fontSize="10" textAnchor="middle" fill="currentColor">{n.a}</text>
    {/each}
    <path d="M56 193 V213 H170 V230 M170 193 V230 M284 193 V213 H170" fill="none" stroke="currentColor" strokeOpacity=".4"/>
    <rect x="55" y="230" width="230" height="55" rx="5" fill="#8794A5" fillOpacity=".10" stroke="#8794A5"/>
    <text x="170" y="250" textAnchor="middle" fontSize="11" fontWeight="bold" fill="currentColor">重新审议 #2 / #3</text>
    <text x="170" y="271" textAnchor="middle" fontSize="10" fill="currentColor">新证据 + 新候选 + 新验收</text>
  </svg>
</box>

第一次提交之后，不能仅凭 Elo 上升或下降几十点就调整战术。应结合对手构成、对局数量、胜平负及版本生效状态解释反馈。

如提交回执不明确，先查询已有提交状态，不允许自动重试提交命令。

**本轮结论：S5 建议取消直接移植；统一完整工件评估入口；提交治理方向正确，但当前不授权正式提交。**

---

# Round 5 / 5：整体验收、研究逻辑与执行合同收口

<row>
  <text weight="medium">最终设计裁决</text>
  <spacer/>
  <badge color="warning">APPROVE_WITH_CONDITIONS</badge>
</row>

经过前四轮审查，P1 的总体研究路线成立，但原计划不能直接发射。

最终批准的范围是：

**零训练、固定 M1、以战术层独立干预为核心的有限搜索实验。**

不批准正式提交，不批准降低原 M-D0 门禁，也不批准自动进入 P2/P3 训练。

## R5-01：修正 P0 知识条目的两个表述

### 关于 UNBOUND

当前证据表明：

- 普通训练节点切换不会截断 episode。
- 跌倒进入 recover 时终止，并支付 −10。
- 不进行 bootstrap。
- 20s 超时已支付 decision reward。

这说明 H01 的真实问题已经从一般节点边界收窄为：

**训练将跌倒定义为失败终止，而正式比赛可能允许恢复后继续竞争。**

它究竟是合理的失败近似，还是训练与部署目标错配，取决于正式比赛中的恢复价值和跌倒后的实际胜率。

建议以后测量：

\[
P(\mathrm{win}\mid\mathrm{recover\ entered})
\]

如果跌倒后恢复仍然能够赢得相当比例的比赛，则训练的终止规则可能过度悲观。

如果跌倒后几乎必败，那么当前 −10 截断可能是合理的任务近似。

P1 不修改该机制。

### 关于 `w_draw=0`

「平局训练不可见」这一说法需要收窄。

零终局即时奖励不等于平局轨迹在训练中不可见。该轨迹仍然可能影响 value target、优势估计及后续梯度，具体取决于 learner 实现。

建议修改为：

`DRAW_TERMINAL_REWARD_ZERO`

不应登记为：

`DRAW_TRAJECTORY_INVISIBLE`

P1 保持 Gamma 和奖励完全不变。

## R5-02：明确战术搜索的科学声明边界

本轮要验证的不是：

> 所有 duckscript 战术层优化是否存在价值。

而是：

> 在固定 M1 policy、固定合法动作绑定及预注册对手分布下，指定战术干预集合是否能够产生可复现的竞技代理收益。

因此实验结果必须允许以下五种状态。

| 结果 | 含义 |
|---|---|
| PASS | 达到本地竞技代理门 |
| FAIL | 有效测量，但没有达到冻结门槛 |
| INCONCLUSIVE | 证据不足或不确定性过高 |
| INVALID | 工件、配对、执行或测量无效 |
| BLOCKED | 前置资产或合同不可获得 |

不允许将 `INCONCLUSIVE`、`INVALID`、`BLOCKED` 简单归并成战术失败。

## R5-03：预算「充裕」尚未成立

原计划成本计算只覆盖原四对手池和部分阶段，没有覆盖新的独立战术对手、基线复测、Final 及额外一致性验证。

以修订后 Pool B 包含 6 个实际对手、S0 加五个候选为例：

| 阶段 | 计算 | 对局数 |
|---|---|---:|
| Screening | 6 策略 × 6 对手 × 16 场 | 576 |
| Confirmation | 3 策略 × 6 对手 × 64 场 | 1,152 |
| Final A | 2 策略 × 6 对手 × 128 场 | 1,536 |
| Final B | 2 策略 × 2 对手 × 128 场 | 512 |
| 合计 | 不含诊断和 dry-run | **3,776** |

按你提供的 0.4 秒/round 估算，纯对局执行约 25.17 分钟。

这不包含进程启动、模型加载、序列化、日志和统计分析开销。

{@body const [opps,setOpps]=DIL.useState("6")}
{@body const [cand,setCand]=DIL.useState("5")}
{@body const [sec,setSec]=DIL.useState(0.4)}
{@body const r0=(Number(cand)+1)*Number(opps)*16}
{@body const r1=(Math.min(2,Number(cand))+1)*Number(opps)*64}
{@body const r2=2*Number(opps)*128}
{@body const r3=2*2*128}
{@body const total=r0+r1+r2+r3}
<card gap={3}>
  <title size="md">P1 修订版评估预算估算器</title>
  <grid columns={2}>
    <grid-item>
      <label>Pool B 实际对手数</label>
      <select value={opps} onChange={setOpps} options={[{"label":"4","value":"4"},{"label":"5","value":"5"},{"label":"6","value":"6"},{"label":"7","value":"7"},{"label":"8","value":"8"}]}/>
    </grid-item>
    <grid-item>
      <label>战术候选数量</label>
      <select value={cand} onChange={setCand} options={[{"label":"3","value":"3"},{"label":"4","value":"4"},{"label":"5","value":"5"},{"label":"6","value":"6"}]}/>
    </grid-item>
  </grid>
  <row align="center">
    <label>单场平均评估耗时</label>
    <spacer/>
    **{sec.toFixed(2)} s**
  </row>
  <slider min={0.1} max={1.5} step={0.05} value={sec} onChange={setSec}/>
  <divider/>
  {#each [{n:"Screening",r:r0},{n:"Confirmation",r:r1},{n:"Final A",r:r2},{n:"Final B",r:r3}] as r}
    <row align="center">
      <text size="sm">{r.n}</text>
      <spacer/>
      <caption>{r.r.toLocaleString()} rounds</caption>
      <text weight="medium" tabularNums={true}>{(r.r*sec/60).toFixed(2)} min</text>
    </row>
  {/each}
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>总对局数</caption>
      <title size="xl">{total.toLocaleString()}</title>
    </grid-item>
    <grid-item>
      <caption>纯评估执行时间</caption>
      <title size="xl">{(total*sec/60).toFixed(2)} min</title>
    </grid-item>
  </grid>
  <caption>固定两个留出战术对手。假设最终选定一个候选；所有阶段含 S0。未计 Pool A、启动和分析开销。</caption>
</card>

此前 Round 6 曾经出现预算耗尽后的重复检查死循环。因此本轮不允许仅凭「零训练」推断「零预算成本」或「预算充裕」。

必须在发射前明确本轮实际授权额度，且至少为最终验证预留资源。

## R5-04：补充机理证据，否则只会得到另一个黑箱赢家

原交付物只有 `summary.json` 和得分门禁。

这不足以回答为什么新战术有效。

至少补充以下逐场诊断：

| 指标 | 对应研究问题 |
|---|---|
| 首次进入 push 时间 | 接战时机 |
| push 进入次数 | 进攻频率 |
| push 驻留时间 | 进攻执行机会 |
| push 退出原因 | 撤退逻辑 |
| home/face 切换次数 | 状态抖动 |
| 首次跌倒时间 | 平衡失败 |
| recover 后胜平负 | 恢复能力与训练终止语义 |
| 自身出圈次数 | 风险控制 |
| 对手出圈次数 | 进攻收益 |
| 15s 时的近心差 | 残局初始优势 |
| 终局近心差 | 残局实际收益 |
| T3/T4 特有分支覆盖率 | 战术是否真正执行 |

如果某变量没有原生轨迹接口，不要因此建设大型 telemetry 系统。

优先使用已有 evaluator 输出和有限的诊断 replay。缺失指标标记 `UNAVAILABLE`，并明确其对结论的限制。

## R5-05：建立 Anti-Loop 最小退出合同

本轮不再新增复杂 Agent 状态机工程，直接在计划中冻结以下执行规则：

```yaml
execution_contract:
  training: FORBIDDEN
  official_submission: FORBIDDEN_UNTIL_SEPARATE_APPROVAL

  screening:
    max_runs_per_candidate: 1
    max_promoted_candidates: 2
    threshold_changes_after_results: FORBIDDEN

  confirmation:
    max_candidates: 2
    max_finalists: 1

  final:
    max_candidates: 1
    reuse_for_tuning: FORBIDDEN
    fallback_to_runner_up_on_same_pool: FORBIDDEN

  blocked:
    duplicate_unchanged_checks: FORBIDDEN
    record_blocker_once: true
    close_affected_work_package: true

  stop_conditions:
    - insufficient_authorized_budget
    - required_opponent_pool_unavailable
    - invalid_artifact_or_evaluation_contract
    - no_supported_candidate_found
    - final_gate_failed

  prohibited_conclusions:
    - tactical_layer_has_no_value
    - house_only_equals_player_board
    - local_proxy_equals_md0
```

遇到 `INVALID` 时，可以在修复确定性执行缺陷后申请重跑，但必须保留原始无效运行记录，不能把正常 FAIL 重新标记为 INVALID 以获取第二次筛选机会。

---

# 六、修改后的正式 G-SUMO-PROXY 合同

这是五轮评审后统一的门禁版本，替代原 §4。

| Gate | 冻结验收条件 | 适用阶段 |
|---|---|---|
| G0a | DSL/schema/validator 合法 | Dry-run |
| G0b | M1 权重、节点及库 pins 完整性 | Dry-run |
| G0c | 仅发生授权的战术改动 | Dry-run |
| G0d | 关键分支可达、语义符合假设 | Dry-run |
| G0e | 完整比赛运行合法 | Dry-run |
| G0f | 统一评估入口、完整工件一致 | Dry-run |
| G1 | Pool B 等族权重配对改善 ≥0.05 | Confirmation / Final A |
| G2 | 配对改善 95% CI 下界 >0 | Confirmation / Final A |
| G3 | 任一对手族点估计降幅 ≤0.10 | Confirmation / Final A |
| G4 | House hard 点估计降幅 ≤0.05 | Confirmation / Final A |
| G5a | 独立种子重新通过 G1–G4 | Final A |
| G5b | 留出战术族整体改善 >0，单族降幅 ≤0.10 | Final B |
| G6 | 评估工件与待提交完整工件一致 | Final |
| G7 | 平台规则、预算、提交额度、回执合同关闭 | 提交前另审 |

特别说明：

- Screening 不是 G1/G2 正式验收。
- G3/G4/G5b 当前为点估计风险保护门，应同时报告 CI。
- G7 是提交治理门，不属于纯本地性能证明。
- 原 M-D0 继续独立保留为 BLOCKED。
- 上述阈值均为实验前设计建议，而非经过本轮数据标定的最优阈值。

---

# 七、修改后的最终执行顺序

以下是我批准的 P1 执行顺序。

{@body const phases=[{n:"Phase 0",name:"P1.1 合同修订",items:["修正 T1–T4 战术语义及命名","登记 S6 No-Push 负对照","完成 S5 四查，不能等价移植则取消","冻结 Pool A/B/C、族权重及完整工件哈希","冻结统计方法、种子池、成本上限"]},{n:"Phase 1",name:"Dry-run 与入口等价性",items:["验证 S0 两种评估入口等价性","统一使用完整 submission 工件","执行 structural diff 与节点绑定检查","执行关键战术分支可达性测试","实测单场及批次评估成本"]},{n:"Phase 2",name:"Screening",items:["使用 seeds 400–407","评估 S0/S1/S2/S3/S4/S6","计算 Pool B 跨族配对差","最多选择两个候选","冻结晋级决策，不调参"]},{n:"Phase 3",name:"Confirmation",items:["使用 seeds 410–441","S0 与最多两个候选执行配对评估","执行 G1/G2/G3/G4","选定唯一 S* 或终止研究","冻结 S* 完整工件"]},{n:"Phase 4",name:"Final",items:["使用独立 seeds 500–563","Final A 重新执行 G1–G4","Final B 验证留出战术族","执行 G5a/G5b/G6","保存原始对局矩阵和诊断证据"]},{n:"Phase 5",name:"提交前独立审议",items:["生成完整 P1 验收报告","关闭平台 F-1a 至 F-1e","核对原 M-D0 的 BLOCKED 状态","单独审议是否授权第一次提交"]}]}
{@body const [checked,setChecked]=DIL.useState([])}
<card gap={3}>
  <row align="center">
    <title size="md">P1.1 执行清单</title>
    <spacer/>
    <caption>{checked.length}/{phases.reduce((a,p)=>a+p.items.length,0)}</caption>
  </row>
  <box height="6px" radius="full" background="#88888820" clip={true}>
    <box height="6px" radius="full" background="#249478" width={`${checked.length/phases.reduce((a,p)=>a+p.items.length,0)*100}%`}/>
  </box>
  {#each phases as phase,i}
    <box gap={1}>
      <caption>{phase.n}</caption>
      **{phase.name}**
      {#each phase.items as item,j}
        <checkbox checked={checked.includes(`${i}-${j}`)} onChange={v=>setChecked(old=>v?[...old,`${i}-${j}`]:old.filter(k=>k!==`${i}-${j}`))}>
          <text size="sm">{item}</text>
        </checkbox>
      {/each}
    </box>
    {#if i<phases.length-1}<divider/>{/if}
  {/each}
  <button block variant="outline" onClick={()=>GenUI.copy(phases.map((p,i)=>`## ${p.n} — ${p.name}\n`+p.items.map((t,j)=>`- [${checked.includes(`${i}-${j}`)?"x":" "}] ${t}`).join("\n")).join("\n\n"))}><icon name="copy" size="sm"/> 复制完整执行清单</button>
</card>

---

# 八、最终整改台账

| ID | 整改项 | 优先级 | 发射前关闭 |
|---|---|---|---|
| R1-01 | T2 退出阈值方向错误 | P0 | 必须 |
| R1-02 | T3 残局分支可达性及领先量 | P0 | 必须 |
| R1-03 | T1 未证实的迟滞改动 | P1 | 必须 |
| R1-04 | T4 战术语义与命名错配 | P1 | 必须 |
| R1-05 | 增加 No-Push 负对照 | P1 | 必须 |
| R2-01 | 排除纯 House 主选拔设计 | P0 | 必须 |
| R2-02 | 冻结 Pool A/B/C | P0 | 必须 |
| R2-03 | 使用原生对手基础设施 | P1 | 必须 |
| R2-04 | G5a/G5b 分离 | P0 | 必须 |
| R2-05 | 对手缺失时降级合同 | P0 | 必须 |
| R3-01 | Screening 功效边界 | P0 | 必须 |
| R3-02 | 禁止从粗筛失败推断无价值 | P0 | 必须 |
| R3-03 | G1/G2 声明边界 | P1 | 必须 |
| R3-04 | Bootstrap 配对单位 | P0 | 必须 |
| R3-05 | 非劣效声明边界 | P1 | 必须 |
| R3-06 | Final 重新执行核心门 | P0 | 必须 |
| R3-07 | 种子及 evaluator 合同 | P0 | 必须 |
| R4-01 | 评估入口等价性 | P0 | Dry-run |
| R4-02 | G0 语义与可达性 | P0 | Dry-run |
| R4-03 | S5 兼容性修正 | P1 | 必须 |
| R4-04 | 平台五规则 | P1 | 提交前 |
| R4-05 | 三次提交条件化 | P1 | 提交前 |
| R5-01 | P0 知识表述修正 | P1 | 必须 |
| R5-02 | 科学声明及五态结果 | P0 | 必须 |
| R5-03 | 完整预算核算 | P0 | 必须 |
| R5-04 | 战术机理诊断证据 | P1 | 发射前定义 |
| R5-05 | Anti-Loop 退出合同 | P0 | 必须 |

整改总计：27 项。部分条目存在依赖关系，不代表需要实现 27 个独立工具。

---

# 九、最终评分与裁决

以下评分是设计审查的主观专业评价，不是运行验收结果。

<card gap={3}>
  {#each [{n:"战术研究方向",a:8.5,b:9.2},{n:"战术语义正确性",a:5.5,b:9.0},{n:"对手迁移设计",a:4.0,b:8.5},{n:"统计与种子协议",a:6.5,b:9.0},{n:"工件可追溯性",a:8.0,b:9.5},{n:"提交治理",a:7.5,b:9.0},{n:"预算与停止机制",a:6.5,b:9.0}] as r}
    <box gap={1}>
      <row align="center">
        <text weight="medium" size="sm">{r.n}</text>
        <spacer/>
        <caption>{r.a.toFixed(1)} → {r.b.toFixed(1)}</caption>
      </row>
      <box height="7px" radius="sm" background="#88888815">
        <box height="7px" radius="sm" width={`${r.a*10}%`} background="#9AA5B3"/>
      </box>
      <box height="7px" radius="sm" background="#88888815">
        <box height="7px" radius="sm" width={`${r.b*10}%`} background="#5088C2"/>
      </box>
    </box>
  {/each}
  <row wrap="wrap">
    <row align="center">
      <box size="9px" background="#9AA5B3" radius="sm"/>
      <caption>原计划</caption>
    </row>
    <row align="center">
      <box size="9px" background="#5088C2" radius="sm"/>
      <caption>修订后设计预期</caption>
    </row>
  </row>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>原计划设计评分</caption>
      <title size="2xl">6.64 / 10</title>
    </grid-item>
    <grid-item>
      <caption>修订方案设计预期</caption>
      <title size="2xl">9.03 / 10</title>
    </grid-item>
  </grid>
  <caption>七个维度等权平均。修订后评分为条件性预期，不能登记为已取得的验收分数。</caption>
</card>

最终裁决：

| 事项 | 状态 |
|---|---|
| P0 审计摘要 | ACCEPTED_AS_REPORTED |
| P1 总体研究方向 | APPROVED |
| 原 P1 计划直接发射 | NOT_APPROVED |
| P1.1 合同修订 | APPROVED |
| 固定 M1 零训练战术搜索 | CONDITIONAL_GO |
| S5 强制移植 | NO-GO |
| 新竞技代理门 | CONDITIONAL_GO |
| 原 M-D0 | BLOCKED |
| 新 policy 训练 | NOT_AUTHORIZED |
| 正式提交 | NOT_AUTHORIZED |

建议将最终裁决直接归档为：

```yaml
review_id: SUMO-P1-GPT-R5
review_date: 2026-12-08
review_rounds: 5

verdict: APPROVE_WITH_CONDITIONS
review_scope: DESIGN_ONLY

approved_direction:
  - fixed_m1_tactical_search
  - native_opponent_evaluation
  - paired_seed_and_side_comparison
  - independent_tactical_family_holdout
  - bounded_zero_training_experiment

required_revision: SUMO_P1_PLAN_v1.1.md

launch_status: BLOCKED_PENDING_PRECONDITIONS
training_status: NOT_AUTHORIZED
submission_status: NOT_AUTHORIZED
md0_status: BLOCKED

review_findings:
  total: 27
  closure_required: true

next_action:
  - revise_plan
  - freeze_candidate_semantics
  - freeze_opponent_and_seed_contracts
  - verify_budget
  - review_launch_preconditions

evidence_boundary:
  p0_contract: SUMMARY_REVIEWED
  source_code: NOT_INDEPENDENTLY_VERIFIED
  runtime_artifacts: NOT_INDEPENDENTLY_VERIFIED
  statistical_power: NOT_YET_CALIBRATED
  player_board_predictive_validity: UNESTABLISHED
  platform_submission_rules: OPEN
```

## 十、本轮最重要的三个修订

如果执行 Agent 只能优先处理三件事，我要求按以下顺序：

**第一，修正评估尺子。** 不要再次从纯 House 对手中选出一个自认为很强的策略。

**第二，修正战术语义。** T2 常量方向、T3 分支可达性、T4 反击定义必须与实际执行一致。

**第三，保留独立最终验证。** 不允许 Screening、Confirmation 和 Final 演化成反复寻找有利种子的过程。

本次五轮是对设计的连续批判性审查，并不是对五个已经实施的整改版本进行独立复验。上述 27 项尚未被我确认关闭，P0 全文、源码和运行工件也未独立核验。

**最终结论：APPROVE_WITH_CONDITIONS。**

先修订 P1.1，再做最小 dry-run。本轮最大的潜在成果，是发现一条不依赖新增 RL 训练、能够直接提高完整 Sumo 策略竞争力的路径。而不是再次证明 M1 能够击败 House。