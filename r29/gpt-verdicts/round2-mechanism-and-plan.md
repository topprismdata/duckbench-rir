# 二、Q-B：clip_frac 0.325＋固定LR，是否说明存在伪平台？

**裁决：你的解释具有较强研究价值，批准将 P1 改为 P1′：自适应学习率验证。但暂不认定已经发现伪平台。**

R2 的日志确实让我们能够排除一些过于简单的解释。

## B1. 逐项解释 PPO 诊断数据

| 指标 | 实测 | 我的解释 |
|---|---:|---|
| clip_frac | 0.325 | 约三分之一的比率处于裁剪范围之外，值得关注 |
| kl_final | 0.035 | 更新末端策略变化较明显，但不能直接等同于自适应控制使用的minibatch KL |
| desired_kl | 0.03 | 配置目标存在，但固定LR模式不根据它自动调整 |
| EV | 0.926 | Critic具有较好的解释能力，不代表所有关键状态估值均准确 |
| gn_actor | 10.0 | 梯度并未消失，但需要检查实际裁剪强度 |
| entropy | −13.97 | 连续分布的微分熵可以为负，本身不是异常 |
| std | 0.0895 | 策略仍有探索，不足以证明探索充分 |
| iw_capped | 0.0006 | 重要性权重触及上限的比例较低 |
| vclip | 0.067 | 需核对实际启用的value clipping配置及该诊断字段语义 |

其中有两个值得深入研究的关键点。

### 第一：clip_frac 不能直接理解为三分之一梯度失效

PPO 的裁剪目标与 advantage 符号有关。

即使概率比率超出裁剪区间，也不代表该样本一定失去有效梯度。

因此，0.325是更新幅度偏大的一个信号，但不能直接推导出32.5%的学习信息被丢弃。

如果可能，建议额外统计真正触发 clipped surrogate 平坦区的样本比例，并区分正、负 advantage。

### 第二：gn_actor=10.0 比你原先的解释更值得关注

