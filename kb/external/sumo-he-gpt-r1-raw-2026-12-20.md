# DuckBench Sumo · H-E 第 1/5 轮独立评审

<card gap={2}>
  <row align="center">
    <badge color="warning">APPROVE_WITH_CONDITIONS</badge>
    <spacer/>
    <caption>Round 1 / 5</caption>
  </row>
  <title size="xl">批准研究方向，暂不批准训练执行</title>
  - H-E 具备区别于此前失败路线的新机制研究价值。
  - 当前证据不足以建立接触步态与主要败因之间的因果关系。
  - 实验对照、门禁指标及留出池存在实质性缺陷。
  <divider/>
  **Training authorization：NOT_AUTHORIZED**

  **Submission authorization：NOT_AUTHORIZED**
</card>

本轮不否定 raw 宿主训练方向。我认为它值得成为 Sumo 复开后的独立实验路线，但目前不能直接按 PLAN.md 启动两组 60 分钟正式训练。

最主要的问题是：**方案将一个可能有价值的工程优化方向，过早描述为已经获得证据支持的败因机制，同时门禁又没有直接测量该机制。**

以下按 P1（必须整改）和 P2（证据质量与研究边界）列出问题。

## 一、P1：必须整改的问题

### R1-01｜50 场数据与逐对手汇总不闭合

<badge color="danger">DATA_INTEGRITY · OPEN</badge>

根据 §1.2 表格独立加总：

| 指标 | PLAN 声明 | 表格复算 |
|---|---:|---:|
| 场次 | 50 | 49 |
| 轮次 | 300 | 294 |
| 丢轮 | 160 | 159 |
| timeout 负 | 103 | 102 |
| fell_off 负 | 25 | 25 |
| down 负 | 21 | 21 |
| red_zone 负 | 11 | 11 |

存在一场比赛、六个轮次未纳入逐对手汇总。其余五轮的结果及对手身份不明。

**整改要求：**

- 从原始 API JSON 自动生成所有统计表，禁止手工拼接。
- 补齐缺失场次，或明确列出排除原因。
- 增加唯一 match ID、round ID、对手 entry ID、side、终止原因的闭合检查。
- 区分当前 50 场分析窗口与现役 entry 的 84 场累计战绩（40–31–13）。

验收：场次、轮次、W/L/D、对手分组、终止原因五级统计全部零差异闭合。

### R1-02｜43% 的统计含义使用错误

<badge color="danger">METRIC_SEMANTICS · OPEN</badge>

129/300 = 43% 的算术正确，但它是 **timeout 负轮与 timeout 平局之和占全部轮次的比例**，不是全部 timeout 判定轮次占比。

当前还有 114 个胜轮，其终止原因未统计。

| 已知类别 | 数量 | 占全部轮次 |
|---|---:|---:|
| timeout 负 | 103 | 34.3% |
| timeout 平 | 26 | 8.7% |
| 其他原因负 | 57 | 19.0% |
| 全部胜轮（原因待拆分） | 114 | 38.0% |

