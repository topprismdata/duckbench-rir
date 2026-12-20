# DuckBench Sumo · H-E 第 3 轮实现评审裁决

<card gap={3}>
  <row align="center">
    <badge color="warning">NEEDS_REVISION</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R3</caption>
  </row>
  <title size="xl">实验设计维持批准，实现门暂不通过</title>
  <grid columns={3}>
    <grid-item>
      <caption>已关闭</caption>
      <title size="2xl" color="success">1/8</title>
    </grid-item>
    <grid-item>
      <caption>部分满足</caption>
      <title size="2xl" color="warning">6/8</title>
    </grid-item>
    <grid-item>
      <caption>未关闭</caption>
      <title size="2xl" color="danger">1/8</title>
    </grid-item>
  </grid>
  <box direction="row" height={9} radius="full" clip gap={0}>
    <box background="#31966C" width="12.5%"/>
    <box background="#D5A047" width="75%"/>
    <box background="#C35C54" width="12.5%"/>
  </box>
  <divider/>
  <row>
    <text>R2 文档门</text>
    <spacer/>
    <text color="success" weight="medium">PASSED · 保持</text>
  </row>
  <row>
    <text>H-E / Route A2</text>
    <spacer/>
    <text color="success" weight="medium">APPROVED</text>
  </row>
  <row>
    <text>Raw push.vx=0 设计差异</text>
    <spacer/>
    <text color="success" weight="medium">ACCEPTED</text>
  </row>
  <row>
    <text>实现门</text>
    <spacer/>
    **NOT_PASSED**
  </row>
  <row>
    <text>自动提交实现</text>
    <spacer/>
    **NOT_VERIFIED**
  </row>
  <row>
    <text>正式训练</text>
    <spacer/>
    **NOT_AUTHORIZED**
  </row>
</card>

**本轮发现不要求推翻实验，也不要求增加训练臂。** `push.vx=0` 是一个重要的实验语义发现，但它本身不是拒绝 Route A2 的理由。

本次不通过的主要原因是实现证据不足以支撑实现级批准，而且提交材料内部存在三处可以直接识别的矛盾：`find` 指令语义、九节点覆盖以及 seed checker 输出。

本次评审基于你提供的全文与摘录进行独立静态审查，包括 16 文件哈希登记表。我没有直接取得对应的 16 个文件原件，也没有运行仓库代码。因此，不会把提交方报告的测试通过数当作独立执行通过数。

---

## 一、P1-R3-01 至 P1-R3-08 逐项裁决

| 编号 | 审查对象 | 裁决 | 主要原因 |
|---|---|---|---|
| P1-R3-01 | Raw command 语义 | <badge color="warning">PARTIAL</badge> | push 差异接受；find 与已提交程序矛盾，缺实际指令 trace |
| P1-R3-02 | 配置差异 | <badge color="warning">PARTIAL</badge> | 提供了属性级摘要，未提供配置原件及完整 diff |
| P1-R3-03 | 评分器 | <badge color="warning">PARTIAL</badge> | 计分合同接受，缺源码和逐例执行证据 |
| P1-R3-04 | 官方 invalid | <badge color="success">CLOSED</badge> | 判定器合同引述支持双方零分，保留保守 provisional 策略 |
| P1-R3-05 | Δd 诊断 | <badge color="warning">PARTIAL</badge> | 缺双向边界数值断言、配对统计及异常传播证据 |
| P1-R3-06 | launch 与冻结 | <badge color="warning">PARTIAL</badge> | 未提供 launch.sh、实际 dry-run 输出及 run_record |
| P1-R3-07 | SMOKE-01 合规 | <badge color="warning">PARTIAL</badge> | 时间、后端及 TS 配置报告合理；九节点覆盖证据不成立 |
| P1-R3-08 | FINAL 与自动提交 | <badge color="danger">NOT_CLOSED</badge> | 正向准入设计正确，但无实际实现及调用链可审查 |

PARTIAL 在实现门准入语义中等同于 NOT_CLOSED，不视为半个通过条件。

---

## 二、特别裁决：push.vx=0 是否动摇 H-E？

