# DuckBench Sumo · H-E 第 3 轮独立复审裁决（R3g）

<card gap={3}>
  <row align="center">
    <badge color="danger">NEEDS_REVISION</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R3g</caption>
  </row>
  <title size="xl">种子绕过已关闭，但实际启动器无法正常衔接 CTRL 与 R1</title>
  <grid columns={3}>
    <grid-item>
      <caption>登记哈希一致</caption>
      <title size="2xl" color="success">51/51</title>
    </grid-item>
    <grid-item>
      <caption>F07–F11</caption>
      <title size="2xl" color="success">5/5</title>
    </grid-item>
    <grid-item>
      <caption>累计条件关闭</caption>
      <title size="2xl">7/8</title>
    </grid-item>
  </grid>
  <divider/>
  <row>
    <text>R3g-01 种子合同</text>
    <spacer/>
    <text color="success" weight="medium">CLOSED</text>
  </row>
  <row>
    <text>P1-R3-06 启动编排</text>
    <spacer/>
    <text color="danger" weight="medium">NOT_CLOSED</text>
  </row>
  <row>
    <text>R4 对抗复审</text>
    <spacer/>
    **PENDING**
  </row>
</card>

本轮已实际读取 ZIP、独立复算全部登记文件哈希、审查启动器及身份验证器源码，并在隔离模拟工作树中独立执行 F07–F11，以及两个补充反例。

**上一轮 F09、F10 已经真正修复。** 但删除平行创建逻辑后，`launch.sh` 将 `--create` 放在了所有阶段的公共入口，导致正常的第二阶段启动必然因记录已经冻结而被拒绝。

此外，提交声明中的 MISSING 防御性修正，实际源码没有正确实现。

两个问题均已独立复现，不需要真实训练即可修复和验证。

---

## 一、载荷完整性核验

本轮裁决绑定实际收到的文件：

```text
SUMO-HE-R3g.zip

SHA-256:
dfc59ce41cb4d35f989eb78c8b9290a2b7fc9f4709e5fd1ae4cb0f1c6107fe0f
```

与送审声明完全一致。

| 检查项 | 独立结果 |
|---|---:|
| ZIP 实际成员 | 52 |
| ZIP 唯一成员 | 52 |
| MANIFEST 登记载荷 | 51 |
| MANIFEST 自身 | 1 |
| SHA-256 一致 | 51/51 |
| 登记缺失 | 0 |
| 多余载荷 | 0 |
| 双向集合闭包 | PASS |

载荷完整性保持通过。

本轮按照唯一剩余整改面的范围进行定向复审，没有重新执行全部七个申报套件。因此，七套件全绿属于提交方报告结果，不计为本轮独立全量复跑结果。

---

## 二、F07–F11 验收矩阵：全部通过

独立测试环境采用临时工作树，替换 launcher 中硬编码的 `KIT` 和 `EXP` 绝对路径，使用模拟配置文件、程序文件以及真实包内验证器。没有修改种子合同、冻结逻辑和身份判断代码。

| Case | 测试内容 | 实际 Exit | 裁决 |
|---|---|---:|---|
| F07 | 独立创建 S1=999 | 2 | <text color="success">PASS</text> |
| F08 | 冻结后修改程序文件 | 2 | <text color="success">PASS</text> |
| F09 | 实际 launcher dry-run 首次冻结999 | 2 | <text color="success">PASS</text> |
| F10 | 既有记录 S1=999，哈希一致 | 2 | <text color="success">PASS</text> |
| F11 | 首次创建1201并验证 | 0 / 0 | <text color="success">PASS</text> |

### F09：上一轮实际入口绕过已关闭

独立执行：

```bash
S1=999 bash launch.sh --dry-run
```

实际返回：

```json
{
  "refused": true,
  "reason": "first-freeze S1=999 != signed 1201 (F07)"
}
```

Exit code 为 2。

旧的内嵌 `rec=dict(...)` 平行创建逻辑已经删除，实际 launcher 与独立创建脚本现在使用同一个创建入口。

### F10：错误冻结种子验证绕过已关闭

将合法冻结记录中的 S1 修改为999，保留其他七个哈希字段不变。

实际返回：

```json
{
  "refused": true,
  "reason": "frozen S1 is not signed S1=1201 (F10)"
}
```

Exit code 为 2。

### F11：合法正向基线通过

实际创建：

```json
{
  "created": true,
  "s1": 1201
}
```

