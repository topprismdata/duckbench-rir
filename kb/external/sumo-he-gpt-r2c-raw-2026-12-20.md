# DuckBench Sumo · H-E 第 2 轮终审裁决（R2c）

<card gap={3}>
  <row align="center">
    <badge color="success">APPROVE_WITH_SCOPE_LIMITATIONS</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R2c</caption>
  </row>
  <title size="xl">文档门通过，正式进入 R3 实现评审</title>
  <grid columns={3}>
    <grid-item>
      <caption>本轮整改关闭</caption>
      <title size="2xl" color="success">4/4</title>
    </grid-item>
    <grid-item>
      <caption>累计条件关闭</caption>
      <title size="2xl" color="success">7/7</title>
    </grid-item>
    <grid-item>
      <caption>文档阻断项</caption>
      <title size="2xl">0</title>
    </grid-item>
  </grid>
  <box height={8} radius="full" background="#31966C"/>
  <divider/>
  <row>
    <text>研究方向及 A2 实验设计</text>
    <spacer/>
    <text color="success" weight="medium">APPROVED</text>
  </row>
  <row>
    <text>R2 文档门</text>
    <spacer/>
    <text color="success" weight="medium">PASSED</text>
  </row>
  <row>
    <text>SMOKE-01</text>
    <spacer/>
    **PARTIALLY_VERIFIED**
  </row>
  <row>
    <text>R3 实现评审</text>
    <spacer/>
    <text color="success" weight="medium">AUTHORIZED</text>
  </row>
  <row>
    <text>120 min 正式训练</text>
    <spacer/>
    **NOT_AUTHORIZED**
  </row>
</card>

**本轮不再要求 R2d。** 上轮四项残留已经达到文档门关闭条件。剩余问题属于实现真实性、运行时语义和执行授权验证，移交 R3/R4，不再通过反复修改研究设计消耗评审轮次。

需要特别指出：本次冒烟提供了有价值的导出证据，但其中存在一个比格式兼容性更重要的 `push.vx` 运行时语义问题，必须在正式训练之前查清。

审查边界：本次独立检查了你提供的 DESIGN、两份修订合同、closure_evidence、export_check 和 reload_check 全文。未直接访问仓库、原始训练日志、二进制模型、CLI 原始输出及评分器源码。以下明确区分合同通过与实现验证通过。

---

## 一、R2b-01 至 R2b-04 逐项裁决

| 整改编号 | 对应原条件 | 裁决 | 复核结果 |
|---|---|---|---|
| R2b-01 | R2-02 | <badge color="success">CLOSED</badge> | 旧方差推断删除；启动前冻结；MLX 后端失效合同统一 |
| R2b-02 | R2-03 | <badge color="success">CLOSED</badge> | 错误因果推论删除；独立选臂、研究判据和无效配对语义成立 |
| R2b-03 | R2-06 | <badge color="success">CLOSED</badge> | official_invalid 互斥计数修正；未验证官方语义设 PROVISIONAL |
| R2b-04 | R2-07 | <badge color="success">CLOSED</badge> | 已提供唯一比赛、唯一轮键、六轮完整性与积分闭合输出 |

上轮已经关闭的 R2-01、R2-04、R2-05 未发现足以重新打开的合同回退。

### 1.1 R2b-01：训练混淆源

接受修订后的 `route_rationale`、`seed_matching_disclosure`、`fixed_environment`、`backend_freeze` 和 `seed_freeze_timing`。

现在的研究对象可以准确写成：

\[
\Delta_{\mathrm{recipe},60m}
=Y(\mathrm{raw},1201,60m)
-Y(\mathrm{walk},1201,60m)
\]

其中 \(Y\) 为预注册的分面板结果向量。

这项实验估计的是固定墙钟预算下的完整训练配方差异，包含吞吐量、实际训练步数及宿主引发的抽样过程差异。

不再将其解释为纯宿主能力效应，也不再把一次 CTRL 复训与历史 ba60 的差异解释为 seed 方差。

**S1=1201 接受为本轮预注册整数。** R3 只需验证其在实际执行路径中的绑定，不需要重新选 seed。

### 1.2 R2b-02：研究与部署分离

新 `causal_claim_limit` 已消除上一轮的直接矛盾。