### 2.1 正式结论：不推翻 A2，但改变机制解释的边界

根据你提供的 `Actor.feed()` 代码摘录，raw move 具有独立的 command 基块，stock walk 的 params 继承并不适用于 raw 路径。

因此，现有程序在 push 节点形成了下列差异：

<card gap={3}>
  <title>同一程序在两种宿主下的有效指令</title>
  <svg viewBox="0 0 340 284" width="100%">
    <rect x="65" y="4" width="210" height="49" rx="8" fill="#8A94A5" fillOpacity=".12" stroke="#8A94A5"/>
    <text x="170" y="23" fontSize="11.5" textAnchor="middle" fill="currentColor" fontWeight="600">相同 push 程序</text>
    <text x="170" y="40" fontSize="10.5" textAnchor="middle" fill="currentColor">params.vx=0.19；feed 仅 wz</text>
    <path d="M170 53 V68 H83 V83 M170 68 H257 V83" fill="none" stroke="#9299A5" strokeWidth="1.5"/>
    <path d="M79 78 L83 84 L87 78 M253 78 L257 84 L261 78" fill="none" stroke="#9299A5" strokeWidth="1.5"/>
    <rect x="5" y="86" width="156" height="66" rx="8" fill="#477FC1" fillOpacity=".09" stroke="#477FC1"/>
    <text x="83" y="104" fontSize="11" textAnchor="middle" fill="#477FC1" fontWeight="600">CTRL · walk-stand</text>
    <text x="83" y="122" fontSize="10.5" textAnchor="middle" fill="currentColor">读取 skill params</text>
    <text x="83" y="139" fontSize="10.5" textAnchor="middle" fill="currentColor">再应用 feed</text>
    <rect x="179" y="86" width="156" height="66" rx="8" fill="#25966E" fillOpacity=".09" stroke="#25966E"/>
    <text x="257" y="104" fontSize="11" textAnchor="middle" fill="#25966E" fontWeight="600">R1 · raw</text>
    <text x="257" y="122" fontSize="10.5" textAnchor="middle" fill="currentColor">读取 move.command</text>
    <text x="257" y="139" fontSize="10.5" textAnchor="middle" fill="currentColor">再应用 feed</text>
    <path d="M83 152 V170 M257 152 V170" stroke="#9299A5" strokeWidth="1.5"/>
    <path d="M79 165 L83 171 L87 165 M253 165 L257 171 L261 165" stroke="#9299A5" fill="none" strokeWidth="1.5"/>
    <rect x="5" y="173" width="156" height="59" rx="8" fill="#477FC1" fillOpacity=".1" stroke="#477FC1"/>
    <text x="83" y="196" fontSize="17" fontWeight="600" textAnchor="middle" fill="#477FC1">vx = 0.19</text>
    <text x="83" y="217" fontSize="10.5" textAnchor="middle" fill="currentColor">wz = clamp(2·ob)</text>
    <rect x="179" y="173" width="156" height="59" rx="8" fill="#25966E" fillOpacity=".1" stroke="#25966E"/>
    <text x="257" y="196" fontSize="17" fontWeight="600" textAnchor="middle" fill="#25966E">vx = 0</text>
    <text x="257" y="217" fontSize="10.5" textAnchor="middle" fill="currentColor">wz = clamp(2·ob)</text>
    <path d="M83 232 V245 H257 V232" fill="none" stroke="#9299A5" strokeWidth="1.3"/>
    <text x="170" y="262" fontSize="11" fontWeight="600" textAnchor="middle" fill="currentColor">相同配置源，不同有效指令语义</text>
    <text x="170" y="278" fontSize="10" textAnchor="middle" fill="currentColor">属于完整宿主配方差异</text>
  </svg>
  <caption>依据提交的源码摘录推导；尚未通过实际运行时 trace 独立确认。</caption>
</card>

R2 已经明确批准的估计对象是固定墙钟下的**完整宿主训练配方差异**，而不是其他所有物理及策略输入均相同条件下的单一能力差异。

因此该发现与 A2 兼容。

