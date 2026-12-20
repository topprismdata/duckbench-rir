# DuckBench Sumo · H-E 第 2/5 轮独立评审

<card gap={3}>
  <row align="center">
    <badge color="danger">NEEDS_REVISION</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R2</caption>
  </row>
  <title size="xl">R2 需补件，暂不进入 R3</title>
  <grid columns={3}>
    <grid-item>
      <caption>整改项</caption>
      <title size="2xl" tabularNums={true}>17</title>
    </grid-item>
    <grid-item>
      <caption>已关闭</caption>
      <title size="2xl" color="success" tabularNums={true}>8</title>
    </grid-item>
    <grid-item>
      <caption>未关闭</caption>
      <title size="2xl" color="danger" tabularNums={true}>9</title>
    </grid-item>
  </grid>
  <box direction="row" height="9px" radius="full" clip={true} gap={0}>
    <box background="#32966A" width="47.06%"/>
    <box background="#CE6258" width="52.94%"/>
  </box>
  <divider/>
  <row>
    <text>研究方向</text>
    <spacer/>
    **APPROVED**
  </row>
  <row>
    <text>实验路线 A</text>
    <spacer/>
    **原则认可**
  </row>
  <row>
    <text>实验合同</text>
    <spacer/>
    **NOT_APPROVED**
  </row>
  <row>
    <text>正式训练授权</text>
    <spacer/>
    **NOT_AUTHORIZED**
  </row>
  <row>
    <text>Entry 提交授权</text>
    <spacer/>
    **NOT_AUTHORIZED**
  </row>
</card>

本轮整改已经解决了第一轮相当一部分研究方向和评分定义问题。尤其是取消 R2 混合臂、增加 CTRL、区分训练开发池与部署复核池，这些方向应当保留。

但我发现了三个可以直接构造反例的合同缺陷：

**第一，SELECTION 存在已知历史暴露，却被登记为零暴露；第二，CTRL 和 R1 同时通过门禁，并不证明 R1 不劣于 CTRL；第三，G5 可以通过一个被明确声明为非门禁的 Δd 诊断获得放行。**

这三个问题均属于训练前必须解决的问题，不能留到训练完成后解释。

**审查证据边界：**我读取并比对了本轮两份上传文本，内容完全相同，实际包含 PLAN-r2 和三份合同全文。未包含 `rated_summary.json`、原始比赛 JSON、评分器、测试脚本及实际运行日志。因此，下文 CLOSED 表示对应文档合同问题已经解决，不代表相关实现及实测结果已获独立验证。

---

## 一、R1-01 至 R1-12 逐项裁决

| 编号 | 裁决 | 独立评审理由 |
|---|---|---|
| R1-01 数据闭合 | <badge color="danger">NOT_CLOSED</badge> | 总表算术正确，但缺少原始生成汇总、逐对手闭合及唯一身份检查证据。 |
| R1-02 43% 口径 | <badge color="success">CLOSED</badge> | 完整终止原因矩阵算术闭合，已纠正 timeout 负轮占比和因果误读。 |
| R1-03 因果识别 | <badge color="success">CLOSED</badge> | 已降格为动机级假设，登记替代解释和几何代理局限，接受无法测量时降级为工程结论。 |
| R1-04 实验对照 | <badge color="danger">NOT_CLOSED</badge> | CTRL 设计成立，但相同 seed、等墙钟、训练后端和宿主效果判定仍存在混淆。 |
| R1-05 混合臂迁移 | <badge color="success">CLOSED</badge> | 混合臂取消，原义务消解。R1 自身导出一致性转入 R3。 |
| R1-06 P1 与 G5 | <badge color="danger">NOT_CLOSED</badge> | Δd 被同时定义为诊断和替代门禁，角色冲突；P1 仍未形成唯一计算合同。 |
| R1-07 timeout 筛选 | <badge color="danger">NOT_CLOSED</badge> | 终止原因筛选已正确，但小样本、基线空集合及配对空集合仍未闭合。 |
| R1-08 留出池纪律 | <badge color="danger">NOT_CLOSED</badge> | SELECTION 与已披露历史池交叠 8 个 seed；FINAL 历史登记互相矛盾。 |
| R1-09 非退化 | <badge color="danger">NOT_CLOSED</badge> | SELECTION 基本修复，但 FINAL 缺少若干关键判据，仍可能放行显著退化候选。 |
| R1-10 计分合同 | <badge color="danger">NOT_CLOSED</badge> | 三个半点阈值正确，但 JSON 内存在两种差一倍的分母公式。 |
| R1-11 checkpoint | <badge color="success">CLOSED</badge> | final、TS-best、并列策略、双 checkpoint 准入及部署优先级已基本明确。 |
| R1-12 camper 代理 | <badge color="success">CLOSED</badge> | 已撤回真实对手等效代理主张，限定为固定压力测试，工程阈值不再外推榜单。 |

