# DuckBench Sumo · H-E 第5轮最终冻结与执行授权裁决（R5）

> 归档元数据：conversation_id=6b270bf9-ba38-83e8-b8d2-e3c9953e8df3 ｜ review_id=DUCKBENCH-SUMO-HE-R5 ｜ verdict=NEEDS_REVISION ｜ 来源=ChatGPT relay tab sumoR / backend-api conversation JSON（status=finished_successfully）｜ 裁决正文 sha256=aaffae6b6c281ce1e8325945b799619dfc14d90d16b411b204f9d3de1ccbd92c ｜ 归档时间=2026-12-20T07:24:58Z ｜ 正文长度=11861 bytes

# DUCKBENCH-SUMO-HE-R5 · 最终冻结与执行授权裁决

<box border radius="lg" padding={3} gap={3}>
  <row align="center" justify="between">
    <badge color="warning" size="lg">NEEDS_REVISION</badge>
    <text color="secondary" size="xs">R5 · 2026-12-20</text>
  </row>
  <title size="2xl">最终授权暂不通过</title>
  **R4g 批准载荷及主要生产冻结身份通过核验，但 R5-07 的不可逆自动提交授权来源尚未形成独立、可验证的证据闭包。**
  <divider/>
  <row justify="between">
    <text color="secondary" size="sm">载荷完整性</text>
    <text color="success" weight="medium">PASS</text>
  </row>
  <row justify="between">
    <text color="secondary" size="sm">实验合同与运行记录</text>
    <text color="success" weight="medium">PASS（包内证据）</text>
  </row>
  <row justify="between">
    <text color="secondary" size="sm">生产初始状态</text>
    <text color="success" weight="medium">PASS（包内证据）</text>
  </row>
  <row justify="between">
    <text color="secondary" size="sm">Owner 授权来源</text>
    <text color="danger" weight="medium">NOT_CLOSED</text>
  </row>
  <row justify="between">
    <text color="secondary" size="sm">正式训练授权</text>
    <text weight="medium">NOT_GRANTED</text>
  </row>
  <row justify="between">
    <text color="secondary" size="sm">自动提交授权</text>
    <text weight="medium">NOT_GRANTED</text>
  </row>
</box>

本轮实际读取了 `SUMO-HE-R5.zip`，不是仅依据送审正文作出裁决。

## 一、载荷完整性：PASS

<text color="success" weight="medium"><icon name="check-circle" size="sm" inline/> 已独立复算</text>

| 项目 | 实际结果 |
|---|---:|
| ZIP SHA-256 | 与申报一致 |
| ZIP 成员 | 112 |
| Payload | 111 |
| MANIFEST | 1 |
| MANIFEST 登记数 | 111 |
| 哈希匹配 | 111/111 |
| 缺失 / 多余 / 不符 | 0 |

实际 SHA-256：

```text
efd69c93b6439d831839d9a01d593f61b6761851ed0d2d226ae46b27f1aaea6a
```

R5 包自身的 MANIFEST 双向闭包成立。

R4g 的批准哈希也正确出现在 R5-01 对应材料中。不过，R4g 原始 ZIP 并未随 R5 包再次提供，因此本轮没有将其历史载荷对应性冒称为重新独立复算。

## 二、R5-01 至 R5-08 逐项裁决

| 项目 | 裁决 | 说明 |
|---|---|---|
| R5-01 R4g 对应性 | PASS* | 包内身份记录一致 |
| R5-02 实验合同 | PASS | 哈希、320键、S1=1201 |
| R5-03 生产环境 | PASS* | 源码身份记录完整，部分外部环境未现场复核 |
| R5-04 正式运行记录 | PASS* | 声明与提交原件哈希一致 |
| R5-05 初始状态 | NEEDS_REVISION | 存在一项未授权冒烟训练 |
| R5-06 真实资产身份 | PASS* | 三类资产与冻结身份一致 |
| R5-07 Owner 授权来源 | **NOT_CLOSED** | 原始授权来源不可独立验证 |
| R5-08 最终执行合同 | PASS | 执行边界及失败语义完整 |

`*` 表示接受包内证据及对应实现，但不代表本轮已访问用户的原始生产机器逐项复算。

---

## 三、核心阻断项：R5-07 Owner 授权来源

这是本轮最重要的问题。

### 3.1 发现的授权证据缺口

送审材料主张：

- 原表单默认 `submit_auth=gated`。
- Owner 主动修改为 `submit_auth=auto`。
- 这意味着所有门禁全绿后，不需要第二次确认，允许自动执行不可逆提交。

这是实质性的授权差异，不是一般配置偏好。

但实际 ZIP 中的 `owner_authorization_source.json` 提供的是：