不过，我不完全接受“这恰好证明了 H-E 所需要的自由度”这一解释。它说明 raw 策略没有接收到该槽位的显式前进指令，却不能证明策略一定学到了主动发力、低姿态或更好的接触步态。

尤其注意：

\[
v_{x,\mathrm{command}}=0
\quad\not\Rightarrow\quad
v_{x,\mathrm{physical}}=0
\]

也不意味着：

\[
v_{x,\mathrm{command}}=0
\quad\Rightarrow\quad
\text{接触控制能力提高}
\]

真实行为需要通过策略动作和轨迹结果进行判断。

### 2.2 本轮允许和禁止的研究结论

| 结论 | 是否允许 |
|---|---|
| 当前完整 raw 配方在冻结面板上优于 walk-stand 配方 | 允许，须满足 IMPROVED |
| 在当前预算下，raw 配方具有工程部署价值 | 允许，须通过部署门 |
| raw 配方在 push 阶段没有显式 vx 前进指令 | 运行时核验后允许 |
| raw 的姿态与发力自由度是成绩改善的原因 | 不允许，仅凭本实验无法识别 |
| raw 在相同有效前进指令下优于 walk-stand | 不允许 |
| raw 失败证明接触步态路线无效 | 不允许 |

**维持当前两臂，不增加显式 vx 对照，不修改 push.feed，不要求重做 R2。**

若未来需要隔离“原始宿主自由度”和“指令差异”两个效应，可以另行预注册等指令语义的实验，但不属于本轮。

---

## 三、P1-R3-01 的实际阻断：find 指令矛盾

这是本次实现审查中最明确的一项材料内反例。

R2c 提供的 `export_check.json` 中，find 节点为：

```json
{
  "params": {
    "vx": 0,
    "wz": 0.6,
    "head_pitch": 0.5
  },
  "feed": {
    "vx": "0",
    "wz": "choose(ob < 0, -0.6, 0.6)"
  }
}
```

但本轮 `raw_command_trace.md` 声明：

> find 全零（params 不进 raw 命令，无 feed）。

两者不能同时成立于同一份程序、同一编译产物和相同运行时语义。

按照你本轮提交的 `Actor.feed()` 逻辑，如果 R2c 的程序定义仍然有效，结果应当是：

| ob 输入 | effective vx | effective wz |
|---:|---:|---:|
| −0.8 | 0 | −0.6 |
| −0.1 | 0 | −0.6 |
| 0 | 0 | +0.6 |
| +0.1 | 0 | +0.6 |
| +0.8 | 0 | +0.6 |

而不是全零。

该差异直接影响失去目标后的搜索行为，进而影响接触恢复、重新定位、回中及 timeout 结果，不能作为普通文字笔误直接放行。

### R3b 最小关闭条件

请提供以下五层的对应关系：

```text
源 PROGRAM
  → program.plain.json
  → node-moves.json / 实际导出映射
  → submission 使用的 program.json
  → runtime effective command
```

同一层次的文件使用完整 SHA-256 标明身份；不同编译阶段不要求文件哈希相同，但必须能够说明对应关系。

补交真实无梯度 trace，至少覆盖 home、face、push、find 四个节点，包含节点切换前后与连续 tick。记录应包含：

```text
tick
previous_node
active_node
ob / cb
command_base
feed_values
effective_command
policy_command_observation
```

若查明仅为 trace 文档错误，修正文档即可。若两个阶段存在 feed 丢失，则需要定位编译、导出或加载环节的问题。

**不允许通过直接修改程序来掩盖这个差异。**

---

## 四、配置、评分器与 Δd 实现审查

### 4.1 P1-R3-02：配置 diff

提交摘要支持“CTRL 和 R1 仅 HOST 不同”的判断，但还不足以形成实现级证明。

当前有两项具体缺口：

第一，配置摘要仅为末尾 14 行，且 TS_EVAL 内容被列宽截断。无法确定所有配置项的实际值，也无法确定比较器是否遗漏嵌套配置、导入默认值或运行时覆盖。

第二，16 文件哈希登记表并未包含以下正式配置原件：

