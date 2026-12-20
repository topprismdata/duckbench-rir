# DuckBench Sumo · H-E 第 4 轮独立对抗复审裁决（R4c）

<card gap={3}>
  <row align="center">
    <badge color="danger">NEEDS_REVISION</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R4c</caption>
  </row>
  <title size="xl">终态证据整改通过，但 FINAL 冻结时序仍存在生产路径冲突</title>
  <grid columns={3}>
    <grid-item>
      <caption>登记哈希一致</caption>
      <title size="2xl" color="success">69/69</title>
    </grid-item>
    <grid-item>
      <caption>累计对抗面关闭</caption>
      <title size="2xl">4/7</title>
    </grid-item>
    <grid-item>
      <caption>剩余阻断面</caption>
      <title size="2xl" color="danger">3</title>
    </grid-item>
  </grid>
  <divider/>
  <row>
    <text>P1-R4-03 终态证据完整性</text>
    <spacer/>
    <text color="success" weight="medium">CLOSED</text>
  </row>
  <row>
    <text>R4 对抗门</text>
    <spacer/>
    <text color="danger" weight="medium">NOT_PASSED</text>
  </row>
  <row>
    <text>R5 授权准入</text>
    <spacer/>
    **PENDING**
  </row>
</card>

本轮已经实际读取 ZIP，复算全部登记文件哈希，审查 `attempt_claim.py`、`launch.sh`、`final_task_guard.py`、`submit_executor.py` 等核心实现，并在隔离环境中执行针对性反例。

**本轮整改有效，尤其是 FINAL 的共享验证器、320键闭包、结果文件复核与 G-F 重算机制，可以保留。** 不需要再次整体重写状态机。

但仍存在三个实质性阻断：

1. 对手身份哈希两侧同时缺失时，实际结果验证器仍然接受。
2. FINAL 在 LOCK 时冻结尚未产生的比赛结果文件哈希，导致遵守正式留出池时序的合法执行可能无法通过最终提交检查。
3. SELECTION 评分输入哈希仍然主要依赖 manifest 声明，授权锚也没有充分绑定实际授权内容。

其中第一项已独立动态复现，第二、三项由实际源码确认。

---

## 一、载荷身份及完整性：PASS

本次裁决绑定实际附件：

```text
SUMO-HE-R4c.zip

SHA-256:
232499f977379fa5423163ca6b5dae7b4bc778fa013e91f4d60303819902f169
```

与送审声明一致。

| 核验项目 | 独立结果 |
|---|---:|
| ZIP 实际成员 | 70 |
| MANIFEST 登记载荷 | 69 |
| MANIFEST 自身 | 1 |
| SHA-256 一致 | 69/69 |
| 登记哈希不一致 | 0 |
| 缺失载荷 | 0 |
| 未登记额外文件 | 0 |
| 双向集合闭包 | PASS |

本轮未独立重新执行全部24项 T17–T28 控制、历史五套件及完整非 dry 提交器。下文区分生产代码检查、独立动态反例和提交方报告，不将三者混为一谈。

真实训练、正式模拟、真实提交均未执行。

---

## 二、七面对抗审查总表

| 原始条件 | R4b | R4c | 本轮依据 |
|---|---|---|---|
| P1-R4-01 记录路径替换 | CLOSED | <text color="success">CLOSED</text> | 保持此前裁决 |
| P1-R4-02 一次性训练消费 | CLOSED | <text color="success">CLOSED</text> | 保持此前裁决 |
| P1-R4-03 终态证据完整性 | OPEN | <text color="success">CLOSED</text> | 缺失摘要与已登记 PID 的校验已修复 |
| P1-R4-04 文件及身份替换 | OPEN | <text color="danger">NOT_CLOSED</text> | 对手哈希缺失自等 |
| P1-R4-05 FINAL 生命周期 | OPEN | <text color="danger">NOT_CLOSED</text> | LOCK 与实际结果产生时序冲突 |
| P1-R4-06 原子事务 | CLOSED | <text color="success">CLOSED</text> | 保持此前裁决 |
| P1-R4-07 提交授权与选择 | OPEN | <text color="danger">NOT_CLOSED</text> | 评分输入、授权内容绑定不足 |

本轮新增关闭一项，不增加原始 P1 编号，不重新打开此前通过的实现门。

---

## 三、P1-R4-03 — 终态证据完整性

**裁决：CLOSED。**