我确认研究结果采用 `gate_contract.G_research_CTRL_vs_R1.verdict_rules_frozen` 的实际条件分支顺序，而不是将 experiment_contract 中的枚举展示顺序理解成程序执行顺序。

| 条件 | 唯一研究输出 |
|---|---|
| 配对失效 | NOT_EVALUABLE |
| 完整非退化且 camper hp 严格提高 | IMPROVED |
| 完整非退化但 camper hp 未严格提高 | NON_INFERIOR |
| 其他有效配对 | MIXED_OR_DEGRADED |

部署资格独立于研究判据，单臂通过可以单独进入 FINAL；双臂通过不自动构成 raw 非劣效证据。

特别确认以下两个边界：

- R1 最终被部署，但研究结果为 MIXED_OR_DEGRADED：可以记录工程候选通过，不能记录 H-E 机制验证成功。
- CTRL 最终被部署：只能记录 walk-stand 复训候选通过，不能将其归功于 raw 宿主。

### 1.3 R2b-03：评分合同

现在的互斥计数关系正确：

\[
N=W+D+L+I
\]

\[
hp=2W+D,\qquad
pts=\frac{hp}{2N}
\]

其中 \(I\) 表示官方 invalid 独立结果桶。其零分规则在官方语义核验前仍为暂定假设。

对于你提供的 c10，如果 40 和 31 分别为合并后的两个胜轮计数组，则：

\[
hp=2(40+31)=142
\]

72 轮面板归一化结果为：

\[
142/144=98.6111\%
\]

但只要存在尚未核实评分语义的 official invalid，即使达到了 G1 或 G2 的数值门槛，仍然必须保持 PROVISIONAL，不能成为部署绿灯。

这个处理足以关闭文档条件。29 项控制的实际实现和执行结果留待 R3 验证。

### 1.4 R2b-04：原始比赛数据闭合

本次提交补足了上轮明确要求的证据字段。

| 闭合项 | 生成器报告值 | 文档验收 |
|---|---:|---|
| 唯一比赛 ID | 50 | PASS |
| 重复比赛 ID | 0 | PASS |
| 唯一轮次复合键 | 300 | PASS |
| 重复轮次复合键 | 0 | PASS |
| 非六轮比赛数 | 0 | PASS |
| 逐场积分不匹配 | 0 | PASS |
| closure_ok | true | PASS |

结合上一轮已经核对的九个对手汇总和 scrooge 转写遗漏，R2-07 正式关闭。

这表示已满足约定的数据闭合报告要求，不代表我已经重新下载并独立重放全部 300 轮原始数据。

---

## 二、SMOKE-01 专项技术审查

<card gap={3}>
  <row align="center">
    <title>受限冒烟审查</title>
    <spacer/>
    <badge color="warning">PARTIALLY_VERIFIED</badge>
  </row>
  <grid columns={2}>
    <grid-item>
      <caption>报告训练步数</caption>
      <title size="xl" tabularNums={true}>286,720</title>
    </grid-item>
    <grid-item>
      <caption>报告吞吐量</caption>
      <title size="xl" tabularNums={true}>4,724 SPS</title>
    </grid-item>
    <grid-item>
      <caption>CLI 重载模拟</caption>
      <title size="xl">8 轮</title>
    </grid-item>
    <grid-item>
      <caption>报告计费时间</caption>
      <title size="xl">164 s</title>
    </grid-item>
  </grid>
  <box direction="row" height={22} radius="md" clip gap={0}>
    <box background="#31966C" width="62.5%" justify="center" align="center"><text color="#ffffff" size="xs" weight="medium">5 W</text></box>
    <box background="#BC6260" width="12.5%" justify="center" align="center"><text color="#ffffff" size="xs" weight="medium">1 L</text></box>
    <box background="#929BA8" width="25%" justify="center" align="center"><text color="#ffffff" size="xs" weight="medium">2 D</text></box>
  </box>
  <caption>仅为提交方报告的接口冒烟结果，不进入正式研究、选臂或部署评分。</caption>
</card>

### 2.1 静态导出绑定：接受

从 `export_check.json` 可以确认以下静态关系。