- 表单 toolCall ID；
- 表单 SHA-256；
- 用户回答记录 ID；
- 用户回答文本；
- 本地 transcript 路径；
- 后续 DESIGN.md 中的签字转录。

**没有提供原始表单内容和原始用户回答记录的完整可核验载荷。**

我另外检查了可用的历史上下文资料，也没有找到能够独立证明这次 `gated → auto` 主动变更的原始表单及回答记录。<MemoryCite />

因此，目前可以确认的是：

1. R5 包内确实登记了 `owner_auto_submit=true`。
2. R5 包内确实登记了 Owner 选择 `auto`。
3. DESIGN.md 与该登记一致。
4. 但这些材料不能独立证明原始 Owner 确实作出了这项不可逆授权。

### 3.2 更重要的是：验证器没有真正验证原始来源

我检查了 `scripts/r5_freeze_verify.py`。

它的 R5-07 检查主要是：

```python
oas.get('owner_auto_submit') is True
and oas.get('approved_candidate_set') == ['CTRL', 'R1']
```

以及：

```python
bool(oas.get('original_source', {}).get('default_vs_answer_delta'))
```

这只能证明本地 JSON 内部声明完整，不能证明原始授权确实存在。

它没有：

- 打开原始 transcript；
- 核验 transcript 的实际 SHA-256；
- 根据原始表单重建默认选项；
- 解析用户回答记录；
- 核验回答 ID 与 parent ID 的关系；
- 独立验证 `submit_auth=auto`。

因此，`FAILS=[]` 并不能证明 R5-07 的授权来源成立。

**这项缺口不能用 DESIGN.md、Owner 授权派生 JSON 或既有 GPT 审查接受记录替代。**

### 3.3 最低整改要求

只需补一个证据闭包，不需要重新设计授权架构。

建议提交：

1. 原始 ask 表单 HTML 或等价原始记录。
2. 原始用户回答记录，完整保留 ID、parent ID、时间及正文。
3. 原始记录字节 SHA-256。
4. 一个独立验证器，从原始记录直接解析 `route`、`submit_auth`、`seed_s1`。
5. 验证器确认表单默认是 `gated`，实际回答为 `auto`，并验证回答记录与原始表单调用的关联。

如果原始记录无法恢复，则需要 Owner 对完整授权范围重新作出明确确认。

不需要改变已经批准的两臂实验设计。

---

## 四、R5-05：未覆盖的 r1-smoke 必须正式处置

这里还有一个需要明确记录的执行纪律问题。

<box border radius="lg" padding={3} gap={2}>
  <row align="center" justify="between">
    **r1-smoke**
    <badge color="warning">未获 SMOKE-01 覆盖</badge>
  </row>
  <title size="2xl" tabularNums>175.1 秒</title>
  <text color="secondary" size="xs">2026-12-20 06:53:36 · budget ledger</text>
  - 配置：`raw_host.py`
  - TS_EVAL：启用
  - 涉及 DEV：100–131
  - run 目录：已删除
  - 导出：未保留
  - 授权：不属于 SMOKE-01
</box>

这一点必须与 `sumo-r1-smoke` 区分：

| 项目 | r1-smoke | sumo-r1-smoke |
|---|---|---|
| 时长 | 175.1s | 164.1s |
| TS_EVAL | 开启 | 关闭 |
| DEV 访问 | 有 | 无 |
| SMOKE-01 | 不覆盖 | 覆盖 |
| 导出保留 | 否 | 是 |

好的一面是，100–131 已经被定义为 DEV 暴露池，SELECTION 和 FINAL 与保守暴露并集保持不相交。

因此，目前没有证据表明这次运行污染了正式 SELECTION 或 FINAL。

但它确实是一次没有被 SMOKE-01 覆盖的训练启动。

**要求：** 在 R5 修订材料中增加正式 deviation disposition，明确：

- 承认该次运行未获 SMOKE-01 授权；
- 保留 budget ledger 原始记录；
- 明确将其作为 DEV 暴露历史处理；
- 确认没有 checkpoint 被用于正式 CTRL/R1 起点；
- 确认没有 SELECTION/FINAL 数据消费。

不要求重新运行，也不要求删除该历史记录。

---

## 五、R5-03 与冻结验证器的两个技术说明

另有两个非独立阻断项，但需要如实更正。

**1. `r5_freeze_verify.py` 不是严格意义上的只读脚本。**

脚本开头声明 READ-ONLY，但实际存在：

```python
os.makedirs(EV, exist_ok=True)
json.dump(..., open(..., 'w'))
```

它会写入或覆盖八类 R5 证据文件。

这不意味着它启动了训练或消费了正式池，但不能称为零写入。

建议改为只读核验与证据生成分离，或者将生成结果写入独立临时目录。

**2. R5-01 的外部依赖没有封装。**

