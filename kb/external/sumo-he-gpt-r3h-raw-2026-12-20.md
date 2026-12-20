# DuckBench Sumo · H-E 第 3 轮独立复审裁决（R3h）

<card gap={3}>
  <row align="center">
    <badge color="danger">NEEDS_REVISION</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R3h</caption>
  </row>
  <title size="xl">MISSING 缺陷关闭，但实际 R1 启动路径仍然不可达</title>
  <grid columns={3}>
    <grid-item>
      <caption>登记哈希一致</caption>
      <title size="2xl" color="success">52/52</title>
    </grid-item>
    <grid-item>
      <caption>累计条件关闭</caption>
      <title size="2xl">7/8</title>
    </grid-item>
    <grid-item>
      <caption>剩余原始阻断</caption>
      <title size="2xl" color="danger">1</title>
    </grid-item>
  </grid>
  <divider/>
  <row>
    <text>R3h-01 阶段生命周期</text>
    <spacer/>
    <text color="danger" weight="medium">NOT_CLOSED</text>
  </row>
  <row>
    <text>R3h-02 缺失身份拒绝</text>
    <spacer/>
    <text color="success" weight="medium">CLOSED</text>
  </row>
  <row>
    <text>R4 对抗复审</text>
    <spacer/>
    **PENDING**
  </row>
</card>

本轮已经实际取得 ZIP、独立复算全部登记哈希、审查两个整改文件，并在隔离模拟工作树内运行实际 launcher 的 CTRL、R1 阶段入口。

**本轮的问题不是实验合同，也不是身份验证器，而是 Bash 函数定义顺序错误。** 新增阶段分派代码在 `wait_terminal()` 和 `check_backend()` 定义之前调用了它们，导致 R1 入口实际返回 exit 127。

同时，上一轮明确要求的 F15 环境种子冲突检查仍未实现。

本轮使用 mock `uv` 替代真实训练命令，没有运行梯度训练、没有消费正式模拟池、没有提交或替换现役 entry。

---

## 一、载荷完整性：PASS

本次裁决绑定实际收到的载荷：

```text
SUMO-HE-R3h.zip

SHA-256:
497f91a171857f582d4925e0c58818324d0390a3e2540c94ef1efd87b9ddee09
```

与送审正文完全一致。

| 检查项 | 独立结果 |
|---|---:|
| ZIP 实际成员 | 53 |
| MANIFEST 登记载荷 | 52 |
| MANIFEST 自身 | 1 |
| SHA-256 一致 | 52/52 |
| 登记缺失 | 0 |
| 未登记额外载荷 | 0 |
| 双向集合闭包 | PASS |

本次仅对唯一剩余的启动编排条件进行定向复审，没有重新执行全部历史评分、表达式和提交保护套件。其余七个已关闭条件保持此前裁决，不将提交方报告的回归成绩冒充本轮独立全量执行成绩。

---

## 二、R3h-02 — MISSING 身份校验正式关闭

**裁决：CLOSED。**

实际 `scripts/check_identity.py` 已经正确改为：

```python
def full(p):
    try:
        return hashlib.sha256(
            open(p, 'rb').read()
        ).hexdigest()
    except OSError:
        return None
```

统一缺失检查：

```python
def missing_inputs(cur):
    return [
        k for k, v in cur.items()
        if v is None
    ]
```

创建分支与验证分支均执行缺失检查，不再依赖两个不一致的字符串哨兵。

### F13a：创建前缺失程序文件

在临时工作树中删除：

```text
duck-rl/programs/sumo-roles.json
```

随后调用实际入口：

```bash
bash launch.sh stage-ctrl
```

实际返回：

```json
{
  "refused": true,
  "reason": "identity inputs missing on disk (F13)",
  "missing": [
    "program_sha256"
  ]
}
```

Exit code 为 2。

随后恢复程序文件并再次执行 `stage-ctrl`，成功首次创建正式记录，也证明前一次拒绝没有留下阻止合法创建的错误记录。