**P1：5 项 CLOSED，7 项 NOT_CLOSED。**

R1-03 的关闭仅针对原先把 rated 败因直接解释成接触步态劣势的问题。新的实验因果推断缺陷仍由 R1-04 管理，不重复计数。

R1-12 同理：接受压力测试定位，不代表认可 camper 与 motherducker 的行为等价性。建议将“同批 ba60 配对消除其系统偏差”改为“控制相同测试对手下的比较条件”，配对无法消除代理对真实对手的代表性偏差。

## 二、R1-13 至 R1-17 逐项裁决

| 编号 | 裁决 | 独立评审理由 |
|---|---|---|
| R1-13 速度上限 | <badge color="success">CLOSED</badge> | 已明确为 stock walk 指令范围，不再等同于物理速度或实际推力上限。 |
| R1-14 版本冻结 | <badge color="danger">NOT_CLOSED</badge> | kit/CLI/world 已登记，但允许 MLX 自动切换 rsl_rl CPU，仅披露不足以保证对照有效。 |
| R1-15 seed 冻结 | <badge color="danger">NOT_CLOSED</badge> | PLAN 要求发射前登记，JSON 却允许首次 checkpoint 前登记；S1 仍是占位符。 |
| R1-16 证伪范围 | <badge color="success">CLOSED</badge> | 已限定工程止损边界，不再从有限训练失败推导 raw 机制普遍无效。 |
| R1-17 面板预算 | <badge color="success">CLOSED</badge> | 1464 轮加总正确，已提供吞吐量与启动开销估计；部分基线调用可进一步消除。 |

**P2：3 项 CLOSED，2 项 NOT_CLOSED。**

---

## 三、R2-01：历史 seed 暴露存在明确集合反例

**优先级：P1，阻断性。对应 R1-08。**

### 3.1 SELECTION 零暴露声明不成立

本轮同时声明：

- 历史 Sumo 使用过 40–71；
- SELECTION 为 64–99；
- SELECTION 历史零暴露；
- 8–63 包含 40–71。

最后两项与前两项直接矛盾。

\[
[40,71]\cap[64,99]=[64,71]
\]

