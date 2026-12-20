# DuckBench Sumo · H-E 第 3 轮正式独立复审裁决（R3c-REDELIVERY）

<card gap={3}>
  <row align="center">
    <badge color="danger">NEEDS_REVISION</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R3c</caption>
  </row>
  <title size="xl">载荷已送达，发现真实提交准入绕过</title>
  <grid columns={3}>
    <grid-item>
      <caption>ZIP 实际成员</caption>
      <title size="2xl">47</title>
    </grid-item>
    <grid-item>
      <caption>登记哈希一致</caption>
      <title size="2xl" color="danger">33/41</title>
    </grid-item>
    <grid-item>
      <caption>独立复跑控制</caption>
      <title size="2xl" color="success">90/90</title>
    </grid-item>
  </grid>
  <divider/>
  <row>
    <text>证据交付故障</text>
    <spacer/>
    <text color="success" weight="medium">RESOLVED</text>
  </row>
  <row>
    <text>R2 文档门</text>
    <spacer/>
    <text color="success" weight="medium">PASSED</text>
  </row>
  <row>
    <text>R3 实现门</text>
    <spacer/>
    <text color="danger" weight="medium">NOT_PASSED</text>
  </row>
  <row>
    <text>R4 对抗复审</text>
    <spacer/>
    **PENDING**
  </row>
</card>

这次 ZIP 已经实际收到。我完成了解包、SHA-256 复算、源码检查、三个控制套件独立运行，以及额外的合成反例测试。上一轮的 `BLOCKED_EVIDENCE_DELIVERY` 正式解除。

**本轮不能放行的主要原因已经不是证据不足，而是独立执行证明：即使 FINAL 任务实际处于 FAIL、INVALID 或 RUNNING，当前 `submit_allowed()` 仍然可能返回 True。**

这直接威胁不可逆的现役 entry 替换保护，必须在进入 R4 之前修正。

本次没有执行训练、没有消费正式种子池、没有调用真实提交 CLI，也没有修改原始 ZIP。

---

## 一、载荷身份与完整性核验

本次裁决绑定以下实际收到的载荷：

```text
SUMO-HE-R3c.zip

SHA-256:
152b00c9985d3300409d1a8edf70f8c3fb960f36dde37f5df27769a9a32a49e0

ZIP members: 47
Registered members: 41
```

### 1.1 哈希清单没有闭合

<card gap={3}>
  <title>41 项登记文件逐字节复算</title>
  <box direction="row" height={30} radius="md" clip gap={0}>
    <box width="80.49%" background="#31966C" justify="center" align="center">
      <text color="#ffffff" weight="medium">33</text>
    </box>
    <box width="9.755%" background="#D39C38" justify="center" align="center">
      <text color="#ffffff" weight="medium">4</text>
    </box>
    <box width="9.755%" background="#CC5555" justify="center" align="center">
      <text color="#ffffff" weight="medium">4</text>
    </box>
  </box>
  <row align="center">
    <box size="10px" radius="sm" background="#31966C"/>
    <text>SHA-256 一致</text>
    <spacer/>
    **33**
  </row>
  <row align="center">
    <box size="10px" radius="sm" background="#D39C38"/>
    <text>文件存在但哈希不符</text>
    <spacer/>
    **4**
  </row>
  <row align="center">
    <box size="10px" radius="sm" background="#CC5555"/>
    <text>登记文件缺失</text>
    <spacer/>
    **4**
  </row>
</card>

以下为实际复算结果，而非根据正文推断：

| 文件 | 独立核验 |
|---|---|
| `contracts/required_gates_mapping.md` | <text color="danger">HASH MISMATCH</text> |
| `scripts/arm_admission.py` | <text color="danger">HASH MISMATCH</text> |
| `scripts/test_admission_and_deltad.py` | <text color="danger">HASH MISMATCH</text> |
| `evidence/runtime_trace_medium.json` | <text color="danger">HASH MISMATCH</text> |
| `scripts/results_admission_and_deltad.json` | MISSING |
| `duck-rl/configs/sumo/board_aligned.py` | MISSING |
| `duck-rl/configs/sumo/raw_host.py` | MISSING |
| `duck-rl/configs/sumo/raw_host_smoke.py` | MISSING |

