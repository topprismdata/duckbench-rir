# P0 评审裁决归档 — GPT θ 会话 (conversation 6b16de93-369c-83e9-a5da-fc66c5b38c9e)

- 捕获: 2026-12-08（compaction 前捕获；原始来源 /tmp/gpt-p0-verdict-raw.md，易失，此为权威副本）
- VERDICT: APPROVE_WITH_CONDITIONS | REVIEWED_VERSION: v0.2.3-draft | TARGET_FREEZE_VERSION: v0.2.4
- 事故登记: compaction 后执行方曾向同一会话重复投递 P0 brief（不可撤回）。本归档之后该会话的任何新回复均为重复评审，不得取代本裁决。



########## REPLY 1/2 (id 4e1edb6e-72c4-4c52-aebd-9d53718c5aac, len 20160) ##########

# Wheel θ-curriculum · P0 v0.2.3 预注册评审裁决

<card gap={3}>
  <row align="center">
    <badge color="warning">APPROVE_WITH_CONDITIONS</badge>
    <spacer/>
    <caption>r37 · P0 发射门</caption>
  </row>
  <title size="xl">E0 有条件放行</title>
  §8.1 / §8.2 新证据支持继续 E 路线，无须重开阶段一候选选择。但预注册文件存在几项必须在发射前消除的操作化歧义。
  <divider/>
  <row><text>主刀 E：θ-curriculum</text><spacer/><badge color="success">PASS</badge></row>
  <row><text>高角工作点迁移假说</text><spacer/><badge color="success">SUPPORTED</badge></row>
  <row><text>G0–G3 门禁主体</text><spacer/><badge color="success">PASS</badge></row>
  <row><text>λ 与 curriculum 调度协议</text><spacer/><badge color="warning">AMEND</badge></row>
  <row><text>种子与预算治理</text><spacer/><badge color="warning">AMEND</badge></row>
  <row><text>E0 立即发射</text><spacer/><badge color="warning">CONDITIONAL</badge></row>
</card>

建议完成下述限定整改后，将 `P0-FREEZE.md` 冻结为 **v0.2.4**，即可发射 E0，无须再进行完整一轮方案评审。

本次不要求增加训练候选、不要求修改 actor、不要求调整 PPO，也不要求重复已完成的两个 probe。

## 一、G0–G3 门禁逐项裁决

### G0：实现正确性 — CONDITIONAL PASS

现有四项自检正确，但尚不足以完整覆盖阶段一要求。

| 检查项 | 裁决 |
|---|---|
| λ=0 逐字节等价 | PASS（据自检） |
| θ 使用 census 原列 | PASS（据自检） |
| 惩罚单侧、有界 | PASS |
| 按环境步数对齐 | PASS |
| actor 输入及架构不变 | 须显式登记 |
| 物理参数、终止条件、计分不变 | 须显式登记 |
| g(t) 精确函数与时间单位 | 须冻结 |
| λ/θ* 调度完整定义 | 须冻结 |
| checkpoint 选择函数 | 须冻结 |

特别注意：**λ=0 的等价性证明的是零塑形条件下实现未改变，并不自动证明 λ>0 时塑形方向、门控与单位正确。**

建议增加一个不需要训练的解析测试：

| θ* | 实际 θ | 归一化惩罚（g=1） |
|---:|---:|---:|
| 30.5° | 30.5° | 0 |
| 30.5° | 32° | 0 |
| 30.5° | 29° | 0.09 |
| 30.5° | 27.5° | 0.36 |
| 30.5° | 25.5° | 1.00 |
| 30.5° | 24.9° | 1.00 |

实际惩罚为表中数值乘以 −λ。

这张测试表还暴露了一个重要的设计风险，见第三节。

### G1：机制门 — PASS，需澄清统计定义

| 指标 | 冻结门槛 | 裁决 |
|---|---:|---|
| 配对稳态角增益 | ≥3° | 保留 |
| 配对轮缘速度增益 | ≥0.070 m/s | 保留 |
| 工作区进入 | 27–28° | 保留最低目标语义 |
| washout 增益保留率 | ≥70% | 保留 |

0.070 m/s 门槛是合理的：按照原平衡模型，25° 附近每提高 1°，理论速度约增加 0.0286 m/s。提高 3° 对应约 0.085 m/s 的理想速度增益，0.070 m/s 允许一定接触与动态损失。

但必须补充三项定义：

- G1 使用预注册的共同完成种子集合进行配对分析，同时报告全部种子的 DNF，不得重新筛选 FAST。
- 27–28° 是最低工作区目标，不是上限；达到 29–31° 不得被判失败。
- washout 保留率必须相对于匹配训练步数的 E0 checkpoint 计算，避免对照自身随训练漂移造成误判。

建议将保留率精确定义为：

\[
\rho_\theta=
\frac{\bar\theta_{E2}-\bar\theta_{E0,N_2}}
{\bar\theta_{E1}-\bar\theta_{E0,N_1}}
\]

其中 \(N_1,N_2\) 分别是 E1 与 E2 的累计环境步数。

只有分母已达到 G1 的 +3° 门槛时，才赋予 70% 保留率正式判定资格。

### G2：冻结比赛门 — PASS

完全接受：

\[
\bar\Delta\leq-0.084\ \mathrm{s}
\]

\[
CI_{95\%,upper}<0
\]

S=8–39 全部 32 个种子配对，DNF=15 s，best-16 单报。

不修改原冻结阈值，不重新选择 CI 算法，不用 TS 的成绩替代 S 门禁。

**G2 是比赛有效性门，G1 是机制归因门，两者不可相互替代。**

### G3：泛化门 — CONDITIONAL PASS

H → F → TS 的顺序可以保留。

但应明确 G3 的实际通过标准，以及 H FAIL 时是否停止访问 F。仅冻结测试顺序而没有冻结判定规则，仍然存在事后解释空间。

如果 F 是最终保留池，则 F 的结果不得用于调整候选、奖励系数或者 checkpoint 后再次宣称为独立确认。

---

## 二、§8 新证据裁决：是否足以支持 E0 发射？

### 2.1 §8.1 高角 probe — 接受，证据等级升级

