# GPT 评审 R2 确认轮（会话 6b20bda2-ac64-83ea-ac80-3106f6e469e4，2026-12-15，part1 13336 + part2 1845，containment=true）

# R10-MARK-7f2a-ROUND2｜v3 整改验收

**评审身份：DuckBench 外部治理评审主席**

先给结论：v3 是一次实质性整改，不是简单修改措辞。上一轮最重要的三个设计缺陷——把未触及 clip 区误判为证伪、把有限剂量结果外推为任何剂量下无效、把机制增益与竞技增益混为一谈——均已得到正面回应。

但我发现了几个 v3 新暴露的问题，其中有两个尤其重要：

1. **8–39 面板不能直接称为独立、未使用过的确认面板。** 这个面板在此前 DuckBench 多轮实验中已经承担过确认和比较用途。
2. **机制判据和竞技判据仍有数学定义缺口。** 特别是 finish_t 的改善方向、机制正向置信区间，以及跌倒率非劣效边界。

因此，本轮不是重新评审战略，而是检查整改是否真正进入可执行、可复算的预注册合同。

## 一、8 项整改验收总表

| 编号 | 整改项目 | 验收结果 |
|---|---|---|
| P0-01 | 干预暴露量 | <badge color="warning">PARTIALLY_ADDRESSED</badge> |
| P0-02 | 删除跨剂量证伪 | <badge color="warning">PARTIALLY_ADDRESSED</badge> |
| P0-03 | 冻结最小有意义效应 | <badge color="warning">PARTIALLY_ADDRESSED</badge> |
| P0-04 | 三类判决拆分 | <badge color="warning">PARTIALLY_ADDRESSED</badge> |
| P0-05 | 冻结完整实验状态 | <badge color="warning">PARTIALLY_ADDRESSED</badge> |
| P0-06 | 全 episode 覆盖与证据等级 | <badge color="warning">PARTIALLY_ADDRESSED</badge> |
| P1-07 | 历史归因与证据等级 | <badge color="success">ADDRESSED</badge> |
| P1-08 | 预算与追加规则 | <badge color="warning">PARTIALLY_ADDRESSED</badge> |

<text color="secondary" size="xs">当前验收：1 项完整通过，7 项仍有冻结前的必改或补充事项。这里的 PARTIALLY 不意味着整改没有价值，而是尚未达到可执行合同的精度。</text>

---

## 二、逐项验收：P0-01 至 P1-08

### P0-01｜干预暴露量

<badge color="warning">PARTIALLY_ADDRESSED</badge>

**已落实：** 引入训练期原始 fwd 记录、d(v)、不同速度区间暴露率、累计干预强度和首次有效暴露时间，正确地将 >2.4 m/s 降为诊断指标。

**剩余问题一：d(v) 不一定等于实际奖励差。**

当前定义：

\[
d(v)=\operatorname{clip}(v,-0.5,2.8)
-\operatorname{clip}(v,-0.5,2.5)
\]

它计算的是两个 clip 输出之间的差，而不是必然等于实际进入优化器的奖励差。

奖励项可能还有权重、归一化或其他变换。应从实际 reward 实现中确定：

\[
\Delta r(v)=r_B(v)-r_A(v)
\]

要求：

- 同一个原始 transition 分别计算 A、B 两种配置的奖励项。
- 记录真实奖励项系数和最终差值。
- 保留 d(v) 作为几何暴露指标。
- 不将两臂不同轨迹上的 d(v) 直接解释为严格的因果配对收益。

**剩余问题二：首次暴露不等于有效学习剂量。**

例如：

- 第 2 分钟出现一个 2.51 m/s 的异常 transition；
- 后面 28 分钟都没有再次进入干预区。

按照首次暴露时间计算，剩余学习时间很长，但实际上几乎没有持续干预。

必须补充：

