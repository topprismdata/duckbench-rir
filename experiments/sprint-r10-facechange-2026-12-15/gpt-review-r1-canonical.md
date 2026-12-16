# GPT 评审 R1（会话 6b20bda2-ac64-83ea-ac80-3106f6e469e4，2026-12-15，part1 30748 字符 + part2 8787 字符，containment=true，part2 为 re-stream 子集，仅存 part1）

# R10-MARK-7f2a｜Sprint R10 换面提案 v2 · 五轮递进评审

**评审身份：DuckBench 外部治理评审主席**  
**评审对象：R10 方案草案 v2，尚未冻结的预注册设计**

本轮评审严格区分三个问题：

- **机制成立性**：在步态形成阶段抬高 clip 天花板，能否改变策略的巡航速度分布？
- **竞技有效性**：这种改变能否转化为官方计分口径下的成绩改善？
- **资源合理性**：在 Sprint 已达标、官方排名第三的情况下，是否值得继续投入算力？

三个问题不能相互替代。尤其不能把机制成立直接解释为竞技增益，也不能把有限剂量下的实验失败解释为整个研究方向被证伪。

本次属于基于送审材料的独立设计评审，不是对官方榜单、原始回放、历史训练日志及仓库代码的独立复算验收。

---

# 第 1 轮：事实与内部一致性

<row align="center">
  <badge color="warning">CONCERN</badge>
  **核心事实基本自洽，但历史归因仍存在过度外推。**
</row>

## 1.1 官方成绩与缺口分解

<grid columns={3} gap={3}>
  <grid-item>
    <caption>我方官方成绩 · 第 3</caption>
    <title size="2xl" tabularNums={true}>2.217350 s</title>
  </grid-item>
  <grid-item>
    <caption>官方榜首</caption>
    <title size="2xl" tabularNums={true}>2.169155 s</title>
  </grid-item>
  <grid-item>
    <caption>剩余缺口</caption>
    <title size="2xl" color="warning" tabularNums={true}>48.195 ms</title>
  </grid-item>
</grid>