随后普通验证：

```json
{
  "identity_ok": true
}
```

两次均 exit 0。

因此，**R3f 发现的种子合同根因正式关闭，不需要继续修改种子值、随机流设计或实验合同。**

---

## 三、阻断一：实际 stage-r1 无法消费既有冻结记录

这是本轮不予放行的主要原因。

### 3.1 实际源码

当前 `launch.sh` 的公共入口为：

```bash
if [ "$STAGE" = "--dry-run" ]; then
  export SUMO_RUN_RECORD="$EXP/run_record.preview.json"
  rm -f "$SUMO_RUN_RECORD"
fi

.venv/bin/python \
  "$EXP/scripts/check_identity.py" \
  --create "$S1"
```

这条 `--create` 没有区分：

```text
--dry-run
stage-ctrl
stage-r1
```

而 `check_identity.py` 的创建合同明确要求：

```python
if os.path.exists(rec_path):
    print(json.dumps(dict(
        refused=True,
        reason='run_record already frozen (immutable)'
    )))
    return 2
```

两个实现分别看都有道理，但组合之后正常生命周期无法执行。

### 3.2 新增独立反例 F12

在临时工作树中，我先正常创建 S1=1201 的正式冻结记录，随后确认七项身份验证全部通过。

接着实际执行：

```bash
bash launch.sh stage-r1
```

实际返回：

```json
{
  "refused": true,
  "reason": "run_record already frozen (immutable)"
}
```

**Exit code = 2。**

拒绝发生在进入 `stage_r1()` 函数之前，甚至还没有执行 `wait_terminal sumo-ctrl`。

所以，即使 CTRL 已正常完成、后端完全正确、配置没有变化，第二阶段仍然无法继续。

<card gap={2}>
  <title>当前启动器的实际生命周期</title>
  <box border radius="md" padding={2} align="center">
    <text weight="medium" size="sm">stage-ctrl 首次启动</text>
    <caption>正式记录尚不存在</caption>
  </box>
  <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
  <box border radius="md" padding={2}>
    <row align="center">
      <icon name="check-circle" color="success" size="lg"/>
      <box gap={0}>
        <text size="sm" weight="medium">--create 1201</text>
        <caption>成功冻结正式记录</caption>
      </box>
    </row>
  </box>
  <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
  <box border radius="md" padding={2} align="center">
    <text size="sm">CTRL 训练阶段</text>
    <caption>本轮未实际执行</caption>
  </box>
  <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
  <box border radius="md" padding={2} align="center">
    <text size="sm" weight="medium">stage-r1 再次进入公共入口</text>
  </box>
  <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
  <box border radius="md" padding={2}>
    <row align="center">
      <icon name="x-circle" color="danger" size="lg"/>
      <box gap={0}>
        <text color="danger" weight="medium" size="sm">再次 --create 1201，exit 2</text>
        <caption>已有冻结记录被正确禁止重建</caption>
      </box>
    </row>
  </box>
  <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
  <box background="surface-secondary" radius="md" padding={2} align="center">
    <text color="secondary" size="sm">CTRL 终态检查 → R1 发射</text>
    <caption>正常路径不可达</caption>
  </box>
</card>

这次属于 **false reject（合法路径错误拒绝）**，不是上一轮的 false accept。

如果忽略这一问题直接授权，存在 CTRL 已经消耗60分钟训练预算、随后 R1 无法启动的风险。

由于冻结纪律禁止任意重建记录和自动补训，这个问题必须在正式启动之前解决，不能留到执行过程中处理。

---

## 四、阻断二：MISSING 防御性修正仍未生效

你本轮声明：

> create/verify 对 MISSING 身份输入显式拒绝。

实际源码中 `full()` 的返回逻辑为：

```python
def full(p):
    try:
        return hashlib.sha256(
            open(p, 'rb').read()
        ).hexdigest()
    except OSError:
        return 'MISSING'
```

但是，验证模式检查的是：

```python
missing = [
    k for k, v in cur.items()
    if v.startswith('FILE_MISSING_')
]
```

两者使用了不同的哨兵值。

```text
实际产生：MISSING
实际检测：FILE_MISSING_
```

而且创建分支在执行 `missing` 检查之前已经写入记录并返回。

### 4.1 新增独立反例 F13

独立测试步骤：

1. 删除临时模拟工作树中的 `programs/sumo-roles.json`。
2. 确认正式冻结记录不存在。
3. 调用实际 `check_identity.py --create 1201`。
4. 随后调用实际普通验证模式。

