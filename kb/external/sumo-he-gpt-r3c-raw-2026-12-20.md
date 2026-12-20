# DuckBench Sumo · H-E 第 3 轮补审裁决（R3c）

<card gap={3}>
  <row align="center">
    <badge color="warning">BLOCKED — EVIDENCE DELIVERY</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R3c</caption>
  </row>
  <title size="xl">送审载荷未实际送达，暂缓实现门裁决</title>
  <grid columns={3}>
    <grid-item>
      <caption>声明文件数</caption>
      <title size="2xl">41</title>
    </grid-item>
    <grid-item>
      <caption>实际取得本轮原件</caption>
      <title size="2xl" color="danger">0</title>
    </grid-item>
    <grid-item>
      <caption>独立执行控制</caption>
      <title size="2xl">0/100</title>
    </grid-item>
  </grid>
  <divider/>
  <row>
    <text>R2 文档门</text>
    <spacer/>
    <text color="success" weight="medium">PASSED</text>
  </row>
  <row>
    <text>R3b 已关闭条件</text>
    <spacer/>
    <text color="success" weight="medium">3/8 保持</text>
  </row>
  <row>
    <text>R3c 实现审查</text>
    <spacer/>
    **BLOCKED**
  </row>
  <row>
    <text>R4 对抗复审</text>
    <spacer/>
    **PENDING**
  </row>
</card>

**本轮不是技术整改被否决，而是送审消息本身发生了证据传输故障。** 我不要求开启 R3d，不要求新增测试，也不要求重新修改程序。请修复本次送审通道后，原轮次重投。

## 一、实际收件检查：发现模板未展开

我已经检查当前执行环境，并检索当前会话上传文件及文件库。能够取得的相关材料仍是此前两份 R2 送审文本，而不是 R3c 的实现审查包。<FileCite ref_id="turn1file0" line_range_start={1} line_range_end={9} /><FileCite ref_id="turn1file1" line_range_start={1} line_range_end={9} />

更重要的是，本次消息末尾五个本应展开为实际文件内容的字段，收到的都是**字面量模板占位符**：

| 声明交付件 | 实际收到内容 | 状态 |
|---|---|---|
| required_gates_mapping.md | `${mapping}` | <text color="danger">未展开</text> |
| runtime_identity.json | `${json.dumps(ident, indent=1)}` | <text color="danger">未展开</text> |
| final_tasks.json | `${json.dumps({...}, indent=1)}` | <text color="danger">未展开</text> |
| r3c_control_runs.txt | `${runs}` | <text color="danger">未展开</text> |
| runtime_trace_medium.json | `${json.dumps({...}, indent=1)}` | <text color="danger">未展开</text> |
| r3_file_hashes.json | 仅有要求直接读取的文字 | <text color="danger">未送达</text> |

本地路径 `evidence/r3_file_hashes.json` 不会自动映射到我的执行环境。

**这很可能是消息生成脚本的字符串插值或 Relay 发送前物化环节出现问题。** 具体根因需要检查发送端代码，不能仅凭当前消息确定。

如果使用 Python 生成消息，建议直接使用：

```python
parts = [
    ("contracts/required_gates_mapping.md", mapping),
    ("contracts/runtime_identity.json",
     json.dumps(ident, ensure_ascii=False, indent=2)),
    ("evidence/r3c_control_runs.txt", runs),
]

body = "\n\n".join(
    f"=== {name} ===\n{content}"
    for name, content in parts
)

assert "${" not in body, "Unexpanded template detected"
```

不过上述做法只解决消息正文展开问题。完整实现审查仍建议使用 ZIP 附件，不要把 41 个文件全部序列化进消息正文。

---

## 二、即使在未收到原件的情况下，本轮仍发现一项需要澄清的数值矛盾

### P1-R3-01：medium trace 的 tick 总数与比赛时间不一致

按本次提交的数字独立复算：

