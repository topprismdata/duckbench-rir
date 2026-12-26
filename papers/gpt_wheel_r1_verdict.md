<!-- GPT round-1 verdict for papers/gpt_wheel_question.md | conv 6b163f9f-79c0-83e9-9759-bf829cded69e | source: backend-api node i=8 (8751 chars, complete 一-八+最终裁决); node i=9 (5977)=truncated suffix dropped; node i=3 (78)=preamble dropped | extracted 2026-12-07 -->
# Wheel 平衡角机制评审 · 第一轮裁决

<badge color="warning">APPROVE_WITH_CONDITIONS</badge> <text color="secondary" inline size="sm">机制假说可检验；尚未达到因果确认</text>

## 一、最终选择：C 为主刀，G 为实施手段

**选择 C：更换 warm-start 的步态盆地。**

具体选择不是简单从零训练，而是：

**利用纪录轨迹提供的高轮缘角运动学参考，构建一个不同于现有 uphill-runner 的初始化策略，再使用原始 PPO reward 训练。**

G（步态/姿态）作为 C 的初始化实现，不另外增加永久性的姿态奖励。

我不选 A、B、D、E、F 作为主实验。

<box border radius="lg" padding={3} gap={2}>
  <text weight="medium" size="sm">当前机制判断</text>
  <grid columns={2} gap={3}>
    <grid-item>
      <text color="secondary" size="xs">现有策略 · 第一圈末段</text>
      <title size="xl" color="default" tabularNums>24.9°</title>
      <text color="secondary" size="xs">0.698 m/s</text>
    </grid-item>
    <grid-item>
      <text color="secondary" size="xs">纪录轨迹 · 第一圈末段</text>
      <title size="xl" color="default" tabularNums>30.6°</title>
      <text color="secondary" size="xs">0.826 m/s</text>
    </grid-item>
  </grid>
  <divider color="subtle"/>
  <text size="sm">核心假说 H1：现有 warm-start 把 policy 引向约 25° 的稳定运动模式，而不是物理世界只能允许 25°。真正需要改变的是可到达的运动状态与动作序列，而非继续放大已经存在的奖励项。</text>
</box>

不过，送审材料中有三处推理需要修正，否则可能把下一轮带向错误方向。

## 二、证据复核：三项重要修正

### 1. 平衡角可以解释速度差，但尚不能证明全部因果

你的公式成立：

\[
v_{\rm eq}(\theta)=\frac{0.475}{0.9}(3.43\sin\theta-0.12)
\]

<Chart content={{"chartType":"line","meta":{"title":"轮缘角与理论平衡速度","description":"根据提交的物理公式计算；标记为送审测量值的点不代表模型预测"},"xKey":"angle","series":[{"dataKey":"equilibrium","label":"理论平衡速度","valueSuffix":" m/s"},{"dataKey":"measured","label":"实测速度","valueSuffix":" m/s"}],"yAxisMin":0.5,"yAxisMax":1,"data":[{"angle":18,"equilibrium":0.496},{"angle":20,"equilibrium":0.555},{"angle":22,"equilibrium":0.615},{"angle":24.9,"equilibrium":0.698,"measured":0.698},{"angle":27,"equilibrium":0.759},{"angle":28.5,"equilibrium":0.802},{"angle":30.6,"equilibrium":0.858,"measured":0.826},{"angle":33,"equilibrium":0.923},{"angle":35,"equilibrium":0.975}]}}/>

理论预测从 24.9° 到 30.6° 增加约 0.160 m/s，实测增加 0.128 m/s。

这有力支持角度—速度的物理关联，但还不是完整因果证明。需要区分：

- **状态关系**：更大的角度通常意味着更大的重力驱动力。
- **控制能力**：鸭子是否能够维持更大角度，同时产生足够的接触力和合理步态？
- **完成时间**：更大的稳态速度是否抵得过到达该姿态所需的时间和稳定性成本？

特别是动态平衡式中还有加速项。仅凭稳态近似，不能排除接触模式、姿态周期及启动加速的影响。

### 2. 纪录的 30.6° 是目标特征，不应冻结为最优控制目标

纪录第一圈末 3 s 的均值为 30.6°，标准差 1.9°。

这表示它在一个较高的角度区间运动，而非固定维持 30.6°。

更重要的是，你给出的纪录 t≥5 s 均值只有 27.5°，末 3 s 均值 25.5°，说明它具有明显的非稳态运动。

