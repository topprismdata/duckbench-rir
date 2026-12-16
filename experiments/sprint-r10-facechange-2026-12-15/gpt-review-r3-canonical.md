# GPT 评审 R3 验收轮（会话 6b20bda2-ac64-83ea-ac80-3106f6e469e4，2026-12-15，containment=null）

# R10-MARK-7f2a-ROUND3｜v4 整改验收

本轮仅针对 R2 遗留的六项 P0、P1-08 及追加资格进行验收，不重新开启战略讨论，也不引入新的训练方向。

v4 已经基本建立完整的实验治理框架。剩余问题集中在**判据的可执行性、统计估计对象和判决分支的闭合性**，而不是研究方向本身。

## 一、逐项验收

| 编号 | 整改事项 | 验收结果 |
|---|---|---|
| P0-1 | 真实奖励差与可执行暴露判据 | <badge color="warning">PARTIALLY_ADDRESSED</badge> |
| P0-2 | 技术有效性与干预信息量拆门 | <badge color="success">ADDRESSED</badge> |
| P0-3 | 机制三分法、时间符号、非劣效边界 | <badge color="warning">PARTIALLY_ADDRESSED</badge> |
| P0-4 | 竞技替代门数学口径 | <badge color="warning">PARTIALLY_ADDRESSED</badge> |
| P0-5 | 全量运行冻结与剂量披露 | <badge color="success">ADDRESSED</badge> |
| P0-6 | 面板重定性与双层指标 | <badge color="warning">PARTIALLY_ADDRESSED</badge> |
| P1-08 | 剂量账本、墙钟上限、追加资格 | <badge color="warning">PARTIALLY_ADDRESSED</badge> |

这里的 ADDRESSED 指方案设计层面通过，不代表尚未提交的代码、配置、仪表和哈希已经完成实际核验。

---

## 二、逐项验收依据与必改内容

### P0-1｜真实奖励差与可执行暴露判据

<badge color="warning">PARTIALLY_ADDRESSED</badge>

**依据：** 已正确引入实际奖励差 Δr、逐 update 暴露日志和三项量化门槛，但现有门槛仍不能排除大量极弱干预导致的假证伪。

考虑以下反例：

| 暴露指标 | 假设实验结果 | 当前判定 |
|---|---:|---|
| 暴露 transition 数 | 15,000 | PASS |
| 含暴露样本的 updates | 30% | PASS |
| 暴露 episode 占比 | 25% | PASS |
| 暴露样本速度 | 2.50001 m/s | 无强度门 |
| 实际奖励干预强度 | 极微弱 | 无强度门 |

三项暴露门全部通过，但两种奖励配置之间的实际差异仍可能微不足道。

如果最终没有速度分布位移，按照 v4 就可能判为 FALSIFY_AT_DOSE。这仍然存在假证伪路径。

**必改内容：**

在现有三条暴露门之外，增加实际干预强度门，例如对训练期 `mean(Δr)` 或归一化累计 `Δr` 设置最低有效阈值。

同时，暴露门的标定应尽量使用历史训练 rollout 数据，而不是只使用 TS 评估速度分布。后者不能直接标定每次 optimizer update 的有效暴露强度。

接受仅以 B 臂作为充分暴露的主要判定对象，但 A 臂的暴露数据仍应完整披露。

---

### P0-2｜技术有效性与干预信息量拆门

<badge color="success">ADDRESSED</badge>

**依据：** 已将技术运行失败、有效运行但干预暴露不足、充分暴露后排除有意义增益三种情形明确分开。

| 情况 | 裁决 |
|---|---|
| 技术运行失败 | VOID |
| 有效运行，暴露不足 | INCONCLUSIVE_AT_DOSE |
| 暴露充分，CI 排除 MDE | FALSIFY_AT_DOSE |

通过。

实施时注意：门 2 未通过，只应结束机制判定路径，不应阻止独立的竞技判定与预算判定。例如即使机制暴露不足，仍应报告已经获得的装配竞技读数。

---

### P0-3｜机制三分法、时间符号与非劣效边界

<badge color="warning">PARTIALLY_ADDRESSED</badge>

**依据：** 机制三分法、配对 bootstrap 参数、finish_t 改善方向及非劣效数值均已明确，但高速占比佐证的判决作用及非劣效统计定义尚未完全闭合。

机制三分法通过：

