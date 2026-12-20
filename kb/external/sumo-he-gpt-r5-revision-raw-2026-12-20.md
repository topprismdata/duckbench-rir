# DuckBench Sumo · H-E 第5轮修订终审裁决（R5-REVISION 1）

> 归档元数据：conversation_id=6b270bf9-ba38-83e8-b8d2-e3c9953e8df3 ｜ review_id=DUCKBENCH-SUMO-HE-R5 revision=1 ｜ verdict=AUTHORIZE ｜ 来源=ChatGPT relay tab sumoR / backend-api conversation JSON（status=finished_successfully）｜ 裁决正文 sha256=f2a6cb5da43f3a139adb311df6d5cc570af057756beb108a8c013673b0514afb ｜ 归档时间=2026-12-20T07:38:21Z ｜ 正文长度=8867 bytes

# DUCKBENCH-SUMO-HE-R5 · 修订终审裁决

<box border={{size:1,color:"#16A34A"}} radius="lg" padding={3} gap={3}>
  <row align="center" justify="between">
    <badge color="success" size="lg">AUTHORIZE</badge>
    <text color="secondary" size="xs">R5 Revision 1 · 2026-12-20</text>
  </row>
  <title size="2xl" color="success">正式授权通过</title>
  **R5-REVISION 1 满足首轮裁决提出的整改要求。批准进入正式执行阶段。**
  <divider color="subtle"/>
  <row justify="between">
    <text color="secondary" size="sm">P0 Owner 授权来源</text>
    **CLOSED**
  </row>
  <row justify="between">
    <text color="secondary" size="sm">P1 未授权冒烟处置</text>
    **CLOSED**
  </row>
  <row justify="between">
    <text color="secondary" size="sm">P2 只读语义与依赖披露</text>
    **CLOSED**
  </row>
  <row justify="between">
    <text color="secondary" size="sm">正式执行授权</text>
    <badge color="success">GRANTED</badge>
  </row>
</box>

本轮实际检查了上传的 `SUMO-HE-R5(1).zip`，并独立运行了包内两个验证入口。

## 一、载荷完整性：PASS

| 检查 | 结果 |
|---|---:|
| ZIP 成员 | 121 |
| Payload | 120 |
| MANIFEST | 1 |
| 登记哈希 | 120 |
| 哈希不符 | 0 |
| 双向闭包 | PASS |

实际 SHA-256：

```text
cee6203115b167b1ed3edc953686afd1b071910554f617f669b24c69f2e1df63
```

独立执行 `scripts/verify_manifest.py`：

```text
MANIFEST closure OK: 120 members,
bidirectional, 0 mismatch
```

## 二、P0：Owner 原始授权来源 CLOSED

<badge color="success">PASS</badge>

本轮最重要的整改已经落实。

我直接检查了四份原始 JSONL 记录、表单 HTML 和独立验证器。

<text weight="medium" size="sm">授权链条</text>

<box border radius="lg" padding={3} gap={2}>
  <list connector="solid" marker="number" gap={2}>
    <list-item>
      **原始 Ask 表单**

      `1efd749d`

      <text color="secondary" size="xs">默认 submit_auth=gated</text>
    </list-item>
    <list-item>
      **工具执行事件**

      `bb3fa81b`

      <text color="secondary" size="xs">关联原始 toolCall ID</text>
    </list-item>
    <list-item>
      **Owner 用户回答**

      `5c9e1473`

      <text color="success" weight="medium" size="sm">submit_auth=auto</text>
    </list-item>
    <list-item>
      **助手确认**

      `6c9d4894`

      <text color="secondary" size="xs">parentId 指向用户回答</text>
    </list-item>
  </list>
</box>

<text weight="medium" size="sm">实际解析结果</text>

| 字段 | 表单默认 | Owner 回答 |
|---|---|---|
| route | A | A |
| submit_auth | gated | **auto** |
| seed_s1 | 1201 | 1201 |

这证明了关键事实：Owner 主动将提交授权从默认的双签门禁改为自动提交。

独立运行：

```text
27 PASS
FAILS=[]
```

四份原始记录的 SHA-256、表单内容、回答字段及工具调用关联均通过。

**裁决：P0-R5-OWNER-PROVENANCE CLOSED。**

边界说明：这些记录的字节身份和内部关联已独立复核，但原始完整 session transcript 未包含在 ZIP 中，因此 transcript 来源仍属于本地记录信任边界，不宣称具备服务端数字签名。

## 三、P1：r1-smoke 偏差处置 CLOSED

<badge color="success">PASS</badge>

`R5-DEV-01` 正式偏差记录接受。

裁决确认：

- 承认 r1-smoke 未获 SMOKE-01 覆盖。
- 175.1 秒训练记录保留。
- 归类为 DEV 100–131 暴露历史。
- 不复用该次 checkpoint。
- 不存在 SELECTION/FINAL 消费证据。
- 不要求重跑或删除历史记录。

这项偏差不构成重新冻结实验合同的理由。

**裁决：P1-R5-UNAUTHORIZED-SMOKE CLOSED。**

## 四、P2：只读语义与外部依赖 CLOSED

<badge color="success">PASS</badge>

确认本轮代码已经将证据生成改为显式选择：

- 默认运行：只读。
- `--write`：允许写入默认 evidence 目录。
- `--out-dir DIR`：允许写入指定目录。

此外，外部 R4g ZIP、CLI、Python 环境和 transcript 路径均已披露。

需要保留一个执行说明：本轮验证了脚本实现与包内证据，但没有在用户的完整生产主机上重新运行全部生产环境检查。