因此，正确的目标应该是：

**提升第一圈的有效角度、速度及完成表现，而不是强迫 policy 长时间固定在 30°。**

### 3. Actor 没有直接角度观测，不等于对角度完全失明

你列出的 61 维观测中，有：

- 机体姿态相关的 \(R^T\)
- gyro
- 关节位置和速度
- 上次动作
- head EMA 和 body 状态

这些可能间接编码轮缘角、接触变化或者攀爬阶段。

因此目前只能下结论：

**Actor 缺少显式轮缘角测量，但是否具有足够的间接可观测性，尚未验证。**

如果它能够利用已有观测识别高角度状态，C 很可能有效；如果不能，训练出高角度策略后仍可能无法稳定维持。

另外，angle reward 在 28.5° 以上饱和，不能推出高角度行为只能由 metric 项或步态副产品驱动。其他奖励项、轨迹的累计回报以及策略对未来状态的影响仍然存在。状态奖励对角度的局部导数和 PPO 的策略梯度不是同一个量。<Cite refs={["turn757106search5","turn757106search8"]}/>

---

## 三、其余候选为什么可能失败

| 候选 | 裁决 | 主要原因 |
|---|---|---|
| A 解饱和 | 暂不执行 | 24.9° 仍在未饱和区，未触及主要瓶颈 |
| B θ-floor | **REJECT** | 低角度塌陷的前提已被同窗口证据推翻 |
| C 换 warm-start | **选择** | 直接检验是否被既有步态初始化限制 |
| D INIT_STD↑ | 暂缓 | 随机探索不保证找到协调的高角度步态 |
| E θ-curriculum | 第二优先 | 可能有效，但改变奖励后难区分激励与步态机制 |
| F PPO 旋钮 | 暂缓 | 若可达状态未被探索到，调优化器无法保证突破 |
| G 姿态/步态 | 并入 C | 不直接新增永久 reward，而是用于构造不同初始化 |

### 为什么重加权全部停在约 5.30 s？

我给出三个竞争性解释，而不直接宣布局部最优已被证实。

**H1：运动模式锁定（主假说）**

现有 warm-start 的动作分布反复进入相同的约 25° 运动模式。增大速度、角度或进度奖励主要改变该模式内部的动作，而不是发现另一个能维持更高角度的协调步态。

**H2：Actor 状态信息不足**

高角度步态需要随轮缘位置改变支撑方式，但 actor 对关键状态的间接估计不足。结果是探索时偶尔到达高处，却无法形成稳定、可重复的控制规律。

**H3：奖励与最优动作发生冲突**

更高角度虽然提升驱动速度，却可能暂时增加 lateral、smooth、跌倒或其他代价。当前策略有理由停在较低角度，即使该行为最终无法实现最快成绩。

目前 H1 最值得优先检验，但 H2、H3 尚未被排除。

此外，r35/r36 的实验排除了若干具体配置，**并未在数学意义上证伪全部奖励设计**。尤其是 `signed_progress=200` 失败，并不能证明所有课程学习或所有非线性奖励都无效。

## 四、选定实验：WHEEL-C1 · Reference-Guided Warm Start

<badge color="secondary">PROPOSED · NOT_RUN</badge>

### 4.1 只改变初始化，不改变正式任务

实验采取两阶段：

<box border radius="lg" padding={3} gap={2}>
  <list connector="solid" marker="number" gap={3}>
    <list-item>
      **阶段 P：构造另一种步态初始化**

      从纪录第一圈提取 14 个关节的运动学轨迹，进行可行性验证，再用短暂的参考跟踪训练得到新初始化。

      这一步的辅助目标只用于学习不同的动作模式，不作为最终 reward。
    </list-item>
    <list-item>
      **阶段 R：恢复原始 PPO**

      从新初始化出发，恢复冻结的原 reward、原 PPO 配置、原环境和原 actor 输入，训练并记录完整学习曲线。

      对照分支使用现有 warm-start，训练预算、优化器、环境与选模规则一致。
    </list-item>
    <list-item>
      **阶段 G：冻结 checkpoint 后做配对验证**

      先按预注册规则选择候选 checkpoint，然后在 seeds 8–39 上与冻结基线配对检验。

      不允许根据 S 池测试结果重新挑选 checkpoint。
    </list-item>
  </list>
</box>

这里有一个技术前置条件：你现在拥有的是纪录的 qpos 轨迹，**不是参考策略的动作标签**。

