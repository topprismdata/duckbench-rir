# DuckBench Sumo 专项咨询 · 第1轮
## 知识缺口检查与冠军突破路径

**总裁决：优先修正评估体系，其次优化 duckscript 策略层，再开展有针对性的 policy 训练。暂不消耗三次正式提交额度。**

这次发现的 duckscript 结构，是一个非常重要的研究突破。此前的 Sumo 实验一直试图通过优化底层运动 policy 来获得更强的竞技能力，但整个接战决策、空间控制、攻防转换和残局处理，实际上仍由未经优化的 stock 策略层决定。

这意味着，此前 M0/M1/M2/M3 的实验，主要是在优化运动能力，而不一定是在优化完整的 Sumo 竞技策略。

不过，目前不能直接断言 stock duckscript 就是排名垫底的根因。它是一个尚未被隔离验证、具有很高研究价值的变量。

## 一、重新理解 Sumo 的问题结构

<card gap={2}>
  <grid columns={2}>
    <grid-item>
      <caption>M1 本地混合对手成绩</caption>
      <title size="2xl" color="success">95.3%</title>
      <caption>120W / 4D / 4L，得分率</caption>
    </grid-item>
    <grid-item>
      <caption>M1 官方排名</caption>
      <title size="2xl" color="danger">8 / 8</title>
      <caption>Rating 1391</caption>
    </grid-item>
    <grid-item>
      <caption>冠军 Rating</caption>
      <title size="xl">1706</title>
    </grid-item>
    <grid-item>
      <caption>剩余提交额度</caption>
      <title size="xl">3 次</title>
    </grid-item>
  </grid>
  <divider/>
  <text weight="medium">核心矛盾：本地评估成绩没有转化为正式竞技排名。</text>
</card>