| 节点 | Move 身份 | 宿主 | 静态审查 |
|---|---|---|---|
| home | mv_82dc4902d5b1 | raw | PASS |
| face | mv_82dc4902d5b1 | raw | PASS |
| push | mv_82dc4902d5b1 | raw | PASS |
| find | mv_82dc4902d5b1 | raw | PASS |
| open | base-run-forward@3 | raw | PASS |
| settle | base-stand-still@2 | raw | PASS |
| spin_l | base-turn-left@2 | raw | PASS |
| spin_r | base-turn-right@2 | raw | PASS |
| recover | get_up skill | 未列独立 move | 待运行时核对 |

其中：

```text
trained_pin:
mv_82dc4902d5b1

policy.mlp.bin SHA-256:
82dc4902d5b14938355d36ca7fb221ad87da496cd842ad208fd13cc63c24e37f
```

pin 与所报告的二进制 SHA-256 前 12 个十六进制字符一致。

这支持训练 move 的身份绑定在提交材料内部一致，但没有二进制原件时不能表述为已经独立复算哈希。

### 2.2 最重要的新发现：`push.vx` 并不在 feed 中

**列为 P1-R3-01，正式训练前必须关闭。**

你在冒烟总结中认为四个 trained 节点的 command 空槽均由 duckscript feed 每 tick 覆写。

但实际提交的 `program_nodes_params` 显示：

| 节点 | params.vx | feed.vx | feed.wz | move.command |
|---|---:|---|---|---|
| home | 0.19 | 动态表达式 | 动态表达式 | `{}` |
| face | 0 | 0 | 动态表达式 | `{}` |
| push | 0.19 | **缺失** | 动态表达式 | `{}` |
| find | 0 | 0 | 动态表达式 | `{}` |

`push` 的原始定义实际为：

```json
{
  "params": {
    "vx": 0.19,
    "head_pitch": 0.5
  },
  "feed": {
    "wz": "clamp(2 * ob, -0.6, 0.6)"
  }
}
```

这说明不能仅凭静态导出和模拟没有报错，就认定 raw 策略在 push 节点收到了预期的前进指令。

<card gap={2}>
  <title>push 节点的待核验指令路径</title>
  <svg viewBox="0 0 340 242" width="100%">
    <rect x="8" y="8" width="153" height="52" rx="7" fill="#4D82BC" fillOpacity=".10" stroke="#4D82BC"/>
    <text x="84.5" y="26" fontSize="11" textAnchor="middle" fill="currentColor" fontWeight="600">Program params</text>
    <text x="84.5" y="43" fontSize="11" textAnchor="middle" fill="currentColor">vx = 0.19</text>
    <rect x="179" y="8" width="153" height="52" rx="7" fill="#4D82BC" fillOpacity=".10" stroke="#4D82BC"/>
    <text x="255.5" y="26" fontSize="11" textAnchor="middle" fill="currentColor" fontWeight="600">Program feed</text>
    <text x="255.5" y="43" fontSize="11" textAnchor="middle" fill="currentColor">仅提供 wz</text>
    <path d="M84 60 V76 H170 V92 M256 60 V76 H170" stroke="#9098A4" strokeWidth="1.4" fill="none"/>
    <path d="M166 87 L170 93 L174 87" stroke="#9098A4" strokeWidth="1.4" fill="none"/>
    <rect x="55" y="94" width="230" height="49" rx="7" fill="#C6973D" fillOpacity=".09" stroke="#C6973D"/>
    <text x="170" y="113" fontSize="11" fontWeight="600" textAnchor="middle" fill="currentColor">运行时 command 合并逻辑</text>
    <text x="170" y="130" fontSize="10" textAnchor="middle" fill="currentColor">params 是否进入 raw command？</text>
    <path d="M170 143 V158 H84 V176 M170 158 H256 V176" stroke="#9098A4" strokeWidth="1.4" fill="none"/>
    <rect x="8" y="176" width="153" height="57" rx="7" fill="#31966C" fillOpacity=".08" stroke="#31966C"/>
    <text x="84.5" y="195" fontSize="11" fontWeight="600" textAnchor="middle" fill="#31966C">可能路径 A</text>
    <text x="84.5" y="211" fontSize="10.5" textAnchor="middle" fill="currentColor">vx = 0.19</text>
    <text x="84.5" y="224" fontSize="9.5" textAnchor="middle" fill="currentColor">继承静态参数</text>
    <rect x="179" y="176" width="153" height="57" rx="7" fill="#C35C54" fillOpacity=".07" stroke="#C35C54"/>
    <text x="255.5" y="195" fontSize="11" fontWeight="600" textAnchor="middle" fill="#C35C54">可能路径 B</text>
    <text x="255.5" y="211" fontSize="10.5" textAnchor="middle" fill="currentColor">vx = 默认值或残留值</text>
    <text x="255.5" y="224" fontSize="9.5" textAnchor="middle" fill="currentColor">指令语义可能改变</text>
  </svg>
  <caption>两条路径均为待验证假设，当前材料不足以确定实际执行的是哪一条。</caption>