<box gap={1}>
  <row height="30px" gap={0} radius="sm" clip={true}>
    {#each [{v:103,c:"#C65B50"},{v:26,c:"#E5B65B"},{v:57,c:"#A13C35"},{v:114,c:"#81909D"}] as item}
      <box width={`${item.v/300*100}%`} background={item.c} align="center" justify="center">
        <text color="#FFFFFF" weight="medium" size="xs">{item.v}</text>
      </box>
    {/each}
  </row>
  <caption>根据 PLAN 总表暂算；仍待 R1-01 原始数据闭合确认。</caption>
</box>

另一个问题是，26 个平局只能证明双方终局距离接近，不能证明我方只需改善 3 cm 就一定能获得胜利。

**整改要求：**

生成完整的 `termination_reason × W/L/D` 矩阵，并补充：

- timeout 胜率、负率、平率；
- 全部 timeout 轮占比；
- 若有原始距离数据，报告终局距离差的 P10/P25/P50/P75/P90；
- 区分距离接近但双方均靠近中心，以及距离接近但双方均远离中心的情况。

修改 H-E 描述，不能再将 43% 直接作为步态劣势造成的失败比例。

### R1-03｜主要败因不等于主要致因

<badge color="danger">CAUSAL_IDENTIFICATION · OPEN</badge>

从 timeout 负推导出接触步态质量是主要瓶颈，中间缺失了因果证据。

至少存在以下竞争解释：

<svg viewBox="0 0 340 208" width="100%">
  {#each ["接触稳定性不足","非接触阶段占位不足","接触后的恢复与回中不足","对手长期占据中心"] as item,i}
    <rect x="5" y={8+i*49} width="166" height="39" rx="6" fill="#888888" fillOpacity=".1" stroke="#888888" strokeOpacity=".5"/>
    <text x="88" y={31+i*49} fontSize="11" textAnchor="middle" fill="currentColor">{item}</text>
    <path d={`M 171 ${27+i*49} C 199 ${27+i*49}, 193 103, 226 103`} fill="none" stroke="#888888" strokeWidth="1.2"/>
  {/each}
  <rect x="226" y="76" width="110" height="54" rx="7" fill="#DBA33E" fillOpacity=".14" stroke="#DBA33E"/>
  <text x="281" y="99" fontSize="12" fontWeight="600" textAnchor="middle" fill="currentColor">终局距离负</text>
  <text x="281" y="116" fontSize="10" textAnchor="middle" fill="currentColor">timeout loss</text>
</svg>

特别是：

- rosclaw 14 个丢轮均为 timeout，不足以证明这 14 轮的主要问题发生在接触阶段。
- 179 次摔倒是事件次数，不等于 179 个发生摔倒的轮次。
- 0.60 次/轮的摔倒频率不能直接建立“摔倒→失位→timeout 负”的因果链。
- 头部玩家用了更多 raw move，只能证明 raw 是有竞争力的技术路线，不能证明 raw 是其高 rating 的主要原因。

**整改要求：**

将 H-E 降格为待检验的机制假设：

> 在冻结程序和训练场分布的条件下，raw 宿主可能提供更大的接触步态控制自由度，从而改善接触稳定性及终局占位；现有 rated 数据仅支持实验动机，尚不支持因果归因。

同时增加至少两项直接接触机制诊断，例如：

1. 接触窗口内的向外径向位移；
2. 接触窗口内的失稳或摔倒发生率；
3. 接触解除后的回中恢复时间；
4. push 节点处于接触与非接触状态时的表现分解。

如官方 CLI 不提供必要遥测，可以增加独立诊断记录，但不得替代官方成绩门禁。若无法取得这些数据，本轮只能声称验证 raw 方案的工程收益，不能声称验证接触步态机制。

### R1-04｜R1 并非严格意义上的干净单变量实验

<badge color="danger">EXPERIMENT_CONTROL · OPEN</badge>

R1 可以做到配置层面仅修改 HOST，但这不自动等于因果实验中的单变量对照。

现役 ba60 是此前特定训练过程产生的历史 checkpoint，而 R1 是新训练产生的 checkpoint。两者之间可能同时存在：

- 随机初始化差异；
- 训练随机流差异；
- 宿主动作表达差异；
- 实际采样步数差异；
- TS checkpoint 选择差异。

另外，等 60 分钟训练预算不一定等于等环境交互步数。

**整改要求：**

必须从以下两种方案中明确选择一种：

| 方案 | 实验安排 | 能够支持的结论 |
|---|---|---|
| A：机制验证 | walk-stand 同配方复训对照 + R1 | 固定实验条件下的宿主效果估计 |
| B：工程筛选 | 保留 R1 + R2，与现役 ba60 对比 | 新候选是否优于现役基线 |

更严格的方案 A 需要同训练随机种子、匹配采样步数与评估策略；即便如此，单次配对训练也不能证明跨训练种子的普遍优势。

**在不增加现有 120 分钟预算的条件下，我建议优先选择 A。** 先验证宿主方向，再决定是否投入 R2。

若 Owner 坚持保留原两臂，允许作为工程筛选方案复审，但必须删除“干净单变量”“分离宿主效应”的表述。

### R1-05｜R2 存在未验证的权重迁移与节点绑定风险

<badge color="danger">IMPLEMENTATION_PARITY · OPEN</badge>

R2 同时改变了 HOST、训练节点范围、基础策略绑定与权重初始化方式。

尤其需要核实：obs 均为 61 维，并不足以证明 walk-stand MLP 权重在 raw 宿主中具有相同动作语义。

已有 smoke 只能证明 raw duel 能够编译及开始训练，尚未证明 R2 混合架构正确。

**整改要求：**

正式训练前提供 R2 专项 smoke，至少验证：

- WARM_MLP 权重加载的参数名称、形状、缺失及多余参数；
- 迁移权重的输出动作语义及初始运行合理性；
- home/push 是否共享同一个可训练 move；
- face/find 及原有库 move 是否正确保留且不被更新；
- BASE_STRATEGY 是否完整包含预期节点；
- 导出后重新加载的节点绑定一致性；
- 训练端和官方模拟端 command feed 的一致性。

归档训练前后节点绑定表、冻结参数哈希、导出及重载记录。

### R1-06｜P1 距离差预测与 G5 门禁不一致

<badge color="danger">HYPOTHESIS_GATE_MISMATCH · OPEN</badge>

预测 P1 要求终局距离差分布改善，但 G5 仅要求 timeout 子集中的 pts 不低于 ba60。

两者不是同一个指标。

例如，两组的 timeout pts 完全相同，但距离差分布发生显著变化，G5 无法检出；反过来，少数轮穿越 3 cm 判定边界，也可能提高 pts，而总体距离差并未改善。

此外，候选改变了终止方式后，进入 timeout 的轮次集合也会改变，条件胜率存在选择偏差。

**整改要求：**

将 timeout 评估拆成三个指标：

| 指标 | 作用 |
|---|---|
| timeout 负轮数 / 全部轮次 | 衡量距离判定失败负担 |
| timeout pts / timeout 轮数 | 衡量进入 timeout 后的表现 |
| 终局距离差分布 | 检验 P1 的直接预测 |

固定距离差定义：

\[
\Delta d=d_{\mathrm{self}}-d_{\mathrm{opp}}
\]

越小越好。

距离差分析必须同时披露样本量，并对相同 seed × side 下双方均进入 timeout 的配对轮次单独分析。该配对子集仍应作为条件性诊断，而非总体因果结论。

如果官方输出没有终局距离字段，必须修改 P1，不能继续保留一个无法实测的预测。

### R1-07｜以 t≥19.5s 代替 timeout 终止原因属于口径错误

<badge color="danger">SCORING_CONTRACT · OPEN</badge>

19.5 秒之后仍可能发生 red_zone、fell_off 或其他非 timeout 终止事件。

方案已经声明 JSON 中包含逐轮 end reason，却在 G5 使用时间阈值。这会导致终止原因污染。

**整改要求：**

- G5 按官方 JSON 明确的 timeout 原因枚举筛选。
- 时间字段仅用于一致性检查。
- 对非 timeout 但 t≥19.5s 的轮次增加负向测试。
- 固定 timeout 子集为空时的处理办法，不得将空分母默认为 PASS。

提交正式的官方 JSON 字段映射和评分计算合同，而不只是文字描述官方规则。

### R1-08｜门禁池与留出池发生重叠

<badge color="danger">HOLDOUT_CONTAMINATION · OPEN</badge>

这是当前方案最严重的实验纪律问题之一。

<box gap={2}>
  <svg viewBox="0 0 340 152" width="100%">
    {#each [8,16,24,32,40,48,56,64,71] as n}
      <text x={30+(n-8)*4.6} y="145" fontSize="9" textAnchor="middle" fill="currentColor">{n}</text>
    {/each}
    <text x="5" y="12" fill="currentColor" fontSize="11">当前门禁池</text>
    <rect x="30" y="20" width={56*4.6} height="19" rx="3" fill="#C65B50"/>
    <text x="159" y="33" fill="#ffffff" textAnchor="middle" fontSize="10">8–63 / 56 seeds</text>
    <text x="5" y="59" fill="currentColor" fontSize="11">留出池 A</text>
    <rect x="30" y="66" width={32*4.6} height="19" rx="3" fill="#D9A441"/>
    <text x="104" y="79" fill="#ffffff" textAnchor="middle" fontSize="10">8–39</text>
    <text x="5" y="104" fill="currentColor" fontSize="11">留出池 B</text>
    <rect x={30+32*4.6} y="111" width={32*4.6} height="19" rx="3" fill="#D9A441"/>
    <text x="251" y="124" fill="#ffffff" textAnchor="middle" fontSize="10">40–71</text>
  </svg>
  <caption>56 个门禁 seed 全部属于声明的留出池。</caption>
</box>

当前门禁使用：

- 留出池 A 的全部 32 个 seed；
- 留出池 B 的 24/32 个 seed。

而“两臂同绿取 camper+timeout 指标优者”已经构成基于门禁数据的候选选择。

因此，§4 与 §5 的纪律直接冲突。

**整改要求：**

建立互不重叠的三类集合：

1. DEV：训练监控及预注册 checkpoint 选择；
2. SELECTION：实验臂比较与候选选择；
3. FINAL_HOLDOUT：唯一选定候选的最终冻结复核。

若现有 seed 池已被历史实验反复查看，不得称其为未经使用的独立留出池。

要求提交 `seed_registry.json`，记录 seed 集合、用途、历史暴露状态和冻结时间，并自动校验集合交集。

最终留出池一旦失败，不得改选另一臂继续复用同一池。

### R1-09｜门禁阈值未实现严格的同批非退化合同

<badge color="danger">ACCEPTANCE_CONTRACT · OPEN</badge>

G1、G2 使用历史固定阈值，但方案同时要求与 ba60 同批比较。

例如，假设 ba60 当日 hard 得分为 0.880，候选得到 0.840，按照现 G2 仍会通过。这并不能证明 hard 能力没有退化。

同时，G4 将 camper 与 hard 摔倒率合并，允许两个面板相互抵消。

**整改要求：**

| 门禁 | 建议修订 |
|---|---|
| G1 camper | ≥ max(0.78, ba60 同批值) |
| G2 hard | ≥ max(0.839, ba60 同批值) |
| G3 h2h | 保留 0.55，明确为工程准入阈值 |
| G4 falls | camper、hard 分别不高于同批基线 |
| G5 timeout | 分面板报告，不允许合并后掩盖退化 |

如果希望允许某项指标小幅下降，必须在训练前明确冻结非劣效容差，而不是在实验结束后解释。

### R1-10｜112 轮评分合同缺少离散分值及统计单位定义

<badge color="danger">STATISTICAL_CONTRACT · OPEN</badge>

若采用逐轮胜=1、平=0.5、负=0 的计分方式，则 112 轮面板的最小分辨率是：

\[
\frac{0.5}{112}\approx0.004464
\]

对应阈值实际要求如下：

| 门禁阈值 | 最低累计积分 | 最低实际 pts |
|---|---:|---:|
| 0.780 | 87.5 | 0.781250 |
| 0.839 | 94.0 | 0.839286 |
| 0.550 | 62.0 | 0.553571 |

这些离散边界应明确冻结，避免使用四舍五入后的 CLI 显示值做判定。

另外，56 个 seed 的双 side 并不是 112 个相互独立的随机样本。

**整改要求：**

- 确认 pts 是逐轮积分，而非逐场 W/L/D 积分。
- 使用原始 W/L/D 或整数半分进行阈值计算。
- 候选与 ba60 使用相同 seed × side 配对。
- 优先以 seed 为统计重采样单位，报告配对差值及置信区间。
- 明确 H2H 的 0.55 是产品准入标准，不是统计显著优于 ba60 的证明。

本轮无需强制设置显著性门禁，但不能将一次小面板全绿解释为真实 rating 显著提高。

### R1-11｜TS-best 选择与 DEV 不选点的声明互相矛盾

<badge color="danger">CHECKPOINT_SELECTION · OPEN</badge>

如果 TS 100–131 被用于决定 TS-best checkpoint，那么它实际上已经参与选点。

“只作 dev 记录、禁用于选点”的表述与测量 TS-best 的设计不一致。

G6 同样存在歧义：它究竟是强制门禁，还是仅记录的开发诊断？

**整改要求：**

冻结唯一 checkpoint 生命周期：

- final checkpoint：固定训练停止条件对应的 checkpoint；
- TS-best：明确评价指标、评估频率、并列处理规则；
- G6：明确是强制准入还是诊断记录；
- final 与 TS-best 均需通过门禁时，提前指定最终提交哪个；
- 禁止在 FINAL_HOLDOUT 根据表现改选 checkpoint。

建议保留“两 checkpoint 均绿”的保守要求，但最终部署 checkpoint 的选择优先级必须在运行前写死。

### R1-12｜本地 camper 尚不能被视为 motherducker 的有效代理

<badge color="danger">BENCHMARK_VALIDITY · OPEN</badge>

当前计划将 camper 描述为 motherducker 型锚占对手，但尚未提供代理有效性证据。

motherducker 档案中的我方摔倒率为 0.78/轮，对手为 0.13/轮，可能意味着主动推挤、抗推稳定性、锚占或多种能力的组合。

本地 camper 通过 0.78，不必然意味着 motherducker 对战结果会改善。

**整改要求：**

- 冻结 `camper.json` 及其依赖 move 的版本与 SHA-256。
- 给出 camper 与真实对手在已有可观测指标上的对比。
- 明确 camper 是本地锚占压力测试，而非已验证的 motherducker 行为复刻。
- 将 0.78 定义为预注册工程改善目标，而非推导出的真实榜单收益阈值。

不要求本轮新增 camper 训练，也不要求修改程序。

---

## 二、P2：证据质量及结论边界

| 编号 | 问题 | 整改要求 |
|---|---|---|
| R1-13 | 0.19 m/s 被直接称为物理天花板 | 区分命令速度上限、实际身体速度、接触受力时的速度与能力；附原文和 probe 结果 |
| R1-14 | kit 1.15.0/1.17.0 混用 | 固定实际训练及门禁版本、环境和依赖，验证 raw duel 与最终导出兼容 |
| R1-15 | seed 由 run 抽取后登记存在时序歧义 | 在第一次正式训练更新前冻结训练 seed、停止条件和配置哈希 |
| R1-16 | 两个 raw 候选失败即宣布 H-E 证伪 | 改为否定当前配方和预算下的工程有效性，不外推到所有 raw 步态机制 |
| R1-17 | 面板预计耗时 40 min 尚未论证 | 明确两臂×两 checkpoint×三核心面板的 1,344 候选轮次，以及同批 ba60 对照和 DEV 开销 |

特别强调 R1-16：

**停止投入的工程决策，与机制假设已被科学证伪，是两件不同的事。**

我支持两臂失败后关闭本次 raw 训练路线的止损纪律，但不支持从有限的训练预算及候选配置得出 raw 接触步态不存在潜力的结论。

---

## 三、复开三条件重新审定

<card gap={3}>
  <row>
    <box flex={1} gap={1}>
      **条件 1：可证伪的新机制假设**

      <caption>方向具有新意，因果解释和直接测量尚未闭合。</caption>
    </box>
    <badge color="warning">PARTIAL</badge>
  </row>
  <divider/>
  <row>
    <box flex={1} gap={1}>
      **条件 2：评分语义冻结**

      <caption>官方规则已有文字登记，但 G5 分类与计分实现仍不严格。</caption>
    </box>
    <badge color="warning">PARTIAL</badge>
  </row>
  <divider/>
  <row>
    <box flex={1} gap={1}>
      **条件 3：含 camper 的验收合同**

      <caption>已设置 camper 门禁，但代理边界、分面板非退化、留出池纪律存在缺陷。</caption>
    </box>
    <badge color="warning">PARTIAL</badge>
  </row>
</card>

不同意当前 PLAN.md 顶部的三个 ✓。三项均具有基本框架，但尚未正式通过。

## 四、第 2 轮最低送审材料

不要求开展正式训练。请提交：

- [ ] `PLAN-r2.md`：逐项关闭 R1-01 至 R1-12。
- [ ] `rated_summary.json`：完整 300 轮统计闭包。
- [ ] `experiment_contract.json`：明确机制验证或工程筛选路线。
- [ ] `gate_contract.json`：固定指标定义、阈值、分母、空值处理及 checkpoint 生命周期。
- [ ] `seed_registry.json`：证明开发、选择、最终留出集合的隔离。
- [ ] R2 权重迁移、节点绑定及导出重载 smoke 证据（若保留 R2）。
- [ ] 评分解析器的正负对照，至少覆盖迟发非 timeout、零分母、四舍五入边界及分面板退化。

## 五、五轮评审纪律

建议后续各轮采用以下审查重点，未通过前不得跳轮：

| 轮次 | 评审重点 | 状态 |
|---|---|---|
| R1 | 研究方向、逻辑与实验设计 | <badge color="warning">有条件批准</badge> |
| R2 | 整改闭合与实验合同 | 待送审 |
| R3 | 实现、权重绑定与评分验证 | 待送审 |
| R4 | 对抗性反例与可复现性 | 待送审 |
| R5 | 最终预注册冻结与执行授权 | 待送审 |

本轮仅依据你提供的完整 PLAN.md 进行内部一致性复算和研究设计审查，未读取原始 API JSON、仓库代码或独立运行官方 CLI，因此不对相关实现事实出具验证通过结论。

## 六、正式裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R1",
  "review_round": 1,
  "required_review_rounds": 5,
  "verdict": "APPROVE_WITH_CONDITIONS",
  "research_direction": "APPROVED",
  "experimental_design": "REVISION_REQUIRED",
  "training_authorization": "NOT_AUTHORIZED",
  "entry_submission_authorization": "NOT_AUTHORIZED",
  "p1_open": 12,
  "p2_open": 5,
  "next_gate": "R2_DOCUMENT_REVIEW"
}
```

**最终意见：H-E 值得研究，但优先解决机制识别与评价合同，而不是立即投入 120 分钟训练。尤其不能重演此前多轮训练后才发现指标口径和 checkpoint 选择存在问题的过程。**