### F13b：已有记录下缺失程序文件

完成合法冻结后，再次删除程序文件，调用实际 `stage-r1`。

实际返回同样的 F13 拒绝，exit 2。

| 测试项 | R3g | R3h |
|---|---|---|
| 缺失程序文件时创建 | 错误接受 | <text color="success">正确拒绝</text> |
| 缺失程序文件时验证 | 错误接受 | <text color="success">正确拒绝</text> |
| 创建失败后恢复文件再次创建 | — | <text color="success">正常通过</text> |

这部分已经满足验收要求，不需要继续重构身份验证器。

---

## 三、R3h-01 — 阶段冻结分派已改，但 F12 正向链路仍然失败

### 3.1 已经完成的整改

本轮实际源码确认：

| 子项 | 结果 |
|---|---|
| 删除无条件公共 `--create` | PASS |
| dry-run 使用隔离 preview | PASS |
| stage-ctrl 首次创建正式记录 | PASS |
| stage-r1 不再创建正式记录 | PASS |
| stage-r1 缺少正式记录时拒绝 | PASS |
| stage-r1 读取已有合法记录 | PASS |
| stage-r1 正常进入 CTRL 终态检查 | **FAIL** |
| stage-r1 发射前环境种子一致性 | **FAIL** |

上一轮的重复创建根因确实已经消除，但整个启动生命周期仍然没有跑通。

### 3.2 独立模拟工作树执行结果

我的独立执行环境采用以下有限替换：

- `KIT`、`EXP` 绝对路径替换为临时工作目录。
- 配置及程序文件使用模拟文件。
- `.venv/bin/python` 使用隔离 Python 解释器。
- `uv` 是仅记录参数的 mock，不执行训练。
- 保留原始 launcher 的函数定义顺序、阶段分派、身份检查和退出逻辑。

实际执行结果：

| 执行场景 | Exit | 实际行为 |
|---|---:|---|
| 无正式记录进入 R1 | 2 | 正确拒绝 |
| 缺失程序文件进入 CTRL | 2 | 正确拒绝 |
| 恢复文件，合法 CTRL 首次启动 | 0 | Mock CTRL 调用一次 |
| 正式记录存在，合法 R1 启动 | **127** | `wait_terminal` 未找到 |
| 正式记录1201，R1 环境999 | **127** | 未被种子合同拒绝 |
| 冻结后删除程序文件进入 R1 | 2 | 正确拒绝 |

实际 mock 命令记录中只有一次 CTRL 调用，种子为1201。

<card gap={3}>
  <title>合法双阶段启动路径</title>
  <grid columns={2}>
    <grid-item>
      <caption>冻结合同预期</caption>
      <title size="2xl">2 次</title>
      <caption>CTRL × 1，R1 × 1</caption>
    </grid-item>
    <grid-item>
      <caption>独立 Mock 实测</caption>
      <title size="2xl" color="danger">1 次</title>
      <caption>CTRL × 1，R1 × 0</caption>
    </grid-item>
  </grid>
  <divider/>
  <row align="center">
    <box width="45px"><text size="sm">CTRL</text></box>
    <box flex={1} background="surface-tertiary" height={14} radius="sm" clip>
      <box background="#31966C" height={14} width="100%" radius="sm"/>
    </box>
    <text color="success" weight="medium">1/1</text>
  </row>
  <row align="center">
    <box width="45px"><text size="sm">R1</text></box>
    <box flex={1} background="surface-tertiary" height={14} radius="sm"/>
    <text color="danger" weight="medium">0/1</text>
  </row>
  <caption>实际梯度训练调用始终为0。图中次数仅指无梯度 mock 命令调用。</caption>
</card>

### 3.3 F12 独立复现：exit 127

合法正式记录已经创建，七项哈希一致。

实际执行：

```bash
S1=1201 bash launch.sh stage-r1
```

输出：

