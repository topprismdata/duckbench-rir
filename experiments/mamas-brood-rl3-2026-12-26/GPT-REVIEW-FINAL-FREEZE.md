会话: 6b2fcf8d-5270-83e8-8be9-99e67d92357e
取回时间: 2026-12-26T15:03:30.512Z
v3.2 第五投冻结终裁
---

# RLR3-PLAN-v3.2｜第五投冻结终裁

**最终裁决：PLAN_FREEZE APPROVED。批准正式冻结为 PREREG。**

本轮两项开放 P1 均已满足第四投规定的最低关闭条件。此前通过的 11 项 P1 及整体实验架构维持原裁决，不重新开放，不新增整改要求。

本次批准严格限定于实验设计合同，**不等同于 EXECUTION_ADMISSION，不授予训练、官方 CLI 校准、批量外部上报或正式提交权限。**

<card gap={3}>
  <row align="center">
    <box gap={1}>
      <caption>RLR3-PLAN-v3.2 · Review 5</caption>
      <title size="2xl" color="success">APPROVED</title>
      <text size="sm">PLAN_FREEZE / PREREG</text>
    </box>
    <spacer/>
    <icon name="check-circle-filled" size="3xl" color="success"/>
  </row>
  <divider/>
  <grid columns={3}>
    <grid-item>
      <caption>原始 P1 闭合</caption>
      <title size="2xl" color="success">12/12</title>
    </grid-item>
    <grid-item>
      <caption>新增 P1 闭合</caption>
      <title size="2xl" color="success">1/1</title>
    </grid-item>
    <grid-item>
      <caption>剩余阻断</caption>
      <title size="2xl">0</title>
    </grid-item>
  </grid>
  <box direction="row" gap={1}>
    {#each Array.from({length:13},(_,i)=>i) as i}
      <box flex={1} background="#26966b" height={10} radius="xs"/>
    {/each}
  </box>
  <row align="center">
    <caption>设计合同完成度</caption>
    <spacer/>
    **100%**
  </row>
  <divider/>
  {#each [{n:"实验架构",v:"APPROVED"},{n:"预注册设计冻结",v:"APPROVED"},{n:"执行准入",v:"PENDING"},{n:"训练授权",v:"NOT AUTHORIZED"},{n:"官方提交",v:"NOT AUTHORIZED"}] as p,i}
    <row align="center">
      <text size="sm">{p.n}</text>
      <spacer/>
      <text size="sm" weight="medium" color={i<2?"success":"secondary"}>{p.v}</text>
    </row>
  {/each}
</card>

本次为基于提交文本的定点设计终审，未独立运行仓库代码、核验 kit 源码、生成 manifest 或执行 Git 冻结提交。批准的是本版设计内容及其继承合同，不声明相关执行证据已经产生。

---

## 一、P1-V3.1-01｜闭包回执真实性

**裁决：APPROVED / CLOSED。**

v3.2 正确采用方式 B，将设计冻结与执行准入分离，解决了上一轮尚未验证的事实被提前登记为 PASS 的问题。

| 验收对象 | v3.2 状态 | 裁决 |
|---|---|---|
| 正式三池区间算术 | VERIFIED | PASS |
| 已登记历史种子交集 | VERIFIED | PASS |
| DIAGNOSTIC | UNASSIGNED | PASS |
| CALIBRATION | UNASSIGNED | PASS |
| historical manifest SHA | null | PASS |
| seed manifest SHA | null | PASS |
| 全范围场景展开核验 | false | PASS |
| 未分配集合交集 | null | PASS |
| 完整闭包 | PENDING | PASS |
| PLAN_FREEZE 请求 | true | PASS |

这里的 PASS 表示**状态登记正确**，而非相应的执行验证已经完成。

### 正式种子池冻结确认

| 种子池 | 冻结范围 | Seed 数量 |
|---|---|---:|
| HISTORICAL | 0–71、200–215 | 88 |
| SCREEN | 100–115 | 16 |
| CONFIRM | 116–179 | 64 |
| HOLDOUT | 216–343 | 128 |
| 正式三池合计 | — | **208** |

正式三池之间及其与已登记历史集合之间的区间交集均为零，原有 200–215 历史暴露问题维持关闭。

本轮对 seed 运行语义的表述也已正确修正：

\[
4\ \text{seeds}\times2\ \text{side-swapped rounds}
=8\ \text{total rounds}
\]

冒烟证据被限定为当前运行配置的证据，没有越权推广为全范围场景独立性证明。

这符合预注册合同对证据状态的要求。

### 冻结后的状态转换

<card gap={2}>
  <svg viewBox="0 0 340 305" width="100%">
    <rect x="35" y="5" width="270" height="48" rx="8" fill="#26966b" fillOpacity=".1" stroke="#26966b" strokeWidth="1.5"/>
    <text x="170" y="24" textAnchor="middle" fill="#26966b" fontSize="12.5" fontWeight="600">PLAN_FREEZE · APPROVED</text>
    <text x="170" y="41" textAnchor="middle" fill="currentColor" fontSize="10.5">设计、分池区间、统计合同冻结</text>
    <path d="M170 53V72 M166 67L170 72L174 67" fill="none" stroke="#999" strokeWidth="1.3"/>
    <rect x="35" y="74" width="270" height="66" rx="8" fill="#8995a6" fillOpacity=".08" stroke="#8995a6"/>
    <text x="170" y="93" fontSize="11.5" textAnchor="middle" fill="currentColor" fontWeight="500">执行证据补齐</text>
    <text x="170" y="110" fontSize="10.5" textAnchor="middle" fill="currentColor">实际清单 / SHA / 场景展开语义</text>
    <text x="170" y="126" fontSize="10.5" textAnchor="middle" fill="currentColor">诊断与校准池登记 / 全量交集断言</text>
    <path d="M170 140V155" stroke="#999" fill="none"/>
    <path d="M170 155L269 190L170 225L71 190Z" fill="#d99a38" fillOpacity=".08" stroke="#d99a38"/>
    <text x="170" y="187" fontSize="11" textAnchor="middle" fill="currentColor">完整闭包验证</text>
    <text x="170" y="201" fontSize="11" textAnchor="middle" fill="currentColor">全部通过？</text>
    <path d="M71 190H48V251 M44 246L48 251L52 246 M269 190H292V251 M288 246L292 251L296 246" fill="none" stroke="#999" strokeWidth="1.2"/>
    <text x="34" y="224" fontSize="10.5" textAnchor="middle" fill="#d97706">否</text>
    <text x="305" y="224" fontSize="10.5" textAnchor="middle" fill="#26966b">是</text>
    <rect x="4" y="253" width="136" height="45" rx="7" fill="#d99a38" fillOpacity=".08" stroke="#d99a38"/>
    <text x="72" y="271" fontSize="11.5" textAnchor="middle" fill="currentColor" fontWeight="600">HOLD</text>
    <text x="72" y="286" fontSize="10" textAnchor="middle" fill="currentColor">禁止正式筛选</text>
    <rect x="150" y="253" width="186" height="45" rx="7" fill="#8995a6" fillOpacity=".08" stroke="#8995a6"/>
    <text x="243" y="271" fontSize="10.5" textAnchor="middle" fill="currentColor" fontWeight="600">EXECUTION_ADMISSION</text>
    <text x="243" y="286" fontSize="10" textAnchor="middle" fill="currentColor">可申请执行准入</text>
  </svg>
  <caption>当前仅处于顶部设计冻结批准状态。执行准入还须符合既有 P0-CAL、D 层及 owner 权限合同。</caption>
</card>

确认：未分配集合不得提前视为已验证空集合；完整闭包必须在正式筛选前通过；清单发生变化后原闭包证据失效，重新验证。

**P1-V3.1-01 正式关闭。其父项 P1-V3-01、P1-V2-03、原始 P1-06 同步关闭。**

---

## 二、P1-V3.1-02｜统一度量合同

**裁决：APPROVED / CLOSED。**

v3.2 完整采纳了上一轮规定的 `P0-CAL-METRIC-CONTRACT v1.1`，八项验收全部通过。

| 合同条款 | 核验结果 |
|---|---|
| 01 官方计分、终局映射及分母前置核验 | PASS |
| 02 同配置、同对手、同 seed、同边序 | PASS |
| 03 全部有效终局进入胜率分母 | PASS |
| 04 各指标独立容差及积分范围约束 | PASS |
| 05 逐场一致性与未解释差异拒绝 | PASS |
| 06 harness_gap / metric_gap 分离 | PASS |
| 07 缺失、未知、不完整配对拒绝 | PASS |
| 08 数学等价指标不得重复计证 | PASS |

### 2.1 冻结后的度量门

| 指标 | 容差或要求 |
|---|---|
| Winrate | 绝对差≤0.05 |
| Finished fraction | 绝对差≤0.05 |
| Pts/round | 官方积分范围为 [0,1] 时，绝对差≤0.05 pts/round |
| 非 [0,1] 积分范围 | 查看结果前另行冻结容差 |
| 逐场终局一致率 | ≥95% |
| 身份一致性 | 100% |
| 无法解释的运行时差异 | 不放行 |
| 未核实官方计分语义 | METRIC_CONTRACT_PENDING |

原有 L0/L1/L2 合同继续有效，新增三列度量合同不取代逐场机制一致性检查。

### 2.2 统计解释边界

正式接受以下两个不同的差异定义：

\[
Gap_{\mathrm{harness},m}
=M_{\mathrm{TS},m}-M_{\mathrm{CLI},m}
\]

这是同一指标在不同运行环境之间的差异。

\[
Gap_{\mathrm{metric},h}
=M_{h,m_1}-M_{h,m_2}
\]

这是同一运行环境内不同指标的数值差异，仅在指标尺度允许时解释其数值，不单独作为运行时偏差证据。

TS 的 `25W 4D 67L` 与报告值 `0.260 pts/round` 之间的数学兼容性，仍然不构成官方积分与胜率已经等价的证明。

### 2.3 历史结论正式登记

| 历史结论 | 冻结处置 |
|---|---|
| R2 配方未达到竞技门槛 | PRESERVED |
| 不构成整个奖励层的因果否证 | PRESERVED |
| Warm 与终档须分别诊断 | PRESERVED |
| TS 0.260 与 CLI 0.234 大体一致 | RETRACTED |
| TS 与 CLI 已证明存在运行时偏差 | NOT ESTABLISHED |
| TS 与 CLI 已证明不存在运行时偏差 | NOT ESTABLISHED |
| Winrate 与 pts/round 数学等价 | UNVERIFIED |
| 统一度量合同 | APPROVED |

**P1-V3.1-02 正式关闭。**

---

## 三、五轮评审累计关闭情况

<card gap={3}>
  <title size="md">RLR3 设计门收口历程</title>
  <caption>每轮终裁后的开放 P1 数量，含第四投新增度量合同问题</caption>
  <svg viewBox="0 0 340 176" width="100%">
    {#each [0,3,6,9,12] as n}
      <line x1="26" x2="325" y1={139-n*9.1} y2={139-n*9.1} stroke="currentColor" strokeOpacity=".09" strokeDasharray="3 3"/>
      <text x="17" y={143-n*9.1} textAnchor="end" fontSize="10" fill="currentColor" opacity=".6">{n}</text>
    {/each}
    <path d="M39 29.8L107 93.5L175 129.9L243 120.8L311 139L311 139L39 139Z" fill="#7398c5" fillOpacity=".1"/>
    <path d="M39 29.8L107 93.5L175 129.9L243 120.8L311 139" stroke="#648bbb" strokeWidth="2.3" fill="none" strokeLinejoin="round"/>
    {#each [{x:39,n:12,t:"v1"},{x:107,n:5,t:"v2"},{x:175,n:1,t:"v3"},{x:243,n:2,t:"v3.1"},{x:311,n:0,t:"v3.2"}] as p,i}
      <circle cx={p.x} cy={139-p.n*9.1} r={i===4?5:4} fill={i===4?"#26966b":"#648bbb"}/>
      <text x={p.x} y={127-p.n*9.1} textAnchor="middle" fontSize="12" fontWeight="600" fill={i===4?"#26966b":"currentColor"}>{p.n}</text>
      <text x={p.x} y="159" textAnchor="middle" fontSize="10.5" fill="currentColor">{p.t}</text>
    {/each}
  </svg>
  {#each [{n:"第一投 v1",d:"架构、因果归因、实验合同",v:"12 项开放"},{n:"第二投 v2",d:"五项定点整改",v:"5 项开放"},{n:"第三投 v3",d:"历史种子交集",v:"1 项开放"},{n:"第四投 v3.1",d:"剩余回执问题＋新增度量合同",v:"2 项开放"},{n:"第五投 v3.2",d:"设计与执行分离、统一度量合同",v:"全部关闭"}] as p,i}
    <row align="center">
      <box flex={1} gap={0}>
        <text size="sm" weight="medium">{p.n}</text>
        <caption>{p.d}</caption>
      </box>
      <text size="sm" color={i===4?"success":"secondary"} weight="medium">{p.v}</text>
    </row>
  {/each}
</card>

累计去重计数如下：

| 类别 | 总数 | 已关闭 | 未关闭 |
|---|---:|---:|---:|
| 原始 P1 | 12 | 12 | 0 |
| 第四投新增 P1 | 1 | 1 | 0 |
| P2 勘误 | 4 | 4 | 0 |
| P0 | 0 | 0 | 0 |

各轮父子整改编号不重复计入独立问题总数。此前已通过的条款按照本轮增量声明及可见文本进行语义不变性确认，未发现与本次替换内容相冲突的规定。

---

## 四、正式冻结范围

批准以下内容作为 `RLR3-PLAN-v3.2` 的预注册设计基线。

| 模块 | 冻结内容 |
|---|---|
| R2 证据边界 | 指定配方失败，不扩大因果否证 |
| Phase 0 | D0–D4、D2-W/F、全链遥测 |
| P0-CAL | 三级一致性与统一度量合同 v1.1 |
| D 层 | 固定指令响应、控制合同、分负载诊断 |
| A3 | 13 个正式配置、单因子纪律 |
| A1 | K1 基础上的送达确认与重新搜索 |
| B | B0–B3 信息价值及冻结依赖合同 |
| C | C0–C3 分离干预，训练未授权 |
| E | 诊断驱动的战术研究分支 |
| 种子合同 | 16/64/128 正式三池与独立性纪律 |
| 候选生命周期 | 变更重新准入、唯一终验候选 |
| 统计合同 | Seed-cluster 配对 bootstrap |
| 归因合同 | P0/P1 × W/R 四臂矩阵 |
| 竞技与 RL 门 | G-COMP、G-RL 独立裁决 |
| 外部治理 | 校准、批量上报、提交权限分离 |

### 核心竞技及归因门维持不变

<card gap={3}>
  <title size="md">G-COMP · 竞技晋级门</title>
  <grid columns={2} gap={3}>
    <grid-item>
      <caption>Easy 全样本胜率</caption>
      <title size="2xl">≥70%</title>
    </grid-item>
    <grid-item>
      <caption>Hard 全样本胜率</caption>
      <title size="2xl">≥55%</title>
    </grid-item>
    <grid-item>
      <caption>相对固定基线提升</caption>
      <title size="2xl">≥15pp</title>
    </grid-item>
    <grid-item>
      <caption>程序提升 95% CI 下界</caption>
      <title size="2xl">&gt;0</title>
    </grid-item>
  </grid>
  <divider/>
  <title size="md">G-RL · RL 独立增量门</title>
  <grid columns={2} gap={3}>
    <grid-item>
      <caption>P1-R − P1-W</caption>
      <title size="2xl">&gt;0</title>
    </grid-item>
    <grid-item>
      <caption>配对增量 95% CI 下界</caption>
      <title size="2xl">&gt;0</title>
    </grid-item>
  </grid>
  <divider/>
  <caption>10,000 次 seed 簇配对重采样 · RNG 20261227 · Percentile 95% CI · 全样本判定</caption>
</card>

双门通过与否必须分别报告。即使取得良好竞技表现，也不能跳过 RL 独立增量验证。

---

## 五、冻结批准后的权限状态

以下是本次裁决最重要的执行边界。

| 状态字段 | 最终状态 |
|---|---|
| PLAN_FREEZE | <text color="success">APPROVED</text> |
| PREREG 冻结实施 | <text color="success">AUTHORIZED</text> |
| EXECUTION_ADMISSION | PENDING |
| complete_closure | PENDING |
| METRIC_CONTRACT | 设计通过，语义核验待执行 |
| offline_diagnostics_authorized | OWNER DECISION |
| offline_screen_certified | false |
| training_authorized | false |
| cli_calibration_authorized | false |
| bulk_external_reporting_authorized | false |
| official_submit_authorized | false |
| budget | null |

`budget=null` 继续只表示未设置算力预算上限，不推导出任何外部调用授权。

冻结后允许执行方完成文档归档、冻结身份生成、版本登记及后续准入材料准备。实际实验仍须遵循已有 owner 授权及阶段门。

---

## 六、正式机器可读裁决

```json
{
  "review_id": "RLR3-PLAN-v3.2",
  "review_date": "2026-12-27",
  "review_sequence": 5,
  "review_type": "FINAL_TARGETED_DESIGN_REVIEW",
  "review_protocol": "TWO_RESIDUAL_P1_ONLY",
  "candidate": "RLR3-PLAN-v3.2",
  "verdict": "APPROVED",
  "architecture": "APPROVED",
  "plan_freeze": "APPROVED",
  "prereg_freeze_authorized": true,
  "design_review_closed": true,
  "execution_admission": "PENDING",
  "review_evidence": {
    "submitted_text_reviewed": true,
    "inheritance_semantics_reviewed": true,
    "repository_independently_verified": false,
    "kit_independently_verified": false,
    "independent_execution": false,
    "freeze_commit_verified": false
  },
  "targeted_verdicts": {
    "P1-V3.1-01": {
      "verdict": "APPROVED",
      "status": "CLOSED",
      "resolution": "PLAN_EXECUTION_STATE_SEPARATION",
      "parent_chain_closed": [
        "P1-V3-01",
        "P1-V2-03",
        "P1-06"
      ]
    },
    "P1-V3.1-02": {
      "verdict": "APPROVED",
      "status": "CLOSED",
      "resolution": "P0_CAL_METRIC_CONTRACT_V1_1"
    }
  },
  "issue_accounting": {
    "original_p1_total": 12,
    "original_p1_closed": 12,
    "additional_unique_p1_total": 1,
    "additional_unique_p1_closed": 1,
    "total_unique_p1_closed": 13,
    "previously_closed_items_reopened": 0,
    "open_p0": 0,
    "open_p1": 0,
    "open_p2": 0,
    "p2_errata_closed": 4
  },
  "frozen_seed_contract": {
    "historical": [[0, 71], [200, 215]],
    "screen": [100, 115],
    "confirm": [116, 179],
    "holdout": [216, 343],
    "screen_n": 16,
    "confirm_n": 64,
    "holdout_n": 128,
    "formal_total": 208,
    "formal_interval_check_passed": true,
    "historical_interval_check_passed": true,
    "seed_semantics_evidence": "REPORTED_SMOKE_TEST",
    "scenario_expansion_full_scope_verified": false,
    "diagnostic_seeds_status": "UNASSIGNED",
    "calibration_seeds_status": "UNASSIGNED",
    "historical_manifest_sha256": null,
    "seed_manifest_sha256": null,
    "complete_closure": "PENDING",
    "full_closure_required_before_formal_screen": true
  },
  "metric_contract": {
    "version": "P0-CAL-METRIC-CONTRACT-v1.1",
    "design_verdict": "APPROVED",
    "execution_status": "METRIC_CONTRACT_PENDING",
    "official_terminal_mapping_verified": false,
    "historical_comparability_claim": "RETRACTED",
    "winrate_absolute_tolerance": 0.05,
    "finished_fraction_absolute_tolerance": 0.05,
    "points_tolerance_if_unit_interval": 0.05,
    "paired_outcome_agreement_min": 0.95,
    "metric_equivalence": "UNVERIFIED",
    "harness_gap": "SAME_METRIC_CROSS_HARNESS",
    "metric_gap": "DIFFERENT_METRICS_SAME_HARNESS",
    "unexplained_runtime_differences_allowed": false
  },
  "competitive_gate": {
    "status": "FROZEN_DESIGN",
    "easy_min": 0.70,
    "hard_min": 0.55,
    "paired_program_delta_min": 0.15,
    "paired_program_ci_lower_gt": 0,
    "primary": "ALL_SEED_WINRATE"
  },
  "rl_attribution_gate": {
    "status": "FROZEN_DESIGN",
    "comparison": "P1-R_MINUS_P1-W",
    "paired_rl_delta_gt": 0,
    "paired_rl_ci_lower_gt": 0,
    "independent_from_competitive_gate": true
  },
  "statistical_contract": {
    "bootstrap_unit": "SEED_CLUSTER",
    "bootstrap_samples": 10000,
    "bootstrap_rng_seed": 20261227,
    "ci_method": "PERCENTILE",
    "ci_quantiles": [0.025, 0.975],
    "missing_pair": "INVALID",
    "best_half_role": "RESEARCH_ONLY"
  },
  "authorization": {
    "design_freeze_authorized": true,
    "offline_diagnostics_authorized": "OWNER_DECISION",
    "offline_screen_certified": false,
    "formal_screen_authorized": false,
    "training_authorized": false,
    "cli_calibration_authorized": false,
    "bulk_external_reporting_authorized": false,
    "official_submit_authorized": false,
    "budget": null
  },
  "residual_blockers": [],
  "additional_design_review_required": false,
  "next_gate": "EXECUTION_ADMISSION",
  "next_gate_requires_separate_authorization": true,
  "closure_status": "DESIGN_APPROVED_EXECUTION_PENDING"
}
```

---

## 七、给执行 Agent 的最终指令

<WritingBlock id="67321" variant="standard">【RLR3-PLAN-v3.2｜FINAL DESIGN APPROVAL】

独立复审第五投终裁：APPROVED / PLAN_FREEZE。

1. P1-V3.1-01、P1-V3.1-02 全部关闭；原始 12 项 P1、追加 1 项 P1、4 项 P2 全部闭合，无剩余设计阻断。
2. 授权将 RLR3-PLAN-v3.2 正式冻结为 PREREG，登记继承文档身份、最终冻结文件 SHA-256、freeze commit、裁决原文及 KB 状态。
3. 设计评审循环至此结束，不再发起第六投设计复审。冻结后若有实质性合同变更，另立新候选。
4. PLAN_FREEZE=APPROVED；EXECUTION_ADMISSION=PENDING。不得将设计批准写成执行验证通过。
5. complete_closure=PENDING；METRIC_CONTRACT_PENDING；offline_screen_certified=false。
6. training_authorized=false；cli_calibration_authorized=false；bulk_external_reporting_authorized=false；official_submit_authorized=false。budget=null 不改变上述权限。
7. 下一阶段进入 EXECUTION_ADMISSION 材料准备，按既有合同完成清单、身份、场景展开、交集断言及权限准备。任何实际外部运行仍须取得对应 owner 授权。
8. 冻结实施完成后回报 freeze commit、最终 SHA-256、冻结清单及权限状态。该回报属于归档确认，不属于新一轮设计送审。

最终状态：DESIGN_APPROVED_EXECUTION_PENDING。</WritingBlock>

**RLR3-PLAN-v3.2 正式通过设计门，五轮评审结束。**

本轮最重要的成果，是将程序优化、RL 独立贡献、训练退化、运行时一致性以及度量口径差异分别建立为可验证的问题。下一阶段应当开始取得这些问题的实际证据，而不是继续扩展设计文件。