实际创建返回：

```json
{
  "created": true,
  "s1": 1201
}
```

Exit code = 0。

实际验证返回：

```json
{
  "identity_ok": true
}
```

Exit code = 0。

| 检查场景 | 正确预期 | 实际结果 |
|---|---|---|
| 程序文件缺失时首次冻结 | 拒绝 | <text color="danger">错误接受</text> |
| 缺失状态持续时验证 | 拒绝 | <text color="danger">错误接受</text> |
| 合法冻结后修改程序 | 拒绝 | <text color="success">正确拒绝</text> |

这里需要区分：上一轮将 MISSING 提醒作为防御性建议；本轮已经不是纯粹的源码风险推测，而是实际复现了缺失身份仍能获得 `identity_ok` 的行为。

不额外增加新的原始 P1 编号，继续归入 P1-R3-06 的完整身份检查合同。

---

## 五、R3h 最小整改处方：只修改两个文件

不需要继续增加脚本、冻结字段、训练臂或者改变既有实验设计。

### R3h-01：启动入口按生命周期分派

修改 `launch.sh` 的公共冻结入口，保留现有独立验证器，改成以下结构：

```bash
IDENTITY="$EXP/scripts/check_identity.py"

case "$STAGE" in
  --dry-run)
    export SUMO_RUN_RECORD="$EXP/run_record.preview.json"
    rm -f "$SUMO_RUN_RECORD"
    .venv/bin/python "$IDENTITY" --create "$S1"
    .venv/bin/python "$IDENTITY"
    ;;

  stage-ctrl)
    unset SUMO_RUN_RECORD
    .venv/bin/python "$IDENTITY" --create "$S1"
    ;;

  stage-r1)
    unset SUMO_RUN_RECORD
    .venv/bin/python "$IDENTITY"
    ;;

  *)
    echo "invalid stage" >&2
    exit 2
    ;;
esac
```

同时，正式 R1 发射前必须保证传入训练命令的 S1 也是1201，不能只检查记录中的 S1 而忽略当前 shell 环境变量。

可以在公共入口统一拒绝：

```bash
if [ "$S1" != "1201" ]; then
    echo "refuse: S1 must equal 1201" >&2
    exit 2
fi
```

保留已有的 CTRL 和 R1 发射前 `verify_identity`，不需要删除。

正确的生命周期应当是：

| 阶段 | 冻结操作 | 正式记录 |
|---|---|---|
| dry-run | 创建并验证 preview | 不修改 |
| stage-ctrl | 首次创建并验证 | 只能创建一次 |
| stage-r1 | 读取并验证 | 不允许创建或重写 |
| 非法 stage | 立即拒绝 | 不修改 |

### R3h-02：统一缺失身份检查

修改 `check_identity.py`，将缺失项检查移到 `current()` 之后、创建和验证分支之前：

```python
cur = current()

missing = [
    k for k, v in cur.items()
    if v == 'MISSING'
]

if missing:
    print(json.dumps({
        "refused": True,
        "reason": "identity inputs missing on disk",
        "missing": missing
    }))
    return 2
```

删除旧的：

```python
v.startswith('FILE_MISSING_')
```

这样创建与验证两条路径就能共享相同的缺失身份拒绝逻辑。

不需要重写七项 SHA 比较。

---

## 六、下一轮最低验收矩阵

上一轮 F07–F11 全部保留，本轮只增加必要的生命周期回归。

| Case | 验收场景 | 必须结果 |
|---|---|---|
| F07 | 独立创建999 | exit 2 |
| F08 | 已冻结程序发生漂移 | exit 2 |
| F09 | launcher 首次冻结999 | exit 2 |
| F10 | 既有错误种子记录 | exit 2 |
| F11 | 合法1201创建及验证 | PASS |
| **F12** | 合法正式记录已存在，进入 stage-r1 | 不得因重复创建而拒绝 |
| **F13a** | 任一身份输入缺失时创建 | exit 2，不生成正式记录 |
| **F13b** | 缺失输入与冻结占位值一致 | exit 2 |
| **F14** | 无正式记录进入 stage-r1 | exit 2，不得自行创建 |
| **F15** | 正式记录1201，但 R1 环境 S1=999 | exit 2，R1 调用0次 |

