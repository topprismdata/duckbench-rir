# 杠杆映射增量咨询裁决 R1（GPT 原文，逐字）

| 项 | 值 |
|---|---|
| 登记 id | `ART:GPT-LEVERMAP-R1` |
| 会话 | https://chatgpt.com/c/6b1aa453-840c-83e9-851a-b210ee19f7a3 （标题「审阅增量咨询裁决」） |
| 日期 | 2026-12-10 |
| 咨询包 | `duck-rl/docs/lever-map-gpt-consult-packet-v1-2026-12-10.md`（commit e71f87bcf1） |
| 事实底座 | `kb/K58-event-lever-map-retrospective-2026-12-10.md`（commit 5966b5ae01） |
| 证据登记级别 | **CROSS_MODEL_CHALLENGED**（同账号 GPT 非独立证据源，见 `papers/gpt-methodology-review.md` 第 4/8 轮） |
| 采集通道 | omp browser relay（`browser.open app:"relay"` → chatgpt.com → 附件上传 + 发送 → `backend-api/conversation` 拉取） |
| 采集完整性 | 3 条 assistant 消息全部 `finished_successfully`，共 25302 字符；下方为逐字原文，**未删改** |

裁决分布（原文自带汇总表）：**CONFIRM 3 / REVISE 4 / FALSIFY 0** —— (a) REVISE、(b) CONFIRM、(c) REVISE、(d) CONFIRM、(e) REVISE、(f) REVISE、(g) CONFIRM。

> 本文件只存裁决原文与采集元数据。我方对该裁决的处置（采纳/修订/分歧留痕）写在 `kb/K58` §8，不混入本文件。

---

## 原文（逐字，以下全部为 GPT 输出）

我会按 §0 锁定审查范围，逐项检查 (a)–(g) 的逻辑、判据与文献证据，不重新打开已否证杠杆。

# 杠杆映射增量咨询裁决 R1

`ART:GPT-LEVERMAP-R1` · 2026-12-10

<box border radius="lg" padding={3} gap={2}>
  <row align="center">
    <text color="secondary" size="sm">证据登记级别</text>
    <spacer/>
    **CROSS_MODEL_CHALLENGED**
  </row>
  <divider/>
  <grid columns={3}>
    <grid-item>
      <caption>CONFIRM</caption>
      <title size="2xl" color="success" tabularNums>3/7</title>
    </grid-item>
    <grid-item>
      <caption>REVISE</caption>
      <title size="2xl" color="warning" tabularNums>4/7</title>
    </grid-item>
    <grid-item>
      <caption>FALSIFY</caption>
      <title size="2xl" tabularNums>0/7</title>
    </grid-item>
  </grid>
</box>

严格遵守咨询包 §0：仅审查 (a)–(g)，不重开 K58 已否证杠杆，不重跑 E09 screen，不挪用 E09 预留 episode，不扩展研究战略。仓内实测事实以本包为准，本次未独立复算原始轨迹和训练源码。

## §2 问一：Sprint 奖励反事实审计

### (a) 审计协议能否区分奖励错配与策略能力不足？

<badge color="warning">REVISE</badge>

**一句理由：** T1 存在相关系数方向错误，T2 混淆了绝对负奖励与相对奖励错配，且当前二分判据无法区分证据不足和真正的目标对齐。

#### A1. 必须修正 T1 的符号

原协议直接计算累计训练回报 \(G\) 与完赛时间 \(T\) 的 Spearman 相关系数，却要求 ρ > 0。

数学上恰好相反：完赛时间越短越好，训练回报越高越好。

建议统一使用：

\[
\rho=\operatorname{Spearman}(G,-T)
\]

此时才有：

- ρ > 0：排序方向一致。
- ρ = 0：未检测到单调排序关系。
- ρ < 0：存在反向排序的证据。

