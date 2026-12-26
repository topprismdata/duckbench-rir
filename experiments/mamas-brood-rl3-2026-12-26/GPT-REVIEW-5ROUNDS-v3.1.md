会话: 6b2fcf8d-5270-83e8-8be9-99e67d92357e
取回时间: 2026-12-26T14:58:39.121Z
v3.1 第四投复审
---

# RLR3-PLAN-v3.1｜第四投定点复审终裁

**裁决：REVISE — 原种子区间冲突已修复，剩余 1 项闭包回执问题，另有 1 项新增度量合同问题。**

本轮严格按照定点复审协议执行，不重开此前已经通过的 11 项 P1，不增加新的研究方向、训练实验或竞技门槛。

v3.1 的种子区间修订正确，撤回 TS 与 CLI 数值直接比较的结论也完全正确。但目前仍存在两个会影响预注册证据可信度的问题：**尚未分配的种子集合被登记为已经通过检查，以及新增度量合同没有完整区分积分、胜率与终局类别。**

<card gap={3}>
  <caption>RLR3-PLAN-v3.1 · 第四投验收状态</caption>
  <row align="center">
    <title size="2xl">REVISE</title>
    <spacer/>
    <badge color="warning">冻结暂缓</badge>
  </row>
  <divider/>
  {#each [{n:"原已通过条款不变性",v:"11/11",ok:true},{n:"正式种子区间算术",v:"PASS",ok:true},{n:"历史暴露区间修复",v:"PASS",ok:true},{n:"完整种子闭包回执",v:"REVISE",ok:false},{n:"历史口径错误撤回",v:"PASS",ok:true},{n:"新增三列度量合同",v:"REVISE",ok:false}] as p}
    <row align="center">
      <icon name={p.ok?"check-circle":"alert-circle"} color={p.ok?"success":"warning"} size="sm"/>
      <box flex={1}><text size="sm">{p.n}</text></box>
      <text size="sm" color={p.ok?"success":"warning"} weight="medium">{p.v}</text>
    </row>
  {/each}
</card>

本次依据提交文本及其中的数字进行独立算术与合同复核。未直接读取 `submission.json`、kit 源码、CLI 原始日志或实际 manifest，因此对这些材料的真实性维持 `REPORTED_NOT_INDEPENDENTLY_VERIFIED`，不冒充执行验收。

---

## 一、P1-V3-01｜种子集合复核

### 1.1 正式三池区间：APPROVED

修订后的集合为：

<card gap={2}>
  <title size="md">v3.1 种子空间</title>
  <svg viewBox="0 0 340 151" width="100%">
    {#each [{a:0,b:72,c:"#9ca3af"},{a:72,b:100,c:"#94a3b8",o:.15},{a:100,b:116,c:"#83abd6"},{a:116,b:180,c:"#467db9"},{a:180,b:200,c:"#94a3b8",o:.15},{a:200,b:216,c:"#9ca3af"},{a:216,b:344,c:"#26966b"}] as p}
      <rect x={8+p.a*.94} y="48" width={(p.b-p.a)*.94-.7} height="30" rx="2" fill={p.c} opacity={p.o??1}/>
    {/each}
    <g fill="currentColor" fontSize="10">
      <text x="41" y="38" textAnchor="middle">历史 72</text>
      <text x="109" y="17" textAnchor="middle">SCREEN 16</text>
      <text x="147" y="38" textAnchor="middle">确认 64</text>
      <text x="204" y="17" textAnchor="middle">历史 16</text>
      <text x="271" y="38" textAnchor="middle">终验 128</text>
    </g>
    <g stroke="currentColor" strokeOpacity=".45" fill="none">
      <path d="M109 22V45 M204 22V45"/>
      {#each [0,72,100,116,180,200,216,344] as x,i}
        <path d={`M${8+x*.94} 81V${i%2===0?89:105}`}/>
      {/each}
    </g>
    <g fill="currentColor" fontSize="9.5">
      {#each [0,72,100,116,180,200,216,344] as x,i}
        <text x={8+x*.94} y={i%2===0?100:116} textAnchor="middle">{x===344?343:x}</text>
      {/each}
      <text x="170" y="141" textAnchor="middle" opacity=".65">按起始 seed 编号展示，空白段未分配</text>
    </g>
  </svg>
  <grid columns={3}>
    <grid-item>
      <caption>SCREEN</caption>
      <title size="xl">16</title>
      <caption>100–115</caption>
    </grid-item>
    <grid-item>
      <caption>CONFIRM</caption>
      <title size="xl">64</title>
      <caption>116–179</caption>
    </grid-item>
    <grid-item>
      <caption>HOLDOUT</caption>
      <title size="xl">128</title>
      <caption>216–343</caption>
    </grid-item>
  </grid>
</card>

独立复核结果：

| 检查项 | 实际结果 | 裁决 |
|---|---:|---|
| SCREEN 数量 | 16 | PASS |
| CONFIRM 数量 | 64 | PASS |
| HOLDOUT 数量 | 128 | PASS |
| SCREEN ∩ CONFIRM | 0 | PASS |
| SCREEN ∩ HOLDOUT | 0 | PASS |
| CONFIRM ∩ HOLDOUT | 0 | PASS |
| HISTORICAL ∩ FORMAL | 0 | PASS |
| 正式种子总数 | 208 | PASS |
| 已登记历史种子总数 | 88 | PASS |

原先 200–215 共 16 个历史暴露种子与 HOLDOUT 相交的问题已经彻底消除。

<grid columns={2} gap={3}>
  <grid-item>
    <box border radius="lg" padding={3} gap={2}>
      <caption>v3 原 HOLDOUT</caption>
      <title size="2xl" color="danger">12.5%</title>
      <box height={12} radius="sm" direction="row" gap={0} clip>
        <box background="#d96b57" width="12.5%"/>
        <box background="#8daaca" flex={1}/>
      </box>
      <caption>16/128 已知历史交集</caption>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="lg" padding={3} gap={2}>
      <caption>v3.1 新 HOLDOUT</caption>
      <title size="2xl" color="success">0%</title>
      <box height={12} radius="sm" background="#26966b"/>
      <caption>0/128 已登记历史交集</caption>
    </box>
  </grid-item>
</grid>

40–71 在身份空间尚未核实之前全部按历史暴露处理，是正确的保守选择。该段身份核实不再单独阻断冻结。

**正式三池区间在后续版本中不要求再次调整。**

### 1.2 闭包回执真实性：REVISE

当前回执存在直接的状态矛盾。

§1.3 机器回执：

```json
{
  "diagnostic_formal": 0,
  "calibration_formal": 0,
  "closure_passed": true
}
```

而同节依据③明确说明：

> 诊断/校准池尚未分配具体 seed，冻结时以显式清单登记并复跑同断言。

这两个表述不能同时作为“已经完成的最终闭包验证”成立。

| 对象 | 当前实际状态 | 应登记状态 |
|---|---|---|
| 正式三池区间 | 已确定 | VERIFIED |
| 已登记历史交集 | 已核算 | VERIFIED |
| DIAGNOSTIC | 尚未分配 | UNASSIGNED |
| CALIBRATION | 尚未分配 | UNASSIGNED |
| 历史 manifest SHA | 尚未生成 | PENDING |
| 正式 seed manifest SHA | 尚未生成 | PENDING |
| 完整闭包 | 尚未完成 | PENDING |

数学上的空集合与尚未确定的集合不是同一个概念。即便当前将未分配集合解释为空集合，能够证明的也只是当前空配置没有交集，不能证明未来实际分配的配置已经通过验证。

另外，`4 seeds × 2 rounds` 的冒烟实测支持该次运行的 seed 语义，但不能单独证明所有正式运行配置均不存在跨 seed 场景复用。尤其“×双侧=8 rounds”的描述存在乘数口径歧义：若双侧已包含在每 seed 两局内，应明确写成 `4 seeds × 2 side-swapped rounds = 8 total rounds`；若双侧是独立乘数，则应为 16。

### P1-V3.1-01｜最小关闭方式

本项允许以下两种方式任选其一，不要求为了冻结先执行任何训练或官方 CLI。

**方式 A：完整清单先行冻结。**

给出实际 DIAGNOSTIC、CALIBRATION 选择范围；登记 seed 展开语义依据，并对全部集合进行闭包核算。实际 manifest 哈希可以在最终冻结提交过程中生成，但最终回执不得保留占位符。

**方式 B：设计冻结与执行闭包分离。推荐采用此方式。**

将当前验收对象分为 `PLAN_FREEZE` 和 `EXECUTION_ADMISSION` 两个状态，不再要求尚未发生的执行事实提前成立。

```json
{
  "schema": "rlr3.seed_closure.v1.1",
  "candidate": "RLR3-PLAN-v3.2",
  "formal_interval_check_passed": true,
  "historical_interval_check_passed": true,
  "seed_semantics_evidence": "REPORTED_SMOKE_TEST",
  "scenario_expansion_full_scope_verified": false,
  "historical_manifest_sha256": null,
  "seed_manifest_sha256": null,
  "diagnostic_seeds_status": "UNASSIGNED",
  "calibration_seeds_status": "UNASSIGNED",
  "intersection_counts": {
    "screen_confirm": 0,
    "screen_holdout": 0,
    "confirm_holdout": 0,
    "historical_formal": 0,
    "diagnostic_formal": null,
    "calibration_formal": null
  },
  "closure_status": "PENDING_EXECUTION_ADMISSION",
  "closure_passed": false,
  "formal_screen_authorized": false
}
```

同时冻结以下准入规则：

```text
任何诊断或校准 seed 实际投入使用前：
    必须完成该批 seed 的场景身份隔离检查。

正式 SCREEN 前：
    必须取得完整 manifest 身份；
    必须核验实际运行参数下的场景展开语义；
    必须完成全部集合交集断言；
    必须 closure_passed == true。

任何清单变化：
    原闭包回执失效，重新验证。
```

这样，**允许实验设计先冻结，但不允许执行证据提前绿灯。**

这是状态语义修复，不是要求额外开展一轮实验。

---

## 二、新发现的 TS 评测口径问题

### 2.1 撤回原结论：APPROVED

这项勘误具有实际研究价值。

此前比较的两个数字是：

<card gap={3}>
  <grid columns={2}>
    <grid-item>
      <box gap={1}>
        <caption>TS 内部评测</caption>
        <title size="2xl">0.260</title>
        **pts/round**
        <caption>Easy + Medium + Hard</caption>
        <caption>96 rounds</caption>
      </box>
    </grid-item>
    <grid-item>
      <box gap={1}>
        <caption>CLI 外部评测</caption>
        <title size="2xl">0.234</title>
        **Winrate**
        <caption>Easy only</caption>
        <caption>64 rounds</caption>
      </box>
    </grid-item>
  </grid>
  <divider/>
  <row align="center">
    <icon name="alert-triangle" color="warning" size="lg"/>
    <box flex={1} gap={1}>
      **不能直接比较**
      <caption>指标定义不同、对手分布不同，且未提供同种子配对证据。</caption>
    </box>
  </row>
</card>

原结论“大体一致——未发现显著口径分歧”必须撤回。

修订为：

> 当前证据不足以判断 TS 内部评测与 CLI 外部评测的一致性。两侧原始汇总结果存在指标定义、对手构成及配对条件差异，需通过 P0-CAL 同条件评测重新建立可比性。

该项勘误通过，并且不改变 R2 配方未达到预注册竞技门槛的既有事实。

### 2.2 但原始数字还揭示了一个关键问题

根据提供的 `submission.json` 摘录：

```text
25W 4D 67L of 96
mean 0.260 pts per round
```

可以独立计算：

\[
\frac{25}{96}=0.2604167
\]

若平局计 0.5 分：

\[
\frac{25+4\times0.5}{96}=0.28125
\]

如果平局不进入胜率分母：

\[
\frac{25}{25+67}=0.2717391
\]

<card gap={3}>
  <title size="md">同一份 25W–4D–67L 的不同计分结果</title>
  {#each [{n:"胜局 / 全部局数",v:25/96,c:"#26966b"},{n:"胜局 / 非平局局数",v:25/92,c:"#7398c5"},{n:"胜 1、平 0.5、负 0",v:27/96,c:"#7398c5"}] as p}
    <box gap={1}>
      <row align="center">
        <text size="sm">{p.n}</text>
        <spacer/>
        <text weight="medium" tabularNums={true}>{p.v.toFixed(6)}</text>
      </row>
      <box height={12} background="surface-tertiary" radius="xs" clip>
        <box height={12} background={p.c} width={`${p.v/.3*100}%`} radius="xs"/>
      </box>
    </box>
  {/each}
  <divider/>
  <row align="center">
    <caption>TS 报告值</caption>
    <spacer/>
    **0.260**
  </row>
  <caption>报告值与胜局数除以全部局数在三位小数下一致，但不能仅凭这一条记录确定官方完整计分规则。</caption>
</card>

同时，三个难度的报告值也满足：

\[
\frac{0.656+0.094+0.031}{3}
=0.26033\ldots
\]

如果三个难度各为 32 局，那么这些数据与以下结果精确兼容：

| 对手 | 推算胜局数 | 局数（假设） | 比例 |
|---|---:|---:|---:|
| Easy | 21 | 32 | 0.65625 |
| Medium | 3 | 32 | 0.09375 |
| Hard | 1 | 32 | 0.03125 |
| 合计 | 25 | 96 | 0.26042 |

这只是数字反推，不是已经核实的逐局记录。

因此目前最严谨的表述应当是：

**TS 的原始字段标注为 pts/round，但它是否与本赛题的全局胜率数值等价，尚未确认。**

不能因为字段名称不同就直接断言两种指标数学上必然不同；同样也不能因为本次汇总数值一致就宣布两种指标已经等价。

真正确定的错误是此前跨指标、跨对手构成进行直接比较。

---

## 三、P1-V3.1-02｜新增度量合同必须补齐终局和单位定义

本项是对 v3.1 新增 §2 的审查，不重开已经通过的 P1-V2-02 原有三级一致性框架。

### 3.1 D 与 BL 尚未建立映射

目前 TS 摘录使用：

```text
W / D / L
```

而正式竞技合同使用：

```text
W / L / BL
```

新增度量表又规定：

\[
winrate=\frac{W}{W+L+BL}
\]

如果 TS 的 D 就是 BL 的显示别名，则可以映射后统一计算。

如果 D 还包含其他平局类别，则现有公式可能遗漏部分有效终局。

必须依据官方评分实现或逐局结构确认，不能根据字段名称自行转换。确认之前不要求补跑官方评测，只需把这一核验列为 P0-CAL 的强制前置步骤。

### 3.2 5pp 不能不加定义地同时作用于三列

v3.1 写道：

> L1 一致性判定同时作用于三列；任何一列超阈 ⇒ 按回退路径处理。

方向正确，但其单位必须明确。

| 指标 | 建议冻结阈值 | 判定域 |
|---|---|---|
| winrate | 绝对差≤0.05 | 比例，5pp |
| pts/round | 绝对差≤0.05 pts/round | 官方计分范围确认为 0–1 时 |
| finished_fraction | 绝对差≤0.05 | 比例，5pp |
| 逐场终局一致率 | ≥95% | 统一终局映射后 |

若官方积分并非 0–1，必须在查看校准结果之前另行冻结积分容差，不能直接沿用百分比阈值。

同时，`finished_fraction` 必须明确 finished 是正常完成比赛、产生有效终局、达到四鸭目标，还是排除 timeout 的完成状态。以上几个定义并不等价。

### 3.3 同一列跨 harness 差异，才是直接的 harness-gap

v3.1 中还有一句需要修正：

> 列间差异本身登记为 harness-gap 证据。

这一表述不准确。

<card gap={2}>
  <svg viewBox="0 0 340 188" width="100%">
    <rect x="69" y="28" width="111" height="37" rx="5" fill="#7299c5" fillOpacity=".14" stroke="#7299c5"/>
    <rect x="218" y="28" width="111" height="37" rx="5" fill="#7299c5" fillOpacity=".14" stroke="#7299c5"/>
    <rect x="69" y="119" width="111" height="37" rx="5" fill="#26966b" fillOpacity=".12" stroke="#26966b"/>
    <rect x="218" y="119" width="111" height="37" rx="5" fill="#26966b" fillOpacity=".12" stroke="#26966b"/>
    <g fontSize="11" fill="currentColor" textAnchor="middle">
      <text x="124" y="17">Winrate</text>
      <text x="273" y="17">Pts/round</text>
      <text x="124" y="51">TS 胜率</text>
      <text x="273" y="51">TS 积分</text>
      <text x="124" y="142">CLI 胜率</text>
      <text x="273" y="142">CLI 积分</text>
      <text x="31" y="51">TS</text>
      <text x="31" y="142">CLI</text>
    </g>
    <g fill="none" stroke="#26966b" strokeWidth="1.5">
      <path d="M124 68V115 M120 73L124 68L128 73 M120 110L124 115L128 110"/>
      <path d="M273 68V115 M269 73L273 68L277 73 M269 110L273 115L277 110"/>
    </g>
    <g fill="none" stroke="#d18b38" strokeDasharray="3 2" strokeWidth="1.4">
      <path d="M182 46H215 M186 42L182 46L186 50 M211 42L215 46L211 50"/>
      <path d="M182 137H215 M186 133L182 137L186 141 M211 133L215 137L211 141"/>
    </g>
    <rect x="134" y="81" width="127" height="21" rx="3" fill="#26966b" fillOpacity=".1"/>
    <text x="197" y="95" fill="#26966b" fontSize="10.5" textAnchor="middle">纵向：Harness gap</text>
    <text x="198" y="178" fill="#d18b38" fontSize="10.5" textAnchor="middle">横向：Metric gap</text>
  </svg>
  <caption>固定相同权重、程序、对手、种子、边序和终局规则后，才允许纵向比较。</caption>
</card>

正式定义：

\[
Gap_{\mathrm{harness},m}
=M_{TS,m}-M_{CLI,m}
\]

而同一 harness 内部不同指标的差异属于 `metric_gap` 或 `scoring_semantics_gap`，不能单独证明模拟器或运行时存在差异。

### 3.4 建议直接替换的最终条款

以下文案可以直接交给执行 agent，不需要重新设计整个 P0-CAL。

```text
P0-CAL-METRIC-CONTRACT v1.1

1. 首先核验并冻结官方逐局计分规则、
   W/D/L/BL 终局映射、timeout 语义、
   finished 字段语义及有效局分母。
   未核实前 status=METRIC_CONTRACT_PENDING，
   禁止登记跨 harness 一致性 PASS。

2. 固定 program、move、sense、opponent、
   seeds、rounds、side order 及终局规则；
   按配置×对手分别输出 TS 与 CLI 的：
   winrate、pts_per_round、finished_fraction。

3. winrate 使用保留全部有效终局的分母。
   官方 D/BL 映射必须有来源依据，
   禁止遗漏或重复计入有效终局。

4. winrate 与 finished_fraction 的绝对容差
   各为 0.05；若确认官方积分区间为 [0,1]，
   pts_per_round 绝对容差为 0.05 pts/round。
   如非 [0,1]，须在查看评测结果前
   另行冻结积分容差。

5. 逐场终局一致率 ≥95%，继承原 L0/L1/L2
   一致性及未解释差异不得放行纪律。

6. 同一指标跨 harness 差异登记为
   harness_gap；
   同一 harness 跨指标差异登记为
   metric_gap，不单独作为运行时偏差证据。

7. 缺失逐局结果、计分映射未知、
   分母不完整或配对不完整，
   均不得判定一致性通过。

8. 若证实 winrate 与 pts_per_round
   在官方规则下数学等价，
   可同时披露但不得作为两项独立证据。
```

---

## 四、对 R2 根因判断的影响

这次勘误虽然没有改变 R2 的竞技失败结论，但确实改变了后续诊断的证据基础。

| 既有结论 | 本轮处置 |
|---|---|
| R2 指定奖励配方未达竞技门槛 | PRESERVED |
| R2 不构成整个奖励层否证 | PRESERVED |
| warm 与终档必须分别诊断 | PRESERVED |
| 训练后期出现运动输出明显下降 | PRESERVED，仍限已报告证据 |
| TS 与 CLI 大体一致 | **RETRACTED** |
| 运行时差异不是主要原因 | NOT ESTABLISHED |
| TS 与 CLI 存在显著运行时差异 | NOT ESTABLISHED |
| P0-CAL 必须先统一度量合同 | CONFIRMED |

特别值得注意的是，TS easy 报告值为 0.656 pts/round，而 CLI easy 为 0.234 winrate。若未来证实积分与胜率等价，两者仍有约 42.2pp 的表观差异。

这将是值得优先排查的现象，但在种子、对手版本、权重身份、运行程序及计分方式没有严格匹配前，**不得把 42.2pp 登记为已经确认的 harness gap。**

---

## 五、最终残留与下一轮边界

<card gap={3}>
  <row align="center">
    <title size="md">v3.2 最小整改范围</title>
    <spacer/>
    <badge color="warning">2 项</badge>
  </row>
  <box gap={1}>
    <text weight="medium">P1-V3.1-01 · 闭包回执真实性</text>
    <caption>原 P1-V3-01 唯一剩余部分</caption>
    已确定区间继续保留。未分配集合与未核验事实不得登记为 PASS。允许采用设计冻结与执行准入分离的状态合同。
  </box>
  <divider/>
  <box gap={1}>
    <text weight="medium">P1-V3.1-02 · 新增度量合同</text>
    <caption>仅限本次新增 §2</caption>
    明确终局映射、积分单位、finished 语义及 metric_gap 与 harness_gap 的区别。允许将官方语义核实作为 P0-CAL 执行前置条件。
  </box>
  <divider/>
  <row align="center">
    <caption>原有条款重开数量</caption>
    <spacer/>
    **0**
  </row>
  <row align="center">
    <caption>要求新增训练</caption>
    <spacer/>
    **0**
  </row>
  <row align="center">
    <caption>要求新增官方 CLI 调用</caption>
    <spacer/>
    **0**
  </row>
</card>

下一轮不要求提交完整设计全文。只需提交上述两处修订及其他条款不变声明。

---

## 六、机器可读终裁

```json
{
  "review_id": "RLR3-PLAN-v3.1",
  "review_sequence": 4,
  "review_protocol": "TARGETED_DELTA_REVIEW",
  "review_scope": [
    "P1-V3-01",
    "NEW_P0_CAL_METRIC_CONTRACT",
    "PRESERVATION_CHECK"
  ],
  "verdict": "REVISE",
  "architecture": "APPROVED",
  "prereg_freeze": "NOT_APPROVED",
  "independent_execution": false,
  "repository_verified": false,
  "submission_json_verified": false,
  "independent_arithmetic_check": true,
  "previously_closed_items_preserved": 11,
  "previously_closed_items_reopened": 0,
  "p0_count": 0,
  "residual_existing_p1_count": 1,
  "new_delta_p1_count": 1,
  "total_open_p1_count": 2,
  "seed_review": {
    "screen": [100, 115],
    "confirm": [116, 179],
    "holdout": [216, 343],
    "historical": [[0, 71], [200, 215]],
    "screen_n": 16,
    "confirm_n": 64,
    "holdout_n": 128,
    "formal_total": 208,
    "historical_total": 88,
    "formal_interval_arithmetic": "PASS",
    "known_historical_intersection": 0,
    "previous_holdout_conflict": "RESOLVED",
    "candidate_lifecycle": "APPROVED",
    "diagnostic_formal_intersection": null,
    "calibration_formal_intersection": null,
    "scenario_expansion_full_scope": "UNVERIFIED",
    "complete_closure": "PENDING"
  },
  "metric_review": {
    "historical_comparability_claim": "RETRACTED",
    "retraction_approved": true,
    "ts_reported_metric": "PTS_PER_ROUND",
    "cli_reported_metric": "WINRATE",
    "ts_reported_wdl": [25, 4, 67],
    "ts_reported_rounds": 96,
    "computed_wins_per_round": 0.2604166667,
    "computed_half_draw_score": 0.28125,
    "metric_equivalence": "NOT_ESTABLISHED",
    "terminal_category_mapping": "PENDING",
    "runtime_gap": "NOT_ESTABLISHED",
    "metric_contract": "REVISE"
  },
  "residual_p1": [
    {
      "id": "P1-V3.1-01",
      "parent": "P1-V3-01",
      "title": "PREMATURE_SEED_CLOSURE_ASSERTION",
      "minimum_closure": [
        "DISTINGUISH_UNASSIGNED_FROM_VERIFIED_EMPTY",
        "REMOVE_PREMATURE_CLOSURE_PASS",
        "REQUIRE_FULL_CLOSURE_BEFORE_FORMAL_SCREEN"
      ],
      "design_execution_split_allowed": true
    },
    {
      "id": "P1-V3.1-02",
      "parent": "NEW_METRIC_CONTRACT_DELTA",
      "title": "METRIC_AND_TERMINAL_SEMANTICS",
      "minimum_closure": [
        "FREEZE_TERMINAL_MAPPING_REQUIREMENT",
        "DEFINE_METRIC_SPECIFIC_TOLERANCES",
        "DEFINE_FINISHED_SEMANTICS_REQUIREMENT",
        "DISTINGUISH_METRIC_GAP_FROM_HARNESS_GAP"
      ],
      "official_semantics_check_deferrable_to_p0_cal": true
    }
  ],
  "additional_training_required_for_plan_freeze": false,
  "additional_cli_runs_required_for_plan_freeze": false,
  "training_authorized": false,
  "cli_calibration_authorized": false,
  "offline_screen_certified": false,
  "bulk_external_reporting_authorized": false,
  "official_submit_authorized": false,
  "next_candidate": "RLR3-PLAN-v3.2",
  "next_review_scope": "TWO_RESIDUAL_P1_ONLY",
  "reopen_other_items": false
}
```

## 七、最终拍板

**下一投应当是设计冻结收口轮，而不是第五轮架构设计。**

建议采用方式 B，将设计合同冻结与执行证据准入彻底分开。PREREG 的职责是提前规定如何验证、如何判定、如何停机，而不是要求尚未开展的实验提前产生 PASS 结果。

只要 v3.2 如实表达尚未发生的验证状态，并补齐新增度量合同的判定语义，即满足本轮规定的设计冻结关闭条件。届时无需以新增 CLI 实测、训练成绩或官方提交作为批准 PREREG 的前提。