F12 应当使用 mock `uv`、合法合成 CTRL/R1 status 和 backend summary，证明整个合法链路能够走完，而非只证明单独的验证函数能够成功。

建议形成以下无梯度端到端正向控制：

```text
stage-ctrl
  → create 1201
  → verify
  → mock CTRL launch exactly once

stage-r1
  → verify existing record
  → CTRL terminal done
  → CTRL backend OK
  → verify
  → mock R1 launch exactly once
  → R1 terminal done
  → R1 backend OK

assert CTRL mock calls == 1
assert R1 mock calls == 1
assert real training calls == 0
assert frozen record bytes unchanged
```

这不是要求新增研究条件，而是确保已经批准的两臂实验能够按照合同正常执行。

---

## 七、原始 P1 条件累计裁决

| 原始条件 | R3f | R3g |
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
    <text>种子合同绕过</text>
    <spacer/>
    <text color="success" weight="medium">已关闭</text>
  </row>
  <row>
    <text>七项哈希漂移检查</text>
    <spacer/>
    <text color="success" weight="medium">保持通过</text>
  </row>
  <row>
    <text>合法跨阶段生命周期</text>
    <spacer/>
    <text color="danger" weight="medium">未关闭</text>
  </row>
  <row>
    <text>缺失身份输入拒绝</text>
    <spacer/>
    <text color="danger" weight="medium">未关闭</text>
  </row>
</card>

不重新打开此前已关闭的七个原始条件。

---

## 八、机器可读正式裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R3g",
  "review_round": 3,
  "required_review_rounds": 5,
  "verdict": "NEEDS_REVISION",
  "reviewed_packet": "SUMO-HE-R3g.zip",
  "reviewed_packet_sha256": "dfc59ce41cb4d35f989eb78c8b9290a2b7fc9f4709e5fd1ae4cb0f1c6107fe0f",
  "document_gate": "PASSED",
  "implementation_gate": "NOT_PASSED",
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "route": "A2_FIXED_WALL_CLOCK",
  "registered_training_seed": 1201,
  "packet_integrity": {
    "zip_members": 52,
    "unique_zip_members": 52,
    "manifest_members": 51,
    "registered_sha256_matches": 51,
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
    "full_seven_suite_reexecution": false,
    "F07": "PASS",
    "F08": "PASS",
    "F09": "PASS",
    "F10": "PASS",
    "F11": "PASS"
  },
  "previous_root_cause": {
    "parallel_record_creation_implementation": "REMOVED",
    "wrong_seed_creation_bypass": "CLOSED",
    "wrong_seed_existing_record_bypass": "CLOSED",
    "R3g-01_SIGNED_SEED_CONTRACT": "CLOSED"
  },
  "additional_independent_tests": {
    "F12_EXISTING_VALID_RECORD_STAGE_R1": {
      "actual_exit": 2,
      "actual_reason": "run_record already frozen (immutable)",
      "failure_before_ctrl_terminal_check": true,
      "verdict": "FALSE_REJECT_REPRODUCED"
    },
    "F13_MISSING_PROGRAM_IDENTITY": {
      "missing_input": "programs/sumo-roles.json",
      "create_actual_exit": 0,
      "verify_actual_exit": 0,
      "identity_ok": true,
      "verdict": "FALSE_ACCEPT_REPRODUCED"
    }
  },
  "launch_identity": {
    "single_creation_authority": "PASS",
    "signed_seed_creation_enforcement": "PASS",
    "signed_seed_existing_record_enforcement": "PASS",
    "program_drift_rejection": "PASS",
    "stage_specific_freeze_dispatch": "FAIL",
    "existing_record_stage_r1_consumption": "FAIL",
    "missing_input_creation_rejection": "FAIL",
    "missing_input_verification_rejection": "FAIL"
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
    "R3h-01_STAGE_SPECIFIC_FREEZE_LIFECYCLE",
    "R3h-02_MISSING_IDENTITY_INPUT_REJECTION"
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
  "next_gate": "R3h_IMPLEMENTATION_REVIEW",
  "next_review_consumes_round_4": false
}
```

**最终裁决：R3g NEEDS_REVISION，进入 R3h，暂不进入 R4。**

下一轮只需修改 `launch.sh` 和 `check_identity.py` 两个生产文件。核心验收标准是：首次冻结只能发生一次，后续阶段必须能够合法地消费该冻结记录；身份输入不存在时，既不能冻结，也不能验证通过。除此之外，不增加新的 R3 实验设计要求。