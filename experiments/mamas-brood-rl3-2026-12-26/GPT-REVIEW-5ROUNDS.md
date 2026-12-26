会话: 6b2fcf8d-5270-83e8-8be9-99e67d92357e
标题: RL换层方案评审
取回时间: 2026-12-26T14:36:30.966Z
消息数: 1
各消息长度: [20954]
---

# RLR3-PLAN-v1｜五轮独立设计评审

**总裁决：REVISE — 技术方向认可，但当前版本不允许直接冻结为 PREREG。**

我同意停止在 R2 原有框架内继续调整 reward，也同意将零训练的程序层实验置于新一轮训练之前。但是，本方案仍然存在三个根本性问题：**因果归因过早、缺少运动能力对照、竞技成功与 RL 成功没有分离。**

尤其是第三个问题，如果最后通过修改状态机获得了 1520 分，而使用原生 walk 的同一状态机也能获得 1550 分，那么这证明的是程序优化有效，而不是 RL 有效。

本次为基于所提交草案及既往实验记录的独立设计评审，未读取当前仓库源码、原始轨迹或重新执行 CLI。以下新增阈值均为我的预注册建议，不是已有实测结论。

---

## R1｜因果归因与诊断设计

**裁决：REVISE**

### 1.1 R2 否证的范围必须收窄

