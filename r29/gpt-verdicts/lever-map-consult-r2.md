# 杠杆映射增量咨询 R2 裁决（GPT 原文，逐字）

| 项 | 值 |
|---|---|
| 登记 id | `ART:GPT-LEVERMAP-R2` |
| 会话 | https://chatgpt.com/c/6b1aa990-811c-83e9-8469-5141df9696ca （标题「审阅附件技术裁决」） |
| 日期 | 2026-12-10 |
| 咨询包 | `r29/lever-map-consult-r2-brief.md`（含 4 问与 §0 边界） |
| 附件（实测原始输出） | `duck-rl/kb/evidence/e09-reward-audit-2026-12-10/three-arm.json` |
| 事实底座 | `kb/K59-sprint-reward-counterfactual-audit-first-run-2026-12-10.md` |
| 证据登记级别 | **CROSS_MODEL_CHALLENGED**（同账号 GPT 非独立证据源，见 `papers/gpt-methodology-review.md` 第 4/8 轮） |
| 采集通道 | omp browser relay（附件上传 + 发送 → `backend-api/conversation` 拉取） |
| 采集完整性 | 1 条 assistant 消息，状态 ["finished_successfully"]，共 15040 字符；下方为逐字原文，**未删改** |

> 本文件只存裁决原文与采集元数据。我方对该裁决的处置（采纳/修订/分歧留痕）写在 `kb/K59` §6，不混入本文件。

---

## 原文（逐字，以下全部为 GPT 输出）

# 杠杆映射增量咨询 R2｜技术裁决

<card gap={3}>
  <row align="center">
    <title size="lg">CROSS_MODEL_CHALLENGED</title>
    <spacer/>
    <badge color="warning">有条件放行</badge>
  </row>
  <grid columns={3}>
    <grid-item>
      <caption>CONFIRM</caption>
      <title size="2xl" color="success" tabularNums={true}>1</title>
    </grid-item>
    <grid-item>
      <caption>REVISE</caption>
      <title size="2xl" color="warning" tabularNums={true}>3</title>
    </grid-item>
    <grid-item>
      <caption>FALSIFY</caption>
      <title size="2xl" tabularNums={true}>0</title>
    </grid-item>
  </grid>
  <divider/>
  **核心裁决：** H-R1 工具语义缺陷成立；修正口径后的实测支持首米物理干预进入限定性诊断，但不足以关闭奖励机制审计，H-R2 仍然不可判定。
</card>

已完整读取 `lever-map-consult-r2-brief.md` 与 `three-arm.json`。严格遵守 §0 边界，不重算现有协议、不重开 E09 screen、不复议 R1 已结事项。以下不援引外部文献，逻辑判断基于附件，新增统计阈值均为待冻结工程提案，而非文献结论。

## (a) 工具语义缺陷及 H-R1 正确定义

<badge color="success">CONFIRM</badge>

**一句理由：** 当前工具在 clean_finish 分层比较两个结构上恒等的奖励函数，因而不具备检测任务目标排序反转的能力，而 `hr1_objective_inversions` 才符合 plan 所述问题。

### (i) 缺陷成立

根据简报所述实现语义，设：