<card gap={2}>
  <title>冻结策略的高角工作点捕获实验</title>
  <svg viewBox="0 0 340 195" width="100%">
    {#each [24,26,28,30,32] as a}
      <line x1="43" x2="323" y1={160-(a-24)*16} y2={160-(a-24)*16} stroke="currentColor" opacity=".12" strokeDasharray="3 3"/>
      <text x="35" y={164-(a-24)*16} fontSize="10" textAnchor="end" fill="currentColor">{a}°</text>
    {/each}
    <rect x="43" y="128" width="280" height="32" fill="#8493A7" opacity=".16"/>
    <path d="M55 112 C100 112 150 142 275 149" stroke="#64748B" strokeWidth="2" fill="none"/>
    <path d="M55 80 C100 80 150 144 275 149" stroke="#64748B" strokeWidth="2" fill="none"/>
    <path d="M55 56 C100 56 150 143 275 149" stroke="#258779" strokeWidth="2.5" fill="none"/>
    <circle cx="55" cy="112" r="4" fill="#64748B"/>
    <circle cx="55" cy="80" r="4" fill="#64748B"/>
    <circle cx="55" cy="56" r="4" fill="#258779"/>
    <circle cx="275" cy="149" r="5" fill="#64748B"/>
    <text x="65" y="49" fontSize="11" fill="currentColor">30.5°</text>
    <text x="65" y="74" fontSize="11" fill="currentColor">29°</text>
    <text x="65" y="106" fontSize="11" fill="currentColor">27°</text>
    <text x="268" y="119" fontSize="11" textAnchor="end" fill="currentColor">自然工作区</text>
    <text x="280" y="173" fontSize="11" textAnchor="middle" fill="currentColor">p50=24.64°</text>
    <text x="48" y="190" fontSize="10" fill="currentColor">高角初始化</text>
    <text x="320" y="190" fontSize="10" textAnchor="end" fill="currentColor">重新捕获</text>
  </svg>
  <caption>根据送审 probe 起点和捕获结果绘制的机制示意，不是实际时间序列。</caption>
  <grid columns={2}>
    <grid-item>
      <caption>测试 episodes</caption>
      <title size="2xl">8</title>
    </grid-item>
    <grid-item>
      <caption>状态保真误差</caption>
      <title size="2xl">0.0</title>
    </grid-item>
    <grid-item>
      <caption>高角保持</caption>
      <title size="lg" color="danger">FAIL</title>
    </grid-item>
    <grid-item>
      <caption>自然捕获角 p50</caption>
      <title size="2xl">24.64°</title>
    </grid-item>
  </grid>
</card>

这是阶段一之后最有价值的新证据。

此前我们只知道 policy 自然运行时停在约 25°，不能区分：

- 不具备爬升能力；
- 可以保持高角，但无法主动进入；
- 即使进入高角，也无法维持。

§8.1 排除了第二种解释在已测试条件下的成立：**当前冻结策略在被置于更高角度后，并不会自然保持该工作点，而是返回原有工作区。**

这意味着下一轮不能只解决 launch 或瞬时爬升问题，还必须改变闭环维持行为。

不过，我要求限制以下两处结论措辞：

| 原措辞 | 建议归档措辞 |
|---|---|
| 控制缺失证实 | 当前冻结策略的高角保持能力缺失已得到实验证据 |
| 25–26° 吸引子证实 | 在已测试扰动条件下存在返回约25°工作区的吸引行为 |

8 条轨迹不足以证明完整动力系统的吸引域，也不能证明其他可学习策略不存在高角稳定解。

此外，bit-exact 保真门只能证明对应复现条件下的状态一致性，仍需确认高角干预没有引入异常接触穿透、非物理速度或不协调的步态相位。

这些是证据边界，不构成要求重新运行 probe 的理由。

**§8.1 裁决：ACCEPTED_WITH_SCOPE。**

### 2.2 §8.2 可观测性 probe — 接受，目标区 1.692° 不阻断发射

<card gap={3}>
  <title>θ 可观测性：留出种子 MAE</title>
  <caption>单位：度，越低越好</caption>
  {#each [{name:"P1 · 单帧",all:1.277,target:1.692},{name:"P2 · 近5帧",all:1.119,target:1.383},{name:"P3 · 近20帧",all:1.026,target:1.215},{name:"P4 · 时间基线",all:4.840,target:7.050}] as p}
    <box gap={1}>
      **{p.name}**
      <row align="center">
        <box width="45px"><caption>总体</caption></box>
        <box flex={1} height={15} radius="sm" background="#88888815">
          <box height={15} radius="sm" background="#8493A7" width={`${p.all/8*100}%`}/>
        </box>
        <box width="52px"><text size="sm" textAlign="end" tabularNums={true}>{p.all.toFixed(3)}</text></box>
      </row>
      <row align="center">
        <box width="45px"><caption>目标区</caption></box>
        <box flex={1} height={15} radius="sm" background="#88888815">
          <box height={15} radius="sm" background="#258779" width={`${p.target/8*100}%`}/>
        </box>
        <box width="52px"><text size="sm" textAlign="end" tabularNums={true}>{p.target.toFixed(3)}</text></box>
      </row>
    </box>
  {/each}
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>单帧相对时间基线 · 总体</caption>
      <title size="xl">−73.6%</title>
    </grid-item>
    <grid-item>
      <caption>单帧相对时间基线 · 目标区</caption>
      <title size="xl">−76.0%</title>
    </grid-item>
  </grid>
</card>

#### 1.692° 是否构成风险？

**构成有限风险，但不是发射阻断项。**

阶段一的 1.5° 是诊断参考阈值，不是冻结的比赛门禁。P1 总体 MAE=1.277° 已满足该参考值，而目标区 1.692° 仅高出参考值 0.192°。

结合时间基线在目标区高达 7.050° 的误差，足以支持现有观测包含可用于预测 θ 的信息。

但是仍有三个不能忽视的限制：

| 限制 | 影响 |
|---|---|
| 目标区仅128 ticks | 相邻帧相关，不能视为128个独立样本 |
| 数据来自冻结 policy | 未验证新策略迁移后观测映射仍然有效 |
| Probe 网络拥有独立训练能力 | 不能证明实际 actor 已经提取和利用相同信息 |

此外，1.5° 的 curriculum 阶段间距与目标区单帧 MAE=1.692° 接近。这提示精细目标跟踪可能存在困难，但新增奖励并不要求 actor 显式估计每个目标角，因此不构成先验不可行性。

建议从已有 probe 产物补报目标区覆盖的独立 seed 数、误差 P90、signed bias，以及实际 θ 区间。如果未做特征消融，也不能将信息来源确定归因于 grav+proprio。

不必为此重训 probe。

#### 可观测性结论的正确升级

| 假说 | 更新后状态 |
|---|---|
| 现有 obs 完全不包含 θ 信息 | CONTRADICTED |
| 现有 obs 可预测 θ | EMPIRICALLY_SUPPORTED |
| 目标区不存在任何观测混叠 | NOT_PROVEN |
| 实际 actor 已有效利用 θ 信息 | UNVERIFIED |
| 必须增加 θ 输入才能获得突破 | NOT_SUPPORTED |

**§8.2 裁决：PASS_WITH_LIMITATIONS。**

---

### 2.3 两项 probe 合并裁决

<box border radius="lg" padding={3} gap={2}>
  <grid columns={2} gap={2}>
    <grid-item>
      <box border radius="md" padding={3}>
        <badge color="success">§8.1</badge>
        **控制证据**

        高角初始化后，冻结策略返回约25°工作区。

        <caption>现有高角保持能力不足</caption>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={3}>
        <badge color="success">§8.2</badge>
        **感知证据**

        单帧观测即可预测 θ，总体 MAE 1.277°。

        <caption>观测信息并非完全缺失</caption>
      </box>
    </grid-item>
  </grid>
  <row justify="center"><icon name="arrow-down" size="lg" color="secondary"/></row>
  <box border radius="md" padding={3} align="center">
    **优先验证控制策略与优化路径**

    E：渐进式 θ-curriculum
  </box>
  <row justify="center"><icon name="arrow-down" size="lg" color="secondary"/></row>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **保持原 actor 输入，不改 PPO**

    <caption>验证高角策略能否学得、能否维持、能否产生比赛收益</caption>
  </box>
</box>

两项证据共同强化了选择 E 的合理性，但还不能唯一识别根因。

E 是否能够成功，仍然取决于 actor 表达能力、状态访问分布、奖励塑形强度、步态稳定性以及 PPO 的学习能力。

我不批准把“控制/优化是优先嫌疑”升级成“已经排除全部感知瓶颈”。

---

## 三、λ 协议 — 本轮最重要的技术整改

### 3.1 λ=0.9913 的标定原则接受

按照原裁决，目标角 30.5° 下，新增惩罚平均绝对值占原 rim+angle 奖励的 5%。

标定种子与测试池分离、脚本和产物有 SHA256 登记，原则正确。

但没有收到标定原始产物，无法独立复算 0.9913。

**接受其标定方法；数值暂列 REPORTED_MEASUREMENT。**

### 3.2 发现关键风险：目标角越高，原工作区越可能落入惩罚平坦区

当前公式为：

\[
p(\theta)=\min\left[
\left(\frac{[\theta^*-\theta]_+}{5^\circ}\right)^2,1
\right]
\]

在现有工作点 θ=24.9° 时：

| θ* | 短缺角 | 归一化惩罚 | 局部奖励梯度 |
|---:|---:|---:|---|
| 26° | 1.1° | 0.0484 | 有 |
| 27.5° | 2.6° | 0.2704 | 有 |
| 29° | 4.1° | 0.6724 | 有 |
| 30.5° | 5.6° | 1.0000 | **零** |

{@body const [target,setTarget]=DIL.useState("30.5")}
{@body const [actual,setActual]=DIL.useState(24.9)}
{@body const shortfall=Math.max(0,Number(target)-actual)}
{@body const penalty=Math.min(1,(shortfall/5)**2)}
<card gap={3}>
  <title>Curriculum 塑形有效区检查</title>
  <segmented-control size="md" value={target} onChange={setTarget} options={[{"label":"26°","value":"26"},{"label":"27.5°","value":"27.5"},{"label":"29°","value":"29"},{"label":"30.5°","value":"30.5"}]}/>
  <svg viewBox="0 0 340 192" width="100%">
    <rect x="38" y="25" width={Math.max(0,(Number(target)-5-20)*19)} height="126" fill="#D97706" opacity=".10"/>
    {#each [0,.25,.5,.75,1] as y}
      <line x1="38" x2="323" y1={151-y*126} y2={151-y*126} stroke="currentColor" opacity=".12"/>
      <text x="30" y={155-y*126} fontSize="10" textAnchor="end" fill="currentColor">{y.toFixed(2)}</text>
    {/each}
    {#each [20,23,26,29,32,35] as a}
      <text x={38+(a-20)*19} y="168" fontSize="10" textAnchor="middle" fill="currentColor">{a}°</text>
    {/each}
    <path d="M38 25 V151 H323" fill="none" stroke="currentColor" opacity=".5"/>
    <path d={Array.from({length:151},(_,i)=>{const a=20+i*.1;const p=Math.min(1,(Math.max(0,Number(target)-a)/5)**2);return `${i===0?'M':'L'}${38+(a-20)*19} ${151-p*126}`}).join(' ')} stroke="#258779" strokeWidth="2.5" fill="none"/>
    <line x1={38+(actual-20)*19} x2={38+(actual-20)*19} y1="25" y2="151" stroke="#64748B" strokeDasharray="4 3"/>
    <circle cx={38+(actual-20)*19} cy={151-penalty*126} r="5" fill="#258779" stroke="white" strokeWidth="1"/>
    <text x="180" y="187" fontSize="10" textAnchor="middle" fill="currentColor">实际轮缘角 θ</text>
    <text x="45" y="15" fontSize="10" fill="currentColor">归一化惩罚</text>
  </svg>
  <row>
    <label>实际轮缘角</label>
    <spacer/>
    **{actual.toFixed(1)}°**
  </row>
  <slider min={20} max={35} step={.1} value={actual} onChange={setActual}/>
  <grid columns={2}>
    <grid-item>
      <caption>归一化惩罚</caption>
      <title size="xl">{penalty.toFixed(4)}</title>
    </grid-item>
    <grid-item>
      <caption>局部塑形状态</caption>
      {#if shortfall>=5}
        <text color="warning" weight="medium">饱和 / 边界</text>
      {:else if shortfall<=0}
        <text color="secondary" weight="medium">已达目标</text>
      {:else}
        <text color="success" weight="medium">有效梯度区</text>
      {/if}
    </grid-item>
  </grid>
  <caption>不含 g(t) 与 λ。即时奖励平坦不等于 PPO 全局策略梯度必然为零。</caption>
</card>

这恰好说明采用 curriculum 而不是直接指定 30.5° 的必要性。

如果前几个阶段没能推动工作点迁移，直接进入最后阶段，那么原工作区可能陷入新的塑形饱和区。

这会复制此前 reward shaping 遇到的问题。

**处理方式：保留公式，不改阈值；增加饱和占比诊断及阶段失败分流。**

每次阶段评估记录：

\[
f_{\rm sat}=
P(\theta\leq\theta^*-5^\circ\mid g(t)>0)
\]

以及：

\[
f_{\rm active}=
P(\theta^*-5^\circ<\theta<\theta^*\mid g(t)>0)
\]

两项用于诊断，必须预先确定采样窗口，不作为临时增加的比赛门槛。

若前一阶段没有实现可测量的工作点迁移，不得事后随意提高 λ 或延长该阶段。

### 3.3 λ 单调调度存在语义与数值缺口

你写的是：

> λ 随 θ* 单调递减（30.5° ≥ 29° ≥ 27.5° ≥ 26°）。

这里至少有两种解释：

- 随目标角升高，λ 升高；
- 随目标角升高，λ 降低。

括号中的不等式只列出了角度大小，并没有定义 λ 的大小关系。

阶段一原裁决实际上是：在 30.5° 下标定 λ 一次，然后冻结 λ。没有要求各阶段分别重新标定。

**我的首选整改是各阶段使用同一个 λ=0.9913，只在 washout 阶段衰减。**

| 阶段 | θ* | 建议 λ |
|---|---:|---:|
| E1-a | 26° | 0.9913 |
| E1-b | 27.5° | 0.9913 |
| E1-c | 29° | 0.9913 |
| E1-d | 30.5° | 0.9913 |
| E2 | 30.5° | 0.9913 → 0 |

这样做能够避免同时改变目标角与奖励权重造成额外混杂。

如果执行方已经完成四个阶段各自独立的 λ 标定，也可以保留，但必须登记四个确切数值及计算规则，并声明实验对象是联合调度，而不是纯 θ* curriculum。

在没有上述补充之前，λ 协议不应签字冻结。

---

## 四、种子治理与训练预算

### 4.1 种子治理 — 基本正确

| 种子池 | 用途 | 裁决 |
|---|---|---|
| 741 | 训练及离线标定命名空间 | 条件接受 |
| TS 100–115 | 开发与候选选择 | ACCEPT |
| S 8–39 | 冻结 G2 | ACCEPT |
| H 128–191 | 泛化确认 | ACCEPT |
| F 256–319 | 最终保留 | ACCEPT |

需要两处澄清。

第一，训练 seed 741 与环境 episode seed 是不同概念。显式 `--seed 741` 不自动保证实际训练环境不会访问 S/H/F 中的整数种子。应检查训练环境的 RNG 派生规则与各池隔离规则。

第二，TS 已经定义为开发池，所以 G3 最后再次测试 TS 只能视为回归检查，不能作为独立泛化证据。

单一训练随机种子适合当前低成本探索，但最终只能支持“在 seed 741 的训练路径上得到该结果”，不能证明 curriculum 方法对训练初始化具有普遍稳健性。

本轮不要求增加第二个训练 seed。

### 4.2 预算协议 — 必须整改累计步数歧义

这是发射前另一项硬性整改。

你写的是：

> E0/E1/E2 各60min，按环境步数对齐。

如果 E2 是 E1 之后额外60分钟的 washout，则 E2 累计训练120分钟，而 E0 只有60分钟，两组不再是等预算对照。

阶段一原裁决是 **E0 对照与 E1+E2 完整实验链各60分钟等效环境步数**。

建议保持原裁决，不扩大预算。

<card gap={3}>
  <title>推荐冻结预算分配</title>
  <caption>N = 60分钟等效训练环境交互步数</caption>
  <text weight="medium" size="sm">E0 · 对照链</text>
  <box direction="row" height={34} radius="md" clip={true} gap={0}>
    <box background="#64748B" width="100%" align="center" justify="center">
      <text color="#FFFFFF" size="sm">原始 reward · N</text>
    </box>
  </box>
  <text weight="medium" size="sm">E1 + E2 · 实验链</text>
  <box direction="row" height={34} radius="md" clip={true} gap={0}>
    {#each ["26°","27.5°","29°","30.5°"] as t,i}
      <box width="20%" background={["#497F7A","#347D72","#247768","#166B5B"][i]} align="center" justify="center">
        <text size="xs" color="#FFFFFF">{t}</text>
      </box>
    {/each}
    <box width="20%" background="#64748B" align="center" justify="center">
      <text size="xs" color="#FFFFFF">Washout</text>
    </box>
  </box>
  <row justify="between">
    <caption>0</caption><caption>0.2N</caption><caption>0.4N</caption><caption>0.6N</caption><caption>0.8N</caption><caption>N</caption>
  </row>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>完整实验总预算</caption>
      <title size="xl">2N</title>
    </grid-item>
    <grid-item>
      <caption>E0/E2 最终累计步数</caption>
      <title size="xl">1:1</title>
    </grid-item>
  </grid>
</card>

E0 在 0.2N、0.4N、0.6N、0.8N、N 保留对应 checkpoint。E1 在 0.8N 完成目标角训练，E2 在剩余 0.2N 内完成 λ 衰减及 λ=0 的保持训练。

建议将最后 0.2N 进一步明确为：

- 0.8N–0.9N：λ 线性衰减至零。
- 0.9N–N：完全使用原始 reward 继续训练。

这样能够区分真正的 washout 与仅在最终一步将 λ 设置为零。

若执行方坚持 E1 60分钟、E2 额外60分钟，则 E0 也必须累计120分钟等效步数，并作为预算变更显式登记。我不推荐第一次实验采用这个版本。

### 4.3 A 120min / B 180min — 不在本次发射授权范围

A 是条件备份，可保留预算上限，但不是已批准的执行任务。

尤其 B 的命名必须澄清：

- 如果 B 指原13° floor，维持 REJECTED。
- 如果 B 指27–30° hold，阶段一裁决为 UNTESTED，而不是已证伪。
- 如果 B 是另外一个后续实验包，则须有独立的定义及触发条件。

本次只授权 E0，不授权启动 A 或 B。

### 4.4 Checkpoint 选择 — 必须冻结选择口径

`select-best` 禁止 `last.pt`，本身不能防止 cherry-pick。

需要明确区分：

| 用途 | checkpoint 选择方式 |
|---|---|
| 主机制分析 | 固定累计环境步数 checkpoint |
| E2 washout 保持率 | 固定累计环境步数 checkpoint |
| 开发候选选择 | 预先冻结的 TS 选择规则 |
| G2 比赛门 | 进入 S 前已冻结的唯一候选及对应参照 |

特别要明确 G2 的主参照究竟是 E0 匹配步数 checkpoint，还是历史冻结 baseline。

建议同时报告：

- E2 vs E0：识别 curriculum 的训练干预收益。
- E2 vs 冻结历史 baseline：识别实际战役突破。

不得在看到 S 的结果后选择较容易通过的参照。

---

## 五、四条保留意见的证据等级更新

| 保留意见 | 阶段一 | 本轮裁决 |
|---|---|---|
| 平衡角是唯一根因 | NOT_PROVEN | **维持** |
| policy 爬不上去 | NOT_PROVEN | **拆分后部分升级** |
| 所有重加权均无效 | OVERCLAIM | **维持** |
| actor 对 θ 失明 | UNVERIFIED | **部分否定** |

具体归档如下。

**R1 — 平衡角唯一根因：NOT_PROVEN**

§8 没有对 θ 变化导致的实际轮速收益进行独立干预识别，因此不能升级唯一因果解释。

**R2 — Policy 爬不上去：拆分。**

- 主动到达高角：NOT_PROVEN。
- 已测试条件下保持高角：EMPIRICALLY_FAILED。
- 存在约25°的返回行为：EMPIRICALLY_SUPPORTED。
- PPO 局部最优为直接根因：PLAUSIBLE。

**R3 — 所有重加权均无效：OVERCLAIM。**

维持原裁决。现有数据只否定已测试配置的明确突破能力。E 本身也是一种新的奖励塑形方法，不能逻辑上同时宣称所有奖励塑形已死。

**R4 — Actor 失明：部分否定。**

完全信息缺失假说已受到反证；现有 obs 中存在 θ 的预测信息已得到经验支持。但实际 actor 对信息的利用程度以及迁移后观测混叠仍未验证。

---

## 六、E0 发射前最终整改清单

以下是发射前限定整改项，不要求开展新的训练实验。

{@body const tasks=[["P0-01","冻结 λ 调度","各阶段固定0.9913，或登记完整四阶段确切系数。"],["P0-02","冻结 g(t) 与实现契约","时间单位、门控函数、actor/物理/终止/计分不变；补解析测试。"],["P0-03","消除累计预算歧义","E0=N，E1+E2=N；明确各阶段及washout的整数环境步数。"],["P0-04","冻结 checkpoint 与 G2 参照","固定步数机制分析；开发选择规则与历史baseline分别登记。"],["P0-05","补全 G1/G3 判定语义","共同完成集合、DNF披露、保持率分母、泛化通过条件及停止规则。"],["P0-06","种子隔离确认","明确训练随机种子与环境episode seed的派生及隔离规则。"]]}
{@body const [done,setDone]=DIL.useState([false,false,false,false,false,false])}
<card gap={3}>
  <row align="center">
    <title>v0.2.4 发射核对表</title>
    <spacer/>
    <caption>{done.filter(Boolean).length}/6</caption>
  </row>
  <box height={6} background="surface-tertiary" radius="full">
    <box height={6} background="#258779" radius="full" width={`${done.filter(Boolean).length/6*100}%`}/>
  </box>
  {#each tasks as task,i}
    <checkbox checked={done[i]} onChange={v=>setDone(old=>old.map((x,j)=>j===i?v:x))}>
      **{task[0]} · {task[1]}**

      <caption>{task[2]}</caption>
    </checkbox>
  {/each}
  <divider/>
  <row>
    {#if done.every(Boolean)}
      <badge color="success">核对完成</badge>
    {:else}
      <badge color="warning">整改待核对</badge>
    {/if}
    <spacer/>
    <button size="sm" color="secondary" variant="outline" onClick={()=>GenUI.copy(tasks.map((t,i)=>`${done[i]?"PASS":"PENDING"} | ${t.join(" | ")}`).join("\n"))}>复制核对结果</button>
  </row>
  <caption>此清单用于执行方自检，勾选不代表自动完成源码或产物的独立验证。</caption>
</card>

---

## 七、正式裁决归档

<card gap={2}>
  <row>
    <title>Authorization Matrix</title>
    <spacer/>
    <badge color="warning">CONDITIONAL</badge>
  </row>
  <table>
    <table-row><table-cell>P0 v0.2.3-draft</table-cell><table-cell><badge color="warning">AMEND</badge></table-cell></table-row>
    <table-row><table-cell>§8.1 高角 probe</table-cell><table-cell><badge color="success">ACCEPTED</badge></table-cell></table-row>
    <table-row><table-cell>§8.2 可观测性 probe</table-cell><table-cell><badge color="success">ACCEPTED</badge></table-cell></table-row>
    <table-row><table-cell>主刀 E 路线</table-cell><table-cell><badge color="success">APPROVED</badge></table-cell></table-row>
    <table-row><table-cell>E0 发射</table-cell><table-cell><badge color="warning">AFTER_AMEND</badge></table-cell></table-row>
    <table-row><table-cell>E1/E2 发射</table-cell><table-cell><badge>DEFERRED</badge></table-cell></table-row>
    <table-row><table-cell>A/B 备份实验</table-cell><table-cell><badge>NOT_AUTHORIZED</badge></table-cell></table-row>
    <table-row><table-cell>Actor/PPO 修改</table-cell><table-cell><badge color="danger">BLOCKED</badge></table-cell></table-row>
    <table-row><table-cell>榜单提交</table-cell><table-cell><badge color="danger">BLOCKED</badge></table-cell></table-row>
  </table>
</card>

可直接写入评审归档：

<WritingBlock id="37204" variant="standard">**P0 REVIEW VERDICT — r37_wheel_theta**

VERDICT: APPROVE_WITH_CONDITIONS  
REVIEWED_VERSION: v0.2.3-draft  
TARGET_FREEZE_VERSION: v0.2.4  
PRIMARY_INTERVENTION: E — θ-curriculum

§8.1 and §8.2 provide sufficient empirical support for prioritizing policy-control and optimization mechanisms without modifying actor inputs. Neither probe establishes exclusive causality or eliminates all observation-aliasing risks.

The original G2 threshold remains unchanged: S=8–39, all 32 paired seeds, DNF=15s, mean Δ≤−0.084s, and 95% CI upper bound<0.

Before E0 launch, resolve P0-01 through P0-06: exact λ schedule, implementation contract, cumulative step-budget parity, checkpoint/reference selection, gate semantics, and seed isolation.

No additional probe execution is required for E0 authorization.

E0 is authorized upon documented completion of these amendments and successful preflight verification. E1/E2 remain deferred pending E0 acceptance. A/B execution, actor modifications, PPO tuning, unrestricted extended training, and leaderboard submission are not authorized by this review.

CAUSAL_STATUS: OPEN  
FINAL_FIVE_DIMENSION_SCORE: NOT_ISSUED</WritingBlock>

**评审边界：**本轮依据你提供的预注册摘要与 probe 汇总数据，未独立读取 P0-FREEZE.md 原件、标定脚本、SHA256 产物或原始轨迹。新增的预算细分、固定 λ 建议以及饱和占比诊断均为本轮明确提出的设计决定，不是既有实测结果。

**最终裁决：不重开主刀选择，不重跑 probe，不扩大实验范围。完成六项限定整改并冻结 v0.2.4 后，GO E0。**

########## REPLY 2/2 (id 827f1c57-8d74-4466-8f4f-c5f03c126416, len 17545) ##########

---

## 二、§8 新证据裁决：是否足以支持 E0 发射？

### 2.1 §8.1 高角 probe — 接受，证据等级升级

<card gap={2}>
  <title>冻结策略的高角工作点捕获实验</title>
  <svg viewBox="0 0 340 195" width="100%">
    {#each [24,26,28,30,32] as a}
      <line x1="43" x2="323" y1={160-(a-24)*16} y2={160-(a-24)*16} stroke="currentColor" opacity=".12" strokeDasharray="3 3"/>
      <text x="35" y={164-(a-24)*16} fontSize="10" textAnchor="end" fill="currentColor">{a}°</text>
    {/each}
    <rect x="43" y="128" width="280" height="32" fill="#8493A7" opacity=".16"/>
    <path d="M55 112 C100 112 150 142 275 149" stroke="#64748B" strokeWidth="2" fill="none"/>
    <path d="M55 80 C100 80 150 144 275 149" stroke="#64748B" strokeWidth="2" fill="none"/>
    <path d="M55 56 C100 56 150 143 275 149" stroke="#258779" strokeWidth="2.5" fill="none"/>
    <circle cx="55" cy="112" r="4" fill="#64748B"/>
    <circle cx="55" cy="80" r="4" fill="#64748B"/>
    <circle cx="55" cy="56" r="4" fill="#258779"/>
    <circle cx="275" cy="149" r="5" fill="#64748B"/>
    <text x="65" y="49" fontSize="11" fill="currentColor">30.5°</text>
    <text x="65" y="74" fontSize="11" fill="currentColor">29°</text>
    <text x="65" y="106" fontSize="11" fill="currentColor">27°</text>
    <text x="268" y="119" fontSize="11" textAnchor="end" fill="currentColor">自然工作区</text>
    <text x="280" y="173" fontSize="11" textAnchor="middle" fill="currentColor">p50=24.64°</text>
    <text x="48" y="190" fontSize="10" fill="currentColor">高角初始化</text>
    <text x="320" y="190" fontSize="10" textAnchor="end" fill="currentColor">重新捕获</text>
  </svg>
  <caption>根据送审 probe 起点和捕获结果绘制的机制示意，不是实际时间序列。</caption>
  <grid columns={2}>
    <grid-item>
      <caption>测试 episodes</caption>
      <title size="2xl">8</title>
    </grid-item>
    <grid-item>
      <caption>状态保真误差</caption>
      <title size="2xl">0.0</title>
    </grid-item>
    <grid-item>
      <caption>高角保持</caption>
      <title size="lg" color="danger">FAIL</title>
    </grid-item>
    <grid-item>
      <caption>自然捕获角 p50</caption>
      <title size="2xl">24.64°</title>
    </grid-item>
  </grid>
</card>

这是阶段一之后最有价值的新证据。

此前我们只知道 policy 自然运行时停在约 25°，不能区分：

- 不具备爬升能力；
- 可以保持高角，但无法主动进入；
- 即使进入高角，也无法维持。

§8.1 排除了第二种解释在已测试条件下的成立：**当前冻结策略在被置于更高角度后，并不会自然保持该工作点，而是返回原有工作区。**

这意味着下一轮不能只解决 launch 或瞬时爬升问题，还必须改变闭环维持行为。

不过，我要求限制以下两处结论措辞：

| 原措辞 | 建议归档措辞 |
|---|---|
| 控制缺失证实 | 当前冻结策略的高角保持能力缺失已得到实验证据 |
| 25–26° 吸引子证实 | 在已测试扰动条件下存在返回约25°工作区的吸引行为 |

8 条轨迹不足以证明完整动力系统的吸引域，也不能证明其他可学习策略不存在高角稳定解。

此外，bit-exact 保真门只能证明对应复现条件下的状态一致性，仍需确认高角干预没有引入异常接触穿透、非物理速度或不协调的步态相位。

这些是证据边界，不构成要求重新运行 probe 的理由。

**§8.1 裁决：ACCEPTED_WITH_SCOPE。**

### 2.2 §8.2 可观测性 probe — 接受，目标区 1.692° 不阻断发射

<card gap={3}>
  <title>θ 可观测性：留出种子 MAE</title>
  <caption>单位：度，越低越好</caption>
  {#each [{name:"P1 · 单帧",all:1.277,target:1.692},{name:"P2 · 近5帧",all:1.119,target:1.383},{name:"P3 · 近20帧",all:1.026,target:1.215},{name:"P4 · 时间基线",all:4.840,target:7.050}] as p}
    <box gap={1}>
      **{p.name}**
      <row align="center">
        <box width="45px"><caption>总体</caption></box>
        <box flex={1} height={15} radius="sm" background="#88888815">
          <box height={15} radius="sm" background="#8493A7" width={`${p.all/8*100}%`}/>
        </box>
        <box width="52px"><text size="sm" textAlign="end" tabularNums={true}>{p.all.toFixed(3)}</text></box>
      </row>
      <row align="center">
        <box width="45px"><caption>目标区</caption></box>
        <box flex={1} height={15} radius="sm" background="#88888815">
          <box height={15} radius="sm" background="#258779" width={`${p.target/8*100}%`}/>
        </box>
        <box width="52px"><text size="sm" textAlign="end" tabularNums={true}>{p.target.toFixed(3)}</text></box>
      </row>
    </box>
  {/each}
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>单帧相对时间基线 · 总体</caption>
      <title size="xl">−73.6%</title>
    </grid-item>
    <grid-item>
      <caption>单帧相对时间基线 · 目标区</caption>
      <title size="xl">−76.0%</title>
    </grid-item>
  </grid>
</card>

#### 1.692° 是否构成风险？

**构成有限风险，但不是发射阻断项。**

阶段一的 1.5° 是诊断参考阈值，不是冻结的比赛门禁。P1 总体 MAE=1.277° 已满足该参考值，而目标区 1.692° 仅高出参考值 0.192°。

结合时间基线在目标区高达 7.050° 的误差，足以支持现有观测包含可用于预测 θ 的信息。

但是仍有三个不能忽视的限制：

| 限制 | 影响 |
|---|---|
| 目标区仅128 ticks | 相邻帧相关，不能视为128个独立样本 |
| 数据来自冻结 policy | 未验证新策略迁移后观测映射仍然有效 |
| Probe 网络拥有独立训练能力 | 不能证明实际 actor 已经提取和利用相同信息 |

此外，1.5° 的 curriculum 阶段间距与目标区单帧 MAE=1.692° 接近。这提示精细目标跟踪可能存在困难，但新增奖励并不要求 actor 显式估计每个目标角，因此不构成先验不可行性。

建议从已有 probe 产物补报目标区覆盖的独立 seed 数、误差 P90、signed bias，以及实际 θ 区间。如果未做特征消融，也不能将信息来源确定归因于 grav+proprio。

不必为此重训 probe。

#### 可观测性结论的正确升级

| 假说 | 更新后状态 |
|---|---|
| 现有 obs 完全不包含 θ 信息 | CONTRADICTED |
| 现有 obs 可预测 θ | EMPIRICALLY_SUPPORTED |
| 目标区不存在任何观测混叠 | NOT_PROVEN |
| 实际 actor 已有效利用 θ 信息 | UNVERIFIED |
| 必须增加 θ 输入才能获得突破 | NOT_SUPPORTED |

**§8.2 裁决：PASS_WITH_LIMITATIONS。**

---

### 2.3 两项 probe 合并裁决

<box border radius="lg" padding={3} gap={2}>
  <grid columns={2} gap={2}>
    <grid-item>
      <box border radius="md" padding={3}>
        <badge color="success">§8.1</badge>
        **控制证据**

        高角初始化后，冻结策略返回约25°工作区。

        <caption>现有高角保持能力不足</caption>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={3}>
        <badge color="success">§8.2</badge>
        **感知证据**

        单帧观测即可预测 θ，总体 MAE 1.277°。

        <caption>观测信息并非完全缺失</caption>
      </box>
    </grid-item>
  </grid>
  <row justify="center"><icon name="arrow-down" size="lg" color="secondary"/></row>
  <box border radius="md" padding={3} align="center">
    **优先验证控制策略与优化路径**

    E：渐进式 θ-curriculum
  </box>
  <row justify="center"><icon name="arrow-down" size="lg" color="secondary"/></row>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **保持原 actor 输入，不改 PPO**

    <caption>验证高角策略能否学得、能否维持、能否产生比赛收益</caption>
  </box>
</box>

两项证据共同强化了选择 E 的合理性，但还不能唯一识别根因。

E 是否能够成功，仍然取决于 actor 表达能力、状态访问分布、奖励塑形强度、步态稳定性以及 PPO 的学习能力。

我不批准把“控制/优化是优先嫌疑”升级成“已经排除全部感知瓶颈”。

---

## 三、λ 协议 — 本轮最重要的技术整改

### 3.1 λ=0.9913 的标定原则接受

按照原裁决，目标角 30.5° 下，新增惩罚平均绝对值占原 rim+angle 奖励的 5%。

标定种子与测试池分离、脚本和产物有 SHA256 登记，原则正确。

但没有收到标定原始产物，无法独立复算 0.9913。

**接受其标定方法；数值暂列 REPORTED_MEASUREMENT。**

### 3.2 发现关键风险：目标角越高，原工作区越可能落入惩罚平坦区

当前公式为：

\[
p(\theta)=\min\left[
\left(\frac{[\theta^*-\theta]_+}{5^\circ}\right)^2,1
\right]
\]

在现有工作点 θ=24.9° 时：

| θ* | 短缺角 | 归一化惩罚 | 局部奖励梯度 |
|---:|---:|---:|---|
| 26° | 1.1° | 0.0484 | 有 |
| 27.5° | 2.6° | 0.2704 | 有 |
| 29° | 4.1° | 0.6724 | 有 |
| 30.5° | 5.6° | 1.0000 | **零** |

{@body const [target,setTarget]=DIL.useState("30.5")}
{@body const [actual,setActual]=DIL.useState(24.9)}
{@body const shortfall=Math.max(0,Number(target)-actual)}
{@body const penalty=Math.min(1,(shortfall/5)**2)}
<card gap={3}>
  <title>Curriculum 塑形有效区检查</title>
  <segmented-control size="md" value={target} onChange={setTarget} options={[{"label":"26°","value":"26"},{"label":"27.5°","value":"27.5"},{"label":"29°","value":"29"},{"label":"30.5°","value":"30.5"}]}/>
  <svg viewBox="0 0 340 192" width="100%">
    <rect x="38" y="25" width={Math.max(0,(Number(target)-5-20)*19)} height="126" fill="#D97706" opacity=".10"/>
    {#each [0,.25,.5,.75,1] as y}
      <line x1="38" x2="323" y1={151-y*126} y2={151-y*126} stroke="currentColor" opacity=".12"/>
      <text x="30" y={155-y*126} fontSize="10" textAnchor="end" fill="currentColor">{y.toFixed(2)}</text>
    {/each}
    {#each [20,23,26,29,32,35] as a}
      <text x={38+(a-20)*19} y="168" fontSize="10" textAnchor="middle" fill="currentColor">{a}°</text>
    {/each}
    <path d="M38 25 V151 H323" fill="none" stroke="currentColor" opacity=".5"/>
    <path d={Array.from({length:151},(_,i)=>{const a=20+i*.1;const p=Math.min(1,(Math.max(0,Number(target)-a)/5)**2);return `${i===0?'M':'L'}${38+(a-20)*19} ${151-p*126}`}).join(' ')} stroke="#258779" strokeWidth="2.5" fill="none"/>
    <line x1={38+(actual-20)*19} x2={38+(actual-20)*19} y1="25" y2="151" stroke="#64748B" strokeDasharray="4 3"/>
    <circle cx={38+(actual-20)*19} cy={151-penalty*126} r="5" fill="#258779" stroke="white" strokeWidth="1"/>
    <text x="180" y="187" fontSize="10" textAnchor="middle" fill="currentColor">实际轮缘角 θ</text>
    <text x="45" y="15" fontSize="10" fill="currentColor">归一化惩罚</text>
  </svg>
  <row>
    <label>实际轮缘角</label>
    <spacer/>
    **{actual.toFixed(1)}°**
  </row>
  <slider min={20} max={35} step={.1} value={actual} onChange={setActual}/>
  <grid columns={2}>
    <grid-item>
      <caption>归一化惩罚</caption>
      <title size="xl">{penalty.toFixed(4)}</title>
    </grid-item>
    <grid-item>
      <caption>局部塑形状态</caption>
      {#if shortfall>=5}
        <text color="warning" weight="medium">饱和 / 边界</text>
      {:else if shortfall<=0}
        <text color="secondary" weight="medium">已达目标</text>
      {:else}
        <text color="success" weight="medium">有效梯度区</text>
      {/if}
    </grid-item>
  </grid>
  <caption>不含 g(t) 与 λ。即时奖励平坦不等于 PPO 全局策略梯度必然为零。</caption>
</card>

这恰好说明采用 curriculum 而不是直接指定 30.5° 的必要性。

如果前几个阶段没能推动工作点迁移，直接进入最后阶段，那么原工作区可能陷入新的塑形饱和区。

这会复制此前 reward shaping 遇到的问题。

**处理方式：保留公式，不改阈值；增加饱和占比诊断及阶段失败分流。**

每次阶段评估记录：

\[
f_{\rm sat}=
P(\theta\leq\theta^*-5^\circ\mid g(t)>0)
\]

以及：

\[
f_{\rm active}=
P(\theta^*-5^\circ<\theta<\theta^*\mid g(t)>0)
\]

两项用于诊断，必须预先确定采样窗口，不作为临时增加的比赛门槛。

若前一阶段没有实现可测量的工作点迁移，不得事后随意提高 λ 或延长该阶段。

### 3.3 λ 单调调度存在语义与数值缺口

你写的是：

> λ 随 θ* 单调递减（30.5° ≥ 29° ≥ 27.5° ≥ 26°）。

这里至少有两种解释：

- 随目标角升高，λ 升高；
- 随目标角升高，λ 降低。

括号中的不等式只列出了角度大小，并没有定义 λ 的大小关系。

阶段一原裁决实际上是：在 30.5° 下标定 λ 一次，然后冻结 λ。没有要求各阶段分别重新标定。

**我的首选整改是各阶段使用同一个 λ=0.9913，只在 washout 阶段衰减。**

| 阶段 | θ* | 建议 λ |
|---|---:|---:|
| E1-a | 26° | 0.9913 |
| E1-b | 27.5° | 0.9913 |
| E1-c | 29° | 0.9913 |
| E1-d | 30.5° | 0.9913 |
| E2 | 30.5° | 0.9913 → 0 |

这样做能够避免同时改变目标角与奖励权重造成额外混杂。

如果执行方已经完成四个阶段各自独立的 λ 标定，也可以保留，但必须登记四个确切数值及计算规则，并声明实验对象是联合调度，而不是纯 θ* curriculum。

在没有上述补充之前，λ 协议不应签字冻结。

---

## 四、种子治理与训练预算

### 4.1 种子治理 — 基本正确

| 种子池 | 用途 | 裁决 |
|---|---|---|
| 741 | 训练及离线标定命名空间 | 条件接受 |
| TS 100–115 | 开发与候选选择 | ACCEPT |
| S 8–39 | 冻结 G2 | ACCEPT |
| H 128–191 | 泛化确认 | ACCEPT |
| F 256–319 | 最终保留 | ACCEPT |

需要两处澄清。

第一，训练 seed 741 与环境 episode seed 是不同概念。显式 `--seed 741` 不自动保证实际训练环境不会访问 S/H/F 中的整数种子。应检查训练环境的 RNG 派生规则与各池隔离规则。

第二，TS 已经定义为开发池，所以 G3 最后再次测试 TS 只能视为回归检查，不能作为独立泛化证据。

单一训练随机种子适合当前低成本探索，但最终只能支持“在 seed 741 的训练路径上得到该结果”，不能证明 curriculum 方法对训练初始化具有普遍稳健性。

本轮不要求增加第二个训练 seed。

### 4.2 预算协议 — 必须整改累计步数歧义

这是发射前另一项硬性整改。

你写的是：

> E0/E1/E2 各60min，按环境步数对齐。

如果 E2 是 E1 之后额外60分钟的 washout，则 E2 累计训练120分钟，而 E0 只有60分钟，两组不再是等预算对照。

阶段一原裁决是 **E0 对照与 E1+E2 完整实验链各60分钟等效环境步数**。

建议保持原裁决，不扩大预算。

<card gap={3}>
  <title>推荐冻结预算分配</title>
  <caption>N = 60分钟等效训练环境交互步数</caption>
  <text weight="medium" size="sm">E0 · 对照链</text>
  <box direction="row" height={34} radius="md" clip={true} gap={0}>
    <box background="#64748B" width="100%" align="center" justify="center">
      <text color="#FFFFFF" size="sm">原始 reward · N</text>
    </box>
  </box>
  <text weight="medium" size="sm">E1 + E2 · 实验链</text>
  <box direction="row" height={34} radius="md" clip={true} gap={0}>
    {#each ["26°","27.5°","29°","30.5°"] as t,i}
      <box width="20%" background={["#497F7A","#347D72","#247768","#166B5B"][i]} align="center" justify="center">
        <text size="xs" color="#FFFFFF">{t}</text>
      </box>
    {/each}
    <box width="20%" background="#64748B" align="center" justify="center">
      <text size="xs" color="#FFFFFF">Washout</text>
    </box>
  </box>
  <row justify="between">
    <caption>0</caption><caption>0.2N</caption><caption>0.4N</caption><caption>0.6N</caption><caption>0.8N</caption><caption>N</caption>
  </row>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>完整实验总预算</caption>
      <title size="xl">2N</title>
    </grid-item>
    <grid-item>
      <caption>E0/E2 最终累计步数</caption>
      <title size="xl">1:1</title>
    </grid-item>
  </grid>
</card>

E0 在 0.2N、0.4N、0.6N、0.8N、N 保留对应 checkpoint。E1 在 0.8N 完成目标角训练，E2 在剩余 0.2N 内完成 λ 衰减及 λ=0 的保持训练。

建议将最后 0.2N 进一步明确为：

- 0.8N–0.9N：λ 线性衰减至零。
- 0.9N–N：完全使用原始 reward 继续训练。

这样能够区分真正的 washout 与仅在最终一步将 λ 设置为零。

若执行方坚持 E1 60分钟、E2 额外60分钟，则 E0 也必须累计120分钟等效步数，并作为预算变更显式登记。我不推荐第一次实验采用这个版本。

### 4.3 A 120min / B 180min — 不在本次发射授权范围

A 是条件备份，可保留预算上限，但不是已批准的执行任务。

尤其 B 的命名必须澄清：

- 如果 B 指原13° floor，维持 REJECTED。
- 如果 B 指27–30° hold，阶段一裁决为 UNTESTED，而不是已证伪。
- 如果 B 是另外一个后续实验包，则须有独立的定义及触发条件。

本次只授权 E0，不授权启动 A 或 B。

### 4.4 Checkpoint 选择 — 必须冻结选择口径

`select-best` 禁止 `last.pt`，本身不能防止 cherry-pick。

需要明确区分：

| 用途 | checkpoint 选择方式 |
|---|---|
| 主机制分析 | 固定累计环境步数 checkpoint |
| E2 washout 保持率 | 固定累计环境步数 checkpoint |
| 开发候选选择 | 预先冻结的 TS 选择规则 |
| G2 比赛门 | 进入 S 前已冻结的唯一候选及对应参照 |

特别要明确 G2 的主参照究竟是 E0 匹配步数 checkpoint，还是历史冻结 baseline。

建议同时报告：

- E2 vs E0：识别 curriculum 的训练干预收益。
- E2 vs 冻结历史 baseline：识别实际战役突破。

不得在看到 S 的结果后选择较容易通过的参照。

---

## 五、四条保留意见的证据等级更新

| 保留意见 | 阶段一 | 本轮裁决 |
|---|---|---|
| 平衡角是唯一根因 | NOT_PROVEN | **维持** |
| policy 爬不上去 | NOT_PROVEN | **拆分后部分升级** |
| 所有重加权均无效 | OVERCLAIM | **维持** |
| actor 对 θ 失明 | UNVERIFIED | **部分否定** |

具体归档如下。

**R1 — 平衡角唯一根因：NOT_PROVEN**

§8 没有对 θ 变化导致的实际轮速收益进行独立干预识别，因此不能升级唯一因果解释。

**R2 — Policy 爬不上去：拆分。**

- 主动到达高角：NOT_PROVEN。
- 已测试条件下保持高角：EMPIRICALLY_FAILED。
- 存在约25°的返回行为：EMPIRICALLY_SUPPORTED。
- PPO 局部最优为直接根因：PLAUSIBLE。

**R3 — 所有重加权均无效：OVERCLAIM。**

维持原裁决。现有数据只否定已测试配置的明确突破能力。E 本身也是一种新的奖励塑形方法，不能逻辑上同时宣称所有奖励塑形已死。

**R4 — Actor 失明：部分否定。**

完全信息缺失假说已受到反证；现有 obs 中存在 θ 的预测信息已得到经验支持。但实际 actor 对信息的利用程度以及迁移后观测混叠仍未验证。

---

## 六、E0 发射前最终整改清单

以下是发射前限定整改项，不要求开展新的训练实验。

{@body const tasks=[["P0-01","冻结 λ 调度","各阶段固定0.9913，或登记完整四阶段确切系数。"],["P0-02","冻结 g(t) 与实现契约","时间单位、门控函数、actor/物理/终止/计分不变；补解析测试。"],["P0-03","消除累计预算歧义","E0=N，E1+E2=N；明确各阶段及washout的整数环境步数。"],["P0-04","冻结 checkpoint 与 G2 参照","固定步数机制分析；开发选择规则与历史baseline分别登记。"],["P0-05","补全 G1/G3 判定语义","共同完成集合、DNF披露、保持率分母、泛化通过条件及停止规则。"],["P0-06","种子隔离确认","明确训练随机种子与环境episode seed的派生及隔离规则。"]]}
{@body const [done,setDone]=DIL.useState([false,false,false,false,false,false])}
<card gap={3}>
  <row align="center">
    <title>v0.2.4 发射核对表</title>
    <spacer/>
    <caption>{done.filter(Boolean).length}/6</caption>
  </row>
  <box height={6} background="surface-tertiary" radius="full">
    <box height={6} background="#258779" radius="full" width={`${done.filter(Boolean).length/6*100}%`}/>
  </box>
  {#each tasks as task,i}
    <checkbox checked={done[i]} onChange={v=>setDone(old=>old.map((x,j)=>j===i?v:x))}>
      **{task[0]} · {task[1]}**

      <caption>{task[2]}</caption>
    </checkbox>
  {/each}
  <divider/>
  <row>
    {#if done.every(Boolean)}
      <badge color="success">核对完成</badge>
    {:else}
      <badge color="warning">整改待核对</badge>
    {/if}
    <spacer/>
    <button size="sm" color="secondary" variant="outline" onClick={()=>GenUI.copy(tasks.map((t,i)=>`${done[i]?"PASS":"PENDING"} | ${t.join(" | ")}`).join("\n"))}>复制核对结果</button>
  </row>
  <caption>此清单用于执行方自检，勾选不代表自动完成源码或产物的独立验证。</caption>
</card>

---

## 七、正式裁决归档

<card gap={2}>
  <row>
    <title>Authorization Matrix</title>
    <spacer/>
    <badge color="warning">CONDITIONAL</badge>
  </row>
  <table>
    <table-row><table-cell>P0 v0.2.3-draft</table-cell><table-cell><badge color="warning">AMEND</badge></table-cell></table-row>
    <table-row><table-cell>§8.1 高角 probe</table-cell><table-cell><badge color="success">ACCEPTED</badge></table-cell></table-row>
    <table-row><table-cell>§8.2 可观测性 probe</table-cell><table-cell><badge color="success">ACCEPTED</badge></table-cell></table-row>
    <table-row><table-cell>主刀 E 路线</table-cell><table-cell><badge color="success">APPROVED</badge></table-cell></table-row>
    <table-row><table-cell>E0 发射</table-cell><table-cell><badge color="warning">AFTER_AMEND</badge></table-cell></table-row>
    <table-row><table-cell>E1/E2 发射</table-cell><table-cell><badge>DEFERRED</badge></table-cell></table-row>
    <table-row><table-cell>A/B 备份实验</table-cell><table-cell><badge>NOT_AUTHORIZED</badge></table-cell></table-row>
    <table-row><table-cell>Actor/PPO 修改</table-cell><table-cell><badge color="danger">BLOCKED</badge></table-cell></table-row>
    <table-row><table-cell>榜单提交</table-cell><table-cell><badge color="danger">BLOCKED</badge></table-cell></table-row>
  </table>
</card>

可直接写入评审归档：

<WritingBlock id="37204" variant="standard">**P0 REVIEW VERDICT — r37_wheel_theta**

VERDICT: APPROVE_WITH_CONDITIONS  
REVIEWED_VERSION: v0.2.3-draft  
TARGET_FREEZE_VERSION: v0.2.4  
PRIMARY_INTERVENTION: E — θ-curriculum

§8.1 and §8.2 provide sufficient empirical support for prioritizing policy-control and optimization mechanisms without modifying actor inputs. Neither probe establishes exclusive causality or eliminates all observation-aliasing risks.

The original G2 threshold remains unchanged: S=8–39, all 32 paired seeds, DNF=15s, mean Δ≤−0.084s, and 95% CI upper bound<0.

Before E0 launch, resolve P0-01 through P0-06: exact λ schedule, implementation contract, cumulative step-budget parity, checkpoint/reference selection, gate semantics, and seed isolation.

No additional probe execution is required for E0 authorization.

E0 is authorized upon documented completion of these amendments and successful preflight verification. E1/E2 remain deferred pending E0 acceptance. A/B execution, actor modifications, PPO tuning, unrestricted extended training, and leaderboard submission are not authorized by this review.

CAUSAL_STATUS: OPEN  
FINAL_FIVE_DIMENSION_SCORE: NOT_ISSUED</WritingBlock>

**评审边界：**本轮依据你提供的预注册摘要与 probe 汇总数据，未独立读取 P0-FREEZE.md 原件、标定脚本、SHA256 产物或原始轨迹。新增的预算细分、固定 λ 建议以及饱和占比诊断均为本轮明确提出的设计决定，不是既有实测结果。

**最终裁决：不重开主刀选择，不重跑 probe，不扩大实验范围。完成六项限定整改并冻结 v0.2.4 后，GO E0。**