<card gap={3}>
  <title>medium runtime trace 节点分布</title>
  <caption>依据本次送审正文复算</caption>
  <title size="2xl" tabularNums={true}>4,000 ticks</title>
  {#each [{n:"push",v:2555},{n:"face",v:915},{n:"home",v:290},{n:"open",v:80},{n:"settle",v:60},{n:"spin_r",v:50},{n:"find",v:50}] as a}
    <row align="center">
      <box width="48px">
        <text size="sm">{a.n}</text>
      </box>
      <box flex={1}>
        <box height={12} radius="sm" background="surface-tertiary" clip>
          <box height={12} radius="sm" background={a.n==="face"?"#31966C":"#6389B9"} width={`${a.v/2555*100}%`}/>
        </box>
      </box>
      <box width="100px">
        <text size="sm" textAlign="end" tabularNums={true}>{a.v} · {(a.v/4000*100).toFixed(2)}%</text>
      </box>
    </row>
  {/each}
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>按 0.02s/tick 复算</caption>
      <title size="xl" color="warning">80.0 s</title>
    </grid-item>
    <grid-item>
      <caption>送审正文声明</caption>
      <title size="xl">40.7 s</title>
    </grid-item>
  </grid>
</card>

计算过程：

\[
80+60+290+915+2555+50+50=4000
\]

\[
4000\times0.02=80.00\ \mathrm{s}
\]

而本次报告声称四局约 40.7 秒，差额为 39.3 秒。

另外，所有节点直方图计数恰好都是 5 的倍数，值得检查计数器究竟记录的是 world tick、policy tick、动作重复步，还是终局后的模拟循环。

存在几种可能的解释：

| 可能原因 | 需要核实的字段 |
|---|---|
| 直方图统计了判定后的剩余模拟循环 | decision_tick、last_recorded_tick |
| 统计累计了多个 actor | actor_id、side |
| 物理步与策略步时间基准不同 | physics_dt、policy_dt、action_repeat |
| 40.7 秒实际是墙钟运行时间 | elapsed_wall_s、simulated_duration_s |
| 直方图并非来自同一份 trace | source SHA、生成命令 |

这只是需要通过原始文件检查的差异，不是要求再跑一次冒烟。

另一方面，face 915 tick、obs[48:61] 对应命令块以及 17 项受控表达式测试，如果原件确实如报告所述，则已经满足我在 R3b 允许的替代证据路线。**不再要求捕获 ob/cb 内部状态字典。**

---

## 三、五项未关闭条件的本轮预审意见

| 编号 | 当前处置 | 预审判断 |
|---|---|---|
| P1-R3-01 | NOT_CLOSED | face 补证方向接受；4000 tick 与 40.7s 待核 |
| P1-R3-03 | NOT_CLOSED | 评分器与 100 项控制未实际取得 |
| P1-R3-05 | NOT_CLOSED | 两类 tol 用途解释接受，待源码确认 |
| P1-R3-06 | NOT_CLOSED | 身份冻结及后端检查设计接受，待实际执行件确认 |
| P1-R3-08 | NOT_CLOSED | 自动提交保护设计改善，待门名册及实际入口确认 |

这里的 NOT_CLOSED 表示尚无足够实现证据关闭，**不表示相应代码已经被发现存在缺陷**。

### 3.1 P1-R3-03 / 05：容差解释可以接受

本轮明确区分：

| 使用位置 | 容差 | 实现语义 |
|---|---:|---|
| 合成轨迹 outcome 测试 | 1e-6 | float32 合成数据近似判断 |
| 正式诊断 `_consistency` | 1e-9 | 冻结一致性合同 |
| 官方比赛评分 | 不使用上述分类器 | 直接读取官方 JSON |

这一设计没有必要进一步修改。

控制计数也成立：

\[
30+23+30+17=100
\]

只需取得已有测试及其结果，确认测试没有通过独立的简化分类器替代生产逻辑验证。无需为了本次送审额外增加第 101 个控制。

### 3.2 P1-R3-06：后端检查修正方向正确

本轮描述已经针对上一轮指出的缺失字段问题给出了正确处理：

```text
learner == "mlx"
AND "mlx_fallback" in summary
AND mlx_fallback is None
AND stopped_by 满足合同
AND steps > 0
```

同时主动披露旧 run_record 曾经是非法 JSON、现在改为 `json.dump`，这是需要保留在整改记录中的有效修正。

正式核验主要需要读取现有 `launch.sh`、`check_backend.py`、`runtime_identity.py`、run_record 实例和 dry-run 输出，不额外扩大身份登记范围。

### 3.3 P1-R3-08：320 任务计数正确，但 12 项门映射需要原件

<card gap={3}>
  <title>FINAL 冻结任务数量复算</title>
  <box direction="row" height={32} radius="md" clip gap={0}>
    {#each ["#3877B4","#568BC2","#78A3CC","#379975","#69B79A"] as c}
      <box width="20%" background={c} align="center" justify="center">
        <text weight="medium" color="#ffffff" size="sm">64</text>
      </box>
    {/each}
  </box>
  <row>
    <box background="#568BC2" size="10px" radius="sm"/>
    <text size="sm">候选 camper / hard / h2h</text>
    <spacer/>
    **192**
  </row>
  <row>
    <box background="#379975" size="10px" radius="sm"/>
    <text size="sm">ba60 camper / hard</text>
    <spacer/>
    **128**
  </row>
  <divider/>
  <row>
    **合计**
    <spacer/>
    <title size="xl">320</title>
  </row>
  <caption>数量成立；唯一键集合及运行时状态机对应关系尚未独立核验。</caption>
</card>

需要特别注意的是，你本轮正文将 12 项门描述为：

```text
camper / hard 各 5 项
= G1 + 非退化 + G4 + G5 + parse

h2h 2 项
= G3 + parse
```

如果这里表达的是 SELECTION 准入门，则 hard 应对应 G2，而非 G1。

如果这里表达的是 FINAL 部署门，则必须与此前冻结的 G-F 表 A 对应，不能直接把 SELECTION 的固定阈值搬到 FINAL。

| 判据 | SELECTION | FINAL |
|---|---|---|
| Camper 固定门 | ≥113/144 hp 比例 | 不直接复用该固定门 |
| Hard 固定门 | ≥121/144 hp 比例 | 不直接复用该固定门 |
| 相对 ba60 得分 | 分面板不降 | 分面板不降 |
| Falls | 分面板不升 | 分面板不升 |
| G5 timeout | 分面板通过 | 分面板通过 |
| Red zone 负轮 | 按冻结选择合同 | 分面板不升 |
| H2H | ≥80/144 | ≥64/128 |

**尤其是 FINAL 的 red_zone 负轮非退化约束，当前简写中没有明确出现。**

这不构成已证实的实现错误，因为实际 `required_gates_mapping.md` 没有成功展开。但它说明为什么不能仅凭“12 项齐全”的文字摘要放行。

如果实际代码已经正确区分这两套门，提交原件即可，不需要任何设计变化。

---

## 四、下一次投递方式：R3c-REDELIVERY

请直接向本对话上传现有审查包，例如：

```text
SUMO-HE-R3c.zip
├── contracts/
├── scripts/
├── evidence/
│   └── r3_file_hashes.json
├── duck-rl/configs/sumo/
├── launch.sh
└── run_record.json
```

文件结构可以沿用仓库现状，不要求按上述示例迁移路径。

若发送端通过自动化 Relay 交付，建议在发送前和发送后分别执行收件检查：

| 检查点 | 最低要求 |
|---|---|
| 消息模板 | 不含未展开的 `${...}` |
| ZIP 物化 | 文件存在、非空、可完整解压 |
| 文件身份 | 完整 ZIP SHA-256 |
| 名册 | 41 个登记对象可逐项定位 |
| 实际附件 | 消息包含真实上传附件，而不是本地路径文字 |
| 接收确认 | 审查端能够列出 ZIP 成员并重算哈希 |

**无需重新编写一遍 R3c 的审查说明。** 保留当前候选代码和工件即可。时间统计差异可以附一份解释，但无需因此重新训练或扩大控制矩阵。

---

## 五、正式机器可读裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R3c",
  "review_round": 3,
  "required_review_rounds": 5,
  "verdict": "BLOCKED_EVIDENCE_DELIVERY",
  "technical_rejection": false,
  "document_gate": "PASSED",
  "implementation_gate": "NOT_PASSED",
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "route": "A2_FIXED_WALL_CLOCK",
  "registered_training_seed": 1201,
  "evidence_delivery": {
    "reported_manifest_members": 41,
    "received_r3c_artifacts": 0,
    "manifest_received": false,
    "archive_received": false,
    "literal_unexpanded_template_blocks": 5,
    "independent_sha256_recomputation": false,
    "repository_access": false
  },
  "condition_disposition": {
    "P1-R3-01": "NOT_CLOSED",
    "P1-R3-02": "CLOSED",
    "P1-R3-03": "NOT_CLOSED",
    "P1-R3-04": "CLOSED",
    "P1-R3-05": "NOT_CLOSED",
    "P1-R3-06": "NOT_CLOSED",
    "P1-R3-07": "CLOSED",
    "P1-R3-08": "NOT_CLOSED"
  },
  "cumulative_closed_count": 3,
  "unresolved_implementation_conditions": 5,
  "reported_controls": 100,
  "independently_executed_controls": 0,
  "preliminary_findings": {
    "face_coverage": "REPORTED",
    "feed_expression_alternative": "ACCEPTABLE_IN_PRINCIPLE",
    "reported_medium_histogram_ticks": 4000,
    "reported_tick_seconds": 0.02,
    "recomputed_simulation_seconds": 80.0,
    "claimed_simulation_seconds": 40.7,
    "trace_time_consistency": "UNRESOLVED",
    "tolerance_separation": "ACCEPTABLE_IN_PRINCIPLE",
    "final_task_count_arithmetic": "PASS",
    "final_task_key_closure": "NOT_VERIFIED",
    "selection_final_gate_separation": "NOT_VERIFIED",
    "final_red_zone_non_degradation": "NOT_VERIFIED",
    "submission_executor": "NOT_VERIFIED"
  },
  "design_changes_requested": false,
  "additional_controls_requested": false,
  "additional_gradient_training_requested": false,
  "smoke_gradient_launch_allowance_remaining": 0,
  "formal_training_authorization": "NOT_AUTHORIZED",
  "selection_pool_consumption": "NOT_AUTHORIZED",
  "final_holdout_consumption": "NOT_AUTHORIZED",
  "entry_replacement": "NOT_AUTHORIZED",
  "r4_admission": "PENDING",
  "next_gate": "R3c_REDELIVERY",
  "new_review_round_required": false,
  "candidate_rebuild_required_for_delivery": false
}
```

**最终执行指令：停止继续扩写送审摘要，优先修复证据交付链。** 当前最需要解决的是发送端已经生成文件、接收端却没有取得文件的问题。保留 R3c 轮次和当前候选，不消耗 R4，不改变任何已冻结的实验条件。