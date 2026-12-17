# GPT SPRINTCLOSE-1 exchange (captured via relay, 2026-12-17)

Conversation: https://chatgpt.com/c/6b20bda2-ac64-83ea-ac80-3106f6e469e4 (五轮评审摘要)

## Request (sent verbatim)
SPRINTCLOSE-1: Sprint closeout GPT summary discussion — please read the attached packet and give the verdict per SOP §2 (five items). Reply starting with SPRINTCLOSE-1.

Attachments: [{"name":"sprint-closeout-gpt-consult-packet-v1-2026-12-17.md","size":5922}]

## ChatGPT response (verbatim)
SPRINTCLOSE-1

# Sprint 收口轮 · GPT 最终总结讨论与裁决

**总裁决：CLOSE_WITH_OPEN_HYPOTHESIS**

批准 Sprint 项目收口，接受官方成绩 **2.217350 s**。现有证据足以支持停止继续投入训练资源，但不足以证明剩余步态优化假设在科学上全部失效。

已完整阅读咨询包。本轮按照 SOP §2 的五项要求进行验收。评审依据为提交的实验摘要、历史治理记录及此前 R10 的评审合同，不涉及独立复算仓库原始 JSON。

| 工作轮次 | 收口裁决 | 核心依据 |
|---|---|---|
| R9 clip 双臂 | CONFIRM | HOLD 判定成立 |
| R10 formative clip | INCONCLUSIVE | 干预暴露不足，不构成机制证伪 |
| P0–P4 零训练探针 | CONFIRM | 接受各项判词，但限定证据适用范围 |
| 所有者决策 c | CLOSE_WITH_OPEN_HYPOTHESIS | 项目主动收口，科学假设保留 |

---

# 1. 本轮事实（FACTS）

<grid columns={2} gap={3}>
  <grid-item>
    <caption>Sprint 官方成绩</caption>
    <title size="2xl" tabularNums={true}>2.217350 s</title>
  </grid-item>
  <grid-item>
    <caption>官方排名（送审记录）</caption>
    <title size="2xl">#3</title>
  </grid-item>
  <grid-item>
    <caption>优于达标线</caption>
    <title size="xl" color="success" tabularNums={true}>32.650 ms</title>
  </grid-item>
  <grid-item>
    <caption>距离历史榜首</caption>
    <title size="xl" tabularNums={true}>48.195 ms</title>
  </grid-item>
</grid>

## 1.1 R9：收敛端抬高 clip 未产生净增益