因此不能直接把 qpos 当作 PPO action 做行为克隆。

需要先确认低层动作接口。如果是关节位置目标，可以用参考关节位置构造 tracking controller；如果是力矩等其他动作，则必须建立相应的动力学可执行跟踪方案。

任何参考跟踪控制器都必须在真实模拟里闭环滚动验证，不能只证明能够拟合轨迹曲线。训练 privileged teacher 再蒸馏到原 61 维 actor 是可行的备选实现，但必须验证蒸馏后仍能保持高角度行为。<Cite refs={["turn757106search1","turn757106search11"]}/>

**可行性 STOP 条件：** 若无法在原物理环境中复现高角度运动，或新策略只能依赖额外特权输入运行，本实验不能进入正式 paired gate。

### 4.2 冻结实验变量

| 项目 | 对照 | C1 实验 |
|---|---|---|
| 环境与物理参数 | 原版 | 相同 |
| Actor 输入 | 61 维 | 相同 |
| 正式 reward | 原版 | 相同 |
| PPO 超参数 | 原版 | 相同 |
| Warm-start | uphill-runner | 参考引导新初始化 |
| 正式训练预算 | 相同 | 相同 |
| Checkpoint 选择 | 预注册规则 | 同一规则 |
| 验证 seeds | 8–39 | 8–39 |

对照需要匹配正式 PPO 训练预算。C1 的参考引导阶段属于额外训练成本，必须单独报告，不能把它包装成同等总算力实验。

因此本轮检验的是**更换初始化的效果**，而不是同等算力条件下的效率优势。

## 五、预期机制与可证伪预测

下面是实验预测，不是已经测得的结果。

<box border radius="lg" padding={3} gap={2}>
  <text weight="medium">C1 成功时应该看到的变化</text>
  <grid columns={2} gap={3}>
    <grid-item>
      <caption>第一圈末 3 s 平均角度</caption>
      <title size="lg" tabularNums>24.9° → 28–31°</title>
      <caption>机制目标区间</caption>
    </grid-item>
    <grid-item>
      <caption>第一圈末 3 s 轮缘速度</caption>
      <title size="lg" tabularNums>0.698 → 0.78–0.84</title>
      <caption>m/s，预测区间</caption>
    </grid-item>
    <grid-item>
      <caption>第一圈完成时间</caption>
      <title size="lg" tabularNums>向 4.6 s 靠近</title>
      <caption>不作为本轮硬门槛</caption>
    </grid-item>
    <grid-item>
      <caption>失败与跌倒</caption>
      <title size="lg">不得恶化掩盖收益</title>
      <caption>同时记录完成率与尾部表现</caption>
    </grid-item>
  </grid>
</box>

我预期有效机制首先表现为：

1. 在早期爬升过程中，角度上升速度变快，或者策略更早进入 28° 以上的区域。
2. 高角度并非一次性尖峰，而是能伴随稳定轮缘速度维持一定时间。
3. 随着角度提高，速度的变化符合重力—摩擦模型的数量级。
4. 最终完成时间改善，而不只是轮缘角提高。

为防止出现时间窗口选择偏差，建议同时报告三组指标：

- 固定绝对时间窗口：例如 t=1.6–4.6 s；
- 完成对齐窗口：每条轨迹的 `[finish_t−3, finish_t]`；
- 按第一圈轮铰进度归一化的窗口。

第三组尤其重要，因为更快的策略在同一时间可能已经走过不同的圆周位置。非完赛轨迹必须单独报告，不能因为没有完成时刻就从总体统计中消失。

### 5.1 正式通过判据：绝不修改

令

\[
\Delta_i=T_{\mathrm{C1},i}-T_{\mathrm{base},i}
\]

对于每个 seed，按冻结规格计算第一圈时间，未完成按 15 s 处理。

<box border radius="lg" padding={3} gap={2}>
  <text weight="medium">S 池正式 PASS</text>
  <row align="center" gap={2}>
    <icon name="check-circle-2" color="success"/>
    Paired seeds = 8–39，共 32 个
  </row>
  <row align="center" gap={2}>
    <icon name="check-circle-2" color="success"/>
    95% CI 完全低于 0
  </row>
  <row align="center" gap={2}>
    <icon name="check-circle-2" color="success"/>
    <math value={String.raw`\overline{\Delta}\leq-0.084\ \mathrm{s}`}/>
  </row>
  <caption>只把显著提速判为成功。显著变慢即使达到绝对差门槛，也不能作为成功。</caption>
