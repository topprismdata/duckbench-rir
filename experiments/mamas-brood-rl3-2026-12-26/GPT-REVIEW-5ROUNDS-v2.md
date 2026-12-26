会话: 6b2fcf8d-5270-83e8-8be9-99e67d92357e
标题: RL换层方案评审
取回时间: 2026-12-26T14:46:46.435Z
v2 复审（第 2 次评审，2 条 assistant 消息）
---

# RLR3-PLAN-v2｜五轮独立复审终裁

**裁决：REVISE — 方向与整体实验架构通过，尚有 5 项 P1 残留，暂不批准冻结。**

本轮不要求推翻方案，也不增加新的研究层。v2 已经解决了 v1 中最重要的因果归因问题，但仍存在若干会导致实验执行时出现歧义、错误晋级或证据污染的合同缺口。

尤其值得关注的是新增的 R2 勘误证据：**最终参与竞技评测的实际是 warm 阶段权重，而非训练终档；与此同时，训练后期出现了明显的运动输出塌缩。** 这一事实改变了 R3 的诊断优先级。

<card gap={3}>
  <caption>RLR3-PLAN-v2 · 原始 P1 整改验收</caption>
  <row align="center">
    <title size="3xl" color="default" tabularNums={true}>7 / 12</title>
    <spacer/>
    <badge color="warning">REVISE</badge>
  </row>
  <box direction="row" gap={1}>
    {#each [1,1,0,1,0,0,0,1,0,1,1,1] as v}
      <box flex={1} height={12} radius="xs" background={v?"#26966b":"#d99a38"}/>
    {/each}
  </box>
  <row>
    <row align="center" gap={1}><box size="10px" radius="sm" background="#26966b"/><caption>7 项通过</caption></row>
    <row align="center" gap={1}><box size="10px" radius="sm" background="#d99a38"/><caption>5 项待整改</caption></row>
  </row>
  <divider/>
  <grid columns={3}>
    <grid-item>
      <caption>P0 阻断</caption>
      <title size="xl">0</title>
    </grid-item>
    <grid-item>
      <caption>P1 残留</caption>
      <title size="xl">5</title>
    </grid-item>
    <grid-item>
      <caption>P2 勘误</caption>
      <title size="xl">4</title>
    </grid-item>
  </grid>
</card>

本次属于设计合同复审，依据所提交的 v2 全文及既往战役记录进行。未独立读取仓库、校验 `56f28930` 对应文件、重跑 CLI 或核验历史完整种子清单。因此，以下 APPROVED 指设计条款通过，不等于执行证据已经验收。

---

## 第一轮｜12 项 P1 逐项闭环审查

### 1.1 原始整改追溯表

| 原编号 | 审查对象 | 裁决 | 依据 |
|---|---|---|---|
| P1-01 | R2 否证收窄 | <text color="success">APPROVED</text> | 已区分配方失败与奖励层否证 |
| P1-02 | D0–D4 对照 | <text color="success">APPROVED</text> | 原生、RL、历史程序对照齐备 |
| P1-03 | D 层控制合同 | <text color="warning">REVISE</text> | 缺少重大偏差判定及终档诊断 |
| P1-04 | 全链遥测 | <text color="success">APPROVED</text> | 字段覆盖充分，允许明确缺测 |
| P1-05 | 诊断分流 | <text color="warning">REVISE</text> | 定性描述未转化为可执行判据 |
| P1-06 | 三池互斥 | <text color="warning">REVISE</text> | 历史隔离及新增候选准入未闭合 |
| P1-07 | 统计合同 | <text color="warning">REVISE</text> | +15pp 丢失、参照歧义、统计细则不足 |
| P1-08 | 2×2 归因 | <text color="success">APPROVED</text> | 数学定义正确 |
| P1-09 | CLI 上报治理 | <text color="warning">REVISE</text> | 一致性验证与外部授权循环依赖 |
| P1-10 | C 层拆分 | <text color="success">APPROVED</text> | 干预因子已拆分，训练仍保持关闭 |
| P1-11 | A1 重定义 | <text color="success">APPROVED</text> | 已消除与 K1 的直接重复 |
| P1-12 | B 层信息上界 | <text color="success">APPROVED</text> | 已建立信息价值验证与依赖隔离 |

### 1.2 新增实测改变了根因排序

v2 的勘误数据显示：

<card gap={3}>
  <title size="md">R2 训练后期运动输出变化</title>
  <caption>按草案报告值，分别以各自初始读数归一化</caption>
  {#each [{name:"vx",a:0.113,b:0.006},{name:"yaw",a:0.859,b:0.085}] as d}
    <box gap={1}>
      <row align="center">
        **{d.name}**
        <spacer/>
        <text color="danger" weight="medium">下降 {((1-d.b/d.a)*100).toFixed(1)}%</text>
      </row>
      <row align="center">
        <box width="42px"><caption>前期</caption></box>
        <box flex={1} height={15} radius="xs" background="surface-tertiary" clip>
          <box background="#6489b9" height={15} width="100%" radius="xs"/>
        </box>
        <box width="45px"><text size="sm" textAlign="end" tabularNums={true}>{d.a.toFixed(3)}</text></box>
      </row>
      <row align="center">
        <box width="42px"><caption>后期</caption></box>
        <box flex={1} height={15} radius="xs" background="surface-tertiary" clip>
          <box background="#d97757" height={15} width={`${d.b/d.a*100}%`} radius="xs"/>
        </box>
        <box width="45px"><text size="sm" textAlign="end" tabularNums={true}>{d.b.toFixed(3)}</text></box>
      </row>
    </box>
  {/each}
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>vx 后期保留比例</caption>
      <title size="xl">5.31%</title>
    </grid-item>
    <grid-item>
      <caption>yaw 后期保留比例</caption>
      <title size="xl">9.90%</title>
    </grid-item>
  </grid>
  <caption>这些读数提示运动输出塌缩，但尚不能区分策略退化、指令分布变化或状态占用变化。</caption>
</card>

现在必须把两个问题拆开：

| 问题 | 当前证据对应对象 |
|---|---|
| 为什么 CLI 竞技表现差？ | warm 导出权重 |
| 为什么训练后期连续零分？ | R2 后期及终档权重 |
| 为什么训练后运动量显著下降？ | 需要匹配指令及状态分布后诊断 |
| 为什么 TS-best 选择 warm？ | checkpoint 选择机制与评价合同 |

**不能用终档塌缩直接解释 warm 权重的 4/64；同样不能用 warm 权重的 4/64 代表终档竞技能力。**

### P1-V2-01｜D 层补齐 checkpoint 分离与判定合同

建议保留 D0–D4，不重新编号，增加两个诊断子臂：

| 子臂 | 权重 | 用途 |
|---|---|---|
| D2-W | warm ckpt-0253952 | 已有竞技结果的身份复现 |
| D2-F | R2 最终实际 checkpoint | 终档运动及竞技退化诊断 |

如果终档无法导出为官方可运行格式，则 D2-F 只在训练环境或离线 runner 进行诊断，标记 `CLI_UNAVAILABLE`，不得将其与 D2-W 合并统计。

控制合同还需要明确四类判定：

| 检测项 | 建议处置 |
|---|---|
| 权重 SHA、节点绑定或动作维度不一致 | 硬失败，暂停后续实验 |
| 动态指令没有到达 move 输入 | 硬失败 |
| 同一输入下动作裁剪、缩放与声明不符 | 硬失败 |
| 合同正确但实际运动能力差 | 记录能力缺陷，不冒充接口故障 |

最后一条尤其重要。**运动策略性能差和运动接口实现错误是两个不同的诊断结论。**

建议使用固定转向指令序列、固定初始状态和分负载状态，测量指令响应。不要只用自然对局中的平均速度直接判断策略塌缩。

---

## 第二轮｜离线与官方一致性：5pp 是否合理

**裁决：5pp 可以保留为工程容差，但当前定义不足以证明离线 runner 可替代官方 CLI。**

### 2.1 64 rounds 的问题不是只有样本量

64 rounds 下，每一场胜负对应 1.5625 个百分点。

| 胜局数差值 | 胜率差 | 当前判定 |
|---:|---:|---|
| 0 | 0.00pp | PASS |
| 1 | 1.56pp | PASS |
| 2 | 3.13pp | PASS |
| 3 | 4.69pp | PASS |
| 4 | 6.25pp | FAIL |

因此，当前 5pp 实际允许两侧最多相差三个胜局的净数量。

但是，净胜率差并不能描述逐场一致性。

### 2.2 当前合同存在一个确定性反例

假设离线和官方各执行 64 场：

<card gap={2}>
  <title size="md">相同胜率不等于相同模拟结果</title>
  <caption>构造反例，非实际运行数据</caption>
  {#each [{n:"离线 runner",flip:false},{n:"官方 CLI",flip:true}] as row}
    <box gap={1}>
      <row align="center">
        <text weight="medium" size="sm">{row.n}</text>
        <spacer/>
        **32/64**
      </row>
      <svg viewBox="0 0 320 43" width="100%">
        {#each Array.from({length:64},(_,i)=>i) as i}
          <rect x={2+i%32*9.9} y={2+Math.floor(i/32)*20} width="8" height="17" rx="1.5" fill={(i<32)!==row.flip?"#27976f":"#d97c65"}/>
        {/each}
      </svg>
    </box>
  {/each}
  <row gap={4}>
    <row align="center" gap={1}><box size="9px" background="#27976f" radius="sm"/><caption>胜</caption></row>
    <row align="center" gap={1}><box size="9px" background="#d97c65" radius="sm"/><caption>负</caption></row>
  </row>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>净胜率差</caption>
      <title color="success" size="2xl">0pp</title>
      <caption>原合同 PASS</caption>
    </grid-item>
    <grid-item>
      <caption>逐场结果一致率</caption>
      <title color="danger" size="2xl">0%</title>
      <caption>实际不可替代</caption>
    </grid-item>
  </grid>
</card>

即使没有这么极端，离线 runner 也可能对高速策略存在系统性偏差，而 D0–D4 恰好没有覆盖相关速度区间。

因此，一致性需要验证**逐场结果、机制和适用范围**，不能只验证最终胜率。

### 2.3 建议采用三级一致性合同

| 层级 | 判定内容 | 建议阈值 |
|---|---|---|
| L0 身份一致 | 引擎版本、对手、程序、权重、种子、边序、终局规则 | 100% |
| L1 结果一致 | 每个配置×对手的净胜率差 | ≤5pp |
| L1 逐场一致 | 同一 seed/round/side 的 W-L-BL 分类一致率 | ≥95% |
| L2 机制一致 | 首次拾取、送达、摔倒、状态转移等关键事件 | 无已知系统性偏差 |
| L2 覆盖范围 | 覆盖拟筛选速度及转向边界 | 未覆盖区域不授权替代 |

以上 95% 是建议的工程阈值，而不是依据现有样本估计得出的统计结论。

若双方理论上使用完全相同的确定性物理引擎，原则上应先要求逐场一致；出现差异后解释其来源，再决定是否接受容差。无法解释的差异不应仅因数量少而直接放行。

此外，64 rounds 不得与 64 个独立 seed 混用。若每个 seed 执行 8 rounds，64 rounds 实际可能只有 8 个独立种子簇。

### 2.4 不一致时的回退路径

<card gap={2}>
  <svg viewBox="0 0 340 303" width="100%">
    <rect x="71" y="5" width="198" height="37" rx="7" fill="#64748b" fillOpacity=".1" stroke="#64748b"/>
    <text x="170" y="28" fontSize="12" textAnchor="middle" fill="currentColor">取得有限 CLI 校准授权</text>
    <path d="M170 42V58" stroke="#999" fill="none"/>
    <path d="M170 58 L276 93 L170 128 L64 93 Z" fill="#64748b" fillOpacity=".08" stroke="#64748b"/>
    <text x="170" y="90" textAnchor="middle" fontSize="11" fill="currentColor">L0 / L1 / L2</text>
    <text x="170" y="105" textAnchor="middle" fontSize="11" fill="currentColor">一致性达标？</text>
    <path d="M64 93H45V151 M276 93H295V151" fill="none" stroke="#999"/>
    <text x="35" y="131" fontSize="10" fill="#16a34a" textAnchor="middle">是</text>
    <text x="306" y="131" fontSize="10" fill="#d97706" textAnchor="middle">否</text>
    <rect x="3" y="151" width="153" height="48" rx="7" fill="#16a34a" fillOpacity=".08" stroke="#16a34a"/>
    <text x="79" y="170" fontSize="11" textAnchor="middle" fill="currentColor">允许离线 SCREEN</text>
    <text x="79" y="186" fontSize="10" textAnchor="middle" fill="currentColor">仅限已覆盖参数域</text>
    <rect x="184" y="151" width="153" height="48" rx="7" fill="#d97706" fillOpacity=".08" stroke="#d97706"/>
    <text x="260" y="170" fontSize="11" textAnchor="middle" fill="currentColor">暂停替代资格</text>
    <text x="260" y="186" fontSize="10" textAnchor="middle" fill="currentColor">定位差异并重新校准</text>
    <path d="M79 199V235 M260 199V218H170V235 M260 218H295V235" fill="none" stroke="#999"/>
    <rect x="3" y="235" width="115" height="54" rx="7" fill="#64748b" fillOpacity=".08" stroke="#64748b"/>
    <text x="60" y="256" textAnchor="middle" fontSize="10.5" fill="currentColor">官方确认及终验</text>
    <text x="60" y="273" textAnchor="middle" fontSize="10" fill="currentColor">另需外部授权</text>
    <rect x="126" y="235" width="92" height="54" rx="7" fill="#64748b" fillOpacity=".08" stroke="#64748b"/>
    <text x="172" y="256" textAnchor="middle" fontSize="10.5" fill="currentColor">授权后改用</text>
    <text x="172" y="273" textAnchor="middle" fontSize="10" fill="currentColor">官方评测</text>
    <rect x="226" y="235" width="111" height="54" rx="7" fill="#d97706" fillOpacity=".08" stroke="#d97706"/>
    <text x="281" y="256" textAnchor="middle" fontSize="10.5" fill="currentColor">无授权则 HOLD</text>
    <text x="281" y="273" textAnchor="middle" fontSize="10" fill="currentColor">仅保留诊断结果</text>
  </svg>
</card>

### P1-V2-02｜修复一致性验证和 CLI 权限的循环依赖

目前 §3.5 要求先跑官方 CLI 才能获得离线替代资格，而 §8 又要求 Phase 0 走已经获得替代资格的离线 runner。

需要增加独立校准阶段 `P0-CAL`，并明确授权分级：

| 权限字段 | 初始状态 |
|---|---|
| offline_diagnostics_authorized | 由 owner 决定 |
| cli_calibration_authorized | false |
| offline_screen_certified | false |
| bulk_external_reporting_authorized | false |
| official_submit_authorized | false |

未经 CLI 校准授权，可以进行纯离线诊断，但不得将结果登记为已经通过官方一致性验证的正式筛选证据。

如果计划采用 D0–D4、双对手、每配置每对手 64 rounds，初始校准规模即为 **640 rounds**；若 D2-F 也参与则为 768 rounds。实际 runs 上报条数须根据 CLI 的聚合行为另算，不能将 rounds 数直接当成上传次数。

---

## 第三轮｜种子池隔离及实验生命周期

**裁决：区段算术正确，历史隔离尚未被证明，实验生命周期存在缺口。**

### 3.1 当前区间审查

<card gap={2}>
  <title size="md">R3 种子池分布</title>
  <svg viewBox="0 0 340 137" width="100%">
    {#each [{a:0,b:40,c:"#9ca3af"},{a:40,b:100,c:"#c2a16d"},{a:100,b:116,c:"#7ca4d4"},{a:116,b:180,c:"#477bb8"},{a:180,b:308,c:"#258e76"}] as p}
      <rect x={12+p.a*1.025} y="48" width={(p.b-p.a)*1.025-1} height="28" rx="2" fill={p.c}/>
    {/each}
    <g stroke="currentColor" strokeOpacity=".5" fill="none">
      <path d="M12 80V86 M53 80V86 M114.5 80V86 M130.9 80V103 M196.5 80V86 M327.7 80V86"/>
      <path d="M122 47V25H147"/>
    </g>
    <g fontSize="10" fill="currentColor">
      <text x="12" y="98" textAnchor="middle">0</text>
      <text x="53" y="98" textAnchor="middle">40</text>
      <text x="112" y="98" textAnchor="middle">100</text>
      <text x="131" y="115" textAnchor="middle">116</text>
      <text x="196" y="98" textAnchor="middle">180</text>
      <text x="328" y="98" textAnchor="middle">307</text>
      <text x="150" y="28" fontSize="10">SCREEN · 16</text>
      <text x="163" y="66" fill="#ffffff" textAnchor="middle">64</text>
      <text x="262" y="66" fill="#ffffff" textAnchor="middle">128</text>
    </g>
  </svg>
  {#each [{n:"0–39",v:"已披露历史池",c:"#9ca3af"},{n:"40–99",v:"不入本轮三池，仍需核历史用途",c:"#c2a16d"},{n:"100–115",v:"SCREEN · 16 seeds",c:"#7ca4d4"},{n:"116–179",v:"CONFIRM · 64 seeds",c:"#477bb8"},{n:"180–307",v:"HOLDOUT · 128 seeds",c:"#258e76"}] as p}
    <row align="center">
      <box size="10px" background={p.c} radius="sm"/>
      <box width="75px"><text size="sm" weight="medium">{p.n}</text></box>
      <text size="sm">{p.v}</text>
    </row>
  {/each}
</card>

三个区段之间确实没有交集，样本数量也正确。

但草案仅明确排除了历史 0–39 区间，而此前 brood 战役至少还使用过 40–71。虽然这些种子没有与当前候选池直接相交，但这足以说明，不能将 0–39 视为完整历史记录。<MemoryCite />

### 3.2 历史隔离需要机器可核验

建议保留现有 100–307 的区段，不要求现在重新抽种，但增加冻结前检查：

```text
historical_exposed_seeds
phase0_diagnostic_seeds
calibration_seeds
screen_seeds
confirm_seeds
holdout_seeds
```

必须满足：

```text
SCREEN ∩ CONFIRM = ∅
SCREEN ∩ HOLDOUT = ∅
CONFIRM ∩ HOLDOUT = ∅

HISTORICAL ∩ (SCREEN ∪ CONFIRM ∪ HOLDOUT) = ∅

(DIAGNOSTIC ∪ CALIBRATION)
    ∩ (SCREEN ∪ CONFIRM ∪ HOLDOUT) = ∅
```

诊断池与校准池可以相互复用，但不得进入正式三池。

尤其要核实 kit 中 seed 的实际含义：如果一个起始 seed 会展开成连续多个 round seed，必须对展开后的真实场景身份检查交集，不得只比较 CLI 输入参数。

### 3.3 §9 的执行顺序有一个更严重的缺口

当前执行序列：

```text
A3_SCREEN
→ CONFIRM
→ A1_IF_JUSTIFIED
→ B/C/E_BY_DIAGNOSIS
→ HOLDOUT
```

假设 A3 确认完成后，A1 修改了状态机，或者 B 引入了编码器，或者 C 更换了权重。

此时候选已经改变，却可以按照当前序列直接进入 HOLDOUT。

这相当于允许一个没有通过自身 SCREEN 和 CONFIRM 的新候选消耗终验池。

### P1-V2-03｜种子闭包及候选重新准入

建议冻结为以下状态机：

<card gap={2}>
  <svg viewBox="0 0 340 323" width="100%">
    {#each [{y:5,t:"候选冻结：program + move + sense SHA"},{y:62,t:"SCREEN · 已注册候选筛选"},{y:119,t:"CONFIRM · Top 2 + 固定参照"},{y:176,t:"唯一候选身份锁定"},{y:233,t:"HOLDOUT · 终验 + 2×2 归因"},{y:290,t:"裁决 / 本轮关闭"}] as p,i}
      <rect x="8" y={p.y} width="254" height="30" rx="6" fill={i===4?"#16a34a":"#64748b"} fillOpacity=".09" stroke={i===4?"#16a34a":"#64748b"}/>
      <text x="135" y={p.y+19} fontSize="10.8" textAnchor="middle" fill="currentColor">{p.t}</text>
      {#if i<5}
        <path d={`M135 ${p.y+30}v25 m-4 -5 l4 5 l4 -5`} stroke="#999" fill="none" strokeWidth="1.3"/>
      {/if}
    {/each}
    <path d="M262 134H307V20H264 M269 16L264 20L269 24" fill="none" stroke="#d97706" strokeWidth="1.5"/>
    <text x="322" y="78" transform="rotate(90 322 78)" fill="#d97706" fontSize="10.5" textAnchor="middle">候选变化重新准入</text>
    <text x="274" y="207" fontSize="10" fill="#d97706">禁止</text>
    <text x="274" y="221" fontSize="10" fill="#d97706">变更</text>
  </svg>
  <caption>基于已经查看的确认结果产生的新候选，不得将旧确认池继续称为独立确认池。</caption>
</card>

新增条件：

- 预注册的 A3 同一批候选可以共享 SCREEN 和 CONFIRM。
- 更换程序、权重、编码器、影响动作的配置，即为新候选。
- 根据已查看的 CONFIRM 结果设计新候选，必须使用新的未暴露确认池。
- HOLDOUT 在所有候选身份锁定之前不得查看。
- 2×2 矩阵四臂必须在 HOLDOUT 开封前登记，而不是根据终验结果临时决定是否追加对照。

这样才不会出现边研究、边消耗独立证据的情况。

---

## 第四轮｜A3 慢速档、B 层并行及诊断分流

### 4.1 A3-V 是否增加 0.06？

**裁决：YES，但作为机制诊断档，不建议直接纳入第一批竞技候选。**

<card gap={2}>
  <title size="md">A3-V 建议速度覆盖</title>
  <caption>按指令数值相对 0.18 基准计算，不代表实际物理速度</caption>
  {#each [{v:0.06,n:"慢速诊断",c:"#d49a42"},{v:0.12,n:"低速候选",c:"#7899c4"},{v:0.18,n:"原始基准",c:"#289578"},{v:0.24,n:"加速候选",c:"#7899c4"},{v:0.30,n:"高速边界",c:"#7899c4"}] as p}
    <row align="center">
      <box width="36px"><text weight="medium" size="sm">{p.v.toFixed(2)}</text></box>
      <box flex={1} height={15} background="surface-tertiary" radius="xs" clip>
        <box height={15} background={p.c} width={`${p.v/.3*100}%`} radius="xs"/>
      </box>
      <box width="45px"><text size="sm" textAlign="end">{Math.round(p.v/.18*100)}%</text></box>
      <box width="72px"><caption textAlign="end">{p.n}</caption></box>
    </row>
  {/each}
</card>

增加这一档有三个实际价值：识别低速死区、判断转向过程中是否存在明显的平移干扰、检查携带态是否对速度变化异常敏感。

但不能因为 R2 后期 `vx=0.006`，就直接认为 `cmd_vx=0.06` 有利。两者可能根本不是相同口径。

建议登记：

```text
D-V006
role = DIAGNOSTIC_ONLY
competitive_candidate = false
eligible_for_top2 = false
```

若发现低速确实能提高拾取或转向能力，再预注册为下一批正式策略候选。

### 4.2 A3 的 13 个配置必须消除计数歧义

当前 13 的计算为：

| 实验族 | 非基准配置数 |
|---|---:|
| K | 2 |
| R | 2 |
| V | 3 |
| G | 2 |
| W | 2 |
| P | 1 |
| 共用基准 | 1 |
| 合计 | **13** |

这个结果成立的前提是 V/G/W/P 每种变化只有一套目标节点范围。

如果 V/G/W/P 均分别对 seek 和 home 做独立扫描，则为：

\[
1+2+2+2(3+2+2+1)=21
\]

因此，“seek/home 参数分开注册”和“13 配置”并非天然兼容。

建议第一批直接采用：

**13 个正式配置，控制类 V/G/W/P 仅修改 seek；home 固定。**

若 Phase 0 发现主要问题发生在 home，改为镜像的 home-only 批次，但必须在第一场正式筛选前确定并冻结，不得边跑边换。

### 4.3 B0–B3 能否进入 Phase 0 并行？

**裁决：允许 B0–B2 作为纯离线诊断并行；B3 有条件允许。**

| 实验 | Phase 0 并行裁决 | 边界 |
|---|---|---|
| B0 | APPROVED | 复用合法标量 |
| B1 | APPROVED | 纯离线 oracle 诊断 |
| B2 | APPROVED | 预设误差与延迟，不训练 |
| B3 | CONDITIONAL | 仅限已经存在、冻结且适配的编码器 |
| 新训练 brood 编码器 | NOT AUTHORIZED | 后续单独准入 |
| 使用正式 HOLDOUT | NOT AUTHORIZED | 严格隔离 |

这里需要纠正一个容易混淆的地方：已经拥有 `picture.f32` 数据和 sense-oppvel 管线，并不代表已经拥有能预测鸭苗方位与距离的模型。

如果 B3 尚无适合的现成权重，登记 `NOT_AVAILABLE` 即可，不为了补齐矩阵启动训练。

同时，B1 是指定控制器下的信息价值诊断，不是所有可能感知模型的严格数学上界。B1 失败只能否证当前信息接入方式的收益，不能否证整个感知方向。

### 4.4 Phase 0 的分流规则仍不具备机器执行能力

当前仍然使用“明显偏离”“频繁切换”“稳定交付”“携带退化”等描述。

这些词可以用于说明设计意图，但不能直接作为预注册阶段门。

### P1-V2-04｜分流量化及多故障优先级

建议建立独立的诊断判据表。以下是我建议的初始工程阈值，可由 owner 在未查看 R3 正式实验结果前调整。

| 编号 | 建议触发条件 | 分流 |
|---|---|---|
| DX-01 | 权重、指令、运行时合同存在硬错误 | D，暂停其他层 |
| DX-02 | 匹配指令下 RL 实际前进响应低于 walk 的 50% | D/C 诊断 |
| DX-03 | 成功拾取 episode 比例≤10% | A/B 诊断 |
| DX-04 | 已拾取 episode 中成功送达比例≤20% | A/C 诊断 |
| DX-05 | 携带态归一化摔倒率≥空载 2 倍 | C 诊断 |
| DX-06 | 首次交付成功率≥70%，但 hard 未达到 45% | A/E 诊断 |
| DX-07 | 目标切换或转向振荡显著高于匹配正对照 | A/E 诊断 |
| DX-08 | 关键数据缺失或分母不足 | INCONCLUSIVE |

DX-07 仍须在 v2.1 中选定数值阈值和单位，例如每有效追踪秒的目标切换次数，而不是仅写“显著高于”。

还须冻结：

- 摔倒率按有效运动或携带暴露时间归一化，而不是只比次数。
- 分母为零时返回 `UNAVAILABLE`，不允许用 0 替代。
- 每项比率登记最小有效样本量；建议条件事件少于 20 个时不作确定性归因。
- 空载基准为零时不得直接计算倍数，改用预先约定的绝对差或标记证据不足。
- 多项同时触发时，合同错误优先，随后才是运动、导航、交付和对抗效率。
- 诊断命中仅意味着取得对应分支的研究资格，不意味着取得训练授权。

建议把 A3 最终配置清单也纳入该项整改，确保分流结果确实可以决定执行哪套实验。

---

## 第五轮｜统计合同、竞技晋级与冻结终裁

### 5.1 v2 无意中降低了原始晋级门槛

这是本轮必须修正的核心问题之一。

| 晋级条件 | v1 原始要求 | v2 |
|---|---|---|
| Easy≥70% | 有 | 有 |
| Hard≥55% | 有 | 有 |
| 配对提升≥15pp | 有 | **缺失** |
| 95% CI 下界>0 | 上轮建议 | 有 |
| 全样本竞技胜率 | 上轮建议 | 有 |
| RL 独立归因 | 上轮建议 | 有 |

`CI 下界>0` 和 `提升≥15pp` 不能相互替代。

前者衡量是否有可靠的正向改善，后者衡量改善是否达到实际业务价值要求。

例如，一个候选相对于某基线仅提高 3pp，即使样本足够多、CI 下界大于零，也没有满足原来的 +15pp 要求。

### 5.2 正式参照仍然不唯一

v2 §3.2 写的是：

> P0-R（D1/D2 复测）

D1 与 D2 不是同一个策略，不能共同作为一个固定参照。

建议本次 R3-A 明确采用以下身份：

| 角色 | 固定对象 |
|---|---|
| 主程序基线 | D1：P0 + formal1 |
| R2 历史比较 | D2-W：P0 + warm |
| R2 塌缩诊断 | D2-F：P0 + terminal |
| 原生能力基线 | D0：P0 + walk |
| RL 增量参照 | P1 + walk |
| 历史竞技参照 | D3，兼容时使用 |

这一建议的前提是首批 A3 使用 formal1 作为冻结 move。如果 owner 决定使用 warm，则必须在筛选前将主程序基线和 2×2 矩阵中的 R 一并改成 warm。

不得使用 P1-warm 与 P0-formal1 的差值声明纯程序贡献。

### 5.3 冻结两个不同的判决

建议定义：

\[
\Delta_{\mathrm{program}}
=S_{\mathrm{hard}}(P_1,R)-S_{\mathrm{hard}}(P_0,R)
\]

\[
\Delta_{\mathrm{RL}}
=S_{\mathrm{hard}}(P_1,R)-S_{\mathrm{hard}}(P_1,W)
\]

<card gap={3}>
  <title size="md">双门裁决合同</title>
  <box gap={1}>
    <row align="center">
      **G-COMP · 竞技晋级**
      <spacer/>
      <caption>全部满足</caption>
    </row>
    {#each ["Easy 全样本胜率 ≥70%","Hard 全样本胜率 ≥55%","相对固定 P0-R 配对提升 ≥15pp","程序提升 95% CI 下界 >0"] as t}
      <row align="center">
        <icon name="circle-check" color="secondary" size="sm"/>
        <text size="sm">{t}</text>
      </row>
    {/each}
  </box>
  <divider/>
  <box gap={1}>
    <row align="center">
      **G-RL · RL 正向增量**
      <spacer/>
      <caption>独立判决</caption>
    </row>
    {#each ["P1-R 与 P1-W 使用同一程序","全池、同 seed、同边序配对","RL 增量点估计 >0","RL 增量 95% CI 下界 >0"] as t}
      <row align="center">
        <icon name="circle-check" color="secondary" size="sm"/>
        <text size="sm">{t}</text>
      </row>
    {/each}
  </box>
  <divider/>
  <caption>以上是建议冻结的判定条件，图中图标仅表示条件项，不代表实验已通过。</caption>
</card>

两个判决独立输出。

| G-COMP | G-RL | 正式结论 |
|---|---|---|
| PASS | PASS | 竞技目标达到，RL 有独立增量证据 |
| PASS | FAIL | 竞技目标达到，RL 增量未证实 |
| FAIL | PASS | RL 有正向贡献，但未达到竞技要求 |
| FAIL | FAIL | 两项目标均未证实 |

如果本战役的正式提交目标是证明 RL 有价值，建议要求两门均通过后才申请提交。

如果目标是争夺榜单，G-COMP 可以成为竞技提交申请的必要条件，但不能据此声明 RL 战役成功。这一取舍应由 owner 明确冻结，不由执行 agent 临时决定。

### 5.4 统计细则最小补丁

| 字段 | 建议冻结值 |
|---|---|
| bootstrap_unit | seed cluster |
| bootstrap_samples | 10000 |
| bootstrap_rng_seed | 20261227 |
| CI_method | percentile |
| CI_quantiles | 0.025 / 0.975 |
| pairing | 同 seed 的全部 rounds、边序、对手 |
| hard_primary | true |
| easy_role | sanity / non-regression gate |
| best_half_tie_break | seed_id 升序 |
| best_half_odd_n | floor(n/2) |
| missing_pair | INVALID，不进行静默删除 |
| score_denominator | W+L+BL，其他终局按官方规则预注册 |

`best_half` 与 `bottom_half` 保持研究指标身份，不进入因果统计替代完整种子池。

同时补齐一个灰区：

```text
easy >= 70%
AND 15% <= hard < 45%
=> HOLD
```

以及：

```text
45% <= hard < 55%
AND easy >= 70%
=> CONFIRM 可续跑，HOLDOUT 不晋级
```

### P1-V2-05｜恢复效应量门、唯一参照与完整统计合同

该项覆盖上述 §5.1–§5.4。恢复 +15pp 并不是新增门槛，而是恢复 v1 已经声明且未获授权取消的门槛。

---

## 六、P2 非阻断勘误

| 编号 | 问题 | 修订要求 |
|---|---|---|
| P2-V2-01 | 线上评级区间在 1520 重叠 | 中间区间改为 1462≤rating<1520 |
| P2-V2-02 | 评级成熟条件仍只有字段名 | 正式提交前单独冻结数值及读取规则 |
| P2-V2-03 | C0“原配方”存在歧义 | 明确为 formal1 原 reward 等步数续训，而非 R2 PBRS 重跑 |
| P2-V2-04 | A1 循环时间表述 | 改为 60s/4=15s；作为达成四鸭的诊断红线，不作为必败判据 |

C0 还需说明：即使未来补跑等步数对照，也应匹配初始化、训练步数、对手分布、checkpoint 选择规则等。单次补跑不能完全恢复已经发生的 R2 历史因果实验。

---

## 七、最终残留清单与冻结条件

{@body const fixes=[["P1-V2-01","D 层 checkpoint 与控制合同","拆分 D2-W / D2-F，明确硬错误与运动能力不足。"],["P1-V2-02","离线一致性与上报授权","新增 P0-CAL，逐场一致性、适用域及回退路径。"],["P1-V2-03","历史种子与候选生命周期","完整历史暴露检查、诊断池隔离、新候选重新准入。"],["P1-V2-04","分流量化与 A3 roster","冻结判据、分母、最低样本、多故障优先级及节点范围。"],["P1-V2-05","统计与晋级合同","恢复 +15pp、唯一参照、双门判决及 bootstrap 细则。"]]}
{@body const [closed,setClosed]=DIL.useState([])}
<card gap={3}>
  <row align="center">
    <title size="md">RLR3-PLAN-v2.1 最小整改清单</title>
    <spacer/>
    <caption>{closed.length}/5</caption>
  </row>
  <box height={6} background="surface-tertiary" radius="full" clip>
    <box height={6} background="#26966b" radius="full" width={`${closed.length*20}%`}/>
  </box>
  {#each fixes as f,i}
    <checkbox checked={closed.includes(i)} onChange={v=>setClosed(old=>v?[...old,i]:old.filter(x=>x!==i))} lineThrough={false}>
      <box gap={1}>
        <text weight="medium" size="sm">{f[0]} · {f[1]}</text>
        <caption>{f[2]}</caption>
      </box>
    </checkbox>
  {/each}
  <divider/>
  <caption>勾选仅用于整改进度跟踪，不构成复审通过。</caption>
</card>

建议下一轮采用 **v2.1 定点复审**，不重新开放已经通过的 7 项 P1，不要求再次进行完整五轮架构讨论。只要上述五项闭合、已通过条款没有发生实质变化，即可进入冻结终审。

### 各执行面裁决

| 执行面 | 裁决 |
|---|---|
| R2 指定配方停止投入 | CONFIRM |
| R3 整体技术方向 | APPROVED |
| D 层强制前置 | CONFIRM |
| A3-V 0.06 | DIAGNOSTIC_ONLY |
| B0–B2 离线并行设计 | APPROVED |
| B3 使用现有冻结适配权重 | CONDITIONAL |
| 新编码器训练 | NOT AUTHORIZED |
| C0–C3 训练 | NOT AUTHORIZED |
| budget=null | CONFIRM |
| CLI 校准外部上报 | OWNER APPROVAL REQUIRED |
| 批量外部上报 | NOT AUTHORIZED |
| 官方提交 | NOT AUTHORIZED |
| PREREG v2 冻结 | **REVISE** |

## 八、机器可读终裁

```json
{
  "review_id": "RLR3-PLAN-v2",
  "review_date": "2026-12-27",
  "review_rounds": 5,
  "review_scope": "DESIGN_CONTRACT_ONLY",
  "independent_execution": false,
  "repository_verified": false,
  "verdict": "REVISE",
  "architecture": "APPROVED",
  "prereg_freeze": "NOT_APPROVED",
  "p0_count": 0,
  "original_p1_count": 12,
  "original_p1_approved": [
    "P1-01",
    "P1-02",
    "P1-04",
    "P1-08",
    "P1-10",
    "P1-11",
    "P1-12"
  ],
  "original_p1_revise": [
    "P1-03",
    "P1-05",
    "P1-06",
    "P1-07",
    "P1-09"
  ],
  "residual_p1_count": 5,
  "residual_p1": [
    {
      "id": "P1-V2-01",
      "parent": "P1-03",
      "requirement": "CHECKPOINT_SEPARATION_AND_CONTROL_CONTRACT"
    },
    {
      "id": "P1-V2-02",
      "parent": "P1-09",
      "requirement": "PAIRED_RUNTIME_PARITY_AND_CALIBRATION_AUTHORIZATION"
    },
    {
      "id": "P1-V2-03",
      "parent": "P1-06",
      "requirement": "EXPOSURE_MANIFEST_AND_CANDIDATE_READMISSION"
    },
    {
      "id": "P1-V2-04",
      "parent": "P1-05",
      "requirement": "QUANTIFIED_ROUTING_AND_EXPLICIT_A3_ROSTER"
    },
    {
      "id": "P1-V2-05",
      "parent": "P1-07",
      "requirement": "RESTORE_EFFECT_GATE_AND_FREEZE_UNIQUE_REFERENCES"
    }
  ],
  "p2_count": 4,
  "seed_ranges": {
    "screen": [100, 115],
    "confirm": [116, 179],
    "holdout": [180, 307],
    "arithmetic_disjoint": true,
    "historical_isolation": "UNVERIFIED",
    "diagnostic_isolation_required": true
  },
  "runtime_parity": {
    "net_winrate_tolerance_pp": 5,
    "net_winrate_alone_sufficient": false,
    "proposed_paired_outcome_agreement_min": 0.95,
    "identity_match_required": true,
    "parameter_domain_coverage_required": true,
    "offline_screen_certified": false
  },
  "a3": {
    "vx_0_06": "DIAGNOSTIC_ONLY",
    "recommended_initial_roster_size": 13,
    "node_scope": "MUST_FREEZE_BEFORE_SCREEN"
  },
  "b_parallel_design": {
    "B0": "APPROVED_OFFLINE_ONLY",
    "B1": "APPROVED_OFFLINE_ONLY",
    "B2": "APPROVED_OFFLINE_ONLY",
    "B3": "CONDITIONAL_EXISTING_FROZEN_ENCODER_ONLY",
    "new_training": false
  },
  "proposed_competitive_gate": {
    "easy_min": 0.70,
    "hard_min": 0.55,
    "paired_program_delta_min": 0.15,
    "paired_program_ci_lower_gt": 0,
    "primary_pool": "ALL_HOLDOUT_SEEDS"
  },
  "proposed_rl_attribution_gate": {
    "reference": "MATCHED_P1_NATIVE_WALK",
    "paired_rl_delta_gt": 0,
    "paired_rl_ci_lower_gt": 0,
    "independent_from_competitive_gate": true
  },
  "budget": null,
  "training_authorized": false,
  "cli_calibration_authorized": false,
  "bulk_external_reporting_authorized": false,
  "official_submit_authorized": false,
  "next_candidate": "RLR3-PLAN-v2.1",
  "next_review_scope": "FIVE_RESIDUAL_P1_ONLY_UNLESS_MATERIAL_CHANGE"
}
```

**最终拍板：保留 v2 架构，定点整改五项，不再扩大研究范围。**

从技术价值看，本轮最重要的发现不是又增加了多少种程序参数，而是终于把「训练终档运动塌缩」「warm 导出竞技失败」「状态机效率不足」拆成了三个可以独立验证的问题。下一轮最有价值的实验仍然是 D0、D1、D2-W、D2-F 在匹配输入下的零训练对照。在这组证据出来之前，没有充分理由启动任何新一轮强化学习训练。