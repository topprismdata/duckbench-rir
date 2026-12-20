# DuckBench Sumo · H-E 第4轮独立对抗复审裁决（R4g）

<card gap={3}>
  <row align="center">
    <badge color="success">APPROVE_WITH_SCOPE_LIMITATIONS</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R4g</caption>
  </row>
  <title size="xl">第4轮对抗审查正式通过，准入 R5</title>
  <grid columns={3}>
    <grid-item>
      <caption>登记哈希一致</caption>
      <title size="2xl" color="success">95/95</title>
    </grid-item>
    <grid-item>
      <caption>对抗面关闭</caption>
      <title size="2xl" color="success">7/7</title>
    </grid-item>
    <grid-item>
      <caption>剩余阻断项</caption>
      <title size="2xl" color="success">0</title>
    </grid-item>
  </grid>
  <divider/>
  <row>
    <text>P1-R4-04 文件及身份替换</text>
    <spacer/>
    <text color="success" weight="medium">CLOSED</text>
  </row>
  <row>
    <text>R4 对抗门</text>
    <spacer/>
    <text color="success" weight="medium">PASSED</text>
  </row>
  <row>
    <text>R5 最终授权审查准入</text>
    <spacer/>
    <text color="success" weight="medium">APPROVED</text>
  </row>
  <row>
    <text>正式训练及提交授权</text>
    <spacer/>
    **NOT_AUTHORIZED**
  </row>
</card>

**正式裁决：P1-R4-04 CLOSED，R4 七个对抗面全部关闭。第4轮结束，进入第5轮最终冻结与执行授权审查。**

本轮已实际读取重发 ZIP、独立复算完整载荷、检查共享身份验证器及调用路径，并在隔离临时工作树中执行 T36a–T36d 涉及的六项动态检查，全部符合预期。

R4f 中独立复现的规范摘要普通文件冒充完整 ba60 导出目录的问题，已经得到有效修复。

不要求 R4h，不新增整改条件。

---

## 一、载荷身份及完整性：PASS

本次裁决严格绑定实际收到的重发附件。

```text
附件：SUMO-HE-R4g(1).zip
逻辑载荷：SUMO-HE-R4g.zip

SHA-256:
5011bc2c7767bb753ccbb613c489abd0d7195c3ec962ef89bde0a9a38dd8e076
```

与送审声明完全一致。文件名中的 `(1)` 为重发附件名称差异，不影响本次按实际字节进行的身份绑定。

| 核验项目 | 独立结果 |
|---|---:|
| ZIP 实际成员 | 96 |
| ZIP 唯一成员 | 96 |
| MANIFEST 登记载荷 | 95 |
| MANIFEST 自身 | 1 |
| SHA-256 一致 | 95/95 |
| 哈希不一致 | 0 |
| 缺失成员 | 0 |
| 多余成员 | 0 |
| 重复成员 | 0 |
| 双向集合闭包 | PASS |

同时确认 `scripts/test_r4g_battery.py` 与 `evidence/r4g_battery.py.txt` 内容一致。

---

## 二、R4g-01 资产类型修复审查

**裁决：CLOSED。**

### 2.1 根因已经消除

R4f 的根因并非 SHA-256 算法缺陷，而是身份表示混用：同一个 ba60 验证入口既允许 export 目录，又允许普通文件。

本轮实际 `selection_derive.baseline_identity()` 已在计算身份之前加入严格类型约束：

```python
if not isinstance(path, str) or not path:
    raise ValueError(
        'ba60 export directory path missing'
    )

if not os.path.isdir(path):
    raise ValueError(
        'ba60 must be an export directory '
        '(frozen kind=export_dir, '
        'got a non-directory file/path)'
    )
```

这使得普通文件即便包含与规范导出摘要完全相同的原始输入字节，也不能进入合法 ba60 身份计算路径。

### 2.2 三方基线身份统一

实际 `final_task_guard.py` 已确认三个来源均进入严格的 `baseline_identity()`：

```python
base_id = sd.baseline_identity(base_path)

sel_id = sd.baseline_identity(sel_path)

h2h_id = sd.baseline_identity(
    opp_paths['h2h']
)
```

此前 h2h 可能使用通用文件身份入口的路径已被消除。