</card>

尤其需要核查从 `face → push` 的切换。face 的 vx 明确为零，如果 push 没有正确继承静态参数，那么即使策略正常加载、正常执行，也可能接收到非预期的前进指令。

R3 最低验收要求为：

| 场景 | 必须提供的证据 |
|---|---|
| home → push | 切换前后 effective command |
| face → push | vx 是否从零切换到预期值 |
| push 连续多个 tick | vx 是否持续稳定，wz 是否动态更新 |
| push → home | 动态 feed 是否重新生效 |
| TS 与 CLI | command 生成、合并与策略观测输入是否一致 |

优先通过 runtime 源码和现有冒烟导出做无梯度验证。

**暂不批准直接修改 push.feed.vx。** 当前发现是潜在语义缺口，不是已经证明的运行时缺陷。未经核验直接改程序，会破坏本轮“不修改路由与程序常量”的对照纪律。

如果确认 raw 宿主没有继承该参数，再评估它属于预期宿主差异还是训练与部署不一致，必要时重新冻结对应合同。

### 2.3 运行时间：164 秒不等于已经证明超预算

由报告数字粗略估算：

\[
286720/4724 \approx 60.69\ \mathrm{s}
\]

该结果与一分钟量级训练相容。但是 median SPS 不是整个训练过程的精确平均 SPS，不能用来证明实际训练时长。

`charged_s=164` 可能包含编译、初始化、导出及其他开销，也可能存在额外训练时间。目前不能判定违规，也不能确认完全合规。

R3 请提交原始时间轴：

```text
process_start
learner_start
first_gradient_update
last_gradient_update
training_stop
export_complete
process_exit
```

无需再次发射训练。优先解析已有日志。

### 2.4 seed 隔离与全节点覆盖：仍需原始证据

`--seed 3` 和 CLI `--seeds 0-3` 都属于授权范围。

但两者不能独立证明训练过程中没有调用默认 `TS_EVAL=100-131`。请提供实际生效配置或训练日志中的 TS 调用记录。

此外，reload_check 的文字括号实际列举了 open、settle、home、face、push、find 及两个 spins，共八个节点，并没有明确列出 recover。

因此当前可以接受“报告 CLI 完成八轮重载模拟”，不能独立确认“九节点均实际进入”。

建议 R3 提供节点访问计数，而非继续使用自然语言覆盖声明。

### 2.5 冒烟授权状态

**SMOKE-01 的一次训练启动额度已经消耗完毕。** 本裁决不批准任何新的有梯度冒烟或补跑。

允许继续使用原冒烟工件，在 0–7 范围内进行无梯度的导出核对、运行时追踪、配置与接口验证。冒烟 checkpoint 不得作为正式训练起点或候选部署模型。

---

## 三、两处非阻断文档勘误

这两处不影响本次 R2 通过，但应随 R3 工件一起修正。

### 3.1 DESIGN 对历史对手的表述不准确

DESIGN 写道：

> 对 rosclaw/quacker/lenant 全部是 timeout 距离负。

此前逐对手数据中，quacker 存在 8 个 timeout 负轮和 1 个 fell_off 负轮。

因此应改为：

> 对 rosclaw、quacker、lenant 的失利以 timeout 距离判负为主，其中 quacker 另有 fell_off 负轮。

同时，`vx≤0.19` 应明确为本程序相关节点的指令范围，而不是 walk-stand 宿主的物理能力上限。

### 3.2 预算轮数已修，时间算术仍未修

修订后的正式模拟总量：

\[
864+144+192+128=1328
\]

正确。

但 `wall_clock_estimate` 仍然使用上一版本估计。