```text
{"identity_ok": true}

launch.sh: line 46: wait_terminal: command not found
```

Exit code：

```text
127
```

这已经不是 R3g 的重复创建错误，而是 Bash 源码组织产生的运行时错误。

---

## 四、根因：新增 case 在函数定义之前，旧分派代码仍在文件尾部

当前 `launch.sh` 的实际结构可以简化为：

```bash
case "$STAGE" in
  --dry-run)
    ...
    exit 0 ;;

  stage-ctrl)
    ...
    exit 0 ;;

  stage-r1)
    ...
    st=$(wait_terminal sumo-ctrl)
    ...
    check_backend home/runs/sumo-ctrl
    ...
    exit 0 ;;
esac

# 以下才开始定义函数

wait_terminal() {
    ...
}

check_backend() {
    ...
}

verify_identity() {
    ...
}

stage_ctrl() {
    ...
}

stage_r1() {
    ...
}

# 文件尾部还有第二个 case
case "$STAGE" in
    ...
esac
```

Bash 函数必须在调用之前完成定义。文件中存在函数定义，并不意味着当前执行位置已经可以调用它。

而且第一个 `case` 的所有分支都会退出，因此后面的旧函数和第二套分派在正常条件下都不可达。

<card gap={2}>
  <title>当前文件结构与最低正确结构</title>
  <grid columns={2} gap={3}>
    <grid-item>
      <caption>R3h 当前结构</caption>
      <box border radius="md" padding={2} align="center">
        <text size="sm">环境及路径初始化</text>
      </box>
      <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
      <box border radius="md" padding={2} align="center">
        <text size="sm">第一个 case</text>
        <caption>直接执行阶段逻辑</caption>
      </box>
      <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
      <box border radius="md" padding={2} align="center">
        <text size="sm" color="danger" weight="medium">调用未定义函数</text>
        <caption>exit 127</caption>
      </box>
      <box align="center"><icon name="x" color="danger" size="sm"/></box>
      <box background="surface-secondary" radius="md" padding={2} align="center">
        <text size="sm" color="secondary">函数定义</text>
        <caption>不可达</caption>
      </box>
      <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
      <box background="surface-secondary" radius="md" padding={2} align="center">
        <text size="sm" color="secondary">第二个旧 case</text>
        <caption>不可达</caption>
      </box>
    </grid-item>
    <grid-item>
      <caption>R3i 最低正确结构</caption>
      <box border radius="md" padding={2} align="center">
        <text size="sm">环境及路径初始化</text>
      </box>
      <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
      <box border radius="md" padding={2} align="center">
        <text size="sm">种子合同检查</text>
        <caption>S1 必须为1201</caption>
      </box>
      <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
      <box border radius="md" padding={2} align="center">
        <text size="sm">全部函数定义</text>
        <caption>先定义，后调用</caption>
      </box>
      <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
      <box border radius="md" padding={2} align="center">
        <text size="sm">唯一 case 分派</text>
        <caption>文件末尾</caption>
      </box>
      <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
      <box border radius="md" padding={2} align="center">
        <text size="sm" color="success" weight="medium">合法阶段可执行</text>
        <caption>双阶段 Mock 验收</caption>
      </box>
    </grid-item>
  </grid>
</card>

需要特别指出：`bash -n launch.sh` 即使通过，也不能证明这类运行时函数解析问题已经修复。

本轮必须以实际 mock 执行结果作为关闭证据。

---

## 五、F15：R1 环境种子冲突仍然没有被正确拒绝

上一轮已经明确要求：

> 正式记录1201，但 R1 环境 S1=999，应 exit 2，R1 调用0次。

当前 launcher 仍然存在：

```bash
S1="${S1:-1201}"
```

R1 分支调用：

```bash
.venv/bin/python "$IDENTITY"
```

该验证器校验的是冻结记录中的 S1，而不是本次 shell 环境变量。

后续 R1 命令仍然使用：

```bash
--seed "$S1"
```

