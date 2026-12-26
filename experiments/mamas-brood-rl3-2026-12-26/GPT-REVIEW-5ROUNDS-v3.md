会话: 6b2fcf8d-5270-83e8-8be9-99e67d92357e
取回时间: 2026-12-26T14:53:52.724Z
v3 定点复审（第 3 次评审，3 条 assistant 消息）
---

# RLR3-PLAN-v3｜定点复审终裁

**裁决：REVISE — 仅剩 1 项 P1 阻断，其余 4 项通过。**

本轮严格遵守 v2.1 定点复审协议，不重开已通过的 7 项 P1，不扩大研究范围，不增加新的实验层或竞技门槛。

v3 的实验架构、控制合同、三级一致性、双重归因及统计合同均已达到设计冻结要求。但是，§3.1 新披露的历史种子与原定 HOLDOUT 存在直接交集，导致当前候选无法通过自身规定的冻结前置断言。

<card gap={3}>
  <caption>RLR3-PLAN-v3 · 累计整改状态</caption>
  <row align="center">
    <title size="3xl" tabularNums={true}>11 / 12</title>
    <spacer/>
    <badge color="warning">REVISE</badge>
  </row>
  <box direction="row" gap={1}>
    {#each Array.from({length:12},(_,i)=>i) as i}
      <box flex={1} height={12} radius="xs" background={i===5?"#dc8b35":"#26966b"}/>
    {/each}
  </box>
  <grid columns={3}>
    <grid-item>
      <caption>原已通过</caption>
      <title size="xl">7/7</title>
    </grid-item>
    <grid-item>
      <caption>本轮关闭</caption>
      <title size="xl">4/5</title>
    </grid-item>
    <grid-item>
      <caption>剩余阻断</caption>
      <title size="xl" color="warning">1</title>
    </grid-item>
  </grid>
  <divider/>
  <row align="center">
    <caption>架构裁决</caption>
    <spacer/>
    <text color="success" weight="medium">APPROVED</text>
  </row>
  <row align="center">
    <caption>PREREG 冻结</caption>
    <spacer/>
    <text color="warning" weight="medium">NOT APPROVED</text>
  </row>
</card>

本次为提交文本的独立设计复审，已对明确给出的种子集合及配置数量进行交叉核算；未读取仓库、执行冻结脚本、验证实际 checkpoint 或运行 CLI。以下裁决不冒充执行验收。

---

## 一、五项 P1 定点验收

| 编号 | 审核对象 | 裁决 |
|---|---|---|
| P1-V2-01 | Checkpoint 分离与控制合同 | <text color="success">APPROVED</text> |
| P1-V2-02 | P0-CAL 一致性与授权分级 | <text color="success">APPROVED</text> |
| P1-V2-03 | 种子闭包与候选生命周期 | <text color="danger">REVISE</text> |
| P1-V2-04 | 分流量化及 A3 roster | <text color="success">APPROVED</text> |
| P1-V2-05 | 效应量、唯一参照及统计合同 | <text color="success">APPROVED</text> |

### P1-V2-01｜APPROVED

§1 已完整处理上轮要求。

- D2-W 与 D2-F 独立登记，终档无法导出时有明确降级合同。
- 权重身份、节点绑定、动态指令链和动作缩放问题归类为硬失败。
- 运动能力不足不再冒充接口错误。
- 固定输入、固定初始状态、分负载测量，避免从自然对局平均速度直接推断策略塌缩。

允许并要求分别回答 warm 竞技能力和终档运动退化问题。原先两个证据对象混淆的风险已经消除。

**关闭，不重新开放。**

### P1-V2-02｜APPROVED

§2 已解除 P0-CAL 和正式离线筛选之间的授权循环。

| 检查点 | 结果 |
|---|---|
| 校准独立于 offline_screen_certified | PASS |
| CLI 校准需 owner 单独授权 | PASS |
| L0 身份一致 | PASS |
| L1 净胜率差≤5pp | PASS |
| L1 逐场一致率≥95% | PASS |
| 无解释的差异不得放行 | PASS |
| L2 参数域覆盖约束 | PASS |
| 一致性失败回退 | PASS |
| rounds 与上报次数分离 | PASS |

规模核算也正确：

\[
5\times2\times64=640
\]

\[
6\times2\times64=768
\]

其中 640/768 是所列对照配置的基础校准规模，不当然包含为满足 L2 参数覆盖而增加的边界配置。

本项通过的是**一致性判定合同**，并非认定当前离线 runner 已经通过一致性验证。`offline_screen_certified=false` 必须继续保持，直至执行证据产生。

**关闭，不重新开放。**

### P1-V2-03｜REVISE

候选生命周期设计通过，但历史种子闭包未通过。具体问题见第二节，为本轮唯一阻断项。

### P1-V2-04｜APPROVED

§4 已完成单因子实验空间的明确化。

| 因子 | 非基准配置数 |
|---|---:|
| K | 2 |
| R | 2 |
| V | 3 |
| G | 2 |
| W | 2 |
| P | 1 |
| 共用基准 | 1 |
| **合计** | **13** |

V/G/W/P 只修改 seek、home 固定，计数成立。若依据 Phase 0 切换至 home 控制批次，必须在首场正式筛选前完成冻结；K/R 仍应遵循其真实所在节点的状态机语义。

DX-01 至 DX-08 已具备诊断分流所需的主要量化判据，且明确了最低样本、零分母、暴露时间归一化、多故障优先级和训练授权隔离。

执行解释固定为：DX-07 的 D0 切换率为零时，不得因 `0≥2×0` 而误判触发，应按照零基准证据不足规则处理。没有预注册绝对差时，不得事后自由选择替代阈值。

上述属于既有零分母纪律的适用解释，不新增整改项。

**关闭，不重新开放。**

### P1-V2-05｜APPROVED

本轮完整恢复了 v1 的 +15pp 效应量要求，也消除了 D1/D2 的主参照歧义。

<card gap={3}>
  <title size="md">最终双门统计合同</title>
  <box gap={2}>
    <row align="center">
      **G-COMP · 竞技晋级**
      <spacer/>
      <text color="success" size="sm" weight="medium">合同通过</text>
    </row>
    {#each [{n:"Easy 全样本胜率",v:"≥70%"},{n:"Hard 全样本胜率",v:"≥55%"},{n:"配对程序提升",v:"≥15pp"},{n:"程序提升 95% CI 下界",v:">0"}] as p}
      <row align="center">
        <caption>{p.n}</caption>
        <spacer/>
        <text weight="medium" tabularNums={true}>{p.v}</text>
      </row>
    {/each}
  </box>
  <divider/>
  <box gap={2}>
    <row align="center">
      **G-RL · RL 增量归因**
      <spacer/>
      <text color="success" size="sm" weight="medium">合同通过</text>
    </row>
    {#each [{n:"固定比较对象",v:"P1-R vs P1-W"},{n:"配对增量",v:">0"},{n:"RL 增量 95% CI 下界",v:">0"}] as p}
      <row align="center">
        <caption>{p.n}</caption>
        <spacer/>
        <text weight="medium">{p.v}</text>
      </row>
    {/each}
  </box>
  <divider/>
  <caption>Seed-cluster bootstrap · 10,000 次 · RNG 20261227 · Percentile 95% CI</caption>
</card>

确认以下约束继续有效：

- 默认冻结 move 为 formal1，主程序参照为 D1。
- owner 若在筛选前改选 warm，则主参照及矩阵 R 臂必须同步改变。
- 竞技提升和 RL 提升均使用完整配对池。
- best-half 不参与替代竞技或因果门禁。
- 缺失配对直接 INVALID，不静默删样本。
- 原有 STOP 优先纪律及未被明确替代的分阶段门禁继续继承 v2。

**关闭，不重新开放。**

---

## 二、唯一残留：P1-V3-01 种子池实际闭包失败

### 2.1 确定性反例

v3 §3.1 新登记：

```text
historical_exposed_seeds =
    {0..39, 200..215}
```

而 v2 已登记的正式种子池为：

```text
SCREEN  = 100..115
CONFIRM = 116..179
HOLDOUT = 180..307
```

v3 替代了种子闭包章节，但没有给出新的正式种子区间。因此，无论采用哪一种解释，都不能直接批准冻结：

| 解释 | 判定 |
|---|---|
| 延续 v2 的正式种子区间 | 与新增历史暴露集合直接冲突 |
| v3 完全替代旧区间 | 缺失正式三池的实际取值，无法冻结 |

采用第一种解释时：

\[
HISTORICAL\cap HOLDOUT
=\{200,201,\ldots,215\}
\]

\[
|HISTORICAL\cap HOLDOUT|=16
\]

<card gap={3}>
  <title size="md">原 HOLDOUT 暴露情况</title>
  <row align="center">
    <title size="3xl" color="danger" tabularNums={true}>12.5%</title>
    <spacer/>
    <text color="secondary" size="sm">16 / 128 seeds</text>
  </row>
  <svg viewBox="0 0 340 115" width="100%">
    {#each Array.from({length:128},(_,i)=>i+180) as s,i}
      <rect x={5+(i%32)*10.35} y={9+Math.floor(i/32)*23} width="8.3" height="18" rx="1.7" fill={s>=200&&s<=215?"#dc6653":"#7299bd"}/>
    {/each}
    <g fontSize="9" fill="currentColor">
      <text x="5" y="111">180</text>
      <text x="335" y="111" textAnchor="end">307</text>
    </g>
  </svg>
  <row align="center" gap={3}>
    <row align="center" gap={1}>
      <box size="10px" radius="sm" background="#dc6653"/>
      <caption>已知暴露 16</caption>
    </row>
    <row align="center" gap={1}>
      <box size="10px" radius="sm" background="#7299bd"/>
      <caption>其余待完整核验 112</caption>
    </row>
  </row>
  <divider/>
  <caption>按已披露的 ts_eval 历史种子计算，尚未考虑其他历史记录或 round 展开后的额外交集。</caption>
</card>

这个问题不需要运行训练、不需要查看竞技结果，也不需要额外统计检验。仅依照当前文档中的集合定义即可确定存在冲突。

特别强调：**不是已经证明 R3 发生了终验泄漏，而是当前计划若原样执行，将违反自己预注册的独立性要求。** 由于尚未冻结，现在修复的成本非常低。

### 2.2 历史登记还有一处需要同步核对

此前 brood 战役使用过 40–71 种子段。v3 的 `historical_exposed_seeds` 没有列入该段。

该段目前没有与 100–307 直接冲突，但如果它属于同一任务、同一场景生成身份空间，则历史集合仍然不完整。

最小处理办法是纳入历史暴露集合，或者明确登记其不属于同一场景身份空间的理由。无需因此重开其他已通过条款。

### 2.3 候选生命周期部分独立通过

P1-V2-03 内部的另一半整改已经完成。

| 生命周期约束 | 裁决 |
|---|---|
| program/move/sense 身份锁定 | PASS |
| 同批预注册候选共享筛选池 | PASS |
| 影响动作的配置变化重新准入 | PASS |
| 查看 CONFIRM 后产生的新候选更换确认池 | PASS |
| 唯一终验候选锁定 | PASS |
| 2×2 四臂提前登记 | PASS |
| 禁止事后追加对照 | PASS |

因此，本项不需要重新设计生命周期，只需修复实际种子集合。

---

## 三、P1-V3-01 最小关闭处方

建议采用连续新区间方案，不必保留原 HOLDOUT 的剩余 112 个种子。

<card gap={3}>
  <title size="md">建议的种子池修订方案</title>
  <caption>以下为待历史核验的预注册候选值，并非已证明未暴露。</caption>
  <svg viewBox="0 0 340 175" width="100%">
    <text x="5" y="15" fontSize="11" fill="currentColor" fontWeight="600">原方案</text>
    <rect x="5" y="25" width="21.9" height="23" rx="2" fill="#8fb0d2"/>
    <rect x="27" y="25" width="87.8" height="23" rx="2" fill="#477eb7"/>
    <rect x="115" y="25" width="175.8" height="23" rx="2" fill="#26966b"/>
    <rect x="142.5" y="25" width="22" height="23" fill="#dc6653"/>
    <g fontSize="9" fill="currentColor">
      <text x="5" y="61">100</text>
      <text x="27" y="73">116</text>
      <text x="115" y="61" textAnchor="middle">180</text>
      <text x="153" y="73" textAnchor="middle" fill="#dc6653">200–215</text>
      <text x="291" y="61" textAnchor="end">307</text>
    </g>
    <text x="5" y="96" fontSize="11" fontWeight="600" fill="currentColor">修订候选</text>
    <rect x="5" y="106" width="21.9" height="23" rx="2" fill="#8fb0d2"/>
    <rect x="27" y="106" width="87.8" height="23" rx="2" fill="#477eb7"/>
    <rect x="115" y="106" width="49.5" height="23" rx="2" fill="#999999" opacity=".22"/>
    <rect x="142.5" y="106" width="22" height="23" fill="#dc6653" opacity=".65"/>
    <rect x="164.5" y="106" width="175.5" height="23" rx="2" fill="#26966b"/>
    <g fontSize="9.5" fill="currentColor">
      <text x="5" y="143">100</text>
      <text x="27" y="155">116</text>
      <text x="115" y="143" textAnchor="middle">180</text>
      <text x="165" y="155" textAnchor="middle">216</text>
      <text x="338" y="143" textAnchor="end">343</text>
    </g>
  </svg>
  <row wrap="wrap" gap={3}>
    <row align="center" gap={1}><box size="9px" radius="sm" background="#8fb0d2"/><caption>SCREEN</caption></row>
    <row align="center" gap={1}><box size="9px" radius="sm" background="#477eb7"/><caption>CONFIRM</caption></row>
    <row align="center" gap={1}><box size="9px" radius="sm" background="#26966b"/><caption>HOLDOUT</caption></row>
    <row align="center" gap={1}><box size="9px" radius="sm" background="#dc6653"/><caption>已知暴露</caption></row>
  </row>
</card>

| 集合 | 建议区段 | 数量 |
|---|---|---:|
| HISTORICAL | 至少覆盖 0–71、200–215，按实际身份核实 | 待核 |
| SCREEN | 100–115 | 16 |
| CONFIRM | 116–179 | 64 |
| HOLDOUT | **216–343** | 128 |
| DIAGNOSTIC | 独立显式登记 | 按实验需要 |
| CALIBRATION | 独立显式登记，可与诊断池复用 | 按实验需要 |

采用 216–343 仅是为了最小化区间设计变化，不意味着我已经验证该段没有其他历史暴露。

### 冻结前最低验收条件

只要求以下四项，不增加其他研究条件。

| 编号 | 条件 |
|---|---|
| V3-01-A | 显式登记最终 SCREEN/CONFIRM/HOLDOUT 的具体集合 |
| V3-01-B | 补齐历史暴露、诊断池、校准池的集合或冻结生成规则 |
| V3-01-C | 对实际展开后的场景身份执行闭包断言，全部交集为空 |
| V3-01-D | 保持 16/64/128 个独立 seed 簇及原有候选生命周期不变 |

建议下一轮提供以下机器回执结构。下面仅为验收模板，不是已经执行的结果。

```json
{
  "schema": "rlr3.seed_closure.v1",
  "candidate": "RLR3-PLAN-v3.1",
  "seed_semantics_verified": null,
  "scenario_expansion_verified": null,
  "historical_manifest_sha256": null,
  "seed_manifest_sha256": null,
  "screen_n": 16,
  "confirm_n": 64,
  "holdout_n": 128,
  "intersection_counts": {
    "screen_confirm": null,
    "screen_holdout": null,
    "confirm_holdout": null,
    "historical_formal": null,
    "diagnostic_formal": null,
    "calibration_formal": null
  },
  "closure_passed": null
}
```

所有交集计数必须为零。`null`、未检查、无法确认场景展开语义均不能登记为 PASS。

---

## 四、原已通过 7 项不变性确认

根据 v3 对 v2 的继承声明及当前可见文本进行语义差异审查，不对已经通过的技术内容重新裁判。

| 原编号 | 原已通过条款 | 不变性裁决 |
|---|---|---|
| P1-01 | R2 否证范围收窄 | PRESERVED |
| P1-02 | D0–D4 强制对照 | PRESERVED |
| P1-04 | 全链遥测及特权信息边界 | PRESERVED |
| P1-08 | 2×2 归因矩阵 | PRESERVED |
| P1-10 | C0–C3 单因素拆分 | PRESERVED |
| P1-11 | A1 与 K1 去重 | PRESERVED |
| P1-12 | B0–B3 信息上界及依赖冻结 | PRESERVED |

**7/7 维持通过。**

这里的不变性是合同语义层面的确认。由于 v3 以增量修订方式呈现，没有完整重复所有继承章节，因此不声明已经完成文件级逐字节不变性验证。

建议最终冻结件明确绑定 v2 基准文档的 SHA 与 v3.1 修订文本 SHA，避免后续执行 agent 只读取增量文件而遗漏继承合同。此为归档建议，不增加 P1。

---

## 五、P2 四项勘误验收

| 编号 | 验收结论 |
|---|---|
| P2-V2-01 | APPROVED：评级区间不再重叠 |
| P2-V2-02 | APPROVED：正式提交前独立冻结成熟条件 |
| P2-V2-03 | APPROVED：C0 明确采用 formal1 原 reward |
| P2-V2-04 | APPROVED：15s 仅为循环效率诊断红线 |

四项全部吸收，无新增 P2。评级成熟条件的实际数值仍属于正式提交前的独立前置门，不要求在本轮零训练设计冻结时完成。

---

## 六、机器可读终裁

```json
{
  "review_id": "RLR3-PLAN-v3",
  "review_date": "2026-12-27",
  "review_protocol": "V2_1_TARGETED_REVIEW",
  "review_scope": "FIVE_RESIDUAL_P1_AND_PRESERVATION",
  "verdict": "REVISE",
  "architecture": "APPROVED",
  "prereg_freeze": "NOT_APPROVED",
  "independent_execution": false,
  "repository_verified": false,
  "seed_arithmetic_crosscheck": true,
  "p0_count": 0,
  "original_p1_total": 12,
  "original_p1_closed": 11,
  "previously_approved_preserved": 7,
  "previously_approved_reopened": 0,
  "targeted_p1_verdicts": {
    "P1-V2-01": "APPROVED",
    "P1-V2-02": "APPROVED",
    "P1-V2-03": "REVISE",
    "P1-V2-04": "APPROVED",
    "P1-V2-05": "APPROVED"
  },
  "p2_errata": {
    "P2-V2-01": "APPROVED",
    "P2-V2-02": "APPROVED",
    "P2-V2-03": "APPROVED",
    "P2-V2-04": "APPROVED"
  },
  "residual_p1_count": 1,
  "residual_p1": [
    {
      "id": "P1-V3-01",
      "parent": "P1-V2-03",
      "title": "FORMAL_SEED_CLOSURE_NOT_SATISFIED",
      "candidate_lifecycle": "APPROVED",
      "inherited_holdout": [180, 307],
      "known_historical_overlap": [200, 215],
      "known_overlap_count": 16,
      "known_overlap_fraction": 0.125,
      "full_historical_manifest": "UNVERIFIED",
      "alternative_interpretation": "FORMAL_SEED_RANGES_UNSPECIFIED",
      "minimum_closure": [
        "REGISTER_EXPLICIT_FINAL_SEED_SETS",
        "COMPLETE_EXPOSURE_AND_DIAGNOSTIC_MANIFESTS",
        "VERIFY_EXPANDED_SCENARIO_DISJOINTNESS",
        "PRESERVE_16_64_128_INDEPENDENT_CLUSTERS"
      ]
    }
  ],
  "suggested_seed_revision": {
    "screen": [100, 115],
    "confirm": [116, 179],
    "holdout": [216, 343],
    "status": "PROPOSED_PENDING_FULL_VERIFICATION"
  },
  "competitive_gate_contract": "APPROVED",
  "rl_attribution_contract": "APPROVED",
  "runtime_parity_contract": "APPROVED",
  "offline_screen_certified": false,
  "budget": null,
  "training_authorized": false,
  "cli_calibration_authorized": false,
  "bulk_external_reporting_authorized": false,
  "official_submit_authorized": false,
  "next_candidate": "RLR3-PLAN-v3.1",
  "next_review_scope": "P1-V3-01_ONLY",
  "reopen_other_items": false
}
```

## 七、最终拍板

**下一轮只审种子闭包，不再重审其他 11 项 P1，不再进行五轮架构讨论。** 前提是其他已通过合同没有发生实质性变化。

本轮发现的问题属于预注册前的数据隔离问题，并不代表技术路线失败。恰恰是 v3 主动披露了 `200–215 ts_eval` 的历史暴露，才使这个问题能够在正式实验开始之前被发现。

建议执行方直接提交 `RLR3-PLAN-v3.1` 的种子集合修订、闭包检查回执及其他条款不变声明。满足上述四项最低关闭条件后，即具备 **APPROVED / PREREG_FREEZE** 的设计验收条件，不需要以获得任何新的训练成绩作为冻结前提。