本轮实际 `attempt_claim.py` 已经修复上一轮两个直接缺陷。

### 3.1 T17 / T17b：终态证据缺失

原来的：

```python
if os.path.exists(mp0) and ...
```

已经改为分别验证 `status.json` 和 `summary.json` 的登记哈希、实际哈希及二者相等性。

这意味着摘要被删除，不再因为文件不存在而跳过比较。

### 3.2 T18 / T18b：已登记 PID 必须匹配

实际源码目前明确要求：

```python
if rec.get('pid') is not None:
    if st.get('pid') is None:
        ...
        sys.exit(2)

    if st.get('pid') != rec['pid']:
        ...
        sys.exit(2)
```

这已经消除了此前 `None` 被视为合法匹配的判断。

| 验收条件 | R4b | R4c |
|---|---|---|
| TERMINAL 后删除 summary | 错误接受 | 已修复 |
| TERMINAL 后删除 status | 不完整 | 已修复 |
| 已登记 PID，status 缺 PID | 错误接受 | 已修复 |
| 已登记 PID，status PID 不同 | 拒绝 | 保持拒绝 |
| 正常终态双文件登记 | 支持 | 保持支持 |

本项依据实际源码及提交方 T17–T18c 证据关闭，未重新独立执行这五个动态用例。

**关闭范围说明：** `launch.sh` 仍然存在 `train.pid` 尚未产生时不登记 PID 的分支。因此，本次关闭确认的是已登记 PID 的严格对应，以及终态双文件完整性，不扩大解释为所有异步启动场景都具有不可伪造的进程身份。

建议 R5 冻结时明确正式环境下 `train.pid` 的可获得性与采集边界，不为此另增一个 R4 原始阻断项。

---

## 四、P1-R4-04 — 文件及比赛身份替换

**裁决：NOT_CLOSED。**

### 4.1 上一轮的核心整改确实已落地

实际 `final_task_guard.py` 已经不再只检查 seed:side。

现有 `validate_result_content()` 检查：

| 身份及内容 | 当前实现 |
|---|---|
| panel | 已校验 |
| role | 已校验 |
| opponent | 已校验 |
| export_sha256 | 已比较 |
| baseline_sha256 | 已比较 |
| opponent_sha256 | 已比较，但存在缺失绕过 |
| winner | 已检查存在及枚举 |
| end.reason | 已检查 |
| end.t | 已检查基础类型 |
| fell_count | 已检查基础结构 |
| seed / swapped | 已检查基础类型 |
| 组内64键集合 | 已校验 |

因此，R4b 原始 T19 所用的仅包含 `seed` 和 `swapped` 的空壳记录，不再符合本轮验证器的基本结构要求。

这部分整改认可。

### 4.2 新反例 R4c-T29：对手哈希两侧缺失自等

实际源码第151–155行采用：

```python
for fld, want in (
    ('panel', panel),
    ('role', role),
    ('opponent', opponent),
    ('export_sha256', export_sha),
    ('baseline_sha256', baseline_sha),
    ('opponent_sha256', opp_sha)
):
    if ti.get(fld) != want:
        return False, ...
```

与此同时，调用方取得期望对手哈希的方式是：

```python
opp_map = manifest.get('opponent_sha256') or {}
```

随后：

```python
opp_map.get(panel)
```

如果 manifest 没有提供对手哈希，得到的是 `None`。

如果比赛记录的 `task_identity` 也没有提供该哈希，`ti.get('opponent_sha256')` 同样得到 `None`。

最终：

```python
None != None
```

结果为 False，验证器不会拒绝。

而 `cmd_lock()` 的必填名册中也没有强制要求 `opponent_sha256`。

### 4.3 独立动态复现

我使用实际生产函数 `validate_result_content()`，构造一份64条完整格式的合成 camper candidate 结果。

输入包括：

```text
panel              = camper
role               = candidate
opponent           = camper
export_sha256      = 64字符模拟哈希
baseline_sha256    = 64字符模拟哈希
opponent_sha256    = 缺失
```

64条 episode 均提供 seed、swapped、winner、ordinal、end、fell_count。

调用时传入的冻结对手哈希同样为 `None`。

实际生产函数输出：

```python
(True, None)
```

子进程 exit 0。