1. 每次 optimizer update 的有效暴露 transition 数。
2. 累计暴露 transition 数。
3. 累计实际奖励差值。
4. 有效暴露 episode 数及其占比。
5. 持续暴露的时间分布，而非只记录首次暴露。

**必改：** 将“有效暴露充分”变成可执行的预注册判据，不能留给实验结束后人工判断。

---

### P0-02｜删除跨剂量证伪

<badge color="warning">PARTIALLY_ADDRESSED</badge>

**已落实：** 明确删除“任何剂量下死”，引入 `INCONCLUSIVE_AT_DOSE`，并把科学结论和预算关闭分开。

但判决树存在一个内部冲突：

原文：

> 运行有效性核查（剂量/暴露/完成/评估覆盖）—不过→VOID

随后又规定：

> 暴露不足→INCONCLUSIVE_AT_DOSE。

如果暴露属于运行有效性门，暴露不足就会先被判 VOID。

必须拆成两个不同的门：

| 门 | 检查内容 | 失败结果 |
|---|---|---|
| Technical validity | 运行后端、训练时长、更新执行、日志完整、评估完整 | VOID |
| Intervention exposure | 是否获得足以检验 clip 假设的实际干预暴露 | INCONCLUSIVE_AT_DOSE |

这里还应区分：

- 训练未完成 30 分钟：技术或剂量执行无效。
- 训练完成 30 分钟，但几乎没有进入干预区：有效运行、信息量不足。
- 训练完成，干预暴露充分，但效应上界低于 MDE：FALSIFY_AT_DOSE。

三者不能混用。

**必改：** 重画判决树，将运行有效性与干预信息量分开。

---

### P0-03｜最小有意义效应

<badge color="warning">PARTIALLY_ADDRESSED</badge>

这是 v3 进步很大、但仍然不能冻结的地方。

已明确：

| 指标 | 当前设计值 |
|---|---:|
| 巡航平均速度 | +0.020 m/s |
| 高速占比 | +5 pp |
| finish_t | 改善 10 ms |
| 完成率、跌倒率 | 非劣效 |

同时采用了正确的核心证伪思想：

\[
CI_{\mathrm{upper}}(\Delta v)<0.020
\]

即置信区间上界已经排除最小有意义的正向增益，才允许判定当前剂量下没有达到目标量级的机制收益。

但有三个必须修正的地方。

**第一，缺少 MECHANISM_POSITIVE 的正式判据。**

建议明确：

令：

\[
\Delta v=\overline v_B-\overline v_A
\]

建议冻结以下三分法：

| 条件 | 判决 |
|---|---|
| 95% CI 下界 > +0.020 m/s | MECHANISM_POSITIVE |
| 95% CI 上界 < +0.020 m/s | FALSIFY_AT_DOSE |
| 其余情况 | INCONCLUSIVE |

这样才是对最小有意义效应的完整检验。

**第二，finish_t 的改善符号写反了。**

当前竞技门写：

> B−A ≥ 预注册门槛。

但是在 DuckBench 中，时间越低越好。

因此应明确：

\[
\Delta t=\overline{t_A}-\overline{t_B}
\]

正数才表示 B 比 A 快。

例如：

- A = 2.25 s
- B = 2.23 s
- 改善 = +20 ms

而原始的 B−A 是 −20 ms。

**第三，非劣效边界不能只写“不劣于 A”。**

完成率与跌倒率必须分别定义：

- 允许的最大跌倒率增加量；
- 允许的最大完成率下降量；
- 置信区间与对应非劣效检验口径。

否则即使 B 平均速度提高，也可能以明显增加跌倒为代价。

**必改：** 完成正向、负向、不确定三分法，修正 finish_t 符号，写死非劣效边界和置信区间方法。

---

### P0-04｜机制、竞技、预算三类判决拆分

<badge color="warning">PARTIALLY_ADDRESSED</badge>

**已落实：** 三个独立字段已经写入：

- `mechanism_verdict`
- `competition_verdict`
- `budget_verdict`

