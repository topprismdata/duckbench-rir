# DuckBench Sumo · H-E 第 3 轮独立复审裁决（R3d）

<card gap={3}>
  <row align="center">
    <badge color="danger">NEEDS_REVISION</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R3d</caption>
  </row>
  <title size="xl">上一轮五个绕过已修复，FINAL 数据绑定与启动编排仍未闭合</title>
  <grid columns={3}>
    <grid-item>
      <caption>独立复跑通过</caption>
      <title size="2xl" color="success">107/107</title>
    </grid-item>
    <grid-item>
      <caption>表达式测试阻塞</caption>
      <title size="2xl" color="warning">17</title>
    </grid-item>
    <grid-item>
      <caption>新增错误接受</caption>
      <title size="2xl" color="danger">4</title>
    </grid-item>
  </grid>
  <divider/>
  <row>
    <text>R2 文档门</text>
    <spacer/>
    <text color="success" weight="medium">PASSED</text>
  </row>
  <row>
    <text>R3 实现门累计关闭</text>
    <spacer/>
    **5/8**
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

本轮 ZIP 已实际取得。我完成了 ZIP 成员检查、整包 SHA-256 复算、关键源码审查、五个测试脚本的独立运行尝试，以及额外的合成反例测试。

**R3c 的五个错误接受反例已经整改，但本轮不能进入 R4。** 原因有四个：包内不存在声明的哈希名册、FINAL 数据完整性仍可绕过、启动器未完成真正的冻结与终态闭环、表达式测试仍不具备离线自包含能力。

本轮没有运行训练，没有调用真实提交命令，没有消费正式比赛种子，也没有修改原始 ZIP。

---

## 一、载荷身份与实际收件结果

本次裁决绑定实际收到的文件：

```text
SUMO-HE-R3d.zip

SHA-256:
9b2e62f946964798bea460c60f2ceb08822f29fa0c75b0b96a61d1febbdb76cf

ZIP members: 48
```

### R3d-01：NOT_CLOSED

你本轮声明：

> 48 成员逐字节哈希 = 48 登记项。

但我实际枚举 ZIP 中全部 48 个成员后发现：

| 核验对象 | 实际结果 |
|---|---|
| ZIP 可正常读取 | PASS |
| ZIP 成员数为 48 | PASS |
| `evidence/r3_file_hashes.json` | <text color="danger">MISSING</text> |
| ZIP comment 内登记信息 | 空 |
| 48 项登记哈希逐一核验 | NOT_VERIFIABLE |
| `compiled_feed_asts.json` | PRESENT |
| 三份测试结果 JSON | PRESENT |
| `run_record.json` | PRESENT |
| `runtime_identity.json` | PRESENT |

ZIP 最后一个成员为：

```text
SUMO-HE-R3d/evidence/compiled_feed_asts.json
```

包内没有 `r3_file_hashes.json`，也没有另外一份等价的 packet manifest。

因此，我可以确认本轮 ZIP 有 48 个文件，但不能确认这 48 个文件与发送方登记的 48 个哈希一致。

### 最小整改：明确解决名册自引用问题

建议直接采用以下结构：

```text
SUMO-HE-R3e.zip
├── 48 个既定载荷文件
└── packet-manifest.json
```

其中：

- ZIP 成员共 49 个。
- manifest 登记其余 48 个文件的完整 SHA-256 和字节数。
- manifest 不登记自身。
- ZIP 整包 SHA-256 在送审正文中外置登记。
- 验证器要求 ZIP 成员集合严格等于登记集合加 manifest 自身。

不要要求内嵌 manifest 同时登记最终 ZIP 自身的 SHA-256，避免引入自引用问题。

如果采用外置 manifest，48 个 ZIP 成员也可以保持不变，但必须将该 manifest 作为第二个实际附件提交。

---

## 二、独立执行 124 项申报控制中的 107 项