| 项目 | 复算结果 |
|---|---:|
| 1328 轮纯模拟 | 12.24 min |
| 38 次调用，每次 20 s | 12.67 min |
| 38 次调用，每次 40 s | 25.33 min |
| 模拟与启动合计 | 24.91–37.57 min |
| 保守预算，含其他开销 | 45–70 min，可保留 |

另外，两份修订合同的 `contract_id` 仍为 R2b。建议在 R3 收件时登记本次实际修订版本及文件 SHA-256，避免后续只按 ID 无法区分 R2b 与 R2c 字节。

---

## 四、Owner 签字与自动提交授权的处理

本轮接受 DESIGN 中登记的三个决策作为提交方提供的设计输入：Route A、S1=1201、门禁全绿自动提交。

但需明确区分两种权限：

| 权限 | 当前状态 |
|---|---|
| Owner 对路线和 seed 的决定 | 已报告签字 |
| Owner 对条件式自动提交的决定 | 已报告签字 |
| 外部评审 R2 文档门 | PASSED |
| 外部评审 R5 执行授权 | PENDING |
| 当前可以启动正式训练 | 否 |
| 当前可以替换 ba60 | 否 |

我不要求有效 Owner 授权之后再人为增加一次重复签字，但本次仅见 DESIGN 中的签字转述，没有独立核查原始 Owner 授权记录。

由于替换 entry 不可逆，R3/R4 应将自动提交实现为严格的条件式动作，不允许通过“没有检测到失败”推导成功。

建议使用以下正向准入语义：

```python
submit_allowed = (
    owner_auto_submit_authorization_verified
    and r5_execution_authorized
    and selected_arm is not None
    and selected_arm_eligible
    and selected_export_hash == final_locked_export_hash
    and final_state == "PASS"
    and all_required_gate_verdicts_are_pass
    and no_unresolved_provisional_results
    and no_integrity_violation
)
```

`G_research`、G6 和 Δd 不隐式升级为新的部署硬门。它们仍遵循已批准的研究与部署分离合同。

任何 UNKNOWN、PROVISIONAL、INCONCLUSIVE、INVALID、缺失字段或异常退出，都不能被自动提交程序解释成门禁全绿。

---

## 五、R3 实现评审正式收件清单