<card gap={2}>
  <title>历史暴露与新 SELECTION 交集</title>
  <svg viewBox="0 0 340 170" width="100%">
    {#each [8,24,40,56,64,72,88,100] as n}
      <line x1={12+(n-8)*3.4} y1="24" x2={12+(n-8)*3.4} y2="144" stroke="currentColor" strokeOpacity=".09"/>
      <text x={12+(n-8)*3.4} y="158" fontSize="9" textAnchor="middle" fill="currentColor">{n}</text>
    {/each}
    <text x="12" y="14" fontSize="11" fill="currentColor">合同 EXCLUDED：8–63</text>
    <rect x="12" y="23" width={56*3.4} height="19" rx="3" fill="#939CA8"/>
    <text x="12" y="60" fontSize="11" fill="currentColor">历史使用：40–71</text>
    <rect x={12+32*3.4} y="68" width={32*3.4} height="19" rx="3" fill="#D7A64B"/>
    <text x="12" y="105" fontSize="11" fill="currentColor">新 SELECTION：64–99</text>
    <rect x={12+56*3.4} y="113" width={36*3.4} height="19" rx="3" fill="#398A73"/>
    <rect x={12+56*3.4} y="65" width={8*3.4} height="70" fill="#D74D46" fillOpacity=".32" stroke="#D74D46" strokeWidth="1.3" strokeDasharray="3 2"/>
    <path d="M216 65 V45 H252" fill="none" stroke="#D74D46"/>
    <text x="256" y="48" fontSize="10" fill="#D74D46" fontWeight="600">64–71</text>
  </svg>
  <grid columns={2}>
    <grid-item>
      <caption>已知重叠 seed</caption>
      <title size="2xl" color="danger">8 / 36</title>
    </grid-item>
    <grid-item>
      <caption>SELECTION 污染比例</caption>
      <title size="2xl" color="danger">22.22%</title>
    </grid-item>
  </grid>
</card>

这相当于每个 72 轮面板中有 16 轮使用了已披露的历史 seed。

当前 `check_seed_registry.py` 即使真实 exit 0，也只能证明它检查的集合没有交集，不能证明历史暴露名册完整。

**整改要求：**历史暴露集合必须从实际历史登记取并集，不能从当前人工定义的 EXCLUDED 反向证明零暴露。

### 3.2 推荐的最小修改

不需要增加训练预算，也不需要缩减面板规模。

| 集合 | 建议 seed | 数量 | 用途 |
|---|---|---:|---|
| EXCLUDED | 至少 8–71 | 64 | 已知历史 Sumo 暴露 |
| DEV | 100–131 | 32 | TS 监控与 checkpoint 选择 |
| SELECTION | 132–167 | 36 | G1–G5 |
| FINAL | 232–263 | 32 | 唯一候选最终复核 |

以上是**建议的新区间，不是已经验证零暴露的区间**。必须重新检索历史证据，并确认 CLI 支持对应 seed 范围。

保留原先 36/32 的 seed 数量，原有半点门槛不需要因此重算。

### 3.3 FINAL 的历史声明也不闭合

`SELECTION.exposure_history` 将 200–223 列为历史 Sumo 面板，而 `FINAL.exposure_history` 又将其解释为 gpu-rush 专用。

两者必须统一。

如果确实只有 gpu-rush 使用过 200–223，不应自动认定其污染 Sumo；但必须以 challenge 区分历史记录，而不是在两个字段中给出相反事实。

如果实际属于 Sumo 历史池，则原 FINAL 可能有 24/32，即 75% 的 seed 已暴露。

### 3.4 FINAL 一次性纪律

现有 `no_repick` 方向正确，但还需要补充不可重复消费的状态合同。

<box border radius="lg" padding={3} gap={1}>
  <svg viewBox="0 0 330 206" width="100%">
    {#each [{y:5,t:"UNOPENED · 未开启"},{y:55,t:"LOCKED · 候选及基线哈希冻结"},{y:105,t:"RUNNING · 首次调用即登记消费"}] as s,i}
      <rect x="40" y={s.y} width="250" height="31" rx="6" fill="#8895A5" fillOpacity=".1" stroke="#8895A5"/>
      <text x="165" y={s.y+20} textAnchor="middle" fontSize="11" fill="currentColor">{s.t}</text>
      {#if i<2}
        <path d={`M165 ${s.y+31} v15 m-4 -5 l4 5 l4 -5`} fill="none" stroke="#8895A5"/>
      {/if}
    {/each}
    <path d="M165 136 V148 H56 V162 M165 148 V162 M165 148 H274 V162" fill="none" stroke="#8895A5"/>
    {#each [{x:4,t:"PASS",c:"#29966A"},{x:113,t:"FAIL",c:"#CE6258"},{x:222,t:"INVALID",c:"#CF963D"}] as s}
      <rect x={s.x} y="162" width="104" height="34" rx="5" fill={s.c} fillOpacity=".1" stroke={s.c}/>
      <text x={s.x+52} y="183" textAnchor="middle" fontSize="11" fontWeight="600" fill={s.c}>{s.t}</text>
    {/each}
  </svg>
  <caption>三个终态均不得重新选臂、改 checkpoint 或修改阈值后重复测量。</caption>
</box>

技术中断若允许恢复，只能恢复原冻结任务中尚未完成的 seed × side，不得重算已有有效结果再挑选较好一次。无法确认恢复路径一致时，判 INVALID，本轮不得提交。

---

## 四、R2-02：路线 A 仍存在四个混淆源

**优先级：P1。对应 R1-04、R1-14、R1-15。**

我继续支持 CTRL + R1 的两臂设计，不建议重新引入第三臂。但必须修正本轮能够声称的研究结论。

### 4.1 同 seed 不等于同抽样流

合同原句：

> Same --seed S1 gives both arms identical episode/opponent/noise draws from their own PRNG streams.

该结论目前没有证据支持。

即使两个程序以相同 seed 初始化随机数发生器，只要两种宿主存在不同的随机数调用次数、episode 提前结束、reset 次数或并行环境调度，就可能造成随机流错位。

<grid columns={2} gap={2}>
  <grid-item>
    <box border radius="lg" padding={3} gap={2}>
      **CTRL**
      <svg viewBox="0 0 145 107" width="100%">
        {#each ["S1 初始化","episode A","episode B","episode C"] as t,i}
          <rect x="12" y={i*27} width="121" height="22" rx="4" fill={i===0?"#8592A5":"#3A8E77"} fillOpacity=".15"/>
          <text x="72.5" y={i*27+15} textAnchor="middle" fontSize="10" fill="currentColor">{t}</text>
        {/each}
      </svg>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="lg" padding={3} gap={2}>
      **R1**
      <svg viewBox="0 0 145 107" width="100%">
        {#each ["S1 初始化","episode A","额外 reset / 抽样","episode B′"] as t,i}
          <rect x="12" y={i*27} width="121" height="22" rx="4" fill={i===0?"#8592A5":i===1?"#3A8E77":"#CE6258"} fillOpacity=".15"/>
          <text x="72.5" y={i*27+15} textAnchor="middle" fontSize="10" fill="currentColor">{t}</text>
        {/each}
      </svg>
    </box>
  </grid-item>
</grid>
<caption>可能发生的随机流偏移示意，不代表已经观察到 kit 存在该行为。</caption>

**整改要求：**将措辞改为“相同训练初始化 seed，不保证实际抽样序列相同”。如果希望保留同抽样流声明，须在 R3 提交分离随机流实现或实际抽样序列追踪证据。

### 4.2 等墙钟只能验证等预算表现

假设出现以下结果：

| 项目 | CTRL | R1 |
|---|---:|---:|
| 训练时间 | 60 min | 60 min |
| 实际 SPS（假设） | 4,000 | 3,200 |
| 理论交互步数 | 14.40 M | 11.52 M |

此时 R1 比 CTRL 少获得 20% 的训练交互。

若 R1 表现更差，不能区分是宿主能力不足，还是采样效率、优化难度或训练步数导致。

**最低整改有两个可接受路径：**

| 路径 | 要求 |
|---|---|
| A1：严格步数对照 | 预先冻结共同训练步数 N，60 min 为每臂硬预算；未达到 N 则机制比较不可评估。 |
| A2：等预算工程对照 | 保留各 60 min，明确估计的是固定时间预算下整套宿主训练方案的表现差异，不声称纯宿主控制能力差异。 |

考虑现有预算，我接受 A2 作为本轮主分析。若 kit 支持固定步数 checkpoint，可以额外登记等步数诊断，但不得事后挑选表现最好的共同步数。

不要求增加训练时间。

### 4.3 CTRL vs ba60 不能估计可靠的训练 seed 方差

当前只有一个新 CTRL，ba60 又是历史保留下来的现役候选。

二者差异同时可能受到历史环境、训练随机性、checkpoint 选择及版本变化影响。

因此需要删除：

- `measures the recipe's own seed variance`
- “诊断 ba60 是否幸运种子”

替换为：

> CTRL 与 ba60 的差异仅用于观察历史基线在本轮复训条件下的表现偏移，不估计训练种子总体方差，不判定 ba60 为幸运种子。

本轮不要求补多 seed 训练，但必须放弃超出样本能力的推断。

### 4.4 MLX → rsl_rl 回退不是普通日志披露项

当前合同允许训练进程失效后自动切换后端。

如果 CTRL 使用 MLX，而 R1 使用 rsl_rl CPU，两臂对照已失去原先固定环境的基础。

**整改要求：**

- 固定两个正式训练臂的训练后端；
- 禁止将单臂发生后端回退的结果用于正式配对结论和部署准入；
- 发生未预注册后端切换即记 `INVALID_BACKEND_DRIFT`；
- 不自动追加训练预算；
- 重启或重训须经另行批准。

R1-15 同时整改：登记实际可执行的整数 seed，冻结时间必须早于两个正式训练进程第一次启动，不是早于第一次 checkpoint。

---

## 五、R2-03：当前设计没有直接裁决 R1 相对 CTRL 的表现

**优先级：P1。对应 R1-04。**

这是本轮路线 A 最大的研究逻辑缺口。

当前门禁结构为：

<svg viewBox="0 0 340 158" width="100%">
  <rect x="12" y="9" width="126" height="35" rx="6" fill="#8895A5" fillOpacity=".12" stroke="#8895A5"/>
  <rect x="202" y="9" width="126" height="35" rx="6" fill="#8895A5" fillOpacity=".12" stroke="#8895A5"/>
  <text x="75" y="31" fontSize="12" fill="currentColor" textAnchor="middle">CTRL</text>
  <text x="265" y="31" fontSize="12" fill="currentColor" textAnchor="middle">R1 raw</text>
  <path d="M138 26 H202" stroke="#CF5757" strokeWidth="1.5" strokeDasharray="4 3"/>
  <text x="170" y="17" fontSize="10" fill="#CF5757" textAnchor="middle">缺失</text>
  <path d="M75 44 V75 L139 106 M265 44 V75 L201 106" fill="none" stroke="#389377" strokeWidth="1.5"/>
  <path d="M130 106 L139 106 L134 98 M210 106 L201 106 L206 98" fill="none" stroke="#389377" strokeWidth="1.5"/>
  <text x="58" y="71" textAnchor="middle" fontSize="10" fill="#389377">G1–G5</text>
  <text x="282" y="71" textAnchor="middle" fontSize="10" fill="#389377">G1–G5</text>
  <rect x="105" y="107" width="130" height="38" rx="6" fill="#389377" fillOpacity=".12" stroke="#389377"/>
  <text x="170" y="130" fontSize="12" fill="currentColor" textAnchor="middle">现役 ba60</text>
</svg>

但 `causal_claim_limit` 规定，两臂均通过即可支持 raw 不劣于 walk-stand。

这在逻辑上不成立。

### 可执行反例

假设得到以下 SELECTION 结果，其余门禁均通过：

| 面板 | ba60 | CTRL | R1 raw |
|---|---:|---:|---:|
| camper hp | 105 | 135 | 113 |
| hard hp | 120 | 138 | 121 |
| H2H vs ba60 hp | — | 100 | 80 |
| 当前准入 | 基线 | PASS | PASS |

CTRL 与 R1 都通过既有门禁。

但在 camper 上：

\[
\frac{113-135}{144}=-15.28\text{ 个百分点}
\]

R1 在该面板上明显低于 CTRL。两者同时优于 ba60，不构成两者之间的非退化关系。

### 整改要求：拆分研究裁决与部署裁决

| 比较 | 要回答的问题 | 用途 |
|---|---|---|
| R1 vs CTRL | 同轮 raw 是否优于或不劣于 walk-stand？ | 研究结论 |
| R1 vs ba60 | raw 候选是否值得替换现役？ | 部署准入 |
| CTRL vs ba60 | 复训 walk-stand 是否获得工程改善？ | 复训诊断及候选准入 |
| 选定候选 vs ba60 FINAL | 能否在未使用的池上复核？ | 最终部署复核 |

无需新增训练或额外面板。直接使用两个 final checkpoint 在相同 camper/hard seed × side 上的结果进行 CTRL–R1 配对分析即可。

建议冻结如下研究判据：

- R1 相对 CTRL，camper 和 hard 得分分别不下降；
- 两个面板摔倒率分别不升高；
- timeout 负轮占比分别不升高；
- 至少一个预先指定的主要指标严格改善，才允许称“观察到改善”；
- 未满足时报告 MIXED、DEGRADED 或 INCONCLUSIVE，不强行得出机制有效结论。

以上是有限面板上的工程比较，不等同于统计意义的非劣效性证明。

另需明确：如果最终入选者是 CTRL，可以记录为 walk-stand 复训收益，但**不得登记为 H-E raw 路线成功**。

---

## 六、R2-04：G1–G5 与 Δd 的耦合仍有放行绕过

**优先级：P1。对应 R1-06、R1-07。**

### 6.1 合同自相矛盾

`paired_deltad_diagnostic.status`：

> not a gate

`G5_timeout.empty_subset_rule`：

> the arm may still pass G5 if G5a passes AND the paired delta-d diagnostic median does not degrade

两句话不能同时成立。

只要 Δd 能改变候选最终 PASS/FAIL，它就是条件门禁，而不是纯诊断。

### 6.2 小样本绕过反例

考虑一个 72 轮面板：

| 指标 | ba60 | 候选 |
|---|---:|---:|
| timeout 轮数 | 40 | 9 |
| timeout 负轮 | 12 | 1 |
| timeout 共同配对轮 | 1 | 1 |
| 唯一共同配对 Δd | +0.02 m | −0.01 m |

按当前合同：

- G5a：PASS；
- G5b：INCONCLUSIVE；
- 配对 Δd：改善；
- G5：允许 PASS。

也就是说，**一个共同 timeout 轮就可能替代完整的 G5b 判据。**

更严重的是：

| 候选 timeout | ba60 timeout | 共同配对数 | 当前合同 |
|---:|---:|---:|---|
| 0 | 40 | 0 | Δd 中位数未定义 |
| 9 | 40 | 0 | Δd 无共同样本 |
| 12 | 0 | 0 | G5b 基线分母为零 |
| 12 | 8 | 3 | 仅候选达到样本下限 |
| 9 | 9 | 1 | 极小配对集可能替代正式门禁 |

当前提交声明的 12 条评分测试没有提供足够证据证明上述情况全部被正确处理。

### 6.3 最小整改方案

建议彻底解耦 Δd，继续作为纯诊断。

```python
def evaluate_g5(candidate, baseline):
    if not valid_panel_pair(candidate, baseline):
        return "INVALID"

    if candidate.timeout_losses > baseline.timeout_losses:
        return "FAIL"

    if min(candidate.timeout_n, baseline.timeout_n) < 10:
        return "INCONCLUSIVE"

    if (
        candidate.timeout_hp * baseline.timeout_n
        < baseline.timeout_hp * candidate.timeout_n
    ):
        return "FAIL"

    return "PASS"
```

上述逻辑前提是面板已通过严格的等轮数、等 seed × side 检查。

G5 结果必须分别作用于 camper 和 hard。任一为 INCONCLUSIVE 时，本轮不满足全绿部署要求；不能借助 Δd 自动转绿。

我承认这种保守合同可能拒绝一个通过提前取胜大幅减少 timeout 的优秀候选。但这属于预注册安全性与检出能力的取舍。如果希望允许“提前获胜替代 timeout 表现”的例外，应在训练前另行定义一个明确的、基于全部轮次官方成绩的替代准入分支，而不是借用极小 Δd 样本。

### 6.4 Δd 诊断本身也要唯一化

以下两个计算不等价：

\[
\operatorname{median}(\Delta d_R)
-\operatorname{median}(\Delta d_B)
\]

\[
\operatorname{median}(\Delta d_R-\Delta d_B)
\]

建议主诊断采用后者，即先在同一 seed × side 内作差，再求中位数；前者作为边际分布补充。

还需冻结共同配对数下限、缺失轨迹处理、轨迹末帧与官方 decision 的一致性检查、跨 3 cm 判定带的改善及恶化方向。

不可测时应固定输出 `NOT_EVALUABLE`，不能在看到结果后撤销 P1 或改用其他指标替代。

---

## 七、R2-05：G-F 存在退化放行路径

**优先级：P1。对应 R1-09。**

G1–G4 的 SELECTION 整改基本符合第一轮要求。

但是 G-F 当前存在明显的合同缺失。

| 验收项目 | SELECTION | FINAL 当前合同 |
|---|---|---|
| camper pts 非退化 | 要求 | 要求 |
| hard pts 非退化 | 要求 | 要求 |
| H2H vs ba60 | ≥0.55 | 无明确通过条件 |
| camper falls | 非退化 | 非退化 |
| hard falls | 非退化 | 未规定 |
| camper timeout | 非退化 | 未规定 |
| hard timeout | 非退化 | 未规定 |
| red_zone | 非独立门 | 要求但未明确适用面板 |

可以构造一个候选，在 FINAL 上 camper 与 hard 总得分保持不变，但 hard 摔倒率翻倍、H2H 仅 0.30、timeout 负轮显著增加，仍然满足当前文字版 G-F。

这与“最终冻结复核”的目的不一致。

### 建议 G-F 最低合同

| FINAL 项目 | 建议硬判据 |
|---|---|
| camper | hp ≥ ba60 同批 |
| hard | hp ≥ ba60 同批 |
| H2H | hp ≥ 64/128，即至少 0.50 |
| falls | camper、hard 分别 ≤ ba60 |
| timeout | 两个面板分别执行冻结后的 G5 |
| red_zone | camper、hard 分别不高于 ba60 |
| 输入完整性 | 所有必需 seed × side 完整且唯一 |
| INCONCLUSIVE / INVALID | 不提交 |

这里我建议 FINAL 的 H2H 至少要求 0.50，而不是强制重复 SELECTION 的 0.55。这属于本次评审提出的保守复核标准，并非官方规则。

如果坚持 FINAL 重复全部固定工程门槛，则 64 轮对应的最低半点数为：

| 门禁 | 工程门槛 | FINAL 最低 hp |
|---|---:|---:|
| camper | 0.780 | 100 |
| hard | 0.839 | 108 |
| H2H | 0.550 | 71 |

两种方案均可以审查，但必须在正式训练前选定。

---

## 八、R2-06：半点计分合同存在两倍分母错误

**优先级：P1。对应 R1-10。**

本轮三个 SELECTION 门槛复算均正确。

| 门禁 | 理论最低 hp | 向上取整 | 实际最低得分 |
|---|---:|---:|---:|
| G1 | 112.320 | 113 | 0.784722 |
| G2 | 120.816 | 121 | 0.840278 |
| G3 | 79.200 | 80 | 0.555556 |

但合同中存在两套公式：

`scoring_semantics_frozen.points`：

```text
total half-points / (2 × rounds_per_panel)
```

正确。

`statistics.unit`：

```text
half-points / (2 × seeds)
```

错误。

因为每个 seed 有双 side，每轮最多 2 hp，所以：

\[
N_{\mathrm{round}}=2N_{\mathrm{seed}}
\]

\[
\mathrm{pts}=\frac{hp}{2N_{\mathrm{round}}}
=\frac{hp}{4N_{\mathrm{seed}}}
\]

例如 36 个 seed，72 轮全胜：

- 正确：144 / 144 = 1.000；
- 错误：144 / 72 = 2.000。

整改要求是删除错误公式，并增加以下强制不变量：

```python
assert rounds == 2 * seed_count
assert hp == 2 * wins + draws
assert wins + draws + losses == rounds
assert 0 <= hp <= 2 * rounds
```

同时区分官方明确判负的 invalid outcome 与数据损坏、缺失字段、解析失败。后者不能当作普通 loss=0 后继续计算，尤其不能因基线数据解析失败而降低 ba60 门槛。

---

## 九、R2-07：原始数据闭合仍需最小证据

**优先级：P1。对应 R1-01。**

本轮矩阵独立复算如下：

| 终止原因 | W | L | D | 总计 |
|---|---:|---:|---:|---:|
| timeout | 47 | 103 | 26 | 176 |
| fell_off | 43 | 25 | 0 | 68 |
| down | 16 | 21 | 0 | 37 |
| red_zone | 8 | 11 | 0 | 19 |
| **合计** | **114** | **160** | **26** | **300** |

算术完全正确。

<box gap={2}>
  <caption>按全部 300 轮统计的终止原因分布</caption>
  {#each [{name:"timeout",v:176,c:"#5085BD"},{name:"fell_off",v:68,c:"#D49B46"},{name:"down",v:37,c:"#D16C60"},{name:"red_zone",v:19,c:"#9381BD"}] as item}
    <box gap={1}>
      <row align="center">
        <text size="sm">{item.name}</text>
        <spacer/>
        <text size="sm" weight="medium" tabularNums={true}>{item.v} · {(item.v/3).toFixed(1)}%</text>
      </row>
      <box height="9px" radius="full" background="surface-tertiary" clip={true}>
        <box height="9px" radius="full" background={item.c} width={`${item.v/3}%`}/>
      </box>
    </box>
  {/each}
</box>

另外，原手工表与新汇总之间的差异可以进一步缩小：

| 指标 | 原手工表 | 本轮汇总 | 差额 |
|---|---:|---:|---:|
| 场胜 | 11 | 12 | +1 |
| 场负 | 31 | 31 | 0 |
| 场平 | 7 | 7 | 0 |
| 总丢轮 | 159 | 160 | +1 |
| timeout 负 | 102 | 103 | +1 |

如果差异完全来自漏列的单场比赛，那么该场应为我方获胜，并丢失一个 timeout 轮。但这只是由汇总差异推导出的必要特征，不足以确定具体对手及比赛身份。

本项不要求现在上传全部 50 场原始 JSON。R2 补件最低提供：

- 实际完整 `rated_summary.json`；
- 自动生成的 `by_opponent` 汇总；
- 50 个唯一 match ID 的闭合证明；
- 300 个唯一轮次复合键的检查结果；
- 原手工表漏列或错列项的定位记录。

应确认“原始数据没有缺场”与“旧报告未完整展示数据”这两个不同事实，不能只证明前者。

---

## 十、两项不阻断但建议同步修正的问题

### 10.1 面板预算可以减少 136 轮

当前算术：

\[
864+216+384=1464
\]

无误。但如果 ba60 的 H2H 基线是 ba60 对战自身，则通常不必将这类 self-play 当作独立非退化参照。它可以作为引擎对称性 QA，而非候选准入的前置分数。

删除 SELECTION 72 轮和 FINAL 64 轮的 ba60 self-play 后：

| 项目 | 轮数 |
|---|---:|
| 四个候选导出面板 | 864 |
| ba60 SELECTION 基线 | 144 |
| FINAL 候选三面板 | 192 |
| FINAL ba60 双基线 | 128 |
| **总计** | **1328** |

如果另有明确的 self-play QA 用途，保留 1464 轮同样可以接受。

按提交吞吐量，1464 轮纯模拟约 13.5 分钟，加上约 40 次启动的 20–40 分钟，直接估算约 33.5–53.5 分钟。45–70 分钟可以作为含额外导出、轨迹处理和安全余量的保守预算。

### 10.2 R3 冒烟与 R5 前无训练的冲突

当前一处要求 R3 完成 1 min 训练冒烟，另一处声明 R5 前无训练。

两者应明确区分。

推荐 R3 优先复用已有 smoke checkpoint，仅做导出、重载、绑定、评分与轨迹验证，不产生新的训练更新。

如果必须新增 1 min 有梯度更新的 smoke，应单独申请受限冒烟授权，禁止将该 checkpoint 复用为正式训练起点，禁止接触正式 SELECTION 和 FINAL。

本轮裁决不自动授予该冒烟训练权限。

---

## 十一、R2 补件最低验收清单

不要求重写全部方案，不要求增加第三臂，不要求增加正式训练时长。下一次按以下七项定点修订即可。

| 新整改编号 | 对应上轮 | 最低验收条件 |
|---|---|---|
| R2-01 | R1-08 | 历史暴露集合展开检查；消除 64–71 重叠；解释 200–223；FINAL 消费状态合同 |
| R2-02 | R1-04/14/15 | 同 seed 声明降格、固定预算估计对象、禁止后端漂移、整数 seed 启动前冻结 |
| R2-03 | R1-04 | 分离 CTRL–R1 研究裁决与候选–ba60 部署准入；取消训练 seed 方差推断 |
| R2-04 | R1-06/07 | Δd 与门禁解耦；双方 timeout 样本下限；空配对与小样本封闭处理 |
| R2-05 | R1-09 | G-F 明确 H2H、hard falls、timeout、red_zone 及无效状态处理 |
| R2-06 | R1-10 | 统一 hp 分母；完整性校验；官方判负与解析异常分离 |
| R2-07 | R1-01 | 实际 rated_summary、对手分组闭合、唯一身份及旧表差异定位 |

下一次送审建议标记为 **DUCKBENCH-SUMO-HE-R2b**，仍然属于第 2 轮，不消耗第 3 轮实现审查额度。

## 十二、正式机器可读裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R2",
  "review_round": 2,
  "required_review_rounds": 5,
  "verdict": "NEEDS_REVISION",
  "document_gate": "NOT_PASSED",
  "research_direction": "APPROVED",
  "route_A": "APPROVED_IN_PRINCIPLE",
  "experimental_contract": "NOT_APPROVED",
  "review_scope": "DOCUMENT_CONTRACT_AND_ARITHMETIC",
  "independent_source_data_verification": false,
  "independent_parser_execution": false,
  "p1_closed": [
    "R1-02",
    "R1-03",
    "R1-05",
    "R1-11",
    "R1-12"
  ],
  "p1_not_closed": [
    "R1-01",
    "R1-04",
    "R1-06",
    "R1-07",
    "R1-08",
    "R1-09",
    "R1-10"
  ],
  "p2_closed": [
    "R1-13",
    "R1-16",
    "R1-17"
  ],
  "p2_not_closed": [
    "R1-14",
    "R1-15"
  ],
  "closed_count": 8,
  "not_closed_count": 9,
  "open_conditions": [
    "R2-01",
    "R2-02",
    "R2-03",
    "R2-04",
    "R2-05",
    "R2-06",
    "R2-07"
  ],
  "training_authorization": "NOT_AUTHORIZED",
  "new_smoke_training_authorization": "NOT_AUTHORIZED",
  "selection_pool_consumption": "NOT_AUTHORIZED",
  "final_holdout_consumption": "NOT_AUTHORIZED",
  "entry_submission_authorization": "NOT_AUTHORIZED",
  "next_gate": "R2b_DOCUMENT_REVIEW"
}
```

**最终意见：保留 CTRL + R1、各 60 分钟、双 checkpoint 准入和不可逆提交前的独立复核。** 本轮需要修复的是实验结论的可识别性和合同的逻辑闭包，不是继续扩张实验规模。尤其应优先修复历史 seed 污染、CTRL–R1 直接比较缺失以及 G5 的诊断替代放行路径。这三项如果带入正式训练，即使最终成绩全绿，也可能仍然无法回答此次复开真正想研究的问题。