**裁决：P2 两项 CLOSED。**

---

## 五、正式批准的执行参数

以下参数冻结，不允许执行过程中自行变更。

<box border radius="lg" padding={3} gap={3}>
  <title size="lg">A2_FIXED_WALL_CLOCK</title>
  <grid columns={2} gap={3}>
    <grid-item>
      <text color="secondary" size="xs">训练臂</text>
      **CTRL + R1**
    </grid-item>
    <grid-item>
      <text color="secondary" size="xs">训练时间</text>
      **各 60 分钟**
    </grid-item>
    <grid-item>
      <text color="secondary" size="xs">训练顺序</text>
      **串行**
    </grid-item>
    <grid-item>
      <text color="secondary" size="xs">S1</text>
      **1201**
    </grid-item>
    <grid-item>
      <text color="secondary" size="xs">Backend</text>
      **MLX**
    </grid-item>
    <grid-item>
      <text color="secondary" size="xs">自动提交</text>
      **全门禁通过后**
    </grid-item>
  </grid>
  <divider color="subtle"/>
  **数据池冻结**
  | 数据池 | Seed |
  |---|---|
  | DEV | 100–131 |
  | SELECTION | 132–167 |
  | FINAL | 232–263 |
  | EXCLUDED | 8–71 |

  <text color="secondary" size="xs">SELECTION + 对照 1008 轮；FINAL 最多 320 轮；总计 1328 轮。新增冒烟额度为 0。</text>
</box>

### 执行顺序

1. 按已冻结身份创建 R5 授权记录、原始审批回执和 authorization anchor。
2. 重新执行授权来源与完整身份核验。
3. CTRL 训练 60 分钟。
4. CTRL backend 与终态检查。
5. R1 训练 60 分钟。
6. R1 backend 与终态检查。
7. 执行 SELECTION，独立推导入选臂。
8. 对入选臂执行 FINAL 320 键任务。
9. 只有 FINAL、SELECTION、REQUIRED_GATES 全部满足冻结合同，才允许进入自动提交。
10. 部署 checkpoint 必须来自入选臂 final。

任何 backend 漂移、异常终止、身份漂移或终态不完整，都必须停链。不得自动换臂、不得自动重训、不得将 UNKNOWN 解释为 PASS。

## 六、机器可读最终裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R5",
  "revision": 1,
  "verdict": "AUTHORIZE",
  "packet": "SUMO-HE-R5.zip",
  "packet_sha256": "cee6203115b167b1ed3edc953686afd1b071910554f617f669b24c69f2e1df63",
  "manifest_integrity": "PASS",
  "r5_conditions": {
    "R5-01": "PASS_WITH_SCOPE_LIMITATIONS",
    "R5-02": "PASS",
    "R5-03": "PASS_WITH_SCOPE_LIMITATIONS",
    "R5-04": "PASS_WITH_SCOPE_LIMITATIONS",
    "R5-05": "CLOSED",
    "R5-06": "PASS_WITH_SCOPE_LIMITATIONS",
    "R5-07": "CLOSED",
    "R5-08": "PASS"
  },
  "owner_provenance": {
    "status": "CLOSED",
    "raw_records_verified": 4,
    "independent_checks": 27,
    "fails": 0,
    "default_submit_auth": "gated",
    "owner_submit_auth": "auto",
    "seed_s1": 1201,
    "route": "A",
    "source_boundary": "local_session_transcript_unsigned"
  },
  "deviation_disposition": {
    "id": "R5-DEV-01",
    "status": "CLOSED",
    "classification": "ACCEPTED_AS_DISCLOSED_DEV_HISTORY",
    "rerun_required": false
  },
  "verifier_read_only_default": "CLOSED",
  "external_dependencies_disclosed": true,
  "r4_gate": "PASSED",
  "r5_freeze": "APPROVED",
  "formal_training_authorization": "AUTHORIZED",
  "selection_pool_consumption": "AUTHORIZED",
  "final_holdout_consumption": "AUTHORIZED",
  "owner_auto_submit_authorization": "VERIFIED",
  "real_submission_authorization": "AUTHORIZED_CONDITIONALLY",
  "authorization_scope": {
    "arms": ["CTRL", "R1"],
    "duration_minutes_each": 60,
    "serial": true,
    "seed": 1201,
    "backend": "MLX",
    "auto_submit_if_all_gates_green": true,
    "final_task_count": 320,
    "additional_smoke_budget": 0
  },
  "authorization_receipt": "PENDING_POST_VERDICT_BINDING",
  "execution_authorization_effect": "GRANTED",
  "design_changes_required": false,
  "r3_r4_reopening_required": false
}
```

---

## 七、最终决定

<box border={{size:1,color:"#16A34A"}} radius="lg" padding={3} gap={2}>
  <badge color="success">R5 APPROVED</badge>
  <title size="xl">正式执行授权已批准。</title>
  - R3：PASSED
  - R4：PASSED，7/7 CLOSED
  - R5：APPROVED
  - Owner 自动提交授权：已核实
  - 训练与数据池消费：获授权
  - 自动提交：满足全部冻结门禁后获授权
</box>

有一个重要的操作边界：**本裁决授予执行权限，不代表我已经创建了 R5 回执、启动了训练或执行了提交。** 生产环境仍须按既有 T27/T32 机制落盘正式回执、重算回执 SHA-256、建立授权锚并完成身份复核。

本次没有发生新的训练、正式池消费或真实提交。

下一阶段正式名称：

**DUCKBENCH-SUMO-HE · R5 AUTHORIZED EXECUTION。**