<card gap={3}>
  <title size="md">R2 已有竞技证据</title>
  {#each [{n:"formal1 · hard",w:0,c:"#9299a3"},{n:"RL-R2 · hard",w:4,c:"#d97706"},{n:"RL-R2 · easy",w:15,c:"#d97706"}] as item}
    <box gap={1}>
      <row align="center">
        <text size="sm">{item.n}</text>
        <spacer/>
        **{item.w}/64 · {(100*item.w/64).toFixed(2)}%**
      </row>
      <box height={12} radius="sm" background="surface-tertiary" clip>
        <box height={12} radius="sm" background={item.c} width={`${item.w/64*100}%`}/>
      </box>
    </box>
  {/each}
  <divider/>
  <row align="center">
    <caption>Easy 续跑目标</caption>
    <spacer/>
    **70%**
  </row>
  <row align="center">
    <caption>Hard 晋级目标</caption>
    <spacer/>
    **55%**
  </row>
</card>

首先，R2 不是全零。Hard 从 0/64 到 4/64，有观察到的正向变化，但不足以证明稳定改善。

| 命题 | 裁决 |
|---|---|
| 本次 R2 未达到竞技门槛 | CONFIRM |
| R2 触发预注册止损 | CONFIRM |
| 当前 PBRS 配方不足以解决问题 | CONFIRM |
| R2 没有产生任何改善 | INCONCLUSIVE |
| 奖励塑形不是瓶颈 | NOT ESTABLISHED |
| 整个 reward 层已被否证 | REJECT |

还存在一个重要混杂：R2 相比 formal1 多进行了约 14.2M 步训练，且没有同步提供相同训练长度、不修改 reward 的续训对照。

因此，连这 4 场胜利来自 PBRS 还是额外训练，都无法严格区分。

建议 KB 将原结论修订为：

> 在 formal1 初始化、既定观测和程序合同下，指定的 R2 奖励塑形方案经过约 14.2M 步训练后未达到预注册竞技门槛。该配方停止投入，但不构成对整个奖励层的因果否证。

### 1.2 根因优先排查顺序

以下是**诊断优先级，而非已经证明的发生概率**。

| 优先级 | 假设 | 理由 |
|---|---|---|
| H1 | move 指令执行能力不足 | 导航正确不代表运动正确 |
| H2 | 状态机与速度控制不匹配 | 恒速、转向饱和、折返条件均未标定 |
| H3 | 携带态运动能力退化 | 空载与负载可能存在显著分布差异 |
| H4 | 目标选择及对抗策略不足 | 最近鸭苗不一定是最有价值目标 |
| H5 | 观测不足 | 已有 bearing，尚不能断定必须视觉感知 |
| H6 | reward 与优化问题 | 当前配方失败，其他机制尚未排除 |

我不建议现在把观测不足确定为主要根因。程序已经能够获取 `stray_bearing`，关键是它究竟代表哪个目标、更新频率如何、是否存在目标切换，以及 move 是否真的执行了程序下发的运动指令。

### 1.3 Phase 0 缺少最关键的一组遥测

原方案主要采集任务结果，没有完整采集**控制指令与实际运动之间的差距**。

<card gap={2}>
  <title size="md">建议冻结的诊断链</title>
  <svg viewBox="0 0 340 331" width="100%">
    {#each [{a:"目标选择",b:"目标 ID / 距离 / 方位 / 切换",c:"#64748b"},{a:"程序决策",b:"节点 / 转移原因 / vx、wz 指令",c:"#64748b"},{a:"实际运动",b:"实际速度 / 角速度 / 跟踪误差",c:"#d97706"},{a:"捕获与携带",b:"拾取 / 脱落 / 负载 / 摔倒",c:"#64748b"},{a:"交付与竞技",b:"送达 / 周期耗时 / 胜负原因",c:"#64748b"}] as p,i}
      <rect x="13" y={5+i*67} width="314" height="52" rx="8" fill={p.c} fillOpacity=".09" stroke={p.c} strokeOpacity=".65"/>
      <text x="170" y={25+i*67} fontSize="12" fontWeight="600" fill={p.c} textAnchor="middle">{p.a}</text>
      <text x="170" y={43+i*67} fontSize="10.5" fill="currentColor" textAnchor="middle">{p.b}</text>
      {#if i<4}
        <path d={`M170 ${57+i*67} v12 m-4 -5 l4 5 l4 -5`} stroke="#939393" fill="none" strokeWidth="1.4"/>
      {/if}
    {/each}
  </svg>
  <caption>橙色环节是当前草案最大的证据缺口。</caption>
</card>

建议新增以下遥测合同。

| 类别 | 必须采集 |
|---|---|
| 导航 | target_id、target_switch_count、bearing_error、distance_progress |
| 运动 | cmd_vx、actual_vx、cmd_wz、actual_wz、执行延迟 |
| 状态机 | node_dwell、transition_reason、重复切换次数 |
| 捕获 | 进入捕获范围次数、成功拾取次数、接近未拾取次数 |
| 携带 | brood 增减事件、drop 原因、携带态摔倒率 |
| 交付 | 首次送达时间、每次送达数量、完整循环耗时 |
| 对抗 | 对手首次拾取、对手送达、争夺事件、终局原因 |
| 分布 | 空载、单鸭、多鸭分层统计 |

若官方 CLI 无法直接暴露某项，则标记 `UNAVAILABLE`，不要用推测值代替实测值。训练环境提供的特权信息只能用于诊断，不能默认视为比赛允许的策略输入。

### 1.4 建议新增 Phase 0 强制对照

| 编号 | Program | Move | 用途 |
|---|---|---|---|
| D0 | train3 | 原生 walk | 测试原程序能力 |
| D1 | train3 | formal1 | RL 基线 |
| D2 | train3 | RL-R2 | 奖励修改后结果 |
| D3 | 已验证的历史程序 | 原生 walk | 竞技参照 |
| D4 | 同一历史程序 | formal1 | 检查运动能力迁移 |

D3/D4 仅在程序与 move 接口兼容时执行，否则明确记录不可比原因。

既往 brood 战役中，`x15_seekraid_08` 曾在 house-hard 合并样本上取得 71-54-3，即 55.47%，虽然未通过完整晋级门，但足以作为值得重新验证的历史正对照。不能直接跨版本引用为本轮基线。<MemoryCite />

如果 D0 显著优于 D1，那么首先需要解决的就不是视觉，而是 RL move 是否具有替代原生运动的资格。

---

## R2｜换层优先级与遗漏层

**裁决：REVISE — 保留 A，新增 D，B/C 改为诊断驱动。**

### 2.1 原方案遗漏了两个不同性质的问题

**D 层：运动指令与策略接口标定（Control Contract）。**

这层介于状态机与 RL move 之间，可能完全不需要重新训练。

例如：

- `vx=0.18` 对原生 walk 和 formal1 是否具有相同物理意义？
- 转向指令是否被裁剪、归一化或重新缩放？
- move 是否实际接收到动态指令？
- seek/home 是否使用了预期的导出权重？
- 空载、携带时的速度响应曲线是否一致？
- 训练环境与官方运行时的动作执行语义是否一致？

**E 层：目标选择与对抗决策（Tactical Policy）。**

即使运动、拾取、送达全部正常，也可能因为目标选择而输掉比赛。

例如近端鸭苗是否值得争夺、何时提前返巢、领先时是否应该降低风险、落后时是否应该改变争夺策略。

这与单纯修改 `vx` 或 `k` 不属于同一个问题。

### 2.2 建议的新路线

<card gap={2}>
  <svg viewBox="0 0 350 376" width="100%">
    <rect x="74" y="5" width="202" height="40" rx="8" fill="#64748b" fillOpacity=".1" stroke="#64748b"/>
    <text x="175" y="21" fontSize="12" fontWeight="600" textAnchor="middle" fill="currentColor">Phase 0 · 诊断基线</text>
    <text x="175" y="36" fontSize="10" textAnchor="middle" fill="currentColor">D0–D4 对照 + 全链遥测</text>
    <path d="M175 45 V62" stroke="#888" fill="none"/>
    <rect x="74" y="62" width="202" height="40" rx="8" fill="#d97706" fillOpacity=".09" stroke="#d97706"/>
    <text x="175" y="78" fontSize="12" fontWeight="600" fill="#d97706" textAnchor="middle">D · 控制接口标定</text>
    <text x="175" y="93" fontSize="10" fill="currentColor" textAnchor="middle">零训练，强制前置</text>
    <path d="M175 102 V119" stroke="#888" fill="none"/>
    <rect x="74" y="119" width="202" height="40" rx="8" fill="#16a34a" fillOpacity=".09" stroke="#16a34a"/>
    <text x="175" y="135" fontSize="12" fill="#16a34a" fontWeight="600" textAnchor="middle">A · 程序层筛选</text>
    <text x="175" y="150" fontSize="10" fill="currentColor" textAnchor="middle">A3 → A1，先零训练</text>
    <path d="M175 159 V180 H56 V201 M175 180 V201 M175 180 H294 V201" fill="none" stroke="#888"/>
    {#each [{x:3,t:"B · 感知",s:"定位失败",q:"观测升级"},{x:122,t:"C · 动作",s:"携带失灵",q:"负载课程"},{x:241,t:"E · 战术",s:"效率不足",q:"目标与对抗"}] as p}
      <rect x={p.x} y="201" width="106" height="64" rx="7" fill="#64748b" fillOpacity=".08" stroke="#64748b"/>
      <text x={p.x+53} y="218" fontSize="11.5" fontWeight="600" textAnchor="middle" fill="currentColor">{p.t}</text>
      <text x={p.x+53} y="237" fontSize="10.5" textAnchor="middle" fill="currentColor">{p.s}</text>
      <text x={p.x+53} y="253" fontSize="10.5" textAnchor="middle" fill="currentColor">{p.q}</text>
    {/each}
    <path d="M56 265 V285 H294 V265 M175 265 V303" stroke="#888" fill="none"/>
    <rect x="55" y="303" width="240" height="54" rx="8" fill="#64748b" fillOpacity=".08" stroke="#64748b"/>
    <text x="175" y="324" fontSize="12" fontWeight="600" textAnchor="middle" fill="currentColor">独立确认与双重归因</text>
    <text x="175" y="343" fontSize="10.5" textAnchor="middle" fill="currentColor">竞技能力门 + RL 增量贡献门</text>
  </svg>
  <caption>分支不代表并行训练授权。Phase 0 证据决定下一层。</caption>
</card>

### 2.3 分流不能只依赖“是否拾取”

| 诊断现象 | 优先进入 |
|---|---|
| 指令正确，实际运动明显偏离 | D |
| 目标频繁切换、转向振荡 | A |
| 能接近鸭苗但无法拾取 | A/D，先核捕获机制 |
| 目标信息本身不足或错误 | B |
| 空载正常、携带明显退化 | C |
| 能稳定交付但输给对手 | A/E |
| 训练侧正常、CLI 显著退化 | D，暂停其他层 |
| 证据不足或多因素无法区分 | INCONCLUSIVE |

**B 不应天然排在 C 之前，C 也不应等待 B 失败后才允许研究。** 两者解决不同的故障，应由诊断结果选择。

---

## R3｜实验空间、统计门禁与可证伪性

**裁决：REVISE — A3 值得做，但当前评测设计不足以支撑晋级。**

### 3.1 A3 参数扫描需要补齐转向维度

当前变量主要覆盖返程和前进速度，却没有覆盖转向控制。对于需要频繁追踪移动目标的任务，转向饱和可能比直线速度更重要。

建议第一批冻结为：

| 实验族 | 候选值 | 基准 |
|---|---|---|
| A3-K 携带返程阈值 | 1、2、3 | 3 |
| A3-R 提前返程距离 | 2、4、6 | 4 |
| A3-V 恒定速度 | 0.12、0.18、0.24、0.30 | 0.18 |
| A3-G 转向增益 | 1.5、3、4.5 | 3 |
| A3-W 转向限幅 | 0.4、0.6、0.8 | 0.6 |
| A3-P 速度剖面 | 恒速、对齐加速 | 恒速 |

所有数值必须先通过 kit 合法性与 D 层实际响应检查。这里建议的新增数值是探索点，并非已验证安全有效的控制参数。

按一次仅改变一个实验因子计算，去除重复基线，共 **13 个配置（含基线）**。

建议将 seek 与 home 的控制参数分开研究；第一批必须明确哪些节点受到每个实验因子的影响。

需要特别注意：对齐加速方案同时改变了前进速度和转弯速度。可以将它注册为一个整体的策略因子，但不能据此单独归因某个速度参数有效。

### 3.2 当前评测真的足够便宜吗？

依据所报 4 seeds × 8 rounds ≈ 5 秒，暂按线性外推，每个 seed 保留相同的 8 rounds。

{@body const [arms,setArms]=DIL.useState(13)}
{@body const [screen,setScreen]=DIL.useState("16")}
{@body const [confirm,setConfirm]=DIL.useState("64")}
{@body const [hold,setHold]=DIL.useState("128")}
{@body const secs=(arms*Number(screen)*2+3*Number(confirm)*2+3*Number(hold)*2)*5/4}
<card gap={3}>
  <title size="md">零训练评测成本估算</title>
  <row align="center">
    <caption>初筛配置数（含基线）</caption>
    <spacer/>
    **{arms}**
  </row>
  <slider min={5} max={40} step={1} value={arms} onChange={setArms}/>
  <row align="center">
    <text size="sm">初筛 seeds</text>
    <spacer/>
    <segmented-control size="sm" options={[{"label":"8","value":"8"},{"label":"16","value":"16"},{"label":"32","value":"32"}]} value={screen} onChange={setScreen}/>
  </row>
  <row align="center">
    <text size="sm">确认 seeds</text>
    <spacer/>
    <segmented-control size="sm" options={[{"label":"32","value":"32"},{"label":"64","value":"64"},{"label":"128","value":"128"}]} value={confirm} onChange={setConfirm}/>
  </row>
  <row align="center">
    <text size="sm">独立终验 seeds</text>
    <spacer/>
    <segmented-control size="sm" options={[{"label":"64","value":"64"},{"label":"128","value":"128"},{"label":"256","value":"256"}]} value={hold} onChange={setHold}/>
  </row>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>预计串行耗时</caption>
      <title size="2xl" color="default" tabularNums={true}>{(secs/60).toFixed(1)} 分钟</title>
    </grid-item>
    <grid-item>
      <caption>总模拟 rounds</caption>
      <title size="2xl" tabularNums={true}>{(secs/5*32).toLocaleString()}</title>
    </grid-item>
  </grid>
  {#each [{n:"初筛",s:arms*Number(screen)*2*1.25},{n:"确认",s:3*Number(confirm)*2*1.25},{n:"终验",s:3*Number(hold)*2*1.25}] as p}
    <box gap={1}>
      <row align="center">
        <caption>{p.n}</caption>
        <spacer/>
        <caption>{(p.s/60).toFixed(1)} min</caption>
      </row>
      <box height={8} radius="sm" background="surface-tertiary" clip>
        <box height={8} radius="sm" background="#6486b4" width={`${100*p.s/secs}%`}/>
      </box>
    </box>
  {/each}
  <caption>假设 easy/hard 双对手，确认与终验各三个配置。未计启动、遥测、复核、上报及异常重跑开销。</caption>
</card>

结论是：即使扩大确认池和终验池，计算成本依然可能远低于一次 120 分钟训练。

但计算便宜不代表上报代价为零，必须先处理 R4 的外部副作用问题。

### 3.3 正式划分三个互斥种子池

| 阶段 | 建议规模 | 作用 |
|---|---:|---|
| SCREEN | 16 seeds | 淘汰明显失败方案 |
| CONFIRM | 64 seeds | Top 2 与基线配对比较 |
| HOLDOUT | 128 seeds | 唯一候选独立终验 |

三个池必须互斥，且排除已用于历史调参的种子。候选、基线使用相同种子、相同双方位置安排、相同对手版本。

不得根据 HOLDOUT 结果再挑选第二名。如果终验失败，应结束本轮，另开新版本与新保留池。

### 3.4 best-half 存在一个严重的统计陷阱

我接受继承 best-half 的研究目的，但必须明确它的计算单位。

假设有 64 场二元胜负，实际赢了 20 场。如果先按胜负排序，再取表现最好的 32 场：

<card gap={2}>
  <title size="md">同一组结果，不同统计口径</title>
  <caption>示例：20 胜 / 64 场</caption>
  <svg viewBox="0 0 320 112" width="100%">
    {#each Array.from({length:64},(_,i)=>i) as i}
      <rect x={8+(i%16)*19.2} y={7+Math.floor(i/16)*22} width="15" height="16" rx="3" fill={i<20?"#16a34a":"#9ca3af"} opacity={i<32?1:.35}/>
    {/each}
    <rect x="4" y="3" width="308" height="44" rx="5" stroke="#d97706" strokeWidth="1.5" fill="none" strokeDasharray="4 3"/>
    <text x="160" y="106" fontSize="10" fill="currentColor" textAnchor="middle">虚线框：事后选出的最佳一半</text>
  </svg>
  <grid columns={2}>
    <grid-item>
      <caption>完整胜率</caption>
      <title size="2xl">31.25%</title>
    </grid-item>
    <grid-item>
      <caption>事后 best-half</caption>
      <title size="2xl" color="#d97706">62.50%</title>
    </grid-item>
  </grid>
</card>

同一组数据，可以从不合格直接变成通过 55% 晋级门。

如果 best-half 按 seed 聚合后选取，偏差依然存在，只是程度不同。

建议冻结如下：

- `best_half`：保留为潜力研究主指标，明确聚合单位、排序方向、奇数处理及并列规则。
- `all_seed_winrate`：竞技晋级的强制指标。
- `paired_delta`：基于完整配对 seed 计算，不允许各策略分别选取最佳半池后相减。
- `bottom_half`：披露鲁棒性，不允许隐藏尾部失效。
- `W-L-BL`：三元组完整披露，双负不得从分母中静默删除。
- 置信区间采用 seed 级配对 bootstrap，不能默认同一 seed 下的 rounds 相互独立。

若 owner 坚持 best-half 作为研究主指标，可以保留，但不得替代全样本竞技门禁。

### 3.5 重写门禁，消除灰区歧义

建议以下阈值作用于完整样本胜率，研究指标另报。

| 门 | 条件 | 结果 |
|---|---|---|
| Sanity 止损 | easy <45% | STOP |
| Sanity 灰区 | 45%≤easy<70% | HOLD |
| Hard 止损 | hard <15% | STOP 当前候选 |
| 确认续跑 | easy≥70%，hard≥45% | CONTINUE |
| 终验晋级 | easy≥70%，hard≥55%，配对提升≥15pp | 候选晋级 |
| 统计支持 | 配对提升 95% CI 下界>0 | 支持稳定正增益 |

其中，STOP 条件优先。初筛结果只用于筛选，不直接作层级否证；未达到确认续跑条件又未触发 STOP 的候选统一为 HOLD，不自动获得追加训练权限。

这里的 `+15pp` 必须写明比较对象，不能在 formal1、历史最佳程序和原生 walk 之间事后选择最有利的参照。

### 3.6 A1 单鸭流水线可能并不是独立实验

原状态机已有 `brood≥k → home`。

当 `k=1` 时，A3-K1 已经实现了单鸭返航。因此 A1 必须明确相较 A3-K1 的新增控制流，否则属于重复实验。

另外，单鸭循环存在天然的时间上限问题。60 秒内完成四次单鸭交付，平均完整循环不得超过 15 秒，且还需要考虑首次出发、争夺、恢复、掉鸭和提前终局。

<card gap={2}>
  <title size="md">单鸭循环的理论时间余量</title>
  {#each [10,12,14,15,18] as t}
    <box gap={1}>
      <row align="center">
        <text size="sm">{t} 秒 / 循环</text>
        <spacer/>
        <text color={t*4>60?"danger":t*4===60?"secondary":"success"} size="sm" weight="medium">{t*4} 秒 · {60-4*t>=0?`余 ${60-4*t} 秒`:`超 ${4*t-60} 秒`}</text>
      </row>
      <svg viewBox="0 0 320 16" width="100%">
        <rect x="0" y="2" width="320" height="12" rx="3" fill="#9ca3af" opacity=".15"/>
        {#each [0,1,2,3] as k}
          <rect x={k*t*4.4} y="2" width={t*4.4-2} height="12" rx="2" fill={t*4>60?"#dc2626":"#4285b4"} opacity={1-k*.1}/>
        {/each}
        <line x1="264" x2="264" y1="0" y2="16" stroke="currentColor" strokeWidth="1.2"/>
      </svg>
    </box>
  {/each}
  <caption>竖线为 60 秒上限。仅为达成四鸭目标的理论计算，不代表超时一定判负。</caption>
</card>

A1 建议重新定义为：在 A3-K1 基础上，仅改变 settle 后重新进入 seek 的机制，并保留送达确认，测试是否减少无效停留。

---

## R4｜依赖隔离、外部副作用与训练合同

**裁决：REVISE — B 可以准备接口，但尚不具备直接训练准入条件。**

### 4.1 B 层首先要证明新增信息有价值

`stray_bearing` 已经存在。如果通过 picture 编码器重新预测相同 bearing，可能只是用一个有误差、有延迟的模型替代现有确定性标量。

因此 B 必须增加一个零训练的信息价值上界实验。

| 对照 | 输入 | 验证目的 |
|---|---|---|
| B0 | 现有合法标量 | 当前信息基线 |
| B1 | 诊断环境真实目标方位、距离 | 新增信息潜在价值 |
| B2 | 真实信息加入延迟与误差 | 可接受误差范围 |
| B3 | 实际 sense 输出 | 编码器实际净收益 |

B1/B2 仅限允许访问这些信息的离线诊断环境，不得作为官方竞技提交方案。

如果 B1 相比 B0 都没有明显改善，停止编码器训练。即使视觉模型预测精度很高，也没有证明它能提高竞技成绩。

若现有 `stray_dist` 与 `stray_bearing` 已经完整表达所需目标，则 B 应转向研究多目标选择、遮挡或目标身份连续性，而不是重复预测同一组信息。

### 4.2 sense-oppvel 依赖隔离

建议采用冻结工件交接，不共享活动工作树。

| 合同项 | 强制要求 |
|---|---|
| source_commit | 固定代码版本 |
| picture_schema | 尺寸、通道、坐标系、dtype |
| frame_timing | 采样频率、延迟、时间戳 |
| dataset_manifest | 数据清单及完整哈希 |
| split_manifest | 按 episode/seed 隔离 |
| encoder_sha256 | 权重身份 |
| runtime_contract | 推理耗时、导出格式、合法性 |
| fallback | 无输出或异常时的确定性行为 |

另一条线继续演进不应改变本轮冻结输入。若上游版本变化，必须作为新候选重新登记。

### 4.3 CLI 上报不是普通的日志问题

当前已有事实是：隔离 HOME 与 `NO_UPLOAD` 没有可靠阻断 runs 上报。

因此现阶段不得继续将正式 CLI 评测描述为完全本地、无外部副作用的实验。

实际代价至少存在四类：

| 风险 | 当前判断 |
|---|---|
| 玩家页记录污染 | 已存在上报事实 |
| 候选策略或参数暴露 | 取决于实际公开字段，待核 |
| 账户配额、评级或排名影响 | 未核实，不能假设为零 |
| 高频调用及平台规则影响 | 未核实 |

必须区分：

`budget=null` ≠ 无限外部调用授权 ≠ 无限提交授权。

建议采用以下治理口径：

**离线筛选优先，官方 CLI 负责必要的一致性与终验。** 前提是离线运行路径已经被验证与官方结果具有足够一致性；否则需先获得 owner 对预期上报数量及可见范围的明确认可。

不能因为 simulate 只需要几秒，就默认批准批量外部上报。

### 4.4 C 层当前违反单变量纪律

现有 C 同时修改了三个因素：

| 变化 | 所属因子 |
|---|---|
| 初始 brood≥1 | 初始状态分布 |
| 删除 PBRS，仅保留送达事件 | Reward |
| easy→hard | 对手课程 |

如果 C 成功，将无法区分是课程、奖励还是对手变化造成的。

建议拆分：

| 编号 | 唯一变化 |
|---|---|
| C0 | 原配方等步数续训对照 |
| C1 | 仅改变携带态初始化 |
| C2 | 在 C1 对照下仅改变奖励合同 |
| C3 | 在选定前驱合同下仅改变对手课程 |

尤其不能未经验证直接将 reward 改为纯送达事件。若实际送达极少，可能形成几乎没有有效学习信号的稀疏奖励环境。

此外，必须验证携带态初始化是合法物理状态，不能只改 `brood` 计数而没有实际附着关系、物体姿态或动力学状态。

---

## R5｜终审与冻结清单

**裁决：REVISE，建议改版为 RLR3-PLAN-v2。**

### 5.1 强制整改清单

{@body const issues=[["P1-01","收窄 R2 否证范围，删除奖励层整体否证"],["P1-02","增加原生 walk、formal1、R2 同程序配对对照"],["P1-03","增加 D 层运动合同与运行时一致性验证"],["P1-04","补齐控制、拾取、携带、交付和对抗遥测"],["P1-05","定义诊断分流规则及证据不足处置"],["P1-06","分离 SCREEN、CONFIRM、HOLDOUT 种子池"],["P1-07","冻结 best-half、全样本及配对统计合同"],["P1-08","分离竞技晋级与 RL 增量归因"],["P1-09","明确 CLI 上报权限及外部副作用"],["P1-10","拆分 C 层混合干预，增加等步数对照"],["P1-11","消除 A3-K1 与 A1 重复定义"],["P1-12","增加 B 层信息价值上界及依赖冻结合同"]]}
{@body const [done,setDone]=DIL.useState([])}
<card gap={3}>
  <row align="center">
    <title size="md">PREREG v2 冻结检查表</title>
    <spacer/>
    <caption>{done.length}/12</caption>
  </row>
  <box height={6} radius="full" background="surface-tertiary" clip>
    <box height={6} radius="full" background="#16a34a" width={`${done.length/12*100}%`}/>
  </box>
  {#each issues as item,i}
    <checkbox key={i} checked={done.includes(i)} onChange={v=>setDone(old=>v?[...old,i]:old.filter(x=>x!==i))}><text size="sm"><bold>{item[0]}</bold>　{item[1]}</text></checkbox>
  {/each}
  <divider/>
  <caption>勾选仅供整改跟踪，不代表已经取得独立验收或执行授权。</caption>
</card>

### 5.2 必须建立双重成功标准

这是本次评审最重要的修改。

设：

- P0：原始 train3 程序。
- P1：优化后的程序。
- W：原生 walk。
- R：冻结的 RL move。

形成一个 2×2 的归因矩阵。

<card gap={2}>
  <grid columns={["0.9fr","1fr","1fr"]} gap={2}>
    <grid-item><box/></grid-item>
    <grid-item><box align="center"><text weight="medium" size="sm">原生 walk</text></box></grid-item>
    <grid-item><box align="center"><text weight="medium" size="sm">RL move</text></box></grid-item>
    <grid-item><box justify="center" height="78px"><text weight="medium" size="sm">原程序 P0</text></box></grid-item>
    <grid-item><box background="surface-secondary" radius="md" padding={3} align="center" justify="center" height="78px">
      <title size="xl">P0-W</title>
      <caption>原生基线</caption>
    </box></grid-item>
    <grid-item><box background="surface-secondary" radius="md" padding={3} align="center" justify="center" height="78px">
      <title size="xl">P0-R</title>
      <caption>RL 基线</caption>
    </box></grid-item>
    <grid-item><box justify="center" height="78px"><text weight="medium" size="sm">新程序 P1</text></box></grid-item>
    <grid-item><box background="surface-secondary" radius="md" padding={3} align="center" justify="center" height="78px">
      <title size="xl">P1-W</title>
      <caption>程序优化对照</caption>
    </box></grid-item>
    <grid-item><box border={{size:1,color:"#16a34a"}} radius="md" padding={3} align="center" justify="center" height="78px">
      <title size="xl">P1-R</title>
      <caption>最终候选</caption>
    </box></grid-item>
  </grid>
  <divider/>
  <row align="center">
    <caption>程序贡献（固定 RL）</caption>
    <spacer/>
    **P1-R − P0-R**
  </row>
  <row align="center">
    <caption>RL 贡献（固定新程序）</caption>
    <spacer/>
    **P1-R − P1-W**
  </row>
  <row align="center">
    <caption>总系统提升</caption>
    <spacer/>
    **P1-R − P0-W**
  </row>
</card>

这里的差值均指同一竞技指标在相同样本上的配对差，而不是程序文件之间的运算。

进一步计算交互效应：

\[
I=[S(P_1,R)-S(P_1,W)]-[S(P_0,R)-S(P_0,W)]
\]

如果交互项为正，说明新程序可能更适合 RL move；但仍需结合置信区间判断可靠性。

| 实验结果 | 允许声明 |
|---|---|
| P1-R 优于 P0-R，但不如 P1-W | 程序优化有效，RL 未证明增益 |
| P1-R 与 P1-W 接近 | RL 增量价值未证实 |
| P1-R 显著优于 P1-W | RL 存在正向增量证据 |
| 两种 move 均无法改善 | 当前程序方案不足 |
| 只有 RL 配合 P1 显著改善 | 存在程序与运动策略协同证据 |

2×2 对照不违反单变量纪律。每条因果比较边仍然只改变一个因素。

### 5.3 线上评级规则也需要修订

原评级区间可以保留为竞技目标，但不能直接作为 RL 因果成立的证据。

| 线上评级 | 建议裁决 |
|---|---|
| ≥1520 | COMPETITIVE_TARGET_MET |
| 1462≤rating<1520 | COMPETITIVE_INCONCLUSIVE |
| <1462 | COMPETITIVE_TARGET_NOT_MET |

并且要预注册评级读取时点、最少有效对局、是否 provisional、版本身份及对手覆盖。没有满足评级成熟条件时，统一为 `INSUFFICIENT_EVIDENCE`。

一次低评级不能直接否证整个 RL 技术路线，一次高评级也不能自动证明 RL 是贡献来源。

---

## 六、最终执行拍板

| 工作项 | 裁决 |
|---|---|
| 停止 R2 原配方追加训练 | <text color="success" weight="medium">CONFIRM</text> |
| R3 换层方向 | <text color="success" weight="medium">CONFIRM</text> |
| Phase 0 诊断设计 | <text color="warning" weight="medium">REVISE</text> |
| D 控制合同层 | <text color="success" weight="medium">ADD</text> |
| A3 零训练参数筛选 | <text color="success" weight="medium">CONFIRM WITH CONDITIONS</text> |
| A1 状态机重排 | <text color="warning" weight="medium">REVISE</text> |
| B 感知层接口预备 | <text color="success" weight="medium">DESIGN ONLY</text> |
| B 编码器训练 | HOLD |
| C 携带课程训练 | HOLD |
| E 战术层 | ADD / CONDITIONAL |
| budget=null | CONFIRM |
| 批量 CLI 外部上报 | HOLD |
| 官方 submit | NOT AUTHORIZED |
| PREREG v1 冻结 | <text color="danger" weight="medium">NOT APPROVED</text> |

### 机器可读裁决

```json
{
  "review_id": "RLR3-PLAN-v1",
  "review_rounds": 5,
  "verdict": "REVISE",
  "review_scope": "DESIGN_REVIEW_ONLY",
  "independent_execution": false,
  "prereg_freeze": "NOT_APPROVED",
  "r2": {
    "specific_recipe": "FALSIFIED_AGAINST_GATE",
    "reward_layer": "NOT_FALSIFIED",
    "continue_same_recipe": false
  },
  "recommended_sequence": [
    "PHASE_0_DIAGNOSTICS",
    "D_CONTROL_CONTRACT",
    "A3_PROGRAM_SCREEN",
    "A1_STRUCTURAL_IF_JUSTIFIED",
    "B_OR_C_OR_E_BY_DIAGNOSIS",
    "INDEPENDENT_HOLDOUT",
    "COMPETITIVE_AND_RL_ATTRIBUTION"
  ],
  "mandatory_baselines": [
    "P0_WALK",
    "P0_FORMAL1",
    "P0_RL2",
    "P1_WALK",
    "P1_SELECTED_RL"
  ],
  "proposed_seed_pools": {
    "screen": 16,
    "confirm": 64,
    "holdout": 128,
    "mutually_disjoint": true,
    "paired_by_seed": true
  },
  "metrics": {
    "research_primary": "BEST_HALF_PREREG_DEFINED",
    "competitive_primary": "ALL_SEED_WINRATE",
    "causal_primary": "PAIRED_RL_MINUS_MATCHED_WALK",
    "uncertainty": "SEED_CLUSTER_PAIRED_BOOTSTRAP",
    "report_w_l_bl": true
  },
  "budget": null,
  "p0_count": 0,
  "p1_count": 12,
  "training_authorized": false,
  "bulk_external_reporting_authorized": false,
  "official_submit_authorized": false,
  "next_candidate": "RLR3-PLAN-v2"
}
```

## 七、对整个 RL 战役的判断

我认为目前最值得优先回答的问题，甚至不是如何把 RL-R3 的胜率从 6.3% 提升到 55%，而是：

**在完全相同的状态机、目标选择和运动指令下，训练出来的 RL move 究竟是否比原生 walk 更有价值？**

这是整个战役的基础假设，验证它不需要新增训练。

如果原生 walk 配合 train3 就能显著超过 formal1，那么下一轮应该集中解决运动策略与控制合同；如果两者都很差，则优先修复程序；如果两者空载相近、携带后才出现巨大差距，则 C 层具有明确的立项依据。

建议下一版 PREREG 先冻结 **Phase 0 + D + A3 的零训练诊断与筛选合同**，B/C/E 只冻结触发条件，不提前冻结具体训练配方。这样既能避免再次投入两小时训练才发现换错了层，也能最终区分我们是在做出一个更强的 DuckBench 参赛程序，还是在证明强化学习确实创造了额外的竞技价值。