也正确允许：

`MECHANISM_POSITIVE + NO_GAIN + BUDGET_CLOSE`

这是非常重要的治理改进。

但字段拆分只是第一步，三个字段的判定合同仍未完全闭合。

重点是 EXPLOIT 门：

原文：

> ① B−A ≥ 预注册门槛；② B 装配同面板胜冻结现任。

这里至少存在两个问题：

1. B−A 对速度和时间的符号含义不同，必须分别定义。
2. “胜冻结现任”没有明确统计口径。

建议采用如下规则：

| 判决 | 必须满足的条件 |
|---|---|
| EXPLOIT | B 相对 A 达到预注册竞技改善门，B 装配相对现任达到独立竞技改善门，安全性非劣效 |
| EXPLORE_ONLY | B 相对 A 有改善，但 B 装配未达到现任替代门 |
| NO_GAIN | 有效实验中未取得预注册的竞技收益 |
| UNRESOLVED | 置信区间或评估覆盖不足以裁决 |

其中，B 装配与现任比较，应采用相同的 seed、环境版本、评估预算、best-16/32 聚合算法。

另外，建议将“胜现任”定义为：

- 预注册的成绩改善幅度；
- 配对置信区间；
- 赛制聚合指标；
- 跌倒率与完成率约束。

不能仅仅因为 B 的平均时间比现任低一点，就宣布 EXPLOIT。

**必改：** 明确各判决的数学方向及竞技替代门。

---

### P0-05｜完整实验状态冻结

<badge color="warning">PARTIALLY_ADDRESSED</badge>

这是本轮最容易被低估的整改项。

v3 已经明确了：

- warm start；
- 主要奖励参数；
- 学习率；
- KL；
- 初始化标准差；
- 训练时长；
- MLX；
- checkpoint 选择带；
- 训练 seed 的记录要求。

但这些还不足以确保单变量实验。

目前仍然缺少以下冻结对象：

| 项目 | 当前问题 | 冻结要求 |
|---|---|---|
| 初始权重 | 仅承诺记录 SHA | 实际 SHA256 写入 prereg |
| 训练 seed | 仅写“记入 prereg” | 具体整数及 A/B 配对规则 |
| 网络结构 | 未明确 | 完整结构配置及代码版本 |
| 优化器状态 | 未明确 | fresh optimizer 还是恢复状态 |
| 归一化统计 | 未明确 | 是否重置、初始值及更新规则 |
| 训练环境 | 未明确 | MuJoCo、环境资产及代码 commit |
| rollout/batch | 未明确 | 完整数值 |
| 训练更新 | 只冻结墙钟 | 更新次数、有效采样数和终止规则 |
| RNG | 未明确 | Python、NumPy、框架及环境随机数状态 |
| MLX | 仅检查 failures | 设备、运行时后端和实际计算设备 |
| checkpoint | 仅指定选择带 | 具体选优指标及选取频率 |

尤其要注意两点。

**第一，30 分钟不等于相同训练剂量。**

如果 A 训练 30 分钟产生 1000 次更新，B 训练 30 分钟产生 700 次更新，两臂并非等更新剂量。

应同时记录：

- wall-clock；
- environment transitions；
- optimizer updates；
- 每次更新的有效样本数。

主实验可以保留 30 分钟等墙钟设计，但必须披露实际剂量差异，不能事后把它解释为纯粹的 clip 效应。

**第二，MLX failures==0 不足以排除 CPU 回落。**

应有运行时设备身份或可审计的计算后端记录，不能仅依赖失败计数。

另外，`TS band 100-115 in-loop select-best` 需要明确具体选优指标，避免训练期间选择最优 checkpoint 的标准不清楚。

**必改：** 生成完整 resolved config、初始权重 SHA、代码 commit 和运行时环境清单，执行 A/B 配置自动 diff，唯一允许差异为 clip 上界。

---