</box>

其他条件保持原冻结文件约定，包括置信区间算法，不临时改成另一个 CI 方法。

这里需要特别强调，**机制验证成功与竞赛成绩 PASS 是两个不同结论**。

| 结果 | 机制判断 | 成绩裁决 |
|---|---|---|
| 角度 ≥28°，速度增加，时间过门 | 支持 H1 | PASS |
| 角度 ≥28°，速度增加，时间未过门 | 高角度机制部分成立 | FAIL |
| 角度 ≥28°，速度不升 | 平衡模型不足以解释实际动态 | FAIL |
| 角度未升，时间改善 | 改善来自其他机制 | 按成绩门裁决，不能归功于高角度 |
| 角度未升，时间未改善 | C1 未突破原行为模式 | FAIL |

机制目标 28–31° 是诊断用的预注册预测区间，不替代冻结成绩门槛。

## 六、最关键的额外证伪：高角度能否被原 actor 控制？

在正式启动 C1 前，我建议做一个独立的只读诊断，并把它作为证据包的一部分。

**问题不是 actor 有没有直接看到 θ，而是同样的 actor 观测能否区分需要不同动作的轮缘状态。**

可利用模拟器状态快照，在尽可能控制机体姿态、关节配置和运动状态的条件下，构造不同轮缘角的成对状态，检查：

- 61 维 actor obs 的变化；
- 现有策略动作差异；
- 两个状态下动作执行后的接触与稳定性变化。

如果某些状态在 actor 观测上高度相似，却要求明显不同的控制动作，那么 H2 就有了支持证据。

但需要注意：物理上合法的高角度状态不能通过任意修改一个 qpos 数值获得，必须验证约束、接触和状态一致性。

这个诊断仍然不能单独证明部分可观测性导致了成绩瓶颈；它只判断这一解释是否值得升级为下一轮主假说。

## 七、关于 4.53 s 纪录，需要保留一个证据边界

你提供的纪录轨迹第一圈为 **4.62 s**，挑战纪录成绩为 **4.53 s**。

两者相差 0.09 s。现有材料不能证明这条 4.62 s 轨迹就是产生 4.53 s 纪录成绩的对应赛道/种子轨迹。

同样，你的 5.12 s 是 census 最佳 seed24，而 5.248 s 是官方最佳成绩。

这些不能直接合并为严格配对的策略差距。

因此：

- 30.6° 对 24.9° 是有价值的第一圈机制线索；
- 0.826 对 0.698 m/s 是有价值的速度线索；
- 但不能据此宣称 4.53 s 对 5.12 s 的全部 0.59 s 差距已经得到因果分解。

我建议先将它定性为 **MECHANISM_SUPPORTED / CAUSAL_ATTRIBUTION_OPEN**。

## 八、五项自审结论

| 检查 | 结果 |
|---|---|
| 物理公式和数量级 | PASS |
| 同窗口比较 | PASS_WITH_LIMITATIONS：仍需补全两方相同窗口聚合 |
| Reward 饱和与 PPO 梯度推断 | 原结论过强，已修正 |
| Actor 可观测性 | OPEN |
| C1 能否独立证伪 | 有条件成立，需先验证参考轨迹可执行性 |

## 最终裁决

**APPROVE_WITH_CONDITIONS：批准 C1 的实验设计与可行性诊断，不直接批准无门槛的长时训练或竞赛提交。**

执行顺序冻结为：

1. 确认纪录轨迹的 qpos 映射和可执行跟踪方法。
2. 验证是否能够在原物理模型中实现高角度的有效运动，而不是仅拟合关节曲线。
3. 固定初始化、正式训练预算、checkpoint 选择规则及机制统计窗口。
4. 对照原 warm-start，用原 reward 训练。
5. 在冻结 seeds 8–39 上执行正式 paired gate。

**如果 C1 产生 28–31° 的可维持高角度、轮缘速度明显提高，并通过 −0.084 s 的统计门槛，那么“原初始化步态限制了更快策略的发现”将获得强支持。**

如果角度提高而成绩不提高，下一轮优先检查启动阶段成本、接触动力学和 reward 冲突，而不是继续提高 θ 目标。

如果连可执行的高角度初始化都无法构建，当前最值得重开的便是 G 的运动学与接触机制，而不是 PPO 学习率。

这一轮的核心改变应当是：**从修改策略想要什么，转向验证策略能否做到什么。**