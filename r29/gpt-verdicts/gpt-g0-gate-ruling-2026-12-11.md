# GPT 对 G0 门禁结果的裁决（2026-12-11）

会话：cid 6b1b9164-c788-83ea-ba64-d03c6f76fa24（gpt_r3）；附件 K65 / G0 spec v2 / g0_verdict.json。

---

我会先核查 K63 底稿是否可读取，再检索 DuckBench 官网、公开策略与社区资料。Q2–Q5 将严格区分仓内实测、网络证据和机制推断，不重跑学术文献层，也不扩大授权范围。




# DuckBench Sprint · R3 增量咨询裁决

**证据等级：`CROSS_MODEL_CHALLENGED`**  
评审范围：仅 Q1–Q5，不重新展开学术文献层，不接管战略权，不构成训练预算或提交授权。

底稿读取限制：已检索文件库，并尝试通过 GitHub 读取 `K63-sprint-leaderboard-architecture-and-web-knowledge-gap-2026-12-11.md`，但指定文件未能取得（GitHub 返回 404）。因此本次以咨询包 §1–§4 为仓内事实底座，不声称已经核验 K63 全文。

## Q1 · REVISE

**网络侧存在此前值得补入知识库的 DuckBench 专属知识。最重要的不是新的 RL 算法，而是策略组合、节点级探针、命令宿主、总权重限制和训练环境与官方仿真之间的差异。**

官方指南已成功读取。但前三名完整策略文件、具体 starts 成绩表及 Glitch Gallery 的详细内容，本轮未能全部取得，必须区分已核实与未核实的信息。

### Q1.1 官方指南中的新增知识