另外，ZIP 内存在：

```text
scripts/results_admission_and_deltad.py
```

实际内容是 JSON，而登记名册期望的是 `.json`。独立重新运行测试后，测试脚本能够正常生成正确扩展名的结果文件。

四个哈希不符的文件恰好集中在本次新增 G-F 判据和时间口径修正涉及的范围，**与先生成哈希表、再修改文件、最后打包的情形相容**。目前不能确认具体构建过程，也没有证据表明是故意替换。

新增阻断：

**P1-R3c-01 — PACKET_MANIFEST_NOT_CLOSED**

整改不涉及实验设计，只需要在全部工件生成完毕后重建名册，并对最终 ZIP 自身执行一次完整验证。

---

## 二、独立控制套件执行结果

我在解包后的临时副本内执行了实际脚本，其中三个套件在隔离 Python 环境下成功完成。

<card gap={3}>
  <row align="center">
    <title size="2xl" color="success">90 / 90</title>
    <spacer/>
    <caption>已独立执行的登记控制</caption>
  </row>
  {#each [{n:"score_panel",v:30},{n:"final_task_guard",v:23},{n:"admission_and_deltad",v:37}] as a}
    <box gap={1}>
      <row>
        <text size="sm">{a.n}</text>
        <spacer/>
        **{a.v}/{a.v}**
      </row>
      <box height={8} background="#31966C" radius="full"/>
    </box>
  {/each}
  <divider/>
  <row>
    <text>feed_expressions</text>
    <spacer/>
    <text color="warning" weight="medium">0/17 可执行</text>
  </row>
  <caption>缺少 duck_rl 运行时依赖；17 项是未执行，不是测试失败。</caption>
</card>

表达式测试的实际阻塞为：

```text
ModuleNotFoundError: No module named 'duck_rl'
```

因此本轮完整控制口径应为：

\[
30+23+37+17=107
\]

其中 90 项独立复跑成功，17 项仍为提交方报告通过。

需要强调：**90 项原有测试全部通过，与下面发现真实的准入漏洞并不矛盾。** 原有测试没有覆盖相应的跨状态和名册收缩反例。

---

## 三、最严重发现：FINAL 失败仍可通过提交准入

### P1-R3c-02 — FINAL_STATE_AUTHORITY_BYPASS

实际检查 `scripts/final_task_guard.py` 中的 `submit_allowed()`，发现：

```python
if task.get('state') not in (
    'RUNNING', 'PASS', 'FAIL', 'INVALID'
):
    return False, ...
```

随后判断的是：

```python
if admission['final_state'] != 'PASS':
    return False, ...
```

这意味着实际任务状态只要属于四个枚举之一，就可以进入后续判断。而最终 PASS 来自另一份独立的 admission 声明。

两者没有强制一致。

### 3.1 独立反例实测

我使用隔离的合成 admission，以包内普通文件作为模拟导出工件，实际计算其完整 SHA-256，提供全部 12 项绿门，仅改变底层 task.state。

没有调用真实提交执行器。

| 实际 task.state | admission.final_state | 应有结果 | 实际返回 |
|---|---|---|---|
| FAIL | PASS | 拒绝 | <text color="danger" weight="medium">True</text> |
| INVALID | PASS | 拒绝 | <text color="danger" weight="medium">True</text> |
| RUNNING | PASS | 拒绝 | <text color="danger" weight="medium">True</text> |

三次实际返回完全相同：

```python
(True, 'all positive conditions hold')
```

<card gap={2}>
  <title>当前实现的错误接受路径</title>
  <svg viewBox="0 0 340 214" width="100%">
    <rect x="5" y="7" width="154" height="47" rx="7" fill="#CE5555" fillOpacity=".11" stroke="#CE5555"/>
    <rect x="181" y="7" width="154" height="47" rx="7" fill="#31966C" fillOpacity=".1" stroke="#31966C"/>
    <g fontSize="11" textAnchor="middle" fill="currentColor">
      <text x="82" y="25">实际 FINAL task</text>
      <text x="82" y="42" fill="#CE5555" fontWeight="bold">FAIL / INVALID</text>
      <text x="258" y="25">admission 自述</text>
      <text x="258" y="42" fill="#31966C" fontWeight="bold">PASS</text>
    </g>
    <path d="M82 54 V74 H170 V89 M258 54 V74 H170" stroke="currentColor" strokeOpacity=".55" fill="none" strokeWidth="1.4"/>
    <path d="M166 84 L170 90 L174 84" fill="none" stroke="currentColor"/>
    <rect x="39" y="91" width="262" height="43" rx="7" stroke="#D39C38" fill="#D39C38" fillOpacity=".1"/>
    <text x="170" y="108" textAnchor="middle" fill="currentColor" fontSize="11">只检查 task 属于可接受枚举</text>
    <text x="170" y="124" textAnchor="middle" fill="currentColor" fontSize="11">未验证两侧终态相等</text>
    <path d="M170 134 V155 M166 150 L170 156 L174 150" stroke="currentColor" fill="none"/>
    <rect x="68" y="158" width="204" height="43" rx="7" fill="#CE5555" fillOpacity=".12" stroke="#CE5555"/>
    <text x="170" y="175" fontSize="12" fontWeight="bold" textAnchor="middle" fill="#CE5555">submit_allowed = True</text>
    <text x="170" y="191" fontSize="11" textAnchor="middle" fill="currentColor">独立反例 3/3 错误接受</text>
  </svg>
</card>

### 3.2 最小修复

必须将真实 FINAL 任务终态作为权威来源：

```python
if task.get("state") != "PASS":
    return False, "authoritative FINAL task is not PASS"

if admission.get("final_state") != task["state"]:
    return False, "FINAL state mismatch"
```

但仅修复上述两行还不够，还应确保该 PASS 只能由完整的冻结任务及真实 G-F 验收结果产生。

不能由一份独立的 `submission_admission.json` 自行创造 FINAL PASS。

---

## 四、G-F 已实现，但尚未真正接入提交保护

### P1-R3c-03 — FINAL_GATE_DISCONNECTED

本轮新增的 `arm_admission.gf_verdicts()` 确实存在，我已经看到其实现。

以下工作予以确认：

| G-F 判据 | 代码检查 |
|---|---|
| Camper hp 非退化 | PASS |
| Hard hp 非退化 | PASS |
| Camper falls 非退化 | PASS |
| Hard falls 非退化 | PASS |
| Camper red_zone 非退化 | PASS |
| Hard red_zone 非退化 | PASS |
| Camper G5 | PASS |
| Hard G5 | PASS |
| H2H ≥64 hp | PASS |
| 输入完整性 | PARTIAL |

特别是 red_zone 新增行确实存在，`gf3` 反例也独立运行通过。

这一部分不能再笼统地说成“没做 FINAL 非退化”。

**真正的问题是，提交函数并不要求提供这些 G-F 行。**

`submit_allowed()` 要求字段为：

```python
required = [
    'owner_auto_submit',
    'r5_authorized',
    'selected_arm',
    'arm_eligible',
    'selected_export_sha256',
    'final_state',
    'gate_verdicts',
    'integrity_ok'
]
```

其中 `gate_verdicts` 的名册校验只使用：

```python
want = set(REQUIRED_GATES)
```

这对应的是 SELECTION 名册。

没有强制验证独立的 FINAL 10 项名册，没有要求提供 `gf_verdicts`，也没有从实际 FINAL 工件重建该组判据。

上一节三个成功绕过的反例，没有提供任何 G-F 行。

这与送审文档声称的：

> submit_allowed 只消费 gf_green（FINAL）+ REQUIRED_GATES（SELECTION）两组结果。

不一致。

### 4.1 FINAL 输入完整性也没有完全闭合

当前 `gf_verdicts()` 主要检查：

```python
final_panels['camper']['rounds'] == \
    baseline_panels['camper']['rounds']
```

及对应 hard 等式。

但双方轮数相等不意味着双方均为完整的 64 轮，也不意味着 seed × side 配对集合相同。

需要完成以下已有合同的不变量：

- 候选 camper、hard、h2h 和基线 camper、hard 五个面板必须分别为 64 轮。
- 各面板必须覆盖冻结 seed × side 集合，不允许同数量重复替代。
- H2H 的解析异常和 provisional 也必须进入完整性判断。
- FINAL 判据必须由已锁定任务的结果生成，并绑定候选与基线身份。

本次收到的 `final_tasks.json` 独立检查确有 **320 个唯一键**，这一构建成果予以保留。问题在于静态名册与最终允许提交之间的实际约束链。

---

## 五、两个空真值及名册收缩漏洞

### P1-R3c-04 — AGGREGATOR_ROSTER_SHRINK

我额外独立运行了两个极小反例。

### 5.1 空 FINAL verdicts 可以通过

实际调用：

```python
gf_green({})
```

实际返回：

```python
(True, [])
```

原因是当前实现仅收集不合格项：

```python
refusal = [
    k for k, v in rows.items()
    if ...
]

return (len(refusal) == 0), refusal
```

空字典没有坏项，于是被判为全绿。

正确逻辑应先要求名册完整，其次才验证每一项。

### 5.2 三个面板各留下一个虚构绿门，仍然通过

独立反例：

```python
ckpt_green({
    "camper": {"x": {"pass_": True}},
    "hard":   {"x": {"pass_": True}},
    "h2h":    {"x": {"pass_": True}}
})
```

实际返回：

```python
(True, 'green')
```

因此即使完全缺失 G1、G2、G3、G4、G5 和 parse_integrity，checkpoint 层也可被判为绿色。

| 独立反例 | 应有结果 | 实际 |
|---|---|---|
| FINAL 空名册 | False | <text color="danger">True</text> |
| 三面板各一个虚构门 | False | <text color="danger">True</text> |
| task FAIL + admission PASS | False | <text color="danger">True</text> |
| task INVALID + admission PASS | False | <text color="danger">True</text> |
| task RUNNING + admission PASS | False | <text color="danger">True</text> |

**以上五个反例均为本轮实际独立运行所得，不是静态推测。**

整改应共享统一的名册定义：

```python
SELECTION_REQUIRED = {
    "camper": {...},
    "hard": {...},
    "h2h": {...}
}

FINAL_REQUIRED = frozenset({...})
```

在 `ckpt_green()`、`gf_green()` 和 `submit_allowed()` 三个入口分别执行精确集合检查，再做严格布尔、provisional、INCONCLUSIVE、anomaly 检查。

另外，`required_gates_mapping.md` 标题仍写 FINAL 12 行，而按实现和表格计算为 10 行。这是文档勘误，不单独新增阻断。

---

## 六、授权入口重新引入了严格布尔绕过

### P1-R3c-05 — AUTHORIZATION_SOURCE_COERCION

`final_task_guard.strict_bool()` 本身已有严格类型保护，但实际 `submit_executor.py` 在进入保护函数之前执行了：

```python
admission['r5_authorized'] = (
    bool(r5.get('authorized')) is True
)

admission.setdefault(
    'owner_auto_submit',
    bool(r5.get('owner_auto_submit')) is True
)
```

这里存在两个独立问题。

**第一，提前使用 `bool()` 消除了原始值的类型信息。**

| R5 原始值 | Python 转换后 | 正确授权结果 |
|---|---|---|
| `true` | True | 允许进入后续判断 |
| `false` | False | 拒绝 |
| `"false"` | True | 拒绝 |
| `"0"` | True | 拒绝 |
| `1` | True | 拒绝 |
| `[false]` | True | 拒绝 |

所以即使纯函数现有 s12、s13 测试全部通过，真实执行入口仍可把非法授权值预处理为合法布尔 True。

**第二，`setdefault()` 允许 admission 自带字段覆盖权威授权来源。**

若 admission 已包含 `owner_auto_submit=True`，而 R5 文件明确给出 false，当前写法不会覆盖 admission 的 True。

最小修复：

```python
admission["r5_authorized"] = (
    r5.get("authorized") is True
)

admission["owner_auto_submit"] = (
    r5.get("owner_auto_submit") is True
)
```

更稳妥的是直接传递原始值给统一授权验证器，保留严格类型错误原因。

实际执行器路径必须接受与纯函数相同的负对照，不能只测 `submit_allowed()`。

本轮该项为实际源码确认的缺陷，没有调用真实提交命令验证。

---

## 七、启动器未接入独立后端检查程序

### P1-R3c-06 — LAUNCH_ORCHESTRATION_NOT_CONNECTED

这是另外一个与申报内容不一致的地方。

包内确实存在独立的：

```text
scripts/check_backend.py
scripts/runtime_identity.py
contracts/runtime_identity.json
run_record.json
```

实际 `run_record.json` 是合法 JSON，S1=1201，配置、程序和合同记录使用完整 SHA-256。上述改善予以确认。

但 `launch.sh` 的实际内容仍然包括旧的内嵌版本：

```bash
check_backend() {
  .venv/bin/python - "$1" <<'PY'
import json, sys
s = json.load(open(sys.argv[1] + "/summary.json"))
fb = s.get("mlx_fallback")
print(json.dumps(dict(
    learner=s.get("learner"),
    mlx_fallback=fb,
    verdict="OK" if fb is None
                 else "INVALID_BACKEND_DRIFT"
)))
PY
}
```

该版本仍然存在上一轮明确指出的问题：缺失 `mlx_fallback` 时，`.get()` 返回 None。

更关键的是，实际启动部分为：

```bash
uv run python train.py ... \
  --label sumo-ctrl ... --detach
```

而 R1 的启动仍然是注释：

```bash
# uv run python train.py ... \
#   --label sumo-r1 ... --detach
```

没有形成真正的 CTRL 完成、后端核验、R1 串行启动、R1 后端核验的闭环。

<card gap={2}>
  <title>实际启动器与冻结要求的差异</title>
  <grid columns={2} gap={3}>
    <grid-item>
      <caption>当前包内实现</caption>
      <box border radius="md" padding={2} align="center">
        <text size="sm">写 run_record</text>
      </box>
      <box align="center"><icon name="arrow-down" color="secondary"/></box>
      <box border radius="md" padding={2} align="center">
        <text size="sm">CTRL --detach</text>
      </box>
      <box align="center"><icon name="arrow-down" color="secondary"/></box>
      <box background="surface" border radius="md" padding={2} align="center">
        <text color="danger" size="sm">脚本结束</text>
      </box>
      <caption>R1 仅注释；独立检查器未接入。</caption>
    </grid-item>
    <grid-item>
      <caption>最低完整执行路径</caption>
      {#each ["冻结身份和 run_record","CTRL 启动并等待终态","后端与完成性核验","R1 启动并等待终态","后端与完成性核验"] as s,i}
        {#if i>0}<box align="center"><icon name="arrow-down" size="sm" color="secondary"/></box>{/if}
        <box border radius="md" padding={2} align="center">
          <text size="sm">{s}</text>
        </box>
      {/each}
    </grid-item>
  </grid>
</card>

不强制要求单一 shell 进程持续等待。如果采用人工分阶段启动，也完全可以，但必须将两次启动做成可验证的阶段入口，R1 入口需要检查 CTRL 真实终态和后端结果，不能只留操作注释。

此外，当前 `run_record` 没有登记 `runtime_identity.json` 的完整哈希。运行时身份登记文件存在，并不意味着首进程启动前已经将它绑定到本次运行。

本项只需要做 dry-run 或模拟 summary 测试，仍然不允许启动正式训练。

---

## 八、Runtime trace：主要技术矛盾已经解决

### P1-R3-01 — NOT_CLOSED，剩余为证据身份及可复跑问题

这一项本轮有实质性进展。

实际读取 `evidence/runtime_trace_medium.json` 后，确认其节点直方图与送审正文相符。

| 节点 | 完整直方图 | ZIP 内保存的 rows |
|---|---:|---:|
| open | 80 | 20 |
| settle | 60 | 15 |
| home | 290 | 35 |
| face | 915 | 25 |
| push | 2,555 | 505 |
| spin_r | 50 | 0 |
| find | 50 | 0 |
| **合计** | **4,000** | **600** |

时间计算：

\[
4000\times0.02=80.0\text{ s}
\]

本次更正成立。50Hz world tick 与 10Hz program tick 的解释也与直方图五倍数关系相容。

### 8.1 有效指令与策略输入槽位

我对 ZIP 中保存的 600 条 medium trace 行进行了逐行比较。

<card gap={3}>
  <caption>已保存 trace 行的命令与策略观测一致性</caption>
  <title size="2xl" color="success">599 / 599</title>
  <box height={9} radius="full" background="#31966C"/>
  <row>
    <text>有效命令与观测相等</text>
    <spacer/>
    **599**
  </row>
  <row>
    <text>同时存在但数值不一致</text>
    <spacer/>
    **0**
  </row>
  <row>
    <text>初始 open 缺少观测字段</text>
    <spacer/>
    **1**
  </row>
  <divider/>
  <caption>比较的是导出 trace 中保留至四位小数的数值，不是原始浮点内存逐位比较。</caption>
</card>

唯一没有对应观测的是 seed 0、tick 0.0 的初始 open 行，不是 face 或 push 行。

因此：

- face 节点有效指令证据接受。
- push.vx=0 的运行时观察继续接受。
- obs[48:61] 与有效命令的已保存样本一致性接受。
- 原来的 40.7s 时间错误关闭。
- 不要求重新冒烟，不要求 intrusive let instrumentation。

但不能把当前 ZIP 中的 600 条保存行描述为已经独立检查全部 4,000 条逐 tick 对应关系。特别是 medium trace 本身还是四个哈希不符文件之一。

剩余要求仅为修复名册，以及使 17 项表达式测试能在审查包依赖下运行，或者提供可独立检查的相应运行时原件和逐例证据。

---

## 九、评分与 Δd 的独立判定

### P1-R3-03 — CLOSED

现有 `score_panel.py` 与其 30 项控制已实际取得，并独立复跑通过。评分逻辑与官方 JSON、异常处理、G5 及 provisional 的核心实现获得确认。

本次将基础评分器实现条件关闭。

后续发现的 checkpoint 名册和部署端聚合问题归入 R3-08，不再重复挂在基础评分器上。

### P1-R3-05 — NOT_CLOSED，发现偶数样本中位数错误

本轮确认 `1e-6` 与 `1e-9` 的用途没有此前担心的直接混用。合成测试和实际 trace 时间一致性使用不同场景，原容差疑问关闭。

但实际 `diag_delta_d.py` 中存在：

```python
median=sorted(dd)[len(dd) // 2]
```

这是偶数样本中的上中位数，不是通常使用的样本中位数。

例如：

```python
dd = [-0.10] * 6 + [0.10] * 6
```

正确结果：

\[
\operatorname{median}(dd)
=\frac{-0.10+0.10}{2}=0
\]

当前代码将返回：

\[
0.10
\]

<card gap={2}>
  <title>12 对样本的中位数反例</title>
  <svg viewBox="0 0 340 132" width="100%">
    <line x1="18" y1="65" x2="322" y2="65" stroke="currentColor" strokeOpacity=".28"/>
    {#each Array.from({length:12},(_,i)=>i) as i}
      <circle cx={27+i*26} cy="65" r="8" fill={i<6?"#6389B9":"#31966C"}/>
    {/each}
    <path d="M157 52 V35 H183 V52" fill="none" stroke="currentColor" strokeWidth="1.3"/>
    <text x="170" y="24" fontSize="11" textAnchor="middle" fill="currentColor">正确：中间两项均值 = 0</text>
    <path d="M183 77 V98 H225" stroke="#CE5555" fill="none" strokeWidth="1.3"/>
    <text x="228" y="102" fill="#CE5555" fontSize="11">当前：+0.10</text>
    <text x="88" y="90" fill="#6389B9" fontSize="11" textAnchor="middle">6 × −0.10</text>
    <text x="250" y="48" fill="#31966C" fontSize="11" textAnchor="middle">6 × +0.10</text>
  </svg>
</card>

上一轮冻结的 12 对已知答案之所以没有暴露这个错误，是因为该样本两个中间位置正好均为零。

最小修复：

```python
from statistics import median

paired_median = median(dd)
```

保持先逐对作差、后求中位数的顺序不变，同时保留原有小样本 `NOT_EVALUABLE` 条件。

该项是诊断正确性问题，不将其升级为新的部署效果门，也不改变 G5。

---

## 十、七项实现条件累计裁决

| 编号 | 当前裁决 | 说明 |
|---|---|---|
| P1-R3-01 | <badge color="warning">NOT_CLOSED</badge> | 技术解释接受；trace 登记哈希与表达式依赖剩余 |
| P1-R3-02 | <badge color="success">CLOSED</badge> | 维持配置差异裁决 |
| P1-R3-03 | <badge color="success">CLOSED</badge> | 30 项基础评分控制独立通过 |
| P1-R3-04 | <badge color="success">CLOSED</badge> | 维持官方 invalid 语义边界 |
| P1-R3-05 | <badge color="warning">NOT_CLOSED</badge> | 偶数样本中位数错误 |
| P1-R3-06 | <badge color="danger">NOT_CLOSED</badge> | 后端检查与串行启动器未接通 |
| P1-R3-07 | <badge color="success">CLOSED</badge> | 冒烟合规报告保持接受 |
| P1-R3-08 | <badge color="danger">NOT_CLOSED</badge> | 终态、授权、FINAL、名册聚合均有缺口 |

<card gap={2}>
  <row align="center">
    <title>R3 累计实现门进度</title>
    <spacer/>
    <title size="xl">4/8</title>
  </row>
  <box direction="row" gap={1}>
    {#each [false,true,true,true,false,false,true,false] as ok,i}
      <box flex={1} gap={1} align="center">
        <box height={12} width="100%" radius="sm" background={ok?"#31966C":"#D39C38"}/>
        <caption>0{i+1}</caption>
      </box>
    {/each}
  </box>
  <caption>新增关闭 1 项，维持关闭 3 项，剩余 4 个原始实现条件。</caption>
</card>

另将载荷身份不一致作为跨条件完整性阻断处理，不撤销此前已经获得的设计和配置比较批准。

---

## 十一、R3d 最小整改清单

下一轮仍属于五轮纪律中的第三轮，不消耗第四轮。按下表集中整改，不增加实验维度。

| 整改编号 | 最小交付 | 验收标准 |
|---|---|---|
| R3d-01 | 重建 ZIP 和名册 | 无缺失、无错误扩展名、登记哈希全部一致 |
| R3d-02 | 修正 FINAL 权威状态 | FAIL、INVALID、RUNNING 与 admission PASS 三个反例全部拒绝 |
| R3d-03 | 接通真实 G-F 结果 | 无 G-F、缺 red_zone、缺 h2h、假配对、非64轮均拒绝 |
| R3d-04 | 统一严格门名册 | `gf_green({})` 与虚构单门 checkpoint 均拒绝 |
| R3d-05 | 修复执行器授权来源 | `"false"`、1、授权冲突、文件缺失全部拒绝，模拟提交调用为0 |
| R3d-06 | 接通实际启动器 | 无梯度 dry-run 能证明 CTRL→检查→R1→检查的阶段顺序及异常停止 |
| R3d-07 | 修正 Δd 中位数 | 12 个正负对称样本返回0，原配对已知答案保持通过 |
| R3d-08 | 运行时证据收尾 | trace 哈希一致，表达式验证依赖或独立可审证据齐备 |

我本轮额外执行的五个绕过反例属于正常的实现一致性检查，不提前开展 R4 全面对抗矩阵。文件替换竞态、进程并发、半写入恢复、重复消费和提交重试等完整对抗测试仍留给 R4。

**不要求重新训练，也不允许为了修正上述问题消耗任何正式模拟池。**

---

## 十二、机器可读正式裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R3c",
  "delivery": "REDELIVERY",
  "review_round": 3,
  "required_review_rounds": 5,
  "verdict": "NEEDS_REVISION",
  "reviewed_packet": "SUMO-HE-R3c.zip",
  "reviewed_packet_sha256": "152b00c9985d3300409d1a8edf70f8c3fb960f36dde37f5df27769a9a32a49e0",
  "evidence_delivery": "RESOLVED",
  "document_gate": "PASSED",
  "implementation_gate": "NOT_PASSED",
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "route": "A2_FIXED_WALL_CLOCK",
  "registered_training_seed": 1201,
  "packet_integrity": {
    "zip_members": 47,
    "registered_members": 41,
    "sha256_match": 33,
    "sha256_mismatch": 4,
    "missing_registered_members": 4,
    "verdict": "FAIL"
  },
  "independent_execution": {
    "score_panel": {
      "passed": 30,
      "total": 30
    },
    "final_task_guard": {
      "passed": 23,
      "total": 23
    },
    "admission_and_deltad": {
      "passed": 37,
      "total": 37
    },
    "feed_expressions": {
      "executed": 0,
      "reported_total": 17,
      "status": "BLOCKED_MISSING_DUCK_RL"
    },
    "registered_controls_passed": 90,
    "registered_controls_executed": 90,
    "additional_false_accepts_reproduced": 5
  },
  "independently_reproduced_false_accepts": [
    "TASK_FAIL_ADMISSION_PASS",
    "TASK_INVALID_ADMISSION_PASS",
    "TASK_RUNNING_ADMISSION_PASS",
    "EMPTY_FINAL_GATE_ROSTER",
    "CHECKPOINT_GATE_ROSTER_SHRINK"
  ],
  "runtime_trace": {
    "medium_histogram_ticks": 4000,
    "recomputed_match_seconds": 80.0,
    "time_accounting": "ACCEPTED",
    "saved_rows": 600,
    "comparable_command_observation_rows": 599,
    "matching_command_observation_rows": 599,
    "missing_initial_observation_rows": 1,
    "face_saved_rows": 25,
    "face_runtime_evidence": "ACCEPTED_WITH_SCOPE_LIMITATIONS",
    "push_host_recipe_difference": "ACCEPTED",
    "full_trace_identity": "HASH_MISMATCH"
  },
  "final_task_manifest": {
    "unique_keys": 320,
    "static_cardinality": "PASS",
    "submission_binding": "NOT_PASSED"
  },
  "condition_disposition": {
    "P1-R3-01": "NOT_CLOSED",
    "P1-R3-02": "CLOSED",
    "P1-R3-03": "CLOSED",
    "P1-R3-04": "CLOSED",
    "P1-R3-05": "NOT_CLOSED",
    "P1-R3-06": "NOT_CLOSED",
    "P1-R3-07": "CLOSED",
    "P1-R3-08": "NOT_CLOSED"
  },
  "cumulative_closed_count": 4,
  "unresolved_original_implementation_conditions": 4,
  "open_conditions": [
    "R3d-01_PACKET_INTEGRITY",
    "R3d-02_AUTHORITATIVE_FINAL_STATE",
    "R3d-03_FINAL_GATE_BINDING",
    "R3d-04_STRICT_GATE_ROSTERS",
    "R3d-05_EXECUTOR_AUTHORIZATION",
    "R3d-06_LAUNCH_BACKEND_ORCHESTRATION",
    "R3d-07_PAIRED_MEDIAN",
    "R3d-08_RUNTIME_EVIDENCE_CLOSURE"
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
  "next_gate": "R3d_IMPLEMENTATION_REVIEW",
  "next_review_consumes_round_4": false
}
```

**最终裁决：R3c NEEDS_REVISION，进入 R3d 实现整改，不进入 R4。**

本轮最重要的结论是，H-E 的研究方向不需要重新论证，raw 的有效指令机制也已经取得实质性的运行时支持。现在必须优先解决的是**失败的 FINAL 任务仍可能被提交、授权值被错误转换，以及验收函数与真实执行链脱节**。这些问题全部可以通过离线合成测试解决，不需要付出任何一次正式训练或不可逆的榜单替换代价。