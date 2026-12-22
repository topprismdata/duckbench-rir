# GPT 裁决（整理落盘）· BROOD-R1-CLOSE-1 · Brood R1收口裁决（2026-12-22）

> 会话：chatgpt.com/c/6b2a3a86-dc20-83e8-9245-e7fe633690ea；模型 `gpt-6-2`；总裁决见文内机器可读 JSON。
> 逐字原文：`brood-r1-closeout-gpt-verdict-v1-2026-12-22.raw.txt`（sha256 `93c6519ed3b581fe…`，本 md 正文为其逐字拷贝，未改写）。
> 证据级 CROSS_MODEL_CHALLENGED（origin=EXTERNAL）；独立审计 PENDING；三态分列不互写。
> 我方回执：【BROOD-R1-CLOSE-1-R2】已投递同会话（处置接受全部整改项，详见 kb/K11brood*）。

# BROOD-R1-CLOSE-1｜独立收口裁决

**总裁决：CLOSED_WITH_OPEN_HYPOTHESES（执行线关闭，未决科学假设保留）。**

同意 brood R1 按既定停机规则正式关闭，不要求 RETAKE，不授权追加训练、参数搜索或官方提交。但对现有结论中的部分因果归因、证伪强度以及部署侧解释作出修订要求。

本次裁决基于咨询包提供的事实进行逻辑复核、数值复算与方法论挑战，未独立读取仓库原始 artifact、预注册全文、官方提交日志及 replay，不构成独立执行审计。

| 裁决维度 | 判定 |
|---|---|
| R1 执行线 | **CLOSED** |
| B′ 预注册实验预算 | EXHAUSTED |
| r19 操作性假设 | FALSIFIED_WITHIN_SCOPE |
| r20 晋级判据 | NOT_MET |
| A′ 提交治理 | APPROVE_WITH_CONDITIONS |
| 性能验收 | NOT_PASSED |
| 结构级假设 | OPEN / DEFERRED |
| 部署表现 | ADVERSE_EARLY_SIGNAL |
| 新训练授权 | NOT_AUTHORIZED |
| 新提交授权 | NOT_AUTHORIZED |
| 本次证据等级 | CROSS_MODEL_CHALLENGED |
| 独立审计 | PENDING |

---

## 一、本轮事实复核

### 1.1 本地性能及门禁

