# DuckBench Sumo · H-E 第 3 轮独立复审裁决（R3f）

<card gap={3}>
  <row align="center">
    <badge color="danger">NEEDS_REVISION</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R3f</caption>
  </row>
  <title size="xl">FINAL 原始任务键绑定通过，仅剩首次冻结入口绕过</title>
  <grid columns={3}>
    <grid-item>
      <caption>登记哈希一致</caption>
      <title size="2xl" color="success">50/50</title>
    </grid-item>
    <grid-item>
      <caption>测试套件通过</caption>
      <title size="2xl" color="success">5/5</title>
    </grid-item>
    <grid-item>
      <caption>累计条件关闭</caption>
      <title size="2xl">7/8</title>
    </grid-item>
  </grid>
  <divider/>
  <row>
    <text>P1-R3-08 提交保护</text>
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

本轮已实际取得 ZIP、独立复算全部登记哈希、运行五个控制套件和 seed checker，并在临时模拟工作树中验证了 `launch.sh` 与 `check_identity.py` 的实际行为。

**剩余问题非常具体：新增的 `check_identity.py --create` 能正确拒绝 S1=999，但实际 `launch.sh` 首次冻结时没有调用这个创建入口，仍然保留旧的内嵌 Python 创建逻辑。**

我已经独立复现了错误冻结及随后的错误身份接受。这不是理论上的潜在缺陷。

本轮未运行梯度训练、未消费正式模拟池、未调用真实提交命令，原始 ZIP 保持不变。

---

## 一、载荷身份与完整性核验

本次裁决绑定实际收到的文件：

```text
SUMO-HE-R3f.zip

SHA-256:
4c751b1d583360bf41a98a952102e27b2798c26f125edbbb51a48c06aedb10d0
```

与送审声明完全一致。

| 核验项目 | 独立结果 |
|---|---|
| ZIP 实际成员 | 51 |
| ZIP 唯一成员 | 51 |
| MANIFEST 登记载荷 | 50 |
| MANIFEST 自身 | 1 |
| SHA-256 一致 | 50/50 |
| 登记缺失 | 0 |
| 多余载荷 | 0 |
| 双向集合闭包 | PASS |

本轮在运行测试之前完成原始载荷校验，完整性继续保持通过，不重开 R3e-01。

---

## 二、独立控制套件执行结果

本轮按申报口径合计 132 项常规控制，另有身份检查 F07/F08。