<box border radius="lg" padding={3} gap={2}>
  **当前缺口的空间分布**
  {#each [{name:"1.0–2.0 m",v:16.4},{name:"2.0–3.0 m",v:9.5},{name:"3.0–4.0 m",v:14.8},{name:"最后半米",v:2.3},{name:"其余未分解差额",v:5.195}] as item}
    <row align="center">
      <text size="sm" width="115px">{item.name}</text>
      <box flex={1}>
        <box height={19} radius="sm" background="#80808018">
          <box height={19} radius="sm" width={`${item.v/16.4*100}%`} background={item.name==="最后半米"?"#9ca3af":item.name==="其余未分解差额"?"#b6b6b6":"#527fae"}/>
        </box>
      </box>
      <text weight="medium" tabularNums={true} size="sm" width="78px" textAlign="end">{item.v.toFixed(1)} ms</text>
    </row>
  {/each}
  <divider/>
  <row align="center">
    <caption>1.0–4.0 m 巡航段合计</caption>
    <spacer/>
    <title size="lg" tabularNums={true}>40.7 ms</title>
  </row>
  <caption>相当于官方缺口的 84.4%，但须以回放分解和官方成绩具有相同聚合口径为前提。</caption>
</box>

数字计算正确。旧 K70 的进线段归因不再作为当前主攻方向，也符合血统经过 finish 装配优化之后的现状。

但应修改两处：

第一，确认 24 条公开回放的分段时间与官方成绩的聚合口径是否一致。若不是同一批次、同一统计量，则 84.4% 只能称为量级参照，不能作为严格的缺口归因比例。

第二，将“缺口在巡航段，不在最后半米”改为“当前已测缺口主要集中在巡航段，最后半米不是优先优化对象”。后者不会错误排除剩余的 finish 优化空间。

## 1.2 A3 历史结论仍然过强

草案虽然已经撤回“单旋钮奖励空间已穷尽”，但保留了另一个同类问题：

> 对 dd1af460 收敛血统的任何续训（含零改动）都净负。

这个全称命题并未被现有实验建立。

| 主张 | 评审裁定 |
|---|---|
| 已测收敛血统续训实验呈净负 | 成立，限已测条件 |
| 当前续训路径不值得优先投入 | 合理的治理决定 |
| 未测试旋钮必然先付出 5–44 ms 代价 | 不成立 |
| formative 重启可能避开 A3 | 合理假设 |
| formative 重启大概率没有 A3 代价 | 尚无充分证据 |
| formative 是唯一可能逃逸 A3 的路径 | 未建立 |

尤其是 r65、r8、r9-A 并非完全相同干预的独立重复实验，更适合称为**跨实验的方向一致性证据**。

此前 r65 还存在运行无效与完成后负增益两种记录，需要明确对应的 run ID，避免将 VOID 运行计入有效复现次数。

**建议替换 A3 核心表述：**

> 在已测试的收敛血统、训练剂量、学习配置和干预条件下，续训未产生稳定净增益，且零改动续训也出现退化。因此，本阶段不再为该类路径分配探索预算。该结论不代表所有未测试奖励参数或训练方法已被证明无效。

## 1.3 已关闭面的证据等级需要统一

目前“已关闭”混合了多种性质不同的裁决。

| 杠杆 | 建议冻结状态 |
|---|---|
| w_smooth 梯子 | CLOSED_TESTED_SCOPE |
| clip 2.8 收敛端续训 | CLOSED_TESTED_SCOPE |
| fast_q | ANALYTICAL_DEPRIORITIZED |
| 黑盒 ES | SEARCH_NEGATIVE |
| head_pitch | SELECTION_BIAS_CONFIRMED |
| 随机权重重启 | CLOSED_TESTED_SCOPE |
| A3 收敛端续训 | BUDGET_CLOSED |

其中，`w_smooth=0.05` 应称为已测梯子中的最佳候选，而非全局最优值。随机权重实验失败，也不等于所有 from-scratch 训练方式已被证伪。

此外，标题仍然写“草案 v1”，正文为 v2，须统一版本。

**第 1 轮结论：CONCERN。** 不需要推翻换面方向，但必须在冻结前修正证据等级与历史结论的适用范围。

---

# 第 2 轮：机制与实验设计

<row align="center">
  <badge color="danger">FAIL</badge>
  **研究假设有价值，但目前的信息量护栏不足以支撑机制证伪。**
</row>

这是五轮评审中最关键的一轮。

## 2.1 Face A 的机制假设值得测试

当前速度分布确实提供了比盲目调整奖励权重更有针对性的研究入口。

<card gap={3}>
  <title size="md">巡航速度差距（1.0–1.8 s）</title>
  <grid columns={2}>
    <grid-item>
      <caption>我方平均速度</caption>
      <title size="xl" tabularNums={true}>2.418 m/s</title>
    </grid-item>
    <grid-item>
      <caption>冠军平均速度</caption>
      <title size="xl" tabularNums={true}>2.460 m/s</title>
    </grid-item>
  </grid>
  **速度超过 2.5 m/s 的样本占比**
  {#each [{n:"我方",v:39.6,c:"#527fae"},{n:"冠军",v:52.2,c:"#29966e"}] as a}
    <row align="center">
      <text size="sm" width="42px">{a.n}</text>
      <box flex={1} radius="sm" background="#88888818" height={26}>
        <box radius="sm" background={a.c} width={`${a.v}%`} height={26}/>
      </box>
      <text weight="medium" tabularNums={true} width="55px" textAlign="end">{a.v}%</text>
    </row>
  {/each}
  <caption>平均速度相差 0.042 m/s；高速占比相差 12.6 个百分点。</caption>
</card>

Face A 的逻辑不是简单地认为奖励越大、跑得越快，而是尝试在步态尚未形成时，改变策略对高速状态的优化激励。这个机制方向值得保留。

但草案中的“恢复上升梯度”需要更精确。对于 RL，clip 改变的是即时奖励对速度的边际敏感性，并不意味着策略梯度必然增加，更不意味着步态一定会变快。

<card gap={2}>
  <title size="md">Clip 天花板改变了什么</title>
  <svg viewBox="0 0 340 228" width="100%">
    <rect x="204" y="20" width="51" height="166" fill="#d97706" opacity="0.10"/>
    {#each [1.8,2.0,2.2,2.4,2.6,2.8] as y}
      <line x1="40" x2="323" y1={186-(y-1.8)*138} y2={186-(y-1.8)*138} stroke="currentColor" opacity=".09"/>
      <text x="33" y={190-(y-1.8)*138} fontSize="10" fill="currentColor" textAnchor="end">{y.toFixed(1)}</text>
    {/each}
    <path d="M40 20 V186 H324" stroke="currentColor" strokeOpacity=".6" fill="none"/>
    <path d="M40 186 L204 89.4 L323 89.4" fill="none" stroke="#527fae" strokeWidth="3" strokeLinejoin="round"/>
    <path d="M40 186 L255 48 L323 48" fill="none" stroke="#29966e" strokeWidth="2.8" strokeDasharray="6 3" strokeLinejoin="round"/>
    <line x1="204" x2="204" y1="20" y2="186" stroke="currentColor" opacity=".35" strokeDasharray="3 4"/>
    <line x1="255" x2="255" y1="20" y2="186" stroke="currentColor" opacity=".35" strokeDasharray="3 4"/>
    {#each [{x:40,v:"1.8"},{x:134,v:"2.2"},{x:204,v:"2.5"},{x:255,v:"2.8"},{x:323,v:"3.1"}] as p}
      <text x={p.x} y="202" textAnchor="middle" fill="currentColor" fontSize="10">{p.v}</text>
    {/each}
    <text x="42" y="12" fontSize="10" fill="currentColor">clip(fwd)</text>
    <text x="180" y="222" textAnchor="middle" fontSize="10" fill="currentColor">实际 fwd (m/s)</text>
    <text x="317" y="40" textAnchor="end" fontSize="11" fill="#29966e">B：2.8</text>
    <text x="317" y="103" textAnchor="end" fontSize="11" fill="#527fae">A：2.5</text>
  </svg>
  <caption>2.5–2.8 m/s 是两种奖励边际敏感性不同的区间；超过 2.8 后两臂均饱和，但奖励值仍相差 0.3（乘以对应权重前）。</caption>
</card>

## 2.2 单变量设计：接受 stock walker，但必须冻结完整实验状态

选择 `hurdles-fast-walker@1` 作为共同 warm start 合理。

不过，这不是严格意义上的 from-scratch，而是**相对于 Sprint 专门化血统的早期 warm start**。

两臂共同冻结的内容应至少包括以下项目：

| 冻结对象 | 必须满足 |
|---|---|
| 初始权重 | 同一文件、同一 SHA256 |
| 网络结构 | 完全一致 |
| 奖励函数 | 仅 fwd 上界 2.5/2.8 不同 |
| 优化器 | 初始状态及重置方式一致 |
| 归一化统计 | 初始状态一致 |
| 学习率、KL、batch | 同一配置 |
| 训练随机种子 | 两臂使用相同预注册 seed |
| 评估面板 | 相同 seed、环境与版本 |
| 训练剂量 | 同时记录墙钟、environment steps、optimizer updates |
| checkpoint 选择 | 预先指定，不事后挑最佳 |
| 硬件与后端 | 一致，禁止隐式 MLX→CPU 回落 |

所谓“逐字节沿用 r9 配方”，应落实为配置展开后的自动 diff，而不能只比较 Python 配置文件。继承项、运行时默认值、优化器状态都有可能引入额外变化。

另外，如果两臂都训练 30 分钟，但实际采样步数或更新次数不同，就只能声称等墙钟剂量，不能声称严格等训练剂量。

## 2.3 R10 不是严格的早期/晚期因果交互实验

<box border radius="lg" padding={3} gap={3}>
  <title size="md">现有实验矩阵</title>
  <grid columns={2} gap={2}>
    <grid-item>
      <box background="surface-secondary" radius="md" padding={3}>
        <caption>r9 · 收敛阶段</caption>
        **A：clip 2.5**

        <text size="sm">历史续训对照</text>
      </box>
    </grid-item>
    <grid-item>
      <box background="surface-secondary" radius="md" padding={3}>
        <caption>r9 · 收敛阶段</caption>
        **B：clip 2.8**

        <text size="sm" color="danger">未取得净增益</text>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={3}>
        <caption>R10 · formative 阶段</caption>
        **A：clip 2.5**

        <text size="sm">拟执行对照</text>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={3}>
        <caption>R10 · formative 阶段</caption>
        **B：clip 2.8**

        <text size="sm">拟执行干预</text>
      </box>
    </grid-item>
  </grid>
  <caption>R10 内部 A/B 可以检验早期 warm start 下的 clip 干预效果；跨 r9/R10 比较只能作为阶段差异的探索性证据。</caption>
</box>

草案认为：

> 同一变量，唯一区别是从第一分钟生效还是第 N 小时生效。

这不准确。r9 与 R10 的初始权重、状态访问分布、训练历史及优化器条件均可能不同。

R10 可以检验“clip 在早期血统中是否有效”，但不能单凭这一对实验证明“生效时间是 r9 和 R10 结果不同的唯一原因”。

考虑到预算，不要求追加完整的交互效应实验，只要求降低结论强度。

## 2.4 P0 缺陷：>2.4 m/s 不是 clip 咬合证据

这是当前方案必须整改的第一处 P0。

考虑以下反例：

| 情况 | A 臂 | B 臂 |
|---|---:|---:|
| 巡航速度范围 | 2.41–2.49 | 2.41–2.49 |
| >2.4 m/s 占比 | 100% | 100% |
| >2.5 m/s 占比 | 0% | 0% |
| clip 干预实际触发 | 否 | 否 |

按照草案，两臂咬合占比均大于零，且速度分布无位移，便可能判定机制被证伪。

事实上，两臂的奖励函数在全部访问状态下完全一致。这个实验根本没有有效检验 clip 干预。

### 建议改为直接测量奖励干预暴露量

在训练期间，对实际进入奖励函数的原始 `fwd` 变量计算：

\[
d(v)=\operatorname{clip}(v,-0.5,2.8)
-\operatorname{clip}(v,-0.5,2.5)
\]

即：

\[
d(v)=
\begin{cases}
0 & v\leq2.5\\
v-2.5 & 2.5<v<2.8\\
0.3 & v\geq2.8
\end{cases}
\]

这是同一条已访问 transition 在两种奖励配置下的即时奖励项差异，不是策略层面的反事实收益估计。

{@body const [v,setV] = DIL.useState(2.65)}
<card gap={3}>
  <title size="md">奖励干预暴露量演示</title>
  <row align="center">
    <caption>实际 fwd 速度</caption>
    <spacer/>
    <title size="lg" tabularNums={true}>{v.toFixed(2)} m/s</title>
  </row>
  <slider min={2.3} max={3.1} step={0.01} value={v} onChange={setV} marks={[{value:2.3,label:"2.3"},{value:2.5,label:"2.5"},{value:2.8,label:"2.8"},{value:3.1,label:"3.1"}]}/>
  <grid columns={3}>
    <grid-item>
      <caption>A：clip 2.5</caption>
      <title size="lg" tabularNums={true}>{Math.min(v,2.5).toFixed(2)}</title>
    </grid-item>
    <grid-item>
      <caption>B：clip 2.8</caption>
      <title size="lg" tabularNums={true}>{Math.min(v,2.8).toFixed(2)}</title>
    </grid-item>
    <grid-item>
      <caption>实际奖励项差异</caption>
      <title size="lg" color={v>2.5?"success":"secondary"} tabularNums={true}>{(Math.min(v,2.8)-Math.min(v,2.5)).toFixed(2)}</title>
    </grid-item>
  </grid>
  <box background="surface-secondary" radius="md" padding={2}>
    <text size="sm">{v<=2.5?"尚未触发 clip 干预，两种配置的即时奖励完全相同。":v<2.8?"进入有效干预区间，B 臂仍然具有速度边际奖励。":"两臂均进入饱和区间，奖励值存在差异，但均不再随速度增加。"}</text>
  </box>
  <caption>演示未乘以奖励权重，也不包含其他奖励项。</caption>
</card>

必须新增以下日志：

| 指标 | 作用 |
|---|---|
| `P(fwd > 2.4)` | 接近干预区的诊断指标 |
| `P(fwd > 2.5)` | 实际奖励差异暴露率 |
| `P(2.5 < fwd < 2.8)` | 边际敏感性差异暴露率 |
| `P(fwd ≥ 2.8)` | 新天花板饱和率 |
| `mean(d(fwd))` | 平均奖励干预强度 |
| `sum(d(fwd))` | 累计潜在奖励项差异 |
| 首次有效暴露对应的更新步 | 剩余有效学习剂量 |
| 各时间窗口暴露 episode 数 | 排除极少数异常帧触发 |

不能只在训练结束后，通过 TS 回放统计这些指标。需要采集训练过程中实际送入奖励函数的数值，因为最终策略进入高速区，不代表它在形成阶段已经获得足够的干预。

同样，不应把“两臂均须达到有效暴露”作为机械的必要条件：例如 A 臂长期接近天花板、B 臂率先越过天花板，本身可能就是干预效果。应结合两臂各自的训练暴露历史及首次分化时间来判断。

## 2.5 主读数还缺少训练随机性与幸存者偏差控制

需要区分：

| 层级 | 当前设计能回答什么 |
|---|---|
| 32 个评估 seed | 两个已训练策略在不同环境实例中的表现差异 |
| 1 对训练 seed | 一次配对训练产生的干预结果 |
| 多对训练 seed | 干预对训练结果是否具有可重复性 |

32 个评估 seed 不等于 32 次独立训练实验。即使配对评估置信区间非常漂亮，也不能据此断言 formative clip 干预具有普遍稳定的效果。

本轮可以接受一对训练作为有界探索，但应明确其证据等级为 `SINGLE_TRAIN_PAIR_PROBE`。

另外，主读数不能只对成功完成比赛或存活至 1.8 s 的 episode 求平均。否则更激进、更容易跌倒的策略，反而可能显示出更高的巡航速度。

建议保留时间窗口 1.0–1.8 s 作为主诊断，同时报告距离窗口 1.0–4.0 m，并同步披露进入窗口的 episode 数、有效时长、完成率和跌倒率。

**第 2 轮结论：FAIL。** Face A 机制合理，但必须修复干预暴露量、有效学习剂量、实验状态冻结及评估样本偏差问题。

---

# 第 3 轮：判据与 STOP 规则

<row align="center">
  <badge color="danger">FAIL</badge>
  **现有三分支不完备，且存在把统计证据不足误读为机制证伪的路径。**
</row>

## 3.1 P0 缺陷：有限剂量不能证伪所有剂量

草案中最需要删除的一句话是：

> 两臂咬合占比 >0 且 B−A 分布无位移 → face 证伪，任何剂量下死。

即使修正了 clip 暴露量，这句话仍不成立。

假设两臂在第 28 分钟才进入有效干预区，那么名义训练剂量为 30 分钟，实际干预学习时间可能只有 2 分钟。

即使干预从第 5 分钟就充分生效，一次 30 分钟训练未观察到增益，也不能证明第 60 分钟或第 90 分钟不会出现增益。

正确的治理方式是区分：

- **科学裁决**：在当前初始条件、剂量及干预暴露下，未获得预注册的机制增益。
- **资源裁决**：由于机会成本，不再为该路径追加训练预算。

允许一个尚未被彻底证伪的假设因经济性原因关闭。这比强行制造科学证伪更加严谨。

## 3.2 预注册必须定义“无位移”

以下四种结果不是同一件事：

| 结果 | 正确解释 |
|---|---|
| B−A 点估计接近零 | 观察到的差异很小 |
| 置信区间包含零 | 无法排除零效应 |
| 置信区间很宽 | 检验信息不足 |
| 整个置信区间落入预注册等效区间 | 有证据支持不存在达到指定量级的差异 |

目前草案没有规定多大幅度的速度变化才有实际研究意义。

建议采用如下候选门槛，冻结前根据已有历史面板噪声复核：

| 指标 | 建议的最小有意义增益 |
|---|---:|
| 巡航 mean speed | +0.020 m/s |
| >2.5 m/s 占比 | +5 个百分点 |
| 配对 finish_t | 改善至少 10 ms |
| 完成率、跌倒率 | 不突破预注册非劣效边界 |

前两个数值并非现有实验证明的最优阈值，而是依据当前差距提出的设计建议：分别对应约 48% 的平均巡航速度差和约 40% 的高速占比差。

建议将平均巡航速度设为机制主指标，高速占比设为方向一致性佐证，避免事后从两项中任选一项宣布成功。

对于机制负结果，可采用等效检验，或者更直接地检验置信区间上界是否排除了预先定义的有意义正向增益。两种口径对应不同结论，应在冻结时明确选定。

置信区间可以使用评估 seed 为单位的配对 bootstrap，但必须注明它反映的是固定训练产物的评估不确定性，而非跨训练随机性的全部不确定性。

## 3.3 推荐判决树：机制与竞技双轨

<card gap={2}>
  <svg viewBox="0 0 340 510" width="100%">
    <rect x="70" y="5" width="200" height="38" rx="7" fill="#88888816" stroke="#88888860"/>
    <text x="170" y="28" fontSize="12" fontWeight="600" fill="currentColor" textAnchor="middle">运行有效性与剂量核查</text>
    <path d="M170 43 V70 M170 56 H286 V70" fill="none" stroke="currentColor" opacity=".45"/>
    <text x="155" y="61" fontSize="10" fill="currentColor" textAnchor="end">通过</text>
    <rect x="246" y="70" width="88" height="44" rx="6" fill="#dc262610" stroke="#dc262660"/>
    <text x="290" y="87" fontSize="10" fill="#dc2626" textAnchor="middle">VOID</text>
    <text x="290" y="103" fontSize="10" fill="currentColor" textAnchor="middle">运行无效</text>
    <rect x="54" y="70" width="170" height="44" rx="7" fill="#88888816" stroke="#88888860"/>
    <text x="139" y="88" fontSize="12" fontWeight="600" fill="currentColor" textAnchor="middle">有效干预暴露充分？</text>
    <text x="139" y="103" fontSize="10" fill="currentColor" textAnchor="middle">暴露强度 × 学习剂量</text>
    <path d="M139 114 V152 M139 132 H272 V152" fill="none" stroke="currentColor" opacity=".45"/>
    <text x="126" y="143" fontSize="10" fill="currentColor" textAnchor="end">是</text>
    <text x="251" y="127" fontSize="10" fill="currentColor">否</text>
    <rect x="221" y="152" width="113" height="54" rx="7" fill="#d9770612" stroke="#d9770660"/>
    <text x="277.5" y="170" fontSize="9.5" fontWeight="600" fill="#c08025" textAnchor="middle">INCONCLUSIVE</text>
    <text x="277.5" y="184" fontSize="10" fill="#c08025" textAnchor="middle">AT_DOSE</text>
    <text x="277.5" y="198" fontSize="10" fill="currentColor" textAnchor="middle">剂量不足</text>
    <rect x="54" y="152" width="150" height="54" rx="7" fill="#88888816" stroke="#88888860"/>
    <text x="129" y="174" fontSize="12" fontWeight="600" fill="currentColor" textAnchor="middle">机制效应判定</text>
    <text x="129" y="192" fontSize="10" fill="currentColor" textAnchor="middle">效应量及其置信区间</text>
    <path d="M129 206 V232 M53 232 H280 M53 232 V251 M169 232 V251 M280 232 V251" fill="none" stroke="currentColor" opacity=".45"/>
    <rect x="3" y="251" width="105" height="58" rx="7" fill="#88888812" stroke="#88888860"/>
    <text x="55.5" y="271" fontSize="10" fontWeight="600" fill="currentColor" textAnchor="middle">FALSIFY</text>
    <text x="55.5" y="285" fontSize="10" fill="currentColor" textAnchor="middle">AT_DOSE</text>
    <text x="55.5" y="299" fontSize="9.5" fill="currentColor" textAnchor="middle">排除有意义增益</text>
    <rect x="116" y="251" width="105" height="58" rx="7" fill="#d9770612" stroke="#d9770660"/>
    <text x="168.5" y="276" fontSize="10" fontWeight="600" fill="#c08025" textAnchor="middle">INCONCLUSIVE</text>
    <text x="168.5" y="294" fontSize="9.5" fill="currentColor" textAnchor="middle">区间不足以裁决</text>
    <rect x="229" y="251" width="105" height="58" rx="7" fill="#16835b12" stroke="#16835b60"/>
    <text x="281.5" y="276" fontSize="10" fontWeight="600" fill="#16835b" textAnchor="middle">MECHANISM+</text>
    <text x="281.5" y="294" fontSize="9.5" fill="currentColor" textAnchor="middle">正向机制信号</text>
    <path d="M55 309 V335 M169 309 V335 M281 309 V335 M55 335 H281 M169 335 V351" fill="none" stroke="currentColor" opacity=".45"/>
    <rect x="61" y="351" width="218" height="45" rx="7" fill="#88888816" stroke="#88888860"/>
    <text x="170" y="369" fontSize="12" fontWeight="600" fill="currentColor" textAnchor="middle">独立判定竞技增益</text>
    <text x="170" y="385" fontSize="10" fill="currentColor" textAnchor="middle">装配成绩 + 安全性 + 现任对照</text>
    <path d="M170 396 V418 M57 418 H283 M57 418 V437 M170 418 V437 M283 418 V437" fill="none" stroke="currentColor" opacity=".45"/>
    <rect x="3" y="437" width="108" height="54" rx="7" fill="#16835b12" stroke="#16835b60"/>
    <text x="57" y="457" fontSize="11" fontWeight="600" fill="#16835b" textAnchor="middle">EXPLOIT</text>
    <text x="57" y="477" fontSize="10" fill="currentColor" textAnchor="middle">胜 A 且胜现任</text>
    <rect x="116" y="437" width="108" height="54" rx="7" fill="#d9770612" stroke="#d9770660"/>
    <text x="170" y="457" fontSize="10" fontWeight="600" fill="#c08025" textAnchor="middle">EXPLORE_ONLY</text>
    <text x="170" y="477" fontSize="10" fill="currentColor" textAnchor="middle">有潜力，未胜现任</text>
    <rect x="229" y="437" width="108" height="54" rx="7" fill="#88888812" stroke="#88888860"/>
    <text x="283" y="457" fontSize="10" fontWeight="600" fill="currentColor" textAnchor="middle">BUDGET_CLOSE</text>
    <text x="283" y="477" fontSize="10" fill="currentColor" textAnchor="middle">关闭追加预算</text>
  </svg>
  <caption>机制判决、竞技判决、预算判决分开记录，不用一个标签覆盖全部事实。</caption>
</card>

建议机器可读结果至少包含三个独立字段：

| 字段 | 可选值示例 |
|---|---|
| `mechanism_verdict` | POSITIVE / FALSIFY_AT_DOSE / INCONCLUSIVE |
| `competition_verdict` | EXPLOIT / EXPLORE_ONLY / NO_GAIN / UNRESOLVED |
| `budget_verdict` | CLOSE / ELIGIBLE_FOR_EXTENSION |

这样可以合法地出现：

`MECHANISM_POSITIVE + NO_GAIN + BUDGET_CLOSE`

即机制有信号，但竞技收益不足，项目选择不再投入。

也可以出现机制假设未成立，但装配成绩确有增益的情况。此时允许保留竞技候选，但不得将增益归因于未被证实的巡航机制。

## 3.4 双口径装配对照是必要的，但还需要第三个参照

完全支持保留单节点与装配双口径。这是 r9 后应该固化的纪律。

不过仅比较 A 和 B 不能回答是否值得替换现任。

建议正式评价包含：

| 对照 | 回答的问题 |
|---|---|
| B 单节点 vs A 单节点 | clip 干预的相对训练效果 |
| B 装配 vs A 装配 | 干预效果能否迁移到现任 program |
| B 装配 vs 冻结现任 | 是否产生可部署的竞技增益 |
| A 装配 vs 冻结现任 | formative 重启本身的性能损失 |

假设：

| 策略 | 成绩（示例） |
|---|---:|
| A 装配 | 2.420 s |
| B 装配 | 2.390 s |
| 现任本地同面板 | 2.221 s |

B 相对 A 改善了 30 ms，远超 10 ms 门槛，但仍比现任慢 169 ms。

这只能是 `EXPLORE_ONLY`，不能称为 `EXPLOIT`。

建议真正的 EXPLOIT 门要求 B 装配在同一冻结面板、同一官方兼容计分算法下，同时满足：

1. 相对 A 的预注册改善门槛。
2. 相对冻结现任的预注册改善门槛。
3. 完成率、跌倒率满足非劣效要求。
4. 通过未参与候选选择的确认面板。

配对逐 seed 的 finish_t 与 best-16/32 等赛制聚合读数应分别报告；不能把两者视为同一统计量。未完成 episode 的时间处理方式也必须预先冻结。

**第 3 轮结论：FAIL。** 必须删除跨剂量证伪条款，新增效应量判据、明确不确定分支，并将机制、竞技和预算三类判决拆开。

---

# 第 4 轮：预算与机会成本

<row align="center">
  <badge color="warning">CONCERN</badge>
  **串行有界探针合理，但 Face A 不应再被视为默认的长期主攻路线。**
</row>

## 4.1 重新评估当前 Sprint 的边际价值

<grid columns={2} gap={3}>
  <grid-item>
    <box gap={1}>
      <caption>达标线</caption>
      <title size="xl">2.250 s</title>
      <text color="success" weight="medium" size="sm">已超过目标 32.650 ms</text>
    </box>
  </grid-item>
  <grid-item>
    <box gap={1}>
      <caption>超越第二名所需改善</caption>
      <title size="xl">46.483 ms</title>
      <text color="secondary" size="sm">达到并列所需差值</text>
    </box>
  </grid-item>
</grid>

当前一个重要的现实是：第二名和第一名仅相差 1.712 ms。

也就是说，我方即使再改善 10 ms、20 ms，甚至 40 ms，在其他榜单成绩不变的情况下，仍然是第三名。

{@body const [improve,setImprove] = DIL.useState(20)}
{@body const newTime = 2.217350-improve/1000}
<card gap={3}>
  <title size="md">Sprint 成绩改善与排名收益模拟</title>
  <row align="center">
    <caption>假设成绩改善</caption>
    <spacer/>
    <title size="lg" tabularNums={true}>{improve} ms</title>
  </row>
  <slider min={0} max={60} step={1} value={improve} onChange={setImprove} marks={[{value:0,label:"0"},{value:20,label:"20"},{value:40,label:"40"},{value:60,label:"60 ms"}]}/>
  <grid columns={2}>
    <grid-item>
      <caption>模拟官方成绩</caption>
      <title size="xl" tabularNums={true}>{newTime.toFixed(6)} s</title>
    </grid-item>
    <grid-item>
      <caption>模拟排名</caption>
      <title size="xl" color={newTime<2.169155?"success":"default"}>#{newTime<2.169155?1:newTime<2.170867?2:3}</title>
    </grid-item>
  </grid>
  <box gap={2}>
    <svg viewBox="0 0 320 82" width="100%">
      <rect x="18" y="31" width="284" height="9" rx="4.5" fill="#88888825"/>
      <rect x={18+46.483/60*284} y="31" width={(48.195-46.483)/60*284} height="9" fill="#d97706" opacity=".8"/>
      <rect x={18+48.195/60*284} y="31" width={(60-48.195)/60*284} height="9" fill="#29966e" opacity=".8"/>
      <line x1={18+46.483/60*284} x2={18+46.483/60*284} y1="22" y2="49" stroke="#d97706"/>
      <line x1={18+48.195/60*284} x2={18+48.195/60*284} y1="22" y2="49" stroke="#29966e"/>
      <circle cx={18+improve/60*284} cy="35.5" r="7" fill="#527fae" stroke="#ffffff" strokeWidth="2"/>
      <text x="125" y="18" fontSize="11" fill="currentColor" textAnchor="middle">第 3 名</text>
      <text x="276" y="18" fontSize="11" fill="#29966e" textAnchor="middle">第 1 名</text>
      <text x="18" y="68" fontSize="10" fill="currentColor" textAnchor="start">0 ms</text>
      <text x={18+46.483/60*284-5} y="60" fontSize="10" fill="#d97706" textAnchor="end">46.483</text>
      <text x={18+48.195/60*284+4} y="76" fontSize="10" fill="#29966e">48.195</text>
    </svg>
  </box>
  <caption>仅模拟静态榜单上的成绩改善，不代表对未来榜位或训练收益的预测。</caption>
</card>

这意味着 Sprint 当前存在明显的排名收益非线性：小幅技术进步未必能转化为赛事名次变化。

因此，应提高继续投入 Sprint 的立项门槛，而不是降低机制证伪标准。

## 4.2 串行 2×30 min：有条件接受

我支持串行而非并行发射。

建议将原先模糊的约 2 小时，改为 120 分钟的硬墙钟上限，并在冻结前核算实际面板耗时。

| 环节 | 建议预算上限 |
|---|---:|
| 配置、权重、运行环境预检 | 10 min |
| A 臂训练 | 30 min |
| B 臂训练 | 30 min |
| TS 与确认面板评估 | 30 min |
| 装配、核对及归档 | 20 min |
| **合计** | **120 min** |

这是预算分配建议，不代表已经验证这些任务一定能在各自时间内完成。

如果实际评估耗时超出预算，应保留 `INCOMPLETE_BUDGET` 或 `UNRESOLVED` 状态，而不是缩减确认面板、缩短某一训练臂或放宽验收条件。

有效训练剂量必须用实际日志确认。单凭 `stats.json` 写有 `stopped:minutes`，不足以排除后端回落、采样停滞或优化器更新异常。

## 4.3 Face C 是否具有最高期望值？

在当前目标为赛事整体竞争力的前提下，**我接受 Face C 作为默认资源配置策略**，但不能说其最高期望值已经被实验证明。

<box border radius="lg" padding={3} gap={3}>
  <title size="md">三个候选面的资源配置评估</title>
  <row align="start">
    <box flex={1} gap={1}>
      **Face A · Formative clip**

      <text size="sm">有具体机制依据，单轮信息价值较高；短期填补 48 ms 缺口的能力未知。</text>
      <caption>定位：一次有界研究探针</caption>
    </box>
    <badge>有条件执行</badge>
  </row>
  <divider/>
  <row align="start">
    <box flex={1} gap={1}>
      **Face B · 步频重定向**

      <text size="sm">具有独立机制假设，但尚缺可靠的步态频率仪器及奖励代理验证。</text>
      <caption>定位：保留研究假设</caption>
    </box>
    <badge>暂缓</badge>
  </row>
  <divider/>
  <row align="start">
    <box flex={1} gap={1}>
      **Face C · 未开发赛道**

      <text size="sm">可获得新赛道的初始信息与潜在赛事收益，且不必继续承担 Sprint 的高边际优化成本。</text>
      <caption>定位：默认资源转移方向</caption>
    </box>
    <badge color="success">默认路线</badge>
  </row>
</box>

目前 gpu-rush 未开发，并不意味着它必然容易获得成绩；仍需结合该赛道竞争强度、评分权重、算力需求和基线可行性验证。

但由于 Sprint 已达标，Face C 的探索价值足以构成资源转移理由。

我的建议是：**保留 Sprint 现任冠军血统和完整可部署产物，允许 Face A 消耗一次有限预算，但不再自动开启下一轮 Sprint。**

wobbly 的 PENDING 实验结算应按原预注册完成，不因 R10 换面而修改其判据，也不应与 gpu-rush 的新探索混为同一资源承诺。

**第 4 轮结论：CONCERN。** 接受一次有界 Face A 探针；Face C 应成为默认后续路线，但必须明确这是资源决策，而非经过量化验证的期望收益排序。

---

# 第 5 轮：开放问题 Q1–Q5 逐项裁决

<row align="center">
  <badge color="warning">CONCERN</badge>
  **五个开放问题均可定夺，但必须将裁决写入 v3，而不是留待实验后自由解释。**
</row>

## Q1：是否接受 stock walker 为唯一 warm start？

<badge color="success">ACCEPT</badge>

接受 `hurdles-fast-walker@1` 作为 **R10 本轮唯一合法 warm start**。

| 选项 | 本轮裁决 | 理由 |
|---|---|---|
| stock walker | APPROVE | 最大程度保留早期步态塑造空间 |
| r20_sprintf80 | HOLD | 已引入一定程度的 Sprint 专门化 |
| 随机权重 | BUDGET_CLOSED | 历史路径缺乏竞争力，不值得本轮重开 |
| dd1af460/r48 | PROHIBITED | 重新进入已关闭的 A3 实验面 |

这里的“唯一”是预注册中的实验选择，不是科学上证明只有 stock walker 可以逃逸 A3。

另须核实历史训练梯子的成功是否存在幸存者选择：目前看见的是成功血统的演化路径，不代表同期所有 formative 续训都成功。

---

## Q2：机制读数能否替代绝对 viability 门？

<badge color="success">ACCEPT_WITH_CONDITIONS</badge>

接受取消绝对成绩 viability 门，但不能取消实验有效性门。

建议采用三层体系：

<box border radius="lg" padding={3} gap={2}>
  <row align="center">
    <title size="md" color="secondary" width="34px">01</title>
    <box flex={1} gap=0>
      **实验有效性**

      <caption>训练剂量、有效暴露、完成率、有效评估覆盖</caption>
    </box>
    <badge>强制门</badge>
  </row>
  <divider/>
  <row align="center">
    <title size="md" color="secondary" width="34px">02</title>
    <box flex={1} gap=0>
      **机制成立性**

      <caption>巡航速度效应量、高速占比、配对不确定性</caption>
    </box>
    <badge>主判据</badge>
  </row>
  <divider/>
  <row align="center">
    <title size="md" color="secondary" width="34px">03</title>
    <box flex={1} gap=0>
      **竞技价值**

      <caption>装配 finish_t、现任比较、官方兼容计分</caption>
    </box>
    <badge>部署门</badge>
  </row>
</box>

历史标定优先使用已有的 r20 一代 stats，但须审查环境版本、训练剂量、初始权重及奖励配方的可比性。

**不建议在冻结前额外运行 10 分钟 stock 探针。** 这违反了草案现有的治理纪律，并可能导致看过实验数据后再选择判据。

如果历史数据确实不足以标定噪声或有效暴露门槛，可以将 R10 明确降为机制标定型探索实验，或者另行预注册 calibration probe，而不能假装当前实验已经具备强证伪能力。

---

## Q3：Face B 排在 Face A 之前还是之后？Face A 失败是否连带判死？

<badge color="success">A_FIRST · B_INDEPENDENT</badge>

Face B 应排在 Face A 之后，且 Face A 失败不构成 Face B 的机制证伪。

二者虽然都指向巡航速度，但干预机制不同。

<box border radius="lg" padding={3}>
  <svg viewBox="0 0 340 225" width="100%">
    <rect x="5" y="5" width="150" height="38" rx="6" fill="#527fae15" stroke="#527fae70"/>
    <text x="80" y="21" textAnchor="middle" fontSize="12" fontWeight="600" fill="currentColor">Face A</text>
    <text x="80" y="35" textAnchor="middle" fontSize="10" fill="currentColor">提高高速奖励上限</text>
    <rect x="185" y="5" width="150" height="38" rx="6" fill="#88888815" stroke="#88888870"/>
    <text x="260" y="21" textAnchor="middle" fontSize="12" fontWeight="600" fill="currentColor">Face B</text>
    <text x="260" y="35" textAnchor="middle" fontSize="10" fill="currentColor">步态频率重定向</text>
    <path d="M80 43 V72 M260 43 V72" stroke="currentColor" opacity=".4" fill="none"/>
    <rect x="5" y="72" width="150" height="45" rx="6" fill="#527fae10" stroke="#527fae50"/>
    <text x="80" y="90" textAnchor="middle" fontSize="11" fill="currentColor">改变高速状态的</text>
    <text x="80" y="106" textAnchor="middle" fontSize="11" fill="currentColor">奖励敏感性</text>
    <rect x="185" y="72" width="150" height="45" rx="6" fill="#88888810" stroke="#88888850"/>
    <text x="260" y="90" textAnchor="middle" fontSize="11" fill="currentColor">改变运动周期与</text>
    <text x="260" y="106" textAnchor="middle" fontSize="11" fill="currentColor">步态结构</text>
    <path d="M80 117 V135 H170 V151 M260 117 V135 H170" stroke="currentColor" opacity=".45" fill="none"/>
    <rect x="73" y="151" width="194" height="37" rx="6" fill="#16835b12" stroke="#16835b70"/>
    <text x="170" y="174" textAnchor="middle" fontSize="12" fontWeight="600" fill="currentColor">潜在巡航速度改善</text>
    <text x="170" y="211" textAnchor="middle" fontSize="11" fill="currentColor" opacity=".75">共同优化目标 ≠ 共同作用机制</text>
  </svg>
</box>

但 Face B 当前也存在一个值得重视的仪器问题。

冠军 trunk 姿态基频 3.37 Hz，我方 3.17 Hz，相差约 6.3%；然而平均巡航速度只相差约 1.74%。

如果假设 trunk 基频就是可直接比较的实际步频，可以得到：

| 推导指标 | 我方 | 冠军 |
|---|---:|---:|
| 平均速度 | 2.418 m/s | 2.460 m/s |
| 姿态基频 | 3.17 Hz | 3.37 Hz |
| 每姿态周期前进距离 | 0.763 m | 0.730 m |

冠军的每姿态周期前进距离反而小约 4.3%。

这提示冠军可能采用更高频、更短周期推进距离的运动模式，但尚不能直接证明其真实步幅更短，因为 trunk 基频未必等于实际足部接触步频。

因此，Face B 未来立项之前，应先利用足部接触序列验证频率仪器，区分真实步态周期、姿态谐波和局部抖动。禁止直接把 3.37 Hz 写成奖励目标。

Face A 失败后，Face B 可以因资源原因 HOLD，但不能记录为 FALSIFY。

---

## Q4：是否接受 Face C 为期望值最高的默认选项？

<badge color="success">ACCEPT_AS_POLICY</badge>

接受 Face C 为默认资源决策，不接受将其写为已经证实的最高期望收益方案。

当前合理顺序为：

<box border radius="lg" padding={3} gap={2}>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **冻结并保全 Sprint 现任成绩**
    <caption>2.217350 s · 官方第 3 · 已达标</caption>
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary"/>
  </row>
  <box border radius="md" padding={3} align="center">
    **R10：Face A 一次有界探针**
    <caption>2×30 min 训练 · 120 min 总预算上限</caption>
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary"/>
  </row>
  <grid columns={2} gap={2}>
    <grid-item>
      <box background="surface" border radius="md" padding={3} align="center">
        **强正向证据**
        <caption>按预注册条件审查追加资格</caption>
      </box>
    </grid-item>
    <grid-item>
      <box background="surface" border radius="md" padding={3} align="center">
        **其余结果**
        <caption>预算收口 · 转 Face C</caption>
      </box>
    </grid-item>
  </grid>
</box>

Face A 的定位应从“新一轮主攻方向”调整为“在 Sprint 收口前，验证一个尚未充分测试的机制”。

这个定位更符合现阶段的治理目标。

---

## Q5：机制有位移但 finish_t 无增益，是否允许 60 min 双倍剂量？

<badge color="warning">CONDITIONAL_EXTENSION</badge>

允许保留一次追加资格，但不自动批准追加。

仅有速度分布位移，不足以支持翻倍训练预算。必须区分“高速机制有信号”与“有希望追上现任策略”。

| 30 min 结果 | 追加裁决 |
|---|---|
| 有效暴露不足，但末段已经进入干预区且趋势积极 | 有条件送审 |
| 有效暴露充分，排除有意义的机制增益 | 不追加 |
| 机制正向，finish_t 也改善，但尚未胜现任 | 有条件送审 |
| 机制正向，finish_t 无改善，但分段收益有明确可检验的抵消解释 | 有条件送审 |
| 机制正向，但跌倒率明显恶化 | 不追加当前配方 |
| 机制正向，但装配成绩仍严重落后现任且无收敛迹象 | 不追加 |
| 已满足 EXPLOIT | 进入独立确认，不自动继续训练 |

如允许追加，须满足：A/B 两臂从各自预先指定的 30 分钟 checkpoint 继续训练，累计各 60 分钟，而不是仅追加 B 臂；保留原有配方与判据，启用预先隔离的确认面板，并处理根据中期结果决定追加所产生的选择效应。

如果不采用预注册的序贯统计规则，则 60 分钟结果应明确属于后续探索，不能把两个剂量中更有利的结果任选其一作为原始确认性证据。

**本轮不建议预授权 90 min 剂量，也不建议形成 30→60→90→120 的无上限阶梯。**

第 5 轮结论：五项开放问题完成定夺，但追加训练与历史结论的措辞仍须写入 v3 后才能冻结。

---

# 五轮评审汇总

| 轮次 | 评审主题 | 裁决 | 核心问题 |
|---|---|---|---|
| R1 | 事实与内部一致性 | <badge color="warning">CONCERN</badge> | A3 归因过强、证据等级混用 |
| R2 | 机制与实验设计 | <badge color="danger">FAIL</badge> | clip 暴露量、有效剂量、训练随机性 |
| R3 | 判据与 STOP | <badge color="danger">FAIL</badge> | 假证伪路径、效应量门、竞技参照 |
| R4 | 预算与机会成本 | <badge color="warning">CONCERN</badge> | 硬预算与默认资源配置 |
| R5 | 开放问题裁决 | <badge color="warning">CONCERN</badge> | 追加资格及独立研究面边界 |

## 冻结前必须完成的整改清单

{@body const tasks = [
{p:"P0",name:"修复 clip 信息量护栏",desc:"将 >2.4 降为诊断指标，引入实际奖励差异暴露量与训练期间有效学习剂量。"},
{p:"P0",name:"删除跨剂量证伪",desc:"取消“任何剂量下死”，改为 FALSIFY_AT_DOSE 与独立预算关闭。"},
{p:"P0",name:"冻结最小有意义效应",desc:"明确主指标、佐证指标、效应量、置信区间和不确定分支。"},
{p:"P0",name:"拆分机制、竞技、预算裁决",desc:"EXPLOIT 必须包含现任同面板对照，不允许只胜 A 臂。"},
{p:"P0",name:"冻结完整实验状态",desc:"初始权重、优化器、训练 seed、更新次数、后端、checkpoint 选择及确认面板。"},
{p:"P0",name:"消除幸存者与伪重复问题",desc:"报告全 episode 的覆盖和失败情况；明确单对训练的证据等级。"},
{p:"P1",name:"修正历史归因与版本",desc:"统一 v2/v3 版本；缩小 A3 及历史关闭面的结论范围，核对 r65 有效 run。"},
{p:"P1",name:"明确总预算与追加规则",desc:"120 min 硬上限；60 min 累计剂量仅保留一次条件资格，Face C 默认。"}
]}
{@body const [done,setDone] = DIL.useState(tasks.map(()=>false))}
<card gap={3}>
  <row align="center">
    <title size="md">R10 v3 整改验收表</title>
    <spacer/>
    <caption>{done.filter(Boolean).length}/{tasks.length} 项</caption>
  </row>
  <box height={6} background="surface-tertiary" radius="full">
    <box height={6} background="#29966e" radius="full" width={`${done.filter(Boolean).length/tasks.length*100}%`}/>
  </box>
  {#each tasks as task,i}
    <checkbox checked={done[i]} onChange={c=>setDone(old=>old.map((x,j)=>i===j?c:x))}>
      <box gap=1>
        <text weight="medium" color={done[i]?"secondary":"default"}>{task.p}-{String(i<6?i+1:i-5).padStart(2,"0")}｜{task.name}</text>
        <caption>{task.desc}</caption>
      </box>
    </checkbox>
  {/each}
  <divider/>
  <button block variant="outline" onClick={()=>GenUI.copy(tasks.map((t,i)=>`${done[i]?"[x]":"[ ]"} ${t.p}-${String(i<6?i+1:i-5).padStart(2,"0")} ${t.name}：${t.desc}`).join("\n"))}><icon name="copy" size="sm"/> 复制整改清单</button>
</card>

## 最终治理状态

| 对象 | 裁决 |
|---|---|
| Sprint 现任成绩与达标状态 | KEEP |
| Face A 研究方向 | APPROVE_DIRECTION |
| R10 v2 预注册设计 | REVISE |
| Face A 训练发射 | HOLD |
| Face B 科学假设 | OPEN_HYPOTHESIS |
| Face B 训练预算 | HOLD |
| Face C 后续资源方向 | DEFAULT |
| 60 min 双倍剂量 | CONDITIONAL_HOLD |
| 90 min 及更高剂量 | NOT_AUTHORIZED |

本次评审提出的速度效应量门槛及具体时间预算属于设计建议，尚未通过原始训练数据、仪器噪声和实际执行耗时标定。不能直接当成已经验证的冻结参数。

---

# 总判决：REVISE

<badge color="danger">暂不允许冻结 prereg</badge>

**批准换面方向，不批准当前实验协议，不授权训练发射。**

R10 最有价值的地方，在于它尝试摆脱此前收敛血统续训不断产生负收益的局部研究困境，从步态形成机制重新寻找速度突破口。这是合理的研究转向。

但当前 v2 最大的问题，是试图使用一次有限剂量、单对训练的实验，同时完成机制探索、机制证伪、竞技收益判断和 Sprint 最终收口。这超出了该实验能够提供的证据强度。

完成六项 P0 和两项 P1 整改后，可以提交 v3 进行针对性复审，无需重新开启战略层面的五轮讨论。

**最终原则：允许假设尚未证伪但项目选择收口；不允许为了项目收口而制造一个未经证实的科学结论。**

<MemoryCite />