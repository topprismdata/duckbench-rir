# R5｜24小时第二轮实验计划 · 最终技术签核

**TECHNICAL DESIGN APPROVED — PENDING L0 AUTHORIZATION**

R4.1–R4.4 全部完成技术裁决。不再增加实验方向，不再调整超参数。以下作为提交L0审批的唯一执行版本，替代此前讨论稿。

## 一、E00：结构成本分解

**APPROVED，零训练，仿真机时≤3分钟。**

采用统一head命令的2×2边界消融，避免将节点切换成本与head变化混淆。

| 编号 | Launch边界 | Finish边界 | Head |
|---|---|---|---|
| C00 | 无 | 无 | 0.72 |
| C10 | 有 | 无 | 0.72 |
| C01 | 无 | 有 | 0.72 |
| C11 | 有 | 有 | 0.72 |
| C12 | 有 | 有 | Finish为0.8 |

若历史C00、C12满足同权重、同Host、同命令及同评价协议条件，则仅新增C10、C01、C11三次simulate。

否则在3分钟内优先完成C00–C11边界消融，未完成部分标记为证据缺口。

必须报告实际切换tick、moving状态、kick触发及持续时间、逐种子成绩和跌倒事件。

### Kick Patch 裁决

**条件批准向官方kit提交缺陷修复提案，不批准直接采用「仅首个节点允许kick」的全局规则。**

正确的设计原则是：

| 状态转换 | Kick行为 |
|---|---|
| 静止→运动 | 允许 |
| 连续运动中的节点切换 | 不应仅因节点切换而触发 |
| 停止后重新启动 | 允许 |

若确认证据成立，提交最小复现、修复建议及回归测试。

官方接受并部署前，不使用私有修改运行时进行正式竞赛评价。

---

## 二、E02：PPO更新与探索机制配对实验

**APPROVED，15分钟。**

<box border radius="lg" padding={3} gap={3}>
  <box border radius="md" padding={3} align="center">
    **r25_batch32k 冻结Checkpoint**

    <caption>相同Actor、Critic、Adam状态、Normalizer、seed 921</caption>
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  <grid columns={3} gap={2}>
    <grid-item>
      <box border radius="md" padding={2} gap={2}>
        **P0**
        <caption>对照组</caption>
        <title size="lg">5 min</title>
        <text size="sm">Fixed 1e-4</text>
        <caption>原std</caption>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={2} gap={2}>
        **P1′**
        <caption>优化尺度</caption>
        <title size="lg">5 min</title>
        <text size="sm">Adaptive</text>
        <caption>DKL=0.01</caption>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={2} gap={2}>
        **P2**
        <caption>探索尺度</caption>
        <title size="lg">5 min</title>
        <text size="sm">Fixed 1e-4</text>
        <caption>std=0.12</caption>
      </box>
    </grid-item>
  </grid>
  <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  <box border radius="md" padding={3} align="center">
    **统一开发评价：8–39**

    <caption>相同checkpoint选择规则，报告Best / Last / Median</caption>
  </box>
</box>

### 冻结参数

| 参数 | P0 | P1′ | P2 |
|---|---|---|---|
| LR | 1e-4 | 1e-4起始 | 1e-4 |
| LR_FIXED | 1e-4 | None | 1e-4 |
| DESIRED_KL | 0.03 | 0.01 | 0.03 |
| LR_ANNEAL | None | None | None |
| DESIRED_KL_END | None | None | None |
| std | 恢复原值 | 恢复原值 | 平移至均值0.12 |
| Adam moments | 恢复 | 恢复 | 恢复 |
| Seed | 921 | 921 | 921 |

P1′必须验证实际运行时采用adaptive模式，而不是被resume恢复逻辑覆盖。

P2必须在首次rollout之前完成std干预，并保留各动作维度之间的相对比例。

### 共同工程门禁