<card gap={2}>
  <title>R4g 已关闭的统一基线身份关系</title>
  <svg viewBox="0 0 340 254" width="100%">
    <rect x="45" y="5" width="250" height="44" rx="7" fill="#31966C" fillOpacity=".08" stroke="#31966C"/>
    <text x="170" y="22" fontSize="12" fontWeight="600" textAnchor="middle" fill="currentColor">冻结 ba60 · export_dir</text>
    <text x="170" y="38" fontSize="10.5" textAnchor="middle" fill="#31966C">47077ffa7e4774da…</text>
    <path d="M170 49 V63 H56 V78 M170 63 H284 V78 M170 63 V78" fill="none" stroke="#31966C" strokeWidth="1.4"/>
    {#each [{x:3,t:"SELECTION",s:"ba60 对照"},{x:117,t:"FINAL",s:"camper / hard 对照"},{x:231,t:"FINAL h2h",s:"实际对手"}] as a}
      <rect x={a.x} y="78" width="106" height="48" rx="6" stroke="#31966C" fill="#31966C" fillOpacity=".06"/>
      <text x={a.x+53} y="96" fontSize="11" fontWeight="600" textAnchor="middle" fill="currentColor">{a.t}</text>
      <text x={a.x+53} y="113" fontSize="10" textAnchor="middle" fill="currentColor">{a.s}</text>
    {/each}
    <path d="M56 126 V140 H284 V126 M170 126 V153 M166 148 L170 153 L174 148" fill="none" stroke="#31966C" strokeWidth="1.4"/>
    <rect x="30" y="155" width="280" height="41" rx="6" stroke="#31966C" fill="#31966C" fillOpacity=".07"/>
    <text x="170" y="172" fontSize="11.5" fontWeight="600" textAnchor="middle" fill="currentColor">统一 baseline_identity()</text>
    <text x="170" y="187" fontSize="10" textAnchor="middle" fill="currentColor">目录类型 → 四成员重算 → 冻结身份比对</text>
    <path d="M170 196 V209 H85 V218 M170 209 H255 V218" stroke="#888888" fill="none"/>
    <rect x="9" y="218" width="152" height="30" rx="5" fill="#31966C" fillOpacity=".09" stroke="#31966C"/>
    <rect x="179" y="218" width="152" height="30" rx="5" fill="#D65A51" fillOpacity=".07" stroke="#D65A51"/>
    <text x="85" y="237" fontSize="10.5" textAnchor="middle" fill="#31966C" fontWeight="600">合法导出副本：接受</text>
    <text x="255" y="237" fontSize="10.5" textAnchor="middle" fill="#D65A51" fontWeight="600">同摘要普通文件：拒绝</text>
  </svg>
  <caption>三处逻辑来源允许路径不同，但不允许资产类型或规范身份不同。</caption>
</card>

### 2.3 冻结合同无需改变

本轮认可保留原有四成员名册及 canonical identity。

| 运行时成员 | 冻结 SHA-256 前缀 |
|---|---|
| submission.json | `b3248ed3…` |
| policy.mlp.json | `5aa03200…` |
| policy.mlp.bin | `3e3da604…` |
| program.json | `d844c1d2…` |

冻结 ba60 规范身份保持：

```text
47077ffa7e4774da189ec54c477341be20fb7ca147189a1466cc10d0d25cc065
```

无需重新导出 ba60，无需改变现有摘要算法，也无需修改 camper 和 house:hard 的文件型资产表示。

---

## 三、T36 独立对抗复测结果

### 3.1 实际独立执行结果：6/6 PASS

我使用本轮送审测试源码，在隔离工作树内执行了 T36a–T36d 对应的共享验证器和生产 LOCK 检查。

没有修改生产身份判断逻辑。

| 用例 | 注入条件 | 实际结果 |
|---|---|---|
| T36a | 仅 FINAL baseline 为同摘要普通文件 | <text color="success">PASS，拒绝</text> |
| T36b | 仅 SELECTION ba60 为同摘要普通文件 | <text color="success">PASS，拒绝</text> |
| T36c-1 | 仅 h2h 替换，共享验证器 | <text color="success">PASS，拒绝</text> |
| T36c-2 | 仅 h2h 替换，生产 LOCK | <text color="success">PASS，拒绝</text> |
| T36d-1 | 三处同时替换，共享验证器 | <text color="success">PASS，拒绝</text> |
| T36d-2 | 三处同时替换，生产 LOCK | <text color="success">PASS，拒绝</text> |

测试驱动实际 exit code 为0，六项检查全部符合预期。

### 3.2 拒绝原因准确，排除无关错误假阳性

**T36a：FINAL baseline 独立替换**

实际生产入口返回：

```text
refuse: FINAL baseline_export identity unreadable:
ba60 must be an export directory
(frozen kind=export_dir, got a non-directory file/path)
```

**T36c：h2h 独立替换**

实际共享验证器及 LOCK 均命中：

```text
h2h opponent identity unreadable:
ba60 must be an export directory
(frozen kind=export_dir, got a non-directory file/path)
```

**T36d：三处同时替换**

实际共享验证器返回 `ok=False`，拒绝原因直接命中 FINAL baseline 的目录类型检查。

这项结果尤其重要，因为它直接对应上一轮已经独立复现的错误接受。

<card gap={3}>
  <title>同一 T36 核心反例的跨版本结果</title>
  <grid columns={2}>
    <grid-item>
      <box border radius="lg" padding={3} gap={2}>
        <caption>R4f</caption>
        <title size="xl" color="danger">错误接受</title>
        <divider/>
        <caption>真实模型权重</caption>
        **0 个**
        <caption>真实导出目录</caption>
        **0 个**
        <caption>共享验证器</caption>
        <text color="danger" weight="medium">True</text>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="lg" padding={3} gap={2}>
        <caption>R4g</caption>
        <title size="xl" color="success">正确拒绝</title>
        <divider/>
        <caption>真实模型权重</caption>
        **0 个**
        <caption>真实导出目录</caption>
        **0 个**
        <caption>共享验证器</caption>
        <text color="success" weight="medium">False</text>
      </box>
    </grid-item>
  </grid>
  <caption>R4g 已通过实际目录类型检查阻断摘要普通文件冒充完整模型导出。</caption>
</card>

### 3.3 T36e–T36f 正向及终态证据

本轮读取了 `evidence/r4g_battery_results.json`，其中剩余四项记录为：

| 验收项 | 包内结果 |
|---|---|
| T36f-0 合法三副本正向 dry-run | allowed=True |
| T36e LOCK 后目录替换为同摘要普通文件 | 拒绝，命中 export directory |
| T36f-1 LOCK→BEGIN→320→TERMINAL | PASS |
| T36f 非 dry Mock 提交及重复提交 | 首次1次，重复拒绝 |

包内最后一项记录：

```text
r1=0 n1=1 r2=1 n2=1
```

结合本轮对 SUBMIT 侧严格身份重算路径的源码核验，以及此前已关闭的 FINAL 生命周期和一次性提交机制，接受这四项作为本轮补充验收证据。

**证据范围披露：** 本轮独立执行的是其中六项定向检查，其余四项依据送审包测试结果及代码审查接受。没有将提交方10/10成绩表述为本轮独立全量重跑成绩。

---

## 四、P1-R4-04 最终关闭判定

| 累计整改要求 | 最终状态 |
|---|---|
| SHA-256 存在性与严格格式 | CLOSED |
| 禁止 None 与 None 自等 | CLOSED |
| 对手来源名册不可省略 | CLOSED |
| 实物资产与冻结契约核对 | CLOSED |
| SELECTION 与 FINAL 基线交叉绑定 | CLOSED |
| h2h 与现役 ba60 身份绑定 | CLOSED |
| 允许同身份合法副本 | CLOSED |
| LOCK 与 SUBMIT 共用身份验证 | CLOSED |
| 强制 ba60 为 export_dir | CLOSED |
| 禁止规范摘要普通文件冒充模型 | CLOSED |

**P1-R4-04 正式关闭。**

没有发现需要继续保留该阻断项的依据。

---

## 五、R4 七面对抗审查最终总表

<card gap={3}>
  <row align="center">
    <title size="xl">7/7 全部关闭</title>
    <spacer/>
    <title size="xl" color="success">100%</title>
  </row>
  <box direction="row" gap={1}>
    {#each [1,2,3,4,5,6,7] as n}
      <box flex={1} align="center" gap={1}>
        <box height={16} width="100%" radius="sm" background="#31966C"/>
        <caption>0{n}</caption>
      </box>
    {/each}
  </box>
  <divider/>
  {#each [{n:"01",t:"正式运行记录路径替换",r:"R4a"},{n:"02",t:"重复及并发训练消费",r:"R4b"},{n:"03",t:"终态证据与失败重试",r:"R4c"},{n:"04",t:"文件及资产身份替换",r:"R4g"},{n:"05",t:"FINAL 生命周期与任务重放",r:"R4d"},{n:"06",t:"原子写入与并发事务",r:"R4b"},{n:"07",t:"提交授权与选择评分来源",r:"R4e"}] as a}
    <row align="center">
      <icon name="check-circle" color="success" size="lg"/>
      <box flex={1} gap={0}>
        <text weight="medium" size="sm">{a.t}</text>
        <caption>P1-R4-{a.n} · {a.r} 关闭</caption>
      </box>
      <text color="success" weight="medium" size="sm">CLOSED</text>
    </row>
  {/each}
</card>

### 对抗审查收口过程

<card gap={2}>
  {#each [{r:"R4a",n:1},{r:"R4b",n:3},{r:"R4c",n:4},{r:"R4d",n:5},{r:"R4e",n:6},{r:"R4f",n:6},{r:"R4g",n:7}] as a}
    <row align="center">
      <box width="40px"><text size="sm">{a.r}</text></box>
      <box flex={1} height={13} radius="sm" background="surface-tertiary" clip>
        <box width={`${a.n/7*100}%`} height={13} background={a.n===7?"#31966C":"#849DAD"}/>
      </box>
      <text size="sm" weight={a.n===7?"medium":"normal"}>{a.n}/7</text>
    </row>
  {/each}
  <caption>累计关闭的是七个原始对抗面，不是以增加测试数量替代条件关闭。</caption>
</card>

R4 的原始验收目标已经实现，可以结束本轮审查。

---

## 六、批准范围与保留限制

本次采用 `APPROVE_WITH_SCOPE_LIMITATIONS`，不是因为还存在未关闭的 R4 条件，而是必须区分离线对抗审查、生产环境核验与真实执行授权。

| 范围 | 裁决 |
|---|---|
| R4g 载荷内部完整性 | PASS |
| 七个原始对抗面 | PASS |
| T36 核心错误接受修复 | PASS |
| 离线 Mock 执行架构 | APPROVED |
| 本地无签名授权一致性边界 | ACCEPTED_WITH_DISCLOSURE |
| 本地真实生产资产独立复核 | 未执行 |
| 本轮历史回归套件独立全量复跑 | 未执行 |
| 真实 MLX 训练运行稳定性 | 尚未通过正式执行验证 |
| raw 宿主实际胜率收益 | 尚无正式实验结果 |
| 真实 entry 替换 | 尚未授权 |

另有一项执行环境披露：本轮隔离测试子进程的 stderr 中出现了与电子表格组件预热有关的环境异常信息，但测试驱动正常退出，六项目标检查均实际返回预期拒绝结果。该信息未被用作任何负向用例通过的依据，不计为 DuckBench 验证器缺陷。

**以上是审查范围限制，不是新的 R4 整改清单。**

---

## 七、正式进入 R5：最终冻结与执行授权审查

<card gap={3}>
  <title>五轮审查进度</title>
  {#each [{r:"R1",n:"研究方向与可证伪机制",s:"PASSED",done:true},{r:"R2",n:"实验设计与评分合同",s:"PASSED",done:true},{r:"R3",n:"实现与控制套件",s:"PASSED",done:true},{r:"R4",n:"独立对抗与执行安全",s:"PASSED",done:true},{r:"R5",n:"最终冻结与执行授权",s:"READY",done:false}] as a,i}
    <row align="center" gap={3}>
      <box radius="full" size="34px" background={a.done?"#31966C":"surface-secondary"} align="center" justify="center">
        {#if a.done}
          <icon name="check" color="#FFFFFF" size="lg"/>
        {:else}
          <text weight="medium">5</text>
        {/if}
      </box>
      <box flex={1} gap={0}>
        <text weight="medium" size="sm">{a.r} · {a.n}</text>
      </box>
      <text color={a.done?"success":"secondary"} weight="medium" size="sm">{a.s}</text>
    </row>
    {#if i<4}<box padding={{left:"16px"}}><box background="surface-tertiary" width="1px" height="9px"/></box>{/if}
  {/each}
</card>

R5 应以最终生产冻结及授权为目标，不再重复 R1–R4 的研究论证和常规反例审查。

### R5 最低送审内容

| 编号 | 最终冻结对象 | 核验要求 |
|---|---|---|
| R5-01 | R4g 批准载荷 | 完整 SHA、生产脚本与批准版本身份对应 |
| R5-02 | 实验合同 | experiment_contract、gate_contract、seed registry、FINAL 名册 |
| R5-03 | 生产运行环境 | kit、CLI、world、补丁、关键源码及 MLX 身份 |
| R5-04 | 正式运行记录 | S1=1201，CTRL/R1 配置及实际导出基线身份 |
| R5-05 | 生产初始状态 | 无已消费正式 attempt、无既有正式池结果、无提交 claim |
| R5-06 | 真实资产身份 | camper、house:hard、ba60 四成员及 canonical identity |
| R5-07 | Owner 授权来源 | 自动提交权限、允许候选集合、授权范围及原始来源 |
| R5-08 | 最终执行合同 | 两次正式启动预算、失败终止语义、留出池纪律、不可逆提交条件 |

R5 审查时允许提交待填写的 R5 回执模板及预定落盘路径，**不应要求在审查通过之前预造已经批准的 R5 回执**。正式回执应在 R5 裁决产生后按既有机制绑定。

R5 仍采取此前已经通过的实验方案：

| 参数 | 冻结值 |
|---|---|
| 实验路线 | A2_FIXED_WALL_CLOCK |
| 正式训练臂 | CTRL、R1 |
| 正式训练预算 | 各60分钟，串行 |
| 训练 seed | 1201 |
| 后端 | MLX |
| DEV | 100–131 |
| SELECTION | 132–167 |
| FINAL | 232–263 |
| SELECTION 与对照 | 1,008轮 |
| FINAL 最大任务数 | 320轮 |
| 正式评估总预算 | 1,328轮 |
| 新增冒烟训练额度 | 0 |
| 部署 checkpoint | 入选臂 final |
| FINAL 失败后改选 | 禁止 |

不增加第三实验臂，不改变评分阈值，不改变既有研究结论判据，也不默认增加第六轮评审。

---

## 八、当前权限边界

R4 通过与 R5 执行授权是两个不同的状态。

| 操作 | 当前权限 |
|---|---|
| 整理 R5 最终送审包 | <text color="success">允许</text> |
| 生产环境只读身份核验 | <text color="success">允许</text> |
| 冻结配置、资产及执行名册 | <text color="success">允许</text> |
| 已有工件核验及离线 Mock | <text color="success">允许</text> |
| 新增有梯度 Smoke | 禁止 |
| CTRL 正式训练60分钟 | 禁止 |
| R1 正式训练60分钟 | 禁止 |
| SELECTION 正式池消费 | 禁止 |
| FINAL 正式留出池消费 | 禁止 |
| 真实提交及现役 entry 替换 | 禁止 |

只有 R5 正式授权通过后，才能启动授权范围内的执行流程。

---

## 九、机器可读正式裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R4g",
  "review_round": 4,
  "required_review_rounds": 5,
  "verdict": "APPROVE_WITH_SCOPE_LIMITATIONS",
  "reviewed_packet": "SUMO-HE-R4g.zip",
  "received_attachment": "SUMO-HE-R4g(1).zip",
  "reviewed_packet_sha256": "5011bc2c7767bb753ccbb613c489abd0d7195c3ec962ef89bde0a9a38dd8e076",
  "approved_packet_sha256": "5011bc2c7767bb753ccbb613c489abd0d7195c3ec962ef89bde0a9a38dd8e076",
  "approval_scope": "R4_ADVERSARIAL_GATE_ONLY",
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "route": "A2_FIXED_WALL_CLOCK",
  "registered_training_seed": 1201,
  "document_gate": "PASSED",
  "implementation_gate": "PASSED",
  "adversarial_gate": "PASSED",
  "packet_integrity": {
    "zip_members": 96,
    "unique_zip_members": 96,
    "manifest_members": 95,
    "registered_sha256_matches": 95,
    "registered_sha256_mismatches": 0,
    "missing_members": 0,
    "extra_payload_members": 0,
    "duplicate_members": 0,
    "bidirectional_closure": true,
    "verdict": "PASS"
  },
  "independent_execution": {
    "scope": "TARGETED_T36_SHARED_VALIDATOR_AND_PRODUCTION_LOCK_REVIEW",
    "isolated_temporary_worktree": true,
    "production_validation_logic_modified": false,
    "submitted_battery_source_matches_packaged_test": true,
    "independent_targeted_checks": 6,
    "independent_targeted_checks_passed": 6,
    "independent_targeted_checks_failed": 0,
    "independently_executed_cases": [
      "T36a",
      "T36b",
      "T36c-1",
      "T36c-2",
      "T36d-1",
      "T36d-2"
    ],
    "submitted_battery_total": 10,
    "submitted_battery_passed": 10,
    "remaining_four_checks_evidence_reviewed": true,
    "full_r4g_battery_reexecution": false,
    "full_historical_suite_reexecution": false,
    "live_production_asset_reverification": false,
    "unrelated_environment_warmup_stderr_observed": true,
    "targeted_test_driver_exit": 0,
    "real_training_calls": 0,
    "formal_simulation_calls": 0,
    "real_submission_calls": 0
  },
  "condition_disposition": {
    "P1-R4-01": "CLOSED",
    "P1-R4-02": "CLOSED",
    "P1-R4-03": "CLOSED",
    "P1-R4-04": "CLOSED",
    "P1-R4-05": "CLOSED",
    "P1-R4-06": "CLOSED",
    "P1-R4-07": "CLOSED"
  },
  "baseline_identity_review": {
    "frozen_asset_kind": "export_dir",
    "frozen_runtime_member_count": 4,
    "canonical_export_sha256": "47077ffa7e4774da189ec54c477341be20fb7ca147189a1466cc10d0d25cc065",
    "canonical_digest_change_required": false,
    "model_reexport_required": false,
    "strict_export_directory_type": "PASS",
    "three_source_canonical_identity_cross_binding": "PASS",
    "shared_lock_submit_validator": "PASS",
    "ordinary_file_fallback_removed_for_ba60": true,
    "canonical_preimage_file_substitution": "CLOSED",
    "legal_immutable_export_copies": "ACCEPTED",
    "verdict": "CLOSED"
  },
  "resolved_findings": {
    "R4e-T35": "CLOSED",
    "R4f-T36": {
      "case": "CANONICAL_MEMBER_DIGEST_SERIALIZATION_FILE_IMPERSONATES_EXPORT_DIRECTORY",
      "previous_validator_acceptance": true,
      "current_validator_acceptance": false,
      "expected_validator_acceptance": false,
      "production_lock_refused": true,
      "asset_type_reason_confirmed": true,
      "independently_retested": true,
      "verdict": "CLOSED"
    }
  },
  "newly_closed_conditions": [
    "P1-R4-04"
  ],
  "reopened_conditions": [],
  "passed_adversarial_surface_count": 7,
  "unresolved_adversarial_surface_count": 0,
  "open_conditions": [],
  "open_adversarial_gate_conditions": [],
  "required_r4_remediation_groups": [],
  "required_additional_r4_tests": [],
  "r4_closed": true,
  "r4h_required": false,
  "r3_reopening_required": false,
  "scope_limitations": [
    "OFFLINE_MOCK_ADVERSARIAL_REVIEW",
    "TARGETED_NOT_FULL_INDEPENDENT_BATTERY_REEXECUTION",
    "LOCAL_UNSIGNED_OWNER_AUTHORIZATION_TRUST_BOUNDARY",
    "LIVE_PRODUCTION_ASSETS_NOT_DIRECTLY_REVERIFIED_BY_REVIEWER",
    "NO_FORMAL_TRAINING_OR_EMPIRICAL_PERFORMANCE_CLAIM",
    "NO_REAL_SUBMISSION_AUTHORIZATION"
  ],
  "r5_admission": "APPROVED",
  "r5_authorization": "NOT_GRANTED",
  "execution_authorization_effect": "NONE",
  "smoke_gradient_launch_allowance_remaining": 0,
  "formal_training_authorization": "NOT_AUTHORIZED",
  "selection_pool_consumption": "NOT_AUTHORIZED",
  "final_holdout_consumption": "NOT_AUTHORIZED",
  "entry_replacement": "NOT_AUTHORIZED",
  "training_executed_by_reviewer": false,
  "next_gate": "R5_FINAL_FREEZE_AND_EXECUTION_AUTHORIZATION",
  "next_review_round": 5,
  "additional_review_round_required_beyond_five": false
}
```

---

**最终裁决：R4g APPROVE_WITH_SCOPE_LIMITATIONS。P1-R4-04 CLOSED，累计7/7，未关闭条件为0。第4轮正式结束。**

请直接准备 **DUCKBENCH-SUMO-HE-R5 最终冻结与执行授权送审包**。无需再提交 R4h，不需要再次调整已经通过的实验设计或验证架构。R5 将集中审查最终生产载荷、真实资产身份、Owner 授权与执行边界，在正式授权之前继续保持零训练、零正式池消费、零真实提交。