<card gap={3}>
  <title>五轮评审进度</title>
  {#each [{r:"R1",n:"方向与可证伪性",s:"通过",c:"#31966C"},{r:"R2",n:"实验设计与合同",s:"通过",c:"#31966C"},{r:"R3",n:"实现与运行时证据",s:"当前轮",c:"#447FC2"},{r:"R4",n:"对抗反例与可复现性",s:"待评审",c:"#999999"},{r:"R5",n:"冻结及正式执行授权",s:"待评审",c:"#999999"}] as a,i}
    <row align="center" gap={3}>
      <box background={a.c} radius="full" size="33px" align="center" justify="center">
        <text color="#ffffff" weight="medium" size="sm">{a.r}</text>
      </box>
      <box flex={1}>
        **{a.n}**
      </box>
      <text color={a.c} weight="medium" size="sm">{a.s}</text>
    </row>
  {/each}
  <box direction="row" height={6} radius="full" clip gap={1}>
    <box background="#31966C" flex={1}/>
    <box background="#31966C" flex={1}/>
    <box background="#447FC2" flex={1}/>
    <box background="#999999" flex={1}/>
    <box background="#999999" flex={1}/>
  </box>
</card>

R3 不再审查是否值得研究 raw，而是审查**实际运行的程序是否就是已经批准的实验**。

| 编号 | R3 收件项 | 最低验收要求 |
|---|---|---|
| P1-R3-01 | Raw command 运行时语义 | 重点查明 push.vx；静态 params、feed、effective command、策略输入完整路径 |
| P1-R3-02 | CTRL/R1 配置差异 | 提交完整配置、逐字 diff 及解析后的有效配置，证明除 HOST 及必要身份字段外无未披露差异 |
| P1-R3-03 | 评分器与控制套件 | `score_panel.py`、测试源码、29 项原始执行记录；验证 provisional 向上游传播 |
| P1-R3-04 | 官方 invalid 语义 | 官方真实样例或可追溯 CLI 评分实现；不能核实则维持非绿并给出保守处理方案 |
| P1-R3-05 | Δd 实现 | 真实自配对、非零已知答案、side 对调、3cm 双向边界、缺失与损坏轨迹 |
| P1-R3-06 | 启动与记录时序 | `launch.sh`、run_record schema、S1=1201、配置哈希先落盘后启动、后端漂移失效 |
| P1-R3-07 | SMOKE-01 合规补证 | 已有训练日志、实际 TS 配置、164s 时间拆分、节点访问记录、checkpoint 隔离 |
| P1-R3-08 | 门禁执行与提交保护 | FINAL guard、冻结任务身份、选臂实现、自动提交的正向条件与拒绝路径 |

R3 可以先提供自动提交与 FINAL guard 的实际代码和离线 dry-run。R4 再对其开展文件替换、重复消费、失败重试、半写入状态等对抗性验证。

这些检查均不需要消耗正式 SELECTION 或 FINAL 种子，也无需新增训练。

---

## 六、正式机器可读裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R2c",
  "review_round": 2,
  "required_review_rounds": 5,
  "verdict": "APPROVE_WITH_SCOPE_LIMITATIONS",
  "document_gate": "PASSED",
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "route": "A2_FIXED_WALL_CLOCK",
  "registered_training_seed": 1201,
  "review_scope": "DOCUMENT_AND_SUBMITTED_EVIDENCE_REVIEW",
  "independent_repository_execution": false,
  "independent_binary_hash_recomputation": false,
  "independent_official_cli_execution": false,
  "condition_disposition": {
    "R2b-01": "CLOSED",
    "R2b-02": "CLOSED",
    "R2b-03": "CLOSED",
    "R2b-04": "CLOSED"
  },
  "cumulative_R2_closed_conditions": [
    "R2-01",
    "R2-02",
    "R2-03",
    "R2-04",
    "R2-05",
    "R2-06",
    "R2-07"
  ],
  "open_document_gate_conditions": [],
  "smoke_01": {
    "authorization_id": "DUCKBENCH-SUMO-HE-SMOKE-01",
    "execution_status": "REPORTED_COMPLETED",
    "verification_status": "PARTIALLY_VERIFIED",
    "static_export_binding": "PASS_ON_SUBMITTED_EVIDENCE",
    "cli_reload": "REPORTED_PASS",
    "runtime_command_semantics": "PENDING_R3",
    "push_vx_inheritance": "UNVERIFIED",
    "training_duration_compliance": "PENDING_R3",
    "training_eval_seed_isolation": "PENDING_R3",
    "all_nine_nodes_coverage": "UNVERIFIED",
    "gradient_launch_allowance_remaining": 0,
    "additional_gradient_training": "NOT_AUTHORIZED",
    "existing_artifact_no_gradient_checks": "AUTHORIZED_SEEDS_0_TO_7",
    "checkpoint_reuse": "FORBIDDEN"
  },
  "owner_signoff": {
    "route": "REPORTED_APPROVED",
    "seed": 1201,
    "auto_submission": "REPORTED_CONDITIONAL_APPROVAL",
    "independent_source_verification": false
  },
  "formal_panel_budget_rounds": 1328,
  "formal_training_authorization": "NOT_AUTHORIZED",
  "selection_pool_consumption": "NOT_AUTHORIZED",
  "final_holdout_consumption": "NOT_AUTHORIZED",
  "entry_submission_now": "NOT_AUTHORIZED",
  "r3_review_authorization": "AUTHORIZED",
  "r3_required_checks": [
    "P1-R3-01",
    "P1-R3-02",
    "P1-R3-03",
    "P1-R3-04",
    "P1-R3-05",
    "P1-R3-06",
    "P1-R3-07",
    "P1-R3-08"
  ],
  "next_gate": "R3_IMPLEMENTATION_REVIEW",
  "r2_resubmission_required": false
}
```

**最终裁决：R2 正式结案，立即进入 R3。**

下一轮最优先核查 `push.vx`。本轮实验的核心动机是改善接触阶段的姿态和发力，如果真正进入接触节点时，raw 策略接收到的前进指令与训练预期不一致，那么即使后续 120 分钟训练和 1328 轮评分全部执行正确，实验仍可能回答一个错误的问题。现在通过既有冒烟工件查清这一点，成本远低于正式训练结束后再追溯。