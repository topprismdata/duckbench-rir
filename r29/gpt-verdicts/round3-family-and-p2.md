# R6｜第3轮逐项裁决

三个方向中，**R3.1 策略族选择通过，R3.2 续训协议通过但修订停止门禁，R3.3 std干预需要修改。**

尤其是P2，我认为直接将std恢复至0.3过于激进，可能破坏我们已经获得的高速运动能力。

## 一、R3.1：Hop@3 与 Low-charge@2 代表选择

<badge color="success">APPROVED</badge>

| 策略族 | 选择 | 裁决 | 理由 |
|---|---|---|---|
| Fast-walk | HFW@1 | 保留基线 | 已充分验证 |
| Run | base-run-forward@2 | 继续研究 | 末段学习斜率较大 |
| Hop | hop@3 | 批准E03 | 优先保证直线稳定性 |
| Low-charge | base-low-charge@2 | 批准E04 | 姿态差异明显，32/32完赛 |
| Bound | base-bound@1 | 暂时排除 | 仅1/32完赛，方向偏离严重 |
| Scratch | 3.3k it checkpoint | 保留备用 | 自有训练谱系，可研究可塑性 |

### 为什么我支持 Low-charge？

<row align="center">
  <box flex={1} gap={1}>
    <caption>Bound</caption>
    <title size="2xl">29.8 s</title>
    <text color="danger">1/32 完赛</text>
  </box>
  <divider/>
  <box flex={1} gap={1}>
    <caption>Low-charge</caption>
    <title size="2xl">8.66 s</title>
    <text color="success">32/32 完赛</text>
  </box>
</row>

Low-charge 的研究价值不仅在于它与其他步态不同，还在于低躯干姿态可能带来不同的：

- 重心控制方式；
- 支撑腿几何构型；
- 水平推进与垂直振荡关系；
- 高速运动中的稳定性；
- 执行器力矩利用方式。

这些是值得验证的候选机制，不是目前已经得到证实的优势。

Bound 虽然具有更大的运动特征差异，但是如果10分钟的大部分训练都用于纠正方向，实验就很难回答其推进机制是否具有优势。

**我们寻找的是具有竞争潜力的不同运动模式，而不是单纯追求运动特征多样性。**

### E03 / E04 冻结规格

| 参数 | E03 | E04 |
|---|---|---|
| 起点 | hop@3 | base-low-charge@2 |
| 训练时间 | 10 min | 10 min |
| LR_FIXED | 1e-4 | 1e-4 |
| 初始std | 与Run@2一致的实际初始化规则 | 同左 |
| Envs | 256 | 256 |
| Reward | capA | capA |
| 评价集 | 8–39 | 8–39 |
| Checkpoint | 每分钟或既有固定频率 | 同左 |

进入长训的筛选标准：

| 结果 | 后续处理 |
|---|---|
| ≤2.95 s，仍有明显学习斜率 | 优先保留 |
| 2.95–3.30 s，末段仍快速改善 | 条件保留 |
| ≥3.30 s，学习明显停滞 | 关闭当前分支 |
| 成绩较差但出现独特有效推进机制 | 保留研究资产，不自动追加训练 |

这里不要求 Hop 和 Low-charge 在10分钟内直接达到2.376秒。那样会系统性偏向已经充分训练的策略族。

---

## 二、R3.2：Run@2 续训协议

<badge color="success">APPROVED WITH REVISED GATES</badge>

### 2.1 `--resume` 方案正确

本次研究的目标是观察同一训练过程的长期学习曲线，因此应恢复：

| 状态 | 要求 |
|---|---|
| Actor | 恢复 |
| Critic | 恢复 |
| Actor Adam moments | 恢复 |
| Critic Adam moments | 恢复 |
| log_std | 恢复 |
| Normalizer | 恢复 |
| 学习率 | 1e-4 fixed |
| Critic warm-up | 不重新执行 |
| 环境数量 | 256 |
| 奖励版本 | 不变 |

