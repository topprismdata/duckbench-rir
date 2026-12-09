# Wheel 平衡角机制 · 阶段一 GPT 三会话回复原文（raw，canonical = msgs[1]）

- 抓取：2026-12-07T16:44Z 前后 via relay backend-api（Bearer accessToken）
- 每会话取 msgs[1].text 全文；msgs[2] 经 jq contains 验证为 msgs[1] 的逐字子串（重复尾段），不收录
- 无损原件（含 ct capture epoch）：wheel-balance-angle-stage1-conv-{theta,A,B}.json
- 整合摘要见 wheel-balance-angle-stage1-gpt-verdicts-2026-12-08.md

---

# 会话① θ机制实验裁决 cid=6b16de93-369c-83e9-a5da-fc66c5b38c9e（msgs[1].ct=1796660891.84 ≈ 2026-12-07T16:28:11Z）

# Wheel 平衡角机制 · 阶段一独立评审裁决

## 0. 总裁决

<card gap={3}>
  <row align="center">
    <badge color="warning">APPROVE_WITH_CONDITIONS</badge>
    <spacer/>
    <caption>阶段一 · 实验设计裁决</caption>
  </row>
  <title size="xl">主刀选择 E：θ-curriculum</title>
  辅以 G 的步态与姿态机制诊断，但暂不增加姿态奖励、不修改 actor 输入、不调整 PPO 超参数。
  <divider/>
  <grid columns={2} gap={3}>
    <grid-item>
      <caption>当前稳态角</caption>
      <title size="2xl" tabularNums={true}>24.9°</title>
    </grid-item>
    <grid-item>
      <caption>目标稳态角</caption>
      <title size="2xl" tabularNums={true}>30–31°</title>
    </grid-item>
    <grid-item>
      <caption>当前 FAST 稳态速度</caption>
      <title size="xl">0.698 m/s</title>
    </grid-item>
    <grid-item>
      <caption>纪录第一圈稳态速度</caption>
      <title size="xl">0.826 m/s</title>
    </grid-item>
  </grid>
  <divider/>
  <text color="secondary" size="sm">批准机制验证与受控实验设计；暂不批准无条件长训或正式榜单提交。</text>
</card>

我的核心判断是：**当前最值得研究的，不是怎样进一步提高速度奖励，而是怎样让策略发现、进入并维持一个不同的动力学工作点。**

但是，任务书中有三个推论超出了现有证据：

- 平衡角可以解释大部分速度差距，但尚不能证明它是全部因果来源。
- Actor 没有直接观测 θ，不等于 θ 在现有观测历史中完全不可辨识。
- 已测试的 reward 重加权方案未获得突破，不等于所有奖励塑形路径均已被证伪。

这三个区别直接影响下一轮实验设计。

## 1. A–B：证据与物理机制复核

### 1.1 同窗口修正：接受

第一圈末 3 秒明显优于此前的整段与续跑段混合比较。撤销关于中途跌至 0.9° 的旧解释是正确的。

<card gap={2}>
  <title>第一圈末 3 秒对照</title>
  <caption>轮缘角（°）</caption>
  <row>
    <text size="sm" color="secondary">当前 FAST</text>
    <spacer/>
    **24.9°**
  </row>
  <box height={15} radius="sm" background="#88888820">
    <box height={15} width="71.14%" radius="sm" background="#8493A7"/>
  </box>
  <row>
    <text size="sm" color="secondary">纪录轨迹</text>
    <spacer/>
    **30.6°**
  </row>
  <box height={15} radius="sm" background="#88888820">
    <box height={15} width="87.43%" radius="sm" background="#258779"/>
  </box>
  <divider/>
  <caption>轮缘速度（m/s）</caption>
  <row>
    <text size="sm" color="secondary">当前 FAST</text>
    <spacer/>
    **0.698**
  </row>
  <box height={15} radius="sm" background="#88888820">
    <box height={15} width="69.8%" radius="sm" background="#8493A7"/>
  </box>
  <row>
    <text size="sm" color="secondary">纪录轨迹</text>
    <spacer/>
    **0.826**
  </row>
  <box height={15} radius="sm" background="#88888820">
    <box height={15} width="82.6%" radius="sm" background="#258779"/>
  </box>
  <caption>角度差 +5.7°；速度差 +18.3%。来源为送审数据，尚未独立读取原始轨迹。</caption>
</card>

但目前仍存在两个统计限制：

1. 纪录只有单条轨迹，而我方 FAST 是经过筛选的 10 条轨迹。
2. 末 3 秒是相对于 finish 对齐，并非相对于 spawn 对齐。

因此，应称之为**同定义终点窗口的机制对照**，而不是已经完成的因果识别。

### 1.2 平衡公式存在数值不一致：必须更正

根据送审参数：

\[
v_{\rm eq}(\theta)=
\frac{0.475}{0.9}(3.43\sin\theta-0.12)
\]

重新计算得到：

| 物理量 | 送审值 | 公式重算 |
|---|---:|---:|
| v_eq(24.9°) | 0.698 | 0.699 |
| v_eq(30.6°) | 0.858 | 0.858 |
| v_eq(28.5°) | 0.800 | 0.800 |
| dv/dθ @25° | 0.0286 | 0.0286 |
| 纪录平衡残差 | — | −0.032 m/s |

各主要数字基本一致，当前策略确实非常接近理论平衡速度。

但纪录速度低于理论平衡速度约 3.7%，**不能仅凭这一残差断言纪录仍在缓慢加速**。还需要检查实际角加速度、动态接触力矩、摩擦模型以及窗口内 θ 的变化。

严格来说，上表并未发现足以推翻平衡模型的数值错误；需要更正的是对平衡残差的动力学解释。

### 1.3 物理收益的数量级验证