<card gap={3}>
  <title>G4 胜率与冻结晋级门</title>
  <caption>虚线为 60% 性能门；探索带不能替代独立校验带</caption>
  <svg viewBox="0 0 340 228" width="100%">
    {#each [0,20,40,60,80] as t}
      <line x1={93+t*2.55} y1="12" x2={93+t*2.55} y2="199" stroke="currentColor" strokeOpacity=".10"/>
      <text x={93+t*2.55} y="216" fontSize="10" textAnchor="middle" fill="currentColor" opacity=".6">{t}%</text>
    {/each}
    {#each [{n:"v13 基线",v:38,c:"#929aa6"},{n:"x15 探索带",v:64.06,c:"#3685c6"},{n:"x15 校验带",v:46.88,c:"#d9773b"},{n:"x15 合并",v:55.47,c:"#d9773b"},{n:"r19 最优上界",v:52,c:"#929aa6"},{n:"r20 b3",v:64,c:"#3685c6"},{n:"b4 无 raid",v:22,c:"#929aa6"}] as d,i}
      <text x="86" y={27+i*26} fontSize="10.5" textAnchor="end" fill="currentColor">{d.n}</text>
      <rect x="93" y={15+i*26} width={d.v*2.55} height="16" rx="3" fill={d.c}/>
      <text x={98+d.v*2.55} y={27+i*26} fontSize="10.5" fill="currentColor">{i===4?"≤":""}{d.v}%</text>
    {/each}
    <line x1="246" x2="246" y1="8" y2="199" stroke="#c64b47" strokeWidth="1.5" strokeDasharray="4 3"/>
  </svg>
  <grid columns={2}>
    <grid-item>
      <caption>探索－校验差距</caption>
      <title size="xl" color="warning" tabularNums={true}>17.19 pp</title>
    </grid-item>
    <grid-item>
      <caption>合并胜率距门值</caption>
      <title size="xl" color="danger" tabularNums={true}>−4.53 pp</title>
    </grid-item>
  </grid>
</card>

四门复算：

| 门 | 实测 | 冻结门值 | 偏离 | 判定 |
|---|---:|---:|---:|---|
| G1 | 未提供具体值 | — | — | <text color="success">PASS（据报）</text> |
| G2 | 39.62 s | ≤36.7 s | +2.92 s | <text color="danger">FAIL</text> |
| G3 | 54.66 s | ≤45.5 s | +9.16 s | <text color="danger">FAIL</text> |
| G4 | 55.47% | ≥60% | −4.53 pp | <text color="danger">FAIL</text> |

G2 超出目标约 7.96%，G3 超出约 20.13%。这说明问题并不只是胜率差几个百分点，完成四只 duckling 回家的时间指标也存在明显缺口。

但是，尚不能仅凭 G2/G3 的差距认定瓶颈必然出现在运输后半程。需要确认两个时间指标的统计母集、超时截尾方式及未完成样本处理是否一致。

### 1.2 必须纠正的事实错误

发现三处应在 K118 或对应收口记录中修正。

| 编号 | 原表述 | 裁决 |
|---|---|---|
| C1-01 | 门表如实全 FAIL | 应为 G1 PASS，G2/G3/G4 FAIL |
| C1-02 | 1444 ＜ 1407 | 数学错误。1444 比 1407 高 37 分 |
| C1-03 | v13 为 24-39（64 rounds） | 两项合计 63，须补齐剩余一轮的结果类别 |

其中 C1-02 不仅是文字笔误，还会影响 v3→v4 性能解释。正确结论是：

**v4 当前账面 rating 高于 v3 归档 rating，但尚无证据证明 v4 的稳定竞技能力优于 v3。**

两者不可混为一谈。

---

## 二、预注册判据对照与 Q1 线裁决

### Q1：CLOSED，拒绝无条件 RETAKE

关闭成立，理由不是所有技术路线已经被科学证伪，而是本轮授权的实验空间及预算已经按约消耗完毕，且没有候选满足晋级要求。

<box border radius="lg" padding={3} gap={1}>
  <row align="center">
    <box background="surface-tertiary" radius="md" padding={2} flex={1}>
      **B′ · r19**

      <caption>10 个 acquire 单变量臂</caption>
    </box>
    <text color="danger" weight="medium" size="sm">未达判据</text>
  </row>
  <row>
    <box width="50%" align="center">
      <icon name="arrow-down" color="secondary" size="lg"/>
    </box>
  </row>
  <row align="center">
    <box background="surface-tertiary" radius="md" padding={2} flex={1}>
      **B′ · r20**

      <caption>4 个组合臂，未严格超过基线</caption>
    </box>
    <text color="danger" weight="medium" size="sm">无晋级者</text>
  </row>
  <row>
    <box width="50%" align="center">
      <icon name="arrow-down" color="secondary" size="lg"/>
    </box>
  </row>
  <row align="center">
    <box background="surface-tertiary" radius="md" padding={2} flex={1}>
      **A′ · 预注册终点动作**

      <caption>Owner 风险授权，单次提交</caption>
    </box>
    <text color="success" weight="medium" size="sm">据报已执行</text>
  </row>
  <row>
    <box width="50%" align="center">
      <icon name="arrow-down" color="secondary" size="lg"/>
    </box>
  </row>
  <box border radius="md" padding={3} align="center" gap={1}>
    **R1 CLOSED**
    <caption>性能未通过 · 不追加实验 · 保留未决假设</caption>
  </box>
</box>

### 对 r20 判定的特别修订

b3 的 64% 不满足严格超过基线的条件，即使 G4 达到 60% 门值，仍无资格晋级。其 G3 为 52.2 s，同样未过门。

但建议将 r20 主判定从笼统的 `FALSIFIED` 改为：

```text
promotion_criterion = NOT_MET
tested_combination_success = FALSIFIED_WITHIN_SCOPE
combination_mechanism = INCONCLUSIVE
```

原因是「没有任何组合达到预设晋级标准」与「组合机制本身无效」是两个不同命题。

另需注意，64% 是舍入展示值。既然合同使用 `strictly>`，正式判定应依据原始胜轮计数或未舍入值。若双方均为 41/64，则 tie 成立；咨询包没有提供 b3 的完整三元组，当前只能接受为据报持平。

该项属于证据精度要求，不构成重开实验的理由。

---

## 三、Q2 治理合规复核

**裁决：APPROVE_WITH_CONDITIONS。认可「诚实账面提交」的治理设计及据报执行结果，不提升为独立审计通过。**

### 3.1 主要治理链

| 检查项 | 判定 |
|---|---|
| 性能验收与部署授权分离 | PASS |
| R5 两项阻断未被直接忽略 | PASS（据报） |
| Owner 明确承担配额未知风险 | PASS（据报） |
| Owner 明确承担不可回滚替换风险 | PASS（据报） |
| 单次 submit、禁止自行重试 | PASS（据报） |
| 候选提交前字节身份核对 | PASS（据报） |
| 旧 entry 归档 | PASS（据报） |
| 性能 NOT_PASSED 保留 | PASS |
| 禁止追溯性改判 | PASS |
| 原始证据独立核验 | PENDING |

这里最重要的治理原则是：**Owner 可以接受部署风险，但不能通过接受风险改变实验事实。**

本次描述符合这一原则。

### 3.2 仍被低估的治理缺口

**GOV-01｜Owner 授权与实际提交对象的绑定。**

独立审计仍应确认两项授权明确绑定本次候选 SHA、目标赛道、替换对象及单次调用限制，而不是泛化的“可以提交”。

如果原始授权没有满足这些约束，应将实际部署授权合规性降为 `UNVERIFIED`，不能仅凭部署成功补认。

**GOV-02｜单次调用与单次成功不是同一件事。**

`remaining_today: 24` 只能证明确实取得了该回执，不能单独证明仅发生一次 submit 调用。后续独立审计应核对调用日志及失败、超时记录。S5 约束的是调用次数，而不只是受理次数。

**GOV-03｜旧版本归档不等于可回滚。**

v3 归档证明历史证据得以保留，并不证明可以恢复原 entry 身份、评分历史、配额或排名状态。应分别记录：

```text
previous_entry_archived = true
previous_entry_restore_guaranteed = false
rollback_capability = NOT_ESTABLISHED
```

**GOV-04｜v13 字节身份丢失属于可复现性降级。**

现有降级披露方向正确，但建议正式区分：

```text
original_byte_identity = LOST
canonical_identity = AVAILABLE
observed_gate_equivalence = REPORTED
full_behavioral_equivalence = NOT_ESTABLISHED
```

r16 门复现及旋钮抽查不能证明全部状态下行为等价，也不应据此追认 v13 原始字节身份。

**GOV-05｜KB 注册债未消失。**

K108–K113 的确是六个节点。K117 的“五个”须勘误。20 errors / 63 warnings 即使全部先存，也只能支持无新增债务的声明，不能支持知识库健康通过。

上述事项中，GOV-01/02 是后续独立审计的关键核验项，其余主要为归档和声明精度问题。**均不构成追加性能实验的授权。**

---

## 四、Q3 方法论裁决：究竟证伪了什么？

这是本轮最需要控制结论强度的部分。

### 4.1 选臂偏差：风险信号成立，因果分解尚未完成

<card gap={3}>
  <title>探索带与校验带的统计不确定性</title>
  <caption>胜率及近似 95% Wilson 区间</caption>
  <svg viewBox="0 0 340 155" width="100%">
    {#each [20,30,40,50,60,70,80,90] as t}
      <line x1={78+(t-20)*3.5} x2={78+(t-20)*3.5} y1="12" y2="126" stroke="currentColor" strokeOpacity=".10"/>
      <text x={78+(t-20)*3.5} y="143" fontSize="10" textAnchor="middle" fill="currentColor" opacity=".65">{t}%</text>
    {/each}
    <line x1="218" y1="8" x2="218" y2="126" stroke="#c64b47" strokeDasharray="4 3"/>
    {#each [{n:"探索带",p:64.06,l:51.82,h:74.73,c:"#3685c6"},{n:"校验带",p:46.88,l:35.17,h:58.93,c:"#d9773b"},{n:"合并",p:55.47,l:46.82,h:63.79,c:"#888e99"}] as d,i}
      <text x="66" y={35+i*37} fontSize="11" textAnchor="end" fill="currentColor">{d.n}</text>
      <line x1={78+(d.l-20)*3.5} x2={78+(d.h-20)*3.5} y1={31+i*37} y2={31+i*37} stroke={d.c} strokeWidth="3.5" strokeLinecap="round"/>
      {#each [d.l,d.h] as v}
        <line x1={78+(v-20)*3.5} x2={78+(v-20)*3.5} y1={25+i*37} y2={37+i*37} stroke={d.c} strokeWidth="1.5"/>
      {/each}
      <circle cx={78+(d.p-20)*3.5} cy={31+i*37} r="5" fill={d.c} stroke="white" strokeWidth="1.2"/>
    {/each}
  </svg>
  | 样本 | 胜率 | 约 95% 区间 |
  |---|---:|---:|
  | 探索 41/64 | 64.06% | 51.8%–74.7% |
  | 校验 30/64 | 46.88% | 35.2%–58.9% |
  | 合并 71/128 | 55.47% | 46.8%–63.8% |
  <caption>仅作描述性参考。未校正双侧配对、seed 内相关性及多臂选择过程，不是正式推断区间。</caption>
</card>

这里需要区分三个事实：

- 探索带与校验带存在 17.19 个百分点的观测差距，成立。
- 反复在探索带选臂，存在 winner's curse 和适应性过拟合风险，成立。
- 全部 17.19 个百分点均由选臂偏差造成，不成立为已证事实。

还可能存在 seed 难度差异、有限样本波动、策略与特定场景交互等解释。

因此建议把「选臂偏差实证」修订为：

> 观察到与选臂乐观偏差一致的跨带性能回落，已足以否定将探索带成绩直接作为泛化性能依据的做法；偏差的独立贡献量尚未识别。

另外，合并 55.47% 是合同允许的账面统计量，但由于包含参与过选臂的样本，**不是无偏的独立泛化估计**。独立校验带的 46.88% 应当单列保留。

### 4.2 r19 acquire 假设：限定范围内证伪成立

我的判定分三层：

| 假设层级 | 裁决 |
|---|---|
| 已冻结的十个单变量臂中，至少一个在指定评测带严格改善 x15 基线 | FALSIFIED_WITHIN_SCOPE |
| acquire 类参数调整可以改善独立泛化性能 | INCONCLUSIVE |
| acquire 并非系统瓶颈 | NOT_ESTABLISHED |
| acquire 路线不存在任何有效结构性改法 | NOT_TESTED |

关键问题是：r19 面对的是一个已经在相同探索带多次筛选后产生的较高基线。如果所有新臂都在同一探索带与该基线竞争，测试可以忠实执行预注册淘汰，却未必能够公平估计各臂的总体效果。

特别是现有结果不能排除某个探索带只有 52% 的臂，在全新 seed 分布上优于探索带 64% 的 x15。

这并不意味着应该现在补跑校验带，而是意味着必须限制证伪结论的外推范围。

### 4.3 raid 规则：支持保留，拒绝过度因果声明

b4_noraid 的 22% 与 x15 的约 64% 相差约 42 个百分点，这是本轮很有价值的消融信号。

但「raid 规则净贡献 +42 pct」需要满足同基线、同 seed、同侧、同仪器、除 raid 外无其他变动等条件。

建议登记为：

```text
raid_ablation_observed_delta_pp = approximately +42
raid_value_in_tested_configuration = SUPPORTED
raid_generalized_causal_effect = NOT_ESTABLISHED
```

即使严格单变量消融成立，也只能证明这一配置下的条件效应，不能直接解释成所有策略或线上玩家池均有 +42 pp 收益。

### 4.4 「参数级旋钮已穷尽」需要降级

这是我对本轮原有结论最明确的修订要求。

| 原结论 | 修订后结论 |
|---|---|
| 参数级旋钮已穷尽 | 本轮已授权、已预注册的参数搜索预算耗尽 |
| 剩余提升属于结构级 | 下一轮优先研究结构级机制具有合理性 |
| 参数修改无法进一步提高性能 | 未得到证明 |
| 结构级修改必然有效 | 未得到证明 |

预算耗尽、边际收益降低、搜索空间穷尽，是三个不同的概念。本轮充分支持第一个，对第二个有一定支持，不支持第三个。

### 4.5 未消费结构假设：OPEN / DEFERRED

**执行线可以关闭，科学假设不应随执行线被销毁或错误证伪。**

| 假设 | 证据状态 | 执行状态 |
|---|---|---|
| HYP:B2 对手偷取威胁 | OPEN，M2 NOT_EVALUABLE | DEFERRED |
| 摔倒结构治理 | OPEN | DEFERRED |
| 底盘 A/B 深改 | OPEN | DEFERRED |
| acquire 结构性机制 | OPEN | DEFERRED |
| raid 跨分布稳定收益 | OPEN | DEFERRED |
| 参数交互存在额外收益 | INCONCLUSIVE | DEFERRED |

对于摔倒从 21 次降至 6 次，账面下降约 71.43%。若曝光轮数、观测时间和统计规则相同，可以认定摔倒计数明显下降；但不能据此确认摔倒治理对胜率有正向净贡献。

降速可能同时减少摔倒和损失追击能力，这是典型的中间指标与最终目标冲突。

---

## 五、Q4 部署侧解读与未解释残余

### 5.1 当前线上表现确实不理想

根据咨询包提供的七场记录重新汇总：

<card gap={3}>
  <row align="center">
    <box gap=0>
      <caption>当前 Rating</caption>
      <title size="2xl" tabularNums={true}>1444</title>
    </box>
    <spacer/>
    <box align="end" gap=0>
      <caption>相对第 3 场</caption>
      <title size="xl" color="danger" tabularNums={true}>−68</title>
    </box>
  </row>
  <svg viewBox="0 0 340 157" width="100%">
    {#each [1400,1440,1480,1520] as t}
      <line x1="39" x2="326" y1={120-(t-1400)*.8} y2={120-(t-1400)*.8} stroke="currentColor" strokeOpacity=".1"/>
      <text x="33" y={124-(t-1400)*.8} fontSize="10" textAnchor="end" fill="currentColor" opacity=".6">{t}</text>
    {/each}
    <line x1="39" x2="326" y1="114.4" y2="114.4" stroke="#929aa6" strokeDasharray="4 3"/>
    <text x="323" y="109" textAnchor="end" fontSize="10" fill="currentColor" opacity=".6">v3 归档 1407</text>
    <path d="M48 30.4 L115 48.8 L182 78.4 L316 84.8" stroke="#d45c4d" strokeWidth="2.5" fill="none" strokeLinejoin="round"/>
    {#each [[48,30.4,1512,3],[115,48.8,1489,4],[182,78.4,1452,5],[316,84.8,1444,7]] as p}
      <circle cx={p[0]} cy={p[1]} r="4" fill="#d45c4d"/>
      <text x={p[0]} y={p[1]-10} textAnchor="middle" fontSize="11" fontWeight="500" fill="currentColor">{p[2]}</text>
      <text x={p[0]} y="141" textAnchor="middle" fontSize="10" fill="currentColor" opacity=".65">第{p[3]}场</text>
    {/each}
  </svg>
  <caption>仅连接已报告的评分快照，第 6 场评分未知。</caption>
  <divider/>
  <row>
    <box flex={1} gap=0>
      <caption>全部比赛（7 场）</caption>
      <title size="xl" tabularNums={true}>1–5–1</title>
    </box>
    <box flex={1} gap=0>
      <caption>真人玩家（6 场）</caption>
      <title size="xl" tabularNums={true}>0–5–1</title>
    </box>
  </row>
  <box direction="row" gap="2px" height="12px" radius="sm" clip>
    <box background="#29966e" width="14.286%"/>
    <box background="#d45c4d" width="71.428%"/>
    <box background="#a1a1aa" flex={1}/>
  </box>
  <row justify="between">
    <caption>胜 14.29%</caption>
    <caption>负 71.43%</caption>
    <caption>平 14.29%</caption>
  </row>
</card>

按轮次进一步拆分，结果比单看 rating 更值得关注。

| 对手 | 场数 | 轮胜–轮负 | 轮胜率 |
|---|---:|---:|---:|
| Arena medium | 1 | 6–0 | 100% |
| @quacker-yyc | 2 | 2–10 | 16.67% |
| @emil-lio | 2 | 4–8 | 33.33% |
| @scrooge | 2 | 4–8 | 33.33% |
| 真人玩家合计 | 6 | 10–26 | **27.78%** |
| 全部合计 | 7 | 16–26 | **38.10%** |

以上轮次汇总按所列比分计算。

这里有两个重要发现：

第一，唯一的胜场来自 Arena medium。把它混入真人玩家表现，会显著抬高当前表观竞技水平。

第二，六场真人比赛实际上只有三个不同对手，而且每个对手都出现两次。不能把它当成六个独立对手样本，更不能把 36 个 round 当成 36 个独立玩家样本。

### 5.2 「玩家池 ≠ house-hard」是必要解释，但不充分

至少存在以下几类尚未分离的差异：

| 差异来源 | 影响 |
|---|---|
| 对手策略分布 | house-hard 未必代表真人策略 |
| seed 分布 | 公开探索带与 secret seeds 不同 |
| 选臂过程 | 本地合并成绩可能包含乐观偏差 |
| 统计单位 | 本地 round 胜率与线上 match 胜率不同 |
| 对手重复 | 当前玩家样本有效多样性较低 |
| 评分机制 | rating 更新受对手强度及初始化机制影响 |

因此，不应直接用本地 55.47% 减去线上 match 胜率 14.29%，声称发生了 41.18 pp 泛化损失。

即使统一为 round 口径，本地 55.47% 与真人 27.78% 之间约 27.69 pp 的差距，也只能登记为跨环境观测差异，不能解释为已识别的策略退化量。

### 5.3 「对方先食 crumb」不能登记为失败根因

五场负局都出现类似模板文本，值得保留，但存在明显的解释边界：

- CLI 给出的是特定 round 的摘要，并非六轮完整的事件计量。
- 未提供胜局、平局中同一事件的发生频率。
- 缺乏该事件与首次入队、首次到家、有效携带数量及最终胜负的联合记录。
- 摘要生成器可能倾向展示某类事件。

因此，该观察应登记为：

```text
crumb_first_loss_summary_recurrence = 5/5
diagnostic_specificity = UNKNOWN
causal_attribution = NOT_ESTABLISHED
```

不能据此补强 acquire 已被证伪的结论，也不能反过来认定 acquire 一定是线上失败根因。

### 5.4 是否登记放血斜率？应登记，但仅作描述性观察

从第 3 场到第 7 场：

\[
\frac{1444-1512}{7-3}=-17
\]

即已观察窗口内平均每场净下降 17 个 rating 点。

但分段数据并不支持固定斜率模型。

| 区间 | Rating 变化 | 每场平均 |
|---|---:|---:|
| 3→4 | −23 | −23 |
| 4→5 | −37 | −37 |
| 5→7 | −8 | −4 |
| 3→7 | −68 | −17 |

建议登记 `OBS-R1-LADDER-01`，而不是新增实验假设或自动触发器。

```yaml
observation_id: OBS-R1-LADDER-01
status: PASSIVE_OBSERVATION
entry: u8872m104rom

snapshot:
  rated_matches: 7
  rating: 1444
  human_matches: 6
  distinct_human_opponents: 3
  human_round_wins: 10
  human_round_total: 36

observed_window:
  from_match: 3
  to_match: 7
  rating_delta: -68
  descriptive_delta_per_match: -17

stable_rating_established: false
persistent_decline_established: false
linear_extrapolation_authorized: false
automatic_restart: false
automatic_submission: false
```

若未来自然产生更多评分记录，可在第 10、20、30 场形成只读观察快照。该建议是新增的观察口径，并非本轮预注册判据，也不意味着启动任何自动监控任务。

**不得将 −17/场线性外推，也不得将当前下行信号解释为最终评分已确定。**

---

## 六、下一步与停机规则

正式确认本轮停机规则，不要求通过额外实验来获得一个更漂亮的收口结果。

| 动作 | 状态 |
|---|---|
| r19 补跑新 seed | NOT_AUTHORIZED |
| r20 增加组合臂 | NOT_AUTHORIZED |
| 追加 acquire 旋钮搜索 | NOT_AUTHORIZED |
| 追加底盘训练 | NOT_AUTHORIZED |
| 摔倒结构治理实验 | NOT_AUTHORIZED |
| 再次官方提交 | NOT_AUTHORIZED |
| 自动回滚 v3 | NOT_AUTHORIZED |
| 既有 ladder 只读守观 | 维持原边界 |
| 事实勘误及证据归档 | 建议完成 |
| 独立审计 | PENDING |

未来若重启，建议同时满足以下条件：新的结构级假设、可区分的机制预测、独立于既往选臂过程的评测样本、新的预注册与预算，以及用户明确重启授权。

任何一个未决假设的存在，都不自动构成重启理由。

---

## 七、收口整改清单

本轮不提出新的性能实验阻断项，只提出记录及治理整改。

| ID | 优先级 | 要求 | 是否阻断执行线关闭 |
|---|---|---|---|
| CLOSE-01 | P1 | 更正 1444 与 1407 的大小关系 | 否 |
| CLOSE-02 | P1 | 更正四门为一 PASS、三 FAIL | 否 |
| CLOSE-03 | P1 | 限定 acquire 证伪及参数穷尽声明 | 否 |
| CLOSE-04 | P1 | Owner 授权、调用次数留待原证据核验 | 否，阻断独立审计通过 |
| CLOSE-05 | P2 | 补齐 v13 和 b3 原始轮次三元组 | 否 |
| CLOSE-06 | P2 | raid +42 pp 降为配置内消融差值 | 否 |
| CLOSE-07 | P2 | K117 五个节点更正为六个 | 否 |
| CLOSE-08 | P2 | 登记部署观察项及对手重复限制 | 否 |
| CLOSE-09 | P2 | 明示 v13 原始字节身份丢失 | 否 |

这里的 P1 是正式收口记录的声明准确性或审计证据要求，不是要求重开技术执行线。

---

## 八、机器可读最终裁决

```json
{
  "consultation_id": "BROOD-R1-CLOSE-1",
  "date": "2026-12-22",
  "track": "DuckBench/mamas-brood",
  "round": "R1",
  "origin": "EXTERNAL",
  "evidence_level": "CROSS_MODEL_CHALLENGED",
  "review_basis": "USER_SUPPLIED_CONSULTATION_PACKET",
  "independent_artifact_verification": false,
  "independent_audit": "PENDING",
  "archive_freeze": "REPORTED_FROZEN",
  "overall_verdict": "CLOSED_WITH_OPEN_HYPOTHESES",
  "execution_line": "CLOSED",
  "retake_required": false,
  "performance_acceptance": "NOT_PASSED",
  "retroactive_reclassification": "FORBIDDEN",
  "preregistered_budget": "EXHAUSTED",
  "gates": {
    "G1": "REPORTED_PASS",
    "G2": "FAIL",
    "G3": "FAIL",
    "G4": "FAIL"
  },
  "hypotheses": {
    "r19_acquire_registered_arms": "FALSIFIED_WITHIN_SCOPE",
    "acquire_generalized_effect": "INCONCLUSIVE",
    "r20_promotion_criterion": "NOT_MET",
    "r20_combination_mechanism": "INCONCLUSIVE",
    "raid_configuration_value": "SUPPORTED",
    "raid_generalized_causal_effect": "NOT_ESTABLISHED",
    "selection_optimism_risk": "SUPPORTED",
    "selection_bias_magnitude": "NOT_IDENTIFIED",
    "parameter_space_exhaustion": "NOT_ESTABLISHED",
    "parameter_search_budget": "EXHAUSTED",
    "HYP_B2": "OPEN_DEFERRED",
    "structural_fall_mitigation": "OPEN_DEFERRED",
    "structural_chassis_AB": "OPEN_DEFERRED"
  },
  "deployment": {
    "entry": "u8872m104rom",
    "previous_entry": "x6wq7yg2msam",
    "governance": "APPROVE_WITH_CONDITIONS",
    "honest_account_submission": "SUPPORTED_AS_REPORTED",
    "submit_calls_reported": 1,
    "submit_calls_independently_verified": false,
    "retry_authorized": false,
    "rollback_guaranteed": false,
    "rating_snapshot": 1444,
    "previous_archived_rating": 1407,
    "rating_difference": 37,
    "matches_wld": [1, 5, 1],
    "human_matches_wld": [0, 5, 1],
    "distinct_human_opponents": 3,
    "human_round_wins": 10,
    "human_round_total": 36,
    "human_round_win_rate": 0.277778,
    "performance_signal": "ADVERSE_EARLY_SIGNAL",
    "persistent_decline": "NOT_ESTABLISHED",
    "stable_rating": "UNKNOWN",
    "crumb_first_causality": "NOT_ESTABLISHED",
    "observation_item": "OBS-R1-LADDER-01"
  },
  "governance_debt": {
    "unregistered_nodes": 6,
    "validation_errors_reported": 20,
    "validation_warnings_reported": 63,
    "new_validation_debt_reported": 0,
    "v13_original_byte_identity": "LOST",
    "v13_full_behavioral_equivalence": "NOT_ESTABLISHED"
  },
  "authorizations": {
    "new_training": false,
    "additional_experiment": false,
    "new_submission": false,
    "automatic_rollback": false,
    "automatic_restart": false
  },
  "restart_requires": [
    "NEW_STRUCTURAL_HYPOTHESIS",
    "NEW_PREREGISTRATION",
    "NEW_BUDGET",
    "INDEPENDENT_EVALUATION_DESIGN",
    "EXPLICIT_OWNER_AUTHORIZATION"
  ],
  "record_corrections_required": true,
  "execution_reopening_required": false,
  "independent_audit_credit_granted": false
}
```

**最终收口意见：同意关闭 brood R1。** 本轮取得的主要成果不是证明现有策略已经足够优秀，也不是证明所有参数路线均无价值，而是在性能不达标的情况下，仍然遵守实验预算、部署授权与证据分层约束，及时终止了继续消耗资源的路径。

执行失败可以如实关闭，未决假设可以继续保留，性能验收可以维持不通过。这三个结论完全兼容，无须通过追加实验或追溯性改判来消除这种表面上的不一致。