使用 `--resume` 而不是 `--init` 是正确的。

但要注意，恢复优化器状态不一定意味着完整恢复仿真状态及随机数流。因此应将该实验描述为 **checkpoint续训**，而不是未经验证的逐位连续训练。

启动前核对实际 optimizer sidecar 是否存在，并检查恢复日志。不能仅凭 `--resume` 参数认定 Adam 状态恢复成功。

### 2.2 我不同意你当前的斜率门禁

你提出：

- 30分钟成绩低于2.60；
- 最近三分之一改善超过0.2 s/1000it。

这个门槛可能过于严格。

因为随着成绩接近运动能力极限，单位更新的边际收益自然降低。一个已经达到2.45秒的策略，即使每千次更新只改善0.05秒，也可能比2.65秒但仍快速改善的策略更值得继续。

另外，当前规则存在灰区：成绩2.62、斜率0.15时，应该继续还是停止？

我建议采用以下二维门禁。

<box border radius="lg" padding={3} gap={3}>
  <title>Run@2 · 30分钟决策矩阵</title>
  <table>
    <table-row>
      <table-cell>30 min成绩</table-cell>
      <table-cell>斜率≥0.10 s/k it</table-cell>
      <table-cell>0.03–0.10</table-cell>
      <table-cell>低于0.03</table-cell>
    </table-row>
    {#each [{s:"≤2.45",a:["继续30min","继续30min","条件追加10min"]},{s:"2.45–2.60",a:["继续30min","追加10min","停止"]},{s:"2.60–2.70",a:["追加10min","停止","停止"]},{s:">2.70",a:["停止","停止","停止"]}] as r}
      <table-row>
        <table-cell>**{r.s}**</table-cell>
        {#each r.a as v}
          <table-cell><text color={v==="停止"?"danger":v==="继续30min"?"success":"warning"}>{v}</text></table-cell>
        {/each}
      </table-row>
    {/each}
  </table>
  <caption>所有追加训练均计入E05原定30分钟额度，不额外增加预算。</caption>
</box>

### 2.3 斜率计算必须避免 Best-so-far 偏差

不能仅对历史最优值曲线拟合，因为 Best-so-far 天然单调，可能掩盖实际策略震荡。

建议同时计算：

\[
S=-1000\frac{dT}{dN_{\mathrm{outer}}}
\]

其中 \(T\) 使用固定评价协议下的 checkpoint 实际成绩，正值代表改善。

至少报告：

| 指标 | 用途 |
|---|---|
| Best-so-far斜率 | 工程进展 |
| 原始checkpoint成绩斜率 | 真实学习趋势 |
| 最近窗口中位数 | 降低单次异常评价影响 |
| 最后checkpoint成绩 | 检查策略退化 |
| Best与Last差值 | 检查训练震荡 |

建议最近三分之一窗口采用稳健线性拟合，例如 Theil–Sen 斜率；窗口内至少包含5个有效评价点。

**最终裁决：E01追加20分钟，达到30分钟累计训练后，按上述矩阵决定E05是否执行。**

---

## 三、R3.3：P2 将 std 恢复至0.3

<badge color="warning">REVISE</badge>

你的参数修改方式原则上正确，但干预幅度和优化器状态处理需要修改。

### 3.1 为什么不建议0.3？

当前策略std约为0.0895。

从0.0895提升到0.3：

\[
\frac{0.3}{0.0895}=3.35
\]

对应探索噪声方差增加约11.24倍。

<box border radius="lg" padding={3} gap={3}>
  <title>不同探索方差的影响</title>
  <svg viewBox="0 0 340 170" width="100%">
    <path d="M20 140H320" stroke="currentColor" opacity=".5"/>
    {#each [{s:.0895,c:"#6493be"},{s:.12,c:"#42988b"},{s:.3,c:"#b49b75"}] as p}
      <path d={Array.from({length:151},(_,i)=>{const x=-.6+i*.008;const y=Math.exp(-x*x/(2*p.s*p.s))/(p.s*Math.sqrt(2*Math.PI));return `${i===0?"M":"L"}${20+i*2} ${140-y*28}`}).join(" ")} fill="none" stroke={p.c} strokeWidth="2.5"/>
    {/each}
    <text x="20" y="159" fontSize="10" fill="currentColor">−0.6</text>
    <text x="170" y="159" textAnchor="middle" fontSize="10" fill="currentColor">动作均值</text>
    <text x="320" y="159" textAnchor="end" fontSize="10" fill="currentColor">+0.6</text>
  </svg>
  {#each [{s:"0.0895",v:1,c:"#6493be",t:"当前策略"},{s:"0.12",v:1.80,c:"#42988b",t:"建议P2"},{s:"0.30",v:11.24,c:"#b49b75",t:"原提案"}] as a}
    <row align="center">
      <box size="10px" background={a.c} radius="sm"/>
      <box flex={1} gap={1}>
        **std={a.s}**
        <caption>{a.t}</caption>
      </box>
      **{a.v.toFixed(2)}× 方差**
    </row>
  {/each}
  <caption>单一动作维度的高斯分布示意，假定以0.0895为基线。实际动作经过控制接口后的变化需要实测。</caption>
</box>

更关键的是，可以直接计算探索方差干预本身造成的策略分布 KL。

在动作均值不变、14维独立高斯且std均为0.0895的简化条件下：

\[
D_{KL}(\pi_{old}\Vert\pi_{new})
=14\left[
\log\frac{\sigma_{new}}{\sigma_{old}}
+\frac{\sigma_{old}^2}{2\sigma_{new}^2}
-\frac12
\right]
\]

| 目标std | 初始分布KL（估算） |
|---|---:|
| 0.0895 | 0 |
| 0.10 | 0.16 |
| 0.12 | 1.00 |
| 0.15 | 2.73 |
| 0.30 | 10.53 |

这不是 PPO 更新过程中相对于新 rollout 的 minibatch KL，而是干预前后两个动作分布的直接差异。

即使0.12也已经是明显的探索干预。因此，我认为不应该直接跳到0.3。

### 3.2 P2 修订方案

**目标平均std：0.12。**

保持不同动作维度之间原有的相对探索比例，而不是将所有维度直接设置成相同std。

```python
with torch.no_grad():
    current_std = log_std.exp().mean()

    delta = torch.log(
        torch.as_tensor(
            0.12,
            dtype=log_std.dtype,
            device=log_std.device,
        ) / current_std
    )

    log_std.add_(delta)
```

这段代码是参数变换参考实现，不代表已经针对当前checkpoint键名完成适配。

它保持：

\[
\frac{\sigma_i'}{\sigma_j'}
=\frac{\sigma_i}{\sigma_j}
\]

避免破坏已经形成的关节级探索结构。

### 3.3 Adam 状态怎么处理？

这是你方案中遗漏的一个关键变量。

如果直接修改 `log_std`，同时保留它此前积累的 Adam 一阶及二阶矩，那么优化器可能根据旧参数区域的历史梯度迅速将std拉回原值。

但如果只重置P2的log_std优化器状态，又会引入第二个干预变量。

因此第一轮我要求：

| 项目 | P0 | P2 |
|---|---|---|
| Actor均值网络 | 同一checkpoint | 同一checkpoint |
| Critic | 相同 | 相同 |
| Adam状态 | 恢复 | 恢复 |
| LR | 1e-4 fixed | 1e-4 fixed |
| Normalizer | 相同 | 相同 |
| 初始std | 原值 | 0.12 |

不额外重置 Adam moments。

如果P2快速回到原std，应该登记为探索干预持续时间不足，而不是立即否定探索不足假设。

只有后续机制明确时，才考虑独立研究log_std优化器状态。

### 3.4 it0验证还不够

建议记录以下观测点：

```text
checkpoint加载前
checkpoint加载后
std干预后、首次rollout前
首次actor更新后
第10次outer iteration
第50次outer iteration
训练结束
```

必须证明0.12确实参与了实际环境采样。

如果日志中的it0发生在第一次更新之后，它就不能作为严格的初始探索方差证据。

同时增加两项辅助指标：

- 随机采样动作的限幅比例；
- 探索增加后前段跌倒及有效rollout比例。

### 3.5 P2 最终配置

```diff
 LR = 1e-4
 LR_FIXED = 1e-4
 DESIRED_KL = 0.03

# checkpoint restore 完成之后，
# 首次 rollout 之前：
+ mean_action_std = 0.12
```

`mean_action_std` 是拟实施的显式干预参数，不是我已经确认存在的kit配置项。

不修改reward、batch、epochs、critic或其他训练参数。

训练上限5分钟。

---

# 四、修订后的第一阶段实验排程

| 顺序 | 实验 | 新增机时 | 状态 |
|---|---|---:|---|
| E01 | Run@2：10→30min | 20 min | 设计通过 |
| E02-P0 | 原2.38策略固定LR续训 | 5 min | 匹配对照 |
| E02-P1′ | Adaptive LR，DKL=0.01 | 5 min | 设计通过 |
| E02-P2 | std恢复至0.12 | 5 min | 修订后通过 |
| E03 | Hop@3 | 10 min | 通过 |
| E04 | Low-charge@2 | 10 min | 通过 |
| E05 | Run@2条件续训 | ≤30 min | 依据新门禁 |
| **合计** | | **≤85 min** | |

第一阶段预算保持不变，不因为P2修改而扩大实验规模。

Scratch 3.3k checkpoint作为备用候选，不自动进入第一阶段。

# 五、知识库同步裁决

建议本轮正式登记以下知识与假设：

| ID | 内容 | 状态 |
|---|---|---|
| OBS:run2:runway | 10分钟末段仍存在明显学习斜率 | 观察 |
| HYP:run2:ceiling | Run@2是否能够突破HFW平台 | OPEN |
| OBS:bound:veer | Bound方向稳定性不足 | 观察 |
| EXC:bound:sprint-short | 当前短训筛选不优先选择Bound | 条件排除 |
| HYP:ppo:adaptive | 更严格的自适应KL控制改善平台期优化 | OPEN |
| HYP:ppo:exploration | 温和提高探索方差改善局部策略搜索 | OPEN |
| DEC:P2:std012 | P2选择0.12而非0.3 | 研究决策 |

注意，`EXC:bound:sprint-short` 的重新开启条件应是获得有效直线稳定化先验，或者有证据证明其独特推进机制值得承担额外适应成本。

不能登记为 Bound 步态普遍无效。

---

# 六、最终裁决

| 请求 | 裁决 |
|---|---|
| Hop@3代表选择 | APPROVED |
| Low-charge@2代表选择 | APPROVED |
| Bound | 当前排除，保留重启条件 |
| Scratch 3.3k | 备用 |
| Run@2 `--resume` | APPROVED |
| Run@2原斜率门禁 | REVISE，采用二维矩阵 |
| P2参数修改方式 | APPROVED |
| P2目标std=0.3 | REJECT |
| P2目标std=0.12 | APPROVED FOR DESIGN |
| 第一阶段85分钟预算 | 不变 |

本轮依据你提供的族表、训练器恢复报告及上一轮已读取的kit源码进行设计裁决，没有重新执行训练、检查最新checkpoint或独立核验各move的原始轨迹。新增斜率阈值和std目标属于实验前工程决策，不能解释为已经验证的最优参数。

继续保持本轮只讨论的约定，等待完整确认项及L0执行授权。

**我的研究重点是：P1′检验当前策略是否更新得过于激进，P2检验当前策略是否探索得过于保守。两者可以同时成立，但必须通过独立实验加以区分。**