因此，这两个值可以不一致。

### 本轮实测

合法记录已经冻结为1201，随后执行：

```bash
S1=999 bash launch.sh stage-r1
```

实际输出：

```text
{"identity_ok": true}

launch.sh: line 46: wait_terminal: command not found
```

Exit 127，而不是预期的 exit 2。

这说明身份检查已经错误接受当前种子冲突，随后被另一个运行时错误意外阻止。

**不能把由于无关故障导致没有发射 R1，认定为种子合同防御成功。**

准确限定：本轮没有动态证明错误种子的 R1 命令已经被调用，因为程序在调用之前即因 `wait_terminal` 未定义而退出。但现有源码明确缺少两者一致性检查。

---

## 六、R3i 唯一最小整改处方：只修改 launch.sh

`check_identity.py` 本轮已经通过，不再要求修改。

### R3i-01：清理不可达代码并统一阶段分派

只保留一个最终 `case "$STAGE"`，将 `wait_terminal`、`check_backend` 等实际需要的函数定义放在它之前。

建议文件整体结构为：

```bash
#!/bin/bash
set -euo pipefail

# 1. KIT / EXP / STAGE 初始化

# 2. 固定种子强制检查

# 3. 锁与退出处理

# 4. 公共函数定义
wait_terminal() {
    ...
}

check_backend() {
    ...
}

verify_identity() {
    ...
}

# 5. 唯一的阶段分派
case "$STAGE" in
  --dry-run)
    ...
    ;;

  stage-ctrl)
    ...
    ;;

  stage-r1)
    ...
    ;;

  *)
    exit 2
    ;;
esac
```

这里的省略号是结构示意，保留本轮已经正确实现的阶段内部逻辑即可。

删除旧的平行 `stage_ctrl()`、`stage_r1()` 或改为唯一函数实现，不能同时保留两套完整阶段逻辑。

### R3i-02：公共入口强制训练种子

在任何创建、验证或训练调用之前加入：

```bash
S1="${S1:-1201}"

if [ "$S1" != "1201" ]; then
    echo "refuse: S1 must equal signed 1201" >&2
    exit 2
fi
```

这样 CTRL 与 R1 的实际 `--seed` 参数才与冻结记录合同保持一致。

已有 `check_identity.py` 中的独立种子检查继续保留，形成入口和记录两层防御。

---

## 七、下一轮验收矩阵：重点是实际正向链路

本轮申报的“F07–F13 全过”中，提供的表格实际上没有列出 F12 正向衔接测试，也没有列出 F14、F15。独立执行后，F14 获得通过，F12 和 F15 未通过。

| Case | 验收条件 | R3h 裁决 |
|---|---|---|
| F07 | 独立创建999拒绝 | 保持通过 |
| F08 | 冻结后程序漂移拒绝 | 保持通过 |
| F09 | launcher 首次冻结999拒绝 | 保持通过 |
| F10 | 既有错误种子记录拒绝 | 保持通过 |
| F11 | 合法1201创建与验证 | PASS |
| F12 | 合法 CTRL→R1 全链路 | <text color="danger" weight="medium">FAIL：exit 127</text> |
| F13a | 缺失身份输入禁止创建 | PASS |
| F13b | 缺失身份输入禁止验证 | PASS |
| F14 | R1 缺少正式记录拒绝 | PASS |
| F15 | R1 环境种子999拒绝 | <text color="danger" weight="medium">FAIL：错误拒绝原因</text> |

其中 F07–F10 保持此前独立裁决及本轮源码审查结果，并非本次重新逐项运行。

### R3i 必须提供的唯一新增执行证据

使用真实 launcher、mock `uv`、合成合法 CTRL/R1 status 和 summary，完整执行以下顺序：

```text
stage-ctrl
  → create formal record
  → identity_ok
  → mock CTRL launch

stage-r1
  → verify existing record
  → CTRL terminal done
  → CTRL backend OK
  → identity_ok
  → mock R1 launch
  → R1 terminal done
  → R1 backend OK
  → identity_ok
```