```text
configs/sumo/board_aligned.py
configs/sumo/raw_host.py
configs/sumo/raw_host_smoke.py
```

提供的只是 SHA-256 前 16 位。

R3b 只需要补交三个配置原件、完整 unified diff、属性比较脚本与未截断的解析结果。无需重写配置系统。

### 4.2 P1-R3-03：评分套件

当前控制记录存在计数标签不一致。

| 套件 | 标题声明 | 输出数字 |
|---|---:|---:|
| score_panel | 29 | 30 |
| final_task_guard | 18 | 18 |
| admission/delta-d | 17 | 18 |
| 合计 | 64 | 66 |

这并不能证明某个测试失败，但不能由此独立确认 66 项测试均执行了有效断言。

尤其是以下传播链必须查到实现：

```text
official_invalid
    → panel.PROVISIONAL
    → checkpoint 非绿
    → arm 不可选
    → FINAL 不可放行
    → submit_allowed = false
```

R3b 补交评分器、测试源码和逐例结果即可。要求每个测试有唯一 case ID、预期结果、实际结果及执行退出码。

### 4.3 P1-R3-04：官方 invalid 语义正式关闭

你提交的 `metrics.py` 引述中，三个位置对于 invalid 的描述相互一致：

- 无胜者。
- 双方均为零分。
- 正式 reason 为 invalid。

满足上一轮提出的“真实样例或官方评分合同”二选一的文档证据要求。

**本项 CLOSED，不再要求为了形成真实样例而主动制造官方模拟失稳。**

但由于未直接核阅对应版本的完整判定器及 TS 输出适配器，保留含 invalid 面板不得 final-green 的工程保守约束。该保守约束无需等待服务器实际出现 invalid 才能进行正常的无 invalid 面板评估。

### 4.4 P1-R3-05：Δd 不能只检查计数器是否存在

现有 d1–d5 的覆盖方向正确，但“3cm band 双向计数器存在”不是数值正确性验证。

建议直接采用以下离线合成已知答案，不接触任何正式种子。

定义：

\[
dd=d_{\mathrm{self}}-d_{\mathrm{opp}}
\]

负值表示本方离中心更近。

| 案例 | base dd | cand dd | 预期变化 |
|---|---:|---:|---|
| D06 | +0.050 | +0.010 | 负→平 |
| D07 | +0.010 | −0.050 | 平→胜 |
| D08 | +0.050 | −0.050 | 负→胜 |
| D09 | −0.050 | +0.050 | 胜→负 |
| D10 | −0.030 | +0.030 | 平→平 |
| D11 | +0.030 | +0.031 | 平→负 |
| D12 | −0.030 | −0.031 | 平→胜 |

边界测试须考虑实际轨迹浮点表示与冻结容差，不得把 JSON 十进制字面量与二进制轨迹视为天然精确相等。

另外增加一个针对配对统计的已知答案：

```text
base = [0.00, 0.10, 0.11]
cand = [0.09, 0.10, 0.01]

paired_diff = [+0.09, 0.00, -0.10]
```

正确结果：

\[
\operatorname{median}(cand-base)=0
\]

错误的边际中位数相减则为：

\[
\operatorname{median}(cand)-\operatorname{median}(base)
=-0.01
\]

可将三组样本各复制四次并赋予不同合成键，形成 12 对完整输入，以满足正式最低配对数。

坏 magic 抛 `ValueError` 在底层解码器中可以接受，但上层诊断入口必须转换为 `NOT_EVALUABLE`，不能崩溃、自动补零或反向污染 G5。

---

## 五、P1-R3-06：启动时序与 seed 防泄漏

### 5.1 当前 seed checker 的输出仍然错误

本轮原始控制结果仍为：

```text
EXCLUDED covers 96 conservative-exposed seeds;
all pools disjoint from roster unions
```

根据此前已经冻结的 seed 合同：

