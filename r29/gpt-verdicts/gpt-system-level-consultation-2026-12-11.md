# GPT 体系层咨询：具身智能优化体系（2026-12-11）

会话 cid 6b1b9164-c788-83ea-ba64-d03c6f76fa24；附件 gpt-system-brief.md / E12 管线契约。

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
# K66 · Sprint 数据记录完整性审计

**总裁决：`INSUFFICIENT_FOR_STRATEGIC_DECISION`（不足以支撑战略决策）。**

当前记录足以支持部分干预的停止、工程门禁和预算控制，但尚不足以判断如何从 2.27 s 突破到 2.17 s。核心缺陷不是数据量不足，而是**比赛成绩、物理过程、训练过程三层数据没有在同一 seed、同一策略、同一评测口径下建立关联**。

## Q1 · 未系统记录的数据，哪些是决策必需的？

五类数据均值得保存，但决策优先级不同。

| 优先级 | 数据 | 必要性 | 能回答的核心问题 |
|---|---|---|---|
| P0-1 | 32 seeds 逐 seed 完赛时间 | **必须** | 成绩分布、最快半数构成、真实改善幅度、选择偏差 |
| P0-2 | `m0_replay` 逐 tick 遥测 | **必须** | 时间究竟损失在哪里，哪些物理状态决定快慢 |
| P0-3 | 训练 run 卡片及 checkpoint 评测序列 | **必须** | 干预是否有效、是否已经饱和、单位预算收益 |
| P1-1 | 区段 `atlim` / `mech` / `copper` | 机制诊断必需 | 执行器利用程度、能量分配、运动效率是否构成瓶颈 |
| P1-2 | 榜首公开 duckscript | 架构研究必需 | 冠军采用了什么控制结构，但不能直接解释其收益来源 |

### P0-1：逐 seed 成绩是所有研究的基础

仅记录 best-half 会丢失比赛目标函数背后的分布结构。

必须同时登记：

- seed ID、finish_t、DNF、finish 状态。
- best-half、全体 mean、median、P90、worst、完赛率。
- 每次实验进入最快半数的 seed 集合。
- 相同 seed 在不同策略之间的成绩变化。
- 评测引擎、策略 SHA256、程序 SHA256、seed 集及其用途。

特别是当前官方计分允许牺牲部分尾部表现，因此不能只研究平均意义上的稳定性。

### P0-2：逐 tick 遥测是当前价值最高的机制证据