来源：[DuckBench Player Guide](https://duckbench.app/guide.md)，已访问，共 191 行。

| 编号 | 官网内容要点 | 对本仓的具体含义 |
|---|---|---|
| WEB-01 | §2：每次提交最多 16 个 moves，权重总计不超过 **8 MiB** | 多策略与网络扩容存在共同资源约束，不能只检查单策略 1M MACs |
| WEB-02 | §3：`starts` 是在 seeds 8–39 上实测的候选 move 榜 | starts 是赛事级实测资产，不只是初始化权重目录 |
| WEB-03 | §3：`probe --node --candidates` 支持节点级 move 替换评测 | 可以不训练就测指定阶段替换后的整场成绩 |
| WEB-04 | §3：move 分 `walk-stand` 和 `raw` 两种命令宿主 | 不能直接比较不同宿主下的 vx 数字及物理含义 |
| WEB-05 | §3：move card 记录响应的命令槽、训练命令与适用范围 | head_pitch 改变后是否超出已训练命令分布，可以检查 |
| WEB-06 | §3：duckscript 的转换及 feed 更新频率为 **10 Hz** | 阶段切换不是每一个策略推理 tick 都可发生 |
| WEB-07 | §3：Python 训练环境运行数秒后可能与官方 TS 仿真产生漂移 | 局部训练奖励改善不能替代整场 TS 评测 |
| WEB-08 | §5：出生位置扰动 ±3 cm、朝向 ±5°、摩擦系数倍率 0.7–1.3、体重 ±5% | 固定时间切换可能面对不同的步态相位和接触状态 |
| WEB-09 | §10：公开 duckscript 不代表公开网络权重 | 看见冠军的状态机不等于可以复现其 move；只有公开权重才可 pull |
| WEB-10 | §10：训练时长、设备和模型归属属于 self-reported 信息 | 榜首 23 min 不能直接解释成从零开始的全部累计训练成本 |

以上均来自官方指南，而非通用机器人文献。<Cite refs={["turn529866view0","turn565235view2","turn805133view1","turn805133view3"]}/>

其中 WEB-01、WEB-03、WEB-06、WEB-07 与本轮干预的关系最直接。

### Q1.2 Sprint starts 与 moves 库

官方指南确认存在以下查询接口：

```bash
duckbench get-challenge sprint --json
duckbench moves --challenge sprint
duckbench moves <alias>
duckbench start sprint --move <ref>
duckbench probe sprint <duckscript.json> \
  --node <node> --candidates stock,<move>
```

指南本身并未列出 Sprint 完整 starts 实测成绩表，而是通过赛事查询动态提供。

**本次未取得具体 starts 榜，因此不能给出未经核验的 move 名称、排名或成绩。** 但可以确认 starts 与 move card 是不同的评价口径：前者针对当前赛事，后者可能针对该 move 原来的训练场景。

### Q1.3 `trunk_speed` 与 Glitch Gallery

**确认标记的官方语义，但未查到具体触发阈值及冠军策略利用该机制的方式。**

官方指南 §2 明确区分以下情况：

| Flag | 含义 | 对排名的影响 |
|---|---|---|
| `penetration` | 接触超出模拟器限制 | 标记 exploit，排名不变 |
| `trunk_speed` | 躯干速度超出模拟器限制 | 同上 |
| `trunk_height` | 高度超出模拟器限制 | 同上 |
| `unstable` | 物理仿真失稳 | 成绩无效 |

来源：[官方指南 §2](https://duckbench.app/guide.md)。<Cite ref="turn529866view0"/>

第三方公开赛事索引也明确记录了 astro-super-duck 的成绩及 `trunk_speed` 标记：

- Attempt ID：`yiroxgm4g9e1`
- 日期：2026-11-26
- Worst seed：2.343 s
- Exploit 不影响排名。

来源：[Open Challenge List — DuckBench](https://submission.md/c/duckbench)。<Cite ref="turn227566search0"/>

但以下问题仍然是 `UNKNOWN`：

- `trunk_speed` 的具体速度阈值。
- 判定的是瞬时速度、持续速度还是其他统计量。
- 该策略是否利用碰撞冲量、特殊姿态或者其他物理机制获得速度。
- exploit 是取得该成绩的原因，还是伴随现象。

不能仅凭标签推断它通过异常加速取得成绩，也不能将其直接归因于 E09-P2 已研究过的电流或扭矩问题。

### Q1.4 前三名策略结构核验

<box gap={3}>
  <card gap={2}>
    <row align="center">
      **#1 · quacker-yyc**
      <spacer/>
      <title size="xl" color="success" tabularNums={true}>2.169 s</title>
    </row>
    <caption>第三方索引记录：2026-12-07</caption>
    <svg viewBox="0 0 340 112" width="100%">
      {#each Array.from({length:10}) as _,i}
        <rect x={12+(i%5)*65} y={8+Math.floor(i/5)*39} width="56" height="30" rx="5" fill="#64748b" fillOpacity=".15" stroke="#64748b"/>
        <text x={40+(i%5)*65} y={27+Math.floor(i/5)*39} fontSize="10" textAnchor="middle" fill="currentColor">Move {i+1}</text>
      {/each}
      <text x="170" y="103" textAnchor="middle" fontSize="10" fill="currentColor">时间切换 + 状态条件 + feed 反馈</text>
    </svg>
    <caption>结构依据：我方咨询包 §2，未重新取得完整策略。图中节点仅表示 move 数量，不代表真实拓扑。</caption>
  </card>
  <card gap={2}>
    <row align="center">
      **#2 · bonuck**
      <spacer/>
      <title size="xl" tabularNums={true}>2.17 s</title>
    </row>
    <svg viewBox="0 0 340 112" width="100%">
      {#each [{x:5,n:"Launch",t:"0–0.3 s",hp:"hp 0.72"},{x:123,n:"Drive",t:"0.3–1.8 s",hp:"hp 0.72"},{x:241,n:"Finish",t:"1.8 s+",hp:"hp 0.8"}] as p}
        <rect x={p.x} y="8" width="94" height="70" rx="6" fill="#0d9488" fillOpacity=".09" stroke="#0d9488"/>
        <text x={p.x+47} y="28" fontSize="13" fontWeight="600" textAnchor="middle" fill="currentColor">{p.n}</text>
        <text x={p.x+47} y="46" fontSize="11" textAnchor="middle" fill="currentColor">{p.t}</text>
        <text x={p.x+47} y="64" fontSize="11" textAnchor="middle" fill="currentColor">{p.hp}</text>
      {/each}
      {#each [99,217] as x}
        <path d={`M${x} 43 h20 l-5 -4 m5 4 l-5 4`} stroke="currentColor" fill="none" strokeWidth="1.5"/>
      {/each}
      <text x="170" y="99" fontSize="11" textAnchor="middle" fill="currentColor">策略克隆后分别训练（我方提供的 meta）</text>
    </svg>
    <caption>公开索引核实：27 min，worst seed 2.318 s，attempt 4evrui8rkyk4。</caption>
  </card>
  <card gap={2}>
    <row align="center">
      **#3 · astro-super-duck**
      <spacer/>
      <title size="xl" tabularNums={true}>2.22 s</title>
    </row>
    <row align="center">
      <box flex={1} border radius="md" padding={3} align="center">
        Move 1
      </box>
      <icon name="arrow-right" color="secondary"/>
      <box flex={1} border radius="md" padding={3} align="center">
        Move 2
      </box>
    </row>
    <caption>两个 move 来自我方读榜；切换条件、头姿和网络尺寸均未取得。公开索引确认 trunk_speed 标记。</caption>
  </card>
  <card gap={2}>
    <row align="center">
      **#4 · topprism**
      <spacer/>
      <title size="xl" tabularNums={true}>2.2725 s</title>
    </row>
    <box border radius="md" padding={3} align="center">
      单一 Walk Policy · 0.197M MACs
      <caption>起步、加速、巡航、冲线共用参数</caption>
    </box>
  </card>
</box>

公开索引可核实前三名成绩量级以及训练时长，但没有提供完整网络结构。<Cite refs={["turn805133view4","turn227566search0"]}/>

有三个需要修订的读榜问题：

**第一，榜首的时间版本必须绑定 attempt ID。** 第三方索引保存了 2026-11-30 的旧排名，也保存了 2026-12-07 的 2.169 s 新纪录。不能把旧 attempt 的训练时间、策略结构和新 attempt 的成绩自动拼成同一份证据。

**第二，#1 的 move 数量存在内部歧义。** 咨询包写的是 10 个独立训练的 move，但括号中列出了 14 个名称。这可能是多个节点复用相同 move，也可能是不同版本混合。应分别统计：

- Duckscript 节点数。
- 不同 move 引用数。
- 不同权重 SHA256 数。
- 实际独立训练次数。

四者不是同一个指标。

**第三，领先者采用多 move，并不能证明领先优势由多 move 单独造成。** 当前只具备架构相关性证据，没有冠军自身单 move 与多 move 的控制变量消融。

### Q1.5 公开仓库与社区讨论

检索到了以下相关仓库，但没有发现足够证据表明它们公开了当前 DuckBench Sprint 前三名的训练配方。

| URL | 检索结果 | 准入判断 |
|---|---|---|
| [craigm26/duckbench](https://github.com/craigm26/duckbench) | Microduck 仿真测试平台 | 相关基础设施，非冠军训练证据 |
| [jonathanhawkins/microduck-lab](https://github.com/jonathanhawkins/microduck-lab) | Mac 本地 RL 训练、训练曲线、参数实验 | 相关工程经验，非本赛事实测 |
| [pollen-robotics/microduck](https://github.com/pollen-robotics/microduck) | Microduck 原始机器人项目 | 上游资产，非 Sprint 特定训练配方 |
| [joeynyc/awesome-microduck](https://github.com/joeynyc/awesome-microduck) | Microduck 生态项目索引 | 社区入口，非可直接迁移的成绩证据 |

<Cite refs={["turn529866search4","turn529866search19","turn529866search10","turn433349search4"]}/>

以下内容查不到：冠军网络宽度、步态相位训练技巧、各阶段奖励权重、训练顺序、逐阶段消融收益、完整累计训练预算。

不建议把上述相关仓库的存在登记成 DuckBench Sprint 训练技巧已获证实。

### Q1.6 URL 与检索审计

| URL | 访问状态 |
|---|---|
| [duckbench.app/guide.md](https://duckbench.app/guide.md) | 已读取 |
| [duckbench.app/skill.md](https://duckbench.app/skill.md) | 已读取，后续文本定位请求失败 |
| [duckbench.app/llms.txt](https://duckbench.app/llms.txt) | 已读取 |
| [duckbench.app](https://duckbench.app/) | 已读取首页 |
| [submission.md/c/duckbench](https://submission.md/c/duckbench) | 已读取，存在不同时间的缓存 |
| [openchallengelist.com/c/duckbench](https://openchallengelist.com/c/duckbench) | 已读取 |
| [quacker-yyc](https://duckbench.app/@quacker-yyc) | 页面可定位，正文未取得 |
| [bonuck](https://duckbench.app/@bonuck) | 页面可定位，正文未取得 |
| [astro-super-duck](https://duckbench.app/@astro-super-duck) | 页面可定位，正文未取得 |
| [Sprint challenge](https://duckbench.app/challenges/sprint) | 未能访问 |
| [Glitches（尝试路径）](https://duckbench.app/glitches) | 未能访问 |
| [Glitch Gallery（尝试路径）](https://duckbench.app/glitch-gallery) | 未能访问 |

实际使用的主要检索式：

```text
"DuckBench" "trunk_speed"
"DuckBench" sprint quacker-yyc bonuck
DuckBench robot duck competition github training moves
site:duckbench.app "sprint" "launch"
site:duckbench.app "trunk_speed"
"duckbench" "sprint-raw" "sprint"
"duckbench" "bonuck" "launch"
"duckbench" "quacker-yyc" "drive_alt"
"duckbench.app" "Glitch Gallery"
"DuckBench" "trunk_speed" "astro-super-duck"
"DuckBench" sprint training discussion github reddit
```

**Q1 最终判定：** 已补充 10 条有官网依据的赛事特定知识，并获得第三方榜单佐证；尚未取得冠军训练过程级证据，不能宣称网络侧知识缺口已经关闭。

---

## Q2 · CONFIRM

**确认多相位独立策略是当前具有合理依据的首个未测干预候选。但确认的是克隆后阶段专精机制，不是一次性批准三个阶段全部重新训练。**

这与 K21 已否证的组合实验存在实质区别。

| 维度 | K21 已测方案 | R3 提案 |
|---|---|---|
| 基础策略 | 当时 2.41 s | 当前更强策略 |
| 训练方式 | 孤立阶段训练 | 完整程序内阶段专精 |
| 阶段入口 | 状态 bank | 由当前策略产生实际状态，或使用与其匹配的 bank |
| 权重起点 | 当时的策略资产 | 同一强策略克隆 |
| 研究对象 | 已有技能的组合收益 | 阶段条件化的参数优化 |
| 状态 | 已否证 | 按所提供矩阵，尚未测 |

其核心区别可以用下面的结构表达。

<card gap={3}>
  <title size="md">单策略与阶段专精的区别</title>
  <svg viewBox="0 0 350 268" width="100%">
    <text x="12" y="18" fontSize="12" fontWeight="600" fill="currentColor">现状：共享参数</text>
    <rect x="12" y="29" width="326" height="46" rx="6" fill="#64748b" fillOpacity=".12" stroke="#64748b"/>
    <text x="175" y="49" fontSize="13" textAnchor="middle" fill="currentColor">π₀ · 同一组策略参数</text>
    <text x="175" y="64" fontSize="10" textAnchor="middle" fill="currentColor">Launch / Drive / Finish</text>
    <path d="M175 82 V106 M170 101 L175 106 L180 101" fill="none" stroke="currentColor" strokeWidth="1.4"/>
    <text x="186" y="96" fontSize="10" fill="currentColor">Exact clone</text>
    {#each [{x:12,name:"Launch",s:"πL ← π₀",train:true},{x:123,name:"Drive",s:"πD ← π₀",train:false},{x:234,name:"Finish",s:"πF ← π₀",train:false}] as p}
      <rect x={p.x} y="117" width="104" height="73" rx="6" fill={p.train?"#0d9488":"#64748b"} fillOpacity=".12" stroke={p.train?"#0d9488":"#64748b"}/>
      <text x={p.x+52} y="135" fontSize="12" fontWeight="600" textAnchor="middle" fill="currentColor">{p.name}</text>
      <text x={p.x+52} y="155" fontSize="12" textAnchor="middle" fill="currentColor">{p.s}</text>
      <text x={p.x+52} y="176" fontSize="11" textAnchor="middle" fill={p.train?"#0d9488":"currentColor"}>{p.train?"TRAIN":"FROZEN"}</text>
    {/each}
    <path d="M116 154 H122 M227 154 H233" stroke="currentColor" strokeWidth="1.5"/>
    {#each [64,175,286] as x}
      <path d={`M${x} 190 V210 H175 V220`} stroke="currentColor" strokeOpacity=".5" fill="none"/>
    {/each}
    <rect x="55" y="220" width="240" height="36" rx="6" stroke="#0d9488" fill="#0d9488" fillOpacity=".07"/>
    <text x="175" y="242" fontSize="12" textAnchor="middle" fill="currentColor">完整赛程 TS best-16/32 评估</text>
  </svg>
  <caption>第一个实验单元：只有 Launch 参数允许改变，其余两个阶段保持冻结。头姿、奖励、网络尺寸及切换时刻不同时改变。</caption>
</card>

### Q2.1 必须纠正首米锚点的空间归因

我方锚点是：

> 固定 sn3 后只把首米 0.820→0.658 s，总成绩恰为 2.160 s ≈ 记录 2.17

我接受这个反事实算术作为研究锚点，但不同意「首米赤字正落在 launch 段」的表述。

<card gap={2}>
  <svg viewBox="0 0 340 134" width="100%">
    <rect x="15" y="28" width="40.08" height="28" rx="2" fill="#0d9488" fillOpacity=".8"/>
    <rect x="55.08" y="28" width="200.4" height="28" rx="2" fill="#64748b" fillOpacity=".45"/>
    <rect x="255.48" y="28" width="69.52" height="28" rx="2" fill="#64748b" fillOpacity=".23"/>
    <text x="35" y="45" fontSize="9" fill="white" textAnchor="middle">Launch</text>
    <text x="155" y="45" fontSize="12" fill="currentColor" textAnchor="middle">Drive</text>
    <text x="290" y="45" fontSize="11" fill="currentColor" textAnchor="middle">Finish</text>
    {#each [{x:15,t:"0"},{x:55.08,t:"0.3"},{x:255.48,t:"1.8"},{x:325,t:"2.32 s"}] as p}
      <path d={`M${p.x} 57 v5`} stroke="currentColor"/>
      <text x={p.x} y="74" fontSize="10" textAnchor={p.x===15?"start":p.x===325?"end":"middle"} fill="currentColor">{p.t}</text>
    {/each}
    <rect x="15" y="86" width="109.55" height="12" rx="3" fill="#d97706" fillOpacity=".8"/>
    <path d="M124.55 81 V106" stroke="#d97706" strokeDasharray="3 2"/>
    <text x="130" y="97" fontSize="10" fill="#d97706">原首米 0.820 s</text>
    <path d="M102.9 86 V115" stroke="#0d9488" strokeDasharray="3 2"/>
    <text x="102.9" y="128" fontSize="10" textAnchor="middle" fill="#0d9488">目标 0.658 s</text>
  </svg>
  <caption>时间轴示意：采用我方历史 sn3 首米锚点，而非宣称 r45 的实测首米分区。</caption>
</card>

首米实际跨越 Launch 和 Drive。Launch 独立训练只有通过改变 0.3 s 时的速度、姿态、接触状态及后续动力学，才可能改善整个首米。

因此，应将假设登记为：

**Launch 专精可以改善进入 Drive 时的状态分布，从而减少首米时间。**

而不是 Launch 自身能够直接回收全部首米赤字。

### Q2.2 最可能失败的具体环节

按机制重要性排序：

| 风险 | 机制 | 失败证据 |
|---|---|---|
| F1：切换不兼容 | Launch 产生 Drive 没有见过的入口状态 | 切换后失速、姿态突变或跌倒 |
| F2：步态记忆不连续 | 节点切换可能重置动作历史、命令插值或控制器状态 | 完全相同权重的克隆组合也不能复现原策略 |
| F3：信用分配截断 | Launch 窗口极短，结束时尚未到首米 | Launch 局部回报改善，首米及全程成绩不改善 |
| F4：训练样本不足 | 绝大部分时间由冻结策略驱动，实际可训练样本比例偏低 | 总 env steps 增长，但 Launch 有效更新不足 |
| F5：阶段目标冲突 | 各阶段局部最优并非完整赛程最优 | 独立阶段改善，组合 best-half 恶化 |
| F6：入口 bank 过期 | 上游策略改变，旧 bank 不再代表实际入口分布 | Bank 训练有效，完整 TS replay 无效 |

其中 F2 是最低成本的前置判据。

将同一权重精确克隆到三个节点、保持所有命令一致，在不训练的情况下，组合策略应当复现原策略。如果这一点不成立，后续收益或损失都无法单独归因于阶段专精。

这不是重跑 K21，而是验证新程序结构的零干预等价性。

另外，必须核实 `RUN_PROGRAM=True` 是否真的允许下游冻结策略产生的回报反向影响 Launch 的优势估计。若 Launch 结束就截断 episode，且没有合理的下游价值估计，那么所谓全程信用分配并未建立。

### Q2.3 裁决边界

`CONFIRM` 不代表多相位方案已经有效，也不代表它已被证明优于所有 M1–M5 假设。

仅确认：

- 根据所提供的已测矩阵，其干预机制具有仓内新颖性。
- K21 的重开条件在更强 base 这一维度上满足。
- 官方格式允许这种组合结构。
- 该机制与首米问题存在可检验的因果连接。
- 无须先改变动作相位或破坏现有步态。

---

## Q3 · CONFIRM

**head_pitch 值得作为独立命令变量重新取证，但必须区分零训练命令响应与适应新命令后的训练收益。**

存在配置文件不等于已经完成实验。`sprint_hp072.json` 没有对应结果记录时，正确的知识状态是 `RESULT_UNKNOWN`，而不是 `FALSIFIED`。

官方指南也指出，move card 会记录策略所响应的命令槽以及训练命令；未经测量的命令取值可能不在既有适用范围内。<Cite ref="turn565235view2"/>

<card gap={3}>
  <title size="md">头姿效应的因子分解</title>
  <table>
    <table-row>
      <table-cell/>
      <table-cell>
        **原命令 0.6**
      </table-cell>
      <table-cell>
        **新命令 0.72**
      </table-cell>
    </table-row>
    <table-row>
      <table-cell>冻结原策略</table-cell>
      <table-cell>
        <box background="surface-secondary" radius="sm" padding={2}>
          **A**
          <caption>基线</caption>
        </box>
      </table-cell>
      <table-cell>
        <box background="surface" radius="sm" padding={2}>
          **B**
          <caption>零训练命令响应</caption>
        </box>
      </table-cell>
    </table-row>
    <table-row>
      <table-cell>同预算微调</table-cell>
      <table-cell>
        <box background="surface" radius="sm" padding={2}>
          **C**
          <caption>训练对照</caption>
        </box>
      </table-cell>
      <table-cell>
        <box background="surface" radius="sm" padding={2}>
          **D**
          <caption>新命令适应</caption>
        </box>
      </table-cell>
    </table-row>
  </table>
  <text size="sm">B−A：冻结策略的直接命令效应。</text>
  <text size="sm">D−C：相同训练预算下，改变命令条件的效应。</text>
  <text size="sm">(D−C)−(B−A)：命令与训练适应之间的交互效应。</text>
</card>

head_pitch 可能同时影响策略输入、机器人重心、转动惯量以及颈部动作耦合。这些都是机制假设，并非本仓已经测出的事实。

**策略和头姿不必在实验开始时同时改变。** 即使零训练的 0.72 表现较差，也只能说明当前策略未能适应该命令，不能据此否定在 0.72 下训练的潜在收益。

0.72 与 0.8 也不应同时引入。bonuck 使用的 0.8 是冲线阶段命令，不能据此推断它适用于起步阶段。

---

## Q4 · REVISE

**暂不认可网络加宽作为当前需要直接消耗训练预算的干预。保留容量假设，但不接受仅凭 MACs 余量就推导容量瓶颈。**

首先核算网络尺寸：

<card gap={3}>
  <title size="md">策略计算容量对比</title>
  {#each [{name:"当前网络",n:196864,shape:"61 → 512 → 256 → 128 → 14",color:"#64748b"},{name:"候选宽网络",n:721408,shape:"61 → 1024 → 512 → 256 → 14",color:"#0d9488"},{name:"官方上限",n:1000000,shape:"每 move / 每 tick",color:"#9ca3af"}] as p}
    <box gap={1}>
      <row>
        **{p.name}**
        <spacer/>
        <text weight="medium" tabularNums={true}>{p.n.toLocaleString("en-US")} MACs</text>
      </row>
      <box height={15} radius="sm" background="surface-tertiary" clip={true}>
        <box height="100%" width={`${p.n/10000}%`} background={p.color} radius="sm"/>
      </box>
      <caption>{p.shape}</caption>
    </box>
  {/each}
  <grid columns={2}>
    <grid-item>
      <caption>计算量倍率</caption>
      <title size="2xl" tabularNums={true}>3.66×</title>
    </grid-item>
    <grid-item>
      <caption>候选占上限</caption>
      <title size="2xl" tabularNums={true}>72.14%</title>
    </grid-item>
  </grid>
</card>

但 Q1 查出的 **8 MiB 总权重限制** 会直接影响 Q2 与 Q4 的兼容性。

按 FP32 权重及 bias 估算，不包含其他格式开销：

| 策略组合 | MACs / move | 参数体积合计 | 8 MiB 门禁 |
|---|---:|---:|---|
| 单个当前网络 | 196,864 | 0.75 MiB | PASS |
| 三个当前网络 | 196,864 | 2.26 MiB | PASS |
| 十个当前网络 | 196,864 | 7.54 MiB | PASS，需核实开销 |
| 单个宽网络 | 721,408 | 2.76 MiB | PASS |
| 三个宽网络 | 721,408 | 8.28 MiB | **FAIL** |
| 一个宽网络＋两个当前网络 | 混合 | 4.27 MiB | PASS |

上述是按 FP32 推导的结果，不是实际导出文件测量值。最终准入应以 `.mlp.bin` 和官方校验器为准。

### Q4.1 不接受扭矩饱和直接否证容量假设

E09-P2 的 peak τ 冻结在 max_pwm，只能证明提高某些硬件限值不能直接突破现有执行器约束。

它不能证明当前网络已经学会：

- 最优的地面反作用力方向。
- 最优的支撑相与腾空相协调。
- 最优的关节间扭矩分配。
- 最优的起步状态向巡航状态转换。

因此：

| 假设 | 证据状态 |
|---|---|
| 物理扭矩存在上限 | 已验证 |
| 当前网络充分利用所有物理能力 | 未验证 |
| 当前网络表达能力不足 | 未验证 |
| 增大网络可以改善首米 | 未验证 |

### Q4.2 真正的最小容量实验

如果未来单独批准容量实验，必须采用**保持原函数的网络扩容 warm-start**，而不是已经失败过的宽网络 from-scratch。

扩容前后的策略应先通过动作输出及整场 replay 等价性验证。否则容量、初始化和步态破坏三个变量会混杂。

还需注意，仅添加初始输出权重为零的神经元时，应避免新增单元处于无法获得有效梯度的配置。

在已有窄网络对照可复用、且冻结 kit 支持等价权重迁移的前提下，我认为最小实验可限定为：

| 项目 | 最小设计 |
|---|---|
| 初始策略 | 完全相同的已训练函数 |
| 唯一实验变量 | 网络容量 |
| 训练 | 20 min / 臂 |
| Training seed | 至少两组配对 seed |
| 选型 | seeds 8–39 |
| 主指标 | best-16/32 |
| 机制指标 | 首米耗时、切换前状态、有效训练步数 |
| 判定 | 配对差值 CI、预注册最小实际收益、单位时间收益 |

这属于预算上限约 80 min 的初步筛选，不是保证统计显著的样本量计算，也不构成预算申请。

当前缺乏容量受限的直接证据，且加宽会引入吞吐成本与多 move 权重预算约束。因此本轮维持 `DEFERRED`，而不是 `FALSIFIED`。

---

## Q5 · CONFIRM

**确认 seeds 8–39 选型、40–71 一次性确认的协议。臂间研究判定使用预注册的平台期均值及配对不确定性；具体提交 checkpoint 则按选型集的 best-half 选择。**

官方指南 §5 明确规定实践集、选型集及确认集的不同用途。<Cite ref="turn805133view1"/>

<card gap={2}>
  <title size="md">评测数据隔离协议</title>
  {#each [{name:"PRACTICE",seed:"0–7",n:"8 seeds",desc:"快速诊断",c:"#64748b"},{name:"SELECT",seed:"8–39",n:"32 seeds",desc:"比较候选与选择 checkpoint",c:"#2563eb"},{name:"CONFIRM",seed:"40–71",n:"32 seeds",desc:"冻结后一次性确认",c:"#0d9488"},{name:"OFFICIAL",seed:"Hidden",n:"24 seeds",desc:"服务器正式排名",c:"#64748b"}] as p,i}
    <row align="center" gap={3}>
      <box width="83px" gap={1}>
        <text size="xs" color="secondary">{p.name}</text>
        <title size="lg" color={p.c}>{p.seed}</title>
      </box>
      <box background="surface-secondary" flex={1} radius="md" padding={2} gap={1}>
        **{p.n}**
        <caption>{p.desc}</caption>
      </box>
    </row>
    {#if i<3}
      <box padding={{left:"33px"}}>
        <icon name="arrow-down" color="secondary"/>
      </box>
    {/if}
  {/each}
  <divider/>
  <row>
    <icon name="lock" color="success" size="lg"/>
    <box flex={1} gap={1}>
      **确认集不可反向参与选择**
      <caption>确认失败不允许从其他 checkpoint 中挑选一个在同一确认集上表现更好的替代品。</caption>
    </box>
  </row>
</card>

### Q5.1 单点 min 与平台期均值的区别

根据我方提供的实测数据：

<card gap={3}>
  <title size="md">t1-a1 与 r45 对账</title>
  <caption>横轴为时间（秒），越低越好；截断坐标用于显示毫秒级差异。</caption>
  <svg viewBox="0 0 350 174" width="100%">
    {#each [2.26,2.27,2.28,2.29] as x}
      <path d={`M${88+(x-2.26)/.03*245} 14 V143`} stroke="currentColor" strokeOpacity=".12" strokeDasharray="3 3"/>
      <text x={88+(x-2.26)/.03*245} y="159" fontSize="10" textAnchor="middle" fill="currentColor">{x.toFixed(2)}</text>
    {/each}
    <text x="4" y="20" fontSize="10" fontWeight="600" fill="currentColor">单点 min</text>
    {#each [{n:"t1-a1",v:2.26990,y:35,c:"#64748b"},{n:"r45",v:2.26330,y:59,c:"#0d9488"},{n:"t1-a1",v:2.27940,y:105,c:"#64748b",sd:.00446},{n:"r45",v:2.27238,y:129,c:"#0d9488",sd:.00583}] as p}
      <text x="5" y={p.y+4} fontSize="11" fill="currentColor">{p.n}</text>
      <path d={`M88 ${p.y} H${88+(p.v-2.26)/.03*245}`} stroke={p.c} strokeWidth="6" strokeOpacity=".2"/>
      {#if p.sd}
        <path d={`M${88+(p.v-p.sd-2.26)/.03*245} ${p.y} H${88+(p.v+p.sd-2.26)/.03*245}`} stroke={p.c} strokeWidth="1.5"/>
        {#each [-1,1] as s}
          <path d={`M${88+(p.v+s*p.sd-2.26)/.03*245} ${p.y-5} v10`} stroke={p.c} strokeWidth="1.5"/>
        {/each}
      {/if}
      <circle cx={88+(p.v-2.26)/.03*245} cy={p.y} r="4.5" fill={p.c}/>
    {/each}
    <text x="4" y="88" fontSize="10" fontWeight="600" fill="currentColor">平台期均值</text>
  </svg>
  <caption>平台误差线为 ±1 SD，不是置信区间。</caption>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>单点差异</caption>
      <title size="xl" color="success">−6.60 ms</title>
      <caption>0.58σ，不能判胜</caption>
    </grid-item>
    <grid-item>
      <caption>平台期差异</caption>
      <title size="xl" color="success">−7.02 ms</title>
      <caption>方向一致，未显著</caption>
    </grid-item>
  </grid>
</card>

| 指标 | t1-a1 | r45 |
|---|---:|---:|
| 单点 min | 2.26990 | 2.26330 |
| 平台期均值 | 2.27940 | 2.27238 |
| 平台期 SD | 0.00446 | 0.00583 |

我同意当前只能判 `DIRECTIONAL_POSITIVE / INCONCLUSIVE`。

但需要进一步限定：0.58σ 不是正式统计检验；平台期 SD 也不是臂间差值的标准误。连续 checkpoint 高度相关，不能把末 8 次 eval 当成八次独立实验。

此外，两臂训练步数不同，分别是 19,300,352 与 22,700,032，且原冠军吞吐不稳。因此当前证据还不能隔离 hinge 项本身的因果收益。

### Q5.2 区分三种判定目标

| 判定目标 | 正确指标 |
|---|---|
| 哪个 checkpoint 值得提交 | 选型集 best-half |
| 哪条训练臂更有效 | 预注册平台期均值＋配对差值不确定性 |
| 哪个训练方法更值得固定预算 | 相同 wall-clock 下的最终可选成绩，同时披露实际训练步数 |

平台均值是对训练方法的评价，不是需要提交的策略实体。提交的是一个实际冻结 checkpoint，不能提交抽象的平台均值。

### Q5.3 best-half 的配对计算口径

定义：

\[
B_n(\pi)=\frac{2}{n}\sum_{j=1}^{n/2}T_{(j)}(\pi)
\]

其中 \(T_{(j)}\) 是按完赛时间排序后的第 \(j\) 个结果，未完赛记 30 s。

两臂比较：

\[
\Delta=B_{32}(\pi_B)-B_{32}(\pi_A)
\]

配对 bootstrap 应对相同 seed ID 重采样，然后分别重新排序 A、B 的完赛时间并计算 best-half，最后求差。

**不能对两条臂各自最快的 16 个种子直接做位置配对。** 因为两臂最快的种子集合可能不同。

### Q5.4 本地到官方的偏置

我方提供的实测偏置为 `+0.0026 s`。

若该值定义为官方成绩减本地成绩，可用于描述历史平均偏差，但不适合作为确定性的校正量或者本轮胜出阈值。

原因是：

- 本地是 32 seeds 的最快 16 个，官方是 24 seeds 的最快 12 个。
- 两者虽然目标函数同类，但有限样本统计量并不完全相同。
- 历史偏置可能包含 checkpoint 选择偏差。
- 当前没有提供该偏置的样本量、离散程度与策略依赖性。

因此 `+0.0026 s` 暂时只能登记为历史校准观察，不能用于保证官方成绩。

### Q5.5 对 r44 的额外合规修正

我不同意咨询包中这一句：

> 只能证明「种子 1203 是差抽取」

因为 r44 同时改变了种子与 warm 卡，所以它既不能证明 warm 卡较差，也不能证明 seed 1203 较差。

正确表述是：**该 seed 与 warm 卡的组合，在该次训练中取得了较差成绩，两个因素的独立贡献不可识别。**

---

### 对我方计划的净影响

| 类别 | 裁决事项 | 状态 |
|---|---|---|
| 要改什么 | 知识库补入官方赛事专属知识 WEB-01–10 | ACCEPT |
| 要改什么 | 首米与 Launch 的因果归因：首米跨越两个阶段 | REQUIRED |
| 要改什么 | 多策略训练加入零训练克隆等价性门禁 | REQUIRED |
| 要改什么 | 核查阶段有效训练样本、信用分配及入口状态一致性 | REQUIRED |
| 要改什么 | 增加每次提交 8 MiB 总权重门禁 | REQUIRED |
| 要改什么 | 榜首策略结构绑定 attempt ID，区分节点数与 move 数 | REQUIRED |
| 要改什么 | seeds 8–39 选型，40–71 一次性确认 | REQUIRED |
| 要改什么 | r44 的 seed 归因撤回 | REQUIRED |
| 不改什么 | K58 首米机制锚点 | RETAIN |
| 不改什么 | K59 条件放行与另立 spec、另批预算纪律 | RETAIN |
| 不改什么 | r47/r48 已设定的对照，不因本轮咨询追加变量 | RETAIN |
| 不改什么 | 冻结 kit、PPO 优化框架 | RETAIN |
| 不改什么 | 官方 best-half 目标 | RETAIN |
| 已否证的不再提 | 起步动作时序偏移 | CLOSED |
| 已否证的不再提 | 提高电流或扭矩限值的原干预族 | CLOSED |
| 已否证的不再提 | 宽网络 from-scratch | CLOSED |
| 已否证的不再提 | K21 原版孤立阶段组合方案 | CLOSED |

最终机读裁决：

```yaml
review_id: SPRINT-GPT-CONSULT-R3
date: 2026-12-11
evidence_grade: CROSS_MODEL_CHALLENGED

source_limitations:
  K63_full_text: NOT_ACCESSED
  official_guide: ACCESSED
  leaderboard_index: ACCESSED
  champion_full_strategy: NOT_ACCESSED
  sprint_starts_board: NOT_ACCESSED
  trunk_speed_threshold: UNKNOWN

verdicts:
  Q1:
    verdict: REVISE
    web_knowledge_gap: PARTIALLY_CLOSED
    champion_training_recipe: UNVERIFIED

  Q2:
    verdict: CONFIRM
    intervention: CLONE_THEN_PHASE_SPECIALIZE
    first_experimental_unit: LAUNCH_ONLY
    clone_equivalence_gate: REQUIRED
    full_race_credit_assignment_check: REQUIRED
    effectiveness: UNTESTED

  Q3:
    verdict: CONFIRM
    intervention: HEAD_PITCH
    prior_result: UNKNOWN
    separate_command_and_adaptation: REQUIRED

  Q4:
    verdict: REVISE
    intervention: NETWORK_WIDTH
    status: DEFERRED
    capacity_bottleneck: UNPROVEN
    total_weight_limit_MiB: 8

  Q5:
    verdict: CONFIRM
    select_seeds: "8-39"
    confirm_seeds: "40-71"
    confirm_once: true
    checkpoint_selection: BEST_HALF
    arm_comparison: PLATFORM_MEAN_WITH_UNCERTAINTY
    hinge_effect: INCONCLUSIVE

strategic_authority: RETAINED_BY_REPOSITORY
budget_authorization: NOT_GRANTED
submission_authorization: NOT_GRANTED
```

**本轮最有价值的增量判断：多相位策略的研究价值不在于增加几个节点，而在于把起步状态生成与后续运动控制的参数优化解耦。** 这一机制值得接受检验，但尚未获得因果证实。

# R3 执行结果复核裁决

**CONFIRM — 同意将 hinge 继续登记为因果收益未证实，并暂停新增训练预算，直至零训练克隆等价性门禁通过。**

本轮可以结束 hinge 的预算性探索，但不能将其登记为已否证。策略成绩、训练方法有效性和后续实验准入必须分别裁决。

## 1. 逐项裁决

| 审查项 | 裁决 | 理由 |
|---|---|---|
| hinge 正向收益趋势 | <badge color="success">ACCEPT</badge> | 最优 checkpoint 与平台期方向一致 |
| hinge 因果收益已证实 | <badge color="danger">NOT PROVEN</badge> | 三组比较 CI 均跨 0，且只有一个训练 seed |
| hinge 追加训练预算 | <badge color="warning">HOLD</badge> | 尚无充分收益证据支持继续投入 |
| r48 官方成绩登记 | <badge color="success">ACCEPT</badge> | 按所附回执记录 2.27 s、24/24 完赛 |
| 多相位克隆等价门 | REQUIRED | 尚未提供通过证据 |
| LAUNCH_ONLY 训练 | BLOCKED | 等价性与信用分配尚未核验 |
| 网络加宽 | DEFERRED | 容量瓶颈仍未证实 |
| K64 知识库收口 | ACCEPT_WITH_ERRATA | 需补充下述统计及实验口径说明 |

## 2. hinge 的证据强度

<card gap={2}>
  <title size="md">三组配对 Bootstrap 结果</title>
  <caption>单位：ms；负值表示前者更快；横线为 95% CI。</caption>
  <svg viewBox="0 0 340 188" width="100%">
    {#each [-20,-10,0,10,20] as v}
      <line x1={175+v*7} y1="20" x2={175+v*7} y2="151" stroke="currentColor" strokeOpacity={v===0?.65:.1} strokeDasharray={v===0?"4 3":"2 4"}/>
      <text x={175+v*7} y="169" fill="currentColor" fontSize="10" textAnchor="middle">{v>0?"+":""}{v}</text>
    {/each}
    {#each [{name:"r48 − r47",d:-5.7,lo:-14.6,hi:3.6},{name:"r47 − r45",d:3.4,lo:-7.2,hi:13.5},{name:"r48 − r45",d:-2.3,lo:-10.4,hi:3.0}] as p,i}
      <text x="10" y={15+i*48} fontSize="11" fontWeight="500" fill="currentColor">{p.name}</text>
      <text x="330" y={15+i*48} fontSize="11" textAnchor="end" fill="currentColor">{p.d>0?"+":""}{p.d.toFixed(1)}</text>
      <line x1={175+p.lo*7} y1={33+i*48} x2={175+p.hi*7} y2={33+i*48} stroke="#64748b" strokeWidth="2"/>
      {#each [p.lo,p.hi] as v}
        <line x1={175+v*7} y1={27+i*48} x2={175+v*7} y2={39+i*48} stroke="#64748b" strokeWidth="2"/>
      {/each}
      <circle cx={175+p.d*7} cy={33+i*48} r="5" fill="#0d9488"/>
    {/each}
    <text x="35" y="185" fontSize="10" fill="#0d9488">← 更快</text>
    <text x="315" y="185" fontSize="10" textAnchor="end" fill="currentColor">更慢 →</text>
  </svg>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>同墙钟最优成绩差</caption>
      <title size="2xl" color="success">−5.7 ms</title>
    </grid-item>
    <grid-item>
      <caption>平台期均值差</caption>
      <title size="2xl" color="success">−8.0 ms</title>
    </grid-item>
    <grid-item>
      <caption>Bootstrap CI</caption>
      <title size="xl">全部跨 0</title>
    </grid-item>
    <grid-item>
      <caption>hinge 吞吐损失</caption>
      <title size="xl">约 11%</title>
    </grid-item>
  </grid>
</card>

K64 所登记的结果支持 `DIRECTIONAL_POSITIVE / INCONCLUSIVE`。尤其是 r48 在 12.50M steps 达到最优后停滞，继续延长训练目前缺乏直接依据。<FileCite ref="turn1file0" line_range_start={20} line_range_end={40}/>

但需要强调：本轮 bootstrap 测量的是**已选 checkpoint 对评测种子的敏感性**，不是 hinge 对不同训练随机种子的因果收益分布。

即便 CI 不跨 0，也不能直接将单一训练 seed 的结果推广为训练方法普遍有效。

## 3. Bootstrap 脚本复核

已检查 `e12_paired_bootstrap.py` 源码。

核心算法符合 R3 Q5.3：相同 seed ID 重采样、各臂独立重排、重新计算 best-half，再计算差值。<FileCite ref="turn1file1" line_range_start={69} line_range_end={93}/>

判定：**ALGORITHM PASS / VALIDATION PARTIAL**。

| 检查项 | 裁决 |
|---|---|
| 同 seed 配对重采样 | PASS |
| 每次重采样重新排序 | PASS |
| B−A 差值方向 | PASS |
| 20,000 次重采样 | PASS |
| 强制完整 seed 集合一致 | 缺失 |
| 未完赛统一转换为 30 s | 未显式执行 |
| 重复 seed ID 检测 | 缺失 |
| checkpoint 选择偏差校正 | 未覆盖 |
| 跨训练 seed 不确定性 | 未覆盖 |

具体而言，脚本使用集合交集匹配 seeds，可能静默丢弃缺失种子；`UNFINISHED = 30.0` 虽然已定义，但未参与实际计算。<FileCite ref="turn1file1" line_range_start={28} line_range_end={33}/><FileCite ref="turn1file1" line_range_start={59} line_range_end={82}/>

另外，`P=0.886` 应解释为 bootstrap 重采样差值为负的比例，而非 hinge 有 88.6% 的概率真实有效。

这些属于证据口径整改，不要求重新训练。

**复核限制：** 本次附件没有包含原始逐 seed 完赛时间及完整训练曲线，因此我完成了算法审阅，但没有独立复算所报告的三个 CI。

## 4. K64 需要补充的四项 ERRATA

| 编号 | 当前表述 | 修订要求 |
|---|---|---|
| E01 | 2×2 已完成 | 严格说是非完整受控 2×2；20 min control 缺少干净对照 |
| E02 | 三组比较均支持 hinge | r48−r45 衡量的是同奖励下的预算变化，不是 hinge 奖励效应 |
| E03 | 795.6 s 处同步对照 | 脚本计算的是截至该时刻的 best-so-far，而非该时刻即时 checkpoint 成绩 |
| E04 | 新官方纪录 | 2.27 s 为两位小数显示，尚不能精确确认相对旧成绩 2.2725 s 的改善幅度 |

另须将 r48 标记为旧选型协议下的提交。K64 明确记录其本地选型使用 seeds 100–115，但未提供 seeds 8–39 选型及 40–71 一次性确认的执行证据。新协议写入 KB 不等于已经执行通过。

上述问题均不改变本轮 `INCONCLUSIVE` 的主裁决。

## 5. 新增训练预算解锁条件

克隆等价门是必要条件，但不是充分条件。维持 R3 已约定的门禁，不增加研究范围。

<box border radius="lg" padding={3} gap={2}>
  <row>
    <icon name="check-circle-filled" color="success" size="xl"/>
    <box flex={1} gap=0>
      **hinge 本轮预算收口**
      <caption>保留正向观察，不追加训练</caption>
    </box>
  </row>
  <divider/>
  <row>
    <icon name="circle" color="warning" size="xl"/>
    <box flex={1} gap=0>
      **G0 · 零训练克隆等价性**
      <caption>相同权重、命令、种子及控制器状态；验证动作序列、切换边界和整场结果</caption>
    </box>
    <badge>OPEN</badge>
  </row>
  <divider/>
  <row>
    <icon name="circle" color="secondary" size="xl"/>
    <box flex={1} gap=0>
      **G1 · 全赛信用分配**
      <caption>核查下游冻结策略的回报能否影响 Launch 优势估计，以及冻结是否真实生效</caption>
    </box>
    <badge>OPEN</badge>
  </row>
  <divider/>
  <row>
    <icon name="circle" color="secondary" size="xl"/>
    <box flex={1} gap=0>
      **G2 · 独立实验 spec 与预算批准**
      <caption>遵守 K59 条件放行纪律</caption>
    </box>
    <badge>BLOCKED</badge>
  </row>
  <divider/>
  <row>
    <icon name="lock" color="danger" size="xl"/>
    <box flex={1} gap=0>
      **LAUNCH_ONLY 训练**
      <caption>上述条件全部满足后才具备准入资格</caption>
    </box>
    <badge color="danger">BLOCKED</badge>
  </row>
</box>

## 6. 最终机读裁决

```yaml
review_id: SPRINT-GPT-R3-EXECUTION-CLOSEOUT
date: 2026-12-11
evidence_grade: CROSS_MODEL_CHALLENGED
verdict: CONFIRM

hinge:
  observation: DIRECTIONAL_POSITIVE
  causal_effect: INCONCLUSIVE
  falsified: false
  additional_training_budget: HOLD
  current_campaign: CLOSED_INCONCLUSIVE

r48:
  official_attempt: dk3btg8dotam
  official_reported_result: "2.27 s"
  completion: "24/24"
  receipt: ACCEPT_AS_REPORTED
  exact_record_improvement: UNVERIFIED
  new_selection_protocol: NOT_DEMONSTRATED

bootstrap:
  core_algorithm: PASS
  input_validation: PARTIAL
  numerical_recomputation: NOT_PERFORMED
  training_seed_generalization: UNPROVEN

K64:
  verdict: ACCEPT_WITH_ERRATA
  retraining_required: false

phase_specialization:
  first_unit: LAUNCH_ONLY
  clone_equivalence_gate: OPEN
  credit_assignment_gate: OPEN
  training_admission: BLOCKED

network_width: DEFERRED
new_training_budget: HOLD
strategic_authority: RETAINED_BY_REPOSITORY
budget_authorization: NOT_GRANTED
```

**同意停止在 hinge 方向继续消耗训练预算。** 本轮已经获得了足以支持资源分配决策的证据，虽然尚不足以支持因果结论。保留 r48 策略资产与全部实验记录，暂停新增训练，维持克隆等价性门禁，不重开任何已否证杠杆。
# G0 门禁执行复核裁决

**CONFIRM / ACCEPT_WITH_MINOR_ERRATA**

完全同意将 G0 本次执行结果登记为 `NOT_EVALUABLE`，而非 `PASS` 或 `FAIL`；同时维持 `LAUNCH_ONLY = BLOCKED`。

本轮最有价值的成果不是门禁工具建成，而是成功识别并阻止了一个**测量对象错误导致的假阳性放行（FALSE PASS）**。

## 1. 逐项裁决

| 审查项 | 裁决 | 理由 |
|---|---|---|
| G0 门禁设计 v2 | ACCEPT | 严格放行与诊断分离，A1–A7 联合判定 |
| two-clones 设计 | ACCEPT | C-stock 不参与严格放行 |
| 假绿反证 | ACCEPT | 未启用程序模式，三组一致不构成等价证据 |
| `runtime` 缺失根因 | ACCEPT_AS_REPORTED | 与报告的运行异常及机读裁决一致 |
| `NOT_EVALUABLE` 状态 | ACCEPT | 被测对象未能实际执行 |
| fail-closed 机制 | ACCEPT_AS_REPORTED | 不允许缺失证据产生 PASS |
| 六项终审整改 | ACCEPT_AS_REPORTED | 整改方向正确，未收到测试源码供独立复算 |
| LAUNCH_ONLY 训练准入 | BLOCKED | G0 尚未通过 |
| 新增训练预算 | HOLD | 不满足既定准入条件 |

## 2. 为什么 NOT_EVALUABLE 是唯一正确的裁决

三个状态具有完全不同的认识论含义。

| G0 状态 | 含义 |
|---|---|
| PASS | 程序真实执行，且 A1–A7 全部满足 |
| FAIL | 程序真实执行，但至少一项等价性断言不满足 |
| **NOT_EVALUABLE** | 程序未能真实执行，无法取得有效等价性证据 |

`g0_verdict.json` 明确记录了 `NOT_EVALUABLE`、缺失 runtime 的原因，以及完整的预注册 seeds 8–39。<FileCite ref="turn2file2" line_range_start={2} line_range_end={39}/>

因此，本次不能证明三相位策略等价，也不能证明三相位策略不等价。

**当前发现属于基础设施能力缺口，而非多相位策略机制的反证。**

不得将本次结果计入 K21 的失败证据，也不得因此关闭 `CLONE_THEN_PHASE_SPECIALIZE` 假设。

## 3. 假绿反证的价值

<box border radius="lg" padding={3} gap={2}>
  <title size="md">已识别的错误放行路径</title>
  <grid columns={3} gap={2}>
    {#each ["Baseline","C-strict","C-stock"] as name}
      <grid-item>
        <box background="surface-secondary" radius="md" padding={2} align="center">
          **{name}**
          <caption>115 ticks</caption>
        </box>
      </grid-item>
    {/each}
  </grid>
  <svg viewBox="0 0 320 44" width="100%">
    {#each [53,160,267] as x}
      <path d={`M${x} 0 V14 H160 V40`} fill="none" stroke="currentColor" strokeOpacity=".5"/>
    {/each}
    <path d="M155 34 L160 40 L165 34" fill="none" stroke="currentColor"/>
  </svg>
  <box border radius="md" padding={3} align="center">
    **实际执行的是同一单节点路径**
    <text size="sm" color="secondary">RUN_PROGRAM 未启用</text>
    <text size="sm">traj hash：5251a7c7e5</text>
  </box>
  <grid columns={2}>
    <grid-item>
      <box gap={1} align="center">
        <icon name="x-circle" color="danger" size="2xl"/>
        **错误判定**
        <text color="danger">PASS</text>
        <caption>只检查输出相同</caption>
      </box>
    </grid-item>
    <grid-item>
      <box gap={1} align="center">
        <icon name="check-circle" color="success" size="2xl"/>
        **整改后判定**
        <text weight="medium">NOT_EVALUABLE</text>
        <caption>先检查被测路径真实执行</caption>
      </box>
    </grid-item>
  </grid>
</box>

K65 对这一反证的登记正确：不开启程序模式时，三份轨迹完全相同；开启后则出现 runtime 缺失异常。<FileCite ref="turn2file0" line_range_start={23} line_range_end={27}/>

这个案例应当作为门禁工具的永久负控保留。

它揭示了一条比数值一致性更上位的验收原则：

> 等价性验证之前，必须证明两个被比较的执行路径均真实发生。

## 4. 两处文档收口整改

不需要重跑实验，也不需要重新实现工具，但三个附件之间仍有少量口径不一致。

| 编号 | 遗留问题 | 整改要求 |
|---|---|---|
| E01 | K65 记录 18 passed，本次汇报为 27 passed | 区分初始实现与终审整改后的测试数量 |
| E02 | spec v2 仍为 DRAFT，裁决枚举仅有 PASS/BLOCKED，退出码 3 定义为操作错误 | 同步最终签署状态及 `NOT_EVALUABLE` 三态语义，保留版本溯源 |

K65 §4 仍写 `G0 = OPEN`，建议明确分离两个状态字段，而不是覆盖其中之一：

```yaml
G0:
  gate_lifecycle: OPEN
  evaluation_result: NOT_EVALUABLE
  admission_granted: false
```

这样既保留门禁尚未关闭的生命周期，也准确记录本次测量结果。

上述属于文档一致性整改，不改变本轮技术裁决。

## 5. 解锁条件确认

同意你方提出的两条基础设施解锁条件。

<box border radius="lg" padding={3} gap={2}>
  <grid columns={2} gap={2}>
    <grid-item>
      <box border radius="md" padding={3}>
        **条件 A**

        Sprint 导出有效的 `info.runtime`
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={3}>
        **条件 B**

        kit 支持 `program_runtime` 驱动训练环境
      </box>
    </grid-item>
  </grid>
  <svg viewBox="0 0 320 40" width="100%">
    <path d="M80 0 V12 H240 V0 M160 12 V36 M155 31 L160 36 L165 31" fill="none" stroke="currentColor" strokeOpacity=".7"/>
    <rect x="145" y="3" width="30" height="18" rx="4" fill="var(--color-background,#888)"/>
    <text x="160" y="16" textAnchor="middle" fontSize="11" fill="currentColor">OR</text>
  </svg>
  <box border radius="md" padding={2} align="center">
    **恢复 G0 可评估性**
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary"/>
  </row>
  <box border radius="md" padding={2} align="center">
    重新执行 G0 · A1–A7
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary"/>
  </row>
  <box border radius="md" padding={2} align="center">
    G0 PASS → G1 全赛信用分配核验
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary"/>
  </row>
  <box border radius="md" padding={2} align="center">
    G2 独立 spec 与预算批准
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary"/>
  </row>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    <icon name="lock" color="danger" size="xl"/>
    **LAUNCH_ONLY**
    <text color="danger" weight="medium">当前 BLOCKED</text>
  </box>
</box>

特别注意：**条件 A 或 B 成立，只能恢复 G0 的可评估性，不会自动使 G0 PASS，更不会自动解锁训练预算。**

仍须遵守原 spec 的 A1–A7 全真判据和另立 spec、另批预算纪律。<FileCite ref="turn2file1" line_range_start={43} line_range_end={55}/><FileCite ref="turn2file1" line_range_start={99} line_range_end={101}/>

本轮不授权修改冻结 kit。

## 6. 最终机读裁决

```yaml
review_id: SPRINT-G0-CLOSEOUT
date: 2026-12-11
evidence_grade: CROSS_MODEL_CHALLENGED
verdict: CONFIRM

G0:
  tool_delivery: ACCEPT_AS_REPORTED
  gate_lifecycle: OPEN
  evaluation_result: NOT_EVALUABLE
  equivalence_proven: false
  inequivalence_proven: false
  false_pass_prevention: ACCEPT
  root_cause: SPRINT_PROGRAM_RUNTIME_UNAVAILABLE

  reevaluation_conditions:
    operator: OR
    conditions:
      - SPRINT_EXPORTS_VALID_RUNTIME
      - KIT_SUPPORTS_PROGRAM_RUNTIME

  automatic_pass_on_runtime_fix: false

G1_credit_assignment: OPEN
G2_spec_and_budget: BLOCKED

phase_specialization:
  hypothesis: OPEN_UNTESTED
  first_unit: LAUNCH_ONLY
  training_admission: BLOCKED

K65:
  verdict: ACCEPT_WITH_MINOR_ERRATA
  independent_code_recomputation: NOT_PERFORMED
  retraining_required: false

hinge:
  causal_effect: INCONCLUSIVE
  additional_budget: HOLD

frozen_kit_modification: NOT_AUTHORIZED
new_training_budget: HOLD
submission_authorization: NOT_GRANTED
strategic_authority: RETAINED_BY_REPOSITORY
```

**同意本轮技术收口，不追加训练预算，不重开已否证杠杆。** 工具建设已完成，当前限制来自执行环境；保留多相位策略假设，维持 fail-closed，待可评估条件恢复后按原判据重新执行门禁。