- \(G(\tau)\)：当前折扣回报；
- \(G'(\tau)\)：去掉跌倒剩余时间惩罚项后的替代折扣回报；
- \(C(\tau)\)：被移除的惩罚项对应的回报差额。

则：

\[
G'(\tau)=G(\tau)+C(\tau)
\]

当轨迹属于 clean_finish 时：

\[
C(\tau)=0\quad\Rightarrow\quad G'(\tau)=G(\tau)
\]

因此，无论当前奖励是否错误地偏好慢轨迹，两个奖励函数之间均不可能产生排序反转。

附件中的实际读数也符合这一结构：

| sn3 轨迹 | 当前折扣回报 | 替代折扣回报 |
|---|---:|---:|
| seed 8 | 12.070355 | 12.070355 |
| seed 9 | 12.052371 | 12.052371 |

<FileCite ref_id="turn0file1" line_range_start={90} line_range_end={110}/>

这不是样本量不足，而是**检测器对目标缺陷结构性失明**。增加种子不能修复这一问题。

### (ii) `hr1_objective_inversions` 符合 plan 措辞

两个统计量实际回答的是不同的问题：

<card gap={3}>
  <grid columns={2} gap={4}>
    <grid-item>
      **现有工具 H-R1**
      <svg viewBox="0 0 160 150" width="100%">
        <rect x="15" y="8" width="130" height="36" rx="5" fill="#64748b" fillOpacity=".12" stroke="#64748b"/>
        <text x="80" y="30" fontSize="11" textAnchor="middle" fill="currentColor">当前奖励排序</text>
        <path d="M80 44 V85" stroke="currentColor" opacity=".6" strokeWidth="1.5"/>
        <rect x="64" y="53" width="32" height="24" rx="4" fill="#64748b"/>
        <text x="80" y="70" fontSize="17" textAnchor="middle" fill="white">=</text>
        <rect x="15" y="85" width="130" height="36" rx="5" fill="#64748b" fillOpacity=".12" stroke="#64748b"/>
        <text x="80" y="107" fontSize="11" textAnchor="middle" fill="currentColor">替代奖励排序</text>
        <text x="80" y="140" fontSize="10" textAnchor="middle" fill="#D97706">clean 分层恒等</text>
      </svg>
      <text size="sm" color="secondary">奖励函数之间是否存在排序变化？</text>
      **0/8：无目标检测能力**
    </grid-item>
    <grid-item>
      **H-R1-OBJECTIVE**
      <svg viewBox="0 0 160 150" width="100%">
        <rect x="15" y="8" width="130" height="36" rx="5" fill="#0D9488" fillOpacity=".10" stroke="#0D9488"/>
        <text x="80" y="30" fontSize="11" textAnchor="middle" fill="currentColor">任务目标排序</text>
        <path d="M80 44 V85" stroke="currentColor" opacity=".6" strokeWidth="1.5"/>
        <rect x="55" y="53" width="50" height="24" rx="4" fill="#0D9488"/>
        <text x="80" y="69" fontSize="11" textAnchor="middle" fill="white">对账</text>
        <rect x="15" y="85" width="130" height="36" rx="5" fill="#0D9488" fillOpacity=".10" stroke="#0D9488"/>
        <text x="80" y="107" fontSize="11" textAnchor="middle" fill="currentColor">当前奖励排序</text>
        <text x="80" y="140" fontSize="10" textAnchor="middle" fill="#0D9488">存在可证伪性</text>
      </svg>
      <text size="sm" color="secondary">奖励是否错误地偏好慢轨迹？</text>
      **0/8：有效筛查证据**
    </grid-item>
  </grid>
</card>

JSON 中两个口径确实都报告了 `pairs=8, inversions=0, resolvable=true`，但二者的证据价值完全不同。<FileCite ref_id="turn0file1" line_range_start={524} line_range_end={539}/>

### (iii) H-R1 建议冻结定义

对于同 seed 的两条 clean_finish 轨迹 \(A,B\)，仅当：

\[
t_{1m}(A)<t_{1m}(B)
\]

且

\[
t_{\mathrm{finish}}(A)<t_{\mathrm{finish}}(B)
\]

才纳入有效配对。

若此时：

\[
G(A)<G(B)
\]

则记为一次 H-R1 objective inversion。

建议将三个名称明确分开：

| 统计键 | 语义 | 用途 |
|---|---|---|
| `hr1_objective_inversions` | 任务目标与当前奖励排序反转 | H-R1 主判据 |
| `reward_ablation_inversions` | 当前与替代奖励排序反转 | 奖励项机制诊断 |
| `per_step_speed_alignment` | 逐步奖励与速度相关性 | 辅助证据 |

上述定义不要求新增一套审计框架，只要求纠正已有探针的语义契约；相等时间、相等回报及数值容差的处理规则应在修订时冻结。

**边界：** 本次确认的是简报所述工具逻辑的缺陷，并非对未随附件提供的 `e09_reward_probe.py` 完成了源码级验证。

---

## (b) 是否足以放行首米物理干预

<badge color="warning">REVISE</badge>

**一句理由：** 修正后的 H-R1 未发现奖励逆向激励，足以支持限定性物理诊断，但 8 个配对及零跌倒覆盖不足以排除奖励对起步风险的抑制作用。

### (i) 当前证据究竟支持什么

<card gap={3}>
  <title>三臂实测：步级奖励与速度 Pearson r</title>
  {#each [{name:"sn3",r:0.19652044992289028,n:930},{name:"A1",r:0.1926627825271969,n:930},{name:"B1",r:0.19698452751698578,n:932}] as arm}
    <row align="center">
      <text weight="medium" size="sm" width="40px">{arm.name}</text>
      <box flex={1} background="surface-tertiary" height={22} radius="sm" clip={true}>
        <box background="#0D9488" height={22} width={`${arm.r*100}%`} radius="sm"/>
      </box>
      <text weight="medium" tabularNums={true}>+{arm.r.toFixed(3)}</text>
    </row>
  {/each}
  <caption>完整相关系数正向区间为 0–1；三臂均为较弱正相关，不能解释为强对齐。</caption>
  <divider/>
  <grid columns={3}>
    <grid-item>
      <caption>完赛</caption>
      <title size="xl" color="success">24/24</title>
    </grid-item>
    <grid-item>
      <caption>目标排序反转</caption>
      <title size="xl">0/8</title>
    </grid-item>
    <grid-item>
      <caption>跌倒配对</caption>
      <title size="xl" color="warning">0</title>
    </grid-item>
  </grid>
</card>

数据直接取自三臂原始输出及跨臂统计。<FileCite ref_id="turn0file1" line_range_start={27} line_range_end={55}/><FileCite ref_id="turn0file1" line_range_start={186} line_range_end={214}/><FileCite ref_id="turn0file1" line_range_start={345} line_range_end={373}/><FileCite ref_id="turn0file1" line_range_start={492} line_range_end={549}/>

还必须注意 JSON 中一项值得保留的细节：

| 策略 | slow 平均奖励 | mid 平均奖励 | fast 平均奖励 |
|---|---:|---:|---:|
| sn3 | 3.277 | 13.799 | 12.209 |
| A1 | 3.279 | 14.258 | 11.230 |
| B1 | 3.196 | 13.147 | 13.340 |

sn3 和 A1 的 fast 档平均奖励低于 mid 档，表明整体正相关不能直接解释成奖励随速度单调递增。

这不构成 H-R1 的反证，也不能单独认定高速区奖励存在缺陷，因为这些速度分档没有控制轨迹阶段及其他奖励分量。

### (ii) 前置门裁决

| 门禁范围 | 裁决 |
|---|---|
| clean_finish 奖励逆向激励筛查 | PASS |
| 奖励与速度全域单调对齐 | NOT ESTABLISHED |
| 首米限定性零训练物理诊断 | GO |
| 奖励机制完整排除 | HOLD |
| H-R2 跌倒风险机制 | UNRESOLVED |
| 基于本轮证据直接放行训练 | NOT AUTHORIZED |

简报给出的首米时间赤字贡献 **86%**，以及首米从 **0.820 s → 0.658 s** 时对应总成绩 2.160 s，是继续研究首米的依据，但后者仍然只是保持其他分区时间不变的目标账，不是已证实可实现的动力学结果。<FileCite ref_id="turn0file0" line_range_start={52} line_range_end={58}/>

### (iii) 扩种子还是扩臂

**优先扩策略覆盖，其次扩种子覆盖。**

这是依据当前证据缺口作出的工程取舍，而不是对扩样收益的实测结论。

| 扩展维度 | 优先级 | 理由 |
|---|---|---|
| 已有不同稳定性水平的历史策略 | P0 | 补充当前缺失的跌倒分层 |
| 未使用的合法诊断种子 | P1 | 增加独立配对及状态覆盖 |
| 更多相似高性能稳定策略 | P2 | 可能继续集中在 clean_finish 分层 |
| 复核池 16–39 | 禁止 | 保持复核独立性 |

不必将扩样作为限定性零训练物理诊断的阻塞条件，但必须把 H-R2 缺口作为后续训练放行的显式前置条件。

---

## (c) H-R2 如何取得真实证据

<badge color="warning">REVISE</badge>

**一句理由：** 应优先复用自然发生跌倒的历史策略及原始轨迹，再使用预先冻结的合法种子进行补充重放，而不是持续搜索直到出现所希望的跌倒样本。

当前 JSON 明确报告：

```json
"hr2": {
  "pairs": 0,
  "inversions": 0,
  "resolvable": false
}
```

<FileCite ref_id="turn0file1" line_range_start={529} line_range_end={534}/>

这里的 `inversions=0` 不意味着不存在反转，因为其分母为零。

### 路径优先序

<card gap={2}>
  <row align="start">
    <box background="surface" radius="lg" size="36px" align="center" justify="center">
      <icon name="archive" size="xl"/>
    </box>
    <box flex={1} gap={1}>
      **P0｜既有历史失败轨迹**
      
      检查历史训练或评估产物中是否保存了真实跌倒轨迹及完整奖励分解；可重新计分的原始数据优先于汇总日志。
    </box>
  </row>
  <box padding="0 0 0 10px">
    <icon name="arrow-down" color="secondary"/>
  </box>
  <row align="start">
    <box background="surface" radius="lg" size="36px" align="center" justify="center">
      <icon name="history" size="xl"/>
    </box>
    <box flex={1} gap={1}>
      **P1｜历史 checkpoint 自然重放**
      
      优先寻找已记录过起步跌倒、尚未形成稳定步态或稳定性门禁失败的 checkpoint，固定权重、物理环境及奖励配置。
    </box>
  </row>
  <box padding="0 0 0 10px">
    <icon name="arrow-down" color="secondary"/>
  </box>
  <row align="start">
    <box background="surface" radius="lg" size="36px" align="center" justify="center">
      <icon name="list-checks" size="xl"/>
    </box>
    <box flex={1} gap={1}>
      **P2｜预注册补充诊断池**
      
      固定策略名单、合法种子名单、episode 预算及停止规则，执行全部预定重放，不得见到跌倒才停止。
    </box>
  </row>
  <box padding="0 0 0 10px">
    <icon name="arrow-down" color="secondary"/>
  </box>
  <row align="start">
    <box background="surface" radius="lg" size="36px" align="center" justify="center">
      <icon name="shield-alert" size="xl"/>
    </box>
    <box flex={1} gap={1}>
      **P3｜预算耗尽仍无有效配对**
      
      保留 UNRESOLVED，不降级判据，不制造跌倒，不借用复核池。
    </box>
  </row>
</card>

具体 checkpoint 检索方面，优先查 T1 A1 历史稳定性失败记录。此前项目记录曾报告 A1 出现跌倒，但本轮附件中的 A1 在 8–15 全部完赛，因此不能直接把本轮 A1 当作已验证的跌倒样本；尤其不能为补齐 H-R2 而利用复核池中的已知失败种子。

### 跌倒必须分层

| 配对类型 | 是否可以用于 H-R2 |
|---|---|
| fall_finished ↔ fall_finished | 可以，使用相同任务目标排序 |
| fall_dnf ↔ fall_dnf | 可以，但需另行冻结 DNF 进度目标 |
| clean_finish ↔ fall_finished | 单独报告，不与同层配对混合 |
| clean_finish ↔ fall_dnf | 仅作风险代价诊断 |
| 人为注入跌倒或修改物理参数产生跌倒 | 禁止 |

特别是，起步更快但最终 DNF 的轨迹获得更低回报，本身并不是奖励错误。

简报列出的跌倒惩罚为 t=0 时 −850/步、t=15 时 −475/步、t=30 时 −100/步。这些数字属于参数推导而非轨迹实测。<FileCite ref_id="turn0file0" line_range_start={28} line_range_end={37}/>

**假设 H-RISK：** 强烈的早期跌倒惩罚可能使 PPO 学得保守起步策略，即使所有成功轨迹都满足 H-R1 的正确排序。

这个假设值得保留，但现有结果既不支持也不否证它。即使未来证明去掉该惩罚项会改变轨迹排序，也只能证明奖励项的计分影响，不能直接证明重新训练后策略会更快起步。

---

## (d) H-R2 可预注册统计判据

<badge color="warning">REVISE</badge>

**一句理由：** 必须同时冻结配对资格、独立统计单位、实质性反转比例阈值和预算停止规则，不能以任意数量的跌倒轨迹或单次反转直接裁决奖励机制。

以下全部属于**待冻结工程判据建议**，不是对现有冻结协议的重算，也不是文献结论。

### D1. 先区分两个检测问题

| 检测项 | 问题 |
|---|---|
| H-R2-OBJECTIVE | 当前奖励是否错误地偏好任务表现更差的轨迹？ |
| H-R2-ABLATION | 移除跌倒剩余时间惩罚后，错误排序是否得到纠正？ |

前者检测目标错位，后者定位具体奖励项。二者不能互相替代。

### D2. 配对准入

建议每个主分析分层满足以下条件：

| 参数 | 建议冻结值 |
|---|---|
| 同 seed 配对 | 必须 |
| 物理环境及奖励配置 | 一致 |
| PPO 策略权重 | 冻结 |
| 跌倒结果分层 | 一致 |
| 时间差 | 超出冻结的时间分辨率或容差 |
| 回报差 | 超出冻结的数值容差 |
| 统计独立单位 | seed |
| 每个 seed 主分析配对 | 最多 1 对 |
| 有效独立配对目标 | 40 对 |
| 新训练步数 | 0 |

如果存在多个策略共享同一个 seed，可以保留所有配对用于描述性分析，但不能将其当作彼此独立的样本。主分析配对选择规则须在查看回报排序之前冻结。

对于 fall_dnf，若首米或终点时间不存在，不得用任意惩罚时间填补；应另行定义基于真实进度的 DNF 诊断，不得直接套用 H-R1 的双时间排序。

### D3. 统计裁决

设有效独立配对数为 \(n\)，目标排序反转次数为 \(k\)，反转比例为：

\[
\hat p=\frac{k}{n}
\]

建议预注册：

- 实质性反转率阈值 \(p_*=10\%\)；
- 使用双侧 95% Clopper–Pearson 精确二项置信区间 \([L,U]\)；
- 达到预设样本量后一次性作出主裁决。

| 条件 | H-R2-OBJECTIVE 裁决 |
|---|---|
| 有效独立配对不足 40 | UNRESOLVED |
| \(L>0.10\) | SUPPORTED |
| \(U<0.10\) | NOT SUPPORTED ABOVE THRESHOLD |
| CI 跨越 0.10 | UNRESOLVED |

这里的 10% 是待冻结的工程容忍度，不是统计学自然常数，也不是经本系统实测标定的阈值。

{@body const [k,setK]=DIL.useState(0)}
{@body const n=40}
{@body const cdf=(x,p)=>{if(x<0)return 0;if(x>=n)return 1;if(p<=0)return 1;if(p>=1)return 0;let a=Math.pow(1-p,n),s=a;for(let i=1;i<=x;i++){a*=((n-i+1)/i)*(p/(1-p));s+=a;}return Math.min(1,s);}}
{@body const root=(x,target)=>{let lo=0,hi=1;for(let j=0;j<65;j++){let m=(lo+hi)/2;if(cdf(x,m)>target)lo=m;else hi=m;}return (lo+hi)/2;}}
{@body const low=k===0?0:root(k-1,0.975)}
{@body const high=k===n?1:root(k,0.025)}
{@body const status=low>0.1?"SUPPORTED":high<0.1?"NOT SUPPORTED ABOVE THRESHOLD":"UNRESOLVED"}
<card gap={3}>
  <title>H-R2 拟议判据模拟器</title>
  <caption>假定未来获得 40 个独立有效配对，非本轮实测结果。</caption>
  <row align="center">
    **反转次数 k**
    <spacer/>
    <title size="xl" tabularNums={true}>{k} / 40</title>
  </row>
  <slider min={0} max={40} step={1} value={k} onChange={setK} marks={[{"value":0,"label":"0"},{"value":10,"label":"10"},{"value":20,"label":"20"},{"value":30,"label":"30"},{"value":40,"label":"40"}]}/>
  <grid columns={2}>
    <grid-item>
      <caption>观察反转率</caption>
      <title size="xl" tabularNums={true}>{(k/n*100).toFixed(1)}%</title>
    </grid-item>
    <grid-item>
      <caption>精确 95% CI</caption>
      <title size="xl" tabularNums={true}>{(low*100).toFixed(1)}–{(high*100).toFixed(1)}%</title>
    </grid-item>
  </grid>
  <svg viewBox="0 0 320 100" width="100%">
    <rect x="18" y="24" width="284" height="34" rx="4" fill="#64748b" fillOpacity=".08"/>
    <rect x="18" y="24" width="28.4" height="34" rx="3" fill="#0D9488" fillOpacity=".13"/>
    <line x1="46.4" y1="16" x2="46.4" y2="66" stroke="#D97706" strokeDasharray="4 3" strokeWidth="1.5"/>
    <text x="46.4" y="10" textAnchor="middle" fontSize="9" fill="#D97706">10% 阈值</text>
    <line x1={18+low*284} x2={18+high*284} y1="41" y2="41" stroke="#64748b" strokeWidth="3"/>
    {#each [low,high] as p}
      <line x1={18+p*284} x2={18+p*284} y1="34" y2="48" stroke="#64748b" strokeWidth="2"/>
    {/each}
    <circle cx={18+k/n*284} cy="41" r="5" fill={status==="SUPPORTED"?"#DC2626":status==="UNRESOLVED"?"#D97706":"#0D9488"}/>
    {#each [0,.25,.5,.75,1] as p}
      <text x={18+284*p} y="82" fontSize="10" fill="currentColor" textAnchor="middle">{p*100}%</text>
    {/each}
  </svg>
  <divider/>
  <row>
    <caption>模拟裁决</caption>
    <spacer/>
    <text color={status==="SUPPORTED"?"danger":status==="UNRESOLVED"?"warning":"success"} weight="medium" size="sm">{status}</text>
  </row>
</card>

以这一候选协议为例，40 对中零反转可以把上置信限压到 10% 以下；若反转次数较少但置信区间仍跨越 10%，则不能关闭 H-R2。

需要注意，推断范围仅限预注册策略与种子来源所代表的诊断分布，不能推广到所有 PPO 策略或者整个 MuJoCo 状态空间。

### D4. 奖励项归因

如果 H-R2-OBJECTIVE 成立，还必须记录同一批轨迹在替代奖励下的变化：

| 当前奖励 | 替代奖励 | 解释 |
|---|---|---|
| 反转 | 正确排序 | 支持该惩罚项造成目标错位 |
| 反转 | 仍然反转 | 该惩罚项不足以解释错位 |
| 正确排序 | 反转 | 移除惩罚可能损害目标对齐 |
| 正确排序 | 正确排序 | 未发现排序层面的缺陷 |

只有第一类能够直接支持该奖励项对所观察反转的归因，而且归因仍然限定于固定轨迹的重新计分，不涉及策略训练的因果响应。

### D5. 预算及停止规则

建议先使用历史资产补证。如果确实需要新增重放，则可提出一个两臂 × 64 个合法新诊断种子、最多 128 episodes 的候选预算。

该预算需要单独授权，不得视为现有 Task 2/3 的 24-episode 冻结预算已经自动扩容。

全部预定重放完成后，若仍无法形成 40 个合格独立配对，保留 `UNRESOLVED`。禁止为了获得所需统计显著性持续更换策略、增加种子或调整反转阈值。

---

## R2 最终裁决汇总

| 问题 | 裁决 | 一句最终理由 |
|---|---|---|
| (a) H-R1 工具语义 | <text color="success" weight="medium">CONFIRM</text> | clean 分层的当前与替代奖励恒等，目标排序反转才是正确检测对象。 |
| (b) 首米物理干预放行 | <text color="warning" weight="medium">REVISE</text> | 有效的 0/8 反转证据支持限定诊断，但不足以关闭奖励风险机制审计。 |
| (c) H-R2 真实取证 | <text color="warning" weight="medium">REVISE</text> | 优先复用历史真实跌倒资产，再按冻结预算补充重放，禁止结果导向采样。 |
| (d) H-R2 统计判据 | <text color="warning" weight="medium">REVISE</text> | 建议 40 个独立有效配对、95% 精确 CI、10% 实质性反转阈值，待正式冻结。 |

**机读裁决：**

```yaml
review_id: LEVER-MAP-CONSULT-R2
evidence_level: CROSS_MODEL_CHALLENGED
independent_evidence: false

verdicts:
  a: CONFIRM
  b: REVISE
  c: REVISE
  d: REVISE

hr1_tool_semantic_defect: CONFIRMED_AS_DESCRIBED
hr1_objective_definition: CONFIRMED
hr1_objective_screen: PASS
hr1_objective_inversions: 0
hr1_objective_pairs: 8
hr1_generalized_conclusion: NOT_ESTABLISHED

hr2_pairs: 0
hr2_status: UNRESOLVED
reward_mechanism_excluded: false

first_meter_lever: NOT_FALSIFIED
bounded_zero_training_diagnostic: GO
training_authorized_by_this_review: false
e09_screen_reopen: false
review_pool_16_39_access: FORBIDDEN

proposed_hr2_protocol:
  status: PROPOSED_NOT_FROZEN
  target_independent_pairs: 40
  material_inversion_rate: 0.10
  confidence_level: 0.95
  ci_method: CLOPPER_PEARSON
  fabricated_falls: FORBIDDEN
  additional_budget_requires_approval: true
```

本轮最重要的收获不是证明奖励没有问题，而是**纠正了一个原本无论输入什么 clean_finish 数据都无法发现目标缺陷的检测器，并首次取得了具有可证伪性的 H-R1 实测证据。** H-R2 则必须继续作为已知缺口保留，不能被 H-R1 的筛查通过所覆盖。<MemoryCite />