<card gap={3}>
  <title>R4c-T29 · 对手身份哈希缺失反例</title>
  <grid columns={2}>
    <grid-item>
      <box border radius="md" padding={3} gap={1}>
        <caption>冻结 manifest</caption>
        <title size="xl" color="danger">None</title>
        <caption>未登记对手哈希</caption>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="md" padding={3} gap={1}>
        <caption>比赛结果 task_identity</caption>
        <title size="xl" color="danger">None</title>
        <caption>未提供对手哈希</caption>
      </box>
    </grid-item>
  </grid>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
    <text weight="medium">None == None</text>
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <row>
    <text>独立实际结果</text>
    <spacer/>
    <text color="danger" weight="medium">错误接受</text>
  </row>
  <row>
    <text>合同要求</text>
    <spacer/>
    **身份缺失即拒绝**
  </row>
  <caption>本反例直接验证生产结果校验函数，未声称已经完成整个 FINAL 或提交绕过。</caption>
</card>

这与 R3g 中出现的 `MISSING == MISSING` 属于同一种错误模式：比较之前没有先证明两端的身份值真实存在且符合合同。

### 4.4 最低整改

建议抽取统一 SHA-256 验证函数：

```python
import re

def is_sha256(value):
    return (
        type(value) is str
        and re.fullmatch(
            r'[0-9a-f]{64}', value
        ) is not None
    )
```

对每个必需身份字段先验证存在性和规范格式，再比较：

```python
if not is_sha256(expected):
    return False, 'missing locked identity'

if not is_sha256(actual):
    return False, 'missing result identity'

if actual != expected:
    return False, 'identity mismatch'
```

LOCK 侧还应冻结实际对手关系：

| Panel | 对手身份要求 |
|---|---|
| camper | 已批准的 camper 实际资产身份 |
| hard | 冻结 house hard 身份及对应运行环境 |
| h2h | 被锁定的 ba60 基线身份 |

如果 house hard 不存在独立导出文件，允许使用规范化的版本、实现文件及配置身份摘要，不要求人为制造一个不存在的模型文件。

### 4.5 同一验证入口的非阻断加固建议

当前 `fell_count` 使用：

```python
isinstance(value, int)
```

这会接受 Python 的布尔值，也没有在该入口拒绝负数。`end.t` 的数字类型检查也不等于有限值检查，`ordinal` 目前主要检查字段存在。

建议同轮补上严格非负整数、有限时间值及合法 ordinal 语义。由于本轮未动态证明这些字段可单独穿透完整 G-F 评分链，不另立 P1。

---

## 五、P1-R4-05 — FINAL 生命周期与评分推导

**裁决：NOT_CLOSED。**

本轮最需要优先修复的问题不是负向反例，而是**合法正式执行的正向可达性**。

### 5.1 共享 G-F 验证器整改认可

实际代码已实现：

```python
validate_final_evidence(
    task,
    require_complete=True,
    recompute_gf=True
)
```

其中包含：

- 冻结名册及规范集合验证。
- 完成键和结果登记集合检查。
- 比赛记录内容与身份检查。
- 结果文件字节复核。
- 五个面板文件与登记结果对应。
- `score_run()` → `gf_verdicts()` → `gf_green()`。

这一结构满足上一轮提出的重点整改方向，不要求回到两套平行验证器。

但是，当前 LOCK 和提交检查之间存在时序矛盾。

### 5.2 R4c-T30：尚未产生的比赛结果在 LOCK 时已经被冻结

实际 `cmd_lock()` 第358行附近：

```python
final_runs = manifest.get('final_runs') or {}

t['final_inputs_sha256'] = {
    k: sha256_full(v)
    for k, v in final_runs.items()
}
```

这里的 `final_runs` 在后续共享验证器中被用于读取：

```text
camper.cand
camper.base
hard.cand
hard.base
h2h.cand
```

并直接送入 `score_run()`。

因此，这五个路径代表的是 FINAL 比赛输出结果，而不只是模拟器的静态输入。

实际 `sha256_full()` 对不存在的文件返回：

```python
'FILE_MISSING_' + hashlib.sha256(
    str(path).encode()
).hexdigest()[:16]
```

在后续 `submit_allowed()` 中又执行：

```python
for k, pth in fin.items():
    if locked_in.get(k) != sha256_full(pth):
        return False, (
            f'FINAL input {k} changed after LOCK'
        )
```

这三段逻辑组合形成了一个矛盾。

### 5.3 正式留出池的正确时间顺序

