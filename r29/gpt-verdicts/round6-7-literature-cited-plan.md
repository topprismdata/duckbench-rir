---

# 二、Q-A：大batch需要update-scale补偿，如何低成本判别？

## 2.1 先明确 Hilton 理论与你当前实现的关系

我赞成你提出的联合设计方向，但需要区分三个概念：

| 机制 | 含义 |
|---|---|
| Adaptive LR | 根据KL反馈调整优化器步长 |
| Batch scaling | 改变每次采样或梯度优化的数据量 |
| Proximal / behavior policy decoupling | 将控制更新幅度的策略与生成经验的策略分离 |

Hilton的主要贡献是第三项，而不只是第一项。

其论文摘要明确指出：

> because of how they control the size of policy updates.

出处：Hilton et al., 2022，*Batch size-invariance for policy optimization*，NeurIPS，[arXiv:2110.00641](https://arxiv.org/abs/2110.00641)，Abstract。<Cite ref="turn347264search2"/>

值得注意的是，此前审阅的 DuckBench MLX 实现已经存在 `decoupled` 及 importance weight correction 相关代码，并直接引用Hilton论文。

所以当前kit可能已经使用了部分Hilton机制。必须先确认它在各个历史batch实验中是否实际启用。

**不能简单将P1′的19毫秒收益解释成Hilton理论已经在DuckBench得到验证。**

可迁移性限制：Hilton讨论的是特定意义上的batch不变性及相应缩放规则。当前P1′采用每minibatch KL控制学习率，它不是论文完整算法的等价实现。

---

## 2.2 不需要2×3，先做2×2

你已经有r25的32k fixed/adaptive对照。如果能够严格复用，那么只需要补16k的两个实验臂。

<box border radius="lg" padding={3} gap={3}>
  <title>低成本Batch × Update-scale交互判别</title>
  <table>
    <table-row>
      <table-cell/>
      <table-cell>Fixed LR</table-cell>
      <table-cell>Adaptive DKL 0.01</table-cell>
    </table-row>
    <table-row>
      <table-cell>**16k**</table-cell>
      <table-cell>
        <title size="lg">待测</title>
        <caption>5 min</caption>
      </table-cell>
      <table-cell>
        <title size="lg">待测</title>
        <caption>5 min</caption>
      </table-cell>
    </table-row>
    <table-row>
      <table-cell>**32k**</table-cell>
      <table-cell>
        <title size="lg">2.380</title>
        <caption>E02 P0</caption>
      </table-cell>
      <table-cell>
        <title size="lg">2.361</title>
        <caption>E02 P1′</caption>
      </table-cell>
    </table-row>
  </table>
  <divider/>
  <caption>历史32k两臂可复用的前提：相同起点、Adam状态、训练种子、评价协议和checkpoint选择规则。</caption>
  <row>
    <box flex={1}>
      <caption>已有证据</caption>
      <title size="xl">10 min</title>
    </box>
    <box flex={1}>
      <caption>新增训练</caption>
      <title size="xl">10 min</title>
    </box>
  </row>
</box>

定义：

\[
G(B)=T_{\mathrm{fixed},B}-T_{\mathrm{adaptive},B}
\]

\(G(B)\)越大，代表Adaptive在对应batch下的增量收益越大。

交互效应定义为：

\[
I=G(32k)-G(16k)
\]

现有数据：

\[
G(32k)=2.380-2.361=0.019
\]

{@body const [fixed16,setFixed16]=DIL.useState("2.380")}
{@body const [adaptive16,setAdaptive16]=DIL.useState("2.370")}
{@body const gain16=Number(fixed16)-Number(adaptive16)}
{@body const interaction=.019-gain16}
<card gap={3}>
  <title>Batch × Adaptive交互判别器</title>
  <caption>32k使用已报告实测值；16k预填为假设数据，请用未来实测值替换。</caption>
  <grid columns={2} gap={2}>
    <grid-item>
      <label>16k Fixed（s）</label>
      <input inputType="number" value={fixed16} onChange={setFixed16}/>
    </grid-item>
    <grid-item>
      <label>16k Adaptive（s）</label>
      <input inputType="number" value={adaptive16} onChange={setAdaptive16}/>
    </grid-item>
  </grid>
  <grid columns={2} gap={3}>
    <grid-item>
      <caption>16k增量收益</caption>
      <title size="xl">{(gain16*1000).toFixed(1)} ms</title>
    </grid-item>
    <grid-item>
      <caption>32k增量收益</caption>
      <title size="xl">19 ms</title>
    </grid-item>
  </grid>
  <divider/>
  <caption>交互项 I</caption>
  <title size="2xl">{interaction>=0?"+":""}{(interaction*1000).toFixed(1)} ms</title>
  {#if interaction>=.01-1e-8}
    <text color="success">符合大batch下Adaptive收益增大的筛选假设。</text>
  {:else if interaction<=-.01+1e-8}
    <text color="warning">观察方向与假设相反。</text>
  {:else}
    <text color="secondary">当前差异不足以确认有意义的交互效应。</text>
  {/if}
  <caption>±10ms为建议工程筛选阈值，并非统计显著性界限。</caption>
</card>

### 判别规则（经验判断）

| 实测交互项 | 裁决 |
|---|---|
| I≥0.010 s | 大batch补偿假设获得探索性支持 |
| −0.010 s＜I＜0.010 s | 暂未发现有意义的交互 |
| I≤−0.010 s | 观察方向与预期相反 |

需要注意，16k与32k应明确由何种配置产生。

如果都采用256 envs，分别使用64与128 rollout steps，那么batch与采样时域同时改变。这时结论只能限定在这两种采样配置之间，不能单独归因于batch。

若要优先隔离单环境轨迹长度，则使用256和512 envs、固定64 rollout steps；但并行环境数量也会影响样本相关性与机器吞吐。

这两个估计目标必须在预注册时明确选择。

---

## 2.3 能否用 KL 和 clip_frac 预测有效进展？

可以用作诊断，但不能替代真实对照。

我建议引入三个量。

### 指标A：真正进入PPO裁剪平坦区的比例

令概率比率为 \(r_i\)，优势为 \(A_i\)。

\[
C_{\mathrm{active}}=
\frac1N\sum_i
\mathbf1[
(A_i>0\land r_i>1+\epsilon)
\lor
(A_i<0\land r_i<1-\epsilon)
]
\]

它比单纯判断ratio是否超界更加接近实际surrogate裁剪行为。

### 指标B：优势加权裁剪比例

\[
C_A=
\frac{
\sum_i|A_i|\mathbf1[\mathrm{active\ clip}]
}{
\sum_i|A_i|
}
\]

即使30%的样本触发裁剪，也可能仅对应很小比例的优势权重；反过来也可能成立。

该量仍不是实际梯度损失比例，因为还需要考虑样本梯度方向及网络参数共享。

### 指标C：策略更新效率

定义一个探索性诊断量：

\[
\eta_{\mathrm{KL}}=
\frac{T_{\mathrm{before}}-T_{\mathrm{after}}}
{\sum_k KL_{\mathrm{final},k}}
\]

同时报告：

\[
\eta_{\mathrm{wall}}=\frac{\Delta T}{\Delta t}
\]

\[
\eta_{\mathrm{update}}=\frac{\Delta T}{N_{\mathrm{actor\ steps}}}
\]

其中累积KL不是严格的策略路径距离，因此第一个指标只能用于辅助比较。

**经验判断：**如果大batch在Fixed LR下表现出较低的单位更新收益及较高裁剪损失，而Adaptive能同时改善实际成绩和这些诊断指标，那么补偿机制更可信。

但KL低、clip低也可能意味着学习基本停止，所以不得将这些代理指标单独作为成功标准。

**Q-A最终裁决：优先补16k两臂，新增10分钟；暂不做完整8k/16k/32k × 2扫描。**

---

# 三、Q-B：N1与P1′是否正交？

**答案：理论上不是完全正交，工程实现上又不是同一个机制。**

## 3.1 文献依据

Wang、He、Tan，2020，*Truly Proximal Policy Optimization*，UAI，PMLR 115:113–122。

[论文原文](https://proceedings.mlr.press/v115/wang20b.html)，[arXiv:1903.07940](https://arxiv.org/abs/1903.07940)。

位置：Abstract。

逐字引用：

> PPO could neither strictly restrict the probability ratio as it attempts to do nor enforce a well-defined trust region constraint

<Cite ref="turn519505search1"/>

这篇论文非常直接地解释了为什么clip阈值不能被视为KL控制的等价替代。

原始PPO论文也将clipped surrogate与adaptive KL penalty分别放在§3和§4讨论，允许将两者作为不同或组合的更新控制方法。<Cite refs={["turn347264academia50","turn347264search54"]}/>

**可迁移性限制：**Wang等人研究标准PPO及其信赖域改进；DuckBench使用的则是MLX中的KL自适应LR，而不是直接在loss中添加KL penalty。因此可以迁移两种机制不同的理论认识，不能照搬其改进算法的性能结论。

## 3.2 两者到底有什么不同？

<box border radius="lg" padding={3} gap={3}>
  <svg viewBox="0 0 340 190" width="100%">
    <rect x="92" y="5" width="156" height="32" rx="5" fill="#829bb515" stroke="#829bb5"/>
    <text x="170" y="25" fontSize="12" textAnchor="middle" fill="currentColor">当前策略梯度</text>
    <path d="M170 37V51H82V65M170 51H258V65" stroke="#829bb5" fill="none"/>
    <rect x="10" y="65" width="144" height="57" rx="5" fill="#6493be16" stroke="#6493be"/>
    <text x="82" y="83" fontSize="12" fontWeight="600" textAnchor="middle" fill="currentColor">Clip ε</text>
    <text x="82" y="100" fontSize="10" textAnchor="middle" fill="currentColor">改变样本优化目标</text>
    <text x="82" y="113" fontSize="10" textAnchor="middle" fill="currentColor">可能改变梯度方向</text>
    <rect x="186" y="65" width="144" height="57" rx="5" fill="#42988b16" stroke="#42988b"/>
    <text x="258" y="83" fontSize="12" fontWeight="600" textAnchor="middle" fill="currentColor">Adaptive KL</text>
    <text x="258" y="100" fontSize="10" textAnchor="middle" fill="currentColor">调节优化器学习率</text>
    <text x="258" y="113" fontSize="10" textAnchor="middle" fill="currentColor">反馈控制更新幅度</text>
    <path d="M82 122V139H170M258 122V139H170V150" stroke="#829bb5" fill="none"/>
    <rect x="92" y="150" width="156" height="32" rx="5" fill="#b49b7518" stroke="#b49b75"/>
    <text x="170" y="170" fontSize="12" textAnchor="middle" fill="currentColor">更新后的策略分布</text>
  </svg>
</box>

即使两种方法最终产生相同平均KL，仍可能具有不同的：

- 状态级动作变化；
- 动作维度变化；
- 正负优势样本权重；
- 梯度方向；
- Adam历史矩状态；
- 运动轨迹。

因此，**相同KL和clip_frac轨迹，加上相同成绩，不足以证明两者是同一个机制。**

它只能支持二者在当前实验条件下具有相似的外部效果。

## 3.3 我建议的可证伪设计

如果历史E02的P0和P1′可以复用，那么用新增10分钟即可补齐一个真正有意义的2×2实验。

| Clip阈值 | Fixed LR | Adaptive DKL 0.01 |
|---|---|---|
| 0.20 | 2.380（已有） | 2.361（已有） |
| 0.10 | 5 min | 5 min |

四臂全部从E02的同一原始2.38 checkpoint分出，而不是从已经优化过的P1′终点分出。

设：

\[
I_C=
T_{0.20,A}-T_{0.10,A}
-
(T_{0.20,F}-T_{0.10,F})
\]

它测量降低clip阈值在Adaptive和Fixed条件下的收益差异。

| 结果模式 | 初步判断 |
|---|---|
| Clip单独有效，组合几乎无新增收益 | 两者可能存在机制重叠 |
| Clip单独有效，组合继续改善 | 存在互补作用的证据 |
| Clip单独无效，组合有效 | 存在条件性交互 |
| Clip与Adaptive组合退化 | 可能出现过度限制更新 |

进一步建议用同一批已保存的观测、动作和advantage做离线梯度诊断：

\[
\cos(g_{0.1},g_{0.2})
=\frac{g_{0.1}\cdot g_{0.2}}
{\|g_{0.1}\|\|g_{0.2}\|}
\]

如果在实际进入裁剪区的更新中，梯度方向明显不同，就可以反驳「降低clip只是等效降低LR」的强假设。

注意应使用更新过程中已经发生概率比率偏移的checkpoint。只在第一步、ratio约等于1时比较，两种clip阈值可能天然没有差别，无法回答问题。

### 机制重叠判据（经验判断）

预先登记：

| 观察项 | 建议口径 |
|---|---|
| KL轨迹 | 同一统计窗口 |
| Clip fraction | 统一ε=0.2诊断阈值 |
| 有效裁剪 | Advantage加权 |
| 梯度方向 | 相同batch上的余弦相似度 |
| 策略变化 | 固定观测集动作均值变化 |
| 竞赛结果 | 统一种子及checkpoint选择 |

满足以下条件，才可以登记为「本地有效机制高度重叠」：

1. Clip单独干预产生与Adaptive相似的更新变化；
2. 梯度及动作变化方向接近；
3. 组合没有超过预登记的最小增量收益；
4. 至少有独立训练种子重复支持。

即便满足，也不应登记为数学等价。

### Q-B优先级裁决

若只能做一个：

**先做X0，再做Adaptive复现，之后做N1。**

N1本身建议由原来的0.1/0.2/0.25三臂扫描，改为上述Fixed/Adaptive × Clip 0.1/0.2因子实验。

0.25留到下一阶段。

这样新增10分钟就可以同时回答clip敏感性及其与Adaptive的机制交互，比单纯寻找最优阈值更有科学价值。

---

# 四、Q-C：N5速度课程的kit侧最小实现

本轮我实际读取了GitHub提交树：

`685af768a4499a1c0c8f355898a0d7edd836f475`

以及对应版本的四份源码：

- [capA.py](https://github.com/topprismdata/duckbench-rir/blob/685af768a4499a1c0c8f355898a0d7edd836f475/duck-rl/configs/e4/capA.py)
- [lab/learn.py](https://github.com/topprismdata/duckbench-rir/blob/685af768a4499a1c0c8f355898a0d7edd836f475/duck-rl/lab/learn.py)
- [train.py](https://github.com/topprismdata/duckbench-rir/blob/685af768a4499a1c0c8f355898a0d7edd836f475/duck-rl/train.py)
- [duck_rl/budget.py](https://github.com/topprismdata/duckbench-rir/blob/685af768a4499a1c0c8f355898a0d7edd836f475/duck-rl/duck_rl/budget.py)

下面的接口建议基于这些实际源码。

## C1. 真实前向速度：直接复用capA现有状态列

确认你的方案。

`capA.py:29` 已经存在：

```python
fwd = (s["disp"][:, 0] - s["prev_disp"][:, 0]) / 0.02
```

所以没有必要新增观测列，也没有必要引入另一套速度估计。

使用这个现有的起始朝向位移差分量作为训练速度信号，保持其坐标系及采样周期语义一致。

当前capA奖励已经包含：

| 奖励项 | 实际配置 |
|---|---:|
| w_metric | 2.0 |
| w_prog | 2.0 |
| w_finish | 5.0 |
| w_time | 0.5 |
| fall_pen | 2.0 |
| w_head | 0.5 |
| w_smooth | 0.2 |

而且当前密集progress奖励已经使用前向速度，裁剪上限为2.5m/s。

这意味着课程奖励不能只是重复提供另一个无约束的速度奖励，否则我们可能再次回到此前已经尝试过的奖励幅度搜索。

### 需要补两个数据门禁（经验判断）

- 确认reset后首个transition的`prev_disp`有效，不产生跨episode差分。
- 课程项仅作用于尚未完赛、有效运动的合法transition。

当前读取范围没有独立核验`disp`和`prev_disp`的底层reset实现。因此这个接口选择成立，但其边界状态仍需执行侧确认。

---

## C2. 课程究竟应该发生在什么阶段？

我重新审视了上一轮的课程设计。

**不建议使用稳态速度中位数作为起步阶段的瞬时速度要求。**

因为这样会要求机器人在尚未完成起步时达到稳态速度，很可能人为制造不合理的早期惩罚。

我建议使用一个从基线轨迹推导的加速速度包络。

<box border radius="lg" padding={3} gap={2}>
  <title>最小速度课程：逐步提高加速包络</title>
  <svg viewBox="0 0 340 190" width="100%">
    <path d="M35 12V157H325" stroke="currentColor" strokeOpacity=".4" fill="none"/>
    <rect x="35" y="15" width="167" height="142" fill="#6493be09"/>
    <path d="M35 154C55 121 82 82 122 64S175 51 202 50S280 49 325 49" stroke="#829bb5" strokeWidth="2.5" strokeDasharray="5 4" fill="none"/>
    <path d="M35 154C55 115 82 73 122 55S175 44 202 43S280 43 325 43" stroke="#6493be" strokeWidth="2" fill="none"/>
    <path d="M35 154C55 108 82 65 122 46S175 34 202 33S280 33 325 33" stroke="#42988b" strokeWidth="2" fill="none"/>
    <path d="M202 15V157" stroke="#829bb5" strokeDasharray="3 4"/>
    <text x="119" y="28" fontSize="11" textAnchor="middle" fill="currentColor">加速课程作用窗口</text>
    <text x="263" y="141" fontSize="10" textAnchor="middle" fill="currentColor">原capA主导</text>
    <text x="35" y="174" fontSize="10" fill="currentColor">0s</text>
    <text x="202" y="174" fontSize="10" textAnchor="middle" fill="currentColor">1.5s</text>
    <text x="325" y="174" fontSize="10" textAnchor="end" fill="currentColor">完赛</text>
  </svg>
  <row align="center" gap={2}>
    <box size="9px" background="#829bb5"/>
    <caption>基线速度包络</caption>
    <box size="9px" background="#6493be"/>
    <caption>课程一级</caption>
    <box size="9px" background="#42988b"/>
    <caption>课程二级</caption>
  </row>
  <caption>示意曲线，不是2.36策略的实测数据。1.5秒为待冻结的工程候选窗口。</caption>
</box>

定义基线包络：

\[
v_{\mathrm{ref},0}(t)
=Q_{50}\{v_j(t):j\in S_{\mathrm{dev}}\}
\]

课程目标：

\[
v_{\mathrm{ref},k}(t)
=(1+\delta_k)v_{\mathrm{ref},0}(t)
\]

例如：

| Level | 相对基线速度目标 |
|---|---:|
| 0 | 100% |
| 1 | 102.5% |
| 2 | 105% |
| 3 | 107.5% |

这些增量全部属于**经验判断**，并非论文规定的课程等级。

### 文献依据

Margolis et al., 2022，*Rapid Locomotion via Reinforcement Learning*，RSS，[arXiv:2205.02824](https://arxiv.org/abs/2205.02824)。

位置：Abstract。

逐字引用：

> an adaptive curriculum on velocity commands

<Cite ref="turn519505academia60"/>

**可迁移性限制：**Margolis通过扩大四足速度命令课程获得高速运动能力。这里提出的是固定计时任务中的训练奖励包络课程，不是原论文的速度命令课程直接复现。

我同意你对IJRR具体公式保持UNVERIFIED的处理。本轮不以尚未独立定位的公式作为工程实施依据。

---

## C3. 奖励函数接口建议

建议新增配置文件，而不直接改写已冻结的capA。

```python
# configs/e4/capA_curriculum.py
# Proposed interface: not yet implemented.

import numpy as np
from configs.e4 import capA

DT = 0.02

CURRICULUM = {
    "version": "speed-envelope-v1",
    "phase_end_s": 1.5,
    "levels": [0.0, 0.025, 0.05, 0.075],
}

def reward(s, p):
    terms = capA.reward(s, p)

    fwd = (
        s["disp"][:, 0]
        - s["prev_disp"][:, 0]
    ) / DT

    # Supplied by a frozen training-time resource.
    v_ref = speed_envelope(
        s["t"], p["curriculum_level"]
    )

    scale = np.maximum(v_ref, 0.5)

    deficit = np.maximum(v_ref - fwd, 0.0)
    q = np.minimum(deficit / scale, 1.0)

    phase = (
        (s["t"] < CURRICULUM["phase_end_s"])
        & (~s["finished"].astype(bool))
        & (~s["fell"].astype(bool))
    )

    terms["curriculum"] = (
        -p["alpha"]
        * phase
        * q**2
    )

    return terms
```

这里的`speed_envelope()`、`curriculum_level`及参数注入机制是建议接口，不是已经存在的kit功能。

我特别选择将课程奖励作为独立term返回，而不是直接混入`progress`。这样日志中能够明确区分：

- 基础progress收益；
- 官方计分相关metric收益；
- 新课程奖励贡献；
- 终止及跌倒惩罚；
- 课程是否压制了原有训练目标。

---

## C4. 课程状态能否通过budget/ledger跨resume保持？

**不能依赖当前budget ledger完成。**

实际读取的`duck_rl/budget.py`表明，ledger主要记录命令类型、标签、开始时间、消耗秒数和运行身份。

这是资源记账机制，不是训练状态checkpoint。

同时，当前`lab/learn.py`已有move curriculum相关机制，但`train.py`构造配置式Move时传入`curriculum=[]`，并在训练调用中启用`final_curriculum=True`。

因此不能假设现有配置式训练路径会自动恢复我们设计的自适应速度课程状态。

### 我建议的最小持久化契约

不修改预算系统语义，而是将课程状态绑定到训练checkpoint。

```json
{
  "schema_version": "1.0",
  "curriculum_id": "speed-envelope-v1",
  "checkpoint_sha256": "<actual_sha256>",
  "baseline_envelope_sha256": "<actual_sha256>",
  "level": 1,
  "relative_target_increment": 0.025,
  "alpha": null,
  "outer_iteration": 0,
  "environment_steps": 0,
  "promotion_history": [],
  "protocol_sha256": "<actual_sha256>"
}
```

建议两种实现方式，任选其一。

| 方式 | 裁决 |
|---|---|
| checkpoint metadata内保存课程状态 | 首选 |
| 与每个checkpoint绑定的JSON sidecar | 低侵入备选 |
| 写入budget ledger | 不采用 |

`alpha: null`仅表示上述示例未完成离线标定，实际训练开始前必须替换为冻结数值。

### Sidecar文件布局

```text
ckpt-0001000.pt
opt-0001000.pt
curriculum-0001000.json
```

恢复时：

```python
assert curriculum.checkpoint_sha256 == sha256(ckpt)
assert curriculum.protocol_sha256 == current_protocol_sha256

restore_actor()
restore_critic()
restore_optimizer()
restore_curriculum_state()
verify_before_first_rollout()
```

如果课程状态缺失或身份不匹配，必须报错，而不是默默从Level 0重新开始。

还应考虑多worker和overlap模式：课程等级变化只允许发生在明确定义的采样批次边界，确认新level实际进入reward计算，并记录每批数据所属的level。

这些是**经验判断及工程状态一致性约束**，没有论文证明上述JSON结构是唯一正确方案。

---

## C5. Alpha离线标定：我同意使用r20轨迹，但需要加入最新策略轨迹

r20轨迹非常适合进行回归及历史对照，但不应作为唯一标定依据。

原因是我们当前训练起点已经变成2.36级策略，其速度包络、完成时间和奖励分布可能与r20不同。

建议使用三组轨迹：

| 轨迹来源 | 作用 |
|---|---|
| r20历史策略 | 检查课程在较慢策略上的作用 |
| 当前2.36策略 | 标定实际训练起点 |
| 已有退化或跌倒策略 | 检查课程是否奖励错误行为 |

首先将各个奖励term统一到每个episode的累计单位。

capA源码返回的是per-second rates，因此应根据真实环境积分逻辑处理0.02秒时间因子，不能直接将逐tick rate求和当作episode return。

定义：

\[
J_{\mathrm{progress},j}
=\sum_t\Delta t\,r_{\mathrm{progress},j,t}
\]

以及未乘alpha的课程项：

\[
Q_j=\sum_t\Delta t\,|q_{j,t}|
\]

建议初始alpha由以下两个约束决定。

### 约束一：课程不得淹没基础推进奖励

\[
\alpha_{\mathrm{scale}}
=
\frac{
0.1\cdot
\operatorname{median}(J_{\mathrm{progress}})
}{
\operatorname{median}(Q)+\varepsilon
}
\]

即以课程窗口内的累计progress收益为参照，初始课程贡献控制在约10%量级。

该比例是**经验判断**，不是文献中的最优权重。

### 约束二：不能破坏基础目标的轨迹排序

对任意已知更快且稳定的合法轨迹 \(i\)，以及较慢的合法轨迹 \(j\)，检查：

\[
J^{base}_i>J^{base}_j
\]

是否在加入课程后变为：

\[
J^{new}_i<J^{new}_j
\]

如果课程导致大量这样的反转，应降低alpha或重新设计课程项。

若原capA本身已经存在明显的速度目标排序反转，也要单独报告，不能假设基础奖励天然正确。

### 可执行的离线标定流程

<box border radius="lg" padding={3} gap={2}>
  {#each [{t:"固定轨迹集",d:"r20、2.36策略、退化及跌倒策略"},{t:"复算基础奖励",d:"逐项积分、原始return与正式成绩"},{t:"复算课程原始项",d:"多个预定义速度包络等级"},{t:"计算alpha候选",d:"基础推进奖励贡献约5%和10%"},{t:"执行排序审计",d:"稳定性、完赛成绩、奖励冲突"},{t:"冻结唯一alpha",d:"不在首轮训练中继续扫权重"}] as a,i}
    <row align="center" gap={3}>
      <box size="28px" background="surface-secondary" radius="md" align="center" justify="center">**{i+1}**</box>
      <box flex={1} gap={1}>
        **{a.t}**
        <caption>{a.d}</caption>
      </box>
    </row>
  {/each}
</box>

---

## C6. Potential-based shaping的理论限制

Ng、Harada、Russell，1999，*Policy Invariance Under Reward Transformations: Theory and Application to Reward Shaping*，ICML，pp.278–287。

[作者论文页面](https://wordpress.andrewng.org/index.php/publication/policy-invariance-under-reward-transformations-theory-and-application-to-reward-shaping/)。

位置：Abstract。

逐字引用：

> the difference in value of an arbitrary potential function applied to those states

<Cite ref="turn519505search8"/>

在标准折扣MDP条件下，潜势型塑形形式为：

\[
F(s,a,s')=\gamma\Phi(s')-\Phi(s)
\]

其折扣累计具有望远镜求和性质。

但对当前Sprint，需要正确处理：

- 提前完赛；
- 跌倒终止；
- 30秒timeout；
- terminal potential；
- 训练与正式评价目标的差异；
- 课程跨训练阶段改变目标。

**我们提出的速度不足惩罚不是严格的potential-based shaping，因此不具有最优策略保持保证。**

它可能改变训练目标本身。必须用未经修改的正式评价协议判断实际收益。

这也是我为什么要求先做离线排序审计。

**可迁移性限制：**Ng论文给出MDP奖励变换的理论条件，不保证在函数逼近、有限训练预算以及部分可观测策略中，满足某种塑形形式就一定提高学习效率。

---

## C7. N5首轮实验规模

**经验判断：**首轮保留20分钟预算。

| 实验 | 起点 | 配方 | 训练 |
|---|---|---|---:|
| N5-C | 当前2.36资产 | 原capA | 10 min |
| N5-A | 同一资产 | capA＋速度包络课程 | 10 min |

两臂采用同一经过确认的Adaptive配置，clip、rollout length和GAE均不变。

首轮课程门禁建议：

| 指标 | 工程通过条件 |
|---|---|
| 正式开发成绩 | ≤2.32 s |
| 相对于对照 | 改善≥0.02 s |
| 前段推进 | 同时间点位移改善 |
| 完赛 | 32/32 |
| 奖励一致性 | 不出现明显基础目标退化 |
| 课程机制 | 至少一次有效等级提升 |

如果课程没有达到升级条件，却出现成绩改善，应登记为新增奖励项产生的工程正结果，而不是自适应课程机制得到证明。

---

# 五、Q-D：剩余800分钟如何分配最值？

我认为现在最不合理的做法，是把全部资源压到Sprint直到跑出2.17。

我们已经取得Steps、Hurdles两个冠军，并在Sprint中形成Adaptive KL、策略谱系及结构边界的研究资产。继续研究的目标既包括成绩，也包括形成能够迁移到其他任务的可靠知识。

我建议本轮采用：

**知识资产价值60%，竞赛分数价值40%。**

这个权重是根据当前项目同时追求竞赛突破和组织学习体系的目标作出的经验判断，并不是论文结论。

{@body const [weight,setWeight]=DIL.useState(60)}
{@body const ratio=weight/100}
{@body const scoreBudget=Math.round(800*(.65-.5*ratio)/10)*10}
{@body const methodBudget=Math.round(800*(.1+.375*ratio)/10)*10}
{@body const integrityBudget=30}
{@body const otherBudget=800-scoreBudget-methodBudget-integrityBudget}
<card gap={3}>
  <title>800分钟研究资源分配</title>
  <caption>可调整战略权重。分配公式是预算讨论模型，不代表实测最优分配。</caption>
  <row align="center">
    <label>知识资产优先权重</label>
    <spacer/>
    **{weight}%**
  </row>
  <slider min={20} max={80} step={5} value={weight} onChange={setWeight}/>
  <row>
    <caption>竞赛成绩权重 {100-weight}%</caption>
    <spacer/>
    <caption>知识资产权重 {weight}%</caption>
  </row>
  <box direction="row" height="26px" radius="sm" clip gap={0}>
    {#each [{v:scoreBudget,c:"#42988b"},{v:methodBudget,c:"#6493be"},{v:integrityBudget,c:"#b49b75"},{v:otherBudget,c:"#9299a4"}] as a}
      <box flex={a.v} background={a.c} align="center" justify="center">
        {#if a.v>70}<text color="#ffffff" weight="medium" size="xs">{a.v}</text>{/if}
      </box>
    {/each}
  </box>
  {#each [{t:"Sprint性能攻坚",v:scoreBudget,c:"#42988b"},{t:"方法学资产与独立复现",v:methodBudget,c:"#6493be"},{t:"评价完整性研究",v:integrityBudget,c:"#b49b75"},{t:"其他赛事、验证与储备",v:otherBudget,c:"#9299a4"}] as a}
    <row align="center">
      <box size="10px" background={a.c} radius="sm"/>
      <box flex={1}>{a.t}</box>
      **{a.v} min**
    </row>
  {/each}
  <divider/>
  <row>
    <caption>资源总池</caption>
    <spacer/>
    <title size="xl">800 min</title>
  </row>
</card>

## 5.1 我的具体预算建议

| 优先级 | 研究线 | 候选机时上限 |
|---:|---|---:|
| 1 | Sprint性能及机制优化 | 280 min |
| 2 | 方法学独立复现 | 260 min |
| 3 | Wheel、Saucer及Turntable | 120 min |
| 4 | 评价完整性研究 | 30 min |
| 5 | 未分配储备 | 110 min |
| **合计** | | **800 min** |

这是资源池分配，不是一次性运行授权。

评价完整性的30分钟是只读研究时间上限，不需要实际占用训练机器；这里将其保守计入总体研究资源计划。

---

## 5.2 研究线一：Sprint攻坚，280分钟上限

目标先达到2.30以内，而不是直接把全部训练目标定为2.17。

| 阶段 | 目标 | 机时上限 |
|---|---|---:|
| S1 | X0、N1、Batch交互筛选 | 30 min |
| S2 | N2、N6及内部更新诊断 | 40 min |
| S3 | N5课程及机制复核 | 40 min |
| S4 | 优胜配方扩展 | 80 min |
| S5 | 条件性冲冠优化 | 90 min |

S5只有在候选资产进入2.25秒以内后才开启。

如果S1–S3均没有产生新的可识别增量收益，不得自动启动S4和S5。

### 产出形态

| 资产 | 内容 |
|---|---|
| 可复现训练配方 | 完整初始化、PPO配置、seed及实际预算 |
| PolicyAsset | 已验证策略权重及SHA256 |
| Mechanism Claim | 训练干预为何生效或未生效 |
| Exclusion | 明确关闭的无效配方 |
| CompetitionAttempt | 官方成绩及独立评价链 |

文献依据为前述Hilton、PPO及Margolis研究。具体时间和成绩阈值均属于经验判断。

---

## 5.3 研究线二：方法学资产与复现，260分钟上限

这是我最希望你保留的资源池。

我们有一个可能非常有价值的发现：

> 成熟运动策略的性能平台，可能部分受到PPO更新控制方式限制；适当调整KL反馈可以释放进一步优化空间。

当前只获得一个训练种子的有限支持。

它还不能称为研究结论。

### 文献依据

Agarwal et al., 2021，*Deep Reinforcement Learning at the Edge of the Statistical Precipice*，NeurIPS，[arXiv:2108.13264](https://arxiv.org/abs/2108.13264)。

位置：Abstract。

逐字引用：

> reliable evaluation in the few run deep RL regime cannot ignore the uncertainty in results

<Cite ref="turn347264academia48"/>

**可迁移性限制：**论文主要讨论有限训练运行下的评价可靠性。它并未规定单任务配对实验的最低种子数，也不能保证五个训练种子就具有充分统计功效。

### 我对N3压缩方案的裁决

不建议仅跑seed 922的Adaptive臂5分钟。

它可以提供另一个Adaptive运行结果，但不能估计该种子下Adaptive相对于Fixed的收益。

更不能称为训练方差下界——两个样本只能得到极不稳定的样本方差估计。

建议保留：

| Seed | Fixed | Adaptive |
|---|---:|---:|
| 921 | 已有 | 已有 |
| 922 | 5 min | 5 min |

新增10分钟。

若方向仍为正，再增加后续配对种子。若方向翻转，立即降低Adaptive结论的证据等级，但保留已经取得的2.36策略资产。

### 260分钟候选分配

| WP | 内容 | 上限 |
|---|---|---:|
| M1 | Adaptive跨训练种子配对复现 | 40 min |
| M2 | Batch × Update-scale确认性实验 | 50 min |
| M3 | 固定机时、样本量及真实更新数解耦 | 60 min |
| M4 | 优化方法跨赛事迁移 | 70 min |
| M5 | 评价复现、独立种子及证据审计 | 40 min |

其中M4是最具长期知识价值的部分。

如果Adaptive KL不仅对Sprint有效，还能在其他任务的明确平台期产生可复现增益，那么我们才可能从「一项竞赛技巧」发展出「可迁移的训练方法」。

### 最终产出

可以形成一份论文级研究档案，候选标题：

*Update-Scale Control in Fine-Tuning Learned Bipedal Locomotion Policies under Limited Compute*

但能否形成论文级结论取决于实际数据、对照质量、训练重复及迁移结果，不能预先承诺论文贡献成立。

---

## 5.4 研究线三：其他赛事，120分钟

不建议因为Sprint仍未夺冠，就无限冻结其他赛事。

| 赛事 | 候选机时 | 目标 |
|---|---:|---|
| Wheel | 50 min | 接触连续性、切向有效功及减速机制 |
| Saucer | 35 min | 接触力矩及角动量形成机制 |
| Turntable | 35 min | 入口状态与后段有效驱动力矩 |

具体预算是经验判断。

这里特别适合验证一个更普遍的问题：Sprint的Adaptive收益究竟来自通用优化机制，还是当前计时任务特有的奖励与运动状态分布。

不应直接给三项赛事都套用Sprint最终超参数。必须先做目标任务诊断，再使用同起点、同预算的配对实验。

---

## 5.5 研究线四：评价完整性，30分钟

我仍然认为这项研究值得独立保留。

### 文献依据

Amodei et al., 2016，*Concrete Problems in AI Safety*，[arXiv:1606.06565](https://arxiv.org/abs/1606.06565)。

位置：Abstract。

逐字引用：

> avoiding reward hacking

<Cite ref="turn347264search1"/>

**可迁移性限制：**论文讨论广义AI目标及奖励失配问题，不能据此推断DuckBench某个被标记策略的具体漏洞机制。

建议产出：

- 官方评价可信边界报告；
- 训练代理目标与正式任务目标的差异分类；
- 公开异常结果的证据等级；
- 防御性评价审计清单；
- 必要的官方feedback。

只读研究，不复现漏洞，不生成利用方案，不将异常接口用于训练或提交。

---

# 六、下一批实验的真正执行顺序

800分钟是总资源池，但当前只需要先设计一个40分钟的研究批次。

| 顺序 | 实验 | 新增训练 | 研究问题 |
|---:|---|---:|---|
| 1 | X0配对 | 10 min | Adaptive能否迁移至Run@2 |
| 2 | N3 seed 922配对 | 10 min | 原始19ms收益方向能否复现 |
| 3 | N1因子补齐 | 10 min | Clip与Adaptive是否存在交互 |
| 4 | Batch因子补齐 | 10 min | 大batch是否获得更多Adaptive收益 |
| **合计** | | **40 min** | |

该计划的10分钟N1及10分钟Batch实验依赖历史E02资产满足严格复用条件。如果不满足，不允许假装完成因子设计，也不自动追加预算。

N2、N6、N5放在这批实验之后重新裁决。

相比上一轮直接规划75分钟，我认为这一版更有效，因为它将当前真正值得研究的两个变量——更新尺度与初始策略谱系——放在同一个研究框架下。

---

# 七、知识库应沉淀什么？

这一轮不仅增加实验，还应该增加三种不同的认识论关系。

| 知识对象 | 含义 | 当前状态 |
|---|---|---|
| HYP:X0 | Adaptive跨策略谱系迁移 | 待验证 |
| HYP:batch-adaptive | Batch与更新尺度存在交互 | 待验证 |
| HYP:clip-adaptive | Clip与Adaptive存在机制重叠或互补 | 待验证 |
| CLM:run2:plateau | Run@2原配方60分钟进入平台 | 本地观察 |
| CLM:E02:positive | Adaptive单次训练改善19ms | 有限正结果 |
| CLM:reward:curriculum | 速度课程作为候选学习方法 | 文献支持，本地未验证 |

特别建议将以下四个概念明确分离：

- **Composition：**两个方法可以组合使用。
- **Interaction：**一种方法改变另一种方法的收益。
- **Transfer：**方法在新的策略或任务上获得收益。
- **Generalization：**方法在定义的适用域内具有可重复效果。

X0首先测试Transfer，而不是已经证明Interaction，更不是Generalization。

这项区分对于未来企业知识库也十分重要。两个独立成功的经验可以组合尝试，但只有实际交互证据才能证明它们相互增强。

---

# 八、第7轮最终裁决

| 问题 | 裁决 |
|---|---|
| E05停止 | APPROVED，实际已落入停止区 |
| X0优先级 | 第一优先，修改为5+5分钟配对 |
| Q-A Batch补偿 | 复用32k历史两臂，补16k两臂 |
| KL/clip代理预测 | 用于机制诊断，不替代成绩评价 |
| Q-B 两种机制正交性 | 非完全正交，也非等价 |
| N1设计 | 优先2×2交互消融，暂缓0.25扫描 |
| N3压缩 | 接受分阶段复现，不接受仅Adaptive单臂 |
| Q-C真实前向速度 | 复用capA已有disp差分 |
| Curriculum状态 | Checkpoint metadata或绑定sidecar |
| Alpha | r20及当前策略轨迹离线标定 |
| Potential-based保证 | 当前速度课程不具备 |
| Q-D战略权重 | 知识资产60%，成绩40% |
| 下一批候选训练 | **40分钟** |
| 800分钟总池 | 分阶段使用，不一次授权 |

## 本轮证据边界

本轮实际通过GitHub读取了指定提交树及capA、训练器和预算管理相关源码，并查阅Hilton、Wang、Margolis、Ng、Agarwal及Amodei的公开论文来源。

确认了速度差分接口及现有budget ledger的职责，但未实现或执行新的课程代码，也没有读取r20全部原始轨迹、独立复算E05训练日志或完整核验仓库中六份文献存档的SHA256。

所有新增实验阈值、课程等级、alpha比例和预算分配均已明确作为经验判断提出。

**我认为本轮最大的研究机会，是把Adaptive KL从一个成功的超参数设置，发展为一项有适用条件、有机制解释、有反例、有独立验证的可迁移训练方法。**

Sprint能否突破2.30当然重要；但如果我们同时能够解释为什么某些策略在有限训练预算下仍能继续学习，为什么某些策略进入平台，以及如何控制这种过程，那么获得的知识资产将比单个冠军成绩更加持久。