<box border radius="lg" padding={3} gap={2}>
  <title size="md">必须建立的数据关联</title>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **比赛层：逐 seed 完赛成绩**

    <caption>finish_t / best-half membership / DNF</caption>
  </box>
  <row justify="center">
    <icon name="arrow-up-down" color="secondary"/>
    <caption>policy SHA · program SHA · seed ID</caption>
  </row>
  <box border radius="md" padding={3} gap={2}>
    **物理层：逐 tick 运动过程**
    <grid columns={2} gap={2}>
      {#each [{n:"运动进度",d:"metric / dmetric / vx"},{n:"姿态稳定性",d:"up32 / fell / y / bob"},{n:"执行器状态",d:"atlim / torque"},{n:"能量分配",d:"mech / copper"}] as p}
        <grid-item>
          <box background="surface-secondary" radius="md" padding={2}>
            **{p.n}**
            <caption>{p.d}</caption>
          </box>
        </grid-item>
      {/each}
    </grid>
  </box>
  <row justify="center">
    <icon name="arrow-up-down" color="secondary"/>
    <caption>checkpoint SHA · run ID</caption>
  </row>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **训练层：策略形成过程**

    <caption>reward / steps / train_s / sps / TS eval</caption>
  </box>
</box>

现在的问题是三个层级分别有数据，但没有形成可直接复算的联合证据表。

### P1：区段物理量与冠军架构

现有 `atlim` 区段数据值得重点保留。

<card gap={2}>
  <title size="md">执行器限制指标的区段分布</title>
  {#each [{n:"Start",v:.624},{n:"Accel",v:.534},{n:"Cruise",v:.471},{n:"Finish",v:.472}] as p}
    <row align="center">
      <box width="57px"><text size="sm">{p.n}</text></box>
      <box flex={1} height={22} background="surface-tertiary" radius="sm">
        <box height="100%" width={`${p.v*100}%`} background="#64748b" radius="sm"/>
      </box>
      <text tabularNums={true}>{p.v.toFixed(3)}</text>
    </row>
  {/each}
  <caption>来源：审计提纲。指标定义、归一化分母及逐关节分布尚未提供，不直接解释为扭矩利用率百分比。</caption>
</card>

<card gap={2}>
  <title size="md">mech / copper 区段分布</title>
  {#each [{n:"Start",v:.402},{n:"Accel",v:.459},{n:"Cruise",v:.487},{n:"Finish",v:.509}] as p}
    <row align="center">
      <box width="57px"><text size="sm">{p.n}</text></box>
      <box flex={1} height={22} background="surface-tertiary" radius="sm">
        <box height="100%" width={`${p.v*100}%`} background="#64748b" radius="sm"/>
      </box>
      <text tabularNums={true}>{p.v.toFixed(3)}</text>
    </row>
  {/each}
  <caption>不能未经指标定义核验就将 mech/copper 解释为机械效率。</caption>
</card>

这两组数据提示起步阶段与巡航阶段可能存在不同的执行器使用模式，但还不能证明具体的物理瓶颈。<FileCite ref="turn3file0" line_range_start={19} line_range_end={24}/>

冠军脚本则必须绑定 attempt ID、原始 JSON、move 引用、切换条件及命令宿主。它是架构可行性证据，不是架构因果收益证据。

---

## Q2 · 已记录五项是否存在口径错误或过度解读？

**裁决：五项实测均有保留价值，但五项的解释均需要不同程度的修订。**

### 2.1 速度持续性算术 — REVISE（重大）

首先发现审计提纲与 K66 正文有一处直接的数字口径冲突：

| Finish 区段 | 数值 |
|---|---:|
| K66 中 vx 均值 | 2.531 m/s |
| K66 中 vx 最大值 | 2.632 m/s |
| 审计提纲中登记的区段 vx | 2.63 m/s |

**审计提纲把最大值混入了区段均值序列。** <FileCite ref="turn3file0" line_range_start={9} line_range_end={10}/><FileCite ref="turn3file1" line_range_start={8} line_range_end={19}/>

其次，必须区分躯干速度与赛事有效进度速度。

<card gap={3}>
  <title size="md">区段 vx 与实际距离进度速度对账</title>
  <row align="center" wrap="wrap">
    <row gap={1}><box size="10px" background="#64748b" radius="sm"/><caption>K66 vx 均值</caption></row>
    <row gap={1}><box size="10px" background="#0d9488" radius="sm"/><caption>区段距离 / 区段时间</caption></row>
  </row>
  {#each [{n:"Start",a:1.275,b:1/.82},{n:"Accel",a:2.368,b:1/.44},{n:"Cruise",a:2.488,b:1.5/.64},{n:"Finish",a:2.531,b:1/.4}] as p}
    <box gap={1}>
      **{p.n}**
      {#each [{v:p.a,c:"#64748b"},{v:p.b,c:"#0d9488"}] as q}
        <row align="center">
          <box flex={1} height={15}>
            <box height="100%" width={`${q.v/3*100}%`} background={q.c} radius="sm"/>
          </box>
          <text size="sm" tabularNums={true} width="63px">{q.v.toFixed(3)} m/s</text>
        </row>
      {/each}
    </box>
  {/each}
  <caption>第二组为根据 K66 已公布距离和耗时推导的速度，不是重新测量结果。</caption>
</card>

两种速度不完全一致，可能涉及统计聚合方式、计分距离定义、躯干位置与 `torso_reach` 的差异，必须先对账。

以下三个结论也需修订：

| 原结论 | 审计意见 |
|---|---|
| 4.5 / 2.63 = 1.711 s | 算术正确 |
| 只要维持已有峰值速度就能夺冠 | 未证实，忽略了从静止加速及持续输出的可行性 |
| start+accel 达到 cruise 水平可省约 0.35 s | 缺少计算口径，按公布数字直接计算约为 0.456 s |

另外，区段用时合计为 **2.300 s**，并不是本地 best-half **2.2610**。这不一定是错误，但证明区段统计与排行榜指标不是可以直接相加减的同一统计对象。

K66 标题中的「不是速度能力，是速度持续性」也过早定论。当前数据体现的更准确事实是：**起步与加速阶段速度不足；峰值速度能力已观测到，但可持续性和加速能力尚未分离。**

K66 §4 所说的「cruise 掉速」同样缺乏现有分区均值支持，因为四段 vx 均值是单调上升的。

### 2.2 六组零训练否证 — ACCEPT_WITH_SCOPE_LIMITATION

接受所测试的极端头姿干预及指定 `feed.wz` 反馈配置造成性能下降。

但不能推广为整个干预族不可行。

| 已证实 | 尚未证实 |
|---|---|
| 当前冻结策略对所测头姿变化高度敏感 | 所有 head_pitch 调整均不可行 |
| 指定外挂纠偏降低成绩 | 所有航向反馈均有害 |
| 部分动作覆盖造成步态崩溃 | 改变头姿并重新适应训练仍然无效 |

尤其是 R3 已讨论的 `head_pitch=0.72/0.8`，并未出现在 K66 的实际结果表里，不能因此关闭该假设。

K66 的「策略已内建航向控制」也只能作为解释假设，目前没有航向闭环机制取证。<FileCite ref="turn3file1" line_range_start={21} line_range_end={31}/>

### 2.3 Speed 奖励增加无效 — REVISE（重大）

本轮同时改变：

- `w_fast 40→60`
- `fast_q 2.35→2.40`
- 在 r48 best checkpoint 上额外续训 20 min。

因此不能将结果单独归因于奖励权重。

更重要的是，**不同奖励函数产生的累计 reward 不具有天然的横向可比性。**

28.0→31.3（+12%）可能部分来自计分公式本身的变化，而非运动行为改善。

<grid columns={2}>
  <grid-item>
    <card gap={1}>
      <caption>训练侧 reward</caption>
      <title size="2xl">+12%</title>
      <caption>奖励函数已改变</caption>
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>TS 成绩变化</caption>
      <title size="2xl">+0.2 ms</title>
      <caption>噪声量级</caption>
    </card>
  </grid-item>
</grid>

本轮只支持：

> 从指定 checkpoint 出发，在该联合奖励配置和 20 min 预算下，未观察到有意义的 TS 成绩改善。

不支持「该奖励表达不了维持速度」这一机制结论。

K59 的弱相关结果 `r≈0.19` 与 `0/8 inversions` 可以提供背景，但不能补足这里缺少的因果对照。<FileCite ref="turn3file1" line_range_start={33} line_range_end={41}/>

### 2.4 多相位切段惩罚 — ACCEPT_WITH_CONDITIONS

<card gap={3}>
  <title size="md">零训练切段实测</title>
  <grid columns={2}>
    <grid-item>
      <caption>单节点</caption>
      <title size="2xl" tabularNums={true}>2.2700 s</title>
      <box height={13} background="surface-tertiary" radius="sm">
        <box height="100%" width="100%" background="#0d9488" radius="sm"/>
      </box>
      <caption>32/32 完赛</caption>
    </grid-item>
    <grid-item>
      <caption>三相位</caption>
      <title size="2xl" tabularNums={true}>2.3355 s</title>
      <box height={13} background="surface-tertiary" radius="sm">
        <box height="100%" width="62.5%" background="#d97706" radius="sm"/>
      </box>
      <caption>20/32 完赛</caption>
    </grid-item>
  </grid>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>best-half 损失</caption>
      <title size="xl" color="danger">+65.5 ms</title>
    </grid-item>
    <grid-item>
      <caption>完赛率下降</caption>
      <title size="xl" color="danger">37.5 个百分点</title>
    </grid-item>
  </grid>
</card>

这是五项中最值得重视的负面结果之一。

如果已经验证三相位程序实际执行、三个节点确实绑定相同权重且命令一致，那么它支持该配置存在结构性切换代价。

但仍有两个问题：

第一，必须注明本次执行使用的是 TS 还是 Python 训练环境。K65 中 G0 是由于 Python 训练环境不可执行程序而判为 `NOT_EVALUABLE`。本次 TS 结果即使有效，也不能自动替代 G0 全部断言。

第二，`t_state` 重置与控制器重建仍然是待证假设。K66 没有将两者直接写成实测机制，这一点正确；但「必须同时训练切换后的恢复行为」仍然不是唯一可能解释或唯一解决方式。<FileCite ref="turn3file1" line_range_start={66} line_range_end={79}/>

### 2.5 段训练两条操作规则 — REVISE（重大）

| 结论 | 裁决 |
|---|---|
| 1.5 s 窗口无法触发 finish/fast | ACCEPT，按所报运行条件 |
| ret 与 metric 基本不变 | ACCEPT_AS_REPORTED |
| 梯度为零 | **NOT_PROVEN** |
| 整场窗口 ret 上升 | ACCEPT_AS_REPORTED |
| Launch 获得了有效的全赛信用分配 | **NOT_PROVEN** |
| ONNX 无法直接进入该 TS 评测入口 | ACCEPT_AS_REPORTED |
| 段训练失去 in-loop TS 质量反馈 | ACCEPT |

回报曲线平坦不等于策略梯度为零。要证明后者，至少需要实际 advantage、梯度范数、参数变化及有效训练 mask 数据。

整场 episode 的 `ret 26.7→27.1` 也不能证明回报改善确实由 Launch 参数变化造成。

尤其重要的是：**K65 刚登记 Sprint 程序训练环境不可用，而 K66 又报告 Launch 段训练成功运行。**

两份记录之间缺少执行路径解释。必须核实：

- 使用的 kit 版本是否改变。
- `RUN_PROGRAM` 是否真正生效。
- Launch 是否确实为唯一可训练节点。
- 其余节点是否确实冻结。
- 是否仍存在 K65 已发现的假绿路径。

在这些事实对账之前，不接受 K66 §7 所谓「任何分段训练的流程规则」已经建立。<FileCite ref="turn3file1" line_range_start={81} line_range_end={120}/>

### 本地与官方成绩口径总审计

| 数值 | 来源口径 | 状态 |
|---|---|---|
| 2.2610 s | K64：seeds 100–115，best-8/16 | 历史选型成绩 |
| 2.2700 s | K66：32 seeds，best-half | 新评测基线 |
| 2.2523 s | K66：最快种子 | 单 seed 极值 |
| 2.300 s | K66：区段平均耗时合计 | 分区诊断 |
| 2.27 s | 官方 hidden seeds，best-12/24 | 正式成绩 |
| 2.17 s | 冠军官方成绩 | 竞争目标 |

K66 开头声称全文数字来自 32 seeds，8–39 的评测，但其中 `2.2610` 在 K64 中是 16 seeds 的历史选型结果。

除非有新的 32 seeds 评测恰好得到同一数字，并提供原始记录，否则必须修订这个来源声明。

**这些数值可以同时成立，但不能混用。**

---

## Q3 · 还缺哪些关键对照？

按照对冠军战略决策的影响排序。

| 优先级 | 缺失对照 | 当前证据缺陷 | 能回答的问题 |
|---|---|---|---|
| P0 | 同策略最快半数 vs 最慢半数的逐 seed 分区账 | 只有全体区段均值 | 快种子究竟快在哪里？ |
| P0 | 同一 seed 的 Python replay vs TS replay | 两套引擎统计未对账 | 遥测诊断能否解释官方代理成绩？ |
| P0 | 单节点 vs 三节点的逐 tick 首次分歧 | 只有最终成绩损失 | 切换代价究竟何时产生？ |
| P0 | 实际训练节点及冻结节点对账 | K65 与 K66 执行路径未衔接 | 是否真的执行了 Launch 专精？ |
| P1 | 相同初始化、相同预算的原奖励续训对照 | r50 缺少同期 control | 奖励改变与普通续训如何分离？ |
| P1 | 多个 training seed 的重复对照 | 主要结果集中于 seed 1201 | 方法是否具有可重复收益？ |
| P1 | best-half、mean、P90、DNF 联合比较 | 单一目标指标不足以描述分布变化 | 干预提升了快种子，还是只改变尾部？ |
| P1 | 同一轨迹按新旧奖励分别计分 | 不同 reward 标尺直接比较 | reward 上升究竟来自行为还是公式？ |
| P2 | `atlim` 的逐关节、逐相位分解 | 只有区域平均值 | 哪个执行器在何时受限？ |

这里尤其需要纠正一个常见判断：**16 或 32 个评测 seed，不等于 16 或 32 次独立训练实验。**

前者反映某一冻结策略对环境随机性的响应；后者才反映训练方法对优化随机性的响应。

现有单训练 seed 的结果足以用于预算止损，但不足以用于宣布普遍的方法结论。

---

## Q4 · 要在 2.17 s 上取得可信进展，必须先测哪个量？

**裁决：必须先测每个 seed 的首米耗时 \(T_{1m}\)，及其对应的首米之后剩余赛程耗时 \(T_{\mathrm{rest}}\)，并与同一 seed 的 TS 完赛成绩绑定。**

不是再测峰值速度，不是再测 reward，也不是再训练一个新策略。

### 为什么是这个量？

依据 K66 已公布的分区数据：

<card gap={3}>
  <title size="md">现有 2.300 s 分区时间账</title>
  <row gap="2px" height={40}>
    {#each [{n:"Start",t:.82,c:"#d97706"},{n:"Accel",t:.44,c:"#64748b"},{n:"Cruise",t:.64,c:"#94a3b8"},{n:"Finish",t:.4,c:"#475569"}] as p}
      <box width={`${p.t/2.3*100}%`} background={p.c} radius="sm" align="center" justify="center">
        <text color="#ffffff" weight="medium">{p.t.toFixed(2)} s</text>
      </box>
    {/each}
  </row>
  <row justify="between" wrap="wrap">
    <caption>Start · 1 m</caption>
    <caption>Accel · 1 m</caption>
    <caption>Cruise · 1.5 m</caption>
    <caption>Finish · 1 m</caption>
  </row>
  <divider/>
  <caption>假定首米之后的三个区段完全不变</caption>
  <row gap="2px" height={38}>
    <box width={`${.69/2.3*100}%`} background="#0d9488" radius="sm" align="center" justify="center">
      <text color="#ffffff" weight="medium">0.690 s</text>
    </box>
    <box width={`${1.48/2.3*100}%`} background="#64748b" radius="sm" align="center" justify="center">
      <text color="#ffffff" weight="medium">1.480 s</text>
    </box>
    <box flex={1} border={{size:1,color:"#d97706",style:"dashed"}} radius="sm"/>
  </row>
  <row align="center">
    **目标合计 2.170 s**
    <spacer/>
    <text color="success" weight="medium">需追回 130 ms</text>
  </row>
  <caption>仅为 K66 分区均值下的反事实算术，不是官方 best-12/24 成绩预测。</caption>
</card>

这个算术说明首米值得研究，但不能证明减少 130 ms 首米耗时后，剩余赛程仍保持不变。

真正缺失的是两者之间的关系：**起步更快是否能够转化为整场更快，还是会在后续阶段被偿还。**

### 最小可判定实验：既有数据的零训练分解

不引入新的策略、奖励、网络或者控制参数。

| 项目 | 固定要求 |
|---|---|
| 策略 | r48 冻结 checkpoint |
| Seeds | 8–39，共32个 |
| 新增训练 | 0 |
| 新增提交 | 0 |
| 数据来源 | 已有逐 tick replay 与同 seed TS 成绩；缺失时只补必要 replay |
| 主测量 | 每 seed 的 \(T_{1m}\)、\(T_{\mathrm{rest}}\)、\(T_{\mathrm{finish}}\) |
| 分组 | 按同一评测口径的整场时间排序，最快16个与最慢16个 |
| 补充诊断 | 首米结束时速度、姿态及接触状态 |

对每个 seed 先验证：

\[
T_{\mathrm{finish},i}
=T_{1m,i}+T_{\mathrm{rest},i}
\]

再计算：

\[
\Delta T_{\mathrm{total}}
=\Delta T_{1m}+\Delta T_{\mathrm{rest}}
\]

其中 Δ 表示最慢半数与最快半数之间的均值差。同一分组必须贯穿全部指标，不能各区段独立挑最快种子。

### 判定规则

| 结果 | 诊断裁决 |
|---|---|
| 首米贡献超过整场快慢差的50%，且差异方向稳定 | `START_DOMINANT` |
| 首米贡献不足50%，主要差异发生于后程 | `START_NOT_DOMINANT` |
| 首米更快，但后程存在明显补偿性损失 | `START_REST_TRADEOFF` |
| 两套评测引擎或分区时间无法对账 | `NOT_EVALUABLE` |

50% 是本次提出的描述性主导判据，不是已验证的物理阈值。该实验仅定位当前策略的种子间差异来源，不能单独证明首米干预可以夺冠。

特别是 K66 报告最快种子已经达到 **2.2523 s**。即使该数值与目标口径近似可比，距离 2.17 s 仍有 82.3 ms。因此，只改善现有慢种子的稳定性、让它们向当前最快种子靠拢，仍然不够；必须让最快一侧的运动能力发生实际改善。

---

## Q5 · 现有记录足以支撑战略决策吗？

**裁决：不足。**

但需要区分不同层面的决策。

| 决策类型 | 现有证据是否充分 |
|---|---|
| 停止已测试的极端零训练头姿干预 | 充分 |
| 停止 hinge 的重复预算投入 | 充分 |
| 拒绝未经验证的三相位直接组合 | 充分 |
| 维持 G0/G1/G2 门禁 | 充分 |
| 认定网络容量不是瓶颈 | 不充分 |
| 认定速度持续性是唯一瓶颈 | 不充分 |
| 认定多相位是夺冠的唯一架构 | 不充分 |
| 确定剩余约100 ms 应从哪里取得 | **不充分** |

### 最核心缺失项

**缺少以赛事计分目标为索引的逐 seed 时间损失分解表。**

至少需要形成下面这种数据结构，而不是继续增加孤立的实验总结。

| Seed | TS finish_t | 是否最快半数 | 首米耗时 | 后程耗时 | 首米结束速度 | 起步 atlim | DNF |
|---|---:|---|---:|---:|---:|---:|---|
| 8 | 待关联 | 待计算 | 待关联 | 待关联 | 待关联 | 待关联 | 待关联 |
| 9 | 待关联 | 待计算 | 待关联 | 待关联 | 待关联 | 待关联 | 待关联 |
| … | … | … | … | … | … | … | … |
| 39 | 待关联 | 待计算 | 待关联 | 待关联 | 待关联 | 待关联 | 待关联 |

每行绑定相同策略、程序、环境版本及原始证据路径。当前存放于 `/tmp` 的原始遥测和结果也应进入持久化证据管理，避免只保留结论而丢失原始依据。

### 最终审计登记

```yaml
review_id: SPRINT-K66-DATA-INTEGRITY-AUDIT
evidence_grade: CROSS_MODEL_CHALLENGED

verdict: INSUFFICIENT_FOR_STRATEGIC_DECISION

recorded_claims:
  speed_continuity: REVISE
  zero_training_ablation: ACCEPT_SCOPE_LIMITED
  speed_reward_scaling: REVISE
  phase_switch_penalty: ACCEPT_WITH_CONDITIONS
  segment_training_rules: REVISE

critical_gaps:
  - PER_SEED_SCORE_TELEMETRY_JOIN
  - SCORING_PROGRESS_VS_VX_RECONCILIATION
  - SELECTION_COHORT_PROVENANCE
  - TS_VS_PYTHON_REPLAY_ALIGNMENT
  - K65_K66_EXECUTION_PATH_RECONCILIATION

minimum_required_measurement:
  primary: PER_SEED_FIRST_METER_TIME
  paired: REMAINING_RACE_TIME
  frozen_policy: r48
  seeds: "8-39"
  new_training: 0
  new_submissions: 0

strategic_mechanism_identified: false
championship_path_proven: false
G0: NOT_EVALUABLE_AS_PREVIOUSLY_RECORDED
LAUNCH_ONLY: BLOCKED
new_training_budget: HOLD

audit_scope:
  source_documents: READ
  raw_telemetry: NOT_PROVIDED
  independent_numerical_recomputation: PARTIAL
```

**我认为目前最严重的问题不是缺少更多实验，而是已经做了大量实验，却仍然无法用同一份逐 seed 数据回答：为什么最快的鸭子比其他鸭子快，以及为什么它还是比冠军慢。**

前一个问题可以用现有资产回答；后一个问题才是决定冠军研究方向的关键，而目前尚无充分证据。
我会把评测 seed 的误差与训练 run 的随机性分开计算，并核对序贯实验、功效分析和 MLflow 的适用边界。重点是哪些结论目前可识别，而不是重新选择训练方向。


## Q1 · 预测模型是否可行？

**裁决：不可行（作为具有可信样本外预测能力的配置→成绩模型）；有条件可行（仅作为探索性描述工具）。**

我同意不应在现有 5 个训练臂上建立用于指导配置搜索的预测模型，但理由不仅是样本量不足，更重要的是**实验单位、变量可识别性和噪声层级存在根本区别**。

### 1.1 当前存在三个不同的样本量

<grid columns={3}>
  <grid-item>
    <card gap={1}>
      <caption>训练实验</caption>
      <title size="2xl">5 臂</title>
      <caption>配置层观测数量</caption>
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>主要受控比较</caption>
      <title size="2xl">1 seed</title>
      <caption>训练随机性未充分采样</caption>
    </card>
  </grid-item>
  <grid-item>
    <card gap={1}>
      <caption>策略评测</caption>
      <title size="2xl">16 seeds</title>
      <caption>评测环境随机性</caption>
    </card>
  </grid-item>
</grid>

**[仓内实测]** 当前 5 个训练臂并非五次同分布的独立重复实验。它们包含奖励、训练时长、训练步数、初始化及训练种子的差异。<FileCite ref="turn4file0" line_range_start={5} line_range_end={20}/>

其中还有一处必须先对账的事实冲突：本次提问包将 r50 登记为与 r45/r47/r48 相同的 init，但此前 K66 明确登记 r50 从 r48 best checkpoint 续训。如果 K66 正确，那么 r50 属于 r48 的后继训练，而不是同一起点的平行实验。

这一问题不解决，连配置预测模型的输入表都不成立。

### 1.2 从模型自由度判断

假设采用最简单的线性回归：

\[
T=\beta_0+\sum_{j=1}^{p}\beta_jx_j+\epsilon
\]

| 配置特征数 \(p\) | 参数数（含截距） | 剩余自由度 |
|---:|---:|---:|
| 1 | 2 | 3 |
| 2 | 3 | 2 |
| 3 | 4 | 1 |
| 4 | 5 | 0 |
| 5 | 6 | 不可唯一估计 |

而本仓实际上需要解释的变量远超过四个，包括 `w_fast`、`fast_q`、训练时长、初始化、warm 卡、seed、网络结构等。

即使使用随机森林、XGBoost、Gaussian Process 或贝叶斯优化，也不会凭空增加实验信息。正则化和先验可以让模型产生预测值，但预测主要取决于模型假设，而非已有实验数据。

**[文献标准]** Riley et al.（2019），[Minimum sample size for developing a multivariable prediction model: Continuous outcomes](https://doi.org/10.1002/sim.7993)，将过拟合程度、参数数量、预期解释能力及残差方差精度纳入样本量判据。不存在脱离这些条件的通用最小样本量。这篇文献源于临床预测建模，其统计原则可以参考，但不能将具体样本量直接移植到 RL。<Cite ref="turn186843search4"/>

### 1.3 功效分析：±0.009 s 到底意味着什么？

根据已有配对 CI 半宽，采用正态近似：

\[
SE_{16}\approx\frac{0.009}{1.96}
=0.00459\text{ s}
\]

在双侧显著性水平 5%、功效 80% 下，当前 16 个评测 seeds 对应的近似最小可检测效应：

\[
MDE\approx(1.96+0.842)\times0.00459
\]

\[
\boxed{MDE\approx0.0129\text{ s}}
\]

<card gap={3}>
  <title size="md">目标差距与当前实验分辨能力</title>
  <caption>单位：毫秒（ms）</caption>
  {#each [{n:"r50 vs r48",v:.2,c:"#94a3b8"},{n:"r48 vs r47",v:5.7,c:"#64748b"},{n:"95% CI 半宽",v:9,c:"#d97706"},{n:"80% 功效 MDE",v:12.9,c:"#2563eb"},{n:"目标差距",v:91,c:"#0d9488"}] as p}
    <box gap={1}>
      <row align="center">
        <text size="sm">{p.n}</text>
        <spacer/>
        **{p.v} ms**
      </row>
      <box height={15} background="surface-tertiary" radius="sm">
        <box height="100%" width={`${p.v/91*100}%`} background={p.c} radius="sm"/>
      </box>
    </box>
  {/each}
  <caption>目标差距来自本地 best-8/16 与官方纪录的数值比较，不是同口径配对效应。</caption>
</card>

{@body const [effect,setEffect]=DIL.useState(10)}
{@body const requiredN=Math.max(2,Math.ceil(16*Math.pow((1.96+0.8416)*9/1.96/effect,2)/2)*2)}
<card gap={3}>
  <title size="md">评测样本量与检测功效计算器</title>
  <row align="center">
    <label>希望检测的改善幅度</label>
    <spacer/>
    <title size="xl" color="primary" tabularNums={true}>{effect} ms</title>
  </row>
  <slider min={2} max={30} step={0.5} value={effect} onChange={setEffect} marks={[{"value":2,"label":"2 ms"},{"value":10,"label":"10"},{"value":20,"label":"20"},{"value":30,"label":"30"}]}/>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>近似所需配对评测 seeds</caption>
      <title size="2xl" tabularNums={true}>{requiredN}</title>
    </grid-item>
    <grid-item>
      <caption>相对于现有 16 seeds</caption>
      <title size="2xl">{(requiredN/16).toFixed(1)}×</title>
    </grid-item>
  </grid>
  <caption>假定 α=0.05、功效80%、独立评测种子且标准误按 1/√n 缩放；按偶数种子取整。仅供量级估算，不是 best-half bootstrap 的正式功效保证，更不是训练样本量。</caption>
</card>

| 目标检测效应 | 近似所需配对评测 seeds |
|---:|---:|
| 20 ms | 8 |
| 10 ms | 28 |
| 5.7 ms | 82 |
| 5 ms | 106 |
| 2 ms | 662 |

**[文献标准]** 上述计算采用 [NIST Engineering Statistics Handbook 的功效与样本量公式](https://itl.nist.gov/div898/handbook/prc/section2/prc222.htm)。由于你们使用的是排序后最快半数的统计量，而非普通均值，正式功效分析仍需使用原始逐 seed 数据模拟。<Cite ref="turn662492search1"/>

**[我的推断]** 当前评测能力足以筛查较大的策略级改善，却不足以稳定辨认 5 ms 左右的微小效应。

但 ±0.009 s 不能用于估计训练方法的统计功效，因为它不包含训练 seed 之间的波动。后者目前没有足够重复实验可供估计。

因此，**不能从现有 CI 推导配置预测模型需要多少个训练臂，更不能因为目标差距是噪声的十倍就认为预测模型可以学出这条路径。**

---

## Q2 · 正确的实验管理与序贯决策是什么？

**裁决：采用结构化实验账本（Experiment Ledger）＋假设驱动序贯实验（Sequential Experimentation）。n=5 可以开展这一流程，不需要等待积累更多训练臂，也不必须引入 MLflow。**

### 2.1 最小正确方案：四张逻辑数据表

你们已经有 `summary.json`、`run_card`、`ts_eval`。现在需要补的是实验间的逻辑关系，而不是另一套日志系统。

<box border radius="lg" padding={3} gap={2}>
  <title size="md">实验账本的最小数据模型</title>
  <box border radius="md" padding={3}>
    **01 · HYPOTHESIS（假设）**

    <caption>hypothesis_id · target_mechanism · predicted_effect · falsification_rule · evidence_refs</caption>
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary"/>
    <caption>一个假设对应多个实验</caption>
  </row>
  <box border radius="md" padding={3}>
    **02 · EXPERIMENT（实验）**

    <caption>experiment_id · control_id · run_id · config_diff · init_sha · training_seed · budget · admission_gate</caption>
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary"/>
    <caption>一个实验产生多个 checkpoint</caption>
  </row>
  <box border radius="md" padding={3}>
    **03 · EVALUATION（评测）**

    <caption>checkpoint_sha · engine · seed_set · per_seed_results · best_half · telemetry_ref</caption>
  </box>
  <row justify="center">
    <icon name="arrow-down" color="secondary"/>
    <caption>根据预注册规则生成裁决</caption>
  </row>
  <box background="surface-secondary" radius="md" padding={3}>
    **04 · DECISION（裁决）**

    <caption>effect_size · confidence_interval · mechanism_verdict · performance_verdict · decision_reason</caption>
  </box>
</box>

四张表之间必须可以通过 ID 和哈希关联。

| 数据层 | 必须记录的字段 | 回答的问题 |
|---|---|---|
| 假设 | 机制、预期变化方向、最小实际收益 δ、否证条件 | 为什么做？怎样才算失败？ |
| 实验身份 | Git commit、kit 版本、配置差异、初始权重 SHA、训练 seed | 到底改变了什么？ |
| 对照关系 | control ID、parent run ID、配对关系、冻结变量 | 能否进行因果归因？ |
| 执行过程 | wall-clock、steps、sps、有效训练样本、异常和回退 | 实验是否真正按设计执行？ |
| 策略评测 | checkpoint SHA、引擎、seed 集合、逐 seed 时间、DNF | 策略到底改善了多少？ |
| 机制评测 | 预先指定的关键遥测量及其变化 | 假设中的机制是否发生？ |
| 选型过程 | checkpoint 选择规则、SELECT/CONFIRM 用途 | 是否存在选择偏差？ |
| 统计裁决 | Δ、CI、最小实际收益、判据版本 | 为什么判胜、判负或不可判定？ |
| 知识更新 | 否证范围、适用条件、剩余假设 | 本次实验到底消除了什么不确定性？ |

**最重要的新增字段不是配置参数，而是 `hypothesis_id`、`control_id`、`falsification_rule`。**

因为没有这三项，run 只是一次训练行为，不是能够回答科学问题的实验。

### 2.2 如何让改进判定成为可查询结果？

设：

\[
\Delta=B_{\mathrm{candidate}}-B_{\mathrm{control}}
\]

其中 \(B\) 为同一评测口径下的 best-half，负值表示改善；CI 为 \([L,U]\)，δ 为实验前确定的最小实际收益。

| 判据 | 裁决 |
|---|---|
| 被测机制或执行路径没有真实发生 | `NOT_EVALUABLE` |
| 机制指标未达到预注册要求 | `MECHANISM_FAIL` |
| \(U<-\delta\) | `MEANINGFUL_IMPROVEMENT` |
| \(U<0\)，但尚不能证明达到 δ | `POSITIVE_BELOW_TARGET_OR_UNCERTAIN` |
| \(L>0\) | `REGRESSION` |
| CI 完全落入 \((-\delta,+\delta)\) | `PRACTICALLY_EQUIVALENT` |
| 其余 CI 跨越关键判定边界 | `INCONCLUSIVE` |

注意：机制裁决与成绩裁决应该是两个独立字段。机制发生但成绩没有改善，与机制根本没有发生，是两种完全不同的实验结果。

对于 r48−r47，目前正确状态仍然是：

```yaml
performance_direction: POSITIVE
effect_s: -0.0057
ci95_s: [-0.0146, 0.0036]
statistical_verdict: INCONCLUSIVE
training_method_generalization: UNPROVEN
```

这不是 `EQUIVALENT`，也不是 `FALSIFIED`。

### 2.3 序贯实验在 n=5 时成立吗？

成立，但需要区分三种不同方法。

| 方法 | n=5 是否成立 | 原因 |
|---|---|---|
| 假设驱动的序贯实验 | **成立** | 可以根据机制证据设计下一次区分性实验 |
| 基于已知效应的阶段性筛选 | 有条件成立 | 需要明确对照、噪声和判据 |
| 学习配置响应曲面并自动选最优点 | 不足 | 数据无法可靠识别响应面 |

**序贯实验没有通用的最小 n。** 即使只有一次观测，也可以提出下一次能够区分两种机制解释的实验。

如果目标是严格计算「下一实验的期望信息增益最大」，则需要为假设建立概率、观测似然和实验成本。现有 n=5 不足以可靠估计这些量，但可以做定性的区分能力排序。

**[文献标准]** NIST 的 [Sequential or Iterative Approach to DOE](https://itl.nist.gov/div898/handbook/pri/section1/pri14.htm) 明确将实验视作逐阶段获得不同类型答案的过程，而非一次性拟合完整响应面。<Cite ref="turn662492search10"/>

还应注意序贯决策中的重复查看问题。不断计算普通 95% CI，看到显著结果就停止，会改变总体错误率。正式确认应采用固定评测方案、预定查看次数，或适用于该统计量的序贯推断方法。

参考 Howard et al.（2021），[Time-uniform, nonparametric, nonasymptotic confidence sequences](https://arxiv.org/abs/1810.08240)。该方法论支持时间一致的统计推断，但不能未经推导直接套用到 best-half 排序统计量。<Cite ref="turn662492academia37"/>

### 2.4 是否需要 MLflow？

**不需要作为当前方案的前置条件。**

| 能力 | 现有体系 | MLflow |
|---|---|---|
| 参数记录 | 已有 config | 支持 |
| 训练曲线 | 已有 summary.json | 支持 |
| Run 管理 | 已有 run_card | 支持 |
| Checkpoint 关联 | 已有导出目录 | 支持 |
| 实验检索 | 需要统一索引 | 支持 |
| 假设与否证管理 | 需要补充 | 仍需自行实现 |
| 逐 seed 配对推断 | 已有专用脚本 | 不会自动解决 |
| 因果识别 | 依赖实验设计 | 不会自动解决 |

[MLflow Tracking 官方文档](https://mlflow.org/docs/latest/ml/tracking) 将其定位为记录参数、代码版本、指标和产物，并提供检索与可视化的工具。<Cite ref="turn186843search3"/>

如果引入 MLflow，它可以成为现有记录的索引和展示层；原始逐 tick 遥测、逐 seed 结果、门禁证据及统计裁决仍然应保留在当前可复算体系中。

**[我的推断]** 你们真正缺少的是实验知识管理，不是训练日志管理。现有 JSON 加统一的 SQLite 索引即可实现最小方案，MLflow 属于可替换的工程实现。

---

## Q3 · 已否证杠杆是否说明搜索空间饱和？

**裁决：`EVIDENCE_INSUFFICIENT`。可以说若干局部干预缺乏收益证据，但不能说当前搜索空间已经饱和。**

首先，你们所列的五项不能全部登记成同一级别的杠杆否证。

| 已记录证据 | 正确的知识状态 | 能否支持全局饱和 |
|---|---|---|
| 极端 head_pitch 改动导致步态崩溃 | 所测冻结策略与命令组合失败 | 否 |
| 指定 feed.wz 纠偏导致变慢 | 所测反馈函数无收益 | 否 |
| speed 奖励加大，TS 基本不变 | 所测联合配置未观察到有效改善 | 否 |
| 同策略三段切换导致成绩恶化 | 所测结构存在切换代价 | 否 |
| 首米耗时解释总时间方差14.7% | 当前固定策略的种子间统计关系 | 否，甚至不是干预实验 |

第五项尤其重要。

### 3.1 首米解释14.7%方差，并不意味着首米只有14.7%的优化价值

**[仓内实测]** 首米时间在 32 seeds 内 sd 为 0.011 s，据提问包报告，其解释总时间方差14.7%。<FileCite ref="turn4file0" line_range_start={28} line_range_end={33}/>

**[我的推断]** 这一结果可能说明当前策略的起步行为已经高度一致。但一致不等于最优。

<card gap={2}>
  <title size="md">种子间方差与策略间可优化空间不是同一个量</title>
  <svg viewBox="0 0 340 226" width="100%">
    <text x="15" y="16" fontSize="12" fontWeight="600" fill="currentColor">示意 A：当前策略的首米时间高度集中</text>
    <path d="M28 91 H320" stroke="currentColor" strokeOpacity=".4"/>
    <path d="M175 90 C203 90 214 28 234 28 C254 28 264 90 293 90 Z" fill="#64748b" fillOpacity=".22" stroke="#64748b" strokeWidth="1.5"/>
    <path d="M234 24 V96" stroke="#64748b" strokeDasharray="3 3"/>
    <text x="234" y="109" fontSize="11" textAnchor="middle" fill="currentColor">当前均值</text>
    <text x="26" y="110" fontSize="10" fill="currentColor">更快</text>
    <text x="15" y="140" fontSize="12" fontWeight="600" fill="currentColor">示意 B：新策略可能整体改变均值</text>
    <path d="M28 202 H320" stroke="currentColor" strokeOpacity=".4"/>
    <path d="M175 201 C203 201 214 145 234 145 C254 145 264 201 293 201 Z" fill="#64748b" fillOpacity=".09" stroke="#64748b" strokeDasharray="4 3"/>
    <path d="M52 201 C80 201 91 145 111 145 C131 145 141 201 170 201 Z" fill="#0d9488" fillOpacity=".17" stroke="#0d9488" strokeWidth="1.5"/>
    <path d="M219 172 H130 l6 -5 m-6 5 l6 5" fill="none" stroke="#0d9488" strokeWidth="1.5"/>
    <text x="174" y="166" fontSize="10" textAnchor="middle" fill="#0d9488">潜在均值改善</text>
    <text x="111" y="218" fontSize="10" textAnchor="middle" fill="currentColor">新策略</text>
    <text x="234" y="218" fontSize="10" textAnchor="middle" fill="currentColor">原策略</text>
  </svg>
  <caption>概念示意，非实测分布。低种子间方差不能限制尚未训练的新策略可能产生的均值变化。</caption>
</card>

数学上：

\[
T=T_{1m}+T_{\mathrm{rest}}
\]

\[
\operatorname{Var}(T)=
\operatorname{Var}(T_{1m})+
\operatorname{Var}(T_{\mathrm{rest}})+
2\operatorname{Cov}(T_{1m},T_{\mathrm{rest}})
\]

需要进一步知道 14.7% 究竟是单变量回归 \(R^2\)，还是方差比值，抑或其他贡献率定义。这几种统计量不能互换。

无论采用哪一种，它都不直接回答改变起步策略后的平均耗时能够减少多少。

### 3.2 三个训练臂差异在噪声内说明什么？

只说明：

> 当前已测试的配置、初始化、训练 seed 和预算组合，没有产生足够清晰的成绩改善。

不能据此证明：

- 奖励空间不存在其他有效区域。
- PPO 已经达到可实现性能极限。
- 当前网络表达能力已经充分。
- 不同架构、命令条件或阶段策略无法获得更大收益。

**[文献标准]** Agarwal et al.（2021），[Deep Reinforcement Learning at the Edge of the Statistical Precipice](https://arxiv.org/abs/2108.13264)，指出少量独立 RL 训练运行容易导致不可靠的比较结论，需要显式报告不确定性。你们的评测 seed bootstrap 只能解决其中一部分问题，无法取代独立训练重复。<Cite ref="turn186843search0"/>

### 3.3 什么类型的干预可能取得 0.09 s？

从机制分类来看，至少存在三个尚未被充分识别的空间。

| 干预层级 | 可能产生收益的原因 | 当前证据 |
|---|---|---|
| 优化层 | 在相同策略类别内找到更好的参数 | 局部收益偏小，但未证明饱和 |
| 表达层 | 改变控制策略能够表示的运动行为 | 容量、命令条件化和阶段专精未充分识别 |
| 物理行为层 | 改变加速过程、接触动力学、步态及有效推进 | 缺少与冠军的直接机制差距证据 |

**[我的推断]** 要解释 0.09 s 量级的潜在收益，应重点寻找能改变整段运动过程的机制，而非假定小幅超参数调整可以稳定累加。

但目前没有证据足以指定其中某一类必然能取得 0.09 s。我也不认可用五次训练来宣布优化层已经耗尽。

---

## Q4 · 零新训练能否定位与冠军的 0.09 s 差距？

**裁决：`NOT_IDENTIFIABLE_WITH_CURRENT_DATA`。**

可以零训练定位本仓策略内部的时间损失，也可以验证某种冠军架构是否与本仓现有权重兼容。

但只凭本仓 r48 策略和冠军公开 duckscript，无法可判定地定位本仓与冠军之间的实际时间差距。

### 4.1 缺少的唯一核心数据

**冠军在与本仓相同评测口径、相同种子下的逐 seed 计分进度—时间轨迹。**

最低限度需要冠军完成 1 m、2 m、3.5 m、4.5 m 时的逐 seed 时间。如果能够获得完整 TS replay，则更好。

<box border radius="lg" padding={3} gap={3}>
  <title size="md">当前证据能否形成冠军差距分解</title>
  <table>
    <table-row>
      <table-cell/>
      <table-cell>**本仓 r48**</table-cell>
      <table-cell>**冠军**</table-cell>
    </table-row>
    {#each ["策略结构","最终成绩","逐 seed 分区时间","计分进度曲线","执行动作序列"] as n,i}
      <table-row>
        <table-cell>{n}</table-cell>
        <table-cell><text color="success">有 / 可提取</text></table-cell>
        <table-cell>
          {#if i<2}
            <text color="success">已知或部分已知</text>
          {:else}
            <text color="danger">缺失</text>
          {/if}
        </table-cell>
      </table-row>
    {/each}
  </table>
  <divider/>
  <row align="center">
    <icon name="lock" color="danger" size="lg"/>
    <box flex={1} gap=1>
      **冠军物理行为差距不可识别**
      <caption>公开脚本能解释控制结构，不能替代其实际运动轨迹。</caption>
    </box>
  </row>
</box>

duckscript 只给出部分控制结构：

\[
\text{当前状态}\longrightarrow\text{选择哪个 move}
\]

它没有必然揭示每个 move 内部执行的策略函数：

\[
a_t=\pi_{\theta_k}(s_t)
\]

如果冠军权重未公开，那么复制冠军的状态机、替换成本仓权重，测到的是**本仓权重对冠军式结构的响应**，而不是冠军的运动能力。

这是两个不同的实验对象。

### 4.2 为什么目前的时间损失分析不足？

<card gap={2}>
  <title size="md">冠军差距当前只能计算总量，无法完成分解</title>
  <table>
    <table-row>
      <table-cell>**区段**</table-cell>
      <table-cell>**本仓历史分区均值**</table-cell>
      <table-cell>**冠军**</table-cell>
      <table-cell>**差值**</table-cell>
    </table-row>
    {#each [{n:"Start",t:".820"},{n:"Accel",t:".440"},{n:"Cruise",t:".640"},{n:"Finish",t:".400"}] as p}
      <table-row>
        <table-cell>{p.n}</table-cell>
        <table-cell>0{p.t} s</table-cell>
        <table-cell>UNKNOWN</table-cell>
        <table-cell>UNKNOWN</table-cell>
      </table-row>
    {/each}
    <table-row>
      <table-cell>**分区合计**</table-cell>
      <table-cell>**2.300 s**</table-cell>
      <table-cell>未知</table-cell>
      <table-cell>未知</table-cell>
    </table-row>
  </table>
  <divider/>
  <caption>本仓分区均值来自此前 K66 的32 seeds 诊断，不等于本地 best-8/16，也不等于官方 best-12/24。</caption>
</card>

你们目前的 0.091 s 来自本地 best-8/16 的 2.2610 与官方记录 2.17 的相减。

它可以用作目标量级，但不是可直接分配到四个物理区段的配对时间差。

同口径的官方显示成绩差是约 0.10 s；真正可复算的逐区段差距尚未取得。

### 4.3 若补齐冠军数据，最小实验是什么？

无需任何新训练。两条冻结策略在相同 TS 环境、相同 seeds 8–39 上进行时间分区对账。

| 项目 | 最小要求 |
|---|---|
| 策略 A | r48 冻结策略 |
| 策略 B | 冠军真实策略或对应原始轨迹 |
| 评测口径 | TS、相同32 seeds、best-16/32 |
| 数据 | 各区段的计分距离穿越时间 |
| 主结果 | 两条策略各自 fastest-16 的区段时间差 |
| 辅助结果 | 同 seed 配对区段差、DNF、快慢集合差异 |
| 统计 | 同 seed bootstrap，每次重选各臂 fastest-16 |
| 新训练 | 0 |
| 新提交 | 0 |

定义每条策略各自最快半数的种子集合 \(S_\pi\)：

\[
B(\pi)=
\sum_{k=1}^{4}
\frac{1}{16}\sum_{i\in S_\pi}T_{i,k}
\]

于是：

\[
\boxed{
\Delta B=\Delta T_{\mathrm{start}}
+\Delta T_{\mathrm{accel}}
+\Delta T_{\mathrm{cruise}}
+\Delta T_{\mathrm{finish}}
}
\]

前提是两条策略至少有16个完赛种子，且区段定义完全一致。

这一分解可以真实回答「冠军比我们快的时间发生在哪里」。但是，时间损失的位置与造成损失的因果机制仍然需要区分，不能直接从区段差值推导训练方法。

**当前缺少冠军轨迹，因此这个实验暂时不可执行。** 不应通过假定冠军全程速度、复刻其脚本或按本仓最快种子外推来填补缺失证据。

---

## Q5 · 当前实验循环的结构性缺陷与替代循环

**裁决：当前循环本质上是由榜单成绩驱动的试错搜索，而不是由可区分的机制假设驱动的实验研究。**

问题不在于每次只训练20–40 min，而在于每次训练结束后，只获得了一个成绩变化，却无法区分造成这个变化的原因。

<box border radius="lg" padding={3} gap={3}>
  <title size="md">现有循环：只有成绩反馈，没有机制反馈</title>
  {#each ["读取冠军公开脚本","提出一个可能有效的杠杆","投入 20–40 min 训练","比较 best-half"] as n,i}
    <box background="surface-secondary" radius="md" padding={2} align="center">
      **{n}**
    </box>
    {#if i<3}
      <row justify="center"><icon name="arrow-down" color="secondary"/></row>
    {/if}
  {/each}
  <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  <grid columns={2}>
    <grid-item>
      <box border radius="md" padding={2} align="center">
        **成绩改善**
        <caption>保留策略</caption>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={2} align="center">
        **成绩不变**
        <caption>更换杠杆</caption>
      </box>
    </grid-item>
  </grid>
  <divider/>
  <text color="danger" weight="medium" textAlign="center">没有回答机制为何成功、为何失败</text>
</box>

### 5.1 五个结构性缺陷

| 缺陷 | 实际后果 |
|---|---|
| 从冠军结构直接推导本仓干预 | 将相关性误认为因果性 |
| 训练前没有机制发生判据 | 无法区分干预无效与干预根本未生效 |
| 训练被用作第一层筛选工具 | 昂贵计算替代廉价机制诊断 |
| 单点 best-half 承担全部评价职能 | 无法解释中间过程，容易受到 checkpoint 选择偏差影响 |
| 无显著改善就更换杠杆 | `INCONCLUSIVE` 被错误地消化为失败知识 |

G0 的假绿事件正是第二个缺陷的具体实例：被测执行路径没有真实发生，即使最后数据完全一致，也不能说明两种控制结构等价。

### 5.2 替代循环：假设—机制—干预—证据

<box border radius="lg" padding={3} gap={2}>
  <title size="md">机制驱动的序贯实验循环</title>
  {#each [{n:"01 · 建立差距账本",d:"明确哪个时间区段、物理量或控制过程存在差距"},{n:"02 · 提出竞争性机制假设",d:"至少说明不同解释会产生什么不同的可观测结果"},{n:"03 · 最低成本区分",d:"读取既有遥测、源码、零训练 replay 或反事实诊断"},{n:"04 · 预注册干预及判据",d:"唯一变量、机制成功条件、实际收益阈值、评测方案"}] as p}
    <box border radius="md" padding={3} gap=1>
      **{p.n}**
      <caption>{p.d}</caption>
    </box>
    <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  {/each}
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **05 · 可评估性与执行门禁**

    <caption>被测机制真实发生？控制变量成立？</caption>
  </box>
  <grid columns={2}>
    <grid-item>
      <box border radius="md" padding={2} align="center">
        <text color="danger" weight="medium">未通过</text>
        <caption>NOT_EVALUABLE</caption>
        <caption>不进入训练收益判定</caption>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={2} align="center">
        <text color="success" weight="medium">通过</text>
        <caption>按批准的实验设计执行</caption>
      </box>
    </grid-item>
  </grid>
  <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  <box border radius="md" padding={3}>
    **06 · 双层裁决**

    <grid columns={2}>
      <grid-item>
        <box background="surface-secondary" radius="md" padding={2}>
          **机制判定**
          <caption>目标物理行为是否改变？</caption>
        </box>
      </grid-item>
      <grid-item>
        <box background="surface-secondary" radius="md" padding={2}>
          **性能判定**
          <caption>best-half 是否改善？</caption>
        </box>
      </grid-item>
    </grid>
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  <box border radius="md" padding={3} align="center">
    **07 · 更新假设与证据账本**

    <caption>记录已消除的不确定性，再选择具有区分能力的实验</caption>
  </box>
  <row justify="center">
    <icon name="refresh-cw" color="secondary"/>
    <caption>返回步骤 01 / 02</caption>
  </row>
</box>

### 5.3 采用双层裁决后，失败实验也具有研究价值

| 机制是否发生 | 成绩是否改善 | 获得的知识 |
|---|---|---|
| 是 | 是 | 支持机制假设 |
| 是 | 否 | 机制可能不是主要瓶颈，或收益被其他代价抵消 |
| 否 | 是 | 可能存在意外的收益路径，原归因不成立 |
| 否 | 否 | 干预未实现目标机制，不能否证机制本身 |
| 不可判定 | 不可判定 | 测量或执行基础设施不足 |

这比原来「有效 / 无效」的二分类更适合你们的研究，因为它能够区分**科学假设失败、工程实现失败、优化过程失败和统计证据不足**。

### 5.4 方法论最终判断

| 问题 | 裁决 |
|---|---|
| Q1 配置预测模型 | `NOT_FEASIBLE_FOR_RELIABLE_PREDICTION` |
| Q2 实验账本＋序贯决策 | `FEASIBLE_NOW` |
| Q2 MLflow 必要性 | `OPTIONAL` |
| Q3 搜索空间饱和 | `INSUFFICIENT_EVIDENCE` |
| Q4 冠军差距定位 | `NOT_IDENTIFIABLE_WITH_CURRENT_DATA` |
| Q5 现有实验循环 | `STRUCTURAL_REVISION_REQUIRED` |

本轮依据完整提问包及此前咨询记录进行方法审查，未取得原始训练日志、冠军轨迹及逐 seed 数据，因此没有独立复算 CI 或验证14.7%的方差解释率。上述功效数字属于条件性估算，不构成新增实验预算建议。

**最核心的改变，是将研究单位从 Run（一次训练）提升为 Hypothesis（一个可以被验证或否证的机制假设）。**

MLflow 可以帮助管理 Run，但只有实验设计、机制测量和证据关联才能管理 Hypothesis。对于目前只有5个训练臂的情况，后者才是提高研究效率的关键。
我会把 E12 中已经成立的通用协议与 Sprint 专属诊断分开，并以可独立验证、跨任务复用和可发表证据三个标准检验体系边界。

# 具身智能优化体系 · 体系层方法论裁决

## Q1 · 体系应该拆成哪三层？

**首先，我认可你们把研究对象从 DuckBench Sprint 提升到具身智能优化体系，但认为目前的命名范围略大于已有证据的覆盖范围。**

你们真正形成的并不是一种新的强化学习算法，也不只是一个管理强化学习实验的平台，而是一个将**物理行为、策略优化、科学研究决策**连接起来的体系。

我建议现阶段的正式研究名称为：

**Evidence-Driven Embodied Agent Optimization Framework**

**证据驱动的具身智能体优化框架**

其中 DuckBench 是当前的实验验证平台，Sprint、Steps、Wheel、Saucer 等是任务实例。这个定位不预先绑定 PPO，也不限制未来只能研究腿足运动控制。但在跨机器人形态、跨仿真器或真实机器人验证之前，还不能宣称它已经适用于全部具身智能问题。

### 1.1 三层总体架构

<box border radius="xl" padding={4} gap={3}>
  <caption>EMBODIED AGENT OPTIMIZATION FRAMEWORK</caption>
  <box background="#162b40" theme="dark" radius="lg" padding={4} gap={3}>
    <row align="center">
      <text color="#93c5fd" weight="medium" size="xs">L3 · RESEARCH & DECISION</text>
      <spacer/>
      <icon name="brain-circuit" color="#93c5fd" size="xl"/>
    </row>
    <title size="xl" color="#ffffff">研究与决策层</title>
    <text color="#cbd5e1">我们应该优化什么？为什么？如何知道这个认识是正确的？</text>
    <grid columns={3} gap={2}>
      {#each ["机制假设","序贯决策","知识演进"] as n}
        <grid-item>
          <box background="#28435c" radius="sm" padding={2} align="center">
            <text color="#e2e8f0" size="sm">{n}</text>
          </box>
        </grid-item>
      {/each}
    </grid>
    <divider color="#456078"/>
    <text color="#93c5fd" size="xs">输出：可证伪假设 · 实验合同 · 适用域明确的研究结论</text>
  </box>
  <row align="center" justify="center" gap={3}>
    <icon name="arrow-down" color="#64748b"/>
    <caption>实验合同</caption>
    <divider/>
    <caption>因果与性能证据</caption>
    <icon name="arrow-up" color="#64748b"/>
  </row>
  <box background="#123c3c" theme="dark" radius="lg" padding={4} gap={3}>
    <row align="center">
      <text color="#99f6e4" weight="medium" size="xs">L2 · POLICY & OPTIMIZATION</text>
      <spacer/>
      <icon name="network" color="#99f6e4" size="xl"/>
    </row>
    <title size="xl" color="#ffffff">策略与优化层</title>
    <text color="#ccfbf1">如何让智能体产生目标行为？优化信号能否到达正确的控制变量？</text>
    <grid columns={3} gap={2}>
      {#each ["策略表达","学习与搜索","信用分配"] as n}
        <grid-item>
          <box background="#205252" radius="sm" padding={2} align="center">
            <text color="#ccfbf1" size="sm">{n}</text>
          </box>
        </grid-item>
      {/each}
    </grid>
    <divider color="#39706b"/>
    <text color="#99f6e4" size="xs">输出：冻结策略 · 优化过程记录 · 干预响应</text>
  </box>
  <row align="center" justify="center" gap={3}>
    <icon name="arrow-down" color="#64748b"/>
    <caption>动作与控制</caption>
    <divider/>
    <caption>状态与行为反馈</caption>
    <icon name="arrow-up" color="#64748b"/>
  </row>
  <box background="#293342" theme="dark" radius="lg" padding={4} gap={3}>
    <row align="center">
      <text color="#cbd5e1" weight="medium" size="xs">L1 · EMBODIMENT & MEASUREMENT</text>
      <spacer/>
      <icon name="activity" color="#cbd5e1" size="xl"/>
    </row>
    <title size="xl" color="#ffffff">具身交互与测量层</title>
    <text color="#e2e8f0">智能体实际上做了什么？物理过程与评价结果是否可信？</text>
    <grid columns={3} gap={2}>
      {#each ["物理与环境","执行与遥测","任务计分"] as n}
        <grid-item>
          <box background="#3c4859" radius="sm" padding={2} align="center">
            <text color="#e2e8f0" size="sm">{n}</text>
          </box>
        </grid-item>
      {/each}
    </grid>
    <divider color="#526175"/>
    <text color="#cbd5e1" size="xs">输出：可信轨迹 · 事件序列 · 任务评价结果</text>
  </box>
  <row justify="center" wrap="wrap">
    <caption>跨层约束</caption>
    <text weight="medium" size="sm">语义契约 · 门禁协议 · 证据溯源 · 资源预算</text>
  </row>
</box>

三层不是普通的软件模块划分，而是三个具有不同正确性标准的研究对象。

### 1.2 每一层的职责、失败模式与正确性证据

| 维度 | L1 具身交互与测量层 | L2 策略与优化层 | L3 研究与决策层 |
|---|---|---|---|
| 核心问题 | 实际发生了什么？ | 如何改变智能体行为？ | 什么值得改变，结论是否成立？ |
| 优化或研究对象 | 测量可信度、环境与任务语义 | 策略参数、结构、学习目标、搜索过程 | 假设、实验组合、证据和研究效率 |
| 典型失败 | 测错对象、事件错位、仿真不一致 | 信号空转、信用衰减、局部最优、结构不兼容 | 错误归因、选择偏差、低功效、过度外推 |
| 正确性证据 | 重放对账、事件级正负对照、计分复算 | 干预确实生效、行为变化、独立评测收益 | 受控实验、效应区间、独立复现、跨域验证 |
| 独立交付物 | Task Contract、Trace | Policy、Optimization Record | Hypothesis、Experiment、Claim |

### L1：具身交互与测量层

这一层首先解决**事实是否可信**，而不是如何获得高分。

可以将智能体与环境的交互形式化为：

\[
x_{t+1}=F(x_t,a_t,\xi_t),\qquad o_t=H(x_t)
\]

\[
\tau=(x_0,a_0,x_1,a_1,\ldots)
\]

任务成绩则由评价函数产生：

\[
Y=S_{\mathcal T}(\tau)
\]

这里必须明确区分物理状态、策略观测、动作指令、执行器实际响应、轨迹事件与最终评价。

L1 的正确性不能由策略得分证明。一个成绩很好的策略，也可能运行在错误的物理模型或错误的评价器上。

**[仓内实测]** G0 的程序模式假绿事件就是典型的 L1 失败：轨迹相同，但被测程序没有真正执行。

**[文献依据]** Pardo et al. 的 [Time Limits in Reinforcement Learning](https://proceedings.mlr.press/v80/pardo18a.html)，ICML 2018，说明环境时间限制及终止处理错误可以改变价值估计和学习结果，支持将环境语义作为独立验证对象。<Cite ref="turn531440search0"/>

### L2：策略与优化层

这一层解决的是**智能体行为如何被改变**。

策略不一定是单一神经网络，可以包含：

\[
a_t=\pi_{\theta,z_t}(o_t,c_t)
\]

其中：

- \(\theta\)：可学习策略参数。
- \(z_t\)：控制阶段、技能节点或内部状态。
- \(c_t\)：速度、姿态等条件命令。

优化器可以是 PPO、其他 RL 算法、ES、CEM、模仿学习或者混合方法。

这里必须同时区分三个对象：

\[
\text{任务评价目标 }J_{\mathcal T}
\]

\[
\text{实际训练目标 }J_{\text{train}}
\]

\[
\text{优化过程 }\mathcal A
\]

目标正确，不代表优化器能够找到正确行为；优化器有效，也不代表它正在优化正确目标。

**[我的推断]** E12 最重要的贡献，是开始把这三个长期混在一起的问题拆开。不过，G1 目前采用的梯度检测方式仍主要针对梯度型学习器，需要抽象成更一般的**优化信号有效性协议**。

### L3：研究与决策层

这一层的研究对象不再是单个智能体，而是**优化智能体的方法本身**。

其输入包括已有实验、候选机制假设、证据质量、剩余不确定性及计算预算。

可以将其理解为另一层优化问题：

\[
e_{k+1}
=
\arg\max_{e\in\mathcal E_{\mathrm{valid}}}
\frac{\operatorname{EIG}(e\mid K_k)}
     {C(e)}
\]

其中 \(K_k\) 是当前知识状态，\(C(e)\) 是实验成本，EIG 是预期信息增益。

这只是体系层的形式化方向，并不意味着现有数据足以拟合概率模型并精确计算 EIG。

**这一层的正确性，不是由某次实验是否夺冠决定，而是由实验是否消除了真实的不确定性决定。**

### 1.3 三层如何实现独立演进？

| 层级变化 | 不应被迫改变的部分 |
|---|---|
| L1 从 MuJoCo 换成其他仿真器或真实机器人 | L3 假设与证据管理逻辑 |
| L2 从 PPO 换成 CEM、SAC 或模仿学习 | L1 任务评价语义 |
| L3 从人工决策换成自动实验代理 | L1 物理执行和 L2 优化算法 |
| 新增赛事 | 三层接口及通用证据协议 |

**[我的判断]** 只有当上述替换可以在不重写其他层核心逻辑的情况下完成，并且各层分别拥有独立验收测试，才能说三层架构真正成立。目前是体系设计成立，独立演进能力尚待验证。

---

## Q2 · 四项已有组件究竟有多少是通用的？

**裁决：四项组件的抽象协议全部具有通用性，但没有任何一项可以将当前 Sprint 的全部具体判据原封不动推广到所有具身智能任务。**

必须区分三个层次：

<grid columns={3} gap={2}>
  <grid-item>
    <box border radius="md" padding={3} gap={1}>
      <icon name="layers" size="xl" color="#64748b"/>
      **通用协议**
      <caption>任务变化后，逻辑仍然成立</caption>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="md" padding={3} gap={1}>
      <icon name="settings-2" size="xl" color="#64748b"/>
      **任务实例**
      <caption>指标、接口与阈值需要配置</caption>
    </box>
  </grid-item>
  <grid-item>
    <box border radius="md" padding={3} gap={1}>
      <icon name="footprints" size="xl" color="#64748b"/>
      **Sprint 专属**
      <caption>只在特定条件下成立的实证认识</caption>
    </box>
  </grid-item>
</grid>

### 2.1 总体裁决

| 组件 | 协议层 | 具体执行层 | Sprint 专属内容 |
|---|---|---|---|
| A. 闸门协议 | **通用** | 每任务实例化，部分依赖优化器 | 首米速度奖励、跌倒代价阈值 |
| B. 双层裁决 | **通用** | 每个研究假设实例化 | 首米变化 × best-half |
| C. MDE 与功效先行 | **通用** | 每项实验实例化 | 16 seeds 下的 0.0129 s 估算 |
| D. 假设账本 | **通用** | 每任务、每假设实例化 | K 系列具体诊断及否证结果 |

### A. 闸门协议 — UNIVERSAL_WITH_ADAPTERS

E12 已经正确区分了通用过程协议与赛事特有诊断。<FileCite ref="turn5file1" line_range_start={57} line_range_end={72}/>

但要提升到体系层，还需要进行如下抽象：

| 现有门禁 | 通用定义 | 任务实例化内容 |
|---|---|---|
| G0 克隆等价 | 声称不改变行为的结构变换必须验证等价性 | 切换状态、时钟、动作及轨迹 |
| G1 梯度门 | 目标信号必须能通过所用优化机制产生有意义的响应 | PPO 梯度、ES 适应度排序、CEM 候选区分度 |
| G2 环境对齐 | 训练代理环境与目标环境之间的相关语义一致，或差异已显式建模 | 终止、恢复、计时、接触、动力学 |
| G3 验收冻结 | 评价函数、统计单位、抽样方式和成功判据预先确定 | 时间、胜率、转速、成功率、安全约束 |
| G4 可复算 | 所有结论必须能够追溯到真实实验产物 | 数据、程序、哈希、环境版本 |

有两个重要限制。

第一，G1 不应规定所有智能体优化都必须存在梯度。黑箱搜索、规划、演化算法和离散策略优化并不一定使用梯度。

第二，G2 不应规定训练环境与目标环境必须完全相同。领域随机化、课程学习、简化物理模型本身都是有意引入差异的方法。通用要求应该是**相关语义明确，差异可解释，迁移有效性可验证**。

**通用性验收判据：** 更换优化器或新增任务后，只增加适配器及任务契约，不修改闸门协议的核心定义。

### B. 双层裁决 — UNIVERSAL

我认为这是四项组件中科学研究价值最高的一项。

它将两个完全不同的问题分离：

1. 干预是否实现了预期机制？
2. 任务目标是否因此获得改善？

<box border radius="lg" padding={3} gap={2}>
  <title size="md">通用双层裁决矩阵</title>
  <table>
    <table-row>
      <table-cell/>
      <table-cell>**性能改善**</table-cell>
      <table-cell>**性能未改善**</table-cell>
    </table-row>
    <table-row>
      <table-cell>**机制发生**</table-cell>
      <table-cell>
        <box background="surface-secondary" radius="md" padding={2}>
          <text color="success" weight="medium">机制假设获支持</text>
          <caption>仍需排除其他收益路径</caption>
        </box>
      </table-cell>
      <table-cell>
        <box background="surface-secondary" radius="md" padding={2}>
          <text weight="medium">机制收益存疑</text>
          <caption>可能存在补偿性损失或目标错配</caption>
        </box>
      </table-cell>
    </table-row>
    <table-row>
      <table-cell>**机制未发生**</table-cell>
      <table-cell>
        <box background="surface-secondary" radius="md" padding={2}>
          <text weight="medium">意外收益路径</text>
          <caption>原有机制归因不成立</caption>
        </box>
      </table-cell>
      <table-cell>
        <box background="surface-secondary" radius="md" padding={2}>
          <text weight="medium">干预实现失败</text>
          <caption>不能直接否证机制本身</caption>
        </box>
      </table-cell>
    </table-row>
  </table>
  <caption>任一维度证据不足时，应独立登记 INCONCLUSIVE 或 NOT_EVALUABLE，而不是强行二分类。</caption>
</box>

需要补充的是，机制发生与成绩改善同时出现，也不是机制因果关系已经被证明。它可能只是一个中介变量与结果同时变化。

**通用性验收判据：** 不依赖任务成绩单位、策略结构及学习算法，且允许两个维度分别产生独立裁决。

### C. MDE 与功效先行 — UNIVERSAL

其通用核心不是某一个 MDE 数字，而是：

**在开展确认性实验之前，必须知道该实验能够识别多大的效应。**

对于具身智能优化，必须区分至少四级随机性：

| 随机性层级 | 对应的问题 |
|---|---|
| 同一策略重复回放 | 测量系统是否稳定 |
| 不同评测 seeds | 冻结策略是否具有稳定表现 |
| 不同训练 seeds | 优化方法是否可以重复产生收益 |
| 不同任务、机器人及环境 | 方法是否具有迁移性 |

一个层级的统计功效不能代替另一层级。

**[文献依据]** Agarwal et al. 的 [Deep Reinforcement Learning at the Edge of the Statistical Precipice](https://proceedings.neurips.cc/paper_files/paper/2021/hash/f514cec81cb148559cf475e7426eed5e-Abstract.html)，NeurIPS 2021，强调少量 RL 训练运行下点估计的不确定性，以及区间估计、稳健汇总统计的重要性。<Cite ref="turn531440search1"/>

这里还必须对 E12 G3 做一处体系层修订：

- **SESOI**：最小具有科学或业务意义的效应。
- **MDE**：当前实验设计能够以指定功效检测到的效应。

两者不能混为一谈。

E12 中的 20 ms 不应仅根据评测噪声标定。噪声决定实验是否有能力识别20 ms，而20 ms 是否值得研究，需要由任务目标与研究问题决定。

另外，MDE 必须用于实验前设计。事后发现实际效应小于 MDE，不能反向证明实验从设计阶段就必然不可检测。

**通用性验收判据：** 任一确认性实验均能声明统计单位、目标效应、错误率、功效、估计方法和停止规则；探索性实验则明确不承担确认性结论。

### D. 假设账本 — UNIVERSAL

假设账本不是 MLflow 的补充日志，而是体系的**科学知识状态管理器**。

真正通用的数据模型应该包含：

\[
\text{Claim}
\leftarrow
\text{Evidence}
\leftarrow
\text{Experiment}
\leftarrow
\text{Hypothesis}
\]

同时记录反证、依赖关系、适用条件及失效传播。

**[仓内已有]** E12 已经提出事实、假设、实测支持结论三种类型分离，以及原始证据失效后沿依赖图传播。<FileCite ref="turn5file1" line_range_start={233} line_range_end={246}/>

这是正确的方向。

**通用性验收判据：** 系统不仅能够回答某个实验取得什么成绩，还能自动回答：某条结论由什么证据支持、反对证据是什么、在哪些条件下成立、证据失效会影响哪些后续研究。

---

## Q3 · 要持续产出可发表结论，还缺什么体系组件？

**裁决：现有组件已经具备科学实验基础设施的雏形，但距离持续产出可发表研究成果，还缺六个结构性组件。**

其中最重要的不是再增加闸门数量，也不是建立配置预测模型，而是建立**因果识别、跨任务验证和对体系自身有效性的评价能力**。

<box border radius="lg" padding={3} gap={3}>
  <title size="md">现有体系能力与研究级缺口</title>
  {#each [{n:"实验准入与证据登记",s:"已有体系件",c:"#0d9488"},{n:"统一任务语义契约",s:"局部具备",c:"#64748b"},{n:"因果机制识别",s:"关键缺口",c:"#d97706"},{n:"分层统计推断",s:"局部具备",c:"#64748b"},{n:"跨任务迁移验证",s:"尚未充分建立",c:"#d97706"},{n:"体系自身效果评价",s:"关键缺口",c:"#d97706"},{n:"独立复现与发表产物",s:"局部具备",c:"#64748b"}] as p}
    <row align="center">
      <box size="9px" radius="full" background={p.c}/>
      <text weight="medium" size="sm">{p.n}</text>
      <spacer/>
      <text size="xs" color={p.c}>{p.s}</text>
    </row>
  {/each}
  <caption>依据两份附件进行成熟度定性判断，不是代码覆盖率或完成率测量。</caption>
</box>

### P0-1 · 统一任务契约与具身语义模型

这是三层架构的共同语言。

每个任务不能只登记名称、奖励及成绩，还应定义：

| 实体 | 应定义的内容 |
|---|---|
| Embodiment | 身体结构、自由度、执行器及物理约束 |
| Environment | 状态转移、接触、随机性、外部扰动 |
| Task | 目标、边界、事件、终止和恢复语义 |
| Policy | 观测、动作、内部状态及控制权限 |
| Optimization | 实际优化目标、算法、代理假设 |
| Evaluation | 评价函数、抽样协议、约束及统计量 |

**已具备的判据：** 不需要阅读某赛事的历史 Markdown，就可以从机器可读的 Task Contract 推导出其评测入口、合法行为、评价函数及适用门禁。

同时应有语义合规测试，而不仅是 JSON schema 校验。

### P0-2 · 因果机制识别组件

现有双层裁决已经提出机制问题，但还没有形成系统化的因果识别方法。

需要能够表达：

<box border radius="lg" padding={3} gap={2}>
  <svg viewBox="0 0 340 188" width="100%">
    {#each [{x:8,y:68,w:84,h:48,n:"干预 I"},{x:128,y:68,w:84,h:48,n:"机制 M"},{x:248,y:68,w:84,h:48,n:"成绩 Y"},{x:113,y:4,w:114,h:39,n:"干扰因素 U"}] as p}
      <rect x={p.x} y={p.y} width={p.w} height={p.h} rx="6" fill="#64748b" fillOpacity=".10" stroke="#64748b"/>
      <text x={p.x+p.w/2} y={p.y+p.h/2+4} fontSize="12" fontWeight="500" textAnchor="middle" fill="currentColor">{p.n}</text>
    {/each}
    <path d="M92 92 H126 M120 88 L126 92 L120 96 M212 92 H246 M240 88 L246 92 L240 96" stroke="#0d9488" strokeWidth="2" fill="none"/>
    <path d="M145 43 L61 67 M170 43 V67 M195 43 L279 67" stroke="#d97706" strokeWidth="1.3" strokeDasharray="4 3" fill="none"/>
    <path d="M50 116 V146 H290 V116" stroke="#64748b" strokeWidth="1.4" fill="none"/>
    <path d="M286 122 L290 116 L294 122" stroke="#64748b" strokeWidth="1.4" fill="none"/>
    <text x="170" y="160" fontSize="11" textAnchor="middle" fill="currentColor">可能存在不经过 M 的直接或替代收益路径</text>
    <text x="170" y="178" fontSize="10" textAnchor="middle" fill="#0d9488">研究目标：识别路径，而不只是测量终点</text>
  </svg>
</box>

组件需要支持竞争性机制假设、受控干预、反事实重放、sham 对照、正负对照以及替代解释登记。

**已具备的判据：** 一条机制性结论至少能明确其识别假设、预期可观测差异、实际干预证据、尚未排除的替代解释及适用域。

例如，E12 的 T2 有效证明了特定扰动搜索范围内没有找到持续加速解，但不能单独证明所有更快状态均不可达，也不能证明奖励路线全部无效。

同样，扰动确实改变状态的正对照，不等于搜索对所有候选机制都有充分检出能力。

这是体系从经验诊断走向因果研究必须跨过的一关。

### P0-3 · 分层统计推断组件

现有配对 bootstrap 是正确的任务级统计工具，但尚不能承担全部研究推断。

| 要研究的结论 | 对应实验单位 |
|---|---|
| 某个策略是否更好 | 评测 episode / seed |
| 某种优化方法是否更好 | 独立训练 run |
| 某种机制是否普遍存在 | 独立任务与机制实例 |
| 整套框架是否更高效 | 独立研究过程或研究任务 |

**已具备的判据：** 每条统计结论都能声明它的目标估计量、独立实验单位、层级依赖结构、样本量依据和推断范围，系统能够拒绝把32个评测 seeds 当作32次独立训练的错误分析。

不要求所有研究采用同一统计检验，而要求选择与研究主张匹配的检验。

### P1-1 · 跨任务迁移验证组件

这是区分「Sprint 方法」和「具身智能优化框架」的决定性环节。

我建议将证据范围分成四级：

<box border radius="lg" padding={3} gap={2}>
  {#each [{n:"T0",t:"任务内验证",d:"同一赛事、独立训练与评测",c:"#64748b"},{n:"T1",t:"同类任务迁移",d:"共享控制机制，不同目标或奖励",c:"#2563eb"},{n:"T2",t:"异类任务迁移",d:"竞速、平衡、对抗等不同问题结构",c:"#0d9488"},{n:"T3",t:"跨具身系统迁移",d:"不同机器人、仿真器或真实环境",c:"#7c3aed"}] as p,i}
    <row align="center" gap={3}>
      <box size="42px" background={p.c} radius="md" align="center" justify="center">
        <text color="#ffffff" weight="medium">{p.n}</text>
      </box>
      <box flex={1} gap={1}>
        **{p.t}**
        <caption>{p.d}</caption>
      </box>
    </row>
    {#if i<3}
      <box padding={{left:"18px"}}>
        <icon name="arrow-down" color="secondary"/>
      </box>
    {/if}
  {/each}
</box>

**[仓内实测]** 已有跨任务配置核查发现同构缺陷与异构缺陷。这支持抽象通用协议，但不等同于框架已经通过跨任务效果验证。

**已具备的判据：** 在没有参与框架设计的新任务上，冻结通用协议，仅实例化任务契约，验证它是否仍能发现真实缺陷、拒绝错误实验并产生有效知识。

注意，不要求某个具体修法在所有任务上都有效。通用框架的价值可能恰恰在于正确识别不同任务需要不同修法。

### P1-2 · 体系自身的效果评价组件

这是我认为最容易被忽略、但对发表最重要的一项。

如果研究对象是具身智能优化体系，那么**体系本身也必须成为被实验研究的对象**。

不能只用通过该体系训练出的几个冠军策略来证明框架有效。

| 体系评价指标 | 回答的问题 |
|---|---|
| 无效实验率 | 是否减少了注定无法回答研究问题的实验？ |
| 达到同等性能的计算成本 | 是否提高了优化效率？ |
| 预算—性能曲线 | 是否比现有调参流程更快获得有效策略？ |
| 错误结论率 | 是否减少了错误归因及虚假放行？ |
| 机制识别率 | 是否提高了假设的正确区分能力？ |
| 跨任务预测准确率 | 已获得的知识是否能指导新任务？ |

这里的对照对象应包括常规经验调参、固定预算随机搜索、常规消融研究等，而不是一个刻意弱化的基线。

框架执行所耗费的代理推理、CPU、人工时间和验证成本也必须纳入预算，否则可能只是把训练成本转移到了分析环节。

**已具备的判据：** 可以在预注册、等资源约束的条件下比较「使用框架」与「不使用框架」的研究效率，并通过独立任务验证。

**这是未来能否发表一篇关于优化体系本身的论文，而不是若干 DuckBench 实验报告的关键。**

### P1-3 · 独立复现与发表产物组件

知识库实体数量、测试数量以及 digest 校验通过都属于必要的工程证据，但不能自动构成独立复现。

需要形成可独立交付的 Research Artifact：

- 固定版本的研究协议、代码、配置与环境。
- 可复算的原始轨迹、评测结果和统计脚本。
- 全部相关实验，包括失败、阴性及不可判定结果。
- 从原始产物自动生成论文图表的程序。
- 独立运行及外部复核记录。

**[行业标准]** ACM 的 [Artifact Review and Badging Policy](https://www.acm.org/publications/policies/artifact-review-and-badging-current) 将产物可获得性、产物评估和研究结果验证分开处理。这与当前需要区分的「仓内自检通过」和「外部独立复现」一致。<Cite refs={["turn531440search21","turn531440search22"]}/>

**已具备的判据：** 研究者之外的人员能够从冻结交付包重建核心表格和结论；若主张方法具有可重复训练收益，则还需要重新训练验证，而不只是重算既有日志。

---

## Q4 · 比赛优化与科学研究之间的本质冲突是什么？

**两者最大的冲突不是优化目标不同，而是对选择偏差的态度不同。**

比赛允许充分利用选择机制，研究则必须测量并控制选择机制带来的偏差。

### 4.1 两种目标的数学区别

假设将所有训练运行及其 checkpoint 纳入候选策略集合。

比赛关注的是：

\[
\pi^*=\arg\max_{\pi\in\mathcal P_B}J(\pi)
\]

其中 \(\mathcal P_B\) 是资源预算 \(B\) 内产生的候选策略集合。

研究关注的通常是优化方法之间的差异：

\[
\Delta_{\mathcal A}
=
\mathbb E[J(\mathcal A_1)]
-
\mathbb E[J(\mathcal A_0)]
\]

这里统一将任务目标转换为越大越好。

一个方法能够偶然产生非常优秀的策略，不意味着它在相同资源约束下平均表现更优；一个平均表现更优的方法，也不一定产生全场最好的单个策略。

<card gap={2}>
  <title size="md">两种目标可能产生相反的选择</title>
  <svg viewBox="0 0 340 221" width="100%">
    <path d="M25 172 H323" stroke="currentColor" strokeOpacity=".5"/>
    <path d="M30 170 C60 168 88 139 112 109 C138 78 170 62 198 84 C234 112 254 145 281 165 C291 169 308 170 320 170" stroke="#64748b" fill="#64748b" fillOpacity=".12" strokeWidth="2"/>
    <path d="M30 170 H85 C104 168 126 157 144 106 C156 65 165 40 182 40 C199 40 208 65 220 106 C238 157 260 168 279 170 H320" stroke="#0d9488" fill="#0d9488" fillOpacity=".10" strokeWidth="2"/>
    <path d="M166 70 V173" stroke="#64748b" strokeDasharray="4 3"/>
    <path d="M182 40 V173" stroke="#0d9488" strokeDasharray="4 3"/>
    <path d="M292 121 V167" stroke="#64748b" strokeDasharray="3 2"/>
    <circle cx="292" cy="168" r="4.5" fill="#64748b"/>
    <text x="289" y="99" fontSize="10" textAnchor="middle" fill="currentColor">A 的极佳候选</text>
    <text x="289" y="112" fontSize="10" textAnchor="middle" fill="currentColor">可能优于 B</text>
    <text x="30" y="191" fontSize="10" fill="currentColor">低性能</text>
    <text x="320" y="191" fontSize="10" textAnchor="end" fill="currentColor">高性能</text>
    <text x="175" y="215" fontSize="11" textAnchor="middle" fill="currentColor">独立训练产出的策略表现</text>
  </svg>
  <row wrap="wrap" gap={4}>
    <row gap={1}><box size="10px" background="#64748b" radius="sm"/><caption>方法 A：波动大，可能产生极佳结果</caption></row>
    <row gap={1}><box size="10px" background="#0d9488" radius="sm"/><caption>方法 B：平均更好、更加稳定</caption></row>
  </row>
  <caption>概念示意，非仓内实测。竞赛与研究可能分别选择 A 和 B。</caption>
</card>

### 4.2 实验设计上的六项冲突

| 维度 | 比赛优化 | 科学研究 |
|---|---|---|
| 核心对象 | 最好的策略实例 | 可重复的方法或机制 |
| Checkpoint 选择 | 在允许范围内尽量选优 | 选择规则预先冻结，隔离确认集 |
| 训练随机性 | 可以利用有利随机结果 | 必须估计随机性带来的影响 |
| 实验停止 | 达到目标即可停止 | 按预定停止规则推断 |
| 失败记录 | 主要服务下一次竞争 | 属于完整科学证据 |
| 成功标准 | 合法成绩超过竞争者 | 结论经得起复现、反驳与迁移检验 |

但两者并非必然冲突。

如果研究问题本身就是「固定预算下哪一种方法更善于找到最优策略」，那么 best-of-N 可以合法成为研究目标。条件是所有方法使用相同搜索预算、选择协议与独立重复次数，并将整个搜索过程作为实验单位。

### 4.3 一个实验、两条证据链

我建议采用 **Dual-Purpose Experiment Protocol（双用途实验协议）**。

<box border radius="xl" padding={3} gap={3}>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    <title size="md">共同实验合同</title>
    <caption>任务语义 · 机制假设 · 对照 · 资源预算 · 预注册判据</caption>
  </box>
  <row justify="center"><icon name="arrow-down" color="secondary"/></row>
  <box border radius="md" padding={3} align="center">
    **受控实验执行**
    <caption>保留所有训练 runs、checkpoints、轨迹与评测结果</caption>
  </box>
  <svg viewBox="0 0 320 36" width="100%">
    <path d="M160 0 V10 H80 V32 M160 10 H240 V32 M76 27 L80 32 L84 27 M236 27 L240 32 L244 27" stroke="currentColor" strokeOpacity=".55" fill="none" strokeWidth="1.4"/>
  </svg>
  <grid columns={2} gap={2}>
    <grid-item>
      <box background="#163b50" theme="dark" radius="md" padding={3} gap={2}>
        <text color="#93c5fd" size="xs" weight="medium">TRACK A</text>
        <title size="lg" color="#ffffff">比赛证据链</title>
        <divider color="#52758a"/>
        <text color="#dbeafe" size="sm">按赛事目标选取最佳候选</text>
        <text color="#dbeafe" size="sm">冻结策略、独立确认</text>
        <text color="#dbeafe" size="sm">官方评价与合法提交</text>
        <divider color="#52758a"/>
        <text color="#93c5fd" size="xs">交付：最佳策略资产</text>
      </box>
    </grid-item>
    <grid-item>
      <box background="#16403b" theme="dark" radius="md" padding={3} gap={2}>
        <text color="#99f6e4" size="xs" weight="medium">TRACK B</text>
        <title size="lg" color="#ffffff">研究证据链</title>
        <divider color="#40786e"/>
        <text color="#ccfbf1" size="sm">完整样本与受控对照</text>
        <text color="#ccfbf1" size="sm">机制响应、效应与不确定性</text>
        <text color="#ccfbf1" size="sm">复现及适用域验证</text>
        <divider color="#40786e"/>
        <text color="#99f6e4" size="xs">交付：可证伪研究结论</text>
      </box>
    </grid-item>
  </grid>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <text weight="medium" textAlign="center">Policy Asset</text>
      <caption>积累更好的智能体</caption>
    </grid-item>
    <grid-item>
      <text weight="medium" textAlign="center">Knowledge Asset</text>
      <caption>积累更好的优化方法</caption>
    </grid-item>
  </grid>
</box>

### 4.4 通用实验模板

以下是体系层模板，不是某个具体赛事的训练计划，也不指定训练投入。

| 实验字段 | 定义 |
|---|---|
| `research_question` | 要识别的机制或方法差异 |
| `task_contract` | 环境、计分、合法行为及约束 |
| `hypotheses` | 主假设与竞争性替代解释 |
| `intervention` | 唯一改变的实验因子或原子干预合同 |
| `control` | 对照组、冻结变量与共享初始条件 |
| `resource_contract` | 训练、评估、搜索及人工成本 |
| `experimental_units` | 独立训练、评测、任务层级 |
| `sample_design` | 配对、随机化、样本量及功效 |
| `mechanism_endpoint` | 机制成功与否的直接观测量 |
| `performance_endpoint` | 预先冻结的任务评价指标 |
| `selection_protocol` | 候选策略和 checkpoint 选择规则 |
| `confirmation_protocol` | 与选择阶段独立的确认评价 |
| `research_analysis` | 全部受控样本的统计分析及停止规则 |
| `applicability_domain` | 结论允许外推的条件 |
| `artifact_manifest` | 可复算产物与证据溯源 |

它最终产生两个相互独立的裁决：

| 比赛结果 | 研究结果 | 资产价值 |
|---|---|---|
| 成功 | 成功 | 获得更强策略及可信机制认识 |
| 成功 | 不确定 | 获得策略资产，但不宣称方法普遍有效 |
| 失败 | 成功 | 没有更强策略，但获得有价值的否证或机制认识 |
| 失败 | 不确定 | 既无性能收益，也未解决研究问题 |

需要强调，研究成功不是仅仅把失败实验登记进知识库。一个可发表的阴性结果同样需要充分的检验能力、真实干预、可信对照和明确的否证范围。

**[我的推断]** 双用途实验协议最重要的价值，是让比赛和研究共享昂贵的实验过程，但不共享未经区分的成功判据。

---

## Q5 · 这个体系的核心命题是什么？

如果只能用一句话，我会这样定义：

> **在有限计算资源、具身物理约束与明确任务目标下，通过可证伪的机制假设、有效的策略干预和可复现的分层证据，持续提高智能体的行为能力及其优化过程的研究效率。**

这句话包含两个被优化的对象。

<box border radius="lg" padding={4} gap={3}>
  <caption>FIRST-ORDER OPTIMIZATION</caption>
  <title size="xl">一阶优化：让智能体变强</title>
  <math block value="\\max_{\\pi}\\ J_{\\mathcal T}(\\pi)"/>
  <caption>成功证据：可信、合法、独立确认的任务性能改善。</caption>
  <divider/>
  <caption>SECOND-ORDER OPTIMIZATION</caption>
  <title size="xl">二阶优化：让优化过程本身变强</title>
  <math block value="\\max_{\\mathcal F}\\ \\mathbb E[U_{\\mathrm{performance}}+\\eta U_{\\mathrm{knowledge}}]\\quad\\text{s.t. }C(\\mathcal F)\\leq B"/>
  <caption>成功证据：固定资源约束下，更高的性能发现效率、更可靠的机制认识和更强的跨任务适用性。</caption>
</box>

这里的效用函数及权重 \(\eta\) 只是我的体系形式化建议，尚不是仓内已经建立或验证的数学模型。实际研究也可以采用多目标优化，而不是强行把性能与知识价值合并成一个数值。

**这正是我认可你们提升研究层级的根本原因：你们不再只是优化一个智能体，而是在研究如何更有效、更可靠地优化智能体。**

但必须守住证据边界：目前两份附件支持体系架构、研究协议和若干失败模式的初步归纳；尚不支持整套框架已经提高研究效率、实现跨具身迁移或具备普遍有效性。本文完成的是体系层设计与方法论评审，不是独立代码复算，也不构成任何新增实验预算或战略授权。