### P0-06｜全 episode 覆盖与证据等级

<badge color="warning">PARTIALLY_ADDRESSED</badge>

v3 已经采纳：

- 全 episode 记账；
- 进入窗口 episode 数；
- 有效时长；
- 完成率；
- 跌倒率；
- seed 级配对 bootstrap；
- 单训练对证据等级 `SINGLE_TRAIN_PAIR_PROBE`。

这些都正确。

但我发现一个比一般统计细节更重要的问题。

#### P0-06a：8–39 不能作为全新独立确认面板

此前 DuckBench 多轮实验已经反复使用 8–39 面板，包括 r8 的确认性比较。

因此，v3 中：

> 8-39（不参与任何候选选择，兼作确认面板）

这句话存在历史口径问题。

可以说：

> 8–39 不参与本轮 R10 的 checkpoint 选择和臂间调参。

但不能说它从未参与过候选选择，更不能把它描述成全新的、独立的未见确认面板。

建议：

- 8–39：作为固定的历史可比评估面板。
- 100–115：继续作为训练期 checkpoint 选择面板。
- 新增从未参与历史候选选择的独立确认 seed 集：如果具备可用预算，则用于最终确认。

如果暂时没有新面板，必须把 R10 证据等级进一步明确为：

`SINGLE_TRAIN_PAIR_PROBE_WITH_REUSED_EVAL_PANEL`

不能宣称具有独立确认性。

这不是要求增加第二对训练实验，只是避免把历史反复使用的 seed 面板重新包装成盲测。

#### P0-06b：全 episode 记账还不等于没有幸存者偏差

当前主指标是 1.0–1.8 s 时间窗的平均速度。

但假设：

- A 有 32 个 episode，其中 30 个进入巡航窗口；
- B 有 32 个 episode，其中 18 个进入巡航窗口。

如果只对进入窗口的 episode 求平均，B 可能因为低速、早跌倒的 episode 被排除，反而显示更高的平均巡航速度。

即使报告了进入窗口数量，也没有自动消除这种选择偏差。

建议明确两个层次：

| 指标 | 解释 |
|---|---|
| 条件巡航速度 | 进入 1.0–1.8 s 窗口 episode 的速度，作为机制诊断 |
| 全 episode 运动收益 | 固定评估分母下的前进距离、有效运动时间及早期失败情况 |

可考虑将固定时间窗内的累计前进距离作为全 episode 主安全护栏；在窗口前跌倒的 episode 不得静默排除，应预先规定其后续位移处理方式。

这样才能区分：

- 真正提高了巡航速度；
- 仅仅改变了哪些 episode 有资格进入巡航统计。

**必改：** 8–39 面板重新定性，并明确未进入窗口 episode 的统计处理。

---

### P1-07｜历史归因与证据等级

<badge color="success">ADDRESSED</badge>

这一项通过。

v3 的改进是正确的：

1. `CLOSED_TESTED_SCOPE` 不再暗示全局证伪。
2. `0.05 为已测梯子中最佳候选`，不再称全局最优。
3. 随机权重失败不等于所有 from-scratch 方式被证伪。
4. A3 改为适用范围受限的历史经验结论。
5. r65 的 VOID 不计入有效复现次数。
6. 明确 A3 属于跨实验方向一致性证据，而非同一干预的独立重复。
7. 将 A3 定位为 `BUDGET_CLOSED`，而不是科学上证明所有续训无效。

尤其赞同这句话：

> 该结论不代表所有未测试奖励参数或训练方法已被证明无效。

它准确区分了科学证据和预算管理。

有一项档案工作可以继续进行：补齐“零改动续训也出现退化”的具体 run ID、配置及有效性状态，以便历史账本能够独立复算。

但这项不构成 R10 换面方案冻结的阻断条件，符合 v3 的处理方式。

---

### P1-08｜预算与追加规则

<badge color="warning">PARTIALLY_ADDRESSED</badge>