<card gap={3}>
  <caption>本轮申报总控制数</caption>
  <row align="center">
    <title size="2xl">124</title>
    <spacer/>
    <text color="success" weight="medium">已执行项目全部通过</text>
  </row>
  {#each [{n:"score_panel",v:30,ok:true},{n:"final_task_guard",v:29,ok:true},{n:"admission_and_deltad",v:41,ok:true},{n:"submit_executor",v:7,ok:true},{n:"feed_expressions",v:17,ok:false}] as a}
    <box gap={1}>
      <row>
        <text size="sm">{a.n}</text>
        <spacer/>
        <text color={a.ok?"success":"warning"} weight="medium">{a.ok?`${a.v}/${a.v}`:"BLOCKED"}</text>
      </row>
      <box height={8} radius="full" background="surface-tertiary" clip>
        <box height={8} radius="full" background={a.ok?"#31966C":"#D39C38"} width={`${a.v/41*100}%`}/>
      </box>
    </box>
  {/each}
  <divider/>
  <box direction="row" gap={0} radius="full" height={14} clip>
    <box background="#31966C" width="86.29%"/>
    <box background="#D39C38" width="13.71%"/>
  </box>
  <row>
    <text size="sm" color="success">107 项通过</text>
    <spacer/>
    <text size="sm" color="warning">17 项未执行</text>
  </row>
</card>

实际独立运行结果：

| 脚本 | 结果 | Exit |
|---|---:|---:|
| `test_score_panel.py` | 30/30 | 0 |
| `test_final_task_guard.py` | 29/29 | 0 |
| `test_admission_and_deltad.py` | 41/41 | 0 |
| `test_submit_executor.py` | 7/7 | 0 |
| `test_feed_expressions.py` | 依赖阻塞 | 1 |

17 项表达式测试不计为失败，因为脚本在进入测试主体之前就已经终止，但也不能计入独立通过。

---

## 三、R3c 五个错误接受反例：全部关闭

这是本轮获得的明确进展。

| 上轮独立反例 | R3c | R3d |
|---|---|---|
| task FAIL + admission PASS | 错误接受 | <text color="success">正确拒绝</text> |
| task INVALID + admission PASS | 错误接受 | <text color="success">正确拒绝</text> |
| task RUNNING + admission PASS | 错误接受 | <text color="success">正确拒绝</text> |
| `gf_green({})` | 错误接受 | <text color="success">正确拒绝</text> |
| 三个面板均只有虚构单门 | 错误接受 | <text color="success">正确拒绝</text> |

### R3d-02：CLOSED

实际源码已经改为：

```python
if task.get('state') != 'PASS':
    ...

if admission.get('final_state') != task.get('state'):
    ...
```

权威 FINAL 状态与 admission 声明必须同时满足要求。

上一轮最危险的 FAIL、INVALID、RUNNING 直接放行路径已经关闭。

### R3d-04：CLOSED

`SELECTION_REQUIRED` 与 `FINAL_REQUIRED` 已经实际存在，`ckpt_green()` 和 `gf_green()` 增加了名册完整性检查。

空集合与收缩集合不能再依靠 vacuous truth 获得绿色判据。

### R3d-05：CLOSED

实际执行器中已经删除原先的 `bool()` 强制转换与 `setdefault()`：

```python
admission['r5_authorized'] = (
    r5.get('authorized') is True
)

admission['owner_auto_submit'] = (
    r5.get('owner_auto_submit') is True
)
```

授权记录缺失直接拒绝，执行器的七个控制也独立运行通过。

这一项按本轮限定的授权来源与类型语义正式关闭。后续真实 R5 授权记录的来源真实性仍属于 R5 本身，不在这里提前批准。

---

## 四、R3d-03：FINAL 门名册完整，但输入数据仍可绕过

**裁决：NOT_CLOSED。**

这是本轮最重要的剩余问题。

我确认 `submit_allowed()` 已经新增：

```python
gf = admission.get('gf_rows')
```

并检查：

- `gf_rows` 必须存在；
- 必须匹配 FINAL_REQUIRED；
- `gf_green()` 必须通过。

因此，原先完全不提供 G-F 门也能提交的问题获得修正。

但是，`gf_verdicts()` 的真实输入完整性检查仍然只有以下两项：

```python
if final_panels['camper']['rounds'] != \
        baseline_panels['camper']['rounds']:
    return ...

if final_panels['hard']['rounds'] != \
        baseline_panels['hard']['rounds']:
    return ...
```

随后直接生成：

```python
G_F_input_integrity = dict(
    pass_=True,
    detail=dict(
        rounds=final_panels['camper']['rounds']
    )
)
```

没有看到提交正文声称的 64 轮强制检查，也没有看到冻结 seed × side 键级配对检查。

### 4.1 新增三个独立复现的错误接受反例

我直接复用了包内 `test_admission_and_deltad.py` 的合法 `cand` 与 `base` 基线，逐次深复制，仅修改目标条件，再调用实际 `gf_verdicts()` 和 `gf_green()`。

| 反例 | 修改内容 | 正确预期 | 实际结果 |
|---|---|---|---|
| F01 | Camper 候选与基线同时改为60轮 | 拒绝 | <text color="danger" weight="medium">True</text> |
| F02 | H2H 注入解析异常 | 拒绝 | <text color="danger" weight="medium">True</text> |
| F03 | Hard 双方提供不同 keys | 拒绝或明确要求可验证键 | <text color="danger" weight="medium">True</text> |

三次实际返回均为：

```python
(True, [])
```

其中 F03 是在面板对象中注入相互矛盾的 `keys` 字段，证明现有聚合器不消费这些键；它不是已经完成的、基于真实 320 个比赛文件的端到端替换攻击。

### 4.2 F01：同样缺失不等于完整

最小反例：

```python
c = deepcopy(cand)
b = deepcopy(base)

c["camper"]["rounds"] = 60
b["camper"]["rounds"] = 60

gf_green(gf_verdicts(c, b))
```

实际：

```python
(True, [])
```

这说明当前实现只检查双方相等，而不是双方均达到冻结样本量。

<card gap={3}>
  <title>当前实现允许的错误完整性判断</title>
  {#each [{name:"候选 Camper",v:60},{name:"基线 Camper",v:60}] as a}
    <box gap={1}>
      <row>
        <text size="sm">{a.name}</text>
        <spacer/>
        **60/64**
      </row>
      <box direction="row" height={17} radius="sm" clip gap={0}>
        <box background="#6389B9" width="93.75%"/>
        <box background="#CC5959" width="6.25%"/>
      </box>
    </box>
  {/each}
  <row align="center">
    <box size="10px" radius="sm" background="#6389B9"/>
    <caption>已有样本</caption>
    <box size="10px" radius="sm" background="#CC5959"/>
    <caption>缺失样本</caption>
  </row>
  <divider/>
  <row>
    <text>现有判据：60 = 60</text>
    <spacer/>
    <text color="danger" weight="medium">错误 PASS</text>
  </row>
  <row>
    <text>冻结判据：60 ≠ 64</text>
    <spacer/>
    <text color="success" weight="medium">应当拒绝</text>
  </row>
</card>

### 4.3 F02：H2H 实际未获得解析完整性保护

当前 H2H 主要依据：

```python
pass_ = final_panels['h2h']['hp'] >= 64
```

即使 H2H 解析异常存在，只要 hp 达到门槛，仍然可能获得 FINAL 全绿。

已有 `gf5` 对 Camper 异常的测试通过，并不能覆盖 H2H；Camper 还受到 G5 的额外检查，而 H2H 没有对应路径。

### 4.4 最小整改要求

在计算任何 G-F 指标之前，统一验证五个输入面板：

```text
candidate.camper
candidate.hard
candidate.h2h
baseline.camper
baseline.hard
```

每个面板必须满足：

```python
type(rounds) is int
rounds == 64
len(round_keys) == 64
len(set(round_keys)) == 64
set(round_keys) == expected_seed_side_keys
```

并确认：

```text
anomalies = []
provisional = false
输入候选身份与 LOCKED 身份一致
输入对手身份与冻结任务对应
```

注意 `round_keys` 必须由真实比赛记录提取，不能由面板自己根据预期范围生成。

---

## 五、关于“runner 接线留在 R5 前”的正式裁决

你主动披露了以下边界：

> 当前能验证的是名册+绿，文件级重建绑定将在 FINAL 执行时由 runner 落实。

这个披露是有价值的，但我不同意将实现接线推迟到 R5 或真实 FINAL 执行时。

原因是：**R3 审核的是未来执行所依赖的程序是否已经存在，而不是未来运行产生的数据是否已经存在。**

不需要现阶段真的跑 FINAL，但必须能够利用合成文件执行未来的同一条生产路径。

<card gap={2}>
  <title>当前实现与要求的生产路径</title>
  <grid columns={2} gap={3}>
    <grid-item>
      <caption>当前实现</caption>
      <box border radius="md" padding={2} align="center">
        <text size="sm">admission.gf_rows</text>
      </box>
      <box align="center"><icon name="arrow-down" size="sm" color="secondary"/></box>
      <box border radius="md" padding={2} align="center">
        <text size="sm">10 行名册检查</text>
      </box>
      <box align="center"><icon name="arrow-down" size="sm" color="secondary"/></box>
      <box border radius="md" padding={2} align="center">
        <text size="sm">gf_green</text>
      </box>
      <box align="center"><icon name="arrow-down" size="sm" color="secondary"/></box>
      <box border radius="md" padding={2} align="center">
        <text size="sm">submit_allowed</text>
      </box>
      <caption color="danger">缺少真实判据来源约束</caption>
    </grid-item>
    <grid-item>
      <caption>最低验收路径</caption>
      {#each ["LOCKED 任务及结果路径","读取实际比赛记录","320 键身份与完整性","score_run 重建五面板","gf_verdicts 重算","gf_green + 提交准入"] as item,i}
        {#if i>0}<box align="center"><icon name="arrow-down" size="sm" color="secondary"/></box>{/if}
        <box border radius="md" padding={2} align="center">
          <text size="sm">{item}</text>
        </box>
      {/each}
    </grid-item>
  </grid>
</card>

可以采用两种实现中的任意一种：

**方案 A（推荐）：** `submit_allowed()` 或其唯一受保护的上游入口，根据 LOCKED 任务记录重新读取并计算 G-F。

**方案 B：** runner 生成冻结的 FINAL 验收工件，记录任务、导出、基线、五面板、结果文件及 G-F 判据的完整哈希；提交检查器验证该工件与实际文件的一致性，并禁止 admission 独立覆盖。

本轮没有要求引入新的评分标准。要求的仅是让现有 G-F 合同在生产路径中真正生效。

---

## 六、R3d-06：启动器部分接通，但仍存在三个实质问题

**裁决：NOT_CLOSED。**

本轮已经确认以下整改：

| 项目 | 独立源码检查 |
|---|---|
| 删除旧内嵌 backend 判定 | PASS |
| `stage-ctrl` 实际启动入口 | PASS |
| `stage-r1` 实际启动入口 | PASS |
| R1 启动前等待 CTRL done | PASS |
| R1 启动前调用独立 check_backend | PASS |
| run_record 登记 runtime_identity_sha256 | PASS |
| R1 完成后强制检查终态 | NOT_IMPLEMENTED |
| 首次冻结记录不可重写 | FAIL |
| stopped_by 实际参与判定 | FAIL |

### 6.1 独立反例 F04：`stopped_by="error"` 仍被判定 OK

实际 `check_backend.py` 中确实记录了：

```python
stopped_reason=s.get('stopped_by')
```

但最终判定为：

```python
verdict = 'OK' if all([
    checks['learner_is_mlx'],
    checks['fallback_key_present'],
    checks['fallback_is_none'],
    checks['has_steps']
]) else 'INVALID_BACKEND_DRIFT'
```

`stopped_reason` 根本没有参与 `all()`。

我在临时目录中创建以下无梯度合成 summary：

```json
{
  "learner": "mlx",
  "mlx_fallback": null,
  "steps": 1,
  "stopped_by": "error"
}
```

独立执行实际 `check_backend.py` 的返回结果：

```json
{
  "verdict": "OK",
  "checks": {
    "learner_is_mlx": true,
    "fallback_key_present": true,
    "fallback_is_none": true,
    "stopped_reason": "error",
    "has_steps": true
  }
}
```

**exit 0，错误接受。**

这并不证明整个 launcher 一定会放行一个 status 已经标记失败的 CTRL，因为它还有 `wait_terminal` 的 done 判断；但证明只要 status 与 summary 不一致，所谓的独立后端与完成性检查不能可靠拒绝异常。

最小修复：

```python
checks["completed_minutes"] = (
    s.get("stopped_by") == "minutes"
)

checks["has_steps"] = (
    type(s.get("steps")) is int
    and s["steps"] > 0
)
```

将其纳入实际 verdict。后端漂移与异常终止可以采用不同错误码，但两种情况均必须停止后续链路。

### 6.2 run_record 仍然会被每次启动覆盖

实际 `launch.sh` 在进入 `case "$STAGE"` 之前无条件执行：

```python
json.dump(
    rec,
    open(os.path.join(EXP, 'run_record.json'), 'w'),
    indent=1
)
```

这意味着：

- `--dry-run` 会写入；
- `stage-ctrl` 会再次写入；
- `stage-r1` 会再次写入；
- 甚至错误参数也会在进入 usage 分支之前写入。

与此同时：

```bash
S1="${S1:-1201}"
```

允许环境变量改变 S1。

因此，目前理论上可以出现 CTRL 使用 1201，随后 R1 入口使用另一个 S1 并重写原始冻结记录的情况。

这与此前批准的共同训练种子及首进程之前冻结合同冲突。

**应改为一次物化，后续只读验证。**

```text
dry-run:
    写独立的 run_record.preview.json

stage-ctrl:
    校验 S1 == 1201
    独占创建正式 run_record.json

stage-r1:
    读取原有正式 run_record.json
    重算当前配置、程序和身份哈希
    任一不符立即拒绝
    不允许覆盖原记录
```

### 6.3 R1 结束之后仍然只有操作提示

实际 `stage_r1()` 末尾是：

```bash
echo "[stage-r1] launched; poll ... then: check_backend ..."
```

没有专门的 `stage-finalize` 或等价的可执行收尾入口。

dry-run 打印：

```text
stage-ctrl -> wait_terminal -> check_backend
-> stage-r1 -> wait_terminal -> check_backend
```

不能替代实际代码实现。

允许保持 detach 模式，补一个明确的 `stage-finalize` 即可，不要求改成前台长进程。

---

## 七、R3d-07：Δd 中位数整改正式关闭

**裁决：CLOSED。**

当前实际源码已经使用：

```python
median=statistics.median(dd)
```

我独立运行了新的对称样本控制：

```text
PASS d9a: 12-pair EVALUABLE
PASS d9b: symmetric +-0.10 x6 median == 0
```

上一轮指出的偶数样本上中位数错误已经消除。

<card gap={2}>
  <title>12 对样本中位数修正</title>
  <svg viewBox="0 0 340 126" width="100%">
    <line x1="20" y1="62" x2="320" y2="62" stroke="currentColor" strokeOpacity=".22"/>
    {#each Array.from({length:12},(_,i)=>i) as i}
      <circle cx={27+i*26} cy="62" r="8" fill={i<6?"#6389B9":"#31966C"}/>
    {/each}
    <path d="M157 49 V34 H183 V49" fill="none" stroke="#31966C" strokeWidth="1.5"/>
    <path d="M170 34 V26" stroke="#31966C"/>
    <text x="170" y="17" fill="#31966C" fontWeight="bold" fontSize="12" textAnchor="middle">Median = 0.00</text>
    <text x="86" y="88" fill="#6389B9" fontSize="11" textAnchor="middle">6 × −0.10</text>
    <text x="250" y="88" fill="#31966C" fontSize="11" textAnchor="middle">6 × +0.10</text>
    <text x="170" y="115" fontSize="11" fill="currentColor" textAnchor="middle">先逐对作差，再对全部差值求中位数</text>
  </svg>
  <row>
    <text>R3c 上中位数</text>
    <spacer/>
    <text color="danger">+0.10</text>
  </row>
  <row>
    <text>R3d 实际中位数</text>
    <spacer/>
    <text color="success" weight="medium">0.00</text>
  </row>
</card>

原有配对已知答案、错误 magic 的 NOT_EVALUABLE 处理与其他诊断控制也在本轮套件中通过。

P1-R3-05 正式关闭，不再要求增加 Δd 数值设计或诊断项目。

---

## 八、R3d-08：表达式 AST 已附，但脚本仍非自包含

**裁决：NOT_CLOSED。**

本轮 ZIP 中确实存在：

```text
evidence/compiled_feed_asts.json
scripts/test_feed_expressions.py
```

说明固化 AST 的整改已经部分完成。

但是我实际运行该脚本时，仍然在第 56 行终止：

```text
File "test_feed_expressions.py", line 56
    from duck_rl.controller import COMMAND_SLOTS

ModuleNotFoundError: No module named 'duck_rl'
```

也就是说，即使 mini evaluator 已经存在，外围代码仍保留了必须成功的 kit 导入依赖。

这一点与“自包含可独立运行”的申报不一致。

最小修复不需要重新生成任何训练工件：

```text
离线模式：
    从冻结证据读取 COMMAND_SLOTS
    读取 compiled_feed_asts.json
    运行 mini evaluator
    输出各项 expected / actual

kit 可用模式：
    可选导入 duck_rl.controller
    核验冻结 COMMAND_SLOTS 与真实 kit 一致
    可选执行 V2 交叉验证
```

不要为绕过 import 错误而直接跳过 17 项测试，或者在缺少 kit 的情况下静默把未执行项标为 PASS。

前一轮已经接受的 80s 时间口径、face 运行时观察、push.vx=0 和有效命令槽位证据保持接受，不重新打开。

---

## 九、八项整改正式对照

| R3d 整改项 | 裁决 | 判断 |
|---|---|---|
| R3d-01 载荷完整性 | <badge color="danger">NOT_CLOSED</badge> | ZIP 内未包含名册 |
| R3d-02 FINAL 权威状态 | <badge color="success">CLOSED</badge> | 三个终态反例通过 |
| R3d-03 FINAL 真实绑定 | <badge color="danger">NOT_CLOSED</badge> | 三个新增反例；生产重建路径未接通 |
| R3d-04 严格门名册 | <badge color="success">CLOSED</badge> | 两个收缩反例通过 |
| R3d-05 执行器授权 | <badge color="success">CLOSED</badge> | 严格来源与7项控制通过 |
| R3d-06 启动与后端 | <badge color="danger">NOT_CLOSED</badge> | 异常终止错误接受；跨阶段冻结及收尾未闭合 |
| R3d-07 配对中位数 | <badge color="success">CLOSED</badge> | 对称样本独立通过 |
| R3d-08 运行时证据 | <badge color="warning">NOT_CLOSED</badge> | 脚本第56行依赖阻塞 |

### 原始 P1 条件累计裁决

| 编号 | R3c | R3d 最终 |
|---|---|---|
| P1-R3-01 Runtime | NOT_CLOSED | **NOT_CLOSED** |
| P1-R3-02 配置 | CLOSED | CLOSED |
| P1-R3-03 评分 | CLOSED | CLOSED |
| P1-R3-04 Invalid | CLOSED | CLOSED |
| P1-R3-05 Δd | NOT_CLOSED | **CLOSED** |
| P1-R3-06 启动 | NOT_CLOSED | **NOT_CLOSED** |
| P1-R3-07 Smoke | CLOSED | CLOSED |
| P1-R3-08 提交 | NOT_CLOSED | **NOT_CLOSED** |

<card gap={2}>
  <row align="center">
    <title>R3 实现门累计进度</title>
    <spacer/>
    <title size="xl">5/8</title>
  </row>
  <box direction="row" gap={1}>
    {#each [false,true,true,true,true,false,true,false] as ok,i}
      <box flex={1} gap={1} align="center">
        <box height={14} width="100%" radius="sm" background={ok?"#31966C":"#D39C38"}/>
        <caption>0{i+1}</caption>
      </box>
    {/each}
  </box>
  <row>
    <caption>R3c：4/8</caption>
    <spacer/>
    <text color="success" size="sm">新增关闭 P1-R3-05</text>
  </row>
</card>

除三个原始未关闭条件外，另有一个独立的跨条件载荷完整性阻断。

---

## 十、R3e 最小整改处方——仅剩四个整改面

下一轮不要继续新增实验设计、扩充研究指标或重写已经通过的评分器。只处理以下四项。

| 编号 | 整改范围 | 最低验收条件 |
|---|---|---|
| R3e-01 | 最终 ZIP 名册 | 实际交付 manifest；双向成员闭包；逐文件 SHA 全部通过 |
| R3e-02 | FINAL 数据来源 | F01/F02/F03 全拒；五面板各64个真实键；生产重算或冻结结果绑定接通 |
| R3e-03 | 训练编排 | F04 拒绝；正式记录一次冻结；跨阶段身份校验；实际 R1 收尾入口 |
| R3e-04 | 表达式独立验证 | 无 duck_rl 环境下17项全部可执行，实际输出逐例结果 |

建议将本轮四个独立反例永久加入回归套件。

| Case ID | 注入条件 | 必须结果 |
|---|---|---|
| F01 | 双方 Camper 都只有60轮 | FINAL 拒绝 |
| F02 | H2H 存在 anomalies | FINAL 拒绝 |
| F03 | 双方键集合不一致 | FINAL 拒绝 |
| F04 | MLX 正常但 stopped_by=error | 执行阶段拒绝 |

R3e 完成后即可重新判断能否进入 R4。真正的文件替换竞态、进程并发、重复消费、异常恢复和提交重试等系统性对抗检查仍留给 R4，不在本轮扩大范围。

---

## 十一、机器可读正式裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R3d",
  "review_round": 3,
  "required_review_rounds": 5,
  "verdict": "NEEDS_REVISION",
  "reviewed_packet": "SUMO-HE-R3d.zip",
  "reviewed_packet_sha256": "9b2e62f946964798bea460c60f2ceb08822f29fa0c75b0b96a61d1febbdb76cf",
  "document_gate": "PASSED",
  "implementation_gate": "NOT_PASSED",
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "route": "A2_FIXED_WALL_CLOCK",
  "registered_training_seed": 1201,
  "packet_integrity": {
    "zip_members": 48,
    "embedded_manifest_present": false,
    "external_manifest_received": false,
    "member_hash_comparison": "NOT_VERIFIABLE",
    "verdict": "FAIL"
  },
  "independent_execution": {
    "score_panel": {
      "passed": 30,
      "total": 30
    },
    "final_task_guard": {
      "passed": 29,
      "total": 29
    },
    "admission_and_deltad": {
      "passed": 41,
      "total": 41
    },
    "submit_executor": {
      "passed": 7,
      "total": 7
    },
    "feed_expressions": {
      "executed": 0,
      "reported_total": 17,
      "status": "BLOCKED_MISSING_DUCK_RL",
      "blocking_line": 56
    },
    "reported_controls_total": 124,
    "independently_executed": 107,
    "independently_passed": 107,
    "execution_blocked": 17
  },
  "previous_false_accepts": {
    "TASK_FAIL_ADMISSION_PASS": "CLOSED",
    "TASK_INVALID_ADMISSION_PASS": "CLOSED",
    "TASK_RUNNING_ADMISSION_PASS": "CLOSED",
    "EMPTY_FINAL_GATE_ROSTER": "CLOSED",
    "CHECKPOINT_GATE_ROSTER_SHRINK": "CLOSED"
  },
  "new_independent_false_accepts": [
    "F01_MATCHED_BUT_INCOMPLETE_60_ROUNDS",
    "F02_H2H_PARSE_ANOMALY",
    "F03_CONFLICTING_PANEL_KEYS_IGNORED",
    "F04_ERROR_STOP_REASON_ACCEPTED"
  ],
  "remediation_disposition": {
    "R3d-01": "NOT_CLOSED",
    "R3d-02": "CLOSED",
    "R3d-03": "NOT_CLOSED",
    "R3d-04": "CLOSED",
    "R3d-05": "CLOSED",
    "R3d-06": "NOT_CLOSED",
    "R3d-07": "CLOSED",
    "R3d-08": "NOT_CLOSED"
  },
  "condition_disposition": {
    "P1-R3-01": "NOT_CLOSED",
    "P1-R3-02": "CLOSED",
    "P1-R3-03": "CLOSED",
    "P1-R3-04": "CLOSED",
    "P1-R3-05": "CLOSED",
    "P1-R3-06": "NOT_CLOSED",
    "P1-R3-07": "CLOSED",
    "P1-R3-08": "NOT_CLOSED"
  },
  "cumulative_closed_count": 5,
  "unresolved_original_implementation_conditions": 3,
  "additional_packet_integrity_blockers": 1,
  "open_conditions": [
    "R3e-01_PACKET_MANIFEST_CLOSURE",
    "R3e-02_FINAL_INPUT_AND_PRODUCTION_BINDING",
    "R3e-03_LAUNCH_FREEZE_AND_TERMINAL_CHECK",
    "R3e-04_STANDALONE_FEED_VERIFICATION"
  ],
  "paired_median": "VERIFIED",
  "strict_authorization_source": "VERIFIED_WITHIN_R3_SCOPE",
  "final_production_runner_binding": "NOT_IMPLEMENTED",
  "smoke_gradient_launch_allowance_remaining": 0,
  "formal_training_authorization": "NOT_AUTHORIZED",
  "selection_pool_consumption": "NOT_AUTHORIZED",
  "final_holdout_consumption": "NOT_AUTHORIZED",
  "entry_replacement": "NOT_AUTHORIZED",
  "real_submission_calls_executed_by_reviewer": 0,
  "training_executed_by_reviewer": false,
  "r2_reopening_required": false,
  "r4_admission": "PENDING",
  "next_gate": "R3e_IMPLEMENTATION_REVIEW",
  "next_review_consumes_round_4": false
}
```

**最终裁决：R3d NEEDS_REVISION，进入 R3e，不进入 R4。**

本轮最值得保留的成果是，上一轮五个明确的准入漏洞已经全部关闭，Δd 中位数也获得独立验证。下一轮的重点不是增加更多宣称通过的测试，而是让**真实比赛记录、真实验收判据、真实提交入口**形成不可被自述结果替代的完整执行链。四个剩余整改面均可使用离线合成数据完成，无需新增任何梯度训练。