<box border radius="lg" padding={3} gap={3}>
  <title size="md">以 +0.020 m/s 为最小有意义效应</title>
  <svg viewBox="0 0 340 162" width="100%">
    <rect x="205" y="8" width="114" height="126" fill="#29966e" opacity=".05"/>
    {#each [20,112.5,205,297.5] as x}
      <line x1={x} x2={x} y1="8" y2="136" stroke="currentColor" opacity=".09"/>
    {/each}
    <line x1="205" x2="205" y1="8" y2="136" stroke="#d97706" strokeDasharray="4 3" strokeWidth="1.6"/>
    <text x="211" y="17" fill="#d97706" fontSize="10">MDE</text>
    {#each [{lo:54,hi:175,y:38,c:"#808080"},{lo:146,hi:260,y:79,c:"#d97706"},{lo:221,hi:310,y:120,c:"#29966e"}] as r}
      <line x1={r.lo} x2={r.hi} y1={r.y} y2={r.y} stroke={r.c} strokeWidth="3" strokeLinecap="round"/>
      <line x1={r.lo} x2={r.lo} y1={r.y-5} y2={r.y+5} stroke={r.c} strokeWidth="2"/>
      <line x1={r.hi} x2={r.hi} y1={r.y-5} y2={r.y+5} stroke={r.c} strokeWidth="2"/>
      <circle cx={(r.lo+r.hi)/2} cy={r.y} r="4" fill={r.c}/>
    {/each}
    {#each [{x:20,t:"−0.02"},{x:112.5,t:"0"},{x:205,t:"+0.02"},{x:297.5,t:"+0.04"}] as t}
      <text x={t.x} y="153" fontSize="10" textAnchor="middle" fill="currentColor">{t.t}</text>
    {/each}
  </svg>
  <row align="center">
    <box size="9px" radius="full" background="#808080"/>
    <text size="sm">FALSIFY_AT_DOSE：排除目标量级增益</text>
  </row>
  <row align="center">
    <box size="9px" radius="full" background="#d97706"/>
    <text size="sm">INCONCLUSIVE：不能确定是否达到 MDE</text>
  </row>
  <row align="center">
    <box size="9px" radius="full" background="#29966e"/>
    <text size="sm">MECHANISM_POSITIVE：超过 MDE</text>
  </row>
  <caption>示意置信区间，并非实际实验结果。横轴单位：m/s。</caption>
</box>

finish_t 的符号修正也通过。

剩余必改两点：

**第一，明确 +5 pp 佐证指标是否具有否决权。**

如果平均速度通过 MECHANISM_POSITIVE 门，但高速占比下降 2 pp，最终如何裁决？

建议保持主指标唯一性：+5 pp 只作机制方向一致性佐证，不改变主指标判词；若未达到，则记录 `SUPPORT_NOT_CONFIRMED`。

**第二，明确非劣效统计定义。**

将“完成率下降 ≤ −1 个 seed”修正为：

\[
N_{\mathrm{complete},B}-N_{\mathrm{complete},A}\geq-1
\]

并明确 falls 指的是发生跌倒的 episode 占比，还是每个 episode 的跌倒事件数。两者不能混用。

接受 +3 pp 和 −1 seed 作为候选非劣效边界，但需要在冻结前完成合理性及检验精度核查。32 个 seed 下，+3 pp 小于一个 seed 对应的 3.125 pp，判据会比较严格，这是允许的，但必须是有意识的设计选择。

---

### P0-4｜竞技替代门数学口径

<badge color="warning">PARTIALLY_ADDRESSED</badge>

**依据：** 已引入现任比较、10 ms 改善门、置信区间与独立确认，但配对均值和官方聚合指标仍未完全分离，四类竞技判决也存在未覆盖组合。

需要修正三个细节。

| 问题 | 必改内容 |
|---|---|
| Δt_BA 未明确使用哪种装配口径 | EXPLOIT 中明确使用 B 装配 vs A 装配；单节点只作诊断 |
| Δt_BI 将均值与 best-16/32 写在同一定义中 | 分别定义逐 seed 配对均值差与官方 best-16/32 聚合差 |
| 64–95 独立确认仅要求“同向” | 明确需要通过哪些效应量、置信区间及非劣效条件 |

特别是，官方聚合仅要求“不劣化”，并不足以证明官方竞技成绩有所改善。

建议将竞技指标明确拆成：

\[
\Delta t_{\mathrm{pair}}=\overline{t_I-t_B}
\]

\[
\Delta t_{\mathrm{score}}=S_I-S_B
\]

其中 \(S\) 为冻结的官方兼容计分函数，两个差值均以正数表示改善。

另外，必须处理以下遗漏分支：

> B 胜 A，B 胜现任，独立确认同向，但跌倒率非劣效未通过。

此时不能 EXPLOIT，也不能默认进入当前 EXPLORE_ONLY 定义。建议安全门不通过时直接禁止替代现任，并记录具体失败原因。

所有竞技判词应具有明确优先级，保证互斥且穷尽。

---

### P0-5｜全量运行冻结、剂量披露与 MLX 设备身份

<badge color="success">ADDRESSED</badge>

**依据：** 已落实共同 warm start、fresh optimizer、resolved config 自动 diff、RNG、实际剂量披露、运行设备身份和 checkpoint 选择规则。

方案层面通过，不再增加冻结字段要求。

但正式 prereg 必须实际附上：

- A/B resolved config 与自动 diff 结果；
- 权重、环境资产和代码哈希；
- 确定的训练 seed；
- MLX 实际设备核查方式；
- optimizer、rollout、batch 等展开后的配置值。

本轮接受等墙钟训练设计，不强制改成等 optimizer updates。其结论应限定为固定墙钟预算下的干预效果。

上述附件尚未提交，因此当前只是认可冻结合同设计，不是确认运行环境已经验收。

---

### P0-6｜8–39 重定性与双层指标

<badge color="warning">PARTIALLY_ADDRESSED</badge>

**依据：** 历史面板已正确降级，新增独立确认面板及全 episode 运动收益指标，但条件速度的配对样本定义和全 episode 护栏尚未写成可执行判据。

**P0-6a：ADDRESSED。**

接受面板分工：

| Seed 面板 | 用途 |
|---|---|
| 100–115 | 训练期 checkpoint 选择 |
| 8–39 | 历史可比评估 |
| 64–95 | 候选独立确认，须先通过历史使用审计 |

64–95 未完成历史审计之前，不得宣称它已经是独立确认面板。

**P0-6b：PARTIALLY_ADDRESSED。**

目前增加的双层指标是正确方向，但仍有一个估计对象问题。

假设 A 有 30 个 seed 进入巡航窗口，B 只有 20 个，那么逐 seed 配对 bootstrap 应使用：

- 两臂共同进入窗口的 seed；
- 还是各臂分别有效的 seed；
- 还是包含失败处理的全部 32 个 seed？

必须冻结其中一种定义。

建议条件速度主指标使用共同有效 seed 配对，明确其只代表共同有效子集；同时设置最低共同覆盖要求，并将全 episode 累计前进距离与窗口进入率设置成真正具有否决作用的护栏。

如果全 episode 运动收益明显退化，不能仅因幸存子集速度提高，就解释为整体步态机制改善。

此外，“跌倒后位移记 0”应明确为**跌倒后的增量位移记零，保留跌倒之前已经取得的位移**，避免累计位置被错误归零。

---

### P1-08｜剂量账本、墙钟上限与追加资格

<badge color="warning">PARTIALLY_ADDRESSED</badge>

**依据：** A/B 各追加 30 分钟、累计训练上限 120 分钟及墙钟上限 4 小时均已明确，但追加训练的恢复点及确认面板隔离规则尚未写死。

<box border radius="lg" padding={3} gap={3}>
  <title size="md">批准的最大剂量结构</title>
  {#each ["A 臂","B 臂"] as arm}
    <row align="center">
      **{arm}**
      <box flex={1} gap={1}>
        <row gap={1}>
          <box flex={1} background="#527fae" radius="sm" padding={2} align="center">
            <text color="#ffffff" weight="medium" size="sm">30 min</text>
          </box>
          <box flex={1} background="#88888818" border={{size:1,color:"#88888850"}} radius="sm" padding={2} align="center">
            <text size="sm">+30 min</text>
          </box>
        </row>
        <row justify="between">
          <caption>基础剂量</caption>
          <caption>条件追加</caption>
        </row>
      </box>
    </row>
  {/each}
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>累计训练硬上限</caption>
      <title size="xl">120 min</title>
    </grid-item>
    <grid-item>
      <caption>工作流墙钟硬上限</caption>
      <title size="xl">4 h</title>
    </grid-item>
  </grid>
</box>

必改内容很少：

1. 追加必须从各臂真实的 30 min 终点 checkpoint 恢复完整训练状态，而不是从 TS select-best checkpoint 重新开始。
2. 明确独立确认面板只在最终候选确定后开启。如果已经查看 30 min 的独立确认结果，则不能在追加后的 60 min 实验中继续将同一面板称为未见确认面板。
3. 墙钟超时或预算耗尽导致评价未完成时，记录 `INCOMPLETE_BUDGET`，不得强制归入 NO_GAIN。

---

## 三、专项裁决：§4 第 4 条追加资格

<badge color="success">APPROVED</badge>

**正式接受 v4 将追加资格限定为 INCONCLUSIVE_AT_DOSE，不包含 MECHANISM_POSITIVE + NO_GAIN。**

这是一项合理的资源约束，也比上一轮允许多种条件追加的方案更加保守。

| 30 min 基础实验结果 | 是否具有追加资格 |
|---|---|
| VOID | 否，按技术事故处理 |
| INCONCLUSIVE_AT_DOSE | 有条件资格，须独立复审 |
| FALSIFY_AT_DOSE | 否 |
| INCONCLUSIVE（统计区间过宽） | 否 |
| MECHANISM_POSITIVE + NO_GAIN | 否 |
| MECHANISM_POSITIVE + EXPLORE_ONLY | 否 |
| EXPLOIT | 不追加，进入竞技确认及候选保全 |

其中，INCONCLUSIVE_AT_DOSE 是追加的**必要条件，而不是充分条件**。

只有在干预暴露不足，但训练末段已显示进入有效干预区的合理迹象、追加具备明确的信息价值时，才应考虑授权。

这样能够避免一种新的预算漏洞：只要 stock walker 始终跑不到 2.5 m/s，就自动获得额外训练时间。

建议以下文字直接进入冻结合同：

> 追加训练资格仅授予基础剂量下因有效干预暴露不足而获得 INCONCLUSIVE_AT_DOSE 的有效实验。资格不构成自动授权。机制正向但未产生竞技收益、统计不确定性过大或其他原因均不得触发追加。追加至多一次，A/B 各增加 30 分钟，累计各 60 分钟。未获追加授权时，预算关闭，科学假设按实际证据状态保留。

**Q5 本轮政策裁决完成，后续不得根据实验结果扩大追加资格。**

---

## 四、最终冻结前剩余清单

不建议再修改总体架构。剩余整改可以通过一份简短的 prereg 合同补丁完成。

{@body const items=[["P0-1","暴露强度门","增加实际 Δr 的最低有效强度判据。"],["P0-3","统计判据闭合","明确 +5 pp 佐证作用、falls 分母及完成数差值方向。"],["P0-4","竞技替代合同","分离配对均值与赛制聚合；明确独立确认门与失败分支。"],["P0-6","全 episode 护栏","冻结共同有效 seed、最低覆盖率与运动收益非劣效判据。"],["P1-08","追加恢复与隔离","从真实 30 min 终点恢复；独立确认面板只在最终候选确定后开启。"]]}
{@body const [done,setDone]=DIL.useState(items.map(()=>false))}
<card gap={3}>
  <row align="center">
    <title size="md">最终合同补丁验收</title>
    <spacer/>
    <caption>{done.filter(Boolean).length}/5</caption>
  </row>
  <box height={5} radius="full" background="surface-tertiary">
    <box height={5} radius="full" background="#29966e" width={`${done.filter(Boolean).length/5*100}%`}/>
  </box>
  {#each items as item,i}
    <checkbox checked={done[i]} onChange={v=>setDone(old=>old.map((x,j)=>j===i?v:x))}>
      **{item[0]}｜{item[1]}**

      <caption>{item[2]}</caption>
    </checkbox>
  {/each}
  <divider/>
  <button block variant="outline" onClick={()=>GenUI.copy(items.map((item,i)=>`${done[i]?"[x]":"[ ]"} ${item[0]} ${item[1]}：${item[2]}`).join("\n"))}><icon name="copy" size="sm"/> 复制最终整改清单</button>
</card>

另有一项非阻断文字修正：§0 的“巡航段携带几乎全部缺口”建议改为“已测分段差异主要集中于巡航段”。目前尚未证明回放分段统计和官方成绩采用完全相同的聚合口径。

---

## 五、最终治理裁决

| 对象 | 最终状态 |
|---|---|
| Face A 研究方向 | APPROVED |
| 实验总体架构 | APPROVED |
| Stock walker 唯一起点 | APPROVED |
| 单训练对、双臂基础剂量 | APPROVED |
| 机制与竞技独立裁决 | APPROVED |
| 120 min 训练 / 4 h 墙钟预算 | APPROVED |
| 追加仅限 INCONCLUSIVE_AT_DOSE | APPROVED |
| Face B | OPEN_HYPOTHESIS / HOLD |
| Face C | DEFAULT |
| v4 完整预注册合同 | REVISE |
| 训练发射 | HOLD |

本轮不要求增加训练臂、不要求增加训练 seed、不要求重新设计奖励、不要求重新讨论战略。

# 总判决：REVISE

**这是合同闭合层面的有限整改，不是研究方案层面的否决。**

建议不再编写大篇幅 v5 方案，直接提交最终 prereg 补丁及冻结前核查结果。只要上述五项闭合，暴露仪表可用、面板历史审计通过、实际配置与哈希齐备，即具备 GO 的条件。

特别确认：**仅限 INCONCLUSIVE_AT_DOSE 的追加资格政策正式通过，无须下一轮重复讨论。**