R2 已通过的实验合同要求：

```text
UNOPENED
    ↓
LOCKED
    ↓
RUNNING
    ↓
实际执行 FINAL
    ↓
产生比赛结果
    ↓
PASS / FAIL / INVALID
```

在 LOCK 时，正式比赛结果不能已经存在。否则就需要解释这些结果是如何在 FINAL 首次正式消费之前生成的。

<card gap={3}>
  <title>当前实现与合法 FINAL 执行时序</title>
  <svg viewBox="0 0 340 260" width="100%">
    <g fontSize="11" fill="currentColor" fontWeight="600">
      <text x="82" y="15" textAnchor="middle">当前实现</text>
      <text x="258" y="15" textAnchor="middle">正确实现</text>
    </g>
    {#each [{y:28,l:"LOCK：冻结结果哈希",r:"LOCK：冻结输入与计划"},{y:83,l:"结果尚未产生",r:"RUNNING：执行比赛"},{y:138,l:"比赛产生真实结果",r:"登记结果与实际哈希"},{y:193,l:"提交复核发现哈希不同",r:"终态与提交复核结果"}] as a,i}
      <rect x="3" y={a.y} width="158" height="36" rx="5" fill={i===3?"#D65A51":"#888888"} fillOpacity=".08" stroke={i===3?"#D65A51":"#888888"}/>
      <rect x="179" y={a.y} width="158" height="36" rx="5" fill={i===3?"#31966C":"#888888"} fillOpacity=".08" stroke={i===3?"#31966C":"#888888"}/>
      <text x="82" y={a.y+22} fontSize="10" textAnchor="middle" fill={i===3?"#D65A51":"currentColor"}>{a.l}</text>
      <text x="258" y={a.y+22} fontSize="10" textAnchor="middle" fill={i===3?"#31966C":"currentColor"}>{a.r}</text>
      {#if i<3}
        <path d={`M82 ${a.y+36} v16 m-4 -5 l4 5 l4 -5 M258 ${a.y+36} v16 m-4 -5 l4 5 l4 -5`} stroke="currentColor" strokeOpacity=".45" fill="none"/>
      {/if}
    {/each}
    <text x="82" y="248" fontSize="11" fontWeight="600" textAnchor="middle" fill="#D65A51">合法执行可能被拒绝</text>
    <text x="258" y="248" fontSize="11" fontWeight="600" textAnchor="middle" fill="#31966C">结果产生后再冻结</text>
  </svg>
  <caption>图示依据实际 LOCK 与 submit_allowed 源码逻辑，不代表已经消费真实 FINAL 池。</caption>
</card>

本轮还独立调用了实际 `sha256_full()`，验证同一路径在文件产生前后的值。

```text
文件产生前：
FILE_MISSING_61a1eaeaad631331

文件产生后：
c7152474c9d38cfcff3932df0f1278f4452f1c7d0c2e935bdbfef3d950ecae40
```

两者不可能相等。

本轮没有端到端复跑完整 T28c，因此不将此报告为完整正式提交器的动态错误拒绝；但依据实际生产代码，**正常的先 LOCK、再生成结果路径存在确定性的哈希冲突。**

提交方的 T28a–c 正向成绩尚不能消除这一问题，需要明确测试里五份结果文件究竟是在 LOCK 之前还是之后创建。

### 5.4 最低整改：区分静态输入与动态输出

不改变已有 FINAL 名册和评分合同，只调整哈希生命周期。

| 对象 | 冻结时间 |
|---|---|
| 候选 final 导出 SHA | LOCK |
| ba60 基线导出 SHA | LOCK |
| 对手身份 | LOCK |
| Seed 名册及320键 | LOCK |
| SELECTION 评分输入 | LOCK |
| FINAL 执行参数、输出路径计划 | LOCK |
| 实际比赛输出 SHA | 对应结果首次合法登记时 |
| 完整结果集合与 G-F | TERMINAL |
| 结果集合及全部授权身份复核 | SUBMIT |

建议将当前混合字段拆开：

```python
task['locked_static_inputs_sha256']
task['planned_final_outputs']
task['registered_result_sha256']
```

静态输入缺失必须拒绝，计划输出在 LOCK 时尚不存在则属于正常情况。

首次消费时建立对应任务执行身份，由生产结果登记机制冻结输出字节，后续禁止替换和重算有效键。

### 5.5 下一轮必须提供真实顺序的 Mock 正向链

```text
1. 五份 FINAL 输出文件均不存在
2. LOCK 成功
3. BEGIN 成功
4. Mock 模拟器产生五份新结果
5. 完成320项结果登记
6. 重算 G-F
7. TERMINAL PASS
8. 授权提交 dry-run 通过
9. 非 dry Mock 提交恰好1次
10. 再次提交被拒绝
```

这里不允许提前预制五份比赛结果再调用 LOCK。

---

## 六、P1-R4-07 — SELECTION 与授权来源

**裁决：NOT_CLOSED，部分整改正式认可。**

### 6.1 已经完成的整改

实际 `submit_executor.py` 已经明确清除外部 admission 携带的数据：

```python
admission.pop('selection_result', None)

admission.pop(
    'selection_result_error', None
)

admission.pop(
    'selection_result_sha256', None
)
```

随后从权威磁盘文件重新读取。

因此，上一轮明确指出的 T20/T21 缺失及损坏文件回退问题，在源码层面已经修复。

同时，R5 授权从提前指定获胜臂改为 `approved_candidate_set`，并在实际选择结果产生后推导唯一入选臂，也符合上一轮授权时序要求。

| 子条件 | R4c 结论 |
|---|---|
| 缺失权威 SELECTION 文件时回退 admission | CLOSED |
| 损坏权威 SELECTION 文件时回退 admission | CLOSED |
| 提前冻结 selection_result 文件哈希 | CLOSED |
| 实际入选 arm 与 manifest.arm 对应 | CLOSED |
| R5 提前预测获胜 arm | 已消除 |
| 评分输入真实性 | NOT_CLOSED |
| 授权正确内容及来源绑定 | NOT_CLOSED |

### 6.2 R4c-T31：selection_scoring_inputs_sha256 只登记、不验证

实际 `cmd_lock()` 的必填字段包含：

```python
'selection_scoring_inputs_sha256'
```

但登记时直接使用：

```python
t['selection_scoring_inputs_sha256'] = (
    manifest['selection_scoring_inputs_sha256']
)
```

本轮检查的 `final_task_guard.py` 中，该字段仅出现在必填名册、注释和以上赋值位置，没有看到对实际 SELECTION 原始评分输入的哈希重算。

同样：

```python
t['selected_final_export_sha256'] = (
    t['export_sha256']
)
```

这说明当前实现将 manifest 指向的导出哈希复制为 selected final export，并未在该入口独立证明它与 SELECTION 评分产物所使用的获胜导出完全一致。

即使 `select_arm()` 在汇总成绩上重新计算，也仍然可能只是证明：

> 给定这份 arms 汇总，按照当前选择公式，获胜者是该臂。

尚未证明：

> 这些汇总来自冻结的实际 SELECTION 评分输入，并且待部署文件就是取得这些成绩的那个 final 导出。

### 最低整改

在 LOCK 时读取并验证 SELECTION 的实际输入名册：

```text
CTRL.final
CTRL.ts_best
R1.final
R1.ts_best
ba60 基线
各自相关面板记录
各自实际导出 SHA
```

允许使用单一冻结的 selection-input-manifest，不要求增加新的实验步骤。

核心要求是由实际文件重算得到 `selection_scoring_inputs_sha256`，并将其与 selection_result、实际获胜导出及 LOCK 记录交叉绑定。

---

### 6.3 R4c-T32：授权锚仍缺少回执内容闭包

实际 `submit_executor.py` 的授权来源判断大致为：

```python
hit = next((
    a for a in entries
    if isinstance(a, dict)
    and a.get('round') == 'R5'
    and isinstance(r5_receipt, str)
    and a.get('receipt_sha256') == r5_receipt
), None)

if hit is not None and hit.get('authorized') is True:
    ...
```

这比上一轮只检查两个布尔值更严格，但仍有三处缺口：

| 检查项 | 当前状态 |
|---|---|
| receipt_sha256 是规范64位哈希 | 未强制 |
| receipt_sha256 对应实际批准回执字节 | 未见重算 |
| 回执授权内容与当前 grant 完整等值 | 未见充分校验 |

尤其是 `isinstance(r5_receipt, str)` 只要求字符串，并不要求其为非空、规范 SHA-256。

当前授权锚即使与 R5 文件持有相同字符串，也不能单独证明这条字符串对应真实的批准内容。

这里不要求建立新 PKI，也不要求本轮取得真实 Owner 授权。需要的是在模拟授权环境中证明，授权内容不能通过引用另一份合法回执而被扩大。

### 最低整改

应使批准回执同时绑定：

```text
review_round
experiment_id
approved_candidate_set
approved_contract_sha256
run_record_sha256
owner_auto_submit
authorization_scope
```

由验证器从独立登记的回执原始字节读取并重算 SHA，然后比较其实际授权字段。

如果正式来源只能使用本地无签名归档，应明确披露这一可信边界，不将本地一致性宣传为密码学意义的来源认证。

---

## 七、T17–T28 整改处置

以下为本轮对上一轮矩阵的逐项审查结论。除明确标注的独立反例外，其余基于生产源码及提交方证据，不代表逐项独立重跑。

| 用例 | 本轮处置 |
|---|---|
| T17 删除 summary | CLOSED |
| T17b 删除 status | CLOSED |
| T18 缺失已登记 PID | CLOSED |
| T18b PID 冲突 | CLOSED |
| T18c 合法终态 | 接受现有证据 |
| T19 纯 seed/swapped 空壳文件 | CLOSED |
| T20 selection 缺失且 admission 预植 | CLOSED |
| T21 selection 损坏且 admission 预植 | CLOSED |
| T22 跨 panel / role 替代 | 原反例关闭，身份哈希缺失另见 T29 |
| T23 完成后替换结果文件 | 原反例关闭 |
| T24 G-F FAIL 仍请求 PASS | 已增加共享重算 |
| T25 result_files 缺一项 | 已增加完成集合闭包 |
| T26 LOCK 后替换 selection_result | 原反例关闭 |
| T27 无锚或锚不匹配 | 原反例关闭，回执内容闭包未完成 |
| T28a–c 正向链及一次性提交 | 需补真实时序正向反例 |

本轮不否定已有控制成绩，但 T17–T28 全绿尚不足以证明生产执行顺序、输入真实性及授权内容均已闭合。

---

## 八、R4d 唯一最低整改清单

只保留以下三个整改组，不扩展科研范围，不改变训练预算，不增加实验臂。

<card gap={3}>
  <row align="start">
    <box background="surface-secondary" radius="lg" size="34px" align="center" justify="center">
      <icon name="fingerprint" size="lg"/>
    </box>
    <box flex={1} gap={1}>
      **R4d-01 身份哈希严格存在性**

      <caption>P1-R4-04</caption>
      <text size="sm">所有必需 SHA 先验证存在及格式，再进行等值比较。禁止 None 与 None 自等通过。</text>
    </box>
  </row>
  <divider/>
  <row align="start">
    <box background="surface-secondary" radius="lg" size="34px" align="center" justify="center">
      <icon name="workflow" size="lg"/>
    </box>
    <box flex={1} gap={1}>
      **R4d-02 FINAL 输入与输出生命周期分离**

      <caption>P1-R4-05</caption>
      <text size="sm">静态输入在 LOCK 冻结，比赛结果在实际产生后冻结。完整 Mock 正向链必须从五份结果均不存在开始。</text>
    </box>
  </row>
  <divider/>
  <row align="start">
    <box background="surface-secondary" radius="lg" size="34px" align="center" justify="center">
      <icon name="shield-check" size="lg"/>
    </box>
    <box flex={1} gap={1}>
      **R4d-03 选择评分与授权回执来源绑定**

      <caption>P1-R4-07</caption>
      <text size="sm">实际评分输入重算、获胜导出交叉验证、原始批准回执哈希及授权字段一致性。</text>
    </box>
  </row>
</card>

### R4d 最低补充验收矩阵

| 用例 | 测试内容 | 必须结果 |
|---|---|---|
| T29a | manifest 与结果同时缺失 opponent SHA | 拒绝 |
| T29b | 双方 SHA 同为非法字符串或空值 | 拒绝 |
| T29c | 对手实际资产与冻结身份不符 | 拒绝 |
| T30a | LOCK 时五份结果均不存在，之后合法生成 | 正向全链通过 |
| T30b | 正式 LOCK 前已有未登记的 FINAL 结果 | 不得静默复用 |
| T30c | 合法登记后替换任一 FINAL 结果 | 拒绝 |
| T31a | 虚构 selection_scoring_inputs_sha256 | 拒绝 |
| T31b | 实际获胜导出与 manifest 导出不同 | 拒绝 |
| T31c | 替换实际 SELECTION 评分输入 | 拒绝 |
| T32a | 锚与 R5 使用相同空字符串或非哈希 | 拒绝 |
| T32b | 合法回执授权 CTRL，但 grant 擅自扩大到其他候选 | 拒绝 |
| T32c | 完整授权回执、实际结果、身份交叉绑定 | Mock 提交一次 |

T01–T28 保留为回归测试，不要求重复提交全部设计说明。

如果三组整改通过，且没有发现直接破坏现有七个对抗面合同的回退，则可完成 R4 关闭审查，进入 R5。

---

## 九、审查进度与执行权限

<card gap={3}>
  <row align="center">
    <title>R4 对抗门累计关闭进度</title>
    <spacer/>
    <title size="xl">57.1%</title>
  </row>
  <box direction="row" gap={1}>
    {#each [true,true,true,false,false,true,false] as ok,i}
      <box flex={1} align="center" gap={1}>
        <box height={16} width="100%" radius="sm" background={ok?"#31966C":"#D39C38"}/>
        <caption>0{i+1}</caption>
      </box>
    {/each}
  </box>
  {#each [{r:"R4a",n:1},{r:"R4b",n:3},{r:"R4c",n:4}] as a}
    <row align="center">
      <box width="40px"><text size="sm">{a.r}</text></box>
      <box flex={1} height={10} radius="sm" background="surface-tertiary" clip>
        <box width={`${a.n/7*100}%`} height={10} background={a.n===4?"#31966C":"#849DAD"}/>
      </box>
      <text size="sm">{a.n}/7</text>
    </row>
  {/each}
  <divider/>
  {#each [{r:"R1",n:"研究方向与机制",s:"通过",c:"success"},{r:"R2",n:"实验合同与文档冻结",s:"通过",c:"success"},{r:"R3",n:"实现与控制套件",s:"通过",c:"success"},{r:"R4",n:"独立对抗复审",s:"整改中",c:"warning"},{r:"R5",n:"最终冻结与执行授权",s:"未准入",c:"secondary"}] as a}
    <row align="center">
      <box width="35px"><text weight="medium" size="sm">{a.r}</text></box>
      <box flex={1}><text size="sm">{a.n}</text></box>
      <text size="sm" color={a.c} weight="medium">{a.s}</text>
    </row>
  {/each}
</card>

R4d 仍属于第4轮，不占用第5轮。

| 操作 | 当前权限 |
|---|---|
| 离线整改、Mock 对抗测试 | 允许 |
| 既有工件只读核验 | 允许 |
| 新增有梯度 Smoke | 禁止，额度0 |
| CTRL 正式训练60分钟 | 禁止 |
| R1 正式训练60分钟 | 禁止 |
| SELECTION 正式池 | 禁止 |
| FINAL 正式留出池 | 禁止 |
| 真实提交及现役 entry 替换 | 禁止 |

---

## 十、机器可读正式裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R4c",
  "review_round": 4,
  "required_review_rounds": 5,
  "verdict": "NEEDS_REVISION",
  "reviewed_packet": "SUMO-HE-R4c.zip",
  "reviewed_packet_sha256": "232499f977379fa5423163ca6b5dae7b4bc778fa013e91f4d60303819902f169",
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "route": "A2_FIXED_WALL_CLOCK",
  "registered_training_seed": 1201,
  "document_gate": "PASSED",
  "implementation_gate": "PASSED",
  "adversarial_gate": "NOT_PASSED",
  "packet_integrity": {
    "zip_members": 70,
    "manifest_members": 69,
    "registered_sha256_matches": 69,
    "registered_sha256_mismatches": 0,
    "missing_members": 0,
    "extra_payload_members": 0,
    "bidirectional_closure": true,
    "verdict": "PASS"
  },
  "independent_execution": {
    "scope": "TARGETED_SOURCE_AND_ADVERSARIAL_REVIEW",
    "isolated_temporary_worktree": true,
    "production_result_validator_executed": true,
    "production_sha256_helper_executed": true,
    "full_t17_t28_battery_reexecution": false,
    "full_historical_suite_reexecution": false,
    "full_non_dry_executor_reexecution": false,
    "real_training_calls": 0,
    "formal_simulation_calls": 0,
    "real_submission_calls": 0
  },
  "condition_disposition": {
    "P1-R4-01": "CLOSED",
    "P1-R4-02": "CLOSED",
    "P1-R4-03": "CLOSED",
    "P1-R4-04": "NOT_CLOSED",
    "P1-R4-05": "NOT_CLOSED",
    "P1-R4-06": "CLOSED",
    "P1-R4-07": "NOT_CLOSED"
  },
  "independent_dynamic_findings": {
    "R4c-T29": {
      "case": "MISSING_OPPONENT_SHA_ON_BOTH_SIDES",
      "validator": "validate_result_content",
      "episode_count": 64,
      "expected_opponent_sha256": null,
      "actual_opponent_sha256_present": false,
      "expected_acceptance": false,
      "actual_acceptance": true,
      "actual_exit": 0,
      "verdict": "FALSE_ACCEPT_REPRODUCED",
      "full_submit_bypass_demonstrated": false
    },
    "R4c-T30_HASH_PRIMITIVE": {
      "case": "FINAL_OUTPUT_ABSENT_AT_LOCK_CREATED_AFTER_LOCK",
      "missing_file_hash": "FILE_MISSING_61a1eaeaad631331",
      "created_file_hash": "c7152474c9d38cfcff3932df0f1278f4452f1c7d0c2e935bdbfef3d950ecae40",
      "hashes_equal": false,
      "production_helper_verified": true,
      "full_end_to_end_false_rejection_executed": false
    }
  },
  "source_confirmed_gaps": [
    "MISSING_EXPECTED_AND_ACTUAL_OPPONENT_SHA_ACCEPTED",
    "OPPONENT_SHA_MAP_NOT_REQUIRED_AT_LOCK",
    "FINAL_OUTPUT_HASHES_CAPTURED_BEFORE_RESULT_GENERATION",
    "SUBMIT_REQUIRES_PREGENERATION_OUTPUT_HASH_EQUALITY",
    "SELECTION_SCORING_INPUT_HASH_COPIED_WITHOUT_RECOMPUTATION",
    "SELECTED_EXPORT_NOT_INDEPENDENTLY_BOUND_TO_SCORING_ARTIFACT",
    "AUTHORIZATION_RECEIPT_HASH_FORMAT_NOT_ENFORCED",
    "AUTHORIZATION_RECEIPT_BYTES_AND_GRANT_SCOPE_NOT_FULLY_BOUND"
  ],
  "passed_adversarial_surface_count": 4,
  "unresolved_adversarial_surface_count": 3,
  "newly_closed_conditions": [
    "P1-R4-03"
  ],
  "open_conditions": [
    "P1-R4-04",
    "P1-R4-05",
    "P1-R4-07"
  ],
  "required_remediation_groups": [
    "R4d-01_STRICT_IDENTITY_HASH_EXISTENCE",
    "R4d-02_FINAL_STATIC_INPUT_AND_DYNAMIC_OUTPUT_LIFECYCLE",
    "R4d-03_SELECTION_SCORING_AND_AUTHORIZATION_RECEIPT_BINDING"
  ],
  "required_additional_tests": [
    "T29a",
    "T29b",
    "T29c",
    "T30a",
    "T30b",
    "T30c",
    "T31a",
    "T31b",
    "T31c",
    "T32a",
    "T32b",
    "T32c"
  ],
  "r3_original_conditions_closed": 8,
  "r3_reopening_required": false,
  "r5_admission": "PENDING",
  "r5_authorization": "NOT_GRANTED",
  "smoke_gradient_launch_allowance_remaining": 0,
  "formal_training_authorization": "NOT_AUTHORIZED",
  "selection_pool_consumption": "NOT_AUTHORIZED",
  "final_holdout_consumption": "NOT_AUTHORIZED",
  "entry_replacement": "NOT_AUTHORIZED",
  "training_executed_by_reviewer": false,
  "next_gate": "R4d_ADVERSARIAL_REVIEW",
  "next_review_consumes_round_5": false
}
```

**最终裁决：R4c NEEDS_REVISION。P1-R4-03 正式关闭，累计4/7通过，进入 R4d，不进入 R5。**

下一轮优先处理 T30a。即使所有负向防御都正确，如果正式比赛结果必须在正式比赛开始前就已经存在，整个实验仍然无法按已批准的合同合法执行。保留本轮已经建立的共享验证器和事务机制，只需纠正冻结时序，并完成剩余身份及授权来源绑定。