脚本依赖：

```python
R4G_ZIP = '/tmp/SUMO-HE-R4g.zip'
```

并使用多项绝对本地路径。

所以 `exit 0` 是原生产机器环境下的验证结果，不是拿到 R5 ZIP 就可以独立复现的结果。

这需要在交付说明中明确，不需要重做 R4g。

---

## 六、最终整改清单

本轮不要求再做大规模重构。

| 编号 | 整改 | 优先级 |
|---|---|---|
| R5-01 | 提供原始 Owner 表单及回答记录，独立验证 auto 授权 | P0 |
| R5-02 | 对 r1-smoke 作正式 deviation disposition | P1 |
| R5-03 | 修正 freeze verifier 的只读声明或隔离输出 | P2 |
| R5-04 | 披露 R4g ZIP 及绝对路径的外部依赖 | P2 |

**R5-01 关闭之前，不签发任何执行授权。**

---

## 七、机器可读正式裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R5",
  "review_round": 5,
  "verdict": "NEEDS_REVISION",
  "packet": "SUMO-HE-R5.zip",
  "packet_sha256": "efd69c93b6439d831839d9a01d593f61b6761851ed0d2d226ae46b27f1aaea6a",
  "packet_integrity": {
    "zip_members": 112,
    "payload_members": 111,
    "manifest_members": 111,
    "hash_matches": 111,
    "hash_mismatches": 0,
    "bidirectional_closure": true,
    "verdict": "PASS"
  },
  "r4g_admission": "APPROVED",
  "r4_gate_reopened": false,
  "r5_conditions": {
    "R5-01": "PASS_WITH_SCOPE_LIMITATIONS",
    "R5-02": "PASS",
    "R5-03": "PASS_WITH_SCOPE_LIMITATIONS",
    "R5-04": "PASS_WITH_SCOPE_LIMITATIONS",
    "R5-05": "NEEDS_REVISION",
    "R5-06": "PASS_WITH_SCOPE_LIMITATIONS",
    "R5-07": "NOT_CLOSED",
    "R5-08": "PASS"
  },
  "blocking_findings": [
    {
      "id": "P0-R5-OWNER-PROVENANCE",
      "status": "OPEN",
      "reason": "Original ask form and user answer are not independently verifiable from the submitted packet.",
      "required_action": "Provide original form and answer records with byte-level hashes and independently validate route, submit_auth and seed_s1."
    },
    {
      "id": "P1-R5-UNAUTHORIZED-SMOKE",
      "status": "OPEN",
      "reason": "r1-smoke ran outside SMOKE-01 authorization.",
      "required_action": "Record formal deviation disposition and confirm DEV-only exposure, no formal checkpoint reuse and no SELECTION/FINAL consumption."
    }
  ],
  "nonblocking_findings": [
    {
      "id": "R5-VERIFIER-WRITE-SEMANTICS",
      "status": "DISCLOSURE_REQUIRED",
      "reason": "freeze verifier writes generated evidence despite READ-ONLY description."
    },
    {
      "id": "R5-EXTERNAL-DEPENDENCIES",
      "status": "DISCLOSURE_REQUIRED",
      "reason": "R4g ZIP and production paths are external absolute-path dependencies."
    }
  ],
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "implementation_gate": "PASSED",
  "adversarial_gate": "PASSED",
  "formal_training_authorization": "NOT_AUTHORIZED",
  "selection_pool_consumption": "NOT_AUTHORIZED",
  "final_holdout_consumption": "NOT_AUTHORIZED",
  "real_submission_authorization": "NOT_AUTHORIZED",
  "owner_auto_submit_authorization": "NOT_VERIFIED",
  "r5_authorization_file_creation": "NOT_PERMITTED",
  "execution_authorization_effect": "NONE",
  "required_new_training": false,
  "required_new_smoke": false,
  "required_r4_review": false,
  "required_design_changes": false,
  "next_action": "R5_PROVENANCE_AND_DEVIATION_REDELIVERY"
}
```

---

## 八、最终意见

这次送审已经非常接近最终通过。

实验路线、两个训练臂、60分钟预算、S1=1201、MLX、320个 FINAL 任务以及不可逆提交保护，不需要再调整。

我不建议为了两个授权证据问题重开 R3 或 R4。

但也不能把一条本地 JSON 中的 `owner_auto_submit=true` 直接升级为真实的不可逆提交授权。

**当前正式状态：**

- R4：PASSED，7/7 CLOSED。
- R5：NEEDS_REVISION。
- 正式训练：未授权。
- SELECTION：未授权。
- FINAL：未授权。
- 自动提交：未授权。

补齐上述两项后，可以直接重新提交 R5 修订包，针对剩余条件作最终裁决，不需要再走一轮完整的实现与对抗审查。