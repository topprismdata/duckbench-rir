# DuckBench Sumo · H-E 第 2 轮补审裁决（R2b）

<card gap={3}>
  <row align="center">
    <badge color="warning">NEEDS_REVISION</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R2b</caption>
  </row>
  <title size="xl">实验设计原则认可，合同仍需定点修正</title>
  <grid columns={3}>
    <grid-item>
      <caption>整改条件</caption>
      <title size="2xl">7</title>
    </grid-item>
    <grid-item>
      <caption>已关闭</caption>
      <title size="2xl" color="success">3</title>
    </grid-item>
    <grid-item>
      <caption>未关闭</caption>
      <title size="2xl" color="danger">4</title>
    </grid-item>
  </grid>
  <box direction="row" height={9} radius="full" clip gap={0}>
    <box background="#32966A" width="42.86%"/>
    <box background="#CE6258" width="57.14%"/>
  </box>
  <divider/>
  <row>
    <text>研究方向</text>
    <spacer/>
    **APPROVED**
  </row>
  <row>
    <text>路线 A2（等墙钟）</text>
    <spacer/>
    **APPROVED**
  </row>
  <row>
    <text>R2 文档门</text>
    <spacer/>
    **NOT_PASSED**
  </row>
  <row>
    <text>1 min 受限冒烟</text>
    <spacer/>
    <text color="success" weight="medium">APPROVED_WITH_LIMITATIONS</text>
  </row>
  <row>
    <text>120 min 正式训练</text>
    <spacer/>
    **NOT_AUTHORIZED**
  </row>
  <row>
    <text>Entry 替换</text>
    <spacer/>
    **NOT_AUTHORIZED**
  </row>
</card>

本轮与上一轮的区别在于：**已经不需要重新设计实验，剩余问题主要是新旧合同字段并存、评分不变量冲突，以及数据闭合证据未完整呈现。**

我允许受限冒烟先行，以免文档整改阻塞独立的导出技术核验。但不因此提前通过 R2，也不开放正式训练。

**审查边界：**本次基于你提供的 PLAN、四份 JSON 合同和 rated_summary 核心内容进行独立文本交叉检查及算术复核。没有实际取得评分器源码、27 项测试原始日志、训练仓库或原始比赛记录。因此，脚本执行结果属于提交方报告，不冒充评审方独立实跑结果。

---

## 一、R2-01 至 R2-07 逐项裁决

| 编号 | 裁决 | 核心理由 |
|---|---|---|
| R2-01 历史暴露 | <badge color="success">CLOSED</badge> | 新门禁池与已登记暴露集合无交集，FINAL 单次消费纪律成立；检查器输出措辞需修正。 |
| R2-02 路线混淆源 | <badge color="danger">NOT_CLOSED</badge> | 新条款正确，但旧 `route_rationale`、`train_seed` 等字段未同步更新。 |
| R2-03 研究与部署分离 | <badge color="danger">NOT_CLOSED</badge> | 已建立直接研究判据，但旧 `causal_claim_limit` 仍明确保留被否决的推断。 |
| R2-04 G5 与 Δd | <badge color="success">CLOSED</badge> | G5 算法符合上轮处方；诊断替代放行路径已从合同删除。 |
| R2-05 FINAL | <badge color="success">CLOSED</badge> | 表 A 的关键硬条件完整落实，H2H 阈值及分面板保护正确。 |
| R2-06 半点与解析 | <badge color="danger">NOT_CLOSED</badge> | 分母已正确，但官方 invalid 独立分桶与 JSON 计数不变量矛盾。 |
| R2-07 原始数据闭合 | <badge color="danger">NOT_CLOSED</badge> | scrooge 定位及汇总算术通过，但唯一性和逐场积分闭合证据仍未实际列出。 |

这里的 NOT_CLOSED 并不意味着此前整改全部无效。以下明确区分已经接受、不再要求重复整改的部分，以及仍需修改的具体字段。

---

## 二、R2-01：历史暴露与 FINAL 消费纪律

**裁决：CLOSED，附非阻断性文字更正。**

