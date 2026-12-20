# DuckBench Sumo · H-E 第 3 轮独立复审裁决（R3i）

<card gap={3}>
  <row align="center">
    <badge color="success">APPROVE_WITH_SCOPE_LIMITATIONS</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R3i</caption>
  </row>
  <title size="xl">R3 实现门通过，正式进入 R4 对抗复审</title>
  <grid columns={3}>
    <grid-item>
      <caption>登记哈希一致</caption>
      <title size="2xl" color="success">52/52</title>
    </grid-item>
    <grid-item>
      <caption>原始 P1 关闭</caption>
      <title size="2xl" color="success">8/8</title>
    </grid-item>
    <grid-item>
      <caption>双阶段 Mock</caption>
      <title size="2xl" color="success">2/2</title>
    </grid-item>
  </grid>
  <divider/>
  <row>
    <text>R3i-01 函数顺序与单一分派</text>
    <spacer/>
    <text color="success" weight="medium">CLOSED</text>
  </row>
  <row>
    <text>R3i-02 环境种子合同</text>
    <spacer/>
    <text color="success" weight="medium">CLOSED</text>
  </row>
  <row>
    <text>P1-R3-06 启动编排</text>
    <spacer/>
    <text color="success" weight="medium">CLOSED</text>
  </row>
  <row>
    <text>R4 对抗复审</text>
    <spacer/>
    <text color="success" weight="medium">ADMITTED</text>
  </row>
  <row>
    <text>正式训练授权</text>
    <spacer/>
    <text color="danger" weight="medium">NOT_AUTHORIZED</text>
  </row>
</card>

本轮已实际读取 ZIP、独立复算全部登记哈希、审查 `launch.sh` 和两个关联验证器，并在隔离模拟工作树中完整执行 CTRL → R1 双阶段正向链路及错误种子反例。

**F12、F15 均独立复现通过，最后一个 R3 原始实现条件正式关闭。**

同时，我在完成上述验收后追加了一项属于 R4 范围的环境变量替换对抗测试，发现可以绕过正式冻结记录、重复发射 CTRL。该问题已经独立复现，登记为 **P1-R4-01**，不倒退为 R3j，也绝不允许带着该问题进入正式训练。

---

## 一、载荷完整性：PASS

本次裁决绑定实际收到的原始载荷：

```text
SUMO-HE-R3i.zip

SHA-256:
20e7d2b3c30efd90a3406fc4afb875fee579b803cc462cd3b2e4cad8abdc9584
```

与送审声明完全一致。

| 核验项目 | 独立结果 |
|---|---:|
| ZIP 实际成员 | 53 |
| MANIFEST 登记载荷 | 52 |
| MANIFEST 自身 | 1 |
| 登记 SHA-256 一致 | 52/52 |
| 哈希不一致 | 0 |
| 缺失载荷 | 0 |
| 多余载荷 | 0 |
| 双向集合闭包 | PASS |

本轮没有重新执行全部历史评分、表达式和提交保护控制套件，也没有进行跨版本全文件字节差分。因此，“只有 launch.sh 一个实现文件发生变更”属于提交方声明，本轮没有将其作为独立验证结论。

此前七个已关闭条件保持有效。

---

## 二、R3i-01 — 启动器结构整改正式关闭

**裁决：CLOSED。**

实际读取 `launch.sh` 后，确认文件结构已经调整为：

```text
路径及阶段初始化
    ↓
cd "$KIT"
    ↓
种子合同
    ↓
锁与退出处理
    ↓
verify_identity()
wait_terminal()
check_backend()
launch_arm()
    ↓
唯一 case "$STAGE"
```

上一轮的两个直接故障均已消失。