v3 已经把预算表达得比 v2 清楚：

- 基础 A/B 各 30 分钟；
- 最多一次条件追加；
- 90 分钟及以上不授权；
- Face C 为默认后续方向；
- 追加需要 GPT 复审。

但我发现一个需要消除的预算歧义。

当前：

> 总训练预算 120 min = A 30 + B 30 + 至多一次 60 min 累计剂量条件资格。

我理解你的真实意图是：

<box border radius="lg" padding={3} gap={3}>
  <title size="md">建议明确的剂量账本</title>
  <grid columns={2} gap={2}>
    <grid-item>
      <box background="surface-secondary" radius="md" padding={3}>
        **A 臂**

        <title size="2xl" tabularNums={true}>30 min</title>
        <caption>基础剂量</caption>
      </box>
    </grid-item>
    <grid-item>
      <box background="surface-secondary" radius="md" padding={3}>
        **B 臂**

        <title size="2xl" tabularNums={true}>30 min</title>
        <caption>基础剂量</caption>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={3}>
        **A 臂追加**

        <title size="2xl" tabularNums={true}>+30 min</title>
        <caption>从 30 min checkpoint 继续</caption>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={3}>
        **B 臂追加**

        <title size="2xl" tabularNums={true}>+30 min</title>
        <caption>从 30 min checkpoint 继续</caption>
      </box>
    </grid-item>
  </grid>
  <divider/>
  <row align="center">
    **总训练时间上限**
    <spacer/>
    <title size="2xl" tabularNums={true}>120 min</title>
  </row>
  <caption>这里的 120 min 是 A+B 的累计训练时间，不是墙钟时间。</caption>
</box>

如果我的理解正确，必须明确写出：

- 追加不是给 B 单独增加 60 分钟。
- A、B 均从各自的 30 分钟 checkpoint 继续。
- 每臂最多累计 60 分钟。
- 追加资格只有一次。
- 追加前必须经过独立复审。
- 追加后不得再次申请 90 分钟及以上的剂量。

第二个问题是墙钟预算。

上一轮我建议的是 120 分钟硬墙钟预算，包含预检、训练、评估和归档。

v3 改成了：

> 墙钟 ~2–4 h 含面板。

这可以作为合理的执行时间估计，但它不再是硬上限。

我建议分开冻结：

| 预算类别 | 建议定义 |
|---|---|
| 训练计算预算 | 120 min 硬上限 |
| 墙钟预算 | 单独给出预检、训练、评估及归档的硬上限 |
| 超时处理 | 不缩减确认面板，不放宽门槛，转 INCOMPLETE_BUDGET |

**必改：** 明确追加的两臂剂量分配，并区分训练预算与墙钟预算。

---

## 三、Q1–Q5 落实情况

| 问题 | 验收 | 依据 |
|---|---|---|
| Q1：stock walker 唯一 warm start | <badge color="success">ADDRESSED</badge> | 唯一选择明确，其他三类起点的 HOLD/CLOSED/PROHIBITED 状态均已记录。 |
| Q2：机制读数替代绝对 viability | <badge color="success">ADDRESSED</badge> | 已采用实验有效性、机制成立性、竞技价值三层判决，不再要求无历史依据的绝对成绩门。 |
| Q3：Face B 排序 | <badge color="success">ADDRESSED</badge> | Face B 延后；Face A 失败仅导致资源 HOLD，不构成 Face B 的科学证伪。 |
| Q4：Face C 默认 | <badge color="success">ADDRESSED</badge> | 明确为资源政策默认，而非未经量化验证的期望收益结论。 |
| Q5：60 min 双倍剂量 | <badge color="warning">PARTIALLY_ADDRESSED</badge> | 已限制为一次条件追加，但没有把两臂各自追加 30 分钟写成无歧义的执行合同。 |

### Q1：通过

我认可 stock walker 是本轮唯一合法起点。