| 指标 | 要求 |
|---|---:|
| Best-half | ≤2.34 s |
| 相对于P0改善 | ≥0.02 s |
| 完赛 | 32/32 |
| 实际Actor更新 | 持续有效 |

### 唯一需要修正的判据：分别评价机制

| 机制指标 | P1′ | P2 |
|---|---|---|
| KL下降 | 预期 | 不强制 |
| 有效裁剪比例下降 | 预期 | 不强制 |
| LR过低导致停更 | 不允许 | 不允许 |
| std干预实际生效 | — | 必须 |
| 有效行为探索变化 | 辅助 | 重点 |
| 跌倒及动作限幅比例 | 报告 | 报告 |

P2不能因为KL上升而自动判定失败。它与P1′测试的是不同机制。

本次只有一个训练种子，正结果属于探索性工程证据，不得标记为独立训练复现。

---

## 三、E01 / E05：Run@2 长跑道验证

**APPROVED，新增训练上限50分钟。**

E01采用真正的checkpoint续训，核验Actor、Critic和Adam sidecar恢复日志，不重置探索参数，不重新进行Critic warm-up。

累计训练30分钟后，执行已接受的二维决策矩阵。

<box border radius="lg" padding={3} gap={2}>
  <title>30分钟检查点：E05触发矩阵</title>
  <table>
    <table-row>
      <table-cell>成绩</table-cell>
      <table-cell>斜率≥0.10</table-cell>
      <table-cell>0.03≤斜率且低于0.10</table-cell>
      <table-cell>斜率低于0.03</table-cell>
    </table-row>
    {#each [{t:"≤2.45",a:["30min","30min","10min"]},{t:"(2.45, 2.60]",a:["30min","10min","停止"]},{t:"(2.60, 2.70]",a:["10min","停止","停止"]},{t:">2.70",a:["停止","停止","停止"]}] as r}
      <table-row>
        <table-cell>**{r.t}**</table-cell>
        {#each r.a as v}
          <table-cell><text color={v==="停止"?"danger":v==="30min"?"success":"warning"}>{v}</text></table-cell>
        {/each}
      </table-row>
    {/each}
  </table>
  <caption>斜率单位：s/1000 outer iterations，正值表示改善。</caption>
</box>

冻结以下执行细节：

- Theil–Sen拟合最近三分之一的实际checkpoint成绩，不使用Best-so-far。
- 窗口至少包含5个有效评价点。
- 追加10分钟的灰区分支，必须重新进入矩阵判断；累计E05不得超过30分钟。
- 连续两个10分钟窗口改善不足0.02秒，且没有新的有效运动能力证据，停止。
- 不因std尚未收缩至0.08而追加训练。

本轮不自动进入90分钟长训阶段。

---

## 四、E03 / E04：策略族筛选

**APPROVED，各10分钟。**

| 实验 | 初始策略 | 研究目的 |
|---|---|---|
| E03 | Hop@3 | 不同支撑及推进机制 |
| E04 | Low-charge@2 | 低躯干、稳定前向推进机制 |

两臂继承同一capA训练配方及评价协议。

Bound暂不进入实验；Scratch 3.3k checkpoint保持备用，不自动启用。

筛选后不直接追加训练，统一纳入阶段复盘。

---

## 五、最终执行顺序与预算

<box border radius="lg" padding={3} gap={3}>
  {#each [{id:"E00",t:"结构边界诊断",v:3,d:"零训练",c:"#829bb5"},{id:"E02",t:"PPO配对机制实验",v:15,d:"3 × 5 min",c:"#6493be"},{id:"E01",t:"Run@2续训",v:20,d:"10 → 30 min",c:"#42988b"},{id:"E03",t:"Hop@3筛选",v:10,d:"10 min",c:"#42988b"},{id:"E04",t:"Low-charge@2筛选",v:10,d:"10 min",c:"#42988b"},{id:"E05",t:"Run@2条件续训",v:30,d:"按二维矩阵触发",c:"#b49b75"}] as a,i}
    <box gap={1}>
      <row align="center">
        <box background="surface-secondary" radius="sm" width="48px" padding={1} align="center">**{a.id}**</box>
        <box flex={1} gap=0>
          **{a.t}**
          <caption>{a.d}</caption>
        </box>
        <text weight="medium">{a.v} min</text>
      </row>
      <box height="10px" background="surface-tertiary" radius="sm">
        <box background={a.c} width={`${a.v/30*100}%`} height="10px"/>
      </box>
    </box>
  {/each}
  <divider/>
  <grid columns={2} gap={3}>
    <grid-item>
      <caption>无条件计划训练</caption>
      <title size="xl">55 min</title>
    </grid-item>
    <grid-item>
      <caption>条件训练</caption>
      <title size="xl">30 min</title>
    </grid-item>
    <grid-item>
      <caption>零训练诊断</caption>
      <title size="xl">3 min</title>
    </grid-item>
    <grid-item>
      <caption>已列明机时上限</caption>
      <title size="2xl">88 min</title>
    </grid-item>
  </grid>
</box>

**顺序冻结：E00 → E02 → E01 → E03 → E04 → E05。**

同意这个顺序，不再调整。

需要特别区分85分钟训练预算与88分钟已列明机时预算。其余启动、评价、导出开销仍须登记实际消耗。

以L0报告的约900分钟剩余机时计算，本轮列明额度约占9.8%。未使用预算不得自动转移。

---

## 六、知识同步及收口要求

每个实验结束后执行事务级同步：

```text
冻结原始证据及SHA256
→ Run / EvaluationRun / MetricResult
→ Observation
→ Claim / Counterexample
→ Hypothesis状态
→ Decision
→ validate
```

全部实验统一记录四轴：

| 字段 | 含义 |
|---|---|
| wall_minutes | 实际机时 |
| environment_steps | 环境交互步数 |
| actor_outer_iterations | 实际参与Actor更新的外层迭代 |
| actor_optimizer_steps | 实际Actor优化器步数 |

优先使用真实优化器计数；若采用 `it×20` 扣除warm-up的方式，必须标明是推导值，并确认不存在跳过更新或计数偏差。

本轮结束后统一运行 `build`、`growth` 和完整门禁。

---

## 七、提交L0的正式审批单

<WritingBlock id="84139" variant="document"># CT-R5｜24小时第二轮 · 第一阶段执行审批

技术评审：APPROVED

## 实验清单

E00：结构边界消融，零训练，仿真≤3分钟。

E02：P0/P1′/P2三臂配对，各5分钟，共15分钟。

E01：Run@2恢复完整checkpoint续训20分钟，累计30分钟。

E03：Hop@3，10分钟。

E04：Low-charge@2，10分钟。

E05：Run@2条件续训≤30分钟，执行冻结的二维决策矩阵。

执行顺序：E00→E02→E01→E03→E04→E05。

## 预算

无条件计划训练55分钟。

条件训练30分钟。

训练总上限85分钟。

结构诊断上限3分钟。

已列明机时上限88分钟，额外实际开销单独记账。

## 约束

不增加实验臂。

不调整冻结参数。

不自动启用备用策略。

不自动进入90分钟续训。

不新增正式竞赛提交。

不使用私有运行时修改取得竞赛成绩。

所有正负结果按v0.2事务级同步。

## 阶段出口

提交完整实验结果、四轴学习曲线、机制分析、资产指纹、知识图谱更新及实际预算余额。

下一阶段必须基于本轮证据重新裁决。

## 签核

L-a技术设计：APPROVED。

L0执行授权：PENDING。
</WritingBlock>

本轮依据R1–R4已提交的报告及此前源码审查结果完成设计冻结，没有重新执行实验或独立核验最新checkpoint、optimizer sidecar及E00历史资产身份。这些属于执行前核验项。

**第5轮技术讨论正式收口。L0批准后即可执行，不需要再进行一轮参数讨论。**