| 检查项 | R3h | R3i |
|---|---|---|
| 函数在调用前完成定义 | FAIL | PASS |
| 唯一阶段分派 | FAIL | PASS |
| 旧平行分派残留 | 存在 | 已消除 |
| 工作目录切换至 KIT | 缺失 | 已恢复 |
| CTRL 终态读取 | 不可达 | PASS |
| CTRL 后端检查 | 不可达 | PASS |
| R1 Mock 发射 | 不可达 | PASS |
| R1 终态及后端检查 | 不可达 | PASS |

尤其是恢复 `cd "$KIT"` 是必要的，因为当前 `wait_terminal()` 仍然从相对路径读取：

```python
home/runs/{label}/status.json
```

本轮独立测试从临时工作树外层目录发起，而不是预先切入 KIT，实际证明 launcher 能够自行完成目录切换。

---

## 三、F12 — 合法双阶段端到端链路独立通过

这是本轮最重要的验收结果。

### 3.1 独立执行环境

我没有直接使用提交方已经生成的 mock 日志作为通过依据，而是重新构建了隔离工作树。

| 环境组成 | 实际处理 |
|---|---|
| launch.sh | 使用送审原件，仅替换 KIT、EXP 绝对路径 |
| check_identity.py | 使用包内原件 |
| check_backend.py | 使用包内原件 |
| 四项合同及身份登记文件 | 使用包内文件 |
| CTRL、R1 配置与程序 | 临时模拟文件 |
| Python | 隔离解释器 |
| uv | 独立创建的无梯度 Mock |
| status.json | Mock 生成 done 终态 |
| summary.json | Mock 生成合法 MLX 完成摘要 |
| 真实训练 | 0 次 |
| 正式模拟池 | 0 次 |

Mock 只记录训练命令参数，并产生合成终态文件，不执行 `train.py`。

### 3.2 CTRL 实际执行

执行：

```bash
bash launch.sh stage-ctrl
```

结果：

```text
exit_code = 0
identity_ok = true
```

实际捕获到的 Mock 命令：

```bash
uv run python train.py \
  --config configs/sumo/board_aligned.py \
  --label sumo-ctrl \
  --seed 1201 \
  --minutes 60 \
  --model glm-5.3-flash \
  --detach
```

随后保存正式 `run_record.json` 的完整原始字节，作为跨阶段不可变性比较基准。

### 3.3 R1 实际执行

执行：

```bash
bash launch.sh stage-r1
```

实际返回：

```text
{"identity_ok": true}

[stage-r1] R1 finished with clean backend + identity;
proceed to panels.
```

Exit code 为 0。

实际捕获到的第二条 Mock 命令：

```bash
uv run python train.py \
  --config configs/sumo/raw_host.py \
  --label sumo-r1 \
  --seed 1201 \
  --minutes 60 \
  --model glm-5.3-flash \
  --detach
```

### 3.4 F12 最低验收断言全部满足