需要注意，`hurdles-fast-walker@1` 仍然属于 warm start，不应把 R10 描述成完全随机初始化的 from-scratch 实验。

### Q2：通过

这是正确的方向。

没有绝对成绩 viability 门，不意味着没有实验有效性门。v3 已经完成这个概念转换。

具体的有效暴露阈值仍属于 P0-01 的待完成工作，不影响 Q2 的政策决策已经落实。

### Q3：通过

Face B 独立保留为 OPEN_HYPOTHESIS。

我特别认可这一条：

> Face A 失败后 Face B 因资源原因 HOLD，不得记录为 FALSIFY。

这是正确的科学治理纪律。

### Q4：通过

Face C 是资源默认方向，不是数学意义上已经证明期望值最高的路线。

接受。

### Q5：部分通过

需要补充：

- 追加必须同时作用于 A、B。
- 每臂从 30 min 累计到 60 min。
- 追加总计增加 60 training-minutes，而不是每臂再增加 60 分钟。
- 必须明确追加从哪个 checkpoint 恢复。
- 追加资格只允许一次，不允许在追加之后再次申请剂量升级。

完成这些内容即可通过。

---

## 四、v3 新发现的三个重要问题

这些不是简单的文字润色，而是验收过程中发现的额外事项。

### 1. 竞技面板的历史使用问题

这是我认为本轮最值得认真处理的新增问题。

此前 8–39 已被多轮 DuckBench 实验用于比较与确认，包括 r8 等历史轮次。

因此，建议修订：

<box border radius="lg" padding={3} gap={2}>
  **当前错误表述**

  “8–39 不参与任何候选选择，兼作确认面板。”

  <divider/>
  **建议改成**

  “8–39 是历史固定评估面板，本轮不参与 R10 的 checkpoint 选择及臂间调参，但不属于从未使用过的独立盲测面板。R10 的机制结论按 SINGLE_TRAIN_PAIR_PROBE_WITH_REUSED_EVAL_PANEL 记录。”

  <divider/>
  **竞技部署限制**

  未经独立新 seed 面板确认，不得仅凭 8–39 的结果宣布获得了独立确认的竞技优势。
</box>

这里需要纠正一个隐含假设：上一轮我要求 8–39 不参与本轮候选选择，但结合此前实验记录，不能把这一要求理解成它是从未被使用过的全新面板。

这不会使 R10 失去研究价值，但会限制证据等级。

### 2. 全 episode 主指标的估计对象仍然不清楚

建议冻结以下统计定义：

- 主要机制指标：进入固定巡航窗口的条件速度，明确其条件性。
- 主要安全护栏：所有预注册 episode 的窗口进入率、完成率和跌倒率。
- 全 episode 运动指标：固定评估分母下的前进距离或固定窗口累计位移，预先定义早期跌倒后的处理方式。
- 佐证指标：高速占比。

不要把条件巡航速度直接叫作全 episode 平均速度。

这样既保留了速度机制研究的价值，也不会把失败 episode 从统计中悄悄消失。

### 3. 官方缺口分解仍有 5.195 ms 未解释

按 v3 提供的数字：

\[
16.4+9.5+14.8+2.3=43.0\text{ ms}
\]

但官方总缺口是：

\[
48.195\text{ ms}
\]

差额：

\[
48.195-43.0=5.195\text{ ms}
\]

这不一定意味着计算错误，因为 24 条回放的分段均值与官方榜单成绩可能具有不同聚合口径。

但必须明确说明：

- 哪些距离段尚未分解；
- 是否存在不同样本集；
- 是否存在统计量聚合差异；
- 是否为测量与四舍五入误差。

建议将结论改成：

> 已解释的巡航段差异为 40.7 ms，最后半米差异为 2.3 ms；其余 5.195 ms 尚未在上述分段中分配。现有证据支持巡航段为主要优化方向，但不是完整的官方缺口恒等分解。