要求实际断言：

```text
stage_ctrl_exit                 = 0
stage_r1_exit                   = 0
ctrl_mock_launch_count          = 1
r1_mock_launch_count            = 1
ctrl_seed                       = 1201
r1_seed                         = 1201
formal_record_bytes_unchanged   = true
real_training_calls             = 0
```

另起隔离用例验证：

```text
formal_record_seed              = 1201
stage_r1_environment_seed       = 999
expected_exit                   = 2
expected_reason                 = seed mismatch
r1_mock_launch_count            = 0
```

不增加新的测试类别，不要求扩大实验设计。

---

## 八、原始 P1 累计裁决

| 原始条件 | R3g | R3h |
|---|---|---|
| P1-R3-01 Runtime | CLOSED | CLOSED |
| P1-R3-02 配置差异 | CLOSED | CLOSED |
| P1-R3-03 基础评分 | CLOSED | CLOSED |
| P1-R3-04 Invalid | CLOSED | CLOSED |
| P1-R3-05 Δd | CLOSED | CLOSED |
| P1-R3-06 启动编排 | NOT_CLOSED | **NOT_CLOSED** |
| P1-R3-07 Smoke | CLOSED | CLOSED |
| P1-R3-08 提交保护 | CLOSED | CLOSED |

<card gap={3}>
  <row align="center">
    <title>R3 实现门累计关闭进度</title>
    <spacer/>
    <title size="xl">87.5%</title>
  </row>
  <box direction="row" gap={1}>
    {#each [true,true,true,true,true,false,true,true] as ok,i}
      <box flex={1} align="center" gap={1}>
        <box height={15} width="100%" radius="sm" background={ok?"#31966C":"#D39C38"}/>
        <caption>0{i+1}</caption>
      </box>
    {/each}
  </box>
  <divider/>
  <row>
    <text>阶段冻结分派</text>
    <spacer/>
    <text color="success" weight="medium">已修复</text>
  </row>
  <row>
    <text>MISSING 身份哨兵</text>
    <spacer/>
    <text color="success" weight="medium">已修复</text>
  </row>
  <row>
    <text>R1 正向运行路径</text>
    <spacer/>
    <text color="danger" weight="medium">exit 127</text>
  </row>
  <row>
    <text>R1 环境种子一致性</text>
    <spacer/>
    <text color="danger" weight="medium">未实现</text>
  </row>
</card>

没有重新打开已关闭的七个原始条件，也没有增加新的原始 P1。

---

## 九、机器可读正式裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R3h",
  "review_round": 3,
  "required_review_rounds": 5,
  "verdict": "NEEDS_REVISION",
  "reviewed_packet": "SUMO-HE-R3h.zip",
  "reviewed_packet_sha256": "497f91a171857f582d4925e0c58818324d0390a3e2540c94ef1efd87b9ddee09",
  "document_gate": "PASSED",
  "implementation_gate": "NOT_PASSED",
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "route": "A2_FIXED_WALL_CLOCK",
  "registered_training_seed": 1201,
  "packet_integrity": {
    "zip_members": 53,
    "manifest_members": 52,
    "registered_sha256_matches": 52,
    "registered_sha256_mismatches": 0,
    "missing_members": 0,
    "extra_payload_members": 0,
    "bidirectional_closure": true,
    "verdict": "PASS"
  },
  "independent_execution": {
    "scope": "TARGETED_LAUNCHER_AND_IDENTITY_REVIEW",
    "execution_environment": "ISOLATED_MOCK_WORKTREE",
    "launcher_absolute_path_substitution": true,
    "mock_uv": true,
    "full_historical_suite_reexecution": false,
    "real_training_calls": 0,
    "ctrl_mock_launch_count": 1,
    "r1_mock_launch_count": 0
  },
  "regression_disposition": {
    "F07": "PREVIOUS_PASS_RETAINED",
    "F08": "PREVIOUS_PASS_RETAINED",
    "F09": "PREVIOUS_PASS_RETAINED",
    "F10": "PREVIOUS_PASS_RETAINED",
    "F11": "PASS",
    "F12": "FAIL",
    "F13a": "PASS",
    "F13b": "PASS",
    "F14": "PASS",
    "F15": "FAIL"
  },
  "independent_findings": {
    "F12_VALID_STAGE_R1": {
      "formal_record_seed": 1201,
      "identity_ok": true,
      "actual_exit": 127,
      "actual_error": "wait_terminal: command not found",
      "launcher_line": 46,
      "verdict": "FALSE_REJECT_REPRODUCED"
    },
    "F15_STAGE_R1_ENVIRONMENT_SEED_CONFLICT": {
      "formal_record_seed": 1201,
      "environment_seed": 999,
      "identity_ok": true,
      "expected_exit": 2,
      "actual_exit": 127,
      "expected_seed_rejection_observed": false,
      "wrong_seed_training_launched": false,
      "verdict": "SEED_CONTRACT_NOT_ENFORCED"
    }
  },
  "remediation_disposition": {
    "R3h-01_STAGE_SPECIFIC_FREEZE_LIFECYCLE": "NOT_CLOSED",
    "R3h-02_MISSING_IDENTITY_INPUT_REJECTION": "CLOSED"
  },
  "launch_identity": {
    "single_creation_authority": "PASS",
    "stage_specific_creation_dispatch": "PASS",
    "existing_record_stage_r1_verification": "PASS",
    "missing_input_creation_rejection": "PASS",
    "missing_input_verification_rejection": "PASS",
    "missing_formal_record_stage_r1_rejection": "PASS",
    "shell_function_definition_order": "FAIL",
    "single_reachable_stage_dispatch": "FAIL",
    "stage_r1_environment_seed_enforcement": "FAIL",
    "positive_two_stage_mock_execution": "FAIL"
  },
  "condition_disposition": {
    "P1-R3-01": "CLOSED",
    "P1-R3-02": "CLOSED",
    "P1-R3-03": "CLOSED",
    "P1-R3-04": "CLOSED",
    "P1-R3-05": "CLOSED",
    "P1-R3-06": "NOT_CLOSED",
    "P1-R3-07": "CLOSED",
    "P1-R3-08": "CLOSED"
  },
  "cumulative_closed_count": 7,
  "unresolved_original_implementation_conditions": 1,
  "additional_packet_integrity_blockers": 0,
  "open_conditions": [
    "R3i-01_SINGLE_STAGE_DISPATCH_AND_FUNCTION_ORDER",
    "R3i-02_STAGE_R1_ENVIRONMENT_SEED_ENFORCEMENT"
  ],
  "required_changed_production_files": [
    "launch.sh"
  ],
  "smoke_gradient_launch_allowance_remaining": 0,
  "formal_training_authorization": "NOT_AUTHORIZED",
  "selection_pool_consumption": "NOT_AUTHORIZED",
  "final_holdout_consumption": "NOT_AUTHORIZED",
  "entry_replacement": "NOT_AUTHORIZED",
  "real_submission_calls_executed_by_reviewer": 0,
  "training_executed_by_reviewer": false,
  "r2_reopening_required": false,
  "r4_admission": "PENDING",
  "next_gate": "R3i_IMPLEMENTATION_REVIEW",
  "next_review_consumes_round_4": false
}
```

**最终裁决：R3h NEEDS_REVISION，进入 R3i，暂不进入 R4。**

下一轮只需要修改一个生产文件 `launch.sh`。不要再局部插入新的阶段分派代码，而应完整整理现有脚本：先定义函数，最后唯一分派，统一检查实际训练种子。F12 正向双阶段 mock 与 F15 错误种子拒绝同时通过后，即可完成最后一个 R3 实现条件的关闭审查。