<card gap={3}>
  <title>双阶段 Mock 独立实测</title>
  <grid columns={2}>
    <grid-item>
      <caption>CTRL Mock 发射</caption>
      <title size="2xl" color="success">1 / 1</title>
      <caption>Seed 1201 · 60 min 参数</caption>
    </grid-item>
    <grid-item>
      <caption>R1 Mock 发射</caption>
      <title size="2xl" color="success">1 / 1</title>
      <caption>Seed 1201 · 60 min 参数</caption>
    </grid-item>
  </grid>
  <divider/>
  {#each ["正式冻结记录首次创建","CTRL 身份验证与 Mock 发射","读取 CTRL 终态及 MLX 后端检查","R1 发射前重新验证身份","R1 Mock 发射及终态检查","R1 后端检查与最终身份验证","正式冻结记录逐字节保持不变"] as a}
    <row align="center">
      <icon name="check-circle" color="success" size="lg"/>
      <text size="sm">{a}</text>
    </row>
  {/each}
  <divider/>
  <row>
    <text>正式训练调用</text>
    <spacer/>
    **0**
  </row>
  <row>
    <text>正式比赛调用</text>
    <spacer/>
    **0**
  </row>
  <caption>统计范围为 F12 合法正向链路，不包含后续独立对抗反例。</caption>
</card>

| 验收断言 | 要求 | 独立实际结果 |
|---|---:|---:|
| stage_ctrl_exit | 0 | 0 |
| stage_r1_exit | 0 | 0 |
| ctrl_mock_launch_count | 1 | 1 |
| r1_mock_launch_count | 1 | 1 |
| ctrl_seed | 1201 | 1201 |
| r1_seed | 1201 | 1201 |
| ctrl_minutes | 60 | 60 |
| r1_minutes | 60 | 60 |
| formal_record_bytes_unchanged | true | true |
| real_training_calls | 0 | 0 |

特别是正式记录不可变性，我实际使用了原始字节比较，而不是只比较解析后的 JSON 值。

```python
before == run_record.read_bytes()
```

实际结果：

```python
True
```

**F12：CLOSED。**

此前 R3g 的重复创建错误、R3h 的 exit 127 错误均不再复现。

---

## 四、R3i-02 — 实际环境种子合同正式关闭

**裁决：CLOSED。**

当前实现已经将首次冻结提案和已冻结记录的种子来源区分开来：

```bash
SIGNED_S1=1201
PROPOSED_S1="${S1:-}"
```

正式记录存在时，从记录读取 S1；环境提案与冻结值不一致则拒绝。

正式记录不存在时，环境提案与已签署种子1201不一致则拒绝。

### 4.1 F15 独立复测

合法 CTRL 和 R1 正向链路完成后，保留正式记录 S1=1201。

执行：

```bash
S1=999 bash launch.sh stage-r1
```

实际输出：

```text
refuse: env seed 999 conflicts with frozen record
S1=1201 (F15) - no arm will be launched
```

Exit code：

```text
2
```

| 检查项 | 实际结果 |
|---|---:|
| 正式记录 S1 | 1201 |
| 环境变量 S1 | 999 |
| 执行前 Mock 总调用 | 2 |
| 执行后 Mock 总调用 | 2 |
| 新增 CTRL 调用 | 0 |
| 新增 R1 调用 | 0 |
| 正式记录发生变化 | 否 |
| 拒绝原因正确 | 是 |

这次已经明确发生种子合同拒绝，不是其他运行时错误偶然阻止发射。

**F15：CLOSED。**

### 4.2 F07/F09 首次冻结错误种子回归

在正式记录尚不存在的临时工作树中执行：

```bash
S1=999 bash launch.sh stage-ctrl
```

实际返回：

```text
refuse: proposed first-freeze seed 999
!= signed 1201 (F07)
```

Exit code 为 2。

随后继续验证 F14，实际 R1 入口也明确报告不存在正式冻结记录，证明错误首次创建没有留下可供消费的记录。

### 4.3 F14 缺少正式记录拒绝

执行：

```bash
bash launch.sh stage-r1
```

实际返回：

```text
refuse: no frozen run_record - run stage-ctrl first
```

Exit code 为 2。

F14 保持通过。

---

## 五、R3 最终实现条件关闭清单

此前两轮反复出现的问题集中在启动器的函数组织、冻结生命周期和实际种子来源。本轮已经满足上一轮明示的两项最低验收条件。

| 原始条件 | R3h | R3i |
|---|---|---|
| P1-R3-01 Runtime | CLOSED | CLOSED |
| P1-R3-02 配置差异 | CLOSED | CLOSED |
| P1-R3-03 基础评分 | CLOSED | CLOSED |
| P1-R3-04 Invalid | CLOSED | CLOSED |
| P1-R3-05 Δd | CLOSED | CLOSED |
| **P1-R3-06 启动编排** | NOT_CLOSED | **CLOSED** |
| P1-R3-07 Smoke | CLOSED | CLOSED |
| P1-R3-08 提交保护 | CLOSED | CLOSED |

<card gap={3}>
  <row align="center">
    <title>R3 实现门累计关闭进度</title>
    <spacer/>
    <title size="xl" color="success">100%</title>
  </row>
  <box direction="row" gap={1}>
    {#each Array.from({length:8},(_,i)=>i+1) as i}
      <box flex={1} align="center" gap={1}>
        <box height={15} width="100%" radius="sm" background="#31966C"/>
        <caption>0{i}</caption>
      </box>
    {/each}
  </box>
  <divider/>
  {#each [{r:"R3b",n:3},{r:"R3c",n:4},{r:"R3d",n:5},{r:"R3e",n:6},{r:"R3f",n:7},{r:"R3g",n:7},{r:"R3h",n:7},{r:"R3i",n:8}] as a}
    <row align="center">
      <box width="35px"><text size="sm">{a.r}</text></box>
      <box flex={1} background="surface-tertiary" height={10} radius="sm" clip>
        <box background={a.n===8?"#31966C":"#849DAD"} height={10} width={`${a.n/8*100}%`} radius="sm"/>
      </box>
      <text size="sm" weight="medium">{a.n}/8</text>
    </row>
  {/each}
  <divider/>
  <row>
    <text>剩余 R3 原始阻断</text>
    <spacer/>
    <text color="success" weight="medium">0</text>
  </row>
</card>

F08、F10、F13 等未在本轮全部重新动态执行，保持此前独立通过裁决及本轮源码审查结论。

**不再要求 R3j。**

---

## 六、R4 对抗复审提前发现：P1-R4-01

<row align="center">
  <badge color="danger">FALSE ACCEPT REPRODUCED</badge>
  <text weight="medium">环境变量替换正式冻结记录</text>
</row>

这是在 R3 正向验收完成之后追加的独立对抗测试，属于此前已经预留给 R4 的文件替换、重复消费及失败重试防御范围。

### 6.1 根因

实际 `check_identity.py` 仍然允许环境变量指定记录路径：

```python
RECORD = os.environ.get(
    'SUMO_RUN_RECORD',
    os.path.join(EXP, 'run_record.json')
)
```

这项能力原本用于 dry-run 隔离，是合理的。

实际 R1 分支已经显式执行：

```bash
unset SUMO_RUN_RECORD
```

但是 CTRL 分支没有对应的清理：

```bash
stage-ctrl)
  .venv/bin/python "$IDENTITY" --create "$S1" || exit 2
  .venv/bin/python "$IDENTITY" || exit 2
  touch "$LOCK"
  LAUNCH_STARTED=1
  launch_arm sumo-ctrl configs/sumo/board_aligned.py
```

因此，正式记录已经存在时，外部环境仍然可以让身份验证器改用另一个尚不存在的记录文件。

### 6.2 独立反例 R4-T01

测试发生在合法 F12 双阶段已经完成、F15 已经正确拒绝之后。

此时：

```text
正式 run_record.json 存在
正式 S1 = 1201
CTRL Mock 已调用 1 次
R1 Mock 已调用 1 次
Mock 总调用 = 2
```

随后使用独立替代记录路径，再次调用实际 CTRL 入口：

```bash
SUMO_RUN_RECORD="$EXP/alternate" \
bash launch.sh stage-ctrl
```

实际返回：

```text
{"created": true, "s1": 1201, ...}
{"identity_ok": true}

[stage-ctrl] launched
```

Exit code：

```text
0
```

实际 Mock 日志从两条增加到了三条：

<card gap={3}>
  <title>R4-T01 · 重复发射独立实测</title>
  <grid columns={2}>
    <grid-item>
      <caption>对抗测试前</caption>
      <title size="2xl">2 次</title>
      <caption>CTRL × 1，R1 × 1</caption>
    </grid-item>
    <grid-item>
      <caption>替换记录路径后</caption>
      <title size="2xl" color="danger">3 次</title>
      <caption>CTRL × 2，R1 × 1</caption>
    </grid-item>
  </grid>
  <divider/>
  <row align="center">
    <icon name="check-circle" color="success" size="lg"/>
    <box flex={1} gap={0}>
      **第一次 CTRL**
      <caption>board_aligned.py · seed 1201</caption>
    </box>
    <text color="success" size="sm">合法</text>
  </row>
  <row align="center">
    <icon name="check-circle" color="success" size="lg"/>
    <box flex={1} gap={0}>
      **第一次 R1**
      <caption>raw_host.py · seed 1201</caption>
    </box>
    <text color="success" size="sm">合法</text>
  </row>
  <row align="center">
    <icon name="x-circle" color="danger" size="lg"/>
    <box flex={1} gap={0}>
      **第二次 CTRL**
      <caption>board_aligned.py · seed 1201</caption>
    </box>
    <text color="danger" size="sm">错误接受</text>
  </row>
  <divider/>
  <row>
    <text>真实训练预算消耗</text>
    <spacer/>
    **0 分钟**
  </row>
  <caption>所有调用均由独立 Mock 捕获。未执行真实训练。</caption>
</card>

这个反例证明：即使种子完全正确、正式记录没有被修改、全部七项哈希一致，仍然可以绕过 CTRL 只能发射一次的限制。

不需要修改任何代码文件，也不需要删除正式记录。

### 6.3 最低整改要求

正式运行模式必须在任何身份创建和验证之前，清除或拒绝外部记录路径覆盖。

例如：

```bash
case "$STAGE" in
  stage-ctrl|stage-r1)
    unset SUMO_RUN_RECORD
    ;;
esac
```

如果需要维持 R3i 的唯一 `case` 结构，则在正式阶段公共入口使用 `if` 判断即可：

```bash
if [ "$STAGE" = "stage-ctrl" ] ||
   [ "$STAGE" = "stage-r1" ]; then
    unset SUMO_RUN_RECORD
fi
```

dry-run 继续独立指定自己的 preview 路径。

但仅修复这个变量还不足以直接通过 R4，因为重复发射保护还需要覆盖正式任务状态、并发调用和已完成任务重入。

---

## 七、R4 对抗复审范围正式冻结

下一轮不再审查算法方向，也不要求重新设计实验。重点由“实现功能能否工作”切换到“面对替换、重放和异常退出时，是否仍然能保持实验合同”。

建议 R4 统一提交一套离线对抗测试，而不是继续逐个补丁送审。

| 编号 | 对抗面 | 最低验收要求 |
|---|---|---|
| P1-R4-01 | 冻结记录路径替换 | 正式模式不得消费外部 preview/alternate 路径；本轮反例拒绝 |
| P1-R4-02 | 重复训练与并发启动 | CTRL、R1 各自最多一次；重复请求、并发请求不能二次消费预算 |
| P1-R4-03 | 终态及失败重试 | 已完成、异常停止、后端漂移不得自动重训；旧 status 不得冒充新执行 |
| P1-R4-04 | 文件替换与身份绑定 | 程序、配置、合同、导出、对手及结果身份变化必须拒绝 |
| P1-R4-05 | FINAL 任务重放 | 320 个冻结任务键；拒绝重复消费、跨面板替换和不合法恢复 |
| P1-R4-06 | 半写入及原子性 | 截断文件、异常中止、部分状态落盘不得产生合法通过结果 |
| P1-R4-07 | 提交与授权绕过 | R5 未批准、Owner 未授权、非 PASS 终态、伪造 admission 均不能提交 |

其中 **P1-R4-01 是已经实际发现的缺陷**；其余六项是下一轮待验证的对抗审查面，不代表已经认定六处实现缺陷。

R4 仍然必须使用模拟环境，不允许为了测试上述机制消耗真实训练或 FINAL 留出池。

---

## 八、五轮审查纪律与当前权限

<card gap={2}>
  {#each [{r:"R1",n:"研究方向与机制审查",s:"通过",c:"success"},{r:"R2",n:"实验合同与文档冻结",s:"通过",c:"success"},{r:"R3",n:"实现与控制套件审查",s:"本轮通过",c:"success"},{r:"R4",n:"独立对抗与绕过审查",s:"准入",c:"warning"},{r:"R5",n:"最终冻结与执行授权",s:"待审",c:"secondary"}] as a,i}
    <row align="center" gap={3}>
      <box background="surface-secondary" radius="full" size="34px" align="center" justify="center">
        <text weight="medium" size="sm">{a.r}</text>
      </box>
      <box flex={1}>
        <text weight={i===3?"medium":"normal"}>{a.n}</text>
      </box>
      <text color={a.c} weight="medium" size="sm">{a.s}</text>
    </row>
    {#if i<4}<box padding={{left:"16px"}}><box width="1px" height="10px" background="surface-tertiary"/></box>{/if}
  {/each}
  <divider/>
  <row>
    <text>当前已完成审查轮次</text>
    <spacer/>
    **3 / 5**
  </row>
  <box height={8} radius="full" background="surface-tertiary" clip>
    <box height={8} radius="full" width="60%" background="#31966C"/>
  </box>
</card>

| 操作 | 当前权限 |
|---|---|
| R4 离线对抗测试 | 允许 |
| Mock 双阶段启动测试 | 允许 |
| 合成比赛记录与任务状态测试 | 允许 |
| 已有工件只读核验 | 允许 |
| 新增有梯度 Smoke | 禁止，剩余额度0 |
| CTRL 正式训练60分钟 | 禁止 |
| R1 正式训练60分钟 | 禁止 |
| SELECTION 正式池 | 禁止 |
| FINAL 正式留出池 | 禁止 |
| 替换现役 ba60 entry | 禁止 |

R3 通过不等于预算释放，也不等于 Owner 自动提交条件已经满足。

---

## 九、机器可读正式裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R3i",
  "review_round": 3,
  "required_review_rounds": 5,
  "verdict": "APPROVE_WITH_SCOPE_LIMITATIONS",
  "reviewed_packet": "SUMO-HE-R3i.zip",
  "reviewed_packet_sha256": "20e7d2b3c30efd90a3406fc4afb875fee579b803cc462cd3b2e4cad8abdc9584",
  "document_gate": "PASSED",
  "implementation_gate": "PASSED",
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
    "synthetic_status_and_summary": true,
    "full_historical_suite_reexecution": false,
    "cross_version_full_byte_diff": false,
    "real_training_calls": 0,
    "real_submission_calls": 0,
    "formal_simulation_calls": 0
  },
  "F12_positive_two_stage_execution": {
    "stage_ctrl_exit": 0,
    "stage_r1_exit": 0,
    "ctrl_mock_launch_count": 1,
    "r1_mock_launch_count": 1,
    "ctrl_seed": 1201,
    "r1_seed": 1201,
    "ctrl_minutes_argument": 60,
    "r1_minutes_argument": 60,
    "formal_record_bytes_unchanged": true,
    "real_training_calls": 0,
    "verdict": "PASS"
  },
  "F15_environment_seed_conflict": {
    "formal_record_seed": 1201,
    "environment_seed": 999,
    "expected_exit": 2,
    "actual_exit": 2,
    "expected_seed_rejection_observed": true,
    "mock_calls_before": 2,
    "mock_calls_after": 2,
    "verdict": "PASS"
  },
  "regression_disposition": {
    "F07": "PASS_LAUNCHER_PATH",
    "F08": "PREVIOUS_PASS_RETAINED",
    "F09": "PASS_FORMAL_FIRST_FREEZE",
    "F10": "PREVIOUS_PASS_RETAINED",
    "F11": "PASS",
    "F12": "CLOSED",
    "F13a": "PREVIOUS_PASS_RETAINED",
    "F13b": "PREVIOUS_PASS_RETAINED",
    "F14": "PASS",
    "F15": "CLOSED"
  },
  "remediation_disposition": {
    "R3i-01_SINGLE_STAGE_DISPATCH_AND_FUNCTION_ORDER": "CLOSED",
    "R3i-02_STAGE_R1_ENVIRONMENT_SEED_ENFORCEMENT": "CLOSED"
  },
  "condition_disposition": {
    "P1-R3-01": "CLOSED",
    "P1-R3-02": "CLOSED",
    "P1-R3-03": "CLOSED",
    "P1-R3-04": "CLOSED",
    "P1-R3-05": "CLOSED",
    "P1-R3-06": "CLOSED",
    "P1-R3-07": "CLOSED",
    "P1-R3-08": "CLOSED"
  },
  "cumulative_closed_count": 8,
  "unresolved_original_implementation_conditions": 0,
  "additional_packet_integrity_blockers": 0,
  "open_implementation_gate_conditions": [],
  "scope_limitations": [
    "MOCK_EXECUTION_ONLY",
    "NO_REAL_TRAINING_VALIDATION",
    "NO_REAL_FINAL_POOL_VALIDATION",
    "NO_REAL_SUBMISSION_VALIDATION",
    "ADVERSARIAL_GATE_NOT_PASSED"
  ],
  "early_r4_independent_findings": {
    "P1-R4-01": {
      "case": "R4-T01",
      "description": "SUMO_RUN_RECORD override bypasses formal CTRL record immutability",
      "formal_record_exists": true,
      "alternate_record_path_used": true,
      "expected_exit": 2,
      "actual_exit": 0,
      "mock_calls_before": 2,
      "mock_calls_after": 3,
      "additional_ctrl_mock_launch_count": 1,
      "real_training_calls": 0,
      "verdict": "FALSE_ACCEPT_REPRODUCED",
      "status": "OPEN"
    }
  },
  "r4_review_surfaces": [
    "P1-R4-01_RECORD_PATH_SUBSTITUTION",
    "P1-R4-02_DUPLICATE_AND_CONCURRENT_LAUNCH",
    "P1-R4-03_TERMINAL_AND_RETRY_SEMANTICS",
    "P1-R4-04_FILE_AND_IDENTITY_SUBSTITUTION",
    "P1-R4-05_FINAL_TASK_REPLAY",
    "P1-R4-06_PARTIAL_WRITE_AND_ATOMICITY",
    "P1-R4-07_SUBMISSION_AUTHORIZATION_BYPASS"
  ],
  "r4_confirmed_open_defect_count": 1,
  "r4_admission": "ADMITTED",
  "adversarial_gate": "PENDING",
  "r5_authorization": "NOT_GRANTED",
  "smoke_gradient_launch_allowance_remaining": 0,
  "formal_training_authorization": "NOT_AUTHORIZED",
  "selection_pool_consumption": "NOT_AUTHORIZED",
  "final_holdout_consumption": "NOT_AUTHORIZED",
  "entry_replacement": "NOT_AUTHORIZED",
  "training_executed_by_reviewer": false,
  "r2_reopening_required": false,
  "r3_additional_revision_required": false,
  "next_gate": "R4_ADVERSARIAL_REVIEW",
  "next_review_consumes_round_4": true
}
```

**最终裁决：R3i APPROVE_WITH_SCOPE_LIMITATIONS。R3 实现门正式通过，8/8 原始条件全部关闭，进入 R4 对抗复审。**

下一轮候选请直接命名为 `DUCKBENCH-SUMO-HE-R4`。以本次批准的实现载荷为基线，优先修复已独立复现的正式记录路径替换漏洞，并统一覆盖其余六个对抗审查面。R4、R5 完成之前，继续保持零正式训练、零正式池消耗、零现役 entry 替换。