<box border radius="lg" padding={3} gap={2}>
  <svg viewBox="0 0 340 305" width="100%">
    <rect x="10" y="8" width="320" height="35" rx="6" fill="#8794A5" fillOpacity=".1" stroke="#8794A5"/>
    <text x="170" y="30" textAnchor="middle" fontSize="12" fill="currentColor">比赛环境 · 对手 · 红圈 · 时间</text>
    <path d="M170 43 V60" stroke="currentColor" opacity=".5"/>
    <rect x="10" y="60" width="320" height="88" rx="7" fill="#C58B36" fillOpacity=".08" stroke="#C58B36"/>
    <text x="24" y="79" fontSize="12" fontWeight="bold" fill="#C58B36">L2 战术决策层 · duckscript</text>
    {#each ["何时接战","何时撤退","抢占中心","残局处理"] as t,i}
      <rect x={22+(i%2)*151} y={87+Math.floor(i/2)*26} width="144" height="22" rx="3" fill="#C58B36" fillOpacity=".12"/>
      <text x={94+(i%2)*151} y={102+Math.floor(i/2)*26} textAnchor="middle" fontSize="10" fill="currentColor">{t}</text>
    {/each}
    <path d="M170 148 V165" stroke="currentColor" opacity=".5"/>
    <rect x="10" y="165" width="320" height="72" rx="7" fill="#5088C2" fillOpacity=".08" stroke="#5088C2"/>
    <text x="24" y="185" fontSize="12" fontWeight="bold" fill="#5088C2">L1 运动执行层 · RL policy / library</text>
    {#each ["home","face","push","find"] as t,i}
      <rect x={22+i*76} y="196" width="68" height="27" rx="4" fill="#5088C2" fillOpacity=".12"/>
      <text x={56+i*76} y="213" textAnchor="middle" fontSize="11" fill="currentColor">{t}</text>
    {/each}
    <path d="M170 237 V253" stroke="currentColor" opacity=".5"/>
    <rect x="10" y="253" width="320" height="40" rx="6" fill="#22946F" fillOpacity=".09" stroke="#22946F"/>
    <text x="170" y="270" textAnchor="middle" fontSize="11" fontWeight="bold" fill="currentColor">实际竞技行为</text>
    <text x="170" y="285" textAnchor="middle" fontSize="10" fill="currentColor">接触 · 推击 · 平衡 · 位置 · 胜负</text>
  </svg>
  <row align="center">
    <box size="10px" background="#C58B36" radius="sm"/>
    <caption>此前未系统优化的战术层</caption>
    <spacer/>
    <box size="10px" background="#5088C2" radius="sm"/>
    <caption>此前主要优化对象</caption>
  </row>
</box>

**我的判断：**当前最有价值的研究机会不是再做一次 M4 对手混合实验，而是首次将战术层与运动层作为两个可独立干预、联合优化的研究对象。

## 二、A：10 个知识缺口的逐项裁决与排序

我把这十个问题分为三个优先级。排序依据不是理论研究价值，而是**能否在仅剩三次提交机会的约束下，提高正式比赛成绩**。

| 排序 | 原编号 | 知识缺口 | 当前裁决 | 优先级 |
|---:|---:|---|---|---|
| 1 | #9 | Checkpoint 选择门径 | 现有代理指标已出现迁移失败 | P0 |
| 2 | #7 | Duckscript 战术优化 | 全新的可控变量，立即实验 | P0 |
| 3 | #10 | UNBOUND=skip | 可能存在严重信用分配缺陷 | P0 |
| 4 | #1 | 对手迁移 | 必须建立更有区分度的评估池 | P0 |
| 5 | #6 | 冠军策略分析 | 高价值，但不作为阻塞前置 | P0 |
| 6 | #2 | 原生多对手能力 | 基础设施已有，训练分布待研究 | P1 |
| 7 | #3 | GAMMA 与时间视野 | 存在明确理论疑点 | P1 |
| 8 | #8 | 三次提交策略 | 可立即制定合同 | P1 |
| 9 | #4 | Reward shaping | 有理论依据，但必须消融 | P2 |
| 10 | #5 | Draw reward | 当前配置未必有错 | P2 |

以下逐条解释。

### #1 对手迁移：真正需要解决的是泛化，而不是 house 胜率

**裁决：需要补充知识，尚无定论。**

M1 在 house 对手上已经接近饱和，但官方表现很差，说明 house 指标至少不能充分证明 player-board 竞争力。

一种可能的解释是，house 对手的行为分布过于单一，而 M1 学会了利用这些固定行为。

另一种可能是，stock duckscript 恰好适合与 house 对手交战，却容易被其他策略层克制。

这两种解释必须通过实验区分。

建议参考：

| 文献 | 可借鉴的方法 |
|---|---|
| [Policy Space Response Oracles: A Survey，2024](https://arxiv.org/abs/2403.02227) | 对手收益矩阵、策略种群、针对性最佳响应 |
| [Efficient Policy Space Response Oracles，2022](https://arxiv.org/abs/2202.00633) | 降低固定对手训练的探索低效 |
| [Global PSRO，ICML 2026](https://proceedings.mlr.press/v306/zhang26ho.html) | 在有限策略集合中寻找更难被利用的策略 |

这些研究均强调策略之间的相互作用，而不是假定单一平均胜率能够完整描述竞技实力。<Cite refs={["turn247457search0","turn247457academia39","turn247457search9"]}/>

**我的判断：**借鉴 PSRO 的评估思想即可，不必实现完整 PSRO 算法。

### #2 原生多对手：不要重复造 League

**裁决：技术能力已有定论，最优对手分布未知。**

按照你已经确认的 kit 能力，直接使用原生 `OPPONENT` 配置。

建议初始训练混合：

<card gap={3}>
  <title size="md">建议的初始对手采样分布</title>
  <row align="center">
    <svg viewBox="0 0 120 120" size="116px">
      {#each [{v:25,o:0,c:"#91A1B5"},{v:35,o:25,c:"#5088C2"},{v:20,o:60,c:"#249478"},{v:20,o:80,c:"#C78C3B"}] as s}
        <circle cx="60" cy="60" r="45" fill="none" stroke={s.c} strokeWidth="21" pathLength="100" strokeDasharray={`${s.v} ${100-s.v}`} strokeDashoffset={-s.o} transform="rotate(-90 60 60)"/>
      {/each}
      <text x="60" y="57" fontSize="18" fontWeight="bold" textAnchor="middle" fill="currentColor">100%</text>
      <text x="60" y="72" fontSize="10" textAnchor="middle" fill="currentColor">采样权重</text>
    </svg>
    <box flex={1} gap={2}>
      {#each [{n:"House hard",v:25,c:"#91A1B5"},{n:"历史 RL 策略",v:35,c:"#5088C2"},{n:"中心防守型",v:20,c:"#249478"},{n:"主动进攻型",v:20,c:"#C78C3B"}] as s}
        <row>
          <box size="10px" radius="sm" background={s.c}/>
          <text size="sm">{s.n}</text>
          <spacer/>
          **{s.v}%**
        </row>
      {/each}
    </box>
  </row>
  <caption>这是初始实验配比，不是已证明最优的训练分布。自定义战术对手需先构建并验证。</caption>
</card>

关键是 M1、M2、M3 都来自相近的策略谱系。如果只增加这三个对手，表面上是多对手训练，实际上可能仍然是同一种战术分布。

**要增加的是行为多样性，而不仅是 checkpoint 数量。**

### #3 GAMMA=0.995：与比赛时间结构是否匹配？

**裁决：存在明确理论风险，但必须结合 UNBOUND 一起检查。**

假设 learner 确实以 50Hz 的步长应用折扣，那么 20 秒比赛包含 1000 个折扣步。

{@body const [gamma,setGamma]=DIL.useState("0.995")}
{@body const g=Number(gamma)}
<card gap={3}>
  <title size="md">终局奖励折扣分析</title>
  <segmented-control options={[{"label":"0.995","value":"0.995"},{"label":"0.998","value":"0.998"},{"label":"0.999","value":"0.999"},{"label":"0.9995","value":"0.9995"}]} value={gamma} onChange={setGamma}/>
  <grid columns={2}>
    <grid-item>
      <caption>近似有效时间视野</caption>
      <title size="2xl">{(1/(1-g)/50).toFixed(1)} s</title>
    </grid-item>
    <grid-item>
      <caption>20 秒后的奖励权重</caption>
      <title size="2xl">{(Math.pow(g,1000)*100).toFixed(2)}%</title>
    </grid-item>
  </grid>
  <svg viewBox="0 0 330 187" width="100%">
    {#each [0,.25,.5,.75,1] as v}
      <line x1="39" y1={151-v*130} x2="315" y2={151-v*130} stroke="currentColor" strokeOpacity=".12"/>
      <text x="33" y={154-v*130} fontSize="9" textAnchor="end" fill="currentColor">{v*100}%</text>
    {/each}
    <rect x="246" y="21" width="69" height="130" fill="#C78C3B" fillOpacity=".1"/>
    <text x="280" y="13" textAnchor="middle" fontSize="9" fill="#C78C3B">红圈收缩期</text>
    {#each [0,5,10,15,20] as t}
      <text x={39+t/20*276} y="169" textAnchor="middle" fontSize="10" fill="currentColor">{t}s</text>
    {/each}
    <path d={Array.from({length:101},(_,i)=>`${i===0?"M":"L"}${39+i/100*276} ${151-Math.pow(g,i*10)*130}`).join(" ")} stroke="#5088C2" strokeWidth="2.5" fill="none"/>
  </svg>
  <caption>假设每秒 50 个 learner steps，实际应以 kit 的 action repeat 和折扣应用频率为准。</caption>
</card>

| Gamma | 近似时间视野 | 20s 后奖励权重 |
|---:|---:|---:|
| 0.995 | 4s | 0.67% |
| 0.998 | 10s | 13.51% |
| 0.999 | 20s | 36.77% |
| 0.9995 | 40s | 60.65% |

当前配置可能倾向于尽快获得胜利，同时弱化早期行为对远期胜负的信用分配。

但如果 `UNBOUND=skip` 导致 episode 在离开训练节点时直接终止，那么增加 Gamma 也无法让价值信号穿越这个截断边界。

**我的建议：**

先检查 episode 终止语义，随后只进行 `0.995 vs 0.999` 的单变量对照。暂不开展大规模 Gamma 网格搜索。

### #4 Reward shaping：应该加，但不是现在全部加进去

**裁决：理论方向明确，具体奖励设计仍需实验。**

建议使用 Potential-Based Reward Shaping，而不是简单将所有环境信号乘权重后相加。

Ng、Harada、Russell 在 1999 年提出的经典方法：

\[
F(s,s')=\gamma\Phi(s')-\Phi(s)
\]

在满足相应 MDP 假设和终止状态处理条件时，这种奖励变换可以保持原任务的最优策略。<Cite refs={["turn876565search0","turn876565search14"]}/>

Sumo 的候选势函数可以包含：

\[
\Phi(s)=
a\,m_{\mathrm{self}}
-b\,m_{\mathrm{opp}}
+c\,(r_{\mathrm{opp}}-r_{\mathrm{self}})
\]

这里的 margin、径向距离必须经过尺度归一化，系数暂不冻结。

| 信号 | 建议 | 原因 |
|---|---|---|
| `margin_self` | 第一优先 | 减少自身出圈 |
| 对手径向位置 | 第一优先 | 与出圈及近心判定有关 |
| 自身与对手近心差 | 第一优先 | 对齐残局目标 |
| `down_opp` / `z_opp` | 条件使用 | 倒地未必等于胜利 |
| `out_speed_self` | 先诊断后使用 | 可能抑制必要的主动运动 |
| `touching` | 不直接奖励累计量 | 可能学会无效持续接触 |
| `opp_bearing` | 优先用于战术判断 | 更适合作为接战条件 |

特别需要防止一种奖励漏洞：鸭子反复把对手推倒、等待其起身，再推倒，以获取大量 shaping reward，却始终不能结束比赛。

经典 reward shaping 文献就讨论过类似的接触奖励导致无效重复动作的问题。<Cite refs={["turn876565search12","turn876565search13"]}/>

### #5 w_draw=0：现在不应该修改

**裁决：原则上已有定论。**

如果比赛得分定义为：

- 胜：1
- 平：0.5
- 负：0

而训练奖励定义为：

- 胜：+10
- 平：0
- 负：−10

则在不考虑时间折扣等因素的完整终局回报下：

\[
R=20S-10
\]

两者具有相同的期望收益优化方向。

因此，`w_draw=0` 本身并不是问题。

如果将 draw reward 改为 +2 或 +5，反而可能改变胜、平、负之间的风险偏好，使策略更倾向于保平。

**我的判断：先保持 +10/0/−10。** 核对真正的问题是平局判定、终局奖励是否成功传递，以及折扣对不同终局时间的影响。

### #6 冠军策略：值得调查，但不能成为新的死循环

我重新搜索了 DuckBench 的公开信息。

第三方榜单可以查询到参赛者、评级、提交时间和部分训练信息，但本轮未找到能够确认冠军完整 duckscript、训练权重或可供下载的公开 replay 的资料。官方站点及 `skill.md` 本轮也未能直接读取。<Cite refs={["turn247457search2","turn247457search5","turn247457search6"]}/>

公开索引还显示榜单评级存在更新，因此本报告仍统一使用你提供的 1391/1706 快照。

冠军调查的状态应当记录为：

| 资产 | 当前状态 |
|---|---|
| 冠军榜位及提交元数据 | 部分公开 |
| 完整 duckscript | UNVERIFIED |
| RL policy 权重 | UNVERIFIED |
| 公开 replay | UNVERIFIED |
| 冠军训练配方 | UNVERIFIED |
| 复刻冠军策略 | BLOCKED |

建议检查官方 CLI 帮助、公开提交详情和赛事文档中明确支持的读取方式。只使用合法公开或已授权获取的资产。

如果能看到 replay，优先观察接战时间、径向位置、追击频率、终局站位，而不是立刻尝试复刻神经网络。

**冠军不可下载，不构成暂停我方研究的理由。**

### #7 Duckscript 策略优化：本轮最值得投入的方向

**裁决：GO。**

目前 stock 策略有一个非常值得检验的结构性特征：

`t < 14`

而红圈在第 15 秒后收缩，第 20 秒按照近心条件判定。

这意味着主动接战的触发窗口，与残局阶段存在人为划分。

但不能据此断言第 14 秒之后完全停止攻击，因为仍需要核对正在执行的 `push` 节点、退出条件及实际状态转换顺序。

建议先建立四个战术族：

<box gap={3}>
  <row align="start">
    <svg viewBox="0 0 110 110" size="100px">
      <circle cx="55" cy="55" r="46" fill="none" stroke="#D15E52" strokeWidth="2"/>
      <circle cx="55" cy="55" r="26" stroke="currentColor" strokeDasharray="3 3" opacity=".25" fill="none"/>
      <circle cx="55" cy="55" r="8" fill="#5088C2"/>
      <circle cx="82" cy="33" r="8" fill="#CB9143"/>
      <path d="M72 39 L64 46" stroke="#CB9143" strokeWidth="2" fill="none"/>
      <path d="M68 46 L64 46 L65 41" stroke="#CB9143" fill="none" strokeWidth="2"/>
    </svg>
    <box flex={1} gap={1}>
      **T1 · Center Defender（中心防守型）**

      占据中心附近，减少无意义追击，让主动进攻方承担更多径向移动风险。
      <caption>验证：中心占有率、被推离中心的概率、超时胜率。</caption>
    </box>
  </row>
  <divider/>
  <row align="start">
    <svg viewBox="0 0 110 110" size="100px">
      <circle cx="55" cy="55" r="46" fill="none" stroke="#D15E52" strokeWidth="2"/>
      <circle cx="53" cy="57" r="8" fill="#5088C2"/>
      <circle cx="75" cy="41" r="8" fill="#CB9143"/>
      <path d="M60 52 L69 45 M82 34 L94 23" stroke="#5088C2" strokeWidth="2" fill="none"/>
      <path d="M87 23 L94 23 L92 30" stroke="#5088C2" strokeWidth="2" fill="none"/>
    </svg>
    <box flex={1} gap={1}>
      **T2 · Opportunistic Push（机会型进攻）**

      仅在自身安全余量充足、对手处于外侧且姿态有利时接战。
      <caption>验证：有效向外位移、接战收益、主动出圈率。</caption>
    </box>
  </row>
  <divider/>
  <row align="start">
    <svg viewBox="0 0 110 110" size="100px">
      <circle cx="55" cy="55" r="46" fill="none" stroke="#D15E52" strokeWidth="2" opacity=".35" strokeDasharray="4 4"/>
      <circle cx="55" cy="55" r="29" fill="none" stroke="#D15E52" strokeWidth="2"/>
      <circle cx="75" cy="68" r="8" fill="#5088C2"/>
      <circle cx="32" cy="51" r="8" fill="#CB9143"/>
      <path d="M67 64 L52 55 L59 52 M52 55 L55 62" stroke="#5088C2" strokeWidth="2" fill="none"/>
    </svg>
    <box flex={1} gap={1}>
      **T3 · Endgame Controller（残局控制型）**

      根据剩余时间、红圈收缩速度和近心优势，动态切换进攻、回中心与保持姿态。
      <caption>验证：15–20s 失效率、终局近心差、残局翻盘率。</caption>
    </box>
  </row>
  <divider/>
  <row align="start">
    <svg viewBox="0 0 110 110" size="100px">
      <circle cx="55" cy="55" r="46" fill="none" stroke="#D15E52" strokeWidth="2"/>
      <circle cx="40" cy="55" r="8" fill="#5088C2"/>
      <circle cx="79" cy="55" r="8" fill="#CB9143"/>
      <path d="M69 55 H52 M58 50 L52 55 L58 60" stroke="#CB9143" strokeWidth="2" fill="none"/>
      <path d="M40 43 Q55 21 75 43" stroke="#5088C2" strokeWidth="2" fill="none" strokeDasharray="3 3"/>
    </svg>
    <box flex={1} gap={1}>
      **T4 · Counterattack（反击型）**

      先保持有利站位，再针对对手接近时的姿态与运动方向切换进攻。
      <caption>验证：被动接战胜率、反击收益、切换延迟。</caption>
    </box>
  </row>
  <caption>蓝色代表我方，橙色代表对手。以上均为待验证战术假设，不是已知冠军策略。</caption>
</box>

四种策略全部先使用 M1 的相同权重。

这样才能回答一个此前没有回答过的问题：

**在完全不改变 RL policy 的情况下，仅仅修改比赛决策逻辑，能否显著提高竞技表现？**

### #8 三次提交额度

后面单独制定提交合同。原则上已有明确判断：不进行没有新假设的重复提交，不浪费额度占位。

### #9 Checkpoint 选择：必须重建门禁

**裁决：当前门禁的竞技预测能力不足。必须修改。**

你提出的：

> house:hard + M1/M2/M3 round-robin

比原有的单一 house TS 更合理，但仍然存在同质化问题。

更好的方法是建立轻量级的对手收益矩阵，并且按战术族分层。

<card gap={3}>
  <title size="md">候选策略 × 对手收益矩阵</title>
  <caption>以下为示意数据，不是 DuckBench 实测结果。</caption>
  <svg viewBox="0 0 340 214" width="100%">
    {#each ["Hard","M1","M2","M3","中心型","进攻型","残局型"] as n,i}
      <text x={82+i*36} y="24" textAnchor="start" transform={`rotate(-40 ${82+i*36} 24)`} fontSize="9" fill="currentColor">{n}</text>
    {/each}
    {#each [{n:"M1+Stock",v:[94,50,65,67,25,48,30]},{n:"M1+T1",v:[85,68,63,62,50,73,43]},{n:"M1+T2",v:[89,66,58,70,72,55,60]},{n:"M1+T3",v:[88,63,65,68,56,64,50]},{n:"M1+T4",v:[80,57,61,55,60,78,54]}] as r,j}
      <text x="68" y={54+j*30} fontSize="10" textAnchor="end" fill="currentColor">{r.n}</text>
      {#each r.v as v,i}
        <rect x={73+i*36} y={35+j*30} width="34" height="28" rx="3" fill={v>=50?"#249478":"#C66A51"} fillOpacity={.12+Math.abs(v-50)/55*.75}/>
        <text x={90+i*36} y={53+j*30} fontSize="10" fill="currentColor" textAnchor="middle">{v}</text>
      {/each}
    {/each}
    <text x="170" y="200" fill="currentColor" fontSize="10" textAnchor="middle">每格 = W + 0.5D 的百分比</text>
  </svg>
  <caption>不能只选第一列最高的策略。重点关注跨战术族表现、薄弱对手和克制关系。</caption>
</card>

建议本地指标：

| 指标 | 职责 |
|---|---|
| 跨对手族等权得分率 | 主选拔指标 |
| 相对 M1 的配对得分增益 | 统计改进证据 |
| 独立战术族表现 | 检验迁移能力 |
| 最弱对手族得分 | 防止严重克制 |
| 主动出圈率 | 失败机制诊断 |
| 15–20s 残局得分 | 终局能力诊断 |
| House hard 胜率 | 基础回归保护 |
| 本地 BT rating | 辅助描述，不是官方 Elo |

注意：在没有外部参赛者策略、正式对局或历史本地—官方相关性数据之前，**任何本地指标都不能被称为已经验证的 player-board 预测器。**

应该称为 `PROVISIONAL_COMPETITIVE_PROXY`。

### #10 UNBOUND=skip：可能比 Gamma 更严重

这是你十个问题中，我最担心的底层训练机制。

假设完整比赛的节点轨迹是：

<box border radius="lg" padding={3} gap={2}>
  <svg viewBox="0 0 340 186" width="100%">
    {#each [{n:"open",x:7,y:10,b:false},{n:"settle",x:118,y:10,b:false},{n:"home",x:229,y:10,b:true},{n:"face",x:229,y:58,b:true},{n:"push",x:118,y:58,b:true},{n:"recover",x:7,y:58,b:false},{n:"find",x:7,y:112,b:true},{n:"spin",x:118,y:112,b:false},{n:"终局胜负",x:229,y:112,b:null}] as s}
      <rect x={s.x} y={s.y} width="100" height="28" rx="4" stroke={s.b===null?"#249478":s.b?"#5088C2":"#999999"} fill={s.b===null?"#249478":s.b?"#5088C2":"#999999"} fillOpacity=".12"/>
      <text x={s.x+50} y={s.y+18} fontSize="11" fill="currentColor" textAnchor="middle">{s.n}</text>
    {/each}
    <path d="M107 24 H118 M218 24 H229 M279 38 V58 M229 72 H218 M118 72 H107 M57 86 V112 M107 126 H118 M218 126 H229" stroke="currentColor" strokeOpacity=".5" fill="none"/>
    <line x1="112" y1="49" x2="112" y2="95" stroke="#D15E52" strokeWidth="2" strokeDasharray="4 3"/>
    <text x="112" y="104" fontSize="9" fill="#D15E52" textAnchor="middle">潜在截断</text>
    <text x="170" y="171" fontSize="10" fill="currentColor" textAnchor="middle">示意：终局奖励可能无法传回前序训练节点</text>
  </svg>
  <row>
    <box size="10px" background="#5088C2" radius="sm"/>
    <caption>训练节点</caption>
    <box size="10px" background="#999999" radius="sm"/>
    <caption>Library 节点</caption>
    <box size="10px" background="#249478" radius="sm"/>
    <caption>完整比赛结果</caption>
  </row>
</box>

如果 `push → recover` 的切换直接终止训练 episode，而比赛还没有结束，就必须确认 learner 到底收到了什么：

- 真正的 `terminated`，还是可 bootstrap 的 `truncated`？
- 离开训练节点时是否存在 reward？
- 后续完整比赛的胜负是否会回传？
- 再次进入训练节点是否开始全新的 episode？
- Value function 是否能跨节点边界估计后续收益？

如果答案是直接结束、奖励为零、禁止 bootstrap，那么当前的训练任务就不是完整的 20 秒 Sumo，而是一个被战术节点切分的局部子任务。

**这将严重改变训练问题本身。**

不建议未经检查就将全部九个节点设为训练节点。某些 library 动作可能已经非常稳定，例如起身恢复；训练这些节点反而可能破坏原有技能。

第一优先应当是让固定 library 动作继续执行，同时正确保留完整比赛的时间和价值传递语义。是否能使用 kit 原生配置完成，必须检查本地源码后再决定。

---

## 三、B：从 1391 提升的最优路径

我选择：**策略层先行，训练机制审计并行，训练配方随后跟进。**

而不是两条训练路线同时启动。

理由是策略层实验可以复用现有 checkpoint，成本明显低于重新训练，而且具有更强的因果识别能力。

<box border radius="lg" padding={3} gap={2}>
  <svg viewBox="0 0 340 318" width="100%">
    {#each [{x:65,y:7,w:210,t:"P0 · 评估体系与终止语义审计",c:"#718096"},{x:5,y:65,w:160,t:"Track A · 战术层",c:"#5088C2"},{x:175,y:65,w:160,t:"Track B · 训练机制",c:"#C58B36"},{x:5,y:115,w:160,t:"固定 M1，测试 T1–T4",c:"#5088C2"},{x:175,y:115,w:160,t:"UNBOUND / Gamma 审计",c:"#C58B36"},{x:65,y:170,w:210,t:"确定新的策略基线 T*",c:"#249478"},{x:65,y:220,w:210,t:"针对失败机制训练 P*",c:"#249478"},{x:65,y:270,w:210,t:"独立留出验证 → 提交门",c:"#249478"}] as n}
      <rect x={n.x} y={n.y} width={n.w} height="36" rx="5" fill={n.c} fillOpacity=".11" stroke={n.c}/>
      <text x={n.x+n.w/2} y={n.y+22} fontSize="10.5" textAnchor="middle" fill="currentColor">{n.t}</text>
    {/each}
    <path d="M170 43 V54 H85 V65 M170 54 H255 V65 M85 101 V115 M255 101 V115 M85 151 V160 H170 V170 M255 151 V160 H170 M170 206 V220 M170 256 V270" fill="none" stroke="currentColor" strokeOpacity=".55"/>
  </svg>
  <caption>先降低研究不确定性，再消耗训练预算。</caption>
</box>

### 阶段 P0：源码审计，不启动训练

建议检查以下文件和对应实现。

| 检查对象 | 必须回答的问题 |
|---|---|
| `GUIDE.md` | 提交和节点绑定合同 |
| `programs/sumo-roles.json` | 全部状态转换及优先顺序 |
| `programs/sumo-medium.json` | 与 stock 策略的实际区别 |
| `configs/e4/sumo_hard.py` | 当前配置与实际生效参数 |
| Environment reward | 胜负、超时、平局判定 |
| UNBOUND 实现 | 终止、截断、价值传递 |
| Observation schema | 变量单位、方向、坐标系 |
| Submission exporter | 修改后的 program 是否完整进入提交物 |

交付物：`SUMO_P0_CONTRACT.md`

不要扩展为大规模知识图谱项目。只解决这八个直接影响实验的问题。

### 阶段 P1：固定 Policy，搜索战术空间

建议实验矩阵：

| 实验 | Policy | Duckscript | 训练 |
|---|---|---|---|
| S0 | M1 | Stock | 0 |
| S1 | M1 | T1 中心防守 | 0 |
| S2 | M1 | T2 机会进攻 | 0 |
| S3 | M1 | T3 残局控制 | 0 |
| S4 | M1 | T4 反击 | 0 |
| S5 | M1 | Medium program | 0，条件允许时 |

S5 必须先检查 observation、动作节点、policy 绑定和模型输入是否兼容。不能假定把权重换到另一个 program 就可以正常工作。

每个实验先跑固定小规模种子筛选，再让领先的两个进入独立留出评估。

### 阶段 P2：验证战术层与 Policy 的交互作用

这是整个研究的核心 2×2 消融。

|  | Stock program | 新战术 T* |
|---|---|---|
| 原 M1 policy | A：原始基线 | B：只改战术 |
| 新训练 policy P* | C：只改训练 | D：联合优化 |

需要计算：

\[
\Delta_{\mathrm{tactic}}=B-A
\]

\[
\Delta_{\mathrm{policy}}=C-A
\]

\[
\Delta_{\mathrm{interaction}}=D-B-C+A
\]

所有差值均使用同一对手池、同一评估条件下的得分率。

如果 B 已明显优于 A，就证明战术层有独立优化价值。

如果 D 优于 B 和 C，则说明新训练策略与新战术存在联合收益。

如果 D 反而更差，就不能简单把两个有效改动机械组合。

### 阶段 P3：训练配方实验顺序

| 实验 | 单一改变 | 发射条件 |
|---|---|---|
| R0 | 修复训练边界语义 | 审计确认存在问题 |
| R1 | 对手分布 | 发现明显对手克制 |
| R2 | Gamma 0.995 → 0.999 | 完整终局价值传递成立 |
| R3 | Potential-based shaping | 已定位具体运动失败机制 |
| R4 | 新增训练节点 | 证明 library 节点是性能瓶颈 |

不要在同一轮把对手、奖励、Gamma、program 和训练节点全部修改。

否则即使成功，也无法判断改进来自哪里；失败则更难诊断。

---

## 四、建立新的竞技 Gate

我不建议直接废除原 M-D0，也不建议在无法获得 Top 2 对手的情况下，把新的本地门禁伪装成 M-D0 等价门。

应该增加一个独立的 `G-SUMO-PROXY`。

| Gate | 验收内容 | 建议初始阈值 |
|---|---|---|
| G0 | 合法性、绑定、导出及可运行性 | 全部 PASS |
| G1 | 跨对手族配对得分改善 | ≥0.05 pts/round |
| G2 | 配对增益统计检验 | 95% CI 下界大于 0 |
| G3 | 最弱对手族回归 | 降幅不超过 0.10 |
| G4 | House hard 基础能力 | 不出现实质性退化 |
| G5 | 独立战术族留出评估 | 整体增益方向一致 |
| G6 | 完整比赛与导出一致性 | PASS |

上述数值是我的**预注册候选阈值**，需要先根据基线复测方差和评估预算标定，不能看完实验结果后再选阈值。

建议评估规模：

- Screening：每个对手 16 场。
- Confirmation：每个对手 64 场。
- Final：独立种子与留出战术族，每个对手 64–128 场。

如果环境存在位置或出生方向不对称，必须进行换边配对。

统计分析需要以种子、换边配对和对手分层为基础，不能把所有对局都当成完全独立、同分布的伯努利样本。

**M-D0 依然是 BLOCKED；G-SUMO-PROXY 是不同的评价合同。**

---

## 五、C：三次提交额度怎么分配？

我的判断是：三次额度不能平均分配给三个普通候选，而应该购买三次具有明确目的的正式竞争证据。

<box gap={3}>
  <row align="start">
    <box background="surface-tertiary" radius="lg" size="44px" align="center" justify="center">
      <title size="xl">01</title>
    </box>
    <box flex={1} gap={1}>
      **第一次：战术突破**

      首选 M1 + 新 duckscript，在通过新竞技代理门后提交。

      研究目的：验证策略层改进能否迁移至正式玩家池。
      <caption>不重新提交没有显著变化的 M1。</caption>
    </box>
  </row>
  <divider/>
  <row align="start">
    <box background="surface-tertiary" radius="lg" size="44px" align="center" justify="center">
      <title size="xl">02</title>
    </box>
    <box flex={1} gap={1}>
      **第二次：联合优化**

      基于第一次结果及本地失败机制，提交经过针对性训练的新 policy + 新 program。

      研究目的：验证运动执行层是否能进一步提升战术能力。
      <caption>等待首轮评级具有足够解释价值后再决策。</caption>
    </box>
  </row>
  <divider/>
  <row align="start">
    <box background="surface-tertiary" radius="lg" size="44px" align="center" justify="center">
      <title size="xl">03</title>
    </box>
    <box flex={1} gap={1}>
      **第三次：最终竞争候选**

      综合此前证据，选择经过新一轮独立验证的最强完整策略。

      研究目的：获得本轮最高可信竞技实力。
      <caption>不因额度尚未用完而强制提交。</caption>
    </box>
  </row>
</box>

不过，提交之前必须确认平台的三个规则：

| 规则 | 对策略的影响 |
|---|---|
| 新版本是否继承旧评级 | 决定能否先占位 |
| 榜单保留最佳版本还是仅最新版本 | 决定提交退化风险 |
| 评级需要多少对局才能稳定 | 决定何时可以解释反馈 |

我本轮未独立核实这些平台行为，因此不批准任何基于“先占位即可保 Rating”的假设。

还要注意：官方评级受对手构成、初始评级和对局数量影响，第一次提交的评级变动不能直接当成战术改动的精确因果效应。

---

## 六、D：你们还没有注意到的十个坑

| ID | 潜在缺陷 | 风险 |
|---|---|---|
| H01 | 训练 episode 不等于完整比赛 | 极高 |
| H02 | Stock program 与 policy 的共适应 | 极高 |
| H03 | 多个 checkpoint 实际属于相同战术族 | 高 |
| H04 | 红圈收缩改变状态转换的有效范围 | 高 |
| H05 | 状态转换频繁抖动 | 高 |
| H06 | 场地换边及出生方向不对称 | 高 |
| H07 | 对手倒地信号被误当成胜利 | 中高 |
| H08 | 本地 BT 与官方 Elo 混用 | 高 |
| H09 | 导出 program 与训练 program 不一致 | 极高 |
| H10 | 缺少独立战术族留出池 | 极高 |

其中四个需要特别解释。

### H01：终止语义

如果训练 policy 永远看不到 `recover` 之后的终局结果，可能无法学习避免需要恢复的动作。

这不是单纯调整 reward 或 Gamma 能解决的问题。

### H02：策略层与运动层共适应

M1 在 stock program 的特定状态分布中训练。

如果 T* 允许在更远距离、更晚时间或更差姿态下进入 `push`，M1 可能会遭遇从未充分训练过的状态。

因此，新 duckscript 不一定能够立即发挥 M1 的全部能力。

这也是为什么必须做 2×2 消融。

### H04：红圈收缩与硬编码阈值

按照你提供的 stock 条件：

\[
r(t)=0.5-0.04\max(t-15,0)
\]

push 的撤退边界为：

\[
d_{\mathrm{exit}}(t)=\min(0.3,r(t)-0.14)
\]

<card gap={2}>
  <title size="md">Stock 策略的时间相关空间约束</title>
  <Chart content={{"chartType":"line","xKey":"t","xAxisLabel":"比赛时间（s）","series":[{"dataKey":"ring","label":"红圈半径","valueSuffix":" m"},{"dataKey":"exit","label":"Push 退出阈值","valueSuffix":" m"},{"dataKey":"entry","label":"接战距离上限（几何项）","valueSuffix":" m"}],"data":[{"t":"0","ring":0.5,"exit":0.3,"entry":0.22},{"t":"5","ring":0.5,"exit":0.3,"entry":0.22},{"t":"10","ring":0.5,"exit":0.3,"entry":0.22},{"t":"14","ring":0.5,"exit":0.3,"entry":0.22},{"t":"15","ring":0.5,"exit":0.3,"entry":0.22},{"t":"16","ring":0.46,"exit":0.3,"entry":0.22},{"t":"17","ring":0.42,"exit":0.28,"entry":0.22},{"t":"18","ring":0.38,"exit":0.24,"entry":0.18},{"t":"19","ring":0.34,"exit":0.2,"entry":0.14},{"t":"20","ring":0.3,"exit":0.16,"entry":0.1}]}}/>
  <caption>根据所给公式计算，假定距离单位为米。接战曲线仅展示几何项，实际主动接战还受到 t &lt; 14 等条件限制。</caption>
</card>

到最后 5 秒，红圈半径由 0.5 缩至 0.3，而面积缩小了 64%。

这不是轻微的环境变化，而是比赛空间发生了显著改变。

如果 `home` 和 `push` 的切换没有充分考虑惯性、径向速度和制动距离，策略可能在触发撤退时已经无法及时回到安全区域。

建议验证动态安全余量：

\[
m_{\mathrm{pred}}
=r(t+\tau)-d_{\mathrm{self}}(t+\tau)
\]

这里的预测位置可以先采用简单的运动学近似，不需要训练 world model。

该方法是否能在 duckscript 表达式中实现，仍需检查 DSL 支持的变量和运算。

### H05：节点切换抖动

新战术很容易引入如下循环：

`home → face → push → home → face → push`

如果切换过于频繁，policy 可能无法完成一个有效运动周期，最终出现持续调整姿态但没有有效推击的行为。

建议记录：

- 各节点驻留时间。
- 每秒节点切换次数。
- 接战后首次有效接触时间。
- push 到 home 的退出原因。
- 每次 push 的净径向收益。

不要直接设定一个未经验证的最小驻留时间，而应先测量现有策略分布，再决定是否引入 hysteresis。

---

## 七、知识库应该补充什么？

建议新增七条待验证知识，不要将研究假设提前冻结为事实。

| ID | 知识主题 | 初始状态 |
|---|---|---|
| K-S01 | House 指标存在 player-board 迁移缺口 | OBSERVED |
| K-S02 | Duckscript 战术层属于可优化提交物 | DECLARED，待原件绑定 |
| K-S03 | 节点切换可能截断终局信用分配 | HYPOTHESIS |
| K-S04 | Gamma 与完整比赛视野的关系 | DERIVED，频率待核验 |
| K-S05 | +10/0/−10 与 1/0.5/0 的收益映射 | DERIVED |
| K-S06 | 对手行为多样性与 checkpoint 多样性不同 | RESEARCH_PRINCIPLE |
| K-S07 | 本地竞技代理不等价于 M-D0 | CONSTRAINT |

特别是 K-S03，不应在没有源码与实际轨迹证据之前就声称已经找到根因。

---

## 八、下一轮可直接执行的工作包

建议命名：

**SUMO — Tactical Frontier Discovery**

{@body const tasks=[["P0-01","冻结 M1 原始 program、policy、配置与哈希"],["P0-02","核对 UNBOUND、terminated、truncated、bootstrap"],["P0-03","核对 Gamma 实际应用步频"],["P0-04","核对 stock 与 medium 状态机、比赛终局规则"],["P0-05","核对合法提交、版本替换和评级继承合同"],["P1-01","构建原生对手收益矩阵，不造新 league 框架"],["P1-02","实现 T1/T2/T3/T4 战术候选"],["P1-03","固定 M1 权重开展配对 Screening"],["P1-04","对最佳战术候选执行独立留出验证"],["P2-01","选择一个有证据支持的训练机制改动"],["P2-02","完成策略层 × policy 的 2×2 消融"],["P3-01","竞技代理门通过后审议第一次提交"]]}
{@body const [done,setDone]=DIL.useState([])}
<card gap={3}>
  <row>
    <title size="md">执行清单</title>
    <spacer/>
    <caption>{done.length}/{tasks.length} 完成</caption>
  </row>
  <box height="6px" radius="full" background="#88888820" clip={true}>
    <box height="6px" radius="full" background="#249478" width={`${done.length/tasks.length*100}%`}/>
  </box>
  {#each tasks as t,i}
    {#if i===0 || i===5 || i===9 || i===11}
      <text weight="medium" size="sm" color="secondary">{i===0?"P0 · 合同审计":i===5?"P1 · 战术搜索":i===9?"P2 · 定向训练":"P3 · 提交决策"}</text>
    {/if}
    <checkbox checked={done.includes(i)} onChange={v=>setDone(old=>v?[...old,i]:old.filter(x=>x!==i))}>
      <text size="sm" weight="medium">{t[0]}</text> {t[1]}
    </checkbox>
  {/each}
  <button block variant="outline" onClick={()=>GenUI.copy(tasks.map((t,i)=>`- [${done.includes(i)?"x":" "}] ${t[0]} ${t[1]}`).join("\n"))}><icon name="copy" size="sm"/> 复制执行清单</button>
</card>

建议资源分配：

<box gap={2}>
  {#each [{n:"评估与源码审计",v:20,c:"#89919D"},{n:"Duckscript 战术搜索",v:45,c:"#5088C2"},{n:"定向 Policy 训练",v:25,c:"#249478"},{n:"最终独立验证",v:10,c:"#C58B36"}] as r}
    <row>
      <text weight="medium">{r.n}</text>
      <spacer/>
      **{r.v}%**
    </row>
    <box height="8px" radius="full" background="#88888815">
      <box height="8px" radius="full" width={`${r.v}%`} background={r.c}/>
    </box>
  {/each}
  <caption>指本轮总体研究资源的建议分配，并非纯训练时间。具体预算需结合当前可用额度确定。</caption>
</box>

延续此前 Anti-Loop 原则：每个工作包必须有明确交付、停止条件和阻塞处理。冠军策略不可获得时，记录一次阻塞即可，不允许反复检查。

---

## 九、最终裁决

| 决策项 | 裁决 |
|---|---|
| 重复 M1/M2/M3 类续训 | HOLD |
| 自定义 duckscript | GO |
| 固定 M1 的零训练战术实验 | GO |
| 原生多对手收益矩阵 | GO |
| 新建完整 League 基础设施 | NO-GO |
| UNBOUND 信用分配审计 | P0 / GO |
| Gamma 0.999 实验 | CONDITIONAL GO |
| Potential-based shaping | CONDITIONAL GO |
| 修改 w_draw=0 | HOLD |
| 训练全部九个节点 | HOLD |
| House-only 替代 M-D0 | REJECT |
| 新建独立竞技代理门 | GO |
| 立即消耗提交额度 | HOLD |

**总体裁决：APPROVE_WITH_CONDITIONS — TACTICAL_FIRST**

本轮分析基于你提供的 kit 结构、配置、比赛规则及实验数据，并结合公开强化学习文献。没有直接审阅本地 kit 源码、冠军完整提交物或实际轨迹，因此 UNBOUND 缺陷、stock 战术失效、新对手分布及奖励改进均不能视为已证实结论。

## 十、最重要的战略反思

过去的研究可能把 Sumo 当成了一个纯强化学习问题：

\[
\max_{\theta} J(\theta)
\]

实际上，按照你发现的提交结构，它更接近一个混合策略优化问题：

\[
\max_{P,\theta}J(P,\theta;\mathcal O)
\]

其中：

- \(P\)：Duckscript 战术决策程序。
- \(\theta\)：底层神经网络运动策略。
- \(\mathcal O\)：竞争对手分布。

此前主要搜索的是 \(\theta\)，而 \(P\) 长期固定，\(\mathcal O\) 又高度依赖 house 对手。

现在，真正的机会是打开此前没有搜索过的维度。

这并不能保证从 1391 直接提升到 1706，但相比继续进行传统续训，我认为这是目前证据支持度更高、信息收益更大、训练成本更低的突破路径。

**下一步不是 M4，而是 S0–S5：固定 M1，第一次系统性优化 duckscript 战术层。**