<card gap={2}>
  <grid columns={2}>
    <grid-item>
      <svg viewBox="0 0 160 137" width="100%">
        <path d="M30 12 V108 H148" stroke="currentColor" strokeWidth="1" fill="none" opacity=".55"/>
        {#each [[42,24],[55,40],[68,45],[81,62],[94,69],[111,86],[128,95]] as p}
          <circle cx={p[0]} cy={p[1]} r="3.8" fill="#16a34a"/>
        {/each}
        <path d="M38 23 L135 101" stroke="#16a34a" strokeWidth="1.5" strokeDasharray="4 3"/>
        <text x="89" y="127" fontSize="10" textAnchor="middle" fill="currentColor">完赛时间 T</text>
        <text transform="translate(13 65) rotate(-90)" fontSize="10" textAnchor="middle" fill="currentColor">训练回报 G</text>
      </svg>
      **目标一致**

      <text color="success" size="sm">ρ(G,T) 为负</text>
    </grid-item>
    <grid-item>
      <svg viewBox="0 0 160 137" width="100%">
        <path d="M30 12 V108 H148" stroke="currentColor" strokeWidth="1" fill="none" opacity=".55"/>
        {#each [[42,96],[55,85],[68,79],[81,65],[94,45],[111,39],[128,22]] as p}
          <circle cx={p[0]} cy={p[1]} r="3.8" fill="#dc2626"/>
        {/each}
        <path d="M38 100 L135 17" stroke="#dc2626" strokeWidth="1.5" strokeDasharray="4 3"/>
        <text x="89" y="127" fontSize="10" textAnchor="middle" fill="currentColor">完赛时间 T</text>
        <text transform="translate(13 65) rotate(-90)" fontSize="10" textAnchor="middle" fill="currentColor">训练回报 G</text>
      </svg>
      **目标反向**

      <text color="danger" size="sm">ρ(G,T) 为正</text>
    </grid-item>
  </grid>
  <caption>示意图，非 DuckBench 实测数据。</caption>
</card>

此外，累计训练回报必须复现实际训练使用的折扣、奖励缩放、终止与截断语义，而不是简单累加日志中所有 reward。

\[
G_i=\sum_{t=0}^{H_i-1}\gamma^t r_{i,t}
\]

若 PPO 训练实现还涉及奖励归一化及 timeout bootstrap，应分别记录实际训练口径和原始奖励口径。

#### A2. T2 必须从绝对贡献改为相对优势

**起步区奖励为负，不等于起步提速被奖励函数惩罚。**

例如以下假设数据：

| 轨迹 | 首米时间 | 起步区回报 |
|---|---:|---:|
| 慢轨迹 | 0.820 s | −0.80 |
| 快轨迹 A | 0.700 s | −0.50 |
| 快轨迹 B | 0.700 s | −1.10 |

A 虽然回报仍为负，但奖励函数正确地偏好更快起步；B 才构成需要解释的相对冲突。

应在相同 seed 的不同策略之间，对均成功完赛的轨迹定义：

\[
\Delta G_{\mathrm{launch}}
=G_{\mathrm{launch,fast}}
-G_{\mathrm{launch,slow}}
\]

主判据采用同一空间分区的实际折扣回报贡献差；每秒、每步、每米回报以及 action-rate、smooth 等分量差作为归因辅助指标，不能代替真实优化目标。

同时，局部负优势也可能被后续正收益抵消，因此必须对账全程回报、首米时间及实际完赛成绩，不能仅凭局部奖励下结论。

#### A3. 将原二态门禁改成三态门禁

以下是本次建议的**待冻结统计协议**，不是已经得到文献验证的 DuckBench 阈值。

| 裁决状态 | 建议判据 |
|---|---|
| <text color="danger" weight="medium">MISALIGNED</text> | 修正后的排序相关 CI 上界低于 0，或存在可靠的同 seed、有效完赛成绩与全程训练回报反向排序 |
| <text color="success" weight="medium">ALIGNED_ON_SUPPORT</text> | ρ 的 CI 下界高于 0，首米配对检验未出现超过预注册容忍量的奖励反向优势，且有效样本覆盖充分 |
| <text color="warning" weight="medium">INCONCLUSIVE</text> | CI 跨零、样本不足、有效回报不可重建，或全程与局部证据冲突而无法解释 |

具体统计纪律：

- 同一 seed 下的 sn3、A1、B1 属于相关观测，bootstrap 必须按 seed 整组重采样，不能将 48 条轨迹当作 48 个独立样本。
- DNF 必须保留并单独对账，不能赋予任意完赛时间后混入主相关系数。
- `ALIGNED_ON_SUPPORT` 只代表这三个冻结策略及其采样轨迹范围内未发现具有实际意义的错配，不代表整个策略空间目标对齐。

**本审计可以发现奖励错配，但不能单独证明策略能力不足。** 原协议的「否则目标对齐」分支应撤销。

另须区分轨迹级排序与策略级成绩排序：即使单条轨迹的回报与完赛时间正相关（按修正后的符号），也不能保证三个策略按官方 best-12/24 评价时排序一致。两级结果应分别报告，不得相互替代。

### (b) 是否存在奖励排序与任务成绩排序背离的文献及诊断方法？

<badge color="success">CONFIRM</badge>

**一句理由：** 已有理论研究正式定义了代理奖励与真实目标的排序反转，且实证研究证明，即便两者显著正相关，仍可能发生奖励错配。

本次核验了两篇直接相关的论文全文，而非仅核验摘要。

<box border radius="lg" padding={3} gap={2}>
  **L01｜理论定义：奖励排序反转**

  **标题：** Defining and Characterizing Reward Hacking

  **作者：** Joar Skalse、Nikolaus H. R. Howe、Dmitrii Krasheninnikov、David Krueger

  **年份：** 2022（核验全文为 2025 年修订版）

  **原文：** [arXiv:2209.13085](https://arxiv.org/abs/2209.13085)

  **定位：** §1 Introduction；§4.2 Definition 1

  **逐字引用：**

  > where the proxy prefers π₁, but the true reward function prefers π₂.

  **核心结论：** 两个奖励函数可以对同一对策略产生相反偏好。<Cite refs={["turn461226view3","turn443829view2"]}/>

  <divider/>

  **对本系统的可迁移性**

  | 维度 | 限制 |
  |---|---|
  | MuJoCo | 理论不依赖具体物理引擎，但不能识别鸭机器人的具体错配项 |
  | MLP | 不限定网络架构，但有限策略样本不能代表完整策略空间 |
  | PPO | 排序反转定义适用，不证明 PPO 已实际利用错配 |
  | 单机 M1 | 配对排序审计可低成本实现，不必增加训练预算 |

  **可采纳项：** 将同 seed 轨迹排序反转、策略期望回报排序反转分开登记。
</box>

<box border radius="lg" padding={3} gap={2}>
  **L02｜实证诊断：正相关仍不能排除奖励错配**

  **标题：** The Effects of Reward Misspecification: Mapping and Mitigating Misaligned Models

  **作者：** Alexander Pan、Kush Bhatia、Jacob Steinhardt

  **年份：** 2022，ICLR

  **原文：** [arXiv:2201.03544](https://arxiv.org/abs/2201.03544)

  **定位：** §3.2 Evaluation protocol；§4.3 Quantitative Effects vs Proxy-True Reward Correlation；Figure 6；Appendix A.2

  **逐字引用：**

  > Reward hacking occurs even though there is significant positive correlation between the true and proxy rewards

  **实际诊断方法：** 作者针对不同 checkpoint，分别通过 30 条 rollout 计算代理奖励和真实奖励之间的 Pearson 相关系数，并检查随着策略能力增加发生的目标背离。<Cite ref="turn443829view0"/>

  <divider/>

  **对本系统的可迁移性**

  | 维度 | 限制 |
  |---|---|
  | MuJoCo | 原实验不是接触丰富的双足机器人竞速 |
  | MLP | 研究涉及网络容量变化，但不能据此确定当前 MLP 的能力瓶颈 |
  | PPO | 交通与 COVID 实验采用 PPO，具有算法层面的相关性 |
  | 单机 M1 | 可以复用相关性诊断，不需要复刻论文的大规模训练实验 |

  **不可直接迁移项：** 原文使用 Pearson 而非 Spearman；其 30 rollout 不是 DuckBench 的法定最小样本量，也没有论证官方 best-half 指标的统计门禁。
</box>

**文献裁决：** L01 支持进行排序反转审计，L02 直接否定原协议中「正相关即目标对齐」的充分性假设。

本次不援引 Ng 1999，也不改变仓内对该文献的 `UNVERIFIED` 登记。

---

### (c) 48 episode 重放预算是否必要？

<badge color="warning">REVISE</badge>

**一句理由：** 奖励反事实重算本质上是固定轨迹上的函数求值，是否需要重放取决于既有日志的信息完备性，而不是策略数量本身。

建议采用以下预算判定树。

<card gap={1}>
  <box border radius="md" padding={2} align="center">
    **检查 sn3 / A1 / B1 既有轨迹**
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </row>
  <box border radius="md" padding={2} align="center">
    能否精确重建逐步 reward？
  </box>
  <grid columns={2} gap={2}>
    <grid-item>
      <col align="center" gap={1}>
        <caption>YES</caption>
        <icon name="arrow-down" color="secondary"/>
        <box border radius="md" padding={2} width="100%" align="center">
          <title color="success" size="xl">0 episode</title>
          纯离线审计
        </box>
      </col>
    </grid-item>
    <grid-item>
      <col align="center" gap={1}>
        <caption>NO</caption>
        <icon name="arrow-down" color="secondary"/>
        <box border radius="md" padding={2} width="100%" align="center">
          <title size="xl">仅补缺失轨迹</title>
          新预算审批
        </box>
      </col>
    </grid-item>
  </grid>
  <row justify="center">
    <icon name="arrow-down" color="secondary"/>
  </row>
  <box border radius="md" padding={2} align="center">
    T1 + T2 + 冲量诊断尽量共享数据
  </box>
</card>

| 现有数据条件 | 新 episode |
|---|---:|
| 完整 reward 分量、权重及终止日志 | 0 |
| 无 reward 日志，但保留完整奖励函数输入及历史变量 | 0 |
| 部分策略或 seed 的必要数据缺失 | 仅补缺失部分 |
| 三策略均缺少必要数据，且采用 16 个配对 seed | 48 |

离线重算的必要条件包括前一时刻动作、终止原因、奖励内部状态、实际时间步、权重及归一化口径等；缺少关键变量时，不得用近似值冒充精确训练回报。

还需澄清一个包内不一致：seed 8–39 共计 32 个，而预算采用 16 个。因此若最终需要重放，应在读取新结果之前冻结共同的 16-seed 子集，不得按既有快慢成绩挑选。

**裁决边界：** 48 episode 只是当前设计下的全缺失情形预算，不是统计充分性已经得到证明的样本量；本次不授权该预算，也不动用 E09 预留额度。

## §3 问二：Sprint 条件式干预次序

### (d) 「诊断→诊断→单变量」次序是否成立？

<badge color="success">CONFIRM</badge>

**一句理由：** 先排查奖励目标，再定位首米动力学损失，最后只改变获得证据支持的单一变量，符合当前避免无效训练预算的约束。

但须区分两件事：

| 命题 | 判定 |
|---|---|
| 制动冲量值得作为首批诊断量 | CONFIRM |
| 制动已经被证明是首米主要损失项 | 尚无证据，仅为假设 |

建议按外力冲量守恒关系进行分解：

\[
J_+=\int_0^{t_L}\max(F_x(t),0)\,dt
\]

\[
J_-=\int_0^{t_L}\max(-F_x(t),0)\,dt
\]

\[
\Delta p_x=J_+-J_-
\]

其中 \(F_x\) 为作用于机器人整体的净前向外力，\(t_L\) 为诊断窗口终点。

<card gap={2}>
  <svg viewBox="0 0 340 155" width="100%">
    <line x1="28" y1="82" x2="325" y2="82" stroke="currentColor" opacity=".5"/>
    <line x1="28" y1="14" x2="28" y2="137" stroke="currentColor" opacity=".5"/>
    <path d="M28 82 Q41 31 57 27 Q74 30 88 82 Z" fill="#16a34a" opacity=".25"/>
    <path d="M88 82 Q101 129 119 119 Q132 111 143 82 Z" fill="#dc2626" opacity=".25"/>
    <path d="M143 82 Q163 15 188 31 Q210 40 222 82 Z" fill="#16a34a" opacity=".25"/>
    <path d="M222 82 Q240 115 256 101 Q268 92 278 82 Z" fill="#dc2626" opacity=".25"/>
    <path d="M278 82 Q299 42 320 63 L320 82 Z" fill="#16a34a" opacity=".25"/>
    <path d="M28 82 Q41 31 57 27 Q74 30 88 82 Q101 129 119 119 Q132 111 143 82 Q163 15 188 31 Q210 40 222 82 Q240 115 256 101 Q268 92 278 82 Q299 42 320 63" stroke="currentColor" strokeWidth="1.8" fill="none"/>
    <text x="8" y="23" fill="currentColor" fontSize="10">Fₓ</text>
    <text x="18" y="85" fill="currentColor" fontSize="9">0</text>
    <text x="28" y="149" fill="currentColor" fontSize="10">0 s</text>
    <text x="300" y="149" fill="currentColor" fontSize="10">0.8 s</text>
    <text x="166" y="17" fill="#16a34a" fontSize="11" textAnchor="middle">推进冲量 J+</text>
    <text x="171" y="131" fill="#dc2626" fontSize="11" textAnchor="middle">制动冲量 J−</text>
  </svg>
  <caption>冲量分解原理示意，非实测曲线；实际推进与制动可能在不同接触点同时发生。</caption>
</card>

实施时有四项限定：

| 核验项 | 要求 |
|---|---|
| 时间口径 | 同时报告固定 0–0.8 s 和首米空间分区，避免快慢轨迹窗口不等 |
| 采样口径 | 按物理 substep 积分，避免控制步平均值抵消瞬时制动 |
| 接触口径 | 各接触点分别分解，再与整体净外力冲量对账 |
| 守恒核验 | 外力积分与全身质心动量变化闭合，记录残差 |

只有当快慢配对轨迹显示制动差异能够实质解释净冲量差异时，才有理由把制动提升为候选因果杠杆；即便如此，也还不能直接推断减少制动一定保持稳定性。

**次序确认：** 两项诊断在数据采集上可以并行，在裁决依赖上保持 T1/T2 优先；单变量干预仍须等待诊断结论，不改变官方 best-half 与配对 CI 门禁。

### (e) 是否有仓内尚未列出、不会先杀死步态的首米干预族？

<badge color="warning">REVISE</badge>

**一句理由：** 本次文献检索未找到同时满足既有步态保留、首米提速、现有 MLP/PPO 接口兼容及仓内未测试四项条件的充分证据，因此不能负责任地新增干预族。

尤其需要区分：

| 声明 | 本次证据状态 |
|---|---|
| 不直接修改冻结策略的执行动作 | 可以作为设计属性 |
| 干预后不会跌倒 | 必须实测 |
| 干预后可以改善首米成绩 | 必须实测 |
| 该干预族在仓内从未测试 | 需完整 K58 杠杆清单核验 |

本包没有附完整的 K58 已测干预矩阵，因此无法核验候选方法的仓内新颖性。

本轮不新增干预族，不以其他机器人上的稳定运动结果替代 DuckBench 的稳定性证据，也不将任何未经核验的经验判断提升到 L3。

```yaml
new_intervention_family: NONE_ADMITTED
novelty_verified: false
gait_preservation_verified: false
new_training_budget_requested: 0
```

---

## §4 问三：Wheel P0 前置门

### (f) P0-01..04 + obs 核验是否完备？

<badge color="warning">REVISE</badge>

**一句理由：** 现有门禁已经覆盖课程的物理意义、可维持性、奖励标定和评估，但尚未显式证明课程奖励接线正确、训练起点等价及高角度状态未损害实际竞赛目标。

不建议增加独立研究方向，只需补齐已有四门的验收合同。

| 门禁 | 现有内容 | 最小补充条件 |
|---|---|---|
| P0-01 | 角度、物理模型、metric | θ 符号、角度单位、坐标系及逐步奖励重算一致 |
| P0-02 | 高角度可维持性 | 同时检查净转角进展、连续维持时间、跌倒与接触状态，排除高角度静止假通过 |
| P0-03 | λ 标定 | λ=0 对照、惩罚方向正负对照、课程切换和退出语义 |
| P0-04 | 配对评估 | 冻结初始化 checkpoint、环境状态、seed、评估口径及失败处理 |
| OBS | actor tensor shape | 从观测生产端到 actor 输入端逐分量核验索引、单位、归一化和顺序 |

#### OBS 门必须保持 fail-closed

<card gap={3}>
  <grid columns={2}>
    <grid-item>
      <caption>声明的分量之和</caption>
      <title size="2xl" tabularNums>64</title>
    </grid-item>
    <grid-item>
      <caption>包内待核验的实际维度</caption>
      <title size="2xl" tabularNums>61</title>
    </grid-item>
  </grid>
  <box gap={1}>
    <row gap="2px" height={32}>
      {#each [3,3,14,14,14,6,4,6] as n,i}
        <box flex={n} background={["#64748b","#94a3b8","#2563eb","#3b82f6","#60a5fa","#0d9488","#14b8a6","#64748b"][i]} radius="xs" align="center" justify="center">
          <text color="#ffffff" weight="medium" size="xs">{n}</text>
        </box>
      {/each}
    </row>
    <caption>3 + 3 + 14 + 14 + 14 + 6 + 4 + 6 = 64</caption>
  </box>
  <divider/>
  <row align="center">
    <icon name="shield-alert" color="danger" size="lg"/>
    **差异未解释前，不得放行课程训练**
  </row>
</card>

不能简单删除三个分量以匹配 61，也不能修改 actor 输入层以适配 64。应以冻结 checkpoint 的实际输入结构、观测构造源码及运行时张量为共同证据。

对于 θ 课程奖励，最小的非空验收应覆盖：

| 测试 | 预期 |
|---|---|
| λ=0 | 恢复基线奖励语义 |
| θ 低于阈值且处于生效窗口 | 产生预期惩罚 |
| θ 达到阈值 | 惩罚归零 |
| 生效窗口之外 | 恢复合同规定的行为 |
| 角度很高但无竞赛进展 | 不得误判为课程任务成功 |

以上属于工程验收建议，不是外部文献结论，也不意味着当前实现已经存在上述缺陷。

P0-01..04 的总体结构保留，无需另立战役。

### (g) 减速事件与接触连续性诊断，应在 P0 之前还是之后？

<badge color="success">CONFIRM</badge>

**一句理由：** P0-01 的物理与指标语义必须先确立，但减速与接触连续性诊断可以为 P0-02 提供证据，不必等整个 P0 关闭后才执行。

因此确认的是 **P0-01 优先**，而非 P0 全部完成优先。

<card gap={2}>
  <box border radius="md" padding={2} align="center">
    **P0-01 + OBS 核验**

    <caption>建立角度、指标和观测语义</caption>
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </row>
  <grid columns={2} gap={2}>
    <grid-item>
      <box border radius="md" padding={2} align="center">
        **P0-02**

        高角度状态可维持性
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={2} align="center">
        **PLAN P2**

        减速与接触连续性诊断
      </box>
    </grid-item>
  </grid>
  <row justify="center">
    <caption>共享数据，分别取证，联合对账</caption>
  </row>
  <row justify="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </row>
  <box border radius="md" padding={2} align="center">
    **P0-03 + P0-04**

    <caption>λ 标定、冻结配对评估与验收条件</caption>
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </row>
  <box border radius="md" padding={2} align="center">
    **P0 全门验收**
    <caption>PASS 后才准入 θ 课程训练</caption>
  </box>
</card>

PLAN P2 已授权，因此不需要重新立项。它只负责提供诊断证据，不因此取得修改课程、调整物理参数或开展训练的授权。

在 P0-01 尚未完成时，可以整理既有接触日志，但不可基于未经确认的指标语义作出正式减速归因。

---

## 最终裁决汇总

| 问题 | 裁决 | 一句最终理由 |
|---|---|---|
| **(a)** 奖励审计设计 | <text color="warning" weight="medium">REVISE</text> | 修正 Spearman 符号、相对奖励优势及三态门禁，审计不能直接证明策略能力不足。 |
| **(b)** 文献依据 | <text color="success" weight="medium">CONFIRM</text> | Skalse 与 Pan 的理论及实证研究直接支持排序反转审计，并否定正相关即可证明对齐。 |
| **(c)** 48 episode | <text color="warning" weight="medium">REVISE</text> | 优先精确离线重算，按实际数据缺失确定重放预算，而非默认新增 48 episode。 |
| **(d)** 干预次序 | <text color="success" weight="medium">CONFIRM</text> | 保留双诊断先行、单变量随后，但制动是主要损失项仍属待测假设。 |
| **(e)** 新干预族 | <text color="warning" weight="medium">REVISE</text> | 缺少兼顾步态稳定性、首米收益和仓内新颖性的充分证据，本轮不新增。 |
| **(f)** P0 完备性 | <text color="warning" weight="medium">REVISE</text> | 补齐奖励接线非空测试、有效进展约束、初始化等价及 OBS 分量级对账。 |
| **(g)** Wheel 诊断次序 | <text color="success" weight="medium">CONFIRM</text> | P0-01 优先，P2 与 P0-02 并行取证，无需等待整个 P0 关闭。 |

**证据等级维持 `CROSS_MODEL_CHALLENGED`。** 本轮确认的是诊断设计及其依赖关系，不是对 Sprint 首米或 Wheel 接触杠杆的实证确认。未核验仓库源码、原始 rollout 与完整历史干预矩阵，因此不提升仓内已有证据等级，不新增训练授权，不重开已关闭事项。

另须区分轨迹级排序与策略级成绩排序：即使单条轨迹的回报与完赛时间正相关（按修正后的符号），也不能保证三个策略按官方 best-12/24 评价时排序一致。两级结果应分别报告，不得相互替代。

### (b) 是否存在奖励排序与任务成绩排序背离的文献及诊断方法？

<badge color="success">CONFIRM</badge>

**一句理由：** 已有理论研究正式定义了代理奖励与真实目标的排序反转，且实证研究证明，即便两者显著正相关，仍可能发生奖励错配。

本次核验了两篇直接相关的论文全文，而非仅核验摘要。

<box border radius="lg" padding={3} gap={2}>
  **L01｜理论定义：奖励排序反转**

  **标题：** Defining and Characterizing Reward Hacking

  **作者：** Joar Skalse、Nikolaus H. R. Howe、Dmitrii Krasheninnikov、David Krueger

  **年份：** 2022（核验全文为 2025 年修订版）

  **原文：** [arXiv:2209.13085](https://arxiv.org/abs/2209.13085)

  **定位：** §1 Introduction；§4.2 Definition 1

  **逐字引用：**

  > where the proxy prefers π₁, but the true reward function prefers π₂.

  **核心结论：** 两个奖励函数可以对同一对策略产生相反偏好。<Cite refs={["turn461226view3","turn443829view2"]}/>

  <divider/>

  **对本系统的可迁移性**

  | 维度 | 限制 |
  |---|---|
  | MuJoCo | 理论不依赖具体物理引擎，但不能识别鸭机器人的具体错配项 |
  | MLP | 不限定网络架构，但有限策略样本不能代表完整策略空间 |
  | PPO | 排序反转定义适用，不证明 PPO 已实际利用错配 |
  | 单机 M1 | 配对排序审计可低成本实现，不必增加训练预算 |

  **可采纳项：** 将同 seed 轨迹排序反转、策略期望回报排序反转分开登记。
</box>

<box border radius="lg" padding={3} gap={2}>
  **L02｜实证诊断：正相关仍不能排除奖励错配**

  **标题：** The Effects of Reward Misspecification: Mapping and Mitigating Misaligned Models

  **作者：** Alexander Pan、Kush Bhatia、Jacob Steinhardt

  **年份：** 2022，ICLR

  **原文：** [arXiv:2201.03544](https://arxiv.org/abs/2201.03544)

  **定位：** §3.2 Evaluation protocol；§4.3 Quantitative Effects vs Proxy-True Reward Correlation；Figure 6；Appendix A.2

  **逐字引用：**

  > Reward hacking occurs even though there is significant positive correlation between the true and proxy rewards

  **实际诊断方法：** 作者针对不同 checkpoint，分别通过 30 条 rollout 计算代理奖励和真实奖励之间的 Pearson 相关系数，并检查随着策略能力增加发生的目标背离。<Cite ref="turn443829view0"/>

  <divider/>

  **对本系统的可迁移性**

  | 维度 | 限制 |
  |---|---|
  | MuJoCo | 原实验不是接触丰富的双足机器人竞速 |
  | MLP | 研究涉及网络容量变化，但不能据此确定当前 MLP 的能力瓶颈 |
  | PPO | 交通与 COVID 实验采用 PPO，具有算法层面的相关性 |
  | 单机 M1 | 可以复用相关性诊断，不需要复刻论文的大规模训练实验 |

  **不可直接迁移项：** 原文使用 Pearson 而非 Spearman；其 30 rollout 不是 DuckBench 的法定最小样本量，也没有论证官方 best-half 指标的统计门禁。
</box>

**文献裁决：** L01 支持进行排序反转审计，L02 直接否定原协议中「正相关即目标对齐」的充分性假设。

本次不援引 Ng 1999，也不改变仓内对该文献的 `UNVERIFIED` 登记。

---

### (c) 48 episode 重放预算是否必要？

<badge color="warning">REVISE</badge>

**一句理由：** 奖励反事实重算本质上是固定轨迹上的函数求值，是否需要重放取决于既有日志的信息完备性，而不是策略数量本身。

建议采用以下预算判定树。

<card gap={1}>
  <box border radius="md" padding={2} align="center">
    **检查 sn3 / A1 / B1 既有轨迹**
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </row>
  <box border radius="md" padding={2} align="center">
    能否精确重建逐步 reward？
  </box>
  <grid columns={2} gap={2}>
    <grid-item>
      <col align="center" gap={1}>
        <caption>YES</caption>
        <icon name="arrow-down" color="secondary"/>
        <box border radius="md" padding={2} width="100%" align="center">
          <title color="success" size="xl">0 episode</title>
          纯离线审计
        </box>
      </col>
    </grid-item>
    <grid-item>
      <col align="center" gap={1}>
        <caption>NO</caption>
        <icon name="arrow-down" color="secondary"/>
        <box border radius="md" padding={2} width="100%" align="center">
          <title size="xl">仅补缺失轨迹</title>
          新预算审批
        </box>
      </col>
    </grid-item>
  </grid>
  <row justify="center">
    <icon name="arrow-down" color="secondary"/>
  </row>
  <box border radius="md" padding={2} align="center">
    T1 + T2 + 冲量诊断尽量共享数据
  </box>
</card>

| 现有数据条件 | 新 episode |
|---|---:|
| 完整 reward 分量、权重及终止日志 | 0 |
| 无 reward 日志，但保留完整奖励函数输入及历史变量 | 0 |
| 部分策略或 seed 的必要数据缺失 | 仅补缺失部分 |
| 三策略均缺少必要数据，且采用 16 个配对 seed | 48 |

离线重算的必要条件包括前一时刻动作、终止原因、奖励内部状态、实际时间步、权重及归一化口径等；缺少关键变量时，不得用近似值冒充精确训练回报。

还需澄清一个包内不一致：seed 8–39 共计 32 个，而预算采用 16 个。因此若最终需要重放，应在读取新结果之前冻结共同的 16-seed 子集，不得按既有快慢成绩挑选。

**裁决边界：** 48 episode 只是当前设计下的全缺失情形预算，不是统计充分性已经得到证明的样本量；本次不授权该预算，也不动用 E09 预留额度。

## §3 问二：Sprint 条件式干预次序

### (d) 「诊断→诊断→单变量」次序是否成立？

<badge color="success">CONFIRM</badge>

**一句理由：** 先排查奖励目标，再定位首米动力学损失，最后只改变获得证据支持的单一变量，符合当前避免无效训练预算的约束。

但须区分两件事：

| 命题 | 判定 |
|---|---|
| 制动冲量值得作为首批诊断量 | CONFIRM |
| 制动已经被证明是首米主要损失项 | 尚无证据，仅为假设 |

建议按外力冲量守恒关系进行分解：

\[
J_+=\int_0^{t_L}\max(F_x(t),0)\,dt
\]

\[
J_-=\int_0^{t_L}\max(-F_x(t),0)\,dt
\]

\[
\Delta p_x=J_+-J_-
\]

其中 \(F_x\) 为作用于机器人整体的净前向外力，\(t_L\) 为诊断窗口终点。

<card gap={2}>
  <svg viewBox="0 0 340 155" width="100%">
    <line x1="28" y1="82" x2="325" y2="82" stroke="currentColor" opacity=".5"/>
    <line x1="28" y1="14" x2="28" y2="137" stroke="currentColor" opacity=".5"/>
    <path d="M28 82 Q41 31 57 27 Q74 30 88 82 Z" fill="#16a34a" opacity=".25"/>
    <path d="M88 82 Q101 129 119 119 Q132 111 143 82 Z" fill="#dc2626" opacity=".25"/>
    <path d="M143 82 Q163 15 188 31 Q210 40 222 82 Z" fill="#16a34a" opacity=".25"/>
    <path d="M222 82 Q240 115 256 101 Q268 92 278 82 Z" fill="#dc2626" opacity=".25"/>
    <path d="M278 82 Q299 42 320 63 L320 82 Z" fill="#16a34a" opacity=".25"/>
    <path d="M28 82 Q41 31 57 27 Q74 30 88 82 Q101 129 119 119 Q132 111 143 82 Q163 15 188 31 Q210 40 222 82 Q240 115 256 101 Q268 92 278 82 Q299 42 320 63" stroke="currentColor" strokeWidth="1.8" fill="none"/>
    <text x="8" y="23" fill="currentColor" fontSize="10">Fₓ</text>
    <text x="18" y="85" fill="currentColor" fontSize="9">0</text>
    <text x="28" y="149" fill="currentColor" fontSize="10">0 s</text>
    <text x="300" y="149" fill="currentColor" fontSize="10">0.8 s</text>
    <text x="166" y="17" fill="#16a34a" fontSize="11" textAnchor="middle">推进冲量 J+</text>
    <text x="171" y="131" fill="#dc2626" fontSize="11" textAnchor="middle">制动冲量 J−</text>
  </svg>
  <caption>冲量分解原理示意，非实测曲线；实际推进与制动可能在不同接触点同时发生。</caption>
</card>

实施时有四项限定：

| 核验项 | 要求 |
|---|---|
| 时间口径 | 同时报告固定 0–0.8 s 和首米空间分区，避免快慢轨迹窗口不等 |
| 采样口径 | 按物理 substep 积分，避免控制步平均值抵消瞬时制动 |
| 接触口径 | 各接触点分别分解，再与整体净外力冲量对账 |
| 守恒核验 | 外力积分与全身质心动量变化闭合，记录残差 |

只有当快慢配对轨迹显示制动差异能够实质解释净冲量差异时，才有理由把制动提升为候选因果杠杆；即便如此，也还不能直接推断减少制动一定保持稳定性。

**次序确认：** 两项诊断在数据采集上可以并行，在裁决依赖上保持 T1/T2 优先；单变量干预仍须等待诊断结论，不改变官方 best-half 与配对 CI 门禁。

### (e) 是否有仓内尚未列出、不会先杀死步态的首米干预族？

<badge color="warning">REVISE</badge>

**一句理由：** 本次文献检索未找到同时满足既有步态保留、首米提速、现有 MLP/PPO 接口兼容及仓内未测试四项条件的充分证据，因此不能负责任地新增干预族。

尤其需要区分：

| 声明 | 本次证据状态 |
|---|---|
| 不直接修改冻结策略的执行动作 | 可以作为设计属性 |
| 干预后不会跌倒 | 必须实测 |
| 干预后可以改善首米成绩 | 必须实测 |
| 该干预族在仓内从未测试 | 需完整 K58 杠杆清单核验 |

本包没有附完整的 K58 已测干预矩阵，因此无法核验候选方法的仓内新颖性。

本轮不新增干预族，不以其他机器人上的稳定运动结果替代 DuckBench 的稳定性证据，也不将任何未经核验的经验判断提升到 L3。

```yaml
new_intervention_family: NONE_ADMITTED
novelty_verified: false
gait_preservation_verified: false
new_training_budget_requested: 0
```

---

## §4 问三：Wheel P0 前置门

### (f) P0-01..04 + obs 核验是否完备？

<badge color="warning">REVISE</badge>

**一句理由：** 现有门禁已经覆盖课程的物理意义、可维持性、奖励标定和评估，但尚未显式证明课程奖励接线正确、训练起点等价及高角度状态未损害实际竞赛目标。

不建议增加独立研究方向，只需补齐已有四门的验收合同。

| 门禁 | 现有内容 | 最小补充条件 |
|---|---|---|
| P0-01 | 角度、物理模型、metric | θ 符号、角度单位、坐标系及逐步奖励重算一致 |
| P0-02 | 高角度可维持性 | 同时检查净转角进展、连续维持时间、跌倒与接触状态，排除高角度静止假通过 |
| P0-03 | λ 标定 | λ=0 对照、惩罚方向正负对照、课程切换和退出语义 |
| P0-04 | 配对评估 | 冻结初始化 checkpoint、环境状态、seed、评估口径及失败处理 |
| OBS | actor tensor shape | 从观测生产端到 actor 输入端逐分量核验索引、单位、归一化和顺序 |

#### OBS 门必须保持 fail-closed

<card gap={3}>
  <grid columns={2}>
    <grid-item>
      <caption>声明的分量之和</caption>
      <title size="2xl" tabularNums>64</title>
    </grid-item>
    <grid-item>
      <caption>包内待核验的实际维度</caption>
      <title size="2xl" tabularNums>61</title>
    </grid-item>
  </grid>
  <box gap={1}>
    <row gap="2px" height={32}>
      {#each [3,3,14,14,14,6,4,6] as n,i}
        <box flex={n} background={["#64748b","#94a3b8","#2563eb","#3b82f6","#60a5fa","#0d9488","#14b8a6","#64748b"][i]} radius="xs" align="center" justify="center">
          <text color="#ffffff" weight="medium" size="xs">{n}</text>
        </box>
      {/each}
    </row>
    <caption>3 + 3 + 14 + 14 + 14 + 6 + 4 + 6 = 64</caption>
  </box>
  <divider/>
  <row align="center">
    <icon name="shield-alert" color="danger" size="lg"/>
    **差异未解释前，不得放行课程训练**
  </row>
</card>

不能简单删除三个分量以匹配 61，也不能修改 actor 输入层以适配 64。应以冻结 checkpoint 的实际输入结构、观测构造源码及运行时张量为共同证据。

对于 θ 课程奖励，最小的非空验收应覆盖：

| 测试 | 预期 |
|---|---|
| λ=0 | 恢复基线奖励语义 |
| θ 低于阈值且处于生效窗口 | 产生预期惩罚 |
| θ 达到阈值 | 惩罚归零 |
| 生效窗口之外 | 恢复合同规定的行为 |
| 角度很高但无竞赛进展 | 不得误判为课程任务成功 |

以上属于工程验收建议，不是外部文献结论，也不意味着当前实现已经存在上述缺陷。

P0-01..04 的总体结构保留，无需另立战役。

### (g) 减速事件与接触连续性诊断，应在 P0 之前还是之后？

<badge color="success">CONFIRM</badge>

**一句理由：** P0-01 的物理与指标语义必须先确立，但减速与接触连续性诊断可以为 P0-02 提供证据，不必等整个 P0 关闭后才执行。

因此确认的是 **P0-01 优先**，而非 P0 全部完成优先。

<card gap={2}>
  <box border radius="md" padding={2} align="center">
    **P0-01 + OBS 核验**

    <caption>建立角度、指标和观测语义</caption>
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </row>
  <grid columns={2} gap={2}>
    <grid-item>
      <box border radius="md" padding={2} align="center">
        **P0-02**

        高角度状态可维持性
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={2} align="center">
        **PLAN P2**

        减速与接触连续性诊断
      </box>
    </grid-item>
  </grid>
  <row justify="center">
    <caption>共享数据，分别取证，联合对账</caption>
  </row>
  <row justify="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </row>
  <box border radius="md" padding={2} align="center">
    **P0-03 + P0-04**

    <caption>λ 标定、冻结配对评估与验收条件</caption>
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </row>
  <box border radius="md" padding={2} align="center">
    **P0 全门验收**
    <caption>PASS 后才准入 θ 课程训练</caption>
  </box>
</card>

PLAN P2 已授权，因此不需要重新立项。它只负责提供诊断证据，不因此取得修改课程、调整物理参数或开展训练的授权。

在 P0-01 尚未完成时，可以整理既有接触日志，但不可基于未经确认的指标语义作出正式减速归因。

---

## 最终裁决汇总

| 问题 | 裁决 | 一句最终理由 |
|---|---|---|
| **(a)** 奖励审计设计 | <text color="warning" weight="medium">REVISE</text> | 修正 Spearman 符号、相对奖励优势及三态门禁，审计不能直接证明策略能力不足。 |
| **(b)** 文献依据 | <text color="success" weight="medium">CONFIRM</text> | Skalse 与 Pan 的理论及实证研究直接支持排序反转审计，并否定正相关即可证明对齐。 |
| **(c)** 48 episode | <text color="warning" weight="medium">REVISE</text> | 优先精确离线重算，按实际数据缺失确定重放预算，而非默认新增 48 episode。 |
| **(d)** 干预次序 | <text color="success" weight="medium">CONFIRM</text> | 保留双诊断先行、单变量随后，但制动是主要损失项仍属待测假设。 |
| **(e)** 新干预族 | <text color="warning" weight="medium">REVISE</text> | 缺少兼顾步态稳定性、首米收益和仓内新颖性的充分证据，本轮不新增。 |
| **(f)** P0 完备性 | <text color="warning" weight="medium">REVISE</text> | 补齐奖励接线非空测试、有效进展约束、初始化等价及 OBS 分量级对账。 |
| **(g)** Wheel 诊断次序 | <text color="success" weight="medium">CONFIRM</text> | P0-01 优先，P2 与 P0-02 并行取证，无需等待整个 P0 关闭。 |

**证据等级维持 `CROSS_MODEL_CHALLENGED`。** 本轮确认的是诊断设计及其依赖关系，不是对 Sprint 首米或 Wheel 接触杠杆的实证确认。未核验仓库源码、原始 rollout 与完整历史干预矩阵，因此不提升仓内已有证据等级，不新增训练授权，不重开已关闭事项。