<card gap={3}>
  <title>冻结种子池与历史暴露关系</title>
  <svg viewBox="0 0 340 205" width="100%">
    {#each [[8,71,"EXCLUDED","#9299A5"],[100,131,"DEV","#D39A36"],[132,167,"SELECTION","#477FC1"],[232,263,"FINAL","#31966C"]] as a,i}
      <text x="3" y={20+i*40} fontSize="10" fill="currentColor" fontWeight="500">{a[2]}</text>
      <rect x="91" y={8+i*40} width="242" height="15" rx="3" fill="#9099A5" fillOpacity=".1"/>
      <rect x={91+a[0]*.91} y={8+i*40} width={(a[1]-a[0]+1)*.91} height="15" rx="3" fill={a[3]}/>
      <text x={91+(a[0]+a[1]+1)*.455} y={35+i*40} fontSize="9.5" fill="currentColor" textAnchor="middle">{`${a[0]}–${a[1]}`}</text>
    {/each}
    <line x1="91" y1="171" x2="333" y2="171" stroke="#9299A5" strokeWidth=".8"/>
    {#each [0,50,100,150,200,263] as x}
      <line x1={91+x*.91} x2={91+x*.91} y1="171" y2="176" stroke="#9299A5"/>
      <text x={91+x*.91} y="189" textAnchor="middle" fontSize="9" fill="currentColor">{x}</text>
    {/each}
  </svg>
  <row>
    <text color="secondary">EXCLUDED 实际大小</text>
    <spacer/>
    **64**
  </row>
  <row>
    <text color="secondary">DEV 已暴露</text>
    <spacer/>
    **32**
  </row>
  <row>
    <text color="secondary">此前登记的保守暴露并集</text>
    <spacer/>
    **96**
  </row>
  <row>
    <text color="secondary">SELECTION / FINAL 与登记暴露集合交集</text>
    <spacer/>
    <text color="success" weight="medium">应为 0 / 0</text>
  </row>
</card>

`8–71` 含首尾只有 64 个整数，不可能覆盖 96 个不同种子。DEV 本身也已经暴露，因此“all pools disjoint from roster unions”不成立。

这项问题在 R2b 已指出，当前实际运行报告中依然存在。因此不能再仅视为未来修正文案的建议。

R3b 必须从真实集合动态产出计数和交集，并验证：

```python
assert len(EXCLUDED) == 64
assert len(DEV) == 32
assert len(SELECTION) == 36
assert len(FINAL) == 32

assert not (SELECTION & exposed)
assert not (FINAL & exposed)
assert not (SELECTION & FINAL)
```

历史暴露、跨挑战披露以及 SMOKE-01 的实际暴露应按各自定义登记，不允许为了保持历史数字 96 而漏记新增暴露，也不应错误地将所有这些集合都命名为 EXCLUDED。

### 5.2 launch.sh 尚未完成实现核验

目前未提供：

| 必要证据 | 当前可见状态 |
|---|---|
| launch.sh 全文 | 仅哈希 |
| dry-run 原始输出 | 文字转述 |
| run_record.json 实例 | 未提供 |
| 首进程启动前落盘逻辑 | 文字转述 |
| MLX 回退检测实现 | 合同声明 |
| 正式运行防重复启动 | 未见实现 |

特别强调，`fixed_environment.backend_fallback_verdict` 是配置声明，不等于执行程序已经有后端漂移检测能力。

R3b 请证明启动前记录完整 SHA-256，而非仅前 16 位，并确认启动进程实际读取的是被冻结的配置。

无需真正启动训练；使用 dry-run 或离线模拟进程即可核验控制流程。

---

## 六、SMOKE-01 合规补证

### 6.1 训练时间：接受合理性说明

<card gap={2}>
  <title>SMOKE-01 报告计时拆分</title>
  <title size="2xl" tabularNums={true}>164.0 s</title>
  <box direction="row" height={27} radius="md" clip gap={0}>
    <box background="#8199BD" width="51.768%" align="center" justify="center"><text color="#ffffff" size="xs" weight="medium">84.9 s</text></box>
    <box background="#31966C" width="37.927%" align="center" justify="center"><text color="#ffffff" size="xs" weight="medium">62.2 s</text></box>
    <box background="#A9B0BA" width="10.305%"/>
  </box>
  {#each [["初始化 / JIT","84.9 s","#8199BD"],["训练窗","62.2 s","#31966C"],["尚未分项说明的其余耗时","16.9 s","#A9B0BA"]] as a}
    <row align="center">
      <box size="10px" radius="sm" background={a[2]}/>
      <text size="sm">{a[0]}</text>
      <spacer/>
      <text size="sm" weight="medium" tabularNums={true}>{a[1]}</text>
    </row>
  {/each}
</card>

实际平均训练吞吐量约为：

\[
286720/62.2=4609.65\ \mathrm{steps/s}
\]

与此前报告的中位数 4724 SPS 相容。

`--minutes 1`、`stopped_by=minutes`、62.2 秒训练窗可能反映迭代边界造成的停止延迟。目前没有证据表明存在额外授权外训练。

我接受这一合理性解释，不要求重训，也不要求将 164 秒全部计为训练时间。余下 16.9 秒作为未分项开销登记即可。

### 6.2 节点覆盖：九节点声明仍不成立

当前 compliance 原文为：

```text
open/settle/home/face/push/find each entered 8/8,
spins '2 more'
```

这最多明确支持六个具名节点以及两个额外节点。

\[
6+2=8\neq9
\]

没有 recover 的具名访问次数，也没有证据确认“2 more”的精确身份。

这里不需要为了追求九节点覆盖重新训练。可选择提交已有原始访问表，或者诚实将未观察节点登记为 `NOT_OBSERVED`，通过无梯度合成状态单独检查 recover 的路由与兼容性。

### 6.3 暂缓删除冒烟 checkpoint

建议在 R3b 完成前保留隔离的冒烟工件，原因是仍需使用现有模型确认 find 与 push 的实际命令。

保持只读、禁止 warm start、禁止部署、禁止进入候选选择。完成运行时核验后，再按既定隔离计划处置并保留哈希记录。

SMOKE-01 的训练额度仍为零。

---

## 七、特别裁决：自动提交是否满足正向准入？

**设计意图满足，实际实现尚不能批准。**

你描述的 `submit_allowed` 与 R2c 正向准入原则一致。但是，本次只提供了函数行为摘要和测试通过计数，并没有提供 `final_task_guard.py` 函数实现、实际提交调用点或状态读取逻辑。

即使纯函数本身完全正确，也有可能发生以下问题：

<card gap={2}>
  <title>不可逆提交必须覆盖的完整路径</title>
  <svg viewBox="0 0 340 305" width="100%">
    {#each [{y:6,t:"Owner 授权 + R5 授权",s:"来源身份、适用范围、有效性"},{y:66,t:"冻结选臂及导出身份",s:"候选、基线、程序、完整 SHA-256"},{y:126,t:"FINAL 原始任务与结果",s:"完整键集合、单次消费、全门通过"},{y:186,t:"submit_allowed()",s:"严格类型、拒绝缺失、拒绝非绿"},{y:246,t:"实际提交入口",s:"提交前重新核对文件与授权状态"}] as a,i}
      <rect x="12" y={a.y} width="257" height="45" rx="7" fill={i===3?"#31966C":"#8494A9"} fillOpacity=".1" stroke={i===3?"#31966C":"#8494A9"}/>
      <text x="140.5" y={a.y+18} fontSize="11.5" fontWeight="600" fill="currentColor" textAnchor="middle">{a.t}</text>
      <text x="140.5" y={a.y+33} fontSize="9.5" fill="currentColor" textAnchor="middle">{a.s}</text>
      {#if i<4}
        <path d={`M140.5 ${a.y+45} V${a.y+58} m-4 -5 l4 5 l4 -5`} stroke="#9299A5" strokeWidth="1.3" fill="none"/>
      {/if}
      <path d={`M269 ${a.y+22} H292`} stroke="#C35C54" strokeWidth="1.1" strokeDasharray="3 3"/>
    {/each}
    <path d="M292 28 V268" stroke="#C35C54" fill="none" strokeWidth="1.2"/>
    <rect x="280" y="119" width="53" height="57" rx="7" fill="#C35C54" fillOpacity=".1" stroke="#C35C54"/>
    <text x="306.5" y="140" fontSize="10" fill="#C35C54" textAnchor="middle" fontWeight="600">任一</text>
    <text x="306.5" y="153" fontSize="10" fill="#C35C54" textAnchor="middle" fontWeight="600">异常</text>
    <text x="306.5" y="166" fontSize="10" fill="#C35C54" textAnchor="middle" fontWeight="600">拒绝</text>
  </svg>
  <caption>纯函数只是其中一层，不能替代完整执行路径的身份与状态验证。</caption>
</card>

### 7.1 R3b 必须确认的四个实现不变量

| 不变量 | 最低要求 |
|---|---|
| 严格布尔值 | `"false"`、`1`、非空对象不得被视为有效授权 |
| 非空且完整的门集合 | 禁止 `all([])` 空真值通过；必须检查冻结名册与实际集合相等 |
| 哈希真实绑定 | 不能只校验两个声明字符串相等，必须复算待提交工件 |
| 单一实际入口 | 提交命令不能绕开 guard；dry-run 应能证明拒绝时提交调用次数为 0 |

以下是典型的潜在错误实现，用于说明为什么仅有测试数量不足以批准，并非声称你的代码已经存在这些问题：

```python
all(v == "PASS" for v in {})
# True

bool("false")
# True

None == None
# True
```

还需核实 FINAL 的唯一任务键至少绑定：

```text
export_sha256
opponent_identity
panel
seed
side
```

因为同一 seed × side 同时出现在候选 camper、hard、h2h 和 ba60 基线任务中。仅用 seed × side 作为全局状态机键不足以表达 320 个正式任务。

### 7.2 自动提交授权的最终处理

不要求 Owner 重新决定自动提交，也不撤销已报告的自动提交设计。

但 Owner 的条件式授权必须在真实执行入口与冻结候选、R5 授权、FINAL 结果形成有效绑定。

**在此之前，不批准任何真实提交调用，包括以接口测试为目的替换现役 ba60。**

---

## 八、R3b 最小补件清单

本次不要求继续粘贴更多自述摘要。最有效的方式是提供一个可以离线独立检查的审查包。

<card gap={3}>
  <title>建议收件包：SUMO-HE-R3b.zip</title>
  <caption>无需模型训练，无需联网评测，无需访问正式种子池</caption>
  {#each [{n:"01",t:"配置与运行时指令",d:"三个配置原件、完整 diff、program 对应文件、四节点有效指令 trace。",p:"P1-R3-01 / 02"},{n:"02",t:"评分与诊断源码",d:"score_panel、diag_delta_d、arm_admission 及测试源码、逐例结果、合成 fixtures。",p:"P1-R3-03 / 05"},{n:"03",t:"启动和种子检查",d:"launch.sh、run_record 实例、dry-run 原始输出、实际 seed checker 与修正后的集合计数。",p:"P1-R3-06"},{n:"04",t:"冒烟原始补证",d:"summary、有效配置快照、具名节点访问计数、原始运行日志必要片段。",p:"P1-R3-07"},{n:"05",t:"FINAL 与提交入口",d:"final_task_guard、实际执行调用点、自动提交 dry-run、授权与冻结身份读取实现。",p:"P1-R3-08"},{n:"06",t:"审查包身份",d:"完整 SHA-256 manifest、所有被引用源文件与测试依赖、离线复核命令。",p:"证据绑定"}] as a}
    <row align="start" gap={3}>
      <box background="surface-tertiary" radius="md" size="32px" align="center" justify="center">
        **{a.n}**
      </box>
      <box flex={1} gap={1}>
        **{a.t}**
        <text size="sm">{a.d}</text>
        <caption>{a.p}</caption>
      </box>
    </row>
  {/each}
</card>

无需上传完整模型权重、全部历史比赛、整个 kit 仓库或无关大文件。涉及官方运行时的部分，提供必要源码文件或带版本身份的完整相关函数即可。

如果仓库本身可以通过已连接的代码源访问，也可以直接提供准确仓库位置、commit 和工作树状态，避免重复搬运。

R3b 仍属于第三轮，不占用 R4 的对抗复审名额。

---

## 九、正式机器可读裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R3",
  "review_round": 3,
  "required_review_rounds": 5,
  "verdict": "NEEDS_REVISION",
  "document_gate": "PASSED",
  "implementation_gate": "NOT_PASSED",
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "route": "A2_FIXED_WALL_CLOCK",
  "registered_training_seed": 1201,
  "review_scope": "STATIC_REVIEW_OF_SUBMITTED_TEXT_AND_EXCERPTS",
  "independent_repository_execution": false,
  "independent_control_suite_execution": false,
  "independent_file_hash_recomputation": false,
  "condition_disposition": {
    "P1-R3-01": "PARTIAL",
    "P1-R3-02": "PARTIAL",
    "P1-R3-03": "PARTIAL",
    "P1-R3-04": "CLOSED",
    "P1-R3-05": "PARTIAL",
    "P1-R3-06": "PARTIAL",
    "P1-R3-07": "PARTIAL",
    "P1-R3-08": "NOT_CLOSED"
  },
  "closed_count": 1,
  "partial_count": 6,
  "not_closed_count": 1,
  "unresolved_implementation_conditions": 7,
  "push_vx_finding": {
    "reported_raw_vx": 0,
    "reported_ctrl_vx": 0.19,
    "design_disposition": "ACCEPTED_AS_HOST_RECIPE_DIFFERENCE",
    "runtime_verification": "PENDING",
    "isolated_host_capability_claim": "FORBIDDEN",
    "equal_effective_command_claim": "FORBIDDEN",
    "program_change_required": false,
    "additional_training_arm_required": false,
    "r2_reopening_required": false
  },
  "material_evidence_conflicts": [
    "FIND_FEED_CONTRADICTION",
    "NINE_NODE_COVERAGE_UNSUPPORTED",
    "SEED_CHECKER_EXCLUDED_CARDINALITY_AND_DISJOINTNESS",
    "CONTROL_SUITE_HEADER_COUNT_MISMATCH"
  ],
  "official_invalid": {
    "scoring_contract_evidence": "ACCEPTED",
    "reported_points_each": 0,
    "official_server_example_available": false,
    "provisional_policy": "RETAINED",
    "provisional_is_green": false
  },
  "smoke_01": {
    "gradient_launch_allowance_remaining": 0,
    "duration_explanation": "ACCEPTED_AS_PLAUSIBLE",
    "backend": "REPORTED_MLX",
    "ts_eval": "REPORTED_DISABLED",
    "runtime_node_coverage": "NOT_FULLY_VERIFIED",
    "existing_artifact_no_gradient_checks": "AUTHORIZED_SEEDS_0_TO_7",
    "additional_gradient_training": "NOT_AUTHORIZED",
    "checkpoint_reuse": "FORBIDDEN",
    "retain_isolated_artifacts_until_r3_closure": true
  },
  "automatic_submission": {
    "design_principle": "ACCEPTED",
    "implementation": "NOT_VERIFIED",
    "owner_authorization": "REPORTED_CONDITIONAL_APPROVAL",
    "actual_submission": "NOT_AUTHORIZED"
  },
  "formal_training_authorization": "NOT_AUTHORIZED",
  "selection_pool_consumption": "NOT_AUTHORIZED",
  "final_holdout_consumption": "NOT_AUTHORIZED",
  "entry_replacement": "NOT_AUTHORIZED",
  "r4_admission": "PENDING",
  "next_gate": "R3b_IMPLEMENTATION_EVIDENCE_REVIEW",
  "next_review_consumes_round_4": false
}
```

## 十、最终执行意见

**保持 Route A2、S1=1201、两臂各 60 分钟、1328 轮评估及全部已冻结阈值，不修改实验结构。**

下一步优先核对 find 的实际 feed。与 push.vx 的合理宿主差异不同，find 当前存在的是同一候选跨证据文件的语义不一致。其次，提供评分器和自动提交保护的实际代码，完成独立实现审查。

这两类问题都可以在零新增训练成本、零正式种子消耗的条件下解决。R3b 应以可复核的源文件和原始执行证据收口，而不是继续增加设计说明。