### 2.1 集合独立复算

根据提交的 roster：

\[
H_{\mathrm{sumo}}=[8,63]\cup[100,131]
\]

加入保守跨挑战区间后：

\[
H_{\mathrm{conservative}}
=[8,71]\cup[100,131]
\]

总计：

\[
64+32=96
\]

<card gap={2}>
  <title>R2b 种子池隔离复核</title>
  <svg viewBox="0 0 340 219" width="100%">
    {#each [0,50,100,150,200,250] as n}
      <line x1={12+n*1.17} y1="17" x2={12+n*1.17} y2="197" stroke="currentColor" strokeOpacity=".09"/>
      <text x={12+n*1.17} y="211" textAnchor="middle" fontSize="9" fill="currentColor">{n}</text>
    {/each}
    {#each [{y:8,t:"历史保守暴露 · 96",a:8,b:71,c:"#969FAA"},{y:47,t:"DEV · 100–131",a:100,b:131,c:"#C49643"},{y:86,t:"SELECTION · 132–167",a:132,b:167,c:"#368C79"},{y:125,t:"gpu-rush · 200–223",a:200,b:223,c:"#959FAE"},{y:164,t:"FINAL · 232–263",a:232,b:263,c:"#487DBB"}] as s}
      <text x="12" y={s.y+9} fill="currentColor" fontSize="10.5">{s.t}</text>
      <rect x="12" y={s.y+15} width="309" height="12" rx="3" fill="currentColor" fillOpacity=".045"/>
      <rect x={12+s.a*1.17} y={s.y+15} width={(s.b-s.a+1)*1.17} height="12" rx="2" fill={s.c}/>
    {/each}
    <rect x={12+100*1.17} y="23" width={32*1.17} height="12" rx="2" fill="#969FAA"/>
  </svg>
  <grid columns={2}>
    <grid-item>
      <caption>SELECTION 与历史暴露交集</caption>
      <title size="xl" color="success">0 / 36</title>
    </grid-item>
    <grid-item>
      <caption>FINAL 与历史暴露交集</caption>
      <title size="xl" color="success">0 / 32</title>
    </grid-item>
  </grid>
  <caption>基于已提交历史名册计算，不等于独立验证整个仓库不存在其他历史暴露。</caption>
</card>

| 检查 | 复算结果 |
|---|---:|
| DEV ∩ SELECTION | 0 |
| DEV ∩ FINAL | 0 |
| SELECTION ∩ FINAL | 0 |
| SELECTION ∩ 历史保守暴露 | 0 |
| FINAL ∩ 历史保守暴露 | 0 |
| DEV ∩ 历史保守暴露 | 32，预期行为 |

原 R2 的 64–71 污染问题已经解除，200–223 的跨挑战归属问题也不再影响当前 FINAL。

### 2.2 检查器输出措辞有误

当前输出：

```text
EXCLUDED covers 96 conservative-exposed seeds;
all pools disjoint from roster unions
```

这两句话严格而言都不正确。

EXCLUDED=8–71 只有 64 个 seed，96 是历史保守暴露并集。DEV 与历史暴露并集交集为 32，并非所有池都与历史集合互斥。

建议输出改为：

```text
OK: DEV=32 SELECTION=36 FINAL=32
EXCLUDED=64
CONSERVATIVE_EXPOSURE_UNION=96
DEV_DECLARED_EXPOSED=32
SELECTION_HISTORY_INTERSECTION=0
FINAL_HISTORY_INTERSECTION=0
ACTIVE_POOL_PAIRWISE_INTERSECTION=0
```

本项不阻断关闭，因为当前已提交集合可以直接独立复算，且问题不影响新门禁池的实际边界。

另外，7000–7001 成功只能证明这些高索引可执行，不能证明索引数学意义上无上界。删除“无上界”即可。

### 2.3 FINAL 状态机

接受以下生命周期：

```text
UNOPENED → LOCKED → RUNNING
                       ├── PASS
                       ├── FAIL
                       └── INVALID
```

R3/R4 应验证实际 guard，而不只是验证状态名。

特别是冻结任务键应至少包含：

```text
export_sha256
opponent_identity
panel
seed
side
```

仅以 `seed × side` 作为整个 FINAL 任务的唯一键是不够的，因为 camper、hard、H2H 以及 ba60 基线会重复使用相同 seed × side。

这是实现验收要求，不重新打开本轮集合设计问题。

---

## 三、R2-02：新规则已经正确，但旧字段未清理

**裁决：NOT_CLOSED。**

我接受以下设计决定：A2 等墙钟、两臂各 60 分钟、同整数 seed、不声称随机流完全一致、训练步数如实披露、MLX 漂移失效、正式启动前冻结 seed。

阻断原因来自 `experiment_contract.json` 自身。

### 3.1 `route_rationale` 仍然保留训练方差推断

旧字段原文：

> measures the recipe's own seed variance (ba60 may be a favourable draw)

而新增 `ctrl_role` 明确写道：

> CTRL-vs-ba60 differences are NOT seed-variance estimates

两者直接冲突。

不能把新增字段视作自动覆盖旧字段，除非存在明确的合同优先级与废弃机制。这里没有必要引入额外的优先级系统，直接删除旧语义即可。

### 3.2 S1 冻结时间仍有两种描述

`arms[0].train_seed`：

```text
registered in run_record.json before first checkpoint
```

`seed_freeze_timing`：

```text
BEFORE the first training process starts
```

后者是正确义务。前者虽然可能在实际执行中也满足，但单独作为准入条件明显更宽松，仍然允许启动后才登记。

### 3.3 后端回退合同应只保留一个权威判据

`fixed_environment.device` 描述回退后记录并披露，新增 `backend_freeze` 规定回退直接失效。

目前可以理解为后者补充前者，但为避免实现者只读取设备配置，建议在原字段直接指定：

```json
{
  "required_backend": "MLX",
  "backend_fallback_verdict": "INVALID_BACKEND_DRIFT",
  "automatic_retry": false,
  "automatic_budget_extension": false
}
```

同 seed 的表述也建议进一步收紧为“两个训练进程以同一整数 seed 初始化”，而不是保证初始化抽样结果完全相同。不同宿主若产生不同网络结构或初始化调用顺序，后者仍需要验证。

**关闭条件：**修改原字段，而不是继续在 JSON 尾部叠加纠正说明。不要求新增任何正式训练试验。

---

## 四、R2-03：研究判据已建立，但旧因果结论仍在生效

**裁决：NOT_CLOSED。**

这是本轮最重要的剩余合同问题。

### 4.1 新研究规则本身通过

我接受：

| 研究输出 | 冻结判据 |
|---|---|
| NON_INFERIOR | 两个面板得分不降、摔倒率不升、timeout 负率不升 |
| IMPROVED | 满足上述条件且 camper hp 严格提高 |
| MIXED_OR_DEGRADED | 未满足完整非退化条件 |

该规则回答固定预算下，两套完整训练配方在本地有限面板上的相对表现。

它不证明总体统计非劣效，不证明真实榜单一定改善，也不证明接触控制机制是唯一原因。这些边界现在是合理的。

### 4.2 原 `causal_claim_limit` 未删除错误结论

当前合同仍然明确规定：

> If both arms pass the gates, the supported claims are: (1) the raw-host recipe under these fixed conditions is at least non-inferior to the walk-stand recipe; (2) engineering deployment is justified.

这正是上轮已经用数值反例否决的逻辑。

新增的 `research_vs_deployment.independence` 又明确否认这一推论。

因此同一份合同仍可导出两种相反研究结论。

<box border radius="lg" padding={3} gap={2}>
  <svg viewBox="0 0 330 170" width="100%">
    <rect x="65" y="5" width="200" height="33" rx="6" fill="#8B97A7" fillOpacity=".12" stroke="#8B97A7"/>
    <text x="165" y="26" fontSize="11" textAnchor="middle" fill="currentColor">CTRL 与 R1 均通过 G1–G5</text>
    <path d="M165 38 V53 H81 V70 M165 53 H249 V70" fill="none" stroke="#9098A4" strokeWidth="1.3"/>
    <rect x="5" y="70" width="152" height="87" rx="7" fill="#CC5D52" fillOpacity=".07" stroke="#CC5D52"/>
    <rect x="173" y="70" width="152" height="87" rx="7" fill="#31966C" fillOpacity=".07" stroke="#31966C"/>
    <text x="81" y="89" textAnchor="middle" fontSize="10" fill="#C9564B" fontWeight="600">旧 causal_claim_limit</text>
    <text x="81" y="112" textAnchor="middle" fontSize="11" fill="currentColor">直接推出 R1 ≥ CTRL</text>
    <text x="81" y="136" textAnchor="middle" fontSize="11" fill="#C9564B">错误推断</text>
    <text x="249" y="89" textAnchor="middle" fontSize="10" fill="#31966C" fontWeight="600">新 research 合同</text>
    <text x="249" y="112" textAnchor="middle" fontSize="11" fill="currentColor">必须直接配对比较</text>
    <text x="249" y="136" textAnchor="middle" fontSize="11" fill="#31966C">正确推断</text>
  </svg>
  <caption>两个字段存在实质性语义冲突，不能依靠阅读顺序决定研究结论。</caption>
</box>

### 4.3 部署资格还有一个新的歧义

新增 `research_vs_deployment.independence` 使用了：

```text
both CTRL and R1 must clear G1-G5 to be deployable
```

这可能被实现为两个臂必须同时通过，才能允许其中一个部署。

但其余合同定义的是每个臂独立获得资格。

应明确采用以下唯一真值表：

| CTRL 合格 | R1 合格 | SELECTION 选择结果 |
|---|---|---|
| 否 | 否 | 不提交 |
| 是 | 否 | CTRL |
| 否 | 是 | R1 |
| 是 | 是 | 冻结字典序比较 |
| 是 | 是且完全同分 | 不提交 |

这里的每臂合格都要求自身 final 与 TS-best 全绿。只有选定臂的 final checkpoint 可以进入 G-F。

建议将研究判据显式写成有优先级的枚举，避免 IMPROVED 同时命中 NON_INFERIOR：

```python
if not valid_research_pair:
    return "NOT_EVALUABLE"

if non_inferior and camper_hp_r1 > camper_hp_ctrl:
    return "IMPROVED"

if non_inferior:
    return "NON_INFERIOR"

return "MIXED_OR_DEGRADED"
```

其中 `NOT_EVALUABLE` 必须覆盖 CTRL 或 R1 因后端漂移、数据损坏等原因导致配对无效的情况，而不能自动解释为 raw 方案退化。

---

## 五、R2-04：G5 与 Δd 解耦通过

**裁决：CLOSED。**

本次 G5 算法已正确落实上轮建议，且未见旧的 Δd 替代放行条款。

### 5.1 算法优先级复核

| 优先级 | 条件 | 返回值 |
|---|---|---|
| 1 | 面板配对无效 | INVALID |
| 2 | 候选 timeout 负轮更多 | FAIL |
| 3 | 任一方 timeout 样本不足 10 | INCONCLUSIVE |
| 4 | 候选 timeout 条件积分率更低 | FAIL |
| 5 | 其余 | PASS |

候选与基线的 timeout 条件积分率比较使用整数交叉相乘，避免浮点阈值问题，正确。

### 5.2 对 12/0 与 12/8 测试结果的限定

你报告这两个测试得到 FAIL，和当前算法并不矛盾。

但要注意，**12/0 或 12/8 这两个样本数本身不足以推出 FAIL**。必须同时满足候选 timeout 负轮数大于基线。

例如：

| 候选/基线 timeout 数 | 候选/基线 timeout 负轮 | 应得结果 |
|---|---|---|
| 12 / 0 | 1 / 0 | FAIL |
| 12 / 0 | 0 / 0 | INCONCLUSIVE |
| 12 / 8 | 3 / 2 | FAIL |
| 12 / 8 | 1 / 2 | INCONCLUSIVE |
| 9 / 9 | 0 / 0 | INCONCLUSIVE |

两类非绿结果都不能进入部署，但对失败原因归档有不同意义。R3 实现评审请同时覆盖这些对照。

### 5.3 Δd 纯诊断

接受以下合同：

\[
D=\operatorname{median}_{i\in P}
\left[
(d_{\mathrm{self}}-d_{\mathrm{opp}})_{R,i}
-
(d_{\mathrm{self}}-d_{\mathrm{opp}})_{B,i}
\right]
\]

其中 \(P\) 只包含相同 seed × side 下双方均 timeout 的配对轮。

- 配对数不足 10：NOT_EVALUABLE。
- 轨迹缺失或一致性检查失败：NOT_EVALUABLE。
- 不影响 G5。
- 禁止事后替换 P1 指标。

真实 run 自配对 19 对、中位数为零符合预期，但这只是必要的恒等性检查，不能单独证明 side 映射、符号方向以及非零差值计算正确。

R3 再增加非对称已知答案测试即可，本轮不因此阻断。

---

## 六、R2-05：FINAL 验收合同通过

**裁决：CLOSED。**

本轮采用的表 A 是我上一轮给出的可接受备选方案之一，不要求重新改回 100/108/71。

| G-F 条件 | 本轮合同 | 裁决 |
|---|---|---|
| camper hp | ≥ 同批 ba60 | PASS |
| hard hp | ≥ 同批 ba60 | PASS |
| H2H | ≥64/128 | PASS |
| camper falls | ≤ 同批 ba60 | PASS |
| hard falls | ≤ 同批 ba60 | PASS |
| G5 camper | 完整执行 | PASS |
| G5 hard | 完整执行 | PASS |
| red_zone | 两面板分别不升 | PASS |
| 数据完整性 | 缺失或重复拒绝 | PASS |
| 非确定结果 | 不提交 | PASS |
| 换臂重测 | 禁止 | PASS |

特别确认，64 hp 对应 64 轮满分 128 hp 的 0.50，计算正确。

SELECTION 验收工程改善目标，FINAL 验收未使用面板上的非退化，这是两道不同功能的关卡。该设计可以冻结，不再重复讨论阈值。

---

## 七、R2-06：发现官方 invalid 的计数合同冲突

**裁决：NOT_CLOSED。**

半点分母问题已经修复，以下三项均正确：

\[
\mathrm{pts}=\frac{hp}{2N_{\mathrm{round}}}
=\frac{hp}{4N_{\mathrm{seed}}}
\]

\[
hp=2W+D
\]

\[
0\le hp\le2N_{\mathrm{round}}
\]

但计数不变量存在直接反例。

PLAN-r2b 写的是：

```python
w + l + d + inv == rounds
```

`gate_contract.scoring_semantics_frozen.invariants_enforced_by_parser` 写的是：

```python
wins + draws + losses == rounds
```

与此同时，`invalid_vs_parse_anomaly` 明确要求 official invalid 独立分桶并计入 rounds。

### 反例：一个有效的 72 轮面板

设：

| 结果 | 轮数 |
|---|---:|
| W | 55 |
| D | 4 |
| L | 12 |
| 官方 invalid | 1 |
| 总计 | 72 |

半点：

\[
hp=2\times55+4=114
\]

归一化得分：

\[
114/144=0.791667
\]

按照 PLAN：

\[
55+4+12+1=72
\]

成立。

按照 JSON：

\[
55+4+12=71\ne72
\]

不成立。

因此目前同一个合法输入可能被一个实现接受，却被另一个严格读取 JSON 的实现拒绝。

### 最小整改

统一为互斥结果桶：

```json
{
  "outcome_buckets": [
    "WIN",
    "DRAW",
    "LOSS",
    "OFFICIAL_INVALID"
  ],
  "invariants": [
    "rounds == 2 * seed_count",
    "wins + draws + losses + official_invalid == rounds",
    "hp == 2 * wins + draws",
    "0 <= hp <= 2 * rounds"
  ],
  "parse_anomaly_verdict": "INVALID"
}
```

同时保留“官方判定结果”和“解析异常”之间的分离。

建议增加两项回归控制：一个包含单条官方 invalid 的完整面板，以及一个用未知 reason 伪装成 invalid 的损坏面板。前者应按经核实的官方规则计分，后者必须整面板 INVALID。

官方 invalid 是否确实对双方均记零分，目前我未取得独立官方输出加以核验，R3 应以真实示例或明确的 CLI 合同确认，不能单凭双方约定认定是官方事实。

---

## 八、R2-07：scrooge 定位正确，但证据仍缺一层

**裁决：NOT_CLOSED；算术与差异定位子项 PASS。**

### 8.1 逐对手独立加总

我重新加总了这次实际提供的九个对手条目。

| 对手 | 场次 | W-L-D | 轮数 | 我方摔倒 | 对方摔倒 |
|---|---:|---:|---:|---:|---:|
| motherducker | 20 | 4-14-2 | 120 | 94 | 16 |
| emillio | 11 | 4-5-2 | 66 | 41 | 75 |
| deepsolution-robotics | 6 | 3-2-1 | 36 | 9 | 17 |
| shpq | 5 | 0-3-2 | 30 | 16 | 28 |
| rosclaw | 3 | 0-3-0 | 18 | 8 | 6 |
| quacker-yyc | 2 | 0-2-0 | 12 | 4 | 1 |
| lenant | 1 | 0-1-0 | 6 | 1 | 2 |
| **scrooge** | **1** | **1-0-0** | **6** | **0** | **3** |
| romashio | 1 | 0-1-0 | 6 | 6 | 4 |
| **合计** | **50** | **12-31-7** | **300** | **179** | **152** |

全部与 closure 字段一致。

scrooge 的一场胜、六轮、五胜一负且只有一个 timeout 负轮，与 R1 手工表缺失特征完全相符。

两层事实已经正确区分：原报告漏排一行，不再据此推定原始 API 数据必然缺失一场。

### 8.2 尚未呈现的证据

本轮正文说五项 checks 全 true，但实际提供的 `rated_summary.json (core)` 只有四个：

```json
{
  "matches_50": true,
  "rounds_300": true,
  "round_WLD_114_160_26": true,
  "match_WLD_12_31_7": true
}
```

并没有呈现：

- 唯一 match ID 数量；
- 唯一轮次复合键数量；
- 每场严格六轮；
- 逐场 points 与累加积分不一致的场数。

这不是算术细节。即使总行数等于 300，仍可能存在重复一轮同时遗漏另一轮的问题。

下轮无需提交全部原始 API 响应，只需提供生成器实际输出的闭合证据，最低结构如下：

```json
{
  "unique_match_ids": 50,
  "duplicate_match_ids": 0,
  "unique_round_keys": 300,
  "duplicate_round_keys": 0,
  "matches_with_non_six_rounds": 0,
  "match_points_mismatches": 0
}
```

以上是验收期望值示例，不是我已经独立测得的结果。请由原始数据生成器输出，不要把模板手工填写为实测证据。

---

## 九、附带发现：1328 轮预算仍有旧字段残留

本项不新增研究设计阻断条件，但应与本轮合同清理一并完成。

PLAN 报告 1328 轮正确，然而 `experiment_contract.budget.panel_rounds_estimate.final_pool` 仍写 FINAL 384 轮，包含已删除的 ba60 self-play。

实际应为：

<card gap={3}>
  <caption>正式门禁模拟总量</caption>
  <title size="2xl" tabularNums={true}>1,328 轮</title>
  <box direction="row" height={24} radius="md" clip gap={0}>
    {#each [{v:864,c:"#477EB8"},{v:144,c:"#8CAFD3"},{v:192,c:"#409A7C"},{v:128,c:"#94BFAE"}] as s}
      <box background={s.c} width={`${s.v/1328*100}%`}/>
    {/each}
  </box>
  {#each [{n:"SELECTION · 4 个候选导出",v:864,c:"#477EB8"},{n:"SELECTION · ba60 双面板",v:144,c:"#8CAFD3"},{n:"FINAL · 选定候选三面板",v:192,c:"#409A7C"},{n:"FINAL · ba60 双面板",v:128,c:"#94BFAE"}] as s}
    <row align="center">
      <box size="10px" radius="sm" background={s.c}/>
      <text size="sm">{s.n}</text>
      <spacer/>
      **{s.v}**
    </row>
  {/each}
  <divider/>
  <row>
    <caption>按 32 轮 / 17.7 s 的报告吞吐量</caption>
    <spacer/>
    **纯模拟约 12.24 min**
  </row>
</card>

当前合同字段实际加总为：

\[
864+144+384=1392
\]

应将 FINAL 修为 320，而不是 384。

另外，若确实为 38 次调用、每次启动开销 20–40 **秒**，则理论模拟加启动时间为约 24.9–37.6 分钟，而非 33.5–53.5 分钟。

45–70 分钟作为保守总预算可以继续保留，但应明确额外余量包含导出、轨迹解析、I/O 和校验，不要把它写成直接由现有吞吐量推导的结果。

---

## 十、受限冒烟申请正式裁决

<card gap={3}>
  <row align="center">
    <badge color="success">APPROVED_WITH_LIMITATIONS</badge>
    <spacer/>
    <caption>SMOKE-01</caption>
  </row>
  <title size="lg">批准一次 raw 导出兼容性冒烟</title>
  <grid columns={3}>
    <grid-item>
      <caption>训练预算</caption>
      <title size="xl">1 min</title>
    </grid-item>
    <grid-item>
      <caption>允许 seed</caption>
      <title size="xl">0–7</title>
    </grid-item>
    <grid-item>
      <caption>允许启动</caption>
      <title size="xl">1 次</title>
    </grid-item>
  </grid>
  <divider/>
  <text size="sm">唯一目标：验证 raw 宿主的训练、导出、重载和 command feed 技术链路。不得产生正式实验结论。</text>
</card>

**本评审批准该受限技术例外。** 如果项目另有独立 Owner 授权要求，仍须满足该要求；本裁决不替代 Owner 的不可逆部署决策。

### 10.1 授权白名单

| 项目 | 授权范围 |
|---|---|
| Label | `sumo-r1-smoke` |
| 宿主 | raw |
| 训练参数 | `--minutes 1` |
| 启动次数 | 最多一次 |
| 后端 | MLX |
| 可用 seed | 0–7 |
| DEV 100–131 | 禁止 |
| SELECTION 132–167 | 禁止 |
| FINAL 232–263 | 禁止 |
| 历史 EXCLUDED 8–71 | 禁止 |
| 梯度更新 | 仅此次受限冒烟允许 |
| checkpoint 复用 | 禁止 |
| 正式训练 warm start | 禁止 |
| 排名提交 | 禁止 |

特别注意：如果 `raw_host.py` 默认继承 `TS_EVAL=100-131`，必须在正式启动冒烟前显式关闭该评估或覆盖为独立的 0–7。不能只修改训练 `--seed` 就认为已经满足隔离。

如果 0–7 只能约束模拟评估 seed，而无法约束训练内部抽样，应在启动前明确两类 seed 的含义和实际可控边界；不得将无法验证的隔离写成已保证。

### 10.2 允许的实际工作

本次冒烟允许完成模型构建、有限梯度更新、raw move 导出、submission 序列化、重新加载、池外本地模拟及接口一致性校验。

R3 应提供以下证据：

| 工件 | 核验内容 |
|---|---|
| smoke 配置及哈希 | 相对正式 R1 仅存在登记的冒烟隔离差异 |
| 实际启动命令 | label、时限、seed、后端 |
| train.log | 实际训练时长、步数、无后端漂移 |
| node-moves.json | raw 绑定及 move 身份 |
| submission.json | 导出 move 完整性 |
| 重载绑定表 | 节点、引用、权重及宿主一致 |
| command feed trace | TS 端与正式模拟器接口语义一致 |
| 工件隔离记录 | 不进入正式训练初始化或部署候选目录 |

失败后不得自动再次进行有梯度训练。允许继续检查本次已经生成的文件，以及在 0–7 范围内进行不产生新训练更新的确定性加载与接口检查。

不得利用 smoke 比赛表现调整奖励、超参数、节点路由、训练对手权重或正式 checkpoint 策略。冒烟成绩不进入任何正式门禁。

---

## 十一、R2c 最低补件清单

本轮不要求重写 PLAN，不要求扩充实验，不要求新增对手，也不要求提供正式训练结果。

| 编号 | 必改内容 | 关闭条件 |
|---|---|---|
| R2b-01 | 清理 `experiment_contract` 中旧 `route_rationale`、`train_seed`、后端描述 | 不再出现训练方差估计或较晚的 seed 冻结条件 |
| R2b-02 | 替换旧 `causal_claim_limit`，明确独立选臂真值表 | 双臂准入不再推出 R1≥CTRL；单臂通过的路径唯一 |
| R2b-03 | 修正 JSON 的 official invalid 计数不变量 | PLAN、gate_contract 和评分器使用同一互斥分桶 |
| R2b-04 | 补交真实唯一性与逐场积分闭合输出 | 唯一比赛、唯一轮次、六轮完整性、积分零差异四类证据齐全 |

同步修正检查器输出和 FINAL=320 的预算字段，不单独新增阻断编号。

下一次可以直接提交修正后的完整 `experiment_contract.json`、`gate_contract.json`、实际 `rated_summary.json` 闭合部分及检查器修正输出。已有 R2-01、R2-04、R2-05 三项不重复打开，除非新提交引入明确回退。

---

## 十二、正式机器可读裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R2b",
  "review_round": 2,
  "required_review_rounds": 5,
  "verdict": "NEEDS_REVISION",
  "document_gate": "NOT_PASSED",
  "research_direction": "APPROVED",
  "route_A2_fixed_wall_clock": "APPROVED",
  "review_scope": "DOCUMENT_CROSS_CHECK_AND_ARITHMETIC",
  "independent_script_execution": false,
  "independent_raw_match_verification": false,
  "closed_conditions": [
    "R2-01",
    "R2-04",
    "R2-05"
  ],
  "not_closed_conditions": [
    "R2-02",
    "R2-03",
    "R2-06",
    "R2-07"
  ],
  "open_conditions": [
    "R2b-01",
    "R2b-02",
    "R2b-03",
    "R2b-04"
  ],
  "restricted_smoke_authorization": {
    "authorization_id": "DUCKBENCH-SUMO-HE-SMOKE-01",
    "verdict": "APPROVED_WITH_LIMITATIONS",
    "label": "sumo-r1-smoke",
    "host": "raw",
    "backend": "MLX",
    "max_training_minutes": 1,
    "max_training_launches": 1,
    "permitted_seed_range": [0, 7],
    "gradient_updates": "SMOKE_ONLY",
    "purpose": "EXPORT_RELOAD_COMMAND_FEED_VERIFICATION",
    "dev_pool_access": false,
    "selection_pool_access": false,
    "final_pool_access": false,
    "excluded_pool_access": false,
    "checkpoint_reuse": false,
    "automatic_retraining": false,
    "hyperparameter_selection": false,
    "deployment_eligibility": false,
    "owner_authority_override": false
  },
  "formal_training_authorization": "NOT_AUTHORIZED",
  "selection_pool_consumption": "NOT_AUTHORIZED",
  "final_holdout_consumption": "NOT_AUTHORIZED",
  "entry_submission_authorization": "NOT_AUTHORIZED",
  "next_gate": "R2c_DOCUMENT_CORRECTION",
  "r3_preparatory_export_verification": "AUTHORIZED_WITHIN_SMOKE_SCOPE"
}
```

**执行意见：可以并行开展 R2c 四项合同修正和已批准的 1 分钟 raw 导出冒烟。** 目前不再需要讨论是否增加训练预算、是否恢复混合臂、是否重新设计 G5 或是否调整 FINAL 阈值。剩余工作的核心是让合同中每一项关键决策只有一个有效语义，避免训练结束后出现两套均可引用、却能导出相反结论的判定依据。