<card gap={2}>
  <title>轮缘角与理论平衡速度</title>
  <svg viewBox="0 0 340 240" width="100%">
    {#each [0.4,0.6,0.8,1.0,1.2] as v}
      <line x1="48" y1={194-(v-0.4)*200} x2="320" y2={194-(v-0.4)*200} stroke="currentColor" opacity=".12" strokeDasharray="3 3"/>
      <text x="39" y={198-(v-0.4)*200} fontSize="10" textAnchor="end" fill="currentColor">{v.toFixed(1)}</text>
    {/each}
    {#each [15,20,25,30,35,40] as a}
      <text x={48+(a-15)*10.88} y="211" fontSize="10" textAnchor="middle" fill="currentColor">{a}°</text>
    {/each}
    <path d="M48 34 V194 H320" fill="none" stroke="currentColor" opacity=".5"/>
    <path d={Array.from({length:101},(_,i)=>{const a=15+i*.25;const v=.475/.9*(3.43*Math.sin(a*Math.PI/180)-.12);return `${i===0?'M':'L'}${48+(a-15)*10.88} ${194-(v-.4)*200}`}).join(' ')} fill="none" stroke="#258779" strokeWidth="2.5"/>
    <line x1="48" y1="114" x2="320" y2="114" stroke="#D97706" strokeDasharray="5 4" strokeWidth="1.5"/>
    <text x="312" y="107" fontSize="10" textAnchor="end" fill="#D97706">reward 截断 0.8</text>
    <line x1="194.88" y1="194" x2="194.88" y2="114" stroke="#D97706" strokeDasharray="3 3"/>
    <circle cx="155.71" cy="134.4" r="5" fill="#64748B" stroke="white" strokeWidth="1.2"/>
    <text x="145" y="151" fontSize="11" textAnchor="end" fill="currentColor">当前 24.9°</text>
    <circle cx="217.73" cy="108.8" r="5" fill="#258779" stroke="white" strokeWidth="1.2"/>
    <text x="224" y="96" fontSize="11" fill="currentColor">纪录实测</text>
    <circle cx="217.73" cy="102.4" r="4" fill="none" stroke="#258779" strokeWidth="1.5"/>
    <text x="184" y="233" textAnchor="middle" fontSize="11" fill="currentColor">轮缘角 θ</text>
    <text x="48" y="17" fontSize="11" fill="currentColor">速度 (m/s)</text>
  </svg>
  <row justify="center" wrap="wrap">
    <row gap={1}><box size="10px" radius="full" background="#258779"/><caption>理论平衡曲线</caption></row>
    <row gap={1}><box size="10px" radius="full" background="#D97706"/><caption>奖励饱和线</caption></row>
  </row>
</card>

{@body const [theta,setTheta]=DIL.useState(30.6)}
{@body const velocity=.475/.9*(3.43*Math.sin(theta*Math.PI/180)-.12)}
{@body const gain=3*(1-.698/velocity)}
<card gap={3}>
  <title>平衡角收益敏感性计算</title>
  <row>
    <label>假定目标平衡角</label>
    <spacer/>
    <title size="lg" color="default">{theta.toFixed(1)}°</title>
  </row>
  <slider min={24.9} max={35} step={0.1} value={theta} onChange={setTheta} marks={[{"value":24.9,"label":"24.9°"},{"value":28.5,"label":"28.5°"},{"value":35,"label":"35°"}]}/>
  <grid columns={2}>
    <grid-item>
      <caption>理论平衡速度</caption>
      <title size="xl" tabularNums={true}>{velocity.toFixed(3)} m/s</title>
    </grid-item>
    <grid-item>
      <caption>相对当前速度增幅</caption>
      <title size="xl" tabularNums={true}>{((velocity/.698-1)*100).toFixed(1)}%</title>
    </grid-item>
    <grid-item>
      <caption>原末段路程节省时间</caption>
      <title size="xl" tabularNums={true}>{(gain*1000).toFixed(0)} ms</title>
    </grid-item>
    <grid-item>
      <caption>5.12 s 起点的理想估算</caption>
      <title size="xl" tabularNums={true}>{(5.12-gain).toFixed(3)} s</title>
    </grid-item>
  </grid>
  <caption>假设发射段完全不变，仅提高原末 3 秒对应路程的速度。不包含爬升成本、失稳风险和接触动力学变化。非实际成绩预测。</caption>
</card>

如果仅将原末段速度从 0.698 提高到纪录实测的 0.826 m/s：

\[
\Delta T=3\left(1-\frac{0.698}{0.826}\right)
=0.465\ {\rm s}
\]

即：

- 5.12 → **4.655 s**。
- 与单条纪录轨迹 4.62 s 仅差约 35 ms。
- 与挑战纪录 4.53 s 仍差约 125 ms。

这是目前支持平衡角假说最强的定量证据。

不过，5.12 s 是 census 最佳单种子成绩，而 0.698 是 FAST 子集统计量，两者并未建立逐轨迹对应关系，因此上述计算只能作为数量级估算。

**阶段判断：HIGH PLAUSIBILITY，CAUSAL STATUS OPEN。**

---

## 2. C–D：为什么现有策略停在 25°？

### 2.1 Reward 梯度存在，不代表策略梯度有效

这是本轮最重要的机制区别。

任务书已经证明：

\[
\frac{\partial r_{\rm angle}}{\partial\theta}>0
\]

但是 PPO 实际优化的是：

\[
\nabla_\phi J=
\mathbb E\left[
\nabla_\phi\log\pi_\phi(a|o)\hat A
\right]
\]

前者非零，并不能保证后者存在能够推动稳态角上升的有效更新方向。

在当前策略附近，很可能存在如下局部结构：

<box border radius="lg" padding={3} gap={2}>
  <svg viewBox="0 0 340 226" width="100%">
    <rect x="37" y="24" width="286" height="164" rx="5" fill="#888888" opacity=".04"/>
    <path d="M37 24 V188 H323" fill="none" stroke="currentColor" opacity=".5"/>
    <path d="M38 163 C62 150 72 66 111 64 C143 63 159 137 193 139 C225 142 243 28 279 30 C296 30 308 47 323 57" stroke="#64748B" strokeWidth="2.5" fill="none"/>
    <path d="M38 163 C62 150 72 66 111 64 C143 63 159 137 193 139 C225 142 243 28 279 30 C296 30 308 47 323 57 L323 188 H38 Z" fill="#8493A7" opacity=".09"/>
    <circle cx="111" cy="64" r="5" fill="#64748B"/>
    <circle cx="279" cy="30" r="5" fill="#258779"/>
    <text x="110" y="44" textAnchor="middle" fontSize="11" fill="currentColor">现有工作点</text>
    <text x="110" y="85" textAnchor="middle" fontSize="11" fill="currentColor">约 25°</text>
    <text x="278" y="17" textAnchor="middle" fontSize="11" fill="currentColor">潜在高收益工作点</text>
    <text x="280" y="49" textAnchor="middle" fontSize="11" fill="#258779">约 30°</text>
    <text x="193" y="157" textAnchor="middle" fontSize="11" fill="currentColor">过渡步态代价</text>
    <path d="M119 101 Q190 42 267 70" fill="none" stroke="#258779" strokeWidth="2" strokeDasharray="5 4"/>
    <path d="M258 62 L267 70 L255 75" fill="none" stroke="#258779" strokeWidth="2"/>
    <text x="191" y="55" fontSize="10" textAnchor="middle" fill="#258779">curriculum</text>
    <text x="180" y="211" textAnchor="middle" fontSize="11" fill="currentColor">策略空间（步态、姿态与相位）</text>
    <text x="16" y="108" transform="rotate(-90 16 108)" fontSize="11" textAnchor="middle" fill="currentColor">长期回报</text>
  </svg>
  <caption>待证伪的策略盆地假说示意图，不是实测 loss landscape。</caption>
</box>

从 25° 向 30° 转移可能要求多个动作协同改变，包括支撑相位、躯干姿态、关节力矩以及足轮接触位置。

独立改变其中任何一个动作，都可能造成短期负收益：

- 爬升阶段轮速暂时下降；
- 接触效率降低；
- 姿态稳定性下降；
- 跌倒风险增加；
- PPO 将这些过渡动作判定为负 advantage。

因此，即使更高角度的最终回报更高，现有局部策略也可能无法沿普通 PPO 更新路径到达该状态。

这比单纯的 reward 饱和解释更符合当前材料，但尚需实验确认。

### 2.2 Actor 观测问题：修正定性

我不接受现阶段直接将 actor 定义为完全对 θ 失明。

应该区分：

| 观测性质 | 当前判断 |
|---|---|
| 显式 θ 输入 | ABSENT |
| 显式 wheel_omega 输入 | ABSENT |
| 通过关节与躯干状态推断 θ | UNKNOWN |
| 通过动作及观测历史推断 θ | UNKNOWN |
| 不同 θ 下是否存在严重 observation aliasing | UNKNOWN |

重力方向、陀螺仪、关节偏差、关节速度以及动作历史，都可能间接包含轮缘角信息。

另外，任务书提到了冻结相机 CNN，但未说明其输出是否实际参与 Wheel actor 的决策路径。这需要核对，不能默认相机提供了有效信息，也不能默认它不存在。

**不增加 actor 输入的冻结约束继续维持。**

---

## 3. E–F：七个候选方案裁决

| 候选 | 裁决 | 核心理由 |
|---|---|---|
| A. 解饱和 | DEFER | 主要影响 28.5° 以上，不能直接解释为何停在 25° |
| B1. θ-floor 13° | REJECT | 当前快轨迹不存在该低角度故障 |
| B2. 27–30° hold | UNTESTED | 与 13° floor 不同，尚未被证伪 |
| C. 更换初始化 | RESERVE | 可能逃离盆地，但实验成本较高、机制混杂 |
| D. INIT_STD↑ | DEFER | 无方向探索可能优先破坏接触稳定性 |
| **E. θ-curriculum** | **PRIMARY** | 直接针对进入高角度工作点的过渡障碍 |
| F. PPO 旋钮 | DEFER | 改变优化动力学，但没有指定新的物理目标 |
| G. 步态与姿态 | DIAGNOSTIC | 可能是真正的执行机制，但尚不能指定正确姿态奖励 |

### 3.1 为什么所有既有重加权都停在约 5.30 s？

<text weight="medium" size="sm">历史最佳 TS 成绩（秒，越低越好）</text>
<box gap={2}>
  {#each [{n:"r20 · rim20",v:5.295},{n:"r36 · signed0",v:5.300},{n:"r35 · rim30 stock",v:5.3075},{n:"r35 · metric30",v:5.315},{n:"r31 · rim20",v:5.325},{n:"r35 · dense",v:5.3275},{n:"r35 · rim50",v:5.3575},{n:"r35 · rim30 ctrl",v:5.365},{n:"r36 · signed200",v:5.365}] as run}
    <row align="center" gap={2}>
      <box width="127px"><caption>{run.n}</caption></box>
      <box flex={1} background="#88888812" radius="sm" height={14}>
        <box background="#8493A7" radius="sm" height={14} width={`${(run.v-5.2)/.2*100}%`}/>
      </box>
      <box width="54px"><text size="sm" tabularNums={true} textAlign="end">{run.v.toFixed(4)}</text></box>
    </row>
  {/each}
  <caption>横条从 5.20 s 起算，用于放大候选差异。不同 run 的初始化与训练历史并不完全一致，不能视为严格配对消融。</caption>
</box>

全部九个结果集中在 70 ms 的范围内，小于冻结的 84 ms 实质性收益门槛，也与给定 TS 噪声数量级接近。

这意味着当前证据没有显示这些方案实现了明确的平台突破。

我认为有三个值得区分的原因：

**第一，奖励方向冗余。** rim_speed、v_eq(θ) 和累计 turns 在稳态工作点附近高度相关。不断增加这些项的权重，可能只会重复强化当前已经掌握的运动模式。

**第二，过渡代价没有改变。** 重加权奖励终态速度，不一定改变从原有步态进入新步态时的短期代价。

**第三，初始化与优化的路径依赖。** 最佳 checkpoint 总在早期，说明长期训练未能稳定产生更优工作点；但也可能存在 critic 偏差、训练分布过拟合或 PPO 更新不稳定，不能单凭此现象确认局部最优。

因此，正式归档措辞应该是：

> TESTED REWEIGHTING FAMILY: NO DEMONSTRATED BREAKTHROUGH.

不应写成 ALL REWARD SHAPING FALSIFIED。

### 3.2 为什么 B1 已死，但 B2 没死？

任务书把两个不同机制放在 B 中，这是分类错误。

- B1 是低角度故障抑制：不要跌破 13°。
- B2 是高角度工作点引导：进入并维持 27–30°。

当前 FAST 在 t≥5 s 的最小角是 24.6°，所以 B1 对这些轨迹基本没有作用。

但 B2 恰好针对真实存在的角度差距，它没有被上述证据否定。

本次选择 E，实际上是将 B2 的目标式塑形升级为**渐进式工作点迁移**，而不是直接设置一个固定高角度奖励区间。

### 3.3 为什么 A 只能排在后面？

A 有一个可以直接测试的预测：

如果当前 policy 主要在 24–26° 活动，那么仅抬高 angle reward 的截断上限，对该状态区间的即时奖励没有影响。

因此，A 是否有效取决于训练过程中是否经常访问 28.5° 以上状态，以及这些短暂访问是否产生有利的策略更新。

任务书给出的 34.8° 最大值说明，现有策略至少曾经访问较高角度。

**真正未知的是：它能不能维持高角，而不是它有没有任何能力到达高角。**

这也是 A 不能被完全否定，但不应作为主刀的原因。

---

## 4. 核心可证伪实验：E1 θ-curriculum

### 4.1 实验假说

**H1：现有 warm-start 策略存在可迁移的高角度稳定工作点，但普通速度奖励不能有效引导策略进入该工作点。**

如果 H1 成立，那么渐进式 θ 目标塑形应该：

1. 提高第一圈的稳定轮缘角；
2. 按平衡模型提高轮缘速度；
3. 在移除新增塑形后，仍能保持相当部分收益；
4. 最终通过冻结的 paired race-time 门禁。

其中第 3 项非常重要。否则只能证明新增奖励维持了某种行为，不能证明策略已经稳定迁移到新工作点。

### 4.2 奖励设计

保留所有原始奖励，增加一个单侧、渐进式、饱和的角度短缺惩罚：

\[
r_{\rm new}=r_{\rm base}
-\lambda\,g(t)\,
\min\left[
\left(\frac{[\theta^*-\theta]_+}{5^\circ}\right)^2,
1
\right]
\]

其中：

- θ* 为 curriculum 目标角。
- λ 为新增奖励强度。
- g(t) 为预注册的发射段平滑门控。
- 角度超过目标后，新增奖励梯度为零。

不建议使用：

\[
-\lambda(\theta-\theta^*)^2
\]

因为双侧惩罚会主动抑制高于目标角的探索，还可能错误惩罚纪录轨迹中本来有效的泵动过程。

同样不建议添加不受限制的线性 θ 奖励，以免诱导不利于转圈的高角度停滞行为。

### 4.3 P0：先标定 λ，不直接拍系数

任务书尚未明确 reward 各项究竟是每步值、积分值还是经过其他归一化后的量。因此，不应直接指定 λ=1 或 λ=10。

先使用已有轨迹离线计算候选项与原奖励的量级关系，建议初始标定为：

\[
\frac{
\mathbb E[|r_{\rm new}-r_{\rm base}|]
}{
\mathbb E[|r_{\rm rim}|+|r_{\rm angle}|]
}
=5\%
\]

在 30° 目标和预注册稳态窗口下计算一次，随后冻结 λ。

5% 是本评审提出的工程起始值，不是已验证最优参数。

如果离线检查发现由于截断导致大量状态处于零梯度区，则必须先修正塑形函数，再冻结，不可直接开训。

### 4.4 实验结构

<box border radius="lg" padding={3} gap={2}>
  <box border radius="md" padding={2} align="center">
    **共同 warm-start checkpoint**
    <caption>初始化、训练种子、预算和 PPO 配置完全相同</caption>
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary" size="lg"/></row>
  <grid columns={2} gap={3}>
    <grid-item>
      <box border radius="md" padding={3} gap={1}>
        **E0 · Control**
        <caption>原始 reward</caption>
        <divider/>
        <text size="sm">匹配训练步数</text>
        <text size="sm">匹配评估频次</text>
        <text size="sm">匹配 checkpoint 选择</text>
      </box>
    </grid-item>
    <grid-item>
      <box border={{size:1,color:"#258779"}} radius="md" padding={3} gap={1}>
        **E1 · Curriculum**
        <caption>仅新增目标角塑形</caption>
        <divider/>
        <text size="sm">26° → 27.5°</text>
        <text size="sm">27.5° → 29°</text>
        <text size="sm">29° → 30.5°</text>
      </box>
    </grid-item>
  </grid>
  <row justify="center"><icon name="arrow-down" color="secondary" size="lg"/></row>
  <box border radius="md" padding={2} align="center">
    **E2 · Reward washout**
    <caption>E1 的 λ 渐降至 0；E0 匹配续训步数</caption>
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary" size="lg"/></row>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **冻结 checkpoint · S=8–39**
    <caption>paired Δ + 95% CI + 机制指标</caption>
  </box>
</box>

| 阶段 | 目标角 | 建议累计预算比例 |
|---|---:|---:|
| E1-a | 26° | 20% |
| E1-b | 27.5° | 40% |
| E1-c | 29° | 60% |
| E1-d | 30.5° | 80% |
| E2 | λ 逐渐降为零，并留出零塑形续训段 | 100% |

考虑到此前最佳总出现在早期，建议第一轮采用 **E0 与 E1/E2 各 60 分钟等预算**，并以实际环境交互步数对齐，而非仅按墙钟时间对齐。

不批准第一次试验直接进行 14–26M 步长训。

每个阶段必须保留 checkpoint，但不能事后根据 S 或 TS 最佳成绩反复选择训练长度。阶段转换与 checkpoint 选择应事先固定，最终以冻结 checkpoint 检验。

---

## 5. 实验门禁

### G0 — 实现正确性

启动训练前必须全部通过。

| 检查项 | 要求 |
|---|---|
| θ 单位 | degree/radian 一致 |
| θ 定义 | 与 census、纪录分析完全相同 |
| λ=0 等价性 | 与原 reward 数值一致 |
| actor 输入 | 不变 |
| 环境物理参数 | 不变 |
| 角度塑形 | 单侧、有效、有界 |
| 初始化及训练预算 | E0/E1 匹配 |
| 评估计分 | 不受新增训练奖励影响 |

特别检查塑形是否在目标角以下产生正确方向的有效梯度，以及过低角度下是否因截断而提前饱和。

### G1 — 机制成立性

以下是本轮新提出的**预注册机制门槛**，不替代原冻结比赛门禁。

| 指标 | 最小机制门槛 | 完整目标 |
|---|---:|---:|
| 稳态角增量 | ≥3° | +5–6° |
| 稳态速度增量 | ≥0.070 m/s | +0.128 m/s |
| 目标角工作区 | 27–28° | 30–31° |
| 速度增量模型一致性 | 同方向且数量级一致 | 接近平衡预测 |
| washout 后角度增益保留率 | ≥70% | 接近100% |

角度增益保留率定义为：

\[
\rho_\theta=
\frac{\bar\theta_{\rm E2}-\bar\theta_{\rm E0}}
{\bar\theta_{\rm E1}-\bar\theta_{\rm E0}}
\]

仅在 E1 已获得明确正向角度增益时计算。

机制指标必须同时报告：

- 第一圈末 3 秒窗口；
- 预注册固定 spawn 时间窗口；
- 两组共同完成种子的配对结果；
- 全部种子的完成率及 DNF。

不能只在事后筛选的 FAST 子集里宣布机制成立。

### G2 — 冻结比赛门禁

严格保留你的既有标准：

\[
\Delta_i=T_{{\rm candidate},i}
-T_{{\rm control},i}
\]

对 seeds 8–39，全部 32 个配对种子，DNF 计为 15 s。

正向放行要求为：

\[
\overline{\Delta}\leq-0.084\ {\rm s}
\]

且：

\[
CI_{95\%,upper}<0
\]

注意原冻结条件中的绝对值用于识别有实质意义的变化，但**正向放行必须明确要求 Δ 为负**。显著变慢不能算通过。

另外，主分析使用全 32 配对种子，best-16-of-32 单独作为赛事指标报告，不将两个统计口径混用。

CI 计算方法沿用原冻结协议，不在本轮重新选择统计方法。

### G3 — 泛化与稳定性

G2 通过后，才允许使用 H、F、TS 进行按预定顺序的确认。

需要分别报告完成率、跌倒、角度分布、速度分布和竞赛成绩。

不建议通过逐个比较多个 checkpoint 在 TS 的表现，再选择最优者进行正式提交。

---

## 6. 机制诊断：G 不作为奖励，而作为观测

我认为 G 很可能是 E 的真正物理执行机制。

但当前还不能从纪录的高轮缘角直接推出应该奖励哪一个躯干俯仰角。

建议同步采集以下诊断量：

| 诊断量 | 目的 |
|---|---|
| θ(t)、wheel_omega(t) | 确认角度与轮速变化的时间顺序 |
| dθ/dt、dω/dt | 区分爬升、平衡与泵动 |
| COM 相对轮轴的位置 | 核验有效重力力矩 |
| 躯干 pitch、roll | 区分轮缘位置与身体外倾 |
| 足轮接触相位、占空比 | 判断是否形成新步态 |
| 接触切向力、轮铰实际力矩 | 验证理论平衡模型 |
| action RMS、action rate | 判断是否依靠高频抖动 |
| 各 reward 分量与 advantage | 识别过渡代价和梯度冲突 |

在这些量中，我最看重的是**有效重力力矩、足轮接触相位与 θ 的联合变化**。

如果轮缘角升高，但支撑相位发生变化并使有效传递力矩降低，那么简单的 v_eq(θ) 模型就可能失效。

因此，更准确的机制链应写成：

<box border radius="lg" padding={3} align="center" gap={2}>
  <box background="surface" border radius="md" padding={2} width="100%" align="center">
    渐进式目标角塑形
  </box>
  <icon name="arrow-down" color="secondary"/>
  <box border radius="md" padding={2} width="100%" align="center">
    步态 / 接触相位 / COM 工作点迁移
    <caption>待确认的物理执行机制</caption>
  </box>
  <icon name="arrow-down" color="secondary"/>
  <box border radius="md" padding={2} width="100%" align="center">
    稳态轮缘角：25° → 30°
  </box>
  <icon name="arrow-down" color="secondary"/>
  <box border radius="md" padding={2} width="100%" align="center">
    有效驱动力矩增加
  </box>
  <icon name="arrow-down" color="secondary"/>
  <box border radius="md" padding={2} width="100%" align="center">
    轮缘速度：0.698 → 0.826 m/s
  </box>
  <icon name="arrow-down" color="secondary"/>
  <box background="surface-secondary" radius="md" padding={2} width="100%" align="center">
    第一圈完成时间下降
  </box>
</box>

每个箭头都必须允许独立被证伪，不能只根据最终成绩改善反推整条机制链成立。

---

## 7. 如果 E 失败，如何定位真正的根因？

### 7.1 失败分流表

| 实验结果 | 解释 | 下一步 |
|---|---|---|
| θ 不升、速度不升 | E 未能迁移工作点 | 检查可观测性及初始化盆地 |
| θ 升、速度不升 | 平衡角不足以解释速度 | 检查接触力矩及姿态机制 G |
| θ 升、速度升、成绩不升 | 发射或稳定性代价抵消收益 | 分解第一圈路程时间 |
| E1 成功、E2 退化 | 高角行为依赖新增塑形 | 检查原始奖励的目标冲突 |
| E0 与 E1 同时改善 | 普通续训或训练随机性作用 | 不归因于 curriculum |
| E2 保持角度与速度且 G2 PASS | 高角迁移假说获支持 | 进入泛化确认 |

### 7.2 额外诊断一：Actor 可观测性 probe

不改变 actor，不把 probe 输出送入 policy。

使用现有 rollout 的观测训练一个独立轻量离线回归器：

\[
\hat\theta_t=f(o_t)
\]

以及：

\[
\hat\theta_t=f(o_{t-k:t})
\]

建议比较：

| Probe | 输入 |
|---|---|
| P1 | 当前单帧 actor obs |
| P2 | 最近 5 帧 obs |
| P3 | 最近 20 帧 obs |
| P4 | 简单时间/阶段基线 |

必须按 seed 和 policy checkpoint 分组留出，而不是随机拆分相邻帧。尤其需要控制 θ 与 episode 时间的相关性，防止 probe 仅通过时间推断典型爬升轨迹。

初步解释：

- 留出集 MAE ≤1.5°：说明已有观测包含足够的角度预测信息，优先继续 policy 机制研究。
- MAE ≥3°，且残差在目标工作区有明显重叠：观测混叠成为值得重视的候选根因。
- 仅历史窗口有效：可能是现有 actor 无法充分利用历史，而非传感器信息本身缺失。

这些阈值属于诊断性建议，不是冻结门禁。

Probe 成功也不证明现有 actor 已学会利用该信息；probe 失败同样不能严格证明系统不可观测。

### 7.3 额外诊断二：发射段与稳态段分解

4.53 s 挑战纪录与 5.12 s census 最佳之间有 590 ms 差距。

即便高角度机制能够回收约 465 ms，也还不能完整解释差距。

建议按净转角，而不是按固定秒数，将第一圈拆为：

| 路程区间 | 主要诊断目的 |
|---|---|
| 0–90° | 起步与初始爬升 |
| 90–180° | 工作点建立 |
| 180–270° | 稳态动力学 |
| 270–360° | 持续速度与终点稳定性 |

使用各区间首次到达边界的时间差，并保留中途反向转动及 DNF 信息。

如果 E 的全部收益只出现在后半圈，下一轮才研究 launch；如果前半圈因为爬升成本损失超过后半圈速度收益，则说明当前 curriculum 没有真正解决比赛目标。

---

## 8. 预期收益与停止条件

| 情景 | 角度增益 | 理论速度增益 | 原末段理想节省 |
|---|---:|---:|---:|
| 最低有价值信号 | +3° | 0.085 m/s | 约 325 ms |
| 中等突破 | +4° | 0.112 m/s | 约 417 ms |
| 完整目标 | +5.7° | 0.159 m/s | 约 560 ms |
| 纪录实际速度 | +5.7° | 0.128 m/s | 约 465 ms |

以上是固定原末段路程、忽略新增爬升成本的理想模型，不是训练结果承诺。

**建议停止纪律：**

- G0 FAIL：禁止训练。
- 预定中间评估没有机制信号且稳定性明显恶化：按预注册规则停止，而不是继续堆训练时间。
- G1 FAIL、G2 FAIL：终止本轮 E，转入根因诊断。
- G1 PASS、G2 FAIL：说明有物理信号但没有比赛收益，不放行。
- G1 FAIL、G2 PASS：成绩改善可以成立，但撤销高角度机制归因。
- G1 PASS、G2 PASS：进入泛化确认。
- E2 washout FAIL：不宣称原始 reward 下的局部最优已被突破。

---

## 9. 阶段一裁决归档

| 裁决对象 | 状态 |
|---|---|
| 同窗口证据修正 | ACCEPTED |
| 13° floor 方案撤销 | ACCEPTED |
| 27–30° hold 已证伪 | REJECTED |
| 平衡角与速度关联 | STRONGLY SUPPORTED |
| 平衡角为唯一因果根因 | OPEN |
| warm-start 局部盆地假说 | PLAUSIBLE |
| Actor 完全不可观测假说 | UNVERIFIED |
| 主刀 E：θ-curriculum | APPROVE_WITH_CONDITIONS |
| G：步态及姿态诊断 | APPROVED |
| 新增姿态奖励 | DEFERRED |
| 修改 actor 输入 | BLOCKED |
| 无条件长训 | NOT APPROVED |
| 正式榜单提交 | NOT APPROVED |
| 最终五维评分 | NOT ISSUED |

本轮仅依据送审文字、公式及汇总数据进行评审。当前消息未附实际图像、原始 NPY、XML 或训练源码，因此没有独立验证世界一致性、轨迹列布局、reward 实现以及 checkpoint 可复现性。新增机制阈值、60 分钟预算、5% 塑形标定和 curriculum 阶段划分均为本评审提出的待预注册工程决策，并非既有冻结规格。

**最终阶段一判断：不再继续以速度奖励权重为主线搜索。下一轮只验证一件事——能否通过有方向、渐进、可撤除的目标角塑形，将现有策略从约 25° 的动力学工作点迁移至约 30°，并在原始奖励恢复后保持可测量的比赛收益。**

---

# 会话② 平衡角机制评审-A cid=6b16de48-f7d0-83e9-8fc1-bef9603dc3c0（msgs[1].ct=1796660826.43 ≈ 2026-12-07T16:27:06Z）

# Wheel 平衡角机制战役｜阶段一独立评审

<box border radius="lg" padding={4} gap={2}>
  <row align="center">
    <title size="lg">总体裁决</title>
    <spacer/>
    <badge color="warning">APPROVE WITH CONDITIONS</badge>
  </row>
  **主攻 E：θ-curriculum（轮缘角目标课程训练）。**

  辅助 A：解除 angle reward 在目标角附近的饱和，但不单独开展 A 战役。

  G 作为机制诊断方向，不立即增加姿态奖励。

  本阶段批准机制验证与实验设计，不批准无条件长训、不修改 actor 输入、不批准提交。
</box>

本轮同窗口重算显著改善了证据质量。尤其是出生角度与稳态最小角度的区分，已经排除了此前一个错误的优化方向。

但我不完全接受任务书中的两个强结论：

- 「差距完全由平衡角解释」——目前是得到较强物理支持的机制假说，尚不是已完成的因果证明。
- 「所有 reward 重加权失败，因此绑定约束必然是 policy 局部最优」——现有证据支持这一方向，但还没有区分探索不足、奖励边际收益冲突、步态可达性与部分可观测性。

这两个区别直接决定下一轮应该怎样设计实验，避免再次消耗训练预算而没有获得新的机制知识。

## 一、A–B：证据与物理机制审查

### 1. 第一圈末段的比较成立，但仍存在选择偏差

<grid columns={2} gap={3}>
  <grid-item>
    <card gap={1}>
      <caption>我们的 FAST 子集</caption>
      <title size="2xl" tabularNums={true}>24.9°</title>
      <text color="secondary" size="sm">0.698 m/s · 稳态代理窗口</text>
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>纪录单条轨迹</caption>
      <title size="2xl" tabularNums={true}>30.6°</title>
      <text color="secondary" size="sm">0.826 m/s · 第一圈末 3 s</text>
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>轮缘角差距</caption>
      <title size="xl">+5.7°</title>
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>实测轮缘速度差距</caption>
      <title size="xl">+18.3%</title>
    </card>
  </grid-item>
</grid>

第一圈末 3 s 是目前提供的材料中最合理的比较窗口。但它仍是按终点对齐，而不是按相同物理时刻或相同净转角对齐；同时是我方 FAST 子集与纪录单条轨迹的比较。

因此：

| 判断 | 裁决 |
|---|---|
| 我方稳态不存在跌至 0.9° 的现象 | PASS |
| 纪录第一圈末段轮缘角更高 | PASS |
| 更高轮缘角伴随更高轮缘速度 | PASS |
| 末 3 s 完全消除窗口混杂 | PARTIAL |
| 纪录策略在所有种子均具有该机制 | UNVERIFIED |
| 平衡角是全部竞速差距的唯一原因 | NOT PROVEN |

### 2. 重力—摩擦模型存在较强解释力

根据给定参数：

\[
v_{\rm eq}(\theta)=
\frac{0.475(3.43\sin\theta-0.12)}{0.9}
\]

{@body const [theta,setTheta]=DIL.useState(30.6)}
{@body const veq=t=>0.475*(3.43*Math.sin(t*Math.PI/180)-0.12)/0.9}
<card gap={3}>
  <title>轮缘角—平衡速度物理模型</title>
  <caption>使用任务书给定参数计算，非新增仿真结果</caption>
  <svg viewBox="0 0 340 238" width="100%">
    {#each [0.4,0.6,0.8,1.0,1.2] as v}
      <line x1="42" x2="322" y1={194-(v-0.4)/0.8*160} y2={194-(v-0.4)/0.8*160} stroke="currentColor" opacity=".12"/>
      <text x="34" y={198-(v-0.4)/0.8*160} textAnchor="end" fontSize="10" fill="currentColor" opacity=".7">{v.toFixed(1)}</text>
    {/each}
    <rect x="210" y="34" width="28" height="160" fill="#16a34a" opacity=".08"/>
    {#each [15,20,25,30,35,40] as t}
      <text x={42+(t-15)/25*280} y="211" textAnchor="middle" fontSize="10" fill="currentColor">{t}°</text>
    {/each}
    <line x1="42" y1="194" x2="322" y2="194" stroke="currentColor" opacity=".5"/>
    <path d={"M"+Array.from({length:101},(_,i)=>{const t=15+i*.25;return `${42+(t-15)/25*280},${194-(veq(t)-.4)/.8*160}`}).join(" L")} fill="none" stroke="#0d9488" strokeWidth="2.5"/>
    <line x1="42" y1="114" x2="322" y2="114" stroke="#d97706" strokeDasharray="5 4"/>
    <text x="316" y="106" textAnchor="end" fontSize="10" fill="#d97706">reward 截断 0.8</text>
    <circle cx={42+(24.9-15)/25*280} cy={194-(.698-.4)/.8*160} r="5" fill="#64748b"/>
    <text x="142" y="150" textAnchor="middle" fontSize="10" fill="currentColor">我方实测</text>
    <circle cx={42+(30.6-15)/25*280} cy={194-(.826-.4)/.8*160} r="5" fill="#16a34a"/>
    <text x="243" y="131" fontSize="10" fill="#16a34a">纪录实测</text>
    <line x1={42+(theta-15)/25*280} x2={42+(theta-15)/25*280} y1="34" y2="194" stroke="currentColor" opacity=".4" strokeDasharray="3 3"/>
    <circle cx={42+(theta-15)/25*280} cy={194-(veq(theta)-.4)/.8*160} r="5" fill="#0d9488" stroke="white" strokeWidth="1.5"/>
    <text x="42" y="20" fontSize="11" fill="currentColor">平衡轮缘速度 (m/s)</text>
    <text x="182" y="233" textAnchor="middle" fontSize="11" fill="currentColor">轮缘角 θ</text>
  </svg>
  <row>
    <label>目标轮缘角</label>
    <spacer/>
    <title size="md" tabularNums={true}>{theta.toFixed(1)}°</title>
  </row>
  <slider min={20} max={35} step={0.1} value={theta} onChange={setTheta} marks={[{value:20,label:"20°"},{value:25,label:"25°"},{value:30,label:"30°"},{value:35,label:"35°"}]}/>
  <grid columns={2}>
    <grid-item>
      <caption>理论平衡速度</caption>
      <title size="xl" tabularNums={true}>{veq(theta).toFixed(3)} m/s</title>
    </grid-item>
    <grid-item>
      <caption>相对当前实测速度</caption>
      <title size="xl" color="success" tabularNums={true}>{veq(theta)>=.698?"+":""}{((veq(theta)/.698-1)*100).toFixed(1)}%</title>
    </grid-item>
  </grid>
</card>

| θ | 理论平衡速度 |
|---:|---:|
| 24.9° | 0.699 m/s |
| 27.0° | 0.758 m/s |
| 28.5° | 0.800 m/s |
| 30.0° | 0.842 m/s |
| 30.6° | 0.858 m/s |
| 32.0° | 0.896 m/s |

理论值与实测非常接近，足以支持将轮缘角作为下一轮的主要机制变量。

但纪录实测速度低于理论平衡速度约 0.032 m/s，并不能仅凭这一差值判定纪录仍在加速。需要实际的 wheel angular acceleration、接触力矩以及模型残差才能判断。

另外，`wheel.xml` 一致仅证明 XML 层面的一致性；若要排除整个物理环境差异，还需确认 mesh 实体、运行时参数覆盖、初始状态和控制器实现一致。

## 二、C–D：真正的绑定约束是什么？

### 2.1 我对当前局部最优的判断

当前最值得验证的根因不是 reward 权重不够，而是：

**现有步态已经形成一个稳定、自洽、但速度受限的动力学吸引子。**

<box border radius="lg" padding={3}>
  <svg viewBox="0 0 340 280" width="100%">
    <defs>
      <marker id="ar" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="currentColor"/></marker>
    </defs>
    <text x="16" y="19" fontSize="11" fill="currentColor" opacity=".7">机制假说示意（非实测 reward landscape）</text>
    <path d="M15 80 C42 82 53 204 93 204 C130 204 137 92 174 92 C211 92 218 240 270 240 C307 240 315 112 330 98" fill="none" stroke="currentColor" strokeWidth="2"/>
    <path d="M15 80 C42 82 53 204 93 204 C130 204 137 92 174 92 C211 92 218 240 270 240 C307 240 315 112 330 98 L330 257 L15 257 Z" fill="currentColor" opacity=".035"/>
    <circle cx="93" cy="196" r="8" fill="#d97706"/>
    <circle cx="270" cy="232" r="8" fill="#16a34a"/>
    <path d="M103 187 Q144 45 181 78 Q217 117 257 218" fill="none" stroke="#0d9488" strokeWidth="2" strokeDasharray="5 4" markerEnd="url(#ar)"/>
    <rect x="108" y="38" width="124" height="27" rx="5" fill="#0d9488" opacity=".12"/>
    <text x="170" y="55" textAnchor="middle" fontSize="11" fill="#0d9488">E：逐步移动目标</text>
    <text x="91" y="224" textAnchor="middle" fontSize="12" fontWeight="bold" fill="#d97706">25° 盆地</text>
    <text x="91" y="240" textAnchor="middle" fontSize="10" fill="currentColor">现有稳定步态</text>
    <text x="174" y="80" textAnchor="middle" fontSize="10" fill="currentColor">步态转换障碍</text>
    <text x="270" y="258" textAnchor="middle" fontSize="12" fontWeight="bold" fill="#16a34a">30° 候选盆地</text>
    <text x="170" y="277" textAnchor="middle" fontSize="10" fill="currentColor" opacity=".65">策略／步态空间（非单一 θ 参数轴）</text>
  </svg>
</box>

当前 policy 可能已经学会了一套相互耦合的控制规律：

- 上坡步态产生轮缘爬升；
- 重力矩带动轮子旋转；
- 轮面速度与鸭子的相对行走速度达到动态平衡；
- 姿态稳定、动作平滑与持续前进共同维持约 25° 的状态。

单纯增加速度奖励，未必能改变这套步态的相对运动关系。

更大的奖励可能只是让 policy 在现有步态附近调整动作幅度，而不是学会新的步频、支撑相位或相对轮面速度。

这可以解释为什么过去多轮训练存在平台，但目前仍属于 **DERIVED HYPOTHESIS**，需要干预实验验证。

### 2.2 Reward 的状态梯度不等于 policy 梯度

任务书指出，在 24.9°：

\[
\frac{\partial r_{\rm angle}}{\partial\theta}
\approx 0.228/\text{degree}
\]

这个局部导数基本正确。

但真正决定 PPO 能否改变轮缘角的，并不是这个导数，而是 policy 改变动作以后，能否获得更高的累计期望回报。

\[
\nabla_\phi J
=\mathbb E[
\nabla_\phi\log\pi_\phi(a|o)\hat A
]
\]

即使 angle reward 存在正梯度，也可能出现：

- 向更高角度爬升的动作暂时降低轮速；
- 改变步态期间增加摔倒概率；
- 姿态转换的短期损失超过未来收益；
- 当前探索分布很少采样到有效的爬升动作序列。

这意味着当前约束可能是**跨时间的信用分配与策略可达性问题**，而不仅仅是 reward 饱和问题。

### 2.3 Obs 存在一个需要立即修正的计数问题

任务书给出的 observation 分量：

\[
3+3+14+14+14+6+4+6=\boxed{64}
\]

不是 61。

这是一个明确的材料内部不一致。

可能存在某个分量未实际拼接、存在重叠计数，或者文档与实际代码版本不同。

我要求 P0 核验真实 actor tensor 的 shape、字段顺序及实际输入路径。此项不意味着批准增加输入。

同时，以下两个说法必须区分：

| 说法 | 裁决 |
|---|---|
| actor 没有直接读取 rim_angle | 按送审材料暂接受 |
| actor 无法间接推断 rim_angle | 未证实 |
| actor 完全无法学习 30° 状态 | 未证实 |
| 本轮维持 actor 输入冻结 | APPROVED |

IMU、关节速度、前一动作、重力方向及可能存在的视觉特征，均有可能提供间接的状态信息。

**部分可观测不等于完全失明。**

在确认 encoder 是否实际进入 actor 之前，也不能仅凭 observation 字段表确定 actor 的信息边界。

---

## 三、E–F：候选方案逐项裁决

| 候选 | 裁决 | 理由 |
|---|---|---|
| A 解饱和 | 条件接受 | 消除目标区域的边际收益截断，但未提供新的爬升路径 |
| B1 低角度 floor | REJECT | 针对不存在的我方稳态跌落 |
| B2 高角度 hold | 并入 E | 尚未被证伪，但固定目标容易形成新的奖励障碍 |
| C 换 warm init | DEFER | 可能逃离现有盆地，但难以隔离机制 |
| D INIT_STD↑ | DEFER | 非定向探索，可能优先破坏已学稳定性 |
| **E θ-curriculum** | **主方案** | 定向改变策略的状态可达范围 |
| F PPO 旋钮 | DEFER | 未证明 KL、LR 或 entropy 是当前绑定约束 |
| G 步态／姿态 | 诊断优先 | 极有价值，但不应在因果关系未确认前直接增加奖励 |

### 3.1 为什么历史 reward 重加权停在约 5.30？

<Chart content={{"chartType":"bar","xKey":"run","series":[{"dataKey":"ts","label":"Best TS","valueSuffix":" s"}],"yAxisMin":5.25,"yAxisMax":5.4,"data":[{"run":"r20","ts":5.295},{"run":"r31","ts":5.325},{"run":"w30","ts":5.3075},{"run":"w30ctrl","ts":5.365},{"run":"w50","ts":5.3575},{"run":"wn1","ts":5.315},{"run":"dense","ts":5.3275},{"run":"c2","ts":5.3},{"run":"n2","ts":5.365}]}}/>

<caption>历史实验描述性比较。纵轴截断以展示平台内部差异；不能替代同种子配对统计。</caption>

这些实验的最优与最差 TS 仅相差 0.070 s，和你给出的 TS 噪声量级接近。

它们支持：

> 已测试的静态 reward 重加权未提供可靠的竞速突破证据。

但不支持：

> 所有可能的 reward 改造均已被统计学证伪。

其中 w_rim 增大尤其可能遇到这样的反馈机制：policy 优先利用已有稳定步态产生速度，而不是承担改变轮缘角所需的短期风险。

所以本轮应改变**学习目标的时序结构**，而不是继续改变已有奖励项的静态系数。

### 3.2 为什么 B 已经失败？

需要拆分 B。

**B1：防止 θ 跌破 13°。** 可以关闭这个假说。因为我方 FAST 稳态最小值为 24.6°，13° floor 没有针对当前已观测到的稳态瓶颈。

不过这不等于训练过该奖励并证明无效，而是它的设计前提已被观测证据否定。

**B2：奖励 θ 位于 27–30°。** 尚未被证伪，它与 B1 不是同一个机制。可以把 B2 改造成连续、逐步移动的目标，成为 E 的实现基础。

### 3.3 为什么 A 单独做偏弱？

<svg viewBox="0 0 340 180" width="100%">
  {#each [4,6,8] as v}
    <line x1="38" x2="319" y1={144-(v-4)*26} y2={144-(v-4)*26} stroke="currentColor" opacity=".12"/>
    <text x="29" y={148-(v-4)*26} textAnchor="end" fontSize="10" fill="currentColor">{v}</text>
  {/each}
  <rect x="202" y="25" width="117" height="119" fill="#d97706" opacity=".06"/>
  <path d={"M"+Array.from({length:81},(_,i)=>{const t=20+i*.2;const v=.475*(3.43*Math.sin(t*Math.PI/180)-.12)/.9*8;return `${38+(t-20)/16*281},${144-(v-4)*26}`}).join(" L")} stroke="#0d9488" strokeWidth="2.5" fill="none" strokeDasharray="5 4"/>
  <path d={"M"+Array.from({length:81},(_,i)=>{const t=20+i*.2;const v=Math.min(.8,.475*(3.43*Math.sin(t*Math.PI/180)-.12)/.9)*8;return `${38+(t-20)/16*281},${144-(v-4)*26}`}).join(" L")} stroke="currentColor" strokeWidth="2.5" fill="none"/>
  <line x1="124" x2="124" y1="25" y2="144" stroke="#64748b" strokeDasharray="3 3"/>
  <line x1="187.3" x2="187.3" y1="25" y2="144" stroke="#d97706" strokeDasharray="3 3"/>
  <text x="124" y="16" fontSize="10" textAnchor="middle" fill="currentColor">当前 24.9°</text>
  <text x="191" y="91" fontSize="10" fill="#d97706">饱和</text>
  <text x="258" y="36" fontSize="11" fill="#0d9488">A：解饱和</text>
  <text x="258" y="73" fontSize="11" fill="currentColor">现有 reward</text>
  <line x1="38" x2="319" y1="144" y2="144" stroke="currentColor" opacity=".5"/>
  {#each [20,24,28,32,36] as t}
    <text x={38+(t-20)/16*281} y="162" textAnchor="middle" fontSize="10" fill="currentColor">{t}°</text>
  {/each}
</svg>

A 只改变超过饱和点的状态收益。如果现有 policy 的稳态分布几乎全部集中在 25°，修改 A 对大部分已访问状态没有直接影响。

当然，现有整段轨迹曾达到 34.8°，因此 A 也不是必然无效：它可能通过发射段的高角度访问产生不同的回报与信用分配。

但这不足以使 A 成为首选。

---

## 四、主方案 E：逐步抬升轮缘角目标

### 4.1 设计原则

我不建议一上来给出固定的 30° 高额奖励，也不建议使用狭窄的高斯奖励峰。

建议使用一个**单侧角度缺口课程**。

令目标角为 \(\theta^*\)，定义：

\[
d_\theta=\max(0,\theta^*-\theta)
\]

临时课程项：

\[
r_{\rm curr}
=-\lambda\,g(t)\min(d_\theta,d_{\max})
\]

其中：

- θ 以度为单位；
- \(g(t)\) 为平滑发射段掩码；
- \(\lambda\) 为新增角度缺口的边际惩罚；
- \(d_{\max}\) 限制出生阶段或严重偏离时的惩罚规模；
- 达到目标角后不再增加该项收益。

它与直接放大 w_ang 的本质区别是：只对未达到当前课程目标的状态施加额外压力，而不是持续提高高角度状态的收益。

这可以降低向过高角度追逐的风险。

### 4.2 课程推进路径

<card gap={3}>
  <title>建议的角度课程</title>
  <svg viewBox="0 0 340 166" width="100%">
    {#each [25,26,27,28,29,30,31] as t}
      <line x1="32" x2="324" y1={130-(t-25)*17} y2={130-(t-25)*17} stroke="currentColor" opacity=".1"/>
      <text x="24" y={134-(t-25)*17} textAnchor="end" fill="currentColor" fontSize="10">{t}°</text>
    {/each}
    <path d="M32 130 H76 V113 H125 V96 H174 V79 H223 V62 H272 V45 H324" stroke="#0d9488" strokeWidth="3" fill="none" strokeLinejoin="round"/>
    {#each [0,1,2,3,4,5] as i}
      <circle cx={54+i*49} cy={130-i*17} r="4" fill="#0d9488"/>
      <text x={54+i*49} y="151" textAnchor="middle" fontSize="10" fill="currentColor">P{i}</text>
    {/each}
    <text x="324" y="19" textAnchor="end" fill="currentColor" opacity=".65" fontSize="10">达标推进，未达标不升阶</text>
  </svg>
  <divider/>
  {#each [{p:"P0",t:"25°",d:"测量与原始策略复现"},{p:"P1",t:"26°",d:"验证最小可达状态迁移"},{p:"P2",t:"27°",d:"观察步态与速度共同变化"},{p:"P3",t:"28°",d:"逼近原 reward 饱和区"},{p:"P4",t:"29°",d:"验证越过原饱和点"},{p:"P5",t:"30°",d:"稳定性与竞速收益确认"}] as item}
    <row align="center">
      <text weight="medium" color="secondary">{item.p}</text>
      <title size="md" width="47px">{item.t}</title>
      <box flex={1}><text size="sm">{item.d}</text></box>
    </row>
  {/each}
</card>

关键是**按达标推进，而不是按训练步数自动提高目标**。

如果连 26° 都不能稳定到达，继续把目标抬到 30° 没有科学意义。

### 4.3 建议初始参数

以下是本轮提出的 PROVISIONAL 参数，不是已实测的最优参数。

| 参数 | 建议 |
|---|---|
| θ 初始目标 | 26° |
| θ 课程步长 | 1° |
| θ 最终目标 | 30° |
| 额外边际惩罚 λ | 初始 0.10 reward/degree |
| 缺口截断 | 6° |
| 发射掩码 | 0.5–1.5 s 平滑开启 |
| 原 angle reward | 保持不变 |
| actor / critic 结构 | 不变 |
| PPO 超参数 | 不变 |
| 物理环境 | 不变 |
| 初始 checkpoint | 唯一冻结，所有对照一致 |

选择 λ=0.10 的理由是，它约为当前 angle 项局部边际收益的 44%，属于中等强度的定向干预，而不是再次开展极端 reward 加权实验。

我建议本轮**不同时修改 A**。课程项本身已经能在原 angle reward 饱和之后提供缺口梯度，因此没有必要在第一轮引入额外变量。

只有验证 E 能到达高角度、却无法在撤销课程后保持时，再考虑 A。

---

## 五、G：可证伪实验设计

### G0：训练前零成本或低成本核查

先确认新实验确实在研究正确的物理量。

| ID | 核查内容 | 通过条件 |
|---|---|---|
| G0-01 | actor obs 实际维数 | 解决 61/64 不一致 |
| G0-02 | θ 定义 | 纪录与 census 完全相同 |
| G0-03 | wheel 方向及净圈数 | θ、ω、turns 符号一致 |
| G0-04 | 原 reward 实现 | clip 位置、权重、时间尺度一致 |
| G0-05 | 终止与累计规则 | finish、DNF 与 15 s 计分一致 |
| G0-06 | 世界一致性 | 实际生效的模型与运行时参数核对 |
| G0-07 | 物理残差 | 复算 v_eq 与 wheel acceleration 的关系 |

其中 G0-07 不需要训练，仅需要现有轨迹及必要的补充诊断数据。

我建议将下式作为物理诊断量：

\[
e_v(t)=v_{\rm rim}(t)-v_{\rm eq}(\theta(t))
\]

并按第一圈净转角和实际时刻分别对齐。

如果在相同物理阶段下，θ 与速度的关系明显偏离该模型，就必须重新打开 B 部分的机制解释。

### G1：最小三臂实验

为了区分课程本身与静态奖励压力的作用，我不建议仅跑 baseline 与 curriculum 两组。

<box border radius="lg" padding={3} gap={2}>
  <box align="center" background="surface-secondary" radius="md" padding={2}>
    **同一个冻结 checkpoint**
    <caption>同初始化 · 同训练预算 · 同 PPO 配置</caption>
  </box>
  <svg viewBox="0 0 320 30" height="30px" width="100%">
    <path d="M160 0 V12 H53 V30 M160 12 V30 M160 12 H267 V30" stroke="currentColor" strokeWidth="1.4" opacity=".5" fill="none"/>
  </svg>
  <grid columns={3} gap={2}>
    <grid-item>
      <box border radius="md" padding={2} gap={1}>
        **C0**
        <caption>原始 reward</caption>
        <text size="sm">继续训练对照</text>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={2} gap={1}>
        **C1**
        <caption>固定目标 30°</caption>
        <text size="sm">静态干预对照</text>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={2} gap={1}>
        <text color="success" weight="medium">E1</text>
        <caption>26°→30°</caption>
        <text size="sm">动态课程主臂</text>
      </box>
    </grid-item>
  </grid>
  <svg viewBox="0 0 320 30" height="30px" width="100%">
    <path d="M53 0 V15 H267 V0 M160 0 V30" stroke="currentColor" strokeWidth="1.4" opacity=".5" fill="none"/>
  </svg>
  <box align="center" border radius="md" padding={2}>
    **统一原始世界评估**
    <caption>S → H → F，禁止依据 TS 反复调参</caption>
  </box>
</box>

| 实验臂 | 干预 |
|---|---|
| C0 | 原始 reward，续训 |
| C1 | 固定 θ*=30°，相同 λ、掩码和缺口截断 |
| E1 | θ*=26° 起步，逐级提高至 30° |

这三个实验臂具有明确的区分能力：

- E1 优于 C0：定向角度干预有效。
- E1 优于 C1：课程推进机制存在增益。
- E1 与 C1 相同且均优于 C0：有效的是新增角度缺口 shaping，而非课程推进本身。
- 三者均无改善：当前角度课程实现未解决绑定约束。

需要注意，固定目标组和课程组的累计奖励压力并不完全等价，因此三臂实验可以判断实际方案效用，但不能严格分离累计 shaping 剂量与课程顺序的影响。

不建议为此立即扩展成大规模消融矩阵。

### G2：过程测量与升阶门禁

不要只看 best TS。下一轮至少需要同时记录下列变量。

| 变量 | 用途 |
|---|---|
| θ_mean、θ_median | 是否改变稳态中心 |
| θ_p10、θ_p90 | 是否只是扩大泵动幅度 |
| rim_speed_mean | 是否获得实际轮速收益 |
| wheel_omega_dot | 判定实际加速阶段 |
| θ 首次到达目标时间 | 分离发射爬升与维持困难 |
| θ 高位驻留比例 | 区分瞬时超调与稳定占据 |
| finish_t、DNF | 最终竞速与可靠性 |
| 步频、关节周期、姿态 | 检测步态盆地是否改变 |
| reward 分项与优势估计 | 诊断奖励竞争 |

建议采用以下机制升阶门禁，作为预注册草案：

| Gate | 条件 |
|---|---|
| M1 | 固定机制窗口内 θ 中位数 ≥ 当前目标 − 0.5° |
| M2 | 窗口内至少 70% 时间 θ ≥ 当前目标 − 1° |
| M3 | 配对平均 rim_speed 不退化 |
| M4 | S 上完成数不低于基线 |
| M5 | 连续两个预定评估 checkpoint 满足 M1–M4 |

这里要求的不是每条轨迹始终紧锁在目标角，而是能够稳定占据更高角度区域。

纪录第一圈稳态本身存在 1.9° 的波动，因此不应把 θ 方差极小作为优化目标。

### G3：正式冻结竞速判据

严格保留任务书中的既定判据。

令：

\[
\Delta_i=T_i^{\rm candidate}-T_i^{\rm baseline}
\]

\[
\overline{\Delta}
=\frac{1}{32}\sum_{i=8}^{39}\Delta_i
\]

正式的改善门禁：

\[
\boxed{
\overline{\Delta}\leq -0.084\ {\rm s}
\quad\land\quad
CI_{95\%,upper}<0
}
\]

注意，原规则中的绝对值条件只判定变化是否具有足够量级。对于竞速改进，必须明确要求负方向。

| 规则 | 状态 |
|---|---|
| S=8–39 | FROZEN |
| 全 32 种子配对 | FROZEN |
| DNF=15 s | FROZEN |
| 95% CI 不含 0 | FROZEN |
| 平均改善至少 84 ms | FROZEN |
| CI 计算方法 | 沿用 r35，不临时更换 |
| checkpoint 选择规则 | 实验前冻结 |

S 如果被反复用于升阶及 checkpoint 筛选，则不能再被解释为独立的泛化验证集。

因此 H 和 F 必须继续承担独立确认职责，TS 不得参与 reward 参数搜索。最终仍需保留官方隐藏种子验证的独立地位。

---

## 六、预期机制与竞速收益

### 6.1 可以预注册的物理预测

根据当前模型，角度提升带来的速度收益量级如下。

<Chart content={{"chartType":"line","xKey":"theta","series":[{"dataKey":"v","label":"理论平衡速度","valueSuffix":" m/s"}],"data":[{"theta":"25°","v":0.702},{"theta":"26°","v":0.73},{"theta":"27°","v":0.758},{"theta":"28°","v":0.787},{"theta":"29°","v":0.814},{"theta":"30°","v":0.842},{"theta":"31°","v":0.869}]}}/>

在接近 25° 的区域：

\[
\Delta v_{\rm eq}\approx0.0286\Delta\theta
\]

因此，如果角度确实是主要绑定约束，则每提高 1°，应该能看到约 0.029 m/s 量级的理论平衡速度增加。

实际速度响应可以更小，但若完全没有同方向变化，就不应继续把角度提升作为主要胜利标准。

### 6.2 为什么 30° 有机会解释纪录差距？

轮半径为 0.475 m，整圈长度：

\[
L=2\pi R=2.9845\ {\rm m}
\]

忽略发射过程的纯稳态比较：

\[
T_{25}\approx\frac{2.9845}{0.698}=4.276\ {\rm s}
\]

\[
T_{\rm record}\approx\frac{2.9845}{0.826}
=3.613\ {\rm s}
\]

两者相差约 **0.663 s**。

这个量级足以解释我们 census 最佳 5.12 s 与挑战纪录 4.53 s 之间的 0.59 s 差距，但它不能作为实际完赛时间预测，因为真实第一圈包含从静止开始的爬升与加速。

若只考虑最后一段距离在相同距离条件下的速度改善，可以得到更保守的预测。

{@body const [target,setTarget]=DIL.useState(30)}
{@body const [startup,setStartup]=DIL.useState(2)}
{@body const predV=0.698+(veq(target)-veq(24.9))*0.8}
{@body const gain=(5.12-startup)*(1-0.698/predV)}
<card gap={3}>
  <title>竞速收益敏感性估算</title>
  <caption>假设发射段不变，理论速度增量的 80% 转化为实际轮速；非训练结果。</caption>
  <row>
    <label>目标稳态角</label>
    <spacer/>
    **{target.toFixed(1)}°**
  </row>
  <slider min={25} max={32} step={0.1} value={target} onChange={setTarget}/>
  <row>
    <label>不受益的发射阶段</label>
    <spacer/>
    **{startup.toFixed(1)} s**
  </row>
  <slider min={1} max={3} step={0.1} value={startup} onChange={setStartup}/>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>预期稳态速度</caption>
      <title size="xl" tabularNums={true}>{predV.toFixed(3)} m/s</title>
    </grid-item>
    <grid-item>
      <caption>估计时间收益</caption>
      <title size="xl" color="success" tabularNums={true}>{(gain*1000).toFixed(0)} ms</title>
    </grid-item>
    <grid-item>
      <caption>参考完赛时间</caption>
      <title size="2xl" tabularNums={true}>{(5.12-gain).toFixed(3)} s</title>
    </grid-item>
    <grid-item>
      <caption>与挑战纪录差距</caption>
      <title size="xl" tabularNums={true}>{((5.12-gain-4.53)*1000).toFixed(0)} ms</title>
    </grid-item>
  </grid>
</card>

**我的阶段一预测：成功的角度课程应首先产生约 0.1–0.4 s 级别的竞速改善，而不是直接承诺 4.53 s。**

如果要进一步达到纪录水平，发射爬升段可能同样需要改善。

还必须注意，5.12 s 是我方单种子最佳，而 4.53 s 是给出的纪录多种子成绩，两者不是相同统计估计量。以上仅用于说明机制量级，不能用于正式榜单差距推断。

---

## 七、如果 E 失败，如何定位真正的根因？

这是本轮设计最重要的部分。即使没有提速，也必须获得可用于下一轮决策的机制知识。

| 实验结果 | 机制解释 | 下一步 |
|---|---|---|
| θ 始终停留在 25° | 状态可达性、探索或观测约束 | 做状态可达性诊断 |
| θ 到达 27°，但不能维持 | 高角度闭环控制不稳定 | G 步态与姿态诊断 |
| θ 到达 30°，速度不增加 | 平衡角模型不足或测量错误 | 重开物理机制 |
| θ、速度均提升，但 finish 不改善 | 发射损失或额外失稳抵消收益 | 重开发射段分析 |
| θ、速度、finish 均改善 | 支持角度机制 | 独立种子验证 |
| E 与固定目标 C1 一致 | 课程并非必要 | 采用更简单方案 |
| 撤销课程后退回 25° | 原始 reward 下的吸引子未改变 | 检查 reward 冲突，再考虑 A |

### 7.1 如果 26° 都到不了：先测可达性，不急于继续训练

建议做一个**仅用于诊断的高角度状态初始化实验**。

从冻结策略的有效稳定状态构造或获得物理一致的 27°、29°、31° 初始状态，然后让冻结 policy 自由运行。

禁止直接将该实验成绩计入竞速门禁，因为它改变了 spawn 条件。

记录 θ 回落方向、维持时间、轮速响应和跌倒情况。

这个实验必须保证状态构造在接触、关节速度、轮速及几何关系上物理一致，不能简单把某个 qpos 角度加 5° 就开始评估。

<box border radius="lg" padding={3} gap={3}>
  <title>高角度状态可达性诊断</title>
  <box background="surface-secondary" radius="md" padding={2} align="center">
    冻结 policy + 高角度有效物理状态
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary" size="lg"/></row>
  <grid columns={2} gap={2}>
    <grid-item>
      <box border radius="md" padding={2}>
        **能够高位维持**
        <caption>主要嫌疑</caption>
        <text size="sm">从 spawn 到高位的爬升路径、探索及信用分配。</text>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={2}>
        **回落至约 25°**
        <caption>主要嫌疑</caption>
        <text size="sm">现有步态吸引子、高位闭环控制或观测歧义。</text>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={2}>
        **高位迅速跌倒**
        <caption>主要嫌疑</caption>
        <text size="sm">姿态、支撑相位或动力学状态不一致。</text>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={2}>
        **高位稳定但不提速**
        <caption>主要嫌疑</caption>
        <text size="sm">简化平衡模型遗漏其他有效力矩。</text>
      </box>
    </grid-item>
  </grid>
</box>

它可能是整个战役中信息收益最高的低成本诊断。

### 7.2 如果真正的问题是 obs 部分可观测性

不改变 actor 输入，也可以先做离线诊断。

使用已经记录的 actor 实际 observation，分别拟合：

- 当前帧 obs → θ；
- 最近若干帧 obs → θ；
- 当前帧 obs → wheel_omega。

训练和测试按种子分离，避免相邻帧泄漏。

| 离线结果 | 解释 |
|---|---|
| 单帧即可准确推断 θ | 支持现有 obs 已包含足够的角度信息 |
| 单帧差、历史帧好 | 支持时间信息不足假说 |
| 两者均差 | 支持观测信息瓶颈 |
| 仅在 25° 附近表现好 | 可能是训练数据支持域不足 |

即使 probe 表现良好，也只能证明信息可能存在，不能证明当前 actor 已经利用了该信息。

这项分析完全不需要违反 `do not add inputs to actor` 约束。

---

## 八、训练预算与止损规则

考虑到历史训练的最佳 checkpoint 多出现在早期，我不批准直接开展一轮 14–26M 长训。

建议阶段一实验控制在：

| 阶段 | 建议预算 |
|---|---:|
| P0 原始证据核验 | 不训练 |
| 高角度状态诊断 | 不训练 |
| C0 原始续训 | 30 min |
| C1 固定角度目标 | 30 min |
| E1 动态课程 | 30 min |
| 条件续训 | 最多额外 30 min |
| **总训练预算上限** | **120 min** |

预算是本次评审提出的设计限制，并非对训练速度或完成课程所需时间的实测保证。

所有实验臂需要按相同环境交互步数比较；30 min 是资源止损上限，而不是统计学意义上的相同训练量。

建议从现有早期 checkpoint 规律确定固定评估频率，并提前冻结 checkpoint 选择规则。

一旦 E1 在预定预算内无法通过第一阶 26° 的机制门禁，停止自动升阶，进入可达性诊断，而不是增加 λ、提高 INIT_STD 或同时修改 PPO 参数。

---

## 九、阶段一最终裁决清单

| ID | 裁决事项 | 状态 |
|---|---|---|
| D01 | 高稳态角度为主要研究假说 | APPROVED |
| D02 | 平衡角是全部差距的唯一原因 | OPEN |
| D03 | 低角度 floor 方案 | REJECTED |
| D04 | A 单独解饱和 | DEFERRED |
| D05 | E 动态 θ-curriculum | APPROVED_WITH_CONDITIONS |
| D06 | G 步态与姿态诊断 | APPROVED |
| D07 | G 新增姿态奖励 | NOT APPROVED |
| D08 | 修改 actor 输入 | BLOCKED |
| D09 | 修改冻结竞速判据 | BLOCKED |
| D10 | 长时无条件训练 | BLOCKED |
| D11 | 最小三臂对照实验 | APPROVED_WITH_CONDITIONS |
| D12 | 官方提交 | BLOCKED |

**证据边界：**本轮依据的是任务书中的轨迹统计、物理参数与 reward 摘录。我没有收到可独立读取的原始 NPY 轨迹、源码文件或实际图像附件，因此没有宣称完成源码复核、原始轨迹复算或训练验证。上述课程参数、机制门禁和预算均为新增实验设计建议，尚未获得实测支持。

## 十、阶段一结论

本次战役应该从 **reward weight search** 转向 **policy state reachability research**，即从奖励权重搜索转向策略状态可达性研究。

之前的实验一直在问：

> 怎样让现有 policy 跑得更快？

现在应该问：

> 现有 policy 能否从约 25° 的稳定动力学状态，迁移到约 30° 的另一种稳定动力学状态，并将其转化为真实竞速收益？

这个问题有明确的物理预测、可观察的中间机制、可以失败的实验，以及冻结的最终验收标准。

**主刀 E，先验证可达性，再执行课程训练；G 用来解释结果，A 保留为条件后手。**

阶段一评审结束。不输出最终五维评分，不进入最终综合验收。

---

# 会话③ 平衡角机制评审-B cid=6b16de10-8290-83ea-851f-e98d4184a45f（msgs[1].ct=1796660763.30 ≈ 2026-12-07T16:26:03Z）

# Wheel 平衡角机制研究｜阶段一独立评审

**裁决：APPROVE_WITH_CONDITIONS**

**主刀选择：E（θ-curriculum），以 G（步态与姿态机制）作为观测和解释层，不同时修改其他 reward、初始化或 PPO 参数。**

但我对任务书中的根因定性有一项重要保留：现有证据足以支持「更高轮缘角是提速的重要物理杠杆」，尚不足以证明「平衡角完全解释成绩差距」，也不足以证明「policy 在动力学上爬不上去」。

这两个命题必须分开验证，否则下一轮很容易再次变成 reward 参数搜索。

本轮属于新战役的阶段一机制评审，不沿用 r1–10 方法论编号，不给出最终五维评分，不放行正式榜单提交。

---

## 一、对现有证据的裁决

| 证据或推论 | 裁决 | 理由 |
|---|---|---|
| 纪录与我们的 wheel XML 一致 | ACCEPT WITH SCOPE | 排除了已比较 XML 的结构差异，但未排除 mesh 实体、运行时参数与 wrapper 差异 |
| 上一版窗口错配已修正 | ACCEPT | 第一圈末 3 s 比较明显更合理 |
| 我们存在中途角度触底问题 | REJECT | 现有 FAST 样本不支持 |
| 纪录第一圈稳态角更高 | ACCEPT | 30.6° vs 24.9°，描述性证据明确 |
| 高角度能够产生更高平衡速度 | ACCEPT | 有物理模型支持 |
| 角度完全解释成绩差距 | NOT PROVEN | 尚缺动力学残差分解与干预证据 |
| 24.9° 是当前 policy 的吸引域 | SUPPORTED | 稳态角集中、长期训练无突破 |
| 24.9° 是不可跨越的动力学上限 | NOT PROVEN | 尚未进行针对性的可达性干预 |
| 所有 reward 调整均无效 | OVERCLAIM | 已否定的是历史重加权方案，而非所有奖励塑形方式 |

### 1.1 第一圈数据是目前最有价值的证据

<card gap={3}>
  <caption>第一圈末 3 秒 · 稳态轮缘角</caption>
  <row align="center">
    <box width="82px"><text size="sm">当前策略</text></box>
    <box flex={1}><box height={27} radius="sm" background="#64748b" width="71.1%"/></box>
    **24.9°**
  </row>
  <row align="center">
    <box width="82px"><text size="sm">纪录策略</text></box>
    <box flex={1}><box height={27} radius="sm" background="#16a34a" width="87.4%"/></box>
    **30.6°**
  </row>
  <divider/>
  <caption>第一圈末 3 秒 · 轮缘速度</caption>
  <row align="center">
    <box width="82px"><text size="sm">当前策略</text></box>
    <box flex={1}><box height={27} radius="sm" background="#64748b" width="69.8%"/></box>
    **0.698 m/s**
  </row>
  <row align="center">
    <box width="82px"><text size="sm">纪录策略</text></box>
    <box flex={1}><box height={27} radius="sm" background="#16a34a" width="82.6%"/></box>
    **0.826 m/s**
  </row>
  <grid columns={2}>
    <grid-item>
      <caption>轮缘角差距</caption>
      <title size="2xl" color="success">+5.7°</title>
    </grid-item>
    <grid-item>
      <caption>稳态速度差距</caption>
      <title size="2xl" color="success">+18.3%</title>
    </grid-item>
  </grid>
</card>

这一发现值得成为新战役的主研究方向。

不过，目前是 FAST 子集与纪录单条轨迹的比较，不是配对总体推断。另外，末 3 s 是按完成时间对齐，而不是按绝对时间或轮子净转角对齐，仍可能存在窗口选择效应。

建议保留末 3 s 作为机制诊断，同时增加固定时间窗和固定圈数进度窗，交叉验证。

## 二、物理机制复核

### 2.1 平衡角确实是一个高价值杠杆

按提供的动力学模型：

\[
v_{\rm eq}(\theta)=
\frac{0.475}{0.9}(3.43\sin\theta-0.12)
\]

可以得到以下理论关系。

{@body const [theta,setTheta] = DIL.useState(30)}
{@body const veq = a => 0.475*(3.43*Math.sin(a*Math.PI/180)-0.12)/0.9}
<card gap={3}>
  <title>轮缘角—平衡速度—奖励饱和关系</title>
  <row align="center">
    <caption>选定轮缘角</caption>
    <spacer/>
    <title size="xl" color="default" tabularNums={true}>{theta.toFixed(1)}°</title>
  </row>
  <slider min={15} max={40} step={0.1} value={theta} onChange={setTheta} marks={[{value:15,label:"15°"},{value:24.9,label:"24.9°"},{value:30.6,label:"30.6°"},{value:40,label:"40°"}]}/>
  <svg viewBox="0 0 340 232" width="100%">
    {#each [0.4,0.6,0.8,1.0] as v}
      <line x1="43" x2="322" y1={191-(v-0.3)*230} y2={191-(v-0.3)*230} stroke="currentColor" opacity=".12" strokeDasharray="3 3"/>
      <text x="35" y={195-(v-0.3)*230} fontSize="10" textAnchor="end" fill="currentColor">{v.toFixed(1)}</text>
    {/each}
    <text x="43" y="12" fontSize="10" fill="currentColor">速度 (m/s)</text>
    <path d="M43 20 V191 H322" fill="none" stroke="currentColor" opacity=".45"/>
    <path d={Array.from({length:101},(_,i)=>{const a=15+i*.25;return `${i===0?"M":"L"}${43+(a-15)*11.16},${191-(veq(a)-.3)*230}`}).join(" ")} fill="none" stroke="#16a34a" strokeWidth="2.6"/>
    <path d={Array.from({length:101},(_,i)=>{const a=15+i*.25;return `${i===0?"M":"L"}${43+(a-15)*11.16},${191-(Math.min(.8,veq(a))-.3)*230}`}).join(" ")} fill="none" stroke="#d97706" strokeWidth="2" strokeDasharray="5 4"/>
    <line x1={43+13.46*11.16} x2={43+13.46*11.16} y1="20" y2="191" stroke="#d97706" strokeDasharray="4 3" opacity=".6"/>
    <text x="198" y="181" fontSize="10" fill="#d97706">饱和点 28.5°</text>
    <circle cx={43+9.9*11.16} cy={191-(.698-.3)*230} r="4.5" fill="#64748b" stroke="white"/>
    <text x="146" y="117" textAnchor="end" fontSize="10" fill="currentColor">当前</text>
    <circle cx={43+15.6*11.16} cy={191-(.826-.3)*230} r="4.5" fill="#16a34a" stroke="white"/>
    <text x="230" y="63" fontSize="10" fill="currentColor">纪录实测</text>
    <line x1={43+(theta-15)*11.16} x2={43+(theta-15)*11.16} y1={191-(veq(theta)-.3)*230} y2="191" stroke="currentColor" opacity=".55" strokeDasharray="3 3"/>
    <circle cx={43+(theta-15)*11.16} cy={191-(veq(theta)-.3)*230} r="5" fill="#16a34a" stroke="white" strokeWidth="1.5"/>
    {#each [15,20,25,30,35,40] as a}
      <text x={43+(a-15)*11.16} y="208" textAnchor="middle" fontSize="10" fill="currentColor">{a}°</text>
    {/each}
  </svg>
  <row justify="center" wrap="wrap">
    <row align="center" gap={1}><box size="10px" background="#16a34a" radius="full"/><caption>物理平衡速度</caption></row>
    <row align="center" gap={1}><box size="10px" background="#d97706" radius="full"/><caption>angle 奖励的速度代理</caption></row>
  </row>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>理论平衡速度</caption>
      <title size="xl" tabularNums={true}>{veq(theta).toFixed(3)} m/s</title>
    </grid-item>
    <grid-item>
      <caption>相对当前实测速度增益</caption>
      <title size="xl" color="success">{((veq(theta)/.698-1)*100).toFixed(1)}%</title>
    </grid-item>
    <grid-item>
      <caption>angle 奖励（w=8）</caption>
      <title size="lg">{(8*Math.min(.8,veq(theta))).toFixed(3)}</title>
    </grid-item>
    <grid-item>
      <caption>angle 奖励局部斜率 / 度</caption>
      <title size="lg">{(veq(theta)>=.8?0:8*.475*3.43*Math.cos(theta*Math.PI/180)*Math.PI/180/.9).toFixed(3)}</title>
    </grid-item>
  </grid>
  <caption>理论计算基于任务书提供的常数；圆点为申报的实际观测值，不是额外仿真结果。</caption>
</card>

| 轮缘角 | 理论平衡速度 | 相对 0.698 m/s |
|---:|---:|---:|
| 24.9° | 0.699 m/s | 约 0% |
| 27.0° | 0.758 m/s | +8.5% |
| 28.5° | 0.800 m/s | +14.6% |
| 30.0° | 0.842 m/s | +20.6% |
| 30.6° | 0.858 m/s | +22.9% |
| 33.0° | 0.923 m/s | +32.3% |

任务书的物理计算基本正确。

### 2.2 但必须修正三个因果推论

**第一，平衡速度吻合不等于完整动力学机制成立。**

当前策略的 0.698 m/s 与理论值吻合得很好，但仍需确认有效重力矩、接触反力、轮子角加速度等是否满足模型假设。

纪录速度低于其理论平衡速度，不能单凭均值差就断定纪录仍在加速。需要直接测量 \(\dot{\omega}\)。

**第二，reward 对 θ 的局部斜率不等于 policy 参数的有效梯度。**

\[
\frac{\partial r}{\partial\theta}>0
\quad\not\Rightarrow\quad
\nabla_\phi J(\pi_\phi)
\text{ 能有效推动 }\theta\uparrow
\]

可能存在：

- 高角度区域在 rollout 中访问不足；
- 爬升动作先减速、后增益，短期 advantage 为负；
- 关节控制与接触约束使爬升动作难以形成；
- 更高角度的奖励收益被跌倒、平滑度或横向惩罚抵消；
- actor 无法充分区分不同轮缘状态。

因此，不能由「24.9° 处仍有奖励斜率」直接推出「只能是 policy 爬不上去」。

**第三，纪录越过奖励饱和点，不代表 angle reward 与越过饱和点无关。**

局部奖励斜率为零，不代表此前形成的动作序列、长期回报或状态转移不再受到该奖励影响。

况且纪录策略的实际训练 reward 尚未被确认与当前 baseline 完全相同。

---

## 三、真正的根因假说

我认为最值得优先验证的不是简单的「奖励不足」，而是：

> **H1：当前 warm-start policy 形成了一个约 25° 的稳定相对运动平衡态；爬升到更高平衡态需要不同的接触时序、关节相位或短期运动策略，但常规 PPO 更新无法有效完成这一策略转换。**

<box border radius="lg" padding={3} gap={2}>
  <svg viewBox="0 0 340 240" width="100%">
    <defs>
      <marker id="arrwheel" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7 Z" fill="#64748b"/></marker>
    </defs>
    <path d="M25 40 C49 65 51 169 94 170 C137 171 144 72 178 72 C213 72 220 189 262 189 C295 188 310 70 324 35" fill="none" stroke="currentColor" strokeWidth="2.3" opacity=".65"/>
    <circle cx="94" cy="170" r="8" fill="#64748b"/>
    <circle cx="262" cy="189" r="8" fill="#16a34a"/>
    <path d="M103 149 Q164 5 245 159" stroke="#16a34a" strokeWidth="2" strokeDasharray="5 4" fill="none" markerEnd="url(#arrwheel)"/>
    <text x="174" y="19" textAnchor="middle" fontSize="12" fill="#16a34a">E：定向课程引导</text>
    <text x="178" y="57" textAnchor="middle" fontSize="11" fill="currentColor">策略转换障碍？</text>
    <path d="M75 144 Q32 115 52 157" stroke="#d97706" fill="none" strokeWidth="1.6" markerEnd="url(#arrwheel)"/>
    <text x="15" y="91" fontSize="10" fill="#d97706">反复重加权</text>
    <text x="94" y="192" textAnchor="middle" fontSize="12" fontWeight="bold" fill="currentColor">约 25°</text>
    <text x="94" y="208" textAnchor="middle" fontSize="10" fill="currentColor">当前稳定态</text>
    <text x="262" y="213" textAnchor="middle" fontSize="12" fontWeight="bold" fill="#16a34a">约 30°</text>
    <text x="262" y="229" textAnchor="middle" fontSize="10" fill="currentColor">目标稳定态</text>
  </svg>
  <caption>机制假说示意图，并非已测得的损失曲面。第二个吸引域是否存在，正是本轮需要证伪或证实的问题。</caption>
</box>

这里有三个独立问题：

| 问题 | 需要证明的内容 |
|---|---|
| Reachability 可达性 | 当前动作空间能否主动到达 30° |
| Sustainment 可维持性 | policy 能否在正常动力学下守住高角度 |
| Transfer 可迁移性 | 撤掉课程奖励后，高角度步态是否仍然存在 |

如果只验证第一个问题，训练出一个偶尔冲到 35° 的 checkpoint，并没有解决 Wheel 的真正问题。

---

## 四、A–G 候选方案逐项裁决

| 候选 | 裁决 | 优先级 | 主要判断 |
|---|---|---:|---|
| A 解饱和 | DEFER | P2 | 有助于高角度收益表达，但未解决首次跨越问题 |
| B θ-floor | REJECT / PARTIAL | P3 | 13° 防跌版本缺乏依据；27–30° hold 尚未证伪 |
| C 换 warm init | RESERVE | P1 | 可能逃离现有策略盆地，但实验成本和混杂因素较大 |
| D INIT_STD↑ | DEFER | P2 | 无方向探索可能首先破坏接触与平衡 |
| **E θ-curriculum** | **APPROVE** | **P0** | 直接检验能否改变稳定角度 |
| G 步态／姿态 | APPROVE DIAGNOSTIC | P0 | 用于解释机制，本轮不新增独立姿态 reward |
| F PPO 旋钮 | DEFER | P3 | 容易退化为无机制指导的超参数搜索 |

### 4.1 为什么历史 reward 重加权都停在约 5.30 s？

历史实验多数改变的是已有目标的相对强度，而不是到达新状态所需要的学习路径。

例如：

\[
r_{\rm rim}=w_{\rm rim}\cdot v_{\rm rim}
\]

从 20 提高到 30、50，并没有直接告诉 policy：

1. 应当在什么时刻执行爬升动作；
2. 是否应该容忍爬升期间的短暂减速；
3. 如何在轮子加速后重建新的接触相位；
4. 应该怎样维持更高轮缘角。

更大的速度权重可能反而强化已经成熟的 25° 步态，因为它是当前策略能够稳定获得回报的方式。

另一个值得核验的假说是 **metric 与 dense shaping 的目标冲突**。

如果 metric 是逐步累计圈数奖励而非圈数增量奖励，那么它与 finish、终止时间和 episode length 的相互作用可能改变实际优化目标。必须检查源码中的逐步奖励语义，不能只根据变量名判断。

此外，TS 噪声达到 0.06 s，而多个历史 BEST TS 差异仅数十毫秒。这些实验可以支持「尚无有效突破」，但不能仅凭 BEST TS 排名证明每一个改动都具有负效应。

### 4.2 B 是否已经被彻底证伪？

**只证伪了 B 的一个具体版本。**

- B1：防止跌破 13°。现有证据足以否定其作为主攻方向。
- B2：引导策略维持 27–30°。尚未被证伪。

两者不是同一个假说。

B1 防止低角度状态，B2 改变稳定工作点。后者经过阶段化设计，实际上就是 E 的组成部分。

建议正式拆分命名，避免将已经失败的防跌方案与尚未验证的高角度目标混为一谈。

### 4.3 A 为什么偏弱？

A 的直接作用区间主要位于 28.5° 以上，而当前稳定角约为 25°。

如果 policy 在训练中很少访问 28.5° 以上的状态，解除饱和不会充分改变有效学习信号。

但如果 E 已经让策略稳定到达 28–29°，之后无法继续提升，那么 A 的优先级会显著提高。

因此，A 应作为有触发条件的后续单变量实验，而不是现在与 E 同时实施。

### 4.4 为什么不先选择 G？

因为「坐得更高」是结果描述，不是已经识别的控制动作。

轮缘角、机体 pitch、全身 COM 位置、足端接触点和身体相对轮子的姿态并不等价。

直接增加 pitch reward，可能导致鸭子通过抬头、低头或身体倾斜取得姿态奖励，而没有产生更大的有效轮轴驱动力矩。

G 应先作为测量层，只有获得关节相位和接触动力学证据后，才允许升级为下一轮干预方案。

---

## 五、推荐实验：E — Target-Angle Curriculum

### 5.1 实验目标

验证以下可证伪命题：

> 保持 actor 输入、初始化、环境动力学和原有 PPO 设置不变，通过逐级改变训练中的轮缘角目标，可以使 policy 从约 25° 的稳定工作点转移至约 30°，并在撤除新增奖励后保留速度增益。

### 5.2 对照设计

| 项目 | CTRL | EXP-E |
|---|---|---|
| Warm-start checkpoint | 同一冻结 checkpoint | 同左 |
| 原始 reward | 不变 | 不变 |
| 新增课程奖励 | 0 | Target-angle curriculum |
| Actor obs | 61 维，不变 | 不变 |
| Critic / encoder | 不变 | 不变 |
| INIT_STD | 不变 | 不变 |
| PPO / LR / KL | 不变 | 不变 |
| 环境动力学 | 不变 | 不变 |
| 训练预算 | 等量 | 等量 |
| 评估奖励和环境 | 原始 | 原始 |

优先使用已经确认稳定复现的 bg_212 对应 checkpoint 作为候选初始化；但需要先核对它是否适合续训，以及历史最佳 checkpoint 是否具有相同模型结构。

不同时比较多个 warm init，不同时解除 angle clip。

### 5.3 课程奖励设计

建议采用有界、单侧目标缺口惩罚：

\[
r_{\rm curr}
=
-\lambda
\left[
\operatorname{clip}
\left(
\frac{\theta_{\rm target}-\theta}{5^\circ},
0,1
\right)
\right]^2
\]

总奖励：

\[
r_{\rm new}=r_{\rm baseline}+g(t)r_{\rm curr}
\]

其中：

- \(\theta_{\rm target}\)：阶段目标角；
- \(\lambda\)：新增课程项的最大绝对值；
- \(g(t)\)：出生阶段平滑启用的系数；
- θ 必须是与 A.4 同口径的物理轮缘角，不能误用 col21 的轮铰累计转角。

该项具有三个优点：不会通过无限提高 θ 获取无限额外奖励；不惩罚超过目标角的正常泵动；在接近目标角时，额外惩罚的斜率逐渐降低。

不过，缺口超过 5° 时会进入饱和区，因此必须保证每一级课程目标与当前稳定角足够接近。否则课程本身也会失去局部引导作用。

### 5.4 课程阶段

<card gap={3}>
  <title>目标角课程路线</title>
  <svg viewBox="0 0 340 164" width="100%">
    {#each [25,27,29,31] as a}
      <line x1="35" x2="329" y1={129-(a-24)*15} y2={129-(a-24)*15} stroke="currentColor" opacity=".12" strokeDasharray="3 3"/>
      <text x="29" y={133-(a-24)*15} fontSize="10" textAnchor="end" fill="currentColor">{a}°</text>
    {/each}
    <path d="M35 115.5 H93 V99 H151 V76.5 H209 V54 H267" stroke="#16a34a" strokeWidth="3" fill="none" strokeLinejoin="round"/>
    <rect x="267" y="17" width="61" height="113" rx="4" fill="#94a3b8" opacity=".12"/>
    <path d="M267 54 H328" stroke="#16a34a" strokeDasharray="4 4" strokeWidth="2"/>
    {#each [{x:64,a:24.9},{x:122,a:26},{x:180,a:27.5},{x:238,a:29},{x:297,a:30}] as p}
      <text x={p.x} y={117-(p.a-24)*15} textAnchor="middle" fontSize="11" fill="currentColor" fontWeight="bold">{p.a}°</text>
    {/each}
    <path d="M267 54 V39" stroke="#16a34a" strokeWidth="2"/>
    <path d="M267 39 H285" stroke="#16a34a" strokeWidth="2"/>
    <text x="298" y="78" textAnchor="middle" fontSize="10" fill="currentColor">退火</text>
    <text x="298" y="91" textAnchor="middle" fontSize="10" fill="currentColor">撤除奖励</text>
    <line x1="35" y1="130" x2="329" y2="130" stroke="currentColor" opacity=".4"/>
    {#each ["P0","P1","P2","P3","P4"] as p,i}
      <text x={64+i*58} y="149" fontSize="11" textAnchor="middle" fill="currentColor">{p}</text>
    {/each}
  </svg>
  <table>
    <table-row>
      <table-cell>**P0**</table-cell>
      <table-cell>原始 24.9°</table-cell>
      <table-cell>复现与奖励标定</table-cell>
    </table-row>
    <table-row>
      <table-cell>**P1**</table-cell>
      <table-cell>26.0°</table-cell>
      <table-cell>验证小幅可达性</table-cell>
    </table-row>
    <table-row>
      <table-cell>**P2**</table-cell>
      <table-cell>27.5°</table-cell>
      <table-cell>验证持续爬升能力</table-cell>
    </table-row>
    <table-row>
      <table-cell>**P3**</table-cell>
      <table-cell>29.0°</table-cell>
      <table-cell>验证跨越饱和点</table-cell>
    </table-row>
    <table-row>
      <table-cell>**P4**</table-cell>
      <table-cell>30.0°</table-cell>
      <table-cell>先巩固，再退火至零</table-cell>
    </table-row>
  </table>
</card>

阶段晋级依据不是训练时长，而是训练过程中的独立开发种子评估。

建议晋级条件为：实际末段平均角达到目标角减 0.5°，且完成率未出现实质性退化，连续两次评估成立。

如果不能达到当前阶段目标，不允许通过继续提高目标角来掩盖失败。

### 5.5 奖励强度不能凭空确定

本轮不直接指定一个未经标定的绝对 \(\lambda\)。

先在冻结 baseline rollout 上计算新增项的未加权分布，再将首轮课程奖励的平均绝对值标定至有效正向运动奖励的约 5%。

\[
\lambda=
\frac{0.05\,E[r_{\rm positive}]}
{E[g(t)d_\theta^2]}
\]

其中 \(d_\theta\) 为归一化、截断后的目标角缺口。

5% 是本阶段提出的初始实验假设，而非已验证最佳权重。如果标定分母过小或权重造成单步奖励异常，必须停止并重新检查，不直接开训。

同时记录新增奖励的 P50、P95、最大值，以及它与原有 angle、rim、metric、fall_pen 的相对量级。

---

## 六、开训之前：增加一个低成本因果诊断

这是我认为本阶段最有价值的新增要求。

在耗费训练预算之前，先验证高角度状态对于现有 policy 是否具有局部可维持性。

### P0：High-angle state probe

使用冻结 policy，从正常 rollout 中截取稳定运行状态，并构造经过物理一致性检查的高角度初态。

| 组别 | 初态轮缘角 | 目的 |
|---|---:|---|
| P0-C | 原始角度 | 原样 replay 对照 |
| P0-A | 27° | 小幅偏离当前工作点 |
| P0-B | 29° | 跨越奖励饱和点 |
| P0-D | 30.5° | 接近纪录工作点 |

初态构造不能仅修改 wheel_hinge qpos，因为轮铰转角并不等于鸭子的轮缘位置。需要保证机体位置、足端接触、轮子状态和速度尽可能物理一致。

优先从真实轨迹中寻找可用状态；如果无法构造有效初态，P0 标记为 `NOT_FEASIBLE`，不把非法状态的失败归因给 policy。

所有干预必须在恢复正常物理后进行观测，不持续施加外力。

<box border radius="lg" padding={3} gap={2}>
  <title>高角度可维持性诊断决策树</title>
  <box border radius="md" padding={2} align="center">
    **冻结 policy + 合法高角度初态**
    <caption>正常动力学 · 无持续辅助力</caption>
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary" size="lg"/></row>
  <grid columns={3} gap={2}>
    <grid-item>
      <box border radius="md" padding={2} gap={1}>
        <text color="success" weight="medium" textAlign="center">维持高角度</text>
        <caption textAlign="center">速度同步提高</caption>
        <divider/>
        <text size="sm">主要瓶颈可能在进入高角度状态的路径。</text>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={2} gap={1}>
        <text color="warning" weight="medium" textAlign="center">回落至 25°</text>
        <caption textAlign="center">无明显跌倒</caption>
        <divider/>
        <text size="sm">支持当前 policy 存在恢复至 25° 的稳定吸引域。</text>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={2} gap={1}>
        <text color="danger" weight="medium" textAlign="center">迅速失稳</text>
        <caption textAlign="center">接触或姿态异常</caption>
        <divider/>
        <text size="sm">检查初态有效性；若有效，则支持高角度控制能力不足。</text>
      </box>
    </grid-item>
  </grid>
</box>

这一诊断比单纯调高 INIT_STD 更具信息价值。

需要注意，即使 policy 从高角度回落，也只能证明当前策略在所测试状态附近的行为，不能证明动作空间不存在其他高角度稳定解。

---

## 七、冻结验收判据

### 7.1 主竞技门禁：沿用 r35/P0-FREEZE

保持原有判据，不改变 seed pool，不降低最小有效改善量。

定义：

\[
\Delta_i=T_{{\rm EXP},i}-T_{{\rm CTRL},i}
\]

主门禁：

\[
\boxed{
\overline{\Delta}\leq-0.084\ {\rm s}
\quad\land\quad
CI_{95\%,upper}<0
}
\]

| 项目 | 冻结口径 |
|---|---|
| Seeds | S = 8–39 |
| 样本量 | 32 个配对 |
| 分析对象 | 全部配对，包括 DNF |
| DNF | 15 s |
| CI | 沿用冻结文件中的计算方法 |
| 最小有效改善 | 84 ms |
| Best-16 | 辅助描述指标，不替代全配对门禁 |
| TS | 趋势诊断，不作为最终因果裁决 |

这里特别强调：原冻结规则的绝对值条件只能证明存在足够大的变化，不能证明提速。竞技通过必须要求变化方向为负。

### 7.2 新增机制门禁

以下是本轮建议新增的**预注册机制诊断门槛**，不替换已经冻结的竞技门禁。

| 编号 | 诊断 | 建议阈值 |
|---|---|---|
| M1 | 稳态轮缘角改善 | 配对均值 +3.0° 以上 |
| M2 | 稳态轮缘速度改善 | 配对均值 +0.075 m/s 以上 |
| M3 | 高角度达到率 | 稳态均值达到 28.5° 的 seed 占比 ≥75% |
| M4 | 完成率 | DNF 不多于对照组 |
| M5 | 发射阶段 | 固定进度时间不得出现抵消稳态收益的退化 |
| M6 | 奖励撤除后保持 | 撤除课程奖励续训后，保留 ≥80% 的角度改善 |
| M7 | 物理一致性 | 无新增异常接触、穿透或非法力矩证据 |

M1–M3 的角度和速度分析必须同时披露有效样本数量及 DNF 分布，不能删除失败轨迹后宣布总体改善。

M6 必须实际在撤除课程奖励后进行匹配预算续训，而不能只在 eval 时关掉 reward。对于冻结 actor，单纯改变不参与观测的 eval reward，通常不会改变动作。

### 7.3 种子治理

建议使用如下分工，前提是没有违反现有冻结文件对各池的既定用途。

| 池 | 用途 |
|---|---|
| TS：100–115 | 开发过程与课程晋级诊断 |
| S：8–39 | 最终冻结配对竞技门禁 |
| H：128–191 | 独立泛化验证 |
| F：256–319 | 最终保留确认 |

不能反复查看 S 的结果、挑选 checkpoint，再使用同一批 S 给出未调整的确认性 CI。

如果 H、F 此前已经用于模型选择，也不能再宣称它们是真正的未见种子池。

---

## 八、预期机制与成绩预测

### 8.1 能否解释 4.53 s 与 5.12 s 的差距？

先做一个保守的运动学反事实计算。

已知我们最快样本用时 5.12 s，FAST 子集最后 3 s 的平均轮缘速度为 0.698 m/s。

这段运动距离约为：

\[
L_{\rm tail}=3\times0.698=2.094\ {\rm m}
\]

假设前段完全不变，只改善末段速度，则：

\[
T_{\rm new}
\approx
5.12-3+
\frac{2.094}{v_{\rm new}}
\]

{@body const [a2,setA2] = DIL.useState(30.6)}
{@body const [eff,setEff] = DIL.useState(96.3)}
{@body const speed2 = veq(a2)*eff/100}
{@body const time2 = 2.12+2.094/speed2}
<card gap={3}>
  <title>轮缘角提升的条件性成绩预测</title>
  <row align="center">
    <label>目标稳态轮缘角</label>
    <spacer/>
    **{a2.toFixed(1)}°**
  </row>
  <slider min={24.9} max={34} step={0.1} value={a2} onChange={setA2}/>
  <row align="center">
    <label>实际速度 / 理论平衡速度</label>
    <spacer/>
    **{eff.toFixed(1)}%**
  </row>
  <slider min={85} max={100} step={0.1} value={eff} onChange={setEff}/>
  <grid columns={2}>
    <grid-item>
      <caption>预测轮缘速度</caption>
      <title size="xl" tabularNums={true}>{speed2.toFixed(3)} m/s</title>
    </grid-item>
    <grid-item>
      <caption>条件性完赛时间</caption>
      <title size="2xl" color="success" tabularNums={true}>{time2.toFixed(3)} s</title>
    </grid-item>
    <grid-item>
      <caption>相对 5.12 s 改善</caption>
      <title size="lg" color={time2<5.12?"success":"danger"}>{((5.12-time2)*1000).toFixed(0)} ms</title>
    </grid-item>
    <grid-item>
      <caption>距 4.53 s 纪录</caption>
      <title size="lg">{((time2-4.53)*1000).toFixed(0)} ms</title>
    </grid-item>
  </grid>
  <divider/>
  {#each [{name:"当前最快",v:5.12},{name:"模型预测",v:time2},{name:"挑战纪录",v:4.53}] as p,i}
    <row align="center">
      <box width="72px"><caption>{p.name}</caption></box>
      <box flex={1}>
        <box height={20} background={i===1?"#16a34a":i===0?"#64748b":"#94a3b8"} radius="sm" width={`${Math.min(100,p.v/6*100)}%`}/>
      </box>
      <text tabularNums={true} weight="medium">{p.v.toFixed(3)} s</text>
    </row>
  {/each}
  <caption>假设发射及前段完全不变，尾段运动距离不变。混用了最快单 seed 的用时与 FAST 子集平均速度，因此仅是量级预测，不是配对实验结果或统计置信区间。</caption>
</card>

当目标角为 30.6°、实际速度达到纪录的 0.826 m/s 时，预测：

\[
T_{\rm new}\approx4.655\ {\rm s}
\]

意味着约 **465 ms 的潜在改善**。

<card gap={2}>
  <caption>5.12 s → 4.53 s 的 590 ms 差距：条件性分解</caption>
  <row gap={0}>
    <box background="#16a34a" height={34} width="78.8%" radius={{topLeft:"md",bottomLeft:"md"}} justify="center" align="center" theme="dark">
      <text color="#ffffff" weight="medium">465 ms</text>
    </box>
    <box background="#94a3b8" height={34} width="21.2%" radius={{topRight:"md",bottomRight:"md"}} justify="center" align="center">
      <text weight="medium" color="#ffffff">125 ms</text>
    </box>
  </row>
  <row align="center">
    <box size="10px" background="#16a34a" radius="sm"/>
    <caption>稳态速度提升可能贡献：78.8%</caption>
  </row>
  <row align="center">
    <box size="10px" background="#94a3b8" radius="sm"/>
    <caption>剩余差距：21.2%</caption>
  </row>
</card>

这说明：

- 平衡角是足以解释大部分差距的候选杠杆；
- 仅提高稳态角度，理论上可能接近纪录单条轨迹的 4.62 s；
- 要进一步达到 4.53 s，很可能还需要改善发射、加速过渡或其他运动阶段。

这里不能把 465 ms 当成实验保证，也不能将纪录单条轨迹的 4.62 s 与官方 24 seeds 的 4.53 s 视为同一个统计对象。

---

## 九、必须补充的机制观测

不增加任何 actor 输入，仅增加离线诊断 telemetry。

| 观测量 | 目的 | 优先级 |
|---|---|---|
| rim_angle | 验证稳定工作点是否迁移 | P0 |
| wheel_omega / alpha | 区分平衡、加速与减速 | P0 |
| 净圈数与阶段耗时 | 分解 launch 与 steady 收益 | P0 |
| 各 reward 分项 | 排查目标冲突 | P0 |
| COM 相对轮轴位置 | 验证有效重力矩 | P0 |
| 足端接触位置与占空比 | 判断步态是否发生转换 | P1 |
| 机体 pitch / roll | 区分轮缘角与身体姿态 | P1 |
| 14 关节相位、力矩与功率 | 分析新稳定态的动作机制 | P1 |
| 动作饱和率 | 检查控制权是否受限 | P1 |
| 角度占用分布 | 检验高角度状态访问不足假说 | P1 |

### Actor 对 θ 失明是否是真正根因？

暂时不能定性为真正根因。

Actor 虽然没有显式 rim_angle 输入，但重力方向、陀螺仪、关节状态、历史动作和相机编码可能包含可用于间接估计 θ 的信息。

尤其是冻结相机 CNN 是否包含轮子几何信息，需要核验。

因此，建议增加一个完全离线的 **θ-observability probe**：

从已有轨迹提取 actor 实际可用的观测及其短时历史，训练一个独立的轻量回归器预测 rim_angle。

不修改 actor，不把回归输出回灌 policy。

建议将以下数值作为探索性诊断口径：

| 跨 seed 验证角度 MAE | 解释 |
|---:|---|
| ≤1.5° | 现有观测可能足以区分关键角度状态 |
| 1.5–3.0° | 部分可辨识，需结合时序进一步验证 |
| ≥3.0° | 存在显著状态辨识风险 |

训练与测试必须按 seed 或完整轨迹划分，禁止随机逐帧切分造成时序泄漏。

即使回归器预测成功，也只能说明信息具有可解码性，不代表当前 policy 实际使用了这些信息。

---

## 十、实验失败后的条件式决策树

不批准并行遍历 A–G，也不批准无条件延长训练。

| E 实验结果 | 机制判断 | 下一步 |
|---|---|---|
| 角度升、速度升、竞技 PASS | 主假说获支持 | 撤除奖励验证及 H/F 泛化 |
| 角度升到 28–29° 后停滞 | 饱和可能成为新瓶颈 | 单独启动 A |
| 角度不升，观测可辨识 | 当前步态或优化路径受限 | 转 C，替换有针对性的 warm init |
| 角度不升，观测难辨识 | 部分可观测性可能绑定 | 重开观测约束研究，不擅自修改 actor |
| 角度升，但速度不升 | 简化平衡模型解释不足 | 转 G 动力学分析 |
| 角度升、速度升，但竞技 FAIL | 发射损失或稳定性抵消 | 分解第一圈各阶段 |
| 达到高角度但 DNF 增加 | 高角度可达、不可稳健维持 | 优先研究接触控制 |
| 课程奖励撤除后恢复 25° | 新策略未形成自维持机制 | 不冻结，不提交 |

### 阶段一训练预算建议

考虑到 M1 Max 上 MLX learner 的串行训练约束，不建议一开始展开大规模多参数网格。

| 工作包 | 建议预算 |
|---|---:|
| P0：复现、状态干预与奖励标定 | 不启动正式训练 |
| CTRL：原始配置续训 | 60 min |
| EXP-E：课程实验 | 60 min |
| 匹配的撤除奖励与保持验证 | 双组各最多 30 min，条件触发 |
| 单轮训练预算上限 | 合计 180 min |

训练时间只是资源上限；正式比较还应记录实际环境步数与 learner updates，尽可能采用匹配更新预算。

单个 CTRL/EXP 训练配对足以进行第一轮候选筛选，但 32 个 eval seed 的 CI 不包含训练随机性的影响。若要宣称训练方法具有可复现优势，还需要独立训练重复。

---

## 十一、阶段一正式裁决

<card gap={2}>
  <row>
    <title size="lg">WHEEL-ANGLE / PHASE-1</title>
    <spacer/>
    <badge color="warning">有条件批准</badge>
  </row>
  <divider/>
  {#each [{k:"主研究方向",v:"E — Target-Angle Curriculum"},{k:"辅助机制研究",v:"G — Contact / COM / Gait diagnostics"},{k:"前置可达性诊断",v:"APPROVED"},{k:"离线观测可辨识性检查",v:"APPROVED"},{k:"13° 防跌奖励",v:"REJECTED"},{k:"解饱和及 PPO 调参",v:"DEFERRED"},{k:"Actor 输入变更",v:"BLOCKED"},{k:"正式榜单提交",v:"BLOCKED"},{k:"五维最终评分",v:"NOT IN SCOPE"}] as item}
    <row align="start">
      <box flex={1}><text size="sm">{item.k}</text></box>
      <box flex={1}><text size="sm" weight="medium">{item.v}</text></box>
    </row>
  {/each}
</card>

正式启动 EXP-E 之前，需要闭合四个前置条件：

- **P0-01：** 确认轮缘角定义、物理模型残差、metric 的逐步奖励语义。
- **P0-02：** 完成高角度状态可维持性诊断，或明确披露其不可实施原因。
- **P0-03：** 冻结课程奖励标定、晋级规则、训练预算和 checkpoint 选择规则。
- **P0-04：** 冻结配对评估及新增机制门禁，保证 S/H/F 不参与反复调参。

本阶段依据任务书中的数值和文字证据完成独立推理及数学复核，未收到可独立检查的原始轨迹文件、源码或图像附件，因此不将申报的测量值视为我方独立复测结果。新增的课程参数、机制门槛及训练预算均属于建议性预注册设计，并非既有冻结事实。

**最终阶段一判断：下一轮不要再研究如何让鸭子在 25° 的稳定步态上跑得更卖力，而要验证它能否形成一个约 30° 的、撤除辅助奖励后仍可维持的全新稳定运动状态。**

这才是本战役与历史 reward 重加权实验的实质区别。