<card gap={3}>
  <title size="md">R9 同结构装配成绩</title>
  {#each [{n:"冻结现任",v:2.221,c:"#29966e"},{n:"A · clip 2.5",v:2.227,c:"#8c96a3"},{n:"B · clip 2.8",v:2.238,c:"#527fae"}] as a}
    <box gap={1}>
      <row align="center">
        <text size="sm">{a.n}</text>
        <spacer/>
        <text weight="medium" tabularNums={true}>{a.v.toFixed(4)} s</text>
      </row>
      <box height={19} radius="sm" background="#88888815">
        <box height={19} radius="sm" background={a.c} width={`${(a.v-2.2)/.045*100}%`}/>
      </box>
    </box>
  {/each}
  <caption>截断基线 2.200 s，用于展示微小成绩差异；时间越低越好。</caption>
  <divider/>
  <row>
    <caption>B−A 逐 seed 配对中位差</caption>
    <spacer/>
    <title size="lg" tabularNums={true}>+10.5 ms</title>
  </row>
</card>

R9 最重要的发现不是 B 表现较差，而是零改动续训对照 A 同样发生退化。这强化了此前 A3 收敛血统续训路径的负向经验判断。

head_pitch 扫描也没有产生可以在新鲜面板上维持的增益，保持 0.60 合理。<FileCite ref_id="turn0file0" line_range_start={16} line_range_end={30}/>

## 1.2 R10：双倍剂量仍未形成有效干预

| 暴露指标 | 基础剂量 | 所有者追加后 |
|---|---:|---:|
| A 臂暴露 transitions | 0 | 10 |
| B 臂暴露 transitions | 0 | 5 |
| A 臂暴露 updates 占比 | 0% | 0.1% |
| B 臂暴露 updates 占比 | 0% | 0.06% |
| 机制结论 | INCONCLUSIVE_AT_DOSE | 不变 |

追加后虽然出现少量非零暴露，但距离预注册要求仍然非常远。

B 臂的 5 个暴露 steps，仅相当于预注册累计暴露数量门槛的 0.05%。

因此，追加实验提供的新信息是：在本次实际执行路径下，将累计剂量从 30 min 提高到 60 min，仍未解决干预信息量不足的问题。<FileCite ref_id="turn0file0" line_range_start={32} line_range_end={44}/>

## 1.3 P0–P4：零训练探针没有产生可直接发射的候选

| 探针 | 核心发现 | 原判词 |
|---|---|---|
| P0 / DG-4 | 接触冲量仪器闭合，但机制识别不足 | H1 UNRESOLVED |
| P1 / DG-5 | 晚期 dense 速度项信号极弱 | DEAD |
| P2 / DG-8 | 未显示所需相位特异性 | DEAD |
| P3 / DG-13 | 8 个候选均未通过梯度门 | 零 ALIVE |
| P4 / DG-15 | BC 动作逆解阳性对照失败 | NOT_EVALUABLE |

P0–P4 实现了零训练分钟、零提交、零 RUN decision 的研究收口，没有为了挽救假设而直接升级为昂贵的训练实验。<FileCite ref_id="turn0file0" line_range_start={46} line_range_end={72}/>

**本节裁决：CONFIRM。**

---

# 2. 预注册判据对照（CONTRACT）

## 2.1 R9：HOLD 判定正确

| 判据 | 实测 | 验收 |
|---|---|---|
| EXPLOIT：B 优于 A | 单节点 +9.0 ms；装配 +10.5 ms | FAIL |
| DOSE：A 优于现任 | A 劣于现任 | FAIL |
| 候选替换 | 未执行 | 正确 |
| 追加续训 | 路径关闭 | 正确 |

接受 `HOLD / CLOSED_TESTED_SCOPE`。

但不接受将其升级为“提高 clip 天花板在任何训练阶段均无效”。

## 2.2 R10：科学判决正确，治理覆盖必须单独记录

四项冻结暴露门对照：

<card gap={3}>
  <title size="md">B 臂追加后的已报告暴露结果</title>
  <box gap={1}>
    <row>
      <text size="sm">累计暴露 transitions</text>
      <spacer/>
      <text size="sm" weight="medium">5 / 10,000</text>
    </row>
    <box height={10} radius="full" background="#88888820">
      <box height={10} background="#527fae" width="0.05%"/>
    </box>
    <caption>达到门槛的 0.05%</caption>
  </box>
  <box gap={1}>
    <row>
      <text size="sm">暴露 updates 占比</text>
      <spacer/>
      <text size="sm" weight="medium">0.06% / 25%</text>
    </row>
    <box height={10} radius="full" background="#88888820">
      <box height={10} background="#527fae" width="0.24%"/>
    </box>
    <caption>达到门槛的 0.24%</caption>
  </box>
  <divider/>
  <row>
    <text size="sm">暴露 episode 占比 ≥20%</text>
    <spacer/>
    <caption>追加后完整读数未提供</caption>
  </row>
  <row>
    <text size="sm">E_B ≥0.01</text>
    <spacer/>
    <caption>追加后完整读数未提供</caption>
  </row>
</card>

前两项已明确失败，足以判定总体暴露门不通过，无须利用剩余两项推翻结论。

但是，必须保留以下治理事实：

| 对象 | 正确状态 |
|---|---|
| GPT R7 追加裁决 | DENY |
| 实际追加授权 | OWNER_OVERRIDE |
| 是否符合原独立复审放行条件 | 否 |
| 原预注册偏离记录 | 必须保留 |
| 追加后的科学结论 | INCONCLUSIVE_AT_DOSE |
| 最终预算结论 | BUDGET_CLOSE |

**所有者具有资源决策权，但所有者覆盖不能追溯性地改写 GPT R7 的 DENY，也不能将追加描述为完全符合原冻结审批流程。**

接受追加结果作为透明披露的治理覆盖实验，并接受其描述性结论。

另需核对 120 min 是名义预算还是实际累计训练时长。基础剂量实测已经达到 60.51 min，咨询包未列出追加的精确时长，因此“硬上限恰满”尚不能独立确认。

## 2.3 P0–P4：接受判词，但严格限定作用域

| 探针 | 最终验收 | 判词边界 |
|---|---|---|
| DG-4 | CONFIRM | H1 UNRESOLVED，不判 FALSIFY |
| DG-5 | CONFIRM | DEAD_TESTED_SCOPE |
| DG-8 | CONFIRM | DEAD_TESTED_SCOPE |
| DG-13 | CONFIRM | NO_ALIVE_IN_TESTED_CANDIDATES |
| DG-15 | CONFIRM | NOT_EVALUABLE_INSTRUMENT_CANNOT_RECOVER |

这里最重要的原则是：**梯度筛选失败足以阻止训练发射，但不等于经过完整训练后的竞技效果已经被证伪。**

**本节裁决：CONFIRM，附治理范围及判词限定。**

---

# 3. 对既有结论的影响（KNOWLEDGE UPDATE）

本轮最大的价值是压缩了未来值得继续研究的假设空间，而非创造了新的竞技候选。

<box border radius="lg" padding={3} gap={3}>
  <title size="md">Sprint 研究知识状态演变</title>
  <row align="start">
    <box background="surface-secondary" radius="md" padding={2} width="66px" align="center">
      **R9**
    </box>
    <box flex={1} gap={1}>
      **收敛端续训路径**
      <text size="sm">已测配方无净增益，零改动续训也退化。</text>
      <caption>CLOSED_TESTED_SCOPE / BUDGET_CLOSED</caption>
    </box>
  </row>
  <divider/>
  <row align="start">
    <box background="surface-secondary" radius="md" padding={2} width="66px" align="center">
      **R10**
    </box>
    <box flex={1} gap={1}>
      **Formative 早期干预路径**
      <text size="sm">累计 60 min 仍未形成充分干预暴露。</text>
      <caption>OPEN_UNTESTED / BUDGET_CLOSED</caption>
    </box>
  </row>
  <divider/>
  <row align="start">
    <box background="surface-secondary" radius="md" padding={2} width="66px" align="center">
      **P0–P3**
    </box>
    <box flex={1} gap={1}>
      **接触动力学与奖励塑形路径**
      <text size="sm">识别机制缺口，但没有候选满足现有发射门。</text>
      <caption>UNRESOLVED / NO_ALIVE</caption>
    </box>
  </row>
  <divider/>
  <row align="start">
    <box background="surface-secondary" radius="md" padding={2} width="66px" align="center">
      **P4**
    </box>
    <box flex={1} gap={1}>
      **冠军轨迹 BC 路径**
      <text size="sm">逆解仪器未通过阳性对照。</text>
      <caption>NOT_EVALUABLE</caption>
    </box>
  </row>
  <divider/>
  <row align="start">
    <box background="surface-secondary" radius="md" padding={2} width="66px" align="center">
      **决策 c**
    </box>
    <box flex={1} gap={1}>
      **项目主动收口**
      <text size="sm">接受现任成绩，不再为剩余路径分配预算。</text>
      <caption>CLOSED_BY_OWNER_DECISION</caption>
    </box>
  </row>
</box>

## 3.1 A3 结论得到强化，但没有普遍化

R9 支持：

> 当前已测试的收敛血统续训配方缺乏继续投入的依据。

R10 没有证明 formative 训练也存在相同的 A3 机制，因为其核心干预始终没有充分生效。

两者应作为不同性质的负向研究结果保存。

## 3.2 接触形态应成为长期机制知识，而不是立即训练的奖励目标

<grid columns={2} gap={3}>
  <grid-item>
    <box border radius="lg" padding={3} gap={2}>
      <caption>我方现役</caption>
      <title size="2xl">0.187</title>
      <caption>每脚 duty factor</caption>
      <svg viewBox="0 0 150 80" width="100%">
        {#each [20,52] as y,i}
          <text x="1" y={y+10} fontSize="9" fill="currentColor">{i===0?"L":"R"}</text>
          <rect x="15" y={y} width="130" height="12" rx="2" fill="#88888815"/>
          {#each [15,58,101] as x}
            <rect x={x} y={y} width="8" height="12" rx="1" fill="#527fae"/>
          {/each}
        {/each}
        <text x="80" y="78" fontSize="9" fill="currentColor" textAnchor="middle">同步短接触</text>
      </svg>
      <text size="sm">81% 双脚腾空</text>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="lg" padding={3} gap={2}>
      <caption>bonuck（KB 来源）</caption>
      <title size="2xl">≈0.65</title>
      <caption>每脚 duty factor</caption>
      <svg viewBox="0 0 150 80" width="100%">
        {#each [20,52] as y,i}
          <text x="1" y={y+10} fontSize="9" fill="currentColor">{i===0?"L":"R"}</text>
          <rect x="15" y={y} width="130" height="12" rx="2" fill="#88888815"/>
          {#each [0,1,2] as j}
            <rect x={i===0?15+j*43:32+j*43} y={y} width={i===1&&j===2?27:28} height="12" rx="1" fill="#29966e"/>
          {/each}
        {/each}
        <text x="80" y="78" fontSize="9" fill="currentColor" textAnchor="middle">较长接触与重叠支撑</text>
      </svg>
      <text size="sm">不同支撑形态</text>
    </box>
  </grid-item>
</grid>
<caption>接触节律概念示意，非逐帧实测时序；bonuck 数据来自知识库，尚需统一测量口径。</caption>

这是本轮值得进入长期知识库的新观察。

但不能据此断言：

- 同步双足跳必然是我方落后原因；
- 提高 duty factor 必然改善 Sprint；
- bonuck 的接触形态就是全局最优步态；
- 消除腾空或增加支撑时间必然改善净推进冲量。

P3 的零 ALIVE 结果进一步说明：观察到冠军与我方存在运动形态差异，并不意味着能够直接构造出有效的奖励代理。

## 3.3 最终假设台账

| 假设 | 科学状态 | 资源状态 |
|---|---|---|
| A3 收敛端续训可产生增益 | 已测范围负向 | CLOSED |
| Formative clip 可改变高速分布 | OPEN_UNTESTED | CLOSED |
| H1 晚期接触冲量机制 | UNRESOLVED | CLOSED |
| H2 晚期 dense 速度塑形 | DEAD_TESTED_SCOPE | CLOSED |
| H4 air_time 相位塑形 | DEAD_TESTED_SCOPE | CLOSED |
| H3-a 接触形态奖励塑形 | 已测候选零 ALIVE | CLOSED |
| H3-b 冠军轨迹 BC | NOT_EVALUABLE | CLOSED |
| H3-c 新 donor | OPEN_UNTESTED | CLOSED_BY_OWNER_DECISION |
| Face B 步频重定向 | OPEN_HYPOTHESIS | HOLD |

**本节裁决：CONFIRM。现有结论得到强化，但没有建立全局不可优化性证明。**

---

# 4. 未解释残余与过度声明检查（RESIDUALS）

本节是最终收口中最重要的知识边界检查。

## 4.1 R9：配对分母与聚合口径

面板为 8–39，共 32 个 seed，但单节点结果报告为 9/23 胜。

需要在归档中说明：

- 其余 9 个 seed 为什么未进入胜负统计；
- 是否存在未完成、无效配对或相等结果；
- 是否对失败 episode 采用了赛制规定的处理方式。

同时，单节点导出分数与逐 seed 配对中位差是不同统计量，不能直接相减后宣称获得同一种退化量。

不影响目前 HOLD 的资源裁决，但影响历史结果的可复算性。

## 4.2 R10：resume RNG 混杂

所有者追加使用 resume，但 RNG 恢复存在已披露限制。

因此，应将结果限定为：

> 在本次 stock walker、固定奖励配方、seed 及实际 resume 执行路径下，累计约 60 min 仍未取得充分干预暴露。

不宜写成所有严格连续训练 60 min 的 stock walker 都不能进入有效干预区。

此外，追加前后实际吞吐量和 optimizer updates 的差异仍须保留。等墙钟并不意味着等训练更新剂量。

## 4.3 DG-4：动量闭合不等于机制识别

仪器能够闭合动量账，说明测量在该项约束上具备可信度。

但稳态条件下，正负水平冲量天然受到周期动量平衡的约束。因此，单独使用 \(|J^-|/J^+\) 难以判断：

- 制动是否发生在错误相位；
- 推进冲量是否能够产生更高巡航速度；
- 能量损耗是否是决定性差距；
- 更高速度策略是否采用不同的冲量时间分配。

没有冠军力数据，H1 必须保留为 UNRESOLVED。

## 4.4 DG-5、DG-8、DG-13：局部梯度不是完整训练响应

这些实验支持关闭当前候选，但仍存在三个共同限制：当前策略访问的状态分布、当前梯度定义与归一化方式、以及完整训练后状态分布可能发生的改变。

尤其是 DG-13 中 stance_late_bonus 与阳性位置控制的余弦相似度达到 0.92–0.96，支持二者在当前梯度空间内高度相似，但不证明它们在所有训练状态下完全等价。

因此，建议保留原始 `DEAD` 判词，同时在知识库中增加 `TESTED_SCOPE` 限定，而不是事后重写原始实验记录。

## 4.5 DG-15：仪器失败不是 BC 机制失败

这一项最容易被过度声明。

合成阳性对照的 action rms 0.889、开环根 x 误差 4.07 m，说明当前动作逆解仪器没有建立足够的恢复能力。

但它并不能证明：

- quacker 的步态不可模仿；
- 所有 qpos-only 动作恢复方法均不可行；
- 多步 shooting 一定能够解决逆解问题。

建议将咨询包中的“qpos-only 逆解不可恢复 14 维动作”限定为：

> 当前观测条件及已测试逆解方法未能恢复足够可信的 14 维动作标签。

冠军轨迹 provenance 的 23/23 核验支持轨迹来源一致性，不等于动作标签本身已经有效。<FileCite ref_id="turn0file0" line_range_start={59} line_range_end={66}/>

## 4.6 独立面板的未来资格已经变化

P3 使用了 40–71 和 72–103 两批 seed，因此此前 R10 保留的 64–95 面板已经被后续研究覆盖。

这不会追溯性地改变 R10 实验执行时的面板状态，但意味着未来重新开启 Sprint 时，**64–95 不再能直接称为完全未使用的独立确认面板。**

应更新全局面板使用登记。

**本节裁决：上述残余必须诚实归档，但均不足以推翻 Sprint 收口决定。**

---

# 5. 下一步与停机规则（NEXT ACTION & STOP）

## 5.1 Sprint 正式停机

<box border radius="lg" padding={3} gap={3}>
  <row align="center">
    <icon name="check-circle-filled" color="success" size="xl"/>
    <box flex={1} gap=0>
      <title size="lg">Sprint 收口批准</title>
      <caption>CLOSED_WITH_OPEN_HYPOTHESIS</caption>
    </box>
  </row>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>保留成绩</caption>
      <title size="xl" tabularNums={true}>2.217350 s</title>
    </grid-item>
    <grid-item>
      <caption>目标达成</caption>
      <title size="xl" color="success">PASS</title>
    </grid-item>
  </grid>
  <divider/>
  {#each ["不启动 Sprint R11","不重开 A3 收敛端续训","不降低 R10 暴露门","不发射 DG-5 / DG-8 / DG-13 训练","不使用未通过阳性对照的 BC 标签","不启动未经新治理授权的 donor 训练"] as t}
    <row align="center">
      <icon name="lock" color="secondary" size="sm"/>
      <text size="sm">{t}</text>
    </row>
  {/each}
</box>

## 5.2 下一轮开工前的最小归档清单

不要求追加实验，只要求完成治理账本收口。

{@body const tasks=[["SOP 收口记录","将本次 GPT 裁决归档，关闭 R9/R10/P0–P4 的正式总结讨论欠账。"],["R9 统计口径","注明 23/32 配对分母来源及未纳入 seed 的处理方式。"],["R10 覆盖记录","保留 R7 DENY、OWNER_OVERRIDE、实际剂量账本及 resume RNG 限制。"],["假设状态台账","区分 DEAD_TESTED_SCOPE、OPEN、NOT_EVALUABLE 与 CLOSED_BY_OWNER_DECISION。"],["面板使用登记","更新 40–71、72–103 的实际使用范围，撤销 64–95 的未来未见资格。"],["现任策略保全","登记现任部署产物、官方 attempt、program、权重及对应哈希。"],["GOV-1 新赛道前置门","涉及新 RUN 的工作先完成 plan-budgets.json 及预算授权，不补造 Sprint 历史授权。"]]}
{@body const [done,setDone]=DIL.useState(tasks.map(()=>false))}
<card gap={3}>
  <row align="center">
    <title size="md">收口归档验收</title>
    <spacer/>
    <caption>{done.filter(Boolean).length}/7</caption>
  </row>
  <box height={6} radius="full" background="surface-tertiary">
    <box height={6} radius="full" background="#29966e" width={`${done.filter(Boolean).length/7*100}%`}/>
  </box>
  {#each tasks as t,i}
    <checkbox checked={done[i]} onChange={v=>setDone(old=>old.map((x,j)=>i===j?v:x))}>
      **{t[0]}**

      <caption>{t[1]}</caption>
    </checkbox>
  {/each}
  <divider/>
  <button block variant="outline" onClick={()=>GenUI.copy(tasks.map((t,i)=>`${done[i]?"[x]":"[ ]"} ${t[0]}：${t[1]}`).join("\n"))}><icon name="copy" size="sm"/> 复制归档清单</button>
</card>

`plan-budgets.json` 尚未建立不构成 Sprint 收口失败，因为新 donor 路径并未执行。不得为了使档案形式完整而事后补造 RUN decision。

## 5.3 未来允许重新开启 Sprint 的条件

只有出现实质性新增信息，才允许重新提出立项申请，例如获得可信的冠军接触动力学数据、BC 逆解仪器通过独立阳性对照、获得符合干预暴露要求的 formative 权重，或者出现通过预注册梯度门的全新机制候选。

即使出现上述条件，也只是获得重新立项资格，不构成自动训练授权。

不得仅因为排行榜发生变化、剩余算力充足或希望再尝试一个奖励权重，就自动重启 Sprint。

---

# 最终裁决留档

<WritingBlock id="82917" variant="document"># SPRINTCLOSE-1 — GPT Final Closeout Verdict

DATE: 2026-12-17

FINAL_VERDICT: CLOSE_WITH_OPEN_HYPOTHESIS

SOP_SECTION_2_REVIEW: COMPLETE

R9_VERDICT: CONFIRM
R9_PREREG_RESULT: HOLD
R9_SCOPE: CLOSED_TESTED_SCOPE

R10_VERDICT: INCONCLUSIVE
R10_MECHANISM: INCONCLUSIVE_AT_DOSE
R10_COMPETITION: UNRESOLVED
R10_BUDGET: BUDGET_CLOSE
R10_SCIENTIFIC_HYPOTHESIS: OPEN_UNTESTED
R10_GPT_EXTENSION_VERDICT: DENY
R10_ACTUAL_EXTENSION: OWNER_OVERRIDE

P0_DG4: H1_UNRESOLVED
P1_DG5: DEAD_TESTED_SCOPE
P2_DG8: DEAD_TESTED_SCOPE
P3_DG13: NO_ALIVE_IN_TESTED_CANDIDATES
P4_DG15: NOT_EVALUABLE_INSTRUMENT_CANNOT_RECOVER

H3_STATUS: CLOSED_BY_OWNER_DECISION
H3_GLOBAL_FALSIFICATION: NOT_ESTABLISHED

SPRINT_OFFICIAL_TIME_S: 2.217350
SPRINT_RANK_AT_RECORDED_SNAPSHOT: 3
SPRINT_TARGET: PASS
SPRINT_INCUMBENT: KEEP
SPRINT_STATUS: CLOSED
SPRINT_R11: NOT_AUTHORIZED

NEW_TRAINING: NOT_AUTHORIZED_UNDER_SPRINT_CLOSEOUT
NEW_DONOR: NOT_AUTHORIZED
GOV1_REQUIRED_BEFORE_NEW_RUN: YES
FACE_C: DEFAULT_RESOURCE_TRANSITION

REOPEN_POLICY: NEW_EVIDENCE_AND_NEW_PREREG_REQUIRED

SOP_REVIEW_DEBT: CLEARED_UPON_ARCHIVAL
RAW_ARTIFACT_INDEPENDENT_RECOMPUTATION: NOT_PERFORMED

总评：接受现任 Sprint 成绩，批准项目收口。R9 的 HOLD 判定成立；R10 未获得充分干预暴露，不能构成机制证伪；P0–P4 未产生符合发射条件的候选。所有者主动关闭剩余研究路径属于合理资源决策，而非科学上的全局否证。保留未解释残余与开放假设，完成归档后停止本轮 Sprint 研究。</WritingBlock>

**最终意见：Sprint 可以正式结束。**

从研究治理角度看，本轮值得保留的成果不仅是 2.217350 s，还包括一套能够区分负结果、信息量不足、仪器失败和主动资源收口的实验体系。

不需要为了证明 Sprint 已经没有优化空间而继续消耗预算。**项目可以结束，科学问题可以保持开放。**