这不改变 Face A 的研究价值，但可以避免把局部证据写成完整归因。

---

# 五、最终总判决

<box border={{size:1,color:"#d97706"}} radius="lg" padding={3} gap={2}>
  <row align="center" justify="between">
    <title size="xl">REVISE</title>
    <badge color="warning">暂不冻结</badge>
  </row>
  **v3 方向正确，但尚未达到可直接冻结 prereg 的标准。**

  不否定 Face A，不要求重做五轮战略评审，也不要求追加训练实验。只要求把统计定义、运行合同和预算边界补齐。
</box>

## 1. 冻结前必改清单

我将剩余工作压缩成六项，避免再次扩大整改范围。

| 优先级 | 必改事项 | 验收标准 |
|---|---|---|
| P0-1 | 干预暴露 | 实际奖励差、持续暴露量、充分暴露判据均可计算 |
| P0-2 | 判决树 | VOID 与 INCONCLUSIVE_AT_DOSE 完全分离 |
| P0-3 | 统计合同 | 正向、证伪、不确定三分法；修正时间差符号；冻结非劣效边界 |
| P0-4 | 竞技合同 | EXPLOIT 的现任比较及独立确认条件明确 |
| P0-5 | 运行冻结 | 初始权重、seed、配置、优化器、环境、设备和代码哈希完整 |
| P0-6 | 评估合同 | 8–39 降级为历史复用面板；全 episode 统计估计对象明确 |

P1-08 再补充两项：

- 明确 A/B 各追加 30 分钟，累计各 60 分钟。
- 明确 120 分钟是训练预算，另外设定整个工作流的墙钟硬上限。我建议采用 4 小时，超时不缩减面板、不放宽判据。

另需明确 Q5 的追加资格究竟仅限暴露不足，还是也包含机制正向但竞技收益尚未兑现、且存在预注册可检验解释的情况。不要在实验后自由扩大追加资格。

## 2. 我建议最终冻结的实验定位

<box border radius="lg" padding={3} gap={2}>
  <title size="lg">R10：Formative Clip Bounded Probe</title>
  <badge color="success">研究方向批准</badge>
  **研究问题**

  在 stock walker 的 formative 训练阶段，从第一分钟将 fwd clip 上限由 2.5 提高到 2.8，是否能在相同训练配方下改变巡航速度分布？

  **实验规模**

  - 一个共同 warm start。
  - A/B 两个训练臂。
  - 每臂基础 30 分钟。
  - 单训练 seed 配对探针。
  - 一次有条件的双臂追加资格。
  - 总训练预算不超过 120 分钟。

  **证据等级**

  `SINGLE_TRAIN_PAIR_PROBE_WITH_REUSED_EVAL_PANEL`

  **不回答的问题**

  - 不证明 formative 干预普遍优于收敛端干预。
  - 不证明所有续训路径均已失败。
  - 不证明步态频率差就是速度差的原因。
  - 不证明一次机制增益必然带来赛事排名提升。

  **后续资源策略**

  Face C DEFAULT；Face B 保留独立研究假设。
</box>

## 3. 下一轮验收方式

我建议不要再做完整五轮。

v3 已经解决了大部分战略问题。下一轮只做一次针对性终审，严格检查：

1. 修改后的 prereg 判决树和数学判据。
2. A/B resolved config 的差异清单。
3. 训练期暴露仪表的工程可行性证明。
4. 评估面板与全 episode 统计定义。
5. 训练预算及追加规则。

这五项全部闭合后，直接给 GO 或 REVISE。

**最终裁决：REVISE，不授权 simulate，不授权训练发射。**

我对 R10 的态度没有改变：值得做，但只能做一次真正有信息量的机制探针。Sprint 已经达标、排名第三，不能为了追逐剩余 48 ms 而重新陷入无边界的训练循环。

这次应该把研究问题回答清楚，然后把资源交还给 Face C。<MemoryCite />