<card gap={3}>
  <row align="center">
    <box gap={0}>
      <caption>常规控制申报数量</caption>
      <title size="2xl">132</title>
    </box>
    <spacer/>
    <badge color="success">5 个套件 exit 0</badge>
  </row>
  {#each [{n:"score_panel",v:30},{n:"final_task_guard",v:30},{n:"admission_and_deltad",v:48},{n:"feed_expressions（离线）",v:17},{n:"submit_executor",v:7}] as a}
    <box gap={1}>
      <row>
        <text size="sm">{a.n}</text>
        <spacer/>
        <text color="success" weight="medium">{a.v}/{a.v}</text>
      </row>
      <box height={8} radius="full" background="surface-tertiary" clip>
        <box height={8} radius="full" background="#31966C" width={`${a.v/48*100}%`}/>
      </box>
    </box>
  {/each}
  <divider/>
  <row>
    <text>seed registry checker</text>
    <spacer/>
    <text color="success" weight="medium">PASS</text>
  </row>
  <row>
    <text>F07 独立创建函数</text>
    <spacer/>
    <text color="success" weight="medium">PASS</text>
  </row>
  <row>
    <text>F08 程序哈希漂移</text>
    <spacer/>
    <text color="success" weight="medium">PASS</text>
  </row>
  <row>
    <text>F07 实际 launcher 首次冻结</text>
    <spacer/>
    <text color="danger" weight="medium">FALSE ACCEPT</text>
  </row>
  <caption>各套件数量采用送审登记口径；独立确认五个脚本均成功退出。</caption>
</card>

首次复跑时审查环境的 Python 启动组件产生了与测试无关的异常输出，因此随后使用 `python -S` 隔离环境重新执行全部五个套件及 seed checker，均正常退出。

表达式验证继续使用 `SUMO_FEED_TEST_OFFLINE=1`，没有宣称独立运行本地 Duck RL V2。

---

## 三、R3f-01 — FINAL 原始记录键强制绑定

**裁决：CLOSED。对应 P1-R3-08 正式关闭。**

这一轮已经针对上一轮指出的核心问题完成了实质整改。

### 3.1 score_run 现在实际提取任务键

实际 `score_panel.py` 已包含：

```python
keys = [
    f"{e.get('seed')}:{'b' if e.get('swapped') else 'a'}"
    for e in eps
]

dup_keys = len(keys) - len(set(keys))

if dup_keys:
    anomalies.append((
        None,
        'duplicate task keys (repeated/copied episodes)',
        dup_keys
    ))
```

并在返回对象中提供：

```python
keys=keys,
unique_keys=len(set(keys)),
duplicate_keys=dup_keys
```

这解决了 R3e 中生产评分器没有返回 keys、只有测试构造对象才携带 keys 的根本问题。

### 3.2 G-F 已经不再允许缺失键集合

实际 `gf_verdicts()` 已经增加：

- 五面板任务键强制存在。
- 重复任务键拒绝。
- 固定64轮检查。
- Camper 与 Hard 候选、基线键集合比较。
- 对传入的冻结键集合进行匹配。

实际 `submit_executor.py` 中也可以确认从冻结任务名册读取键集合：

```python
frozen = json.load(
    open(os.path.join(
        ROOT, 'contracts', 'final_tasks.json'
    ))
)['keys']
```

随后构造各面板冻结键，并传入：

```python
admission['gf_rows'] = gf_verdicts(
    fp, bp, frozen_keys=frozen_keys
)
```

因此，生产路径与回归测试之间的主要断点已经打通。

### 3.3 F05/F06 回归验收

| 控制 | 验收目标 | 裁决 |
|---|---|---|
| F05a | 同一 episode 重复64次产生重复键 | PASS |
| F05b | 重复键面板不能取得 G-F 绿色 | PASS |
| F06 | 多样但非冻结的键集合拒绝 | PASS |
| F06b | 合法冻结键集合允许通过 | PASS |

本轮独立复跑对应套件成功，末尾明确输出：

```text
PASS F06b: frozen-consistent key sets pass

all admission/delta-d controls pass
```

相比 R3e，当前实现已经从单纯的数量相等，推进到了实际记录身份匹配。

<card gap={2}>
  <title>R3f 已建立的 FINAL 验收链</title>
  {#each ["读取 LOCKED final_runs 比赛记录","score_run 提取实际 seed × side","拒绝重复键与不完整面板","匹配冻结任务键集合","重算 G-F 10 项部署判据","提交入口执行授权与绿色检查"] as a,i}
    {#if i>0}
      <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
    {/if}
    <box border radius="md" padding={2}>
      <row align="center">
        <icon name="check-circle" color="success" size="lg"/>
        <text size="sm">{a}</text>
      </row>
    </box>
  {/each}
</card>

### 3.4 关闭范围

本项关闭的是 R3 实现要求，不代表已经完成真实 FINAL 数据验收。

尤其是 `swapped` 原始字段类型、缺失值解释、实际 CLI 记录来源、冻结名册被替换以及文件与对手身份绑定的进一步对抗检查，仍保留在 R4 范围内。

不要求本轮为此增加真实比赛或重新运行模拟。

**P1-R3-08：CLOSED。**

---

## 四、R3f-02 — 启动及首次冻结仍然存在一个可复现绕过

**裁决：NOT_CLOSED。对应 P1-R3-06。**

先确认本轮已经完成的整改：

| 检查项 | 独立结果 |
|---|---|
| 独立 `check_identity.py` 存在 | PASS |
| 首次创建函数要求 S1=1201 | PASS |
| 已有记录禁止通过创建函数重建 | PASS |
| 七项身份哈希重算 | PASS |
| CTRL 发射前调用身份检查 | PASS |
| R1 发射前调用身份检查 | PASS |
| R1 调用顺序位于 CTRL 后端检查之后 | PASS |
| 配置或程序身份漂移拒绝 | PASS |
| 实际 launcher 首次冻结强制1201 | **FAIL** |
| 既有记录验证时强制 S1=1201 | **FAIL** |

最后两项具有同一个根因：**创建入口和验证入口没有共享同一个种子合同。**

### 4.1 F07 独立脚本确实正确拒绝

我直接运行了：

```bash
python -S scripts/check_identity.py --create 999
```

实际返回：

```json
{
  "refused": true,
  "reason": "first-freeze S1=999 != signed 1201 (F07)"
}
```

Exit code：

```text
2
```

因此，你提交的 F07 函数级测试结果是成立的。

但它证明的是 `check_identity.py --create`，不是实际 `launch.sh` 的首次冻结路径。

### 4.2 实际 launch.sh 仍保留平行创建实现

实际脚本开头仍然存在：

```bash
S1="${S1:-1201}"
```

在不存在 `run_record.json` 时，进入旧的内嵌 Python：

```bash
else
  .venv/bin/python - "$S1" "$EXP" <<'PY'
```

其内部仍然是：

```python
rec = dict(
    S1=int(S1),
    frozen_at=...,
    ...
)
```

然后直接：

```python
json.dump(
    rec,
    open(os.path.join(EXP, 'run_record.json'), 'w'),
    indent=1
)
```

这里没有：

```python
if int(S1) != 1201:
    ...
```

也没有调用你新增的：

```bash
check_identity.py --create "$S1"
```

这正是函数测试成功、实际入口仍然错误接受的原因。

<card gap={2}>
  <title>首次冻结存在两条不同的代码路径</title>
  <svg viewBox="0 0 340 242" width="100%">
    <rect x="103" y="5" width="134" height="31" rx="6" fill="#888888" fillOpacity=".08" stroke="#888888" strokeOpacity=".5"/>
    <text x="170" y="25" fontSize="12" fill="currentColor" textAnchor="middle" fontWeight="bold">输入 S1 = 999</text>
    <path d="M170 36 V49 H82 V63 M170 49 H258 V63" stroke="currentColor" strokeOpacity=".55" fill="none"/>
    <path d="M78 58 L82 64 L86 58 M254 58 L258 64 L262 58" fill="none" stroke="currentColor" strokeOpacity=".6"/>
    <rect x="5" y="65" width="154" height="42" rx="6" fill="#31966C" fillOpacity=".08" stroke="#31966C"/>
    <rect x="181" y="65" width="154" height="42" rx="6" fill="#CE5555" fillOpacity=".08" stroke="#CE5555"/>
    <g textAnchor="middle" fontSize="11" fill="currentColor">
      <text x="82" y="82">check_identity.py</text>
      <text x="82" y="97">--create 999</text>
      <text x="258" y="82">launch.sh --dry-run</text>
      <text x="258" y="97">旧内嵌 Python</text>
    </g>
    <path d="M82 107 V126 M258 107 V126 M78 121 L82 127 L86 121 M254 121 L258 127 L262 121" stroke="currentColor" strokeOpacity=".55" fill="none"/>
    <rect x="5" y="129" width="154" height="38" rx="6" fill="#31966C" fillOpacity=".08" stroke="#31966C"/>
    <rect x="181" y="129" width="154" height="38" rx="6" fill="#CE5555" fillOpacity=".08" stroke="#CE5555"/>
    <text x="82" y="152" textAnchor="middle" fontSize="11" fill="#31966C" fontWeight="bold">校验 999 ≠ 1201</text>
    <text x="258" y="152" textAnchor="middle" fontSize="11" fill="#CE5555" fontWeight="bold">直接写入 S1=999</text>
    <path d="M82 167 V185 M258 167 V185 M78 180 L82 186 L86 180 M254 180 L258 186 L262 180" stroke="currentColor" strokeOpacity=".55" fill="none"/>
    <rect x="5" y="188" width="154" height="42" rx="6" fill="#31966C" fillOpacity=".12" stroke="#31966C"/>
    <rect x="181" y="188" width="154" height="42" rx="6" fill="#CE5555" fillOpacity=".12" stroke="#CE5555"/>
    <text x="82" y="205" textAnchor="middle" fontSize="12" fontWeight="bold" fill="#31966C">拒绝 exit 2</text>
    <text x="258" y="205" textAnchor="middle" fontSize="12" fontWeight="bold" fill="#CE5555">接受 exit 0</text>
    <text x="82" y="220" textAnchor="middle" fontSize="10" fill="currentColor">函数级独立实测</text>
    <text x="258" y="220" textAnchor="middle" fontSize="10" fill="currentColor">入口级独立实测</text>
  </svg>
</card>

### 4.3 新增独立反例 F09：真实 launcher 首次冻结接受999

为了排除单纯源码推测，我构建了一个临时模拟工作树。

本次独立执行的边界如下：

- 将 `KIT` 和 `EXP` 两个硬编码绝对路径替换为临时目录。
- 提供模拟的两个配置文件和程序文件。
- 将 `.venv/bin/python` 指向隔离的 Python 解释器。
- 删除临时副本中的既有 run_record。
- 不修改 launcher 的冻结、种子和阶段判断逻辑。
- 仅调用 `--dry-run`。

测试条件：

```bash
S1=999 bash launch.sh --dry-run
```

实际执行结果：

```text
exit_code = 0
run_record.S1 = 999
```

这证明实际首次冻结入口仍然能够生成违反已批准实验合同的记录。

### 4.4 新增独立反例 F10：错误种子记录仍可获得 identity_ok

进一步检查 `check_identity.py` 的普通验证模式：

```python
rec = json.load(open(rec_path))

drift = {
    k: dict(frozen=rec.get(k), current=v)
    for k, v in cur.items()
    if rec.get(k) != v
}
```

其中 `cur` 只有七个哈希字段，没有 S1。

因此，只要七个哈希一致，即使记录的 S1 是999，普通身份验证仍然可能通过。

我把上述生成的错误记录及模拟配置放入与检查器预期一致的临时目录层级中，实际运行普通验证入口。

结果：

```json
{
  "identity_ok": true
}
```

Exit code：

```text
0
```

<card gap={2}>
  <title>本轮独立身份验证矩阵</title>
  <table>
    <table-row>
      <table-cell>测试场景</table-cell>
      <table-cell align="center">实际 Exit</table-cell>
      <table-cell align="end">裁决</table-cell>
    </table-row>
    <table-row>
      <table-cell>独立 --create 999</table-cell>
      <table-cell align="center">2</table-cell>
      <table-cell align="end"><text color="success" weight="medium">PASS</text></table-cell>
    </table-row>
    <table-row>
      <table-cell>launcher 首次冻结999</table-cell>
      <table-cell align="center">0</table-cell>
      <table-cell align="end"><text color="danger" weight="medium">FAIL</text></table-cell>
    </table-row>
    <table-row>
      <table-cell>错误 S1，七哈希一致</table-cell>
      <table-cell align="center">0</table-cell>
      <table-cell align="end"><text color="danger" weight="medium">FAIL</text></table-cell>
    </table-row>
    <table-row>
      <table-cell>程序文件实际发生漂移</table-cell>
      <table-cell align="center">2</table-cell>
      <table-cell align="end"><text color="success" weight="medium">PASS</text></table-cell>
    </table-row>
  </table>
</card>

其中 F08 程序文件漂移在独立模拟工作树中已经正确触发拒绝，这部分正式关闭。

上述 F09/F10 是两个独立复现结果，但属于同一个合同缺陷，不额外拆成两个新的 P1。

本轮没有实际启动 `stage-ctrl` 或 `stage-r1` 训练进程，因此不将结果扩大解释为已经动态证明错误种子的正式训练成功启动。

---

## 五、R3g 唯一最低整改处方

**只修复种子冻结与验证的单一权威入口，不需要再改其他模块。**

### R3g-01：删除平行创建实现

将 `launch.sh` 中旧的内嵌 `rec = dict(...)` 创建代码整段删除。

首次正式创建仅允许调用：

```bash
.venv/bin/python \
  "$EXP/scripts/check_identity.py" \
  --create "$S1"
```

已有正式记录时，只允许读取和验证，不得重建。

`stage-r1` 不得在正式记录缺失时自行创建记录。

建议 dry-run 使用隔离的 preview record；如果继续采用现有正式冻结方式，也必须走同一个严格创建入口，不得绕开 S1=1201。

### 普通验证模式增加 S1 强制检查

在 `check_identity.py` 普通验证模式读取记录后增加：

```python
rec = json.load(open(rec_path))

if (
    type(rec.get("S1")) is not int
    or rec["S1"] != SIGNED_S1
):
    print(json.dumps({
        "refused": True,
        "reason": "frozen S1 is not signed S1=1201"
    }))
    return 2
```

保留现有七项哈希检查及双发射前验证位置，不重新设计。

此外，当前 `full()` 在文件缺失时返回字符串 `"MISSING"`。建议创建和验证时均显式拒绝缺失文件，避免 `"MISSING" == "MISSING"` 被解释为有效身份。这是同一身份检查器的防御性修正，本轮未将其另立为独立阻断。

### 下一轮最低验收矩阵

| Case | 输入条件 | 必须结果 |
|---|---|---|
| F07 | 独立创建入口 S1=999 | exit 2 |
| F08 | 冻结后修改程序文件 | exit 2 |
| F09 | 实际 launcher 首次冻结 S1=999 | exit 2，不生成错误正式记录 |
| F10 | 既有记录 S1=999，七项哈希一致 | exit 2 |
| F11 | 首次 S1=1201，七项身份合法 | 创建及验证通过 |

F09 必须测试实际 launcher 的入口，不能再次只测试 `check_identity.py --create`。

全部使用无梯度临时工作树即可完成，不允许为了验证启动逻辑发射真实训练。

---

## 六、原始 P1 八项累计裁决

| 原始条件 | R3e | R3f |
|---|---|---|
| P1-R3-01 Runtime | CLOSED | CLOSED |
| P1-R3-02 配置差异 | CLOSED | CLOSED |
| P1-R3-03 基础评分 | CLOSED | CLOSED |
| P1-R3-04 Invalid | CLOSED | CLOSED |
| P1-R3-05 Δd | CLOSED | CLOSED |
| P1-R3-06 启动编排 | NOT_CLOSED | **NOT_CLOSED** |
| P1-R3-07 Smoke | CLOSED | CLOSED |
| P1-R3-08 提交保护 | NOT_CLOSED | **CLOSED** |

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
  {#each [{r:"R3b",n:3},{r:"R3c",n:4},{r:"R3d",n:5},{r:"R3e",n:6},{r:"R3f",n:7}] as a}
    <row align="center">
      <box width="35px"><text size="sm">{a.r}</text></box>
      <box flex={1} background="surface-tertiary" height={10} radius="sm" clip>
        <box background="#31966C" height={10} width={`${a.n/8*100}%`} radius="sm"/>
      </box>
      <text size="sm" weight="medium">{a.n}/8</text>
    </row>
  {/each}
  <caption>本轮新增关闭 P1-R3-08，仅剩 P1-R3-06。</caption>
</card>

下一轮不重新打开已关闭的七个原始条件，除非新的实际载荷直接证明存在回退。

---

## 七、机器可读正式裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R3f",
  "review_round": 3,
  "required_review_rounds": 5,
  "verdict": "NEEDS_REVISION",
  "reviewed_packet": "SUMO-HE-R3f.zip",
  "reviewed_packet_sha256": "4c751b1d583360bf41a98a952102e27b2798c26f125edbbb51a48c06aedb10d0",
  "document_gate": "PASSED",
  "implementation_gate": "NOT_PASSED",
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "route": "A2_FIXED_WALL_CLOCK",
  "registered_training_seed": 1201,
  "packet_integrity": {
    "zip_members": 51,
    "unique_zip_members": 51,
    "manifest_members": 50,
    "manifest_self_excluded": true,
    "registered_sha256_matches": 50,
    "registered_sha256_mismatches": 0,
    "missing_members": 0,
    "extra_payload_members": 0,
    "bidirectional_closure": true,
    "verdict": "PASS"
  },
  "independent_execution": {
    "score_panel": "PASS",
    "final_task_guard": "PASS",
    "admission_and_deltad": "PASS",
    "feed_expressions_offline": "PASS",
    "submit_executor": "PASS",
    "seed_registry_checker": "PASS",
    "reported_standard_control_count": 132,
    "independently_passed_test_suites": 5,
    "independently_blocked_test_suites": 0,
    "duck_rl_v2_execution": "NOT_INDEPENDENTLY_RUN"
  },
  "regression_disposition": {
    "F05_REPEATED_EPISODE": "CLOSED",
    "F06_NONFROZEN_KEY_SET": "CLOSED",
    "F06b_FROZEN_KEY_POSITIVE": "PASS",
    "F07_DIRECT_CREATE_WRONG_SEED": "CLOSED",
    "F08_PROGRAM_IDENTITY_DRIFT": "CLOSED"
  },
  "additional_independent_tests": {
    "F09_LAUNCHER_FIRST_FREEZE_WRONG_SEED": {
      "input_seed": 999,
      "expected_exit": 2,
      "actual_exit": 0,
      "actual_record_seed": 999,
      "verdict": "FALSE_ACCEPT_REPRODUCED"
    },
    "F10_EXISTING_WRONG_SEED_MATCHING_HASHES": {
      "record_seed": 999,
      "expected_exit": 2,
      "actual_exit": 0,
      "identity_ok": true,
      "verdict": "FALSE_ACCEPT_REPRODUCED"
    },
    "new_false_accept_count": 2,
    "distinct_root_cause_count": 1,
    "execution_environment": "ISOLATED_MOCK_WORKTREE",
    "launcher_path_substitution": true,
    "real_training_stage_execution": false
  },
  "final_input_binding": {
    "actual_episode_key_extraction": "IMPLEMENTED",
    "duplicate_key_detection": "IMPLEMENTED",
    "mandatory_panel_keys": "IMPLEMENTED",
    "executor_frozen_key_binding": "IMPLEMENTED",
    "production_gf_recomputation": "IMPLEMENTED",
    "r3_scope_verdict": "PASS"
  },
  "launch_identity": {
    "direct_create_fixed_seed_enforcement": "PASS",
    "launcher_first_freeze_fixed_seed_enforcement": "FAIL",
    "existing_record_fixed_seed_enforcement": "FAIL",
    "seven_hash_recomputation": "PASS",
    "ctrl_prelaunch_identity_call": "IMPLEMENTED",
    "r1_prelaunch_identity_call": "IMPLEMENTED",
    "program_drift_rejection": "VERIFIED",
    "parallel_record_creation_path": "PRESENT"
  },
  "remediation_disposition": {
    "R3f-01": "CLOSED",
    "R3f-02": "NOT_CLOSED"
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
    "R3g-01_UNIFIED_FIRST_FREEZE_AND_SIGNED_SEED_VALIDATION"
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
  "next_gate": "R3g_IMPLEMENTATION_REVIEW",
  "next_review_consumes_round_4": false
}
```

**最终裁决：R3f NEEDS_REVISION，进入 R3g，暂不进入 R4。**

本轮已经关闭 FINAL 原始任务键绑定问题。剩下的唯一阻断不需要重写框架：删除 launcher 中旧的平行创建实现，让首次创建和既有记录验证共同强制执行已冻结的 S1=1201，并通过实际入口复测。通过后即可裁决 R3 实现门是否放行。