我实际读取了 [mlx_ppo.py](https://github.com/topprismdata/duckbench-rir/blob/main/duck-rl/lab/mlx_ppo.py)。

该实现记录的是**梯度裁剪前的范数**，Actor 和 Critic 分别进行梯度范数裁剪，源码文档给出的上限为1.0。

如果 gn_actor 平均为10.0，说明 Actor 的梯度可能长期受到较强的全局范数缩放。

这并不意味着 Adam 的最终参数更新量一定缩小十倍，但意味着除了 PPO ratio clipping，我们还存在另一层更新约束。

<box border radius="lg" padding={3} gap={2}>
  <title>当前 PPO 更新中的两层约束</title>
  {#each [{t:"Rollout + Advantage",d:"产生策略优化信号"},{t:"PPO surrogate clipping",d:"限制部分概率比率方向上的收益"},{t:"Actor gradient-norm clipping",d:"限制梯度向量整体范数"},{t:"Adam · FIXED LR 1e-4",d:"执行实际参数更新"},{t:"KL / Policy change",d:"衡量更新后的策略变化"}] as a,i}
    <box border radius="md" padding={3} gap={1}>
      **{a.t}**
      <caption>{a.d}</caption>
    </box>
    {#if i!==4}<row justify="center"><icon name="arrow-down" color="secondary"/></row>{/if}
  {/each}
  <caption>当前观察不能证明梯度约束造成性能平台，但已经形成可检验的机制假设。</caption>
</box>

所以我建议将你的假设修订为：

> **H-P1′：固定学习率下，当前策略的更新幅度及裁剪机制可能不利于平台期的精细优化；降低或自适应调整有效更新尺度，可能释放进一步改善空间。**

它与「网络可塑性损失」不是同一个假设。

当前日志更直接支持研究优化动态，而不是直接研究神经元失活或特征表达退化。

---

## B2. 精确配置：首选 Adaptive KL，而非直接退火至1e-5

我检查了以下实际源码：

- [lab/learn.py](https://github.com/topprismdata/duckbench-rir/blob/main/duck-rl/lab/learn.py)
- [lab/mlx_ppo.py](https://github.com/topprismdata/duckbench-rir/blob/main/duck-rl/lab/mlx_ppo.py)
- [train.py](https://github.com/topprismdata/duckbench-rir/blob/main/duck-rl/train.py)
- [capA.py](https://github.com/topprismdata/duckbench-rir/blob/main/duck-rl/configs/e4/capA.py)

现有训练器已经原生支持 adaptive LR，无需修改 PPO 实现。

实际 MLX 代码的控制规则是：

\[
\eta_{new}=
\begin{cases}
\max(\eta/1.5,10^{-5}),& KL>2K^*\\
\min(1.5\eta,10^{-2}),&0<KL<K^*/2\\
\eta,&\text{其他情况}
\end{cases}
\]

注意：这里使用的是每个 minibatch 更新前的 KL，而不是 `kl_final`。

### 为什么不直接采用 DESIRED_KL=0.03？

因为在现有自适应规则下，目标为0.03时：

- KL低于0.015会提高LR；
- KL高于0.06才降低LR；
- 中间范围保持不变。

因此，仅凭 `kl_final=0.035` 无法判断开启默认adaptive之后是否真的会降低LR。

如果目标是验证更保守的精细优化机制，我建议首个5分钟实验使用：

**DESIRED_KL=0.01。**

{@body const [dkl,setDkl]=DIL.useState(0.01)}
{@body const [kl,setKl]=DIL.useState(0.035)}
{@body const [lr,setLr]=DIL.useState(0.0001)}
{@body const next=kl>2*dkl?Math.max(lr/1.5,1e-5):kl>0&&kl<dkl/2?Math.min(lr*1.5,1e-2):lr}
<card gap={3}>
  <title>MLX Adaptive LR 实际控制规则</title>
  <row align="center">
    <label>Desired KL</label>
    <spacer/>
    **{dkl.toFixed(3)}**
  </row>
  <slider min={0.005} max={0.05} step={0.005} value={dkl} onChange={setDkl}/>
  <row align="center">
    <label>Minibatch KL（示例输入）</label>
    <spacer/>
    **{kl.toFixed(3)}**
  </row>
  <slider min={0} max={0.1} step={0.001} value={kl} onChange={setKl}/>
  <svg viewBox="0 0 320 77" width="100%">
    <rect x="10" y="20" width={Math.min(dkl/2/.1*300,300)} height="22" fill="#6493be"/>
    <rect x={10+dkl/2/.1*300} y="20" width={Math.max(0,Math.min(2*dkl,.1)-dkl/2)/.1*300} height="22" fill="#42988b"/>
    <rect x={10+Math.min(2*dkl,.1)/.1*300} y="20" width={Math.max(0,.1-2*dkl)/.1*300} height="22" fill="#b49b75"/>
    <path d={`M${10+kl/.1*300} 9V49`} stroke="currentColor" strokeWidth="2"/>
    <text x="10" y="64" fill="currentColor" fontSize="10">0</text>
    <text x="310" y="64" fill="currentColor" textAnchor="end" fontSize="10">0.10</text>
  </svg>
  <row gap={3} wrap="wrap">
    <row gap={1}><box size="9px" background="#6493be"/><caption>提高LR</caption></row>
    <row gap={1}><box size="9px" background="#42988b"/><caption>保持LR</caption></row>
    <row gap={1}><box size="9px" background="#b49b75"/><caption>降低LR</caption></row>
  </row>
  <label>当前LR</label>
  <radio-group direction="row" value={String(lr)} onChange={v=>setLr(Number(v))}>
    <radio value="0.0001">1e-4</radio>
    <radio value="0.00005">5e-5</radio>
    <radio value="0.00001">1e-5</radio>
  </radio-group>
  <divider/>
  <caption>下一次更新的学习率</caption>
  <title size="2xl">{next.toExponential(3)}</title>
  <caption>按实际源码规则计算单次调整。真实训练中每个minibatch均可能重新调整LR。</caption>
</card>

## B3. P1′精确 config diff

基于实际 r25 对照配置，只改以下两项：

```diff
 LR = 1e-4
-LR_FIXED = 1e-4
+LR_FIXED = None

-DESIRED_KL = 0.03
+DESIRED_KL = 0.01
```

保持：

```python
LR_ANNEAL = None
DESIRED_KL_END = None
```

其余配置全部冻结，尤其是：

- 实际batch size及rollout length；
- env数量；
- `CRITIC_LR`；
- `CRITIC_EPOCHS`；
- 初始化及checkpoint继承方式；
- std及Normalizer；
- reward；
- PPO epochs和minibatches；
- value clipping；
- 训练及评价种子。

现有 `train.py` 支持 `--set` 参数，因此不必复制一整份配置文件。

```bash
--minutes 5 \
--set LR=1e-4 \
--set LR_FIXED=None \
--set DESIRED_KL=0.01
```

这只是经过源码确认的参数增量，不是包含资产路径、环境数量和运行标签的完整启动命令。

**特别注意：**这里实际上测试的是「更严格的KL控制下的自适应LR配方」，不是单独识别 adaptive 开关的因果贡献。若要隔离 adaptive 开关本身，应保持 `DESIRED_KL=0.03` 做单独对照。

## B4. 是否采用现成r25作为P0？

有条件接受。

r25 可以用于机制日志对照，但是不能自动替代同起点续训对照。

如果 P1′ 从 r25 的2.38 checkpoint开始，而 P0 是从 HFW@1开始的历史10分钟训练，那么两组不具备相同初始化条件。

| 情况 | 能否复用r25作P0 |
|---|---|
| 相同初始资产、实际配置及前5分钟评价窗口 | 可以 |
| 从r25最终资产继续训练 | 不可以直接用旧训练作匹配对照 |
| 优化器继承方式不同 | 不可以作为严格配对 |
| 仅比较KL和clip_frac历史分布 | 可以作为参考 |

我的建议是：**如果目标是验证平台能否被打破，就从同一2.38 checkpoint分出三个5分钟实验。**

| 实验 | 配置 | 预算 |
|---|---|---:|
| P0 | 固定LR 1e-4 | 5 min |
| P1′ | Adaptive LR，KL目标0.01 | 5 min |
| P2 | 固定LR，std恢复至预登记水平 | 5 min |

P2必须检查实际加载后的std，不能仅修改 `INIT_STD`。此前项目已经发现，checkpoint恢复可能覆盖这一名义配置。

## B5. P1′的验收门禁

不能把 clip_frac 下降直接视为成功。

| 指标 | 判据 |
|---|---|
| 主要工程指标 | 8–39成绩≤2.34 s |
| 相对P0收益 | 至少快0.02 s |
| 完赛率 | 32/32 |
| 机制指标 | KL及有效裁剪比例相对P0下降 |
| 实际更新 | 未因LR过低而基本停止 |
| 评价重复性 | 候选资产重复评价一致 |

以上0.02秒属于工程筛选阈值，不是独立训练显著性标准。

如果 clip_frac 从0.325下降到0.15，但成绩仍然是2.38秒，那么只能说明更新行为发生变化，不能证明原平台是伪平台。

### 关于 LR 退火

将它作为 P1′的后续候选，而不与 adaptive 同时打开。

实际代码中：

- `LR_ANNEAL="linear"` 会线性降至0，不是1e-5；
- `LR_ANNEAL="cos3"` 会执行三个余弦周期，每周期降至原LR的0.1倍后重启；
- `DESIRED_KL_END` 支持adaptive模式中的KL目标退火。

因此我不建议现在使用 cos3，它将退火和周期重启组合到了一起。

首先检验 adaptive KL。如果有效，再研究单调退火及更精细的末段学习率安排。

---

# 三、Q-C：第四个策略族应该选什么？

**裁决：第四族优先寻找高步频、交替支撑、低垂直振荡的前向快速步态，而不是再寻找一个名称里带 run 的策略。**

目前三个候选的研究价值来自运动机制差异：

<box border radius="lg" padding={3} gap={3}>
  {#each [{t:"HFW@1",d:"快速行走",seq:[[0,35],[52,88],[105,140]],seq2:[[25,63],[78,115],[130,166]]},{t:"Run@2",d:"快速前进跑动候选",seq:[[0,23],[60,83],[120,143]],seq2:[[30,53],[90,113],[150,173]]},{t:"Hop@1",d:"跳跃式推进候选",seq:[[0,25],[80,105],[160,185]],seq2:[[2,27],[82,107],[162,187]]},{t:"第四族",d:"短支撑、快速交替、低垂直振荡候选",seq:[[0,14],[40,54],[80,94],[120,134],[160,174]],seq2:[[20,34],[60,74],[100,114],[140,154],[180,194]]}] as a}
    <box gap={1}>
      **{a.t} — {a.d}**
      <svg viewBox="0 0 270 55" width="100%">
        <text x="3" y="17" fontSize="10" fill="currentColor">左脚</text>
        <text x="3" y="42" fontSize="10" fill="currentColor">右脚</text>
        {#each a.seq as p}<rect x={40+p[0]} y="5" width={p[1]-p[0]} height="15" rx="3" fill="#6493be"/>{/each}
        {#each a.seq2 as p}<rect x={40+p[0]} y="30" width={p[1]-p[0]} height="15" rx="3" fill="#42988b"/>{/each}
      </svg>
    </box>
  {/each}
  <caption>接触时序为候选机制示意，非这些公开move的实际轨迹。必须通过实测分类。</caption>
</box>

## C1. 不建议用单一指标聚类

步频高，不一定跑得快。

速度大致可以分解为：

\[
v\approx f_{\text{step}}\times l_{\text{step}}
\]

高步频但步幅很小，可能仍然无法达到冠军速度；大步幅但支撑效率低，也可能产生较大的制动损失。

建议对102个move先按任务及Host兼容性过滤，再对合法前进候选提取以下特征：

| 优先级 | 特征 | 用途 |
|---|---|---|
| 1 | 平均前向速度 | 基本推进能力 |
| 2 | 步频 | 快速动作循环能力 |
| 3 | 每步净推进距离 | 步幅效率 |
| 4 | 单脚支撑占空比 | 接触时间与推进模式 |
| 5 | 双脚同时离地比例 | 跑动与跳跃机制 |
| 6 | 身体垂直振荡 | 非推进方向的运动成本 |
| 7 | 接触滑移 | 有效牵引能力 |
| 8 | 起步加速度 | Sprint前段能力 |

第四族应该选择与现有三族运动特征距离较大，同时具备稳定前向推进能力的代表。

如果公开索引中不存在明显独立的第四步态族，不必强行凑数。

**备用第四族：自有从零策略的早期checkpoint，例如2.92秒附近的3.3k outer iteration策略。**

这个候选能够直接检验「早期尚未充分固化的运动模式是否更容易突破平台」。

我本轮没有取得完整的102-move索引内容，因此不会虚构具体的第四个move名称。

---

# 四、PPO Update Scaling：现在可以进一步形式化

你补充的更新定义非常重要。

| Outer iterations | 名义Actor梯度步数 | 成绩 |
|---:|---:|---:|
| 1.1k | 22k | 4.18 |
| 3.3k | 66k | 2.92 |
| 7.5k | 150k | 2.55 |
| 11.7k | 234k | 2.50 |

每个outer iteration的名义Actor更新次数为20。

实际Actor更新次数应扣除critic-only warm-up，以及其他未执行Actor训练的更新。你提供的234k是合理的近似上限。

下一轮建议记录四个横轴：

```text
wall_minutes
environment_steps
actor_outer_iterations
actor_optimizer_steps
```

然后分别绘制学习曲线。

这样才能判断性能变化究竟与真实机时、样本量、策略更新次数还是优化器实际步数关系更紧密。

---

# 五、Q2、Q3 的最终裁决

### Q2：三节点结构

**维持冻结训练、批准只读审计。**

你已排除控制频率及观测布局变化，这缩小了问题范围。

剩余审计重点：

| 检查 | 判据 |
|---|---|
| Host内部状态 | 节点切换前后状态是否连续 |
| Guard执行语义 | 是否发生额外状态重置 |
| 切换时间量化 | 实际切换tick是否符合预期 |
| 观测与动作连续性 | 同权重切换是否改变控制输出 |
| 事件顺序 | 命令更新、状态更新、Actor执行先后关系 |

不新增节点训练。

如果只读审计能够解释0.03–0.04秒成本，先形成机制知识，再决定是否值得设计合法的程序结构改进。

我仍然认可「先进入2.2x，再谈多节点专门化」作为资源分配纪律。

### Q3：Simulator Integrity

维持原裁决：独立、只读、最多30分钟。

研究官方标记、评价信任边界和防御性检测原则，不进行漏洞复现、可利用性开发或竞赛提交。

---

# 六、24小时第2轮实验排程

你提出还有约900分钟机时。

我建议不要一次批准全部900分钟用于Sprint搜索，而是把它作为**最大可用资源池**。

本轮采用分阶段授权设计，先使用较少预算获取信息，再根据实测结果决定是否进入后续阶段。

## 6.1 总体资源设计

<box border radius="lg" padding={3} gap={3}>
  <title>900分钟剩余机时分配建议</title>
  {#each [{t:"第一阶段：机制与策略族筛选",v:85,c:"#6493be"},{t:"第二阶段：优胜路线扩大验证",v:135,c:"#42988b"},{t:"第三阶段：独立训练及评价复核",v:120,c:"#829bb5"},{t:"条件性冲冠与其他赛事储备",v:180,c:"#b49b75"},{t:"未分配储备",v:380,c:"#9295a3"}] as a}
    <box gap={1}>
      <row>
        **{a.t}**
        <spacer/>
        <text weight="medium">{a.v} min</text>
      </row>
      <box height="12px" radius="sm" background="surface-tertiary">
        <box width={`${a.v/900*100}%`} height="12px" radius="sm" background={a.c}/>
      </box>
    </box>
  {/each}
  <divider/>
  <row align="center">
    <box flex={1}>
      <caption>有条件规划额度</caption>
      <title size="xl">520 min</title>
    </box>
    <box flex={1}>
      <caption>未分配储备</caption>
      <title size="xl">380 min</title>
    </box>
  </row>
  <caption>候选机时规划，不代表本轮新增执行授权。</caption>
</box>

## 6.2 第一阶段：85分钟

| 顺序 | 工作包 | 机时上限 |
|---|---|---:|
| E01 | Run@2从10→30分钟 | 20 min |
| E02 | P0/P1′/P2配对机制实验 | 15 min |
| E03 | Hop代表策略筛选 | 10 min |
| E04 | 第四策略族筛选 | 10 min |
| E05 | Run@2从30→60分钟，条件执行 | 30 min |
| **合计** | | **85 min** |

P1′与Run@2是并列优先轴，但实际运行建议串行，避免不同环境数量及资源竞争改变吞吐量。

第一阶段结束后必须进行一次知识图谱及实验结果复盘。

## 6.3 第二阶段：135分钟

只有第一阶段出现明确新收益才开启。

| 工作包 | 上限 |
|---|---:|
| Run@2从60→90分钟 | 30 min |
| 最优新策略族继续训练 | 30 min |
| 最优更新机制进行匹配复测 | 30 min |
| 有机制证据的奖励课程实验 | 30 min |
| 策略及机制诊断评价 | 15 min |

不满足前述继续条件的分支直接取消，其预算保留，不自动转移到其他训练。

### 第二阶段准入门禁

至少满足以下一个条件：

- Run@2进入2.40秒附近且仍有明确学习斜率；
- P1′达到2.34秒以内；
- 新策略族展现明显不同的有效推进机制；
- 某个候选实验出现具有可重复性的增量收益。

如果四项均不满足，则不启动第二阶段的大规模训练。

## 6.4 第三阶段：120分钟

目的从搜索转向验证。

| 任务 | 上限 |
|---|---:|
| 优胜配方独立训练种子复现 | 60 min |
| 同机时及同Actor更新预算对照 | 30 min |
| 冻结新评价种子及资产稳定性验证 | 30 min |

这一阶段非常重要。

当前固定资产评价SD≈0.002秒，不代表训练过程的随机性同样小。因此必须避免只选取某一个异常优秀的训练种子作为普遍方法证据。

## 6.5 第四阶段：180分钟条件储备

| 用途 | 上限 | 启动条件 |
|---|---:|---|
| Sprint最后攻坚 | 90 min | 已进入≤2.25 s区间 |
| Wheel机制研究 | 45 min | Sprint未出现新突破，且W1机制证据成立 |
| Saucer或Turntable | 45 min | 已建立新的可证伪机制假设 |

380分钟保持未分配。

这意味着，如果第一阶段就发现重大突破，我们仍有足够机时开展真正有价值的研究，而不是被预先安排的低收益实验消耗完。

---

# 七、24小时排程总览

<box border radius="lg" padding={3} gap={2}>
  <title>第2轮 · 24小时研究窗口</title>
  <svg viewBox="0 0 350 215" width="100%">
    {#each [0,4,8,12,16,20,24] as h}
      <line x1={84+h/24*254} y1="25" x2={84+h/24*254} y2="188" stroke="currentColor" strokeOpacity=".12"/>
      <text x={84+h/24*254} y="15" fontSize="9" textAnchor="middle" fill="currentColor">{h}h</text>
    {/each}
    {#each [{t:"P0 准备审计",y:37,s:0,e:2,c:"#829bb5"},{t:"P1 初筛",y:62,s:2,e:5,c:"#6493be"},{t:"复盘门禁",y:87,s:5,e:6,c:"#b49b75"},{t:"P2 扩大验证",y:112,s:6,e:11,c:"#42988b"},{t:"P3 独立复核",y:137,s:11,e:16,c:"#829bb5"},{t:"P4 条件攻坚",y:162,s:16,e:21,c:"#b49b75"},{t:"冻结与总结",y:187,s:21,e:24,c:"#42988b"}] as a}
      <text x="2" y={a.y+3} fontSize="9" fill="currentColor">{a.t}</text>
      <rect x={84+a.s/24*254} y={a.y-8} width={(a.e-a.s)/24*254} height="16" rx="3" fill={a.c}/>
    {/each}
  </svg>
  <caption>24小时为总体研究窗口，包含分析、排程、评价和复盘，并非24小时连续训练。后续阶段必须满足门禁才开启。</caption>
</box>

每阶段结束均执行：

```text
原始证据冻结
→ 资产SHA256
→ 实验结果登记
→ Claim / Hypothesis 状态更新
→ Decision
→ validate
→ 下一阶段授权
```

每轮完整复盘后执行 `build` 和 `growth`，不需要每产生一个checkpoint就更新成长指标。

---

# 八、最终逐项裁决

| 请求 | 裁决 |
|---|---|
| Q-A Run@2预算 | 30→60分钟，90分钟有条件开启 |
| 为std收缩而延长训练 | 不批准 |
| Q-B 伪平台解释 | 接受为高价值假设，未证实 |
| P1′具体配置 | `LR_FIXED=None`，`LR=1e-4`，`DESIRED_KL=0.01` |
| P0历史日志复用 | 仅在初始化及预算等条件匹配时接受为实验对照 |
| Q-C 第四策略族 | 高步频、交替支撑、低垂直振荡的独立步态候选 |
| 第四族备用 | 自有从零早期checkpoint |
| 三节点 | 冻结训练，继续只读审计 |
| Exploit研究 | 独立只读线，最多30分钟 |
| 24小时规划 | 85→135→120→180分钟分阶段，380分钟保留 |

本轮实际检查了训练器、MLX PPO更新实现及现有配置，确认 adaptive、退火和内部更新语义。没有独立复算r25全部1080次迭代日志，也没有检查完整move索引。因此日志聚合采用你的汇报值，第四策略族选择是待实测的运动学筛选方案。

按照你此前规定的本轮只讨论纪律，上述排程属于提交L0审批的候选执行方案，不自动启动实验，也不自动增加已有预算。

**本轮最值得验证的科学问题已经相当清晰：究竟是现有运动策略的能力上限限制了成绩，还是训练优化机制限制了策略继续接近其能力上限？**

Run@2回答前一个方向，P1′回答后一个方向。两条路线互补，比继续盲目扩大网络或训练时间具有更高的研究价值。