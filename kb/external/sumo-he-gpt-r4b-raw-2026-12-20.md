# DuckBench Sumo · H-E 第 4 轮独立对抗复审裁决（R4b）

<card gap={3}>
  <row align="center">
    <badge color="danger">NEEDS_REVISION</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R4b</caption>
  </row>
  <title size="xl">一次性发射与 FINAL 原子事务通过，但仍可用一份空壳比赛记录取得 FINAL PASS</title>
  <grid columns={3}>
    <grid-item>
      <caption>登记哈希一致</caption>
      <title size="2xl" color="success">65/65</title>
    </grid-item>
    <grid-item>
      <caption>累计对抗面通过</caption>
      <title size="2xl">3/7</title>
    </grid-item>
    <grid-item>
      <caption>剩余阻断面</caption>
      <title size="2xl" color="danger">4</title>
    </grid-item>
  </grid>
  <divider/>
  <row>
    <text>R3 实现门</text>
    <spacer/>
    <text color="success" weight="medium">PASSED</text>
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

本轮已实际读取 ZIP、独立复算全部登记文件哈希、审查核心生产代码，并在隔离临时工作树中执行针对性反例。

**R4a 的两个原始动态反例已经得到针对性修复：重复 claim 被拒绝，零任务直接 PASS 的路径已增加完成集合检查。** 新引入的持久化 attempt 和 FINAL 事务机制可以保留，不需要再整体重写。

但是，本轮进一步独立复现了两个关键问题：

- 一份仅包含 `seed` 和 `swapped`、没有任何实际比赛结果的 JSON，可以被重复登记为全部320项 FINAL 任务，并成功取得 `terminal PASS`。
- 已登记为 TERMINAL 的训练摘要被删除后，实际 `verify-terminal` 仍返回 `reverified=true`。

此外，SELECTION 证据载入仍存在 admission 自述回退路径。

以上均在无真实训练、无正式比赛、无真实提交的环境中审查。

---

## 一、载荷身份与完整性：PASS

本次裁决绑定实际收到的原始文件：

```text
SUMO-HE-R4b.zip

SHA-256:
6dd27e576f24a197df08f2eba5904a43954ccc66a0045b9e1a7becb21bec1907
```

与送审声明完全一致。

| 核验项目 | 独立结果 |
|---|---:|
| ZIP 实际成员 | 66 |
| ZIP 唯一成员 | 66 |
| MANIFEST 登记载荷 | 65 |
| MANIFEST 自身 | 1 |
| SHA-256 一致 | 65/65 |
| 哈希不一致 | 0 |
| 缺失文件 | 0 |
| 额外文件 | 0 |
| 双向集合闭包 | PASS |

本轮审查重点是可能穿透既有 T01–T16 的反例，而不是重新执行全部历史控制套件。提交方报告的22例全绿及 T16、T11b 专项实测，不作为我本轮独立全量复跑的成绩。

---

## 二、七面对抗审查总裁决

| 对抗面 | R4a | R4b | 本轮依据 |
|---|---|---|---|
| P1-R4-01 记录路径替换 | CLOSED | <text color="success">CLOSED</text> | 保持此前结论 |
| P1-R4-02 重复及并发启动 | OPEN | <text color="success">CLOSED</text> | 发射前持久化排他 claim |
| P1-R4-03 终态与失败重试 | OPEN | <text color="danger">NOT_CLOSED</text> | 删除摘要后重验证通过 |
| P1-R4-04 文件及身份替换 | OPEN | <text color="danger">NOT_CLOSED</text> | seed:side 不能证明完整比赛身份 |
| P1-R4-05 FINAL 任务重放 | OPEN | <text color="danger">NOT_CLOSED</text> | 空壳记录完成320项并取得 PASS |
| P1-R4-06 半写入与原子性 | OPEN | <text color="success">CLOSED</text> | FINAL 统一排他事务及原子替换 |
| P1-R4-07 提交授权绕过 | OPEN | <text color="danger">NOT_CLOSED</text> | SELECTION 来源回退及授权真实性缺口 |

本轮新增关闭两项原始条件，不重新打开 P1-R4-01，不增加新的原始 P1 编号。

---

## 三、P1-R4-02 — 一次性训练预算消费

**裁决：CLOSED。**

本轮新增的 `scripts/attempt_claim.py` 解决了上一轮最关键的消费窗口问题。

实际源码：

```python
fd = os.open(
    p,
    os.O_CREAT | os.O_EXCL | os.O_WRONLY,
    0o644
)
```

创建成功后执行：

```python
json.dump(rec, f, indent=1)
f.flush()
os.fsync(f.fileno())
```

实际 `launch.sh` 的 CTRL 和 R1 两个分支也都在调用 `launch_arm` 之前执行对应的 `claim_arm`。

这意味着即使 `uv --detach` 返回后还没有生成 `status.json`，下一次正式调用仍然会被已有的 attempt 记录拒绝。

### 独立复测：同一臂重复 claim

使用实际包内 `attempt_claim.py`，将记录路径重定向至隔离临时目录，第一次创建合法 CTRL claim，不提供任何 status，立即再次尝试创建同一臂记录。

| 项目 | 实际结果 |
|---|---|
| 第一次 claim | 成功 |
| 当前状态 | CLAIMED |
| status.json | 不存在 |
| 第二次 claim | 拒绝 |
| 第二次退出码 | 2 |
| 自动回退 UNUSED | 未发生 |

<card gap={2}>
  <title>一次性消费机制整改前后</title>
  <row align="center">
    <box width="72px"><text size="sm">R4a</text></box>
    <box flex={1} direction="row" gap={0} height={15} radius="sm" clip>
      <box background="#31966C" width="50%"/>
      <box background="#D65A51" width="50%"/>
    </box>
    <text weight="medium">2 次</text>
  </row>
  <row align="center">
    <box width="72px"><text size="sm">R4b</text></box>
    <box flex={1} background="surface-tertiary" height={15} radius="sm" clip>
      <box background="#31966C" width="50%" height={15}/>
    </box>
    <text weight="medium">1 次</text>
  </row>
  <caption>R4a 为重复 Mock 发射实测；R4b 为同一臂排他 claim 独立复测。R4b 完整并发 launcher 场景沿用提交方证据及源码核验。</caption>
</card>

本轮允许关闭该项的范围是：在正常受控工作树、持久化消费记录未被人为删除或整体回滚的前提下，防止并发和异常重入导致二次消费。不将本地文件系统视为不可篡改的外部账本。

---

## 四、P1-R4-03 — 终态与失败重试

**裁决：NOT_CLOSED。**

本轮引入 attempt_id、claimed_at、PID 和终态哈希登记，方向正确。但存在两项具体的身份验证缺陷。

### R4b-T17：TERMINAL 摘要删除后仍然验证通过

实际 `attempt_claim.py` 中，已终态记录重验证逻辑为：

```python
if _sha256(sp0) != term.get('status_sha256'):
    ...
    sys.exit(2)

if os.path.exists(mp0) and \
   _sha256(mp0) != term.get('summary_sha256'):
    ...
    sys.exit(2)
```

问题在第二个判断：

```python
os.path.exists(mp0) and ...
```

只要 `summary.json` 不存在，就根本不会进入拒绝分支。

### 独立动态复现

我实际构造隔离 attempt，依次调用生产函数：

```text
cmd_claim
    ↓
cmd_mark_launched
    ↓
cmd_verify_terminal
    ↓
删除 summary.json
    ↓
再次 cmd_verify_terminal
```

首次终态登记返回：

```json
{
  "terminal": true,
  "arm": "ctrl",
  "state": "done",
  "summary_sha256": "44136fa355b3678a"
}
```

删除摘要后的实际返回：

```json
{
  "terminal": true,
  "arm": "ctrl",
  "state": "done",
  "reverified": true
}
```

Exit code = 0。

| 验收项 | 预期 | 实际 |
|---|---|---|
| 已登记摘要随后被删除 | 拒绝 | **通过** |
| 终态证据仍然完整 | false | 被视为合法 |
| reverified | 不得为 true | true |

这里的合成摘要只用于验证终态身份层，并非合法的完整 MLX 后端训练摘要。因此，本反例证明的是终态验证器错误接受，不是证明实际完整 R1 发射链已经绕过后端检查。

### R4b-T18：已登记 PID，status 缺失 PID 仍然通过

实际源码：

```python
if rec.get('pid') and \
   st.get('pid') not in (None, rec['pid']):
    ...
```

该判断显式允许 `status.pid` 缺失。

本轮动态反例中，attempt 已经登记 PID=123，而合成 status 只有 `state` 和 `started_at`，没有 PID，仍成功完成 TERMINAL 登记。

这意味着当前实现保证的是“两个 PID 都存在时不能冲突”，并不是送审声明中更严格的“PID 必须匹配”。

### 最低整改

保持现有 attempt 结构，只修复验证语义：

```python
for filename, field in (
    ('status.json', 'status_sha256'),
    ('summary.json', 'summary_sha256'),
):
    expected = term.get(field)
    actual = _sha256(
        os.path.join(args.run_dir, filename)
    )

    if expected is None or actual is None:
        refuse('terminal evidence missing')

    if actual != expected:
        refuse('terminal evidence changed')
```

对于 PID，如果实际 kit 的 status 确实提供 PID，则要求严格对应；如果实际 status 不提供 PID，需要给出真实样例及替代身份绑定方案，不能将 `None` 静默解释为匹配。

不要求为了获取样例重新训练，可以使用已有历史工件。

---

## 五、P1-R4-04 / 05 — FINAL 文件身份及任务消费

**裁决：两项均 NOT_CLOSED。**

本轮最重要的新发现集中在这里。

### 5.1 已经修复的部分

实际 `cmd_complete_entry()` 已经增加：

- 必须属于冻结任务集合。
- 已完成的键不得重复登记。
- 必须提供实际文件路径。
- 必须计算结果文件完整 SHA-256。

`cmd_set_terminal()` 也增加了完成键唯一性、320项集合相等性及执行目录存在检查。

因此，R4a 的 `completed=[] → PASS` 原始反例已经在源码层面关闭。

但现阶段，验证器只证明了320个**键名称**都经过登记，尚未证明320项**真实比赛结果**合法存在。

### 5.2 实际源码只比较 seed:side

当前 `cmd_complete_entry()`：

```python
keys_in = {
    f"{e.get('seed')}:"
    f"{'b' if e.get('swapped') else 'a'}"
    for e in eps
}

want_seed_side = key.rsplit('|', 1)[-1]

if want_seed_side not in keys_in:
    ...
```

冻结任务键为：

```text
panel | role | opponent | seed:side
```

但是在匹配实际结果时只使用：

```text
seed:side
```

前三段全部丢失。

<card gap={2}>
  <title>冻结任务身份与实际核验范围</title>
  <grid columns={4} gap={1}>
    {#each [{n:"Panel",v:"未核验",ok:false},{n:"Role",v:"未核验",ok:false},{n:"Opponent",v:"未核验",ok:false},{n:"Seed:side",v:"已核验",ok:true}] as a}
      <grid-item>
        <box border radius="md" padding={2} align="center" gap={1}>
          <text size="sm" weight="medium">{a.n}</text>
          <icon name={a.ok?"check-circle":"x-circle"} color={a.ok?"success":"danger"} size="xl"/>
          <caption>{a.v}</caption>
        </box>
      </grid-item>
    {/each}
  </grid>
  <caption>仅指 complete-entry 对结果内容的实际身份匹配，并非指冻结名册本身缺少字段。</caption>
</card>

这也解释了为什么不同面板之间可以复用同一份没有比赛内容的空壳文件。

### 5.3 R4b-T19：一份64行空壳记录，登记全部320项任务

这是本轮独立实测的核心反例。

我使用实际包内 `final_task_guard.py` 和原始冻结任务名册，只重定向测试状态文件路径，构造临时 RUNNING 状态及存在的模拟执行目录。

随后生成一份 JSON：

```python
{
    "episodes": [
        {
            "seed": i,
            "swapped": b
        }
        for i in range(232, 264)
        for b in (True, False)
    ]
}
```

这份文件只有64条记录，并且每条只有两个字段。

没有以下任何信息：

| 真实比赛证据 | 文件中是否存在 |
|---|---|
| 实际胜者 winner | 否 |
| 官方结束原因 reason | 否 |
| 结束时间 t | 否 |
| 比赛面板 | 否 |
| 对手身份 | 否 |
| 候选导出身份 | 否 |
| 基线导出身份 | 否 |
| 实际跌倒记录 | 否 |
| G-F 评分结果 | 否 |

然后遍历实际冻结名册内的全部320个任务键，每一次都传入上述**同一份文件**：

```python
for key in guard._frozen_keys():
    guard.cmd_complete_entry(
        Namespace(
            key=key,
            result=the_same_file
        )
    )
```

最后：

```python
guard.cmd_set_terminal(
    Namespace(
        terminal='PASS',
        now='mock'
    )
)
```

实际程序输出：

```text
terminal PASS
320
```

Exit code = 0。

<card gap={3}>
  <title>R4b-T19 · 空壳比赛记录错误接受</title>
  <grid columns={2}>
    <grid-item>
      <caption>实际比赛结果</caption>
      <title size="2xl" color="danger">0</title>
    </grid-item>
    <grid-item>
      <caption>被登记完成的任务</caption>
      <title size="2xl">320 / 320</title>
    </grid-item>
  </grid>
  <box gap={1}>
    <row>
      <caption>名册完成率</caption>
      <spacer/>
      **100%**
    </row>
    <box height={12} radius="full" background="#31966C"/>
  </box>
  <box gap={1}>
    <row>
      <caption>实际有效比赛证据覆盖率</caption>
      <spacer/>
      <text weight="medium" color="danger">0%</text>
    </row>
    <box height={12} radius="full" background="surface-tertiary"/>
  </box>
  <divider/>
  <svg viewBox="0 0 340 177" width="100%">
    <rect x="74" y="3" width="192" height="40" rx="6" fill="#888888" fillOpacity=".08" stroke="#888888"/>
    <text x="170" y="19" fontSize="11" textAnchor="middle" fill="currentColor">同一份空壳 JSON</text>
    <text x="170" y="33" fontSize="10" textAnchor="middle" fill="currentColor">64 × seed / swapped</text>
    <path d="M170 43 V56 H34 V69 M102 56 V69 M170 56 V69 M238 56 V69 M170 56 H306 V69" stroke="#888888" fill="none"/>
    {#each ["Camper C","Camper B","Hard C","Hard B","H2H"] as n,i}
      <rect x={3+i*68} y="69" width="62" height="42" rx="4" fill="#D65A51" fillOpacity=".08" stroke="#D65A51"/>
      <text x={34+i*68} y="85" fontSize="9" textAnchor="middle" fill="currentColor">{n}</text>
      <text x={34+i*68} y="101" fontSize="11" textAnchor="middle" fill="#D65A51">64</text>
      <path d={`M${34+i*68} 111 V124`} stroke="#888888" fill="none"/>
    {/each}
    <path d="M34 124 H306 M170 124 V137" stroke="#888888" fill="none"/>
    <rect x="78" y="137" width="184" height="35" rx="6" fill="#D65A51" fillOpacity=".1" stroke="#D65A51"/>
    <text x="170" y="159" fontSize="12" fontWeight="600" textAnchor="middle" fill="#D65A51">错误取得 FINAL PASS</text>
  </svg>
  <caption>C = candidate，B = baseline。该反例使用实际生产函数和冻结键集合，未调用真实比赛或提交命令。</caption>
</card>

### 5.4 为什么这不同于上一轮的零任务直接 PASS

| 对抗条件 | R4a | R4b |
|---|---|---|
| 0项完成直接 PASS | 错误接受 | 已增加集合拒绝 |
| 319项完成直接 PASS | 未充分限制 | 已增加集合拒绝 |
| 完成键重复 | 未充分限制 | 已增加重复拒绝 |
| 用无比赛内容的记录填满320项 | 未关闭 | **独立复现错误接受** |
| G-F 未通过时请求 PASS | 未强制推导 | 仍未强制推导 |

这说明完成集合验证已经正确推进了一层，但缺少比赛内容验证及终态评分推导。

需要准确限定：该反例直接调用了生产状态转换函数、合成了 RUNNING 初始状态，没有走真实的 lock、begin 和提交过程。它证明的是 FINAL 状态机可取得错误 PASS，并不等于已经成功提交空壳比赛结果。

---

## 六、FINAL 最低整改：完整身份与评分必须在终态前闭合

当前 `cmd_set_terminal()` 的核心判断仍然是：

```python
if set(got) != fk:
    refuse(...)

if not _execution_instance_alive(t):
    refuse(...)
```

实际 `_execution_instance_alive()` 只检查：

```python
inst.get('id')
os.path.isdir(run_dir)
```

没有要求登记结果属于这个执行实例，也没有在终态转换时独立重算 G-F。

另外，当前 `_frozen_keys()` 只检查名册自报 total=320、唯一键数量=320，仍然需要校验名册身份和规范成员集合，不能仅依赖数量。

### 推荐保留现有状态机，增加一个共享验证入口

```python
validated = validate_final_evidence(
    task=task,
    frozen_manifest=locked_manifest,
    require_complete=True,
    recompute_gf=True
)
```

这个验证入口由 terminal PASS 和 submit 两处共同调用，不再独立维护两套不同强度的检查。

<card gap={2}>
  <title>R4c 的 FINAL PASS 最低推导链</title>
  {#each [{n:"01",a:"冻结名册身份",b:"原始320键、合同及完整名册 SHA"},{n:"02",a:"完成任务闭包",b:"completed 与 result_files 均精确覆盖冻结集合"},{n:"03",a:"实际结果身份",b:"panel、role、opponent、seed、side、导出物"},{n:"04",a:"终局内容验证",b:"winner、reason、结束时间、跌倒及完整性"},{n:"05",a:"结果字节复核",b:"逐文件重算 SHA，验证与登记及评分来源一致"},{n:"06",a:"独立重算 G-F",b:"按 R2 已批准表 A，全部必需判据明确 PASS"}] as a,i}
    <row align="center" gap={3}>
      <box background="surface-secondary" radius="md" size="32px" align="center" justify="center">
        <text color="secondary" weight="medium" size="sm">{a.n}</text>
      </box>
      <box flex={1} gap={0}>
        <text weight="medium" size="sm">{a.a}</text>
        <caption>{a.b}</caption>
      </box>
    </row>
    {#if i<5}<box padding={{left:"15px"}}><box background="surface-tertiary" height="9px" width="1px"/></box>{/if}
  {/each}
  <divider/>
  <row align="center">
    <icon name="check-circle" color="success" size="lg"/>
    **仅以上全部成立，才允许写入 PASS**
  </row>
</card>

不强制要求320个物理文件，也不要求每条官方 episode 必须冗余存储全部身份。

如果 kit 的原始比赛 JSON 不携带 panel、role 或 opponent，可以通过受控模拟执行器生成不可变的结果登记 sidecar，将实际执行参数、对手文件哈希、候选文件哈希、输出文件哈希及任务键集合绑定起来。

**不得事后单凭调用者声明一个任务键，就将任意包含相同 seed:side 的文件认定为该比赛结果。**

---

## 七、P1-R4-06 — 半写入与原子事务

**裁决：CLOSED，限定 FINAL 状态的单机文件事务范围。**

本轮实际 `final_task_guard.py` 已经改为统一事务入口：

```python
with _task_tx():
    a.fn(a)
```

其中使用：

```python
fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
```

实际 `_write_task_atomic()` 已实现：

```python
fd, tmp = tempfile.mkstemp(
    dir=d,
    prefix='.final_task.',
    suffix='.tmp'
)

with os.fdopen(fd, 'w') as f:
    json.dump(t, f, indent=1)
    f.flush()
    os.fsync(f.fileno())

os.replace(tmp, TASK)
```

并在 `finally` 中清理残余临时文件。

| 原始缺口 | R4b 状态 |
|---|---|
| FINAL 状态直接覆写 | 已消除 |
| 更新前排他互斥 | 已实现 |
| 同目录临时写入 | 已实现 |
| 写入后 flush 和 fsync | 已实现 |
| 原子替换 | 已实现 |
| 临时文件异常清理 | 已实现 |
| 同一 CLI 入口并发丢失更新 | 已建立串行事务机制 |

本轮根据生产代码和提交方 T11b、T12 证据关闭此项，未独立执行 `os.replace` 异常注入及并发压力测试。

关闭范围不扩展至机器断电后的目录级持久性、跨主机分布式一致性或恶意直接改写磁盘文件。

另外，提交 claim 后续的状态更新仍存在直接覆写，应在 P1-R4-07 内修复，不需要重新打开已经关闭的 FINAL 事务项目。

---

## 八、P1-R4-07 — 授权、SELECTION 和一次性提交

**裁决：NOT_CLOSED，部分整改有效。**

本轮三项整改确实有进展：

| 检查项 | 当前结论 |
|---|---|
| R5 字段严格布尔类型 | PASS |
| R5 与 run_record SHA 绑定 | PASS |
| R5 与实验及门禁合同 SHA 绑定 | PASS |
| approved_arm 与锁定 arm 等值 | PASS |
| 提交前创建一次性 O_EXCL claim | PASS |
| 正常重复提交阻断 | 提交方 T16 支持 |
| SELECTION 来源不可回退 | FAIL |
| SELECTION 原始评分身份绑定 | NOT_CLOSED |
| R5 授权真实性来源 | NOT_CLOSED |

### 8.1 R4b-T20：SELECTION 文件缺失时，仍可能保留 admission 自述

实际 `submit_executor.py`：

```python
sel_path = os.path.join(
    ROOT, 'contracts', 'selection_result.json'
)

if os.path.exists(sel_path):
    try:
        admission['selection_result'] = json.load(
            open(sel_path)
        )
    except Exception as e:
        admission['selection_result_error'] = \
            type(e).__name__
```

这里没有在载入之前删除外部 admission 自带的 `selection_result`。

如果文件不存在，则整个分支直接跳过。

如果文件解析失败，只增加 `selection_result_error`，也没有清除原有字段。

而 `submit_allowed()` 仍然从：

```python
sel = admission.get('selection_result')
```

取得数据。

这意味着，当调用方主动在 admission 中携带一份自述 `selection_result` 时，权威文件缺失或损坏并不必然导致该输入失效。

提交方的“缺冻结 selection 记录拒绝”正例，不能覆盖“缺冻结文件且 admission 预植完整 selection_result”的场景。

这是源码确认的缺陷，本轮未对完整非 dry 提交器动态注入该场景，不声称已经实现真实提交绕过。

### 最低整改

```python
admission.pop('selection_result', None)
admission.pop('selection_result_error', None)

try:
    with open(sel_path, 'rb') as f:
        raw = f.read()

    selection = json.loads(raw)
except Exception:
    refuse('authoritative selection unavailable')
```

对于文件不存在、非法 JSON、非对象或身份不匹配，必须立即拒绝，禁止 admission 自述回退。

### 8.2 `select_arm(arms)` 不等于完整的评分证据重算

使用 `select_arm()` 重新选择是正确的。

但如果 `arms` 本身来自可被任意替换的 `selection_result.json`，就必须证明输入中的资格、各面板评分、final 与 TS-best 结果确实来自被冻结的 SELECTION 产物。

应当在 FINAL lock 时锁定 SELECTION 产物身份，至少包含：

```text
selection_result_sha256
selected_arm
selected_final_export_sha256
selection_scoring_inputs_sha256
```

不允许在提交即将发生时，才首次将选择结果哈希写入 submission claim。那只能记录当时读到了什么，不能证明它没有在此前被替换。

### 8.3 R5 合同绑定不等于授权来源证明

本轮增加的三个 SHA 和 approved_arm 等值检查满足了一致性要求，但这些 SHA 均可根据本地现有文件计算。

因此，需要在 R5 正式放行前区分：

- 授权记录绑定是否正确。
- 授权记录是否确实来自已批准的 Owner 和 R5 裁决。

本轮不要求取得真实批准，也不要求临时建立外部 PKI。可以采用独立批准回执登记、受信任授权锚及明确的本地无签名采集边界。

同时需要解决一个授权时序问题：R5 在正式训练和 SELECTION 之前进行，届时尚不知道最终入选的是 CTRL 还是 R1。因此，不应要求 Owner 或 R5 在训练开始前预测 `approved_arm`。

建议区分：

```text
R5 execution authorization
    → 批准冻结实验及允许的候选集合

Post-selection derived authorization
    → 根据冻结选择规则得到唯一 selected_arm
    → 绑定实际导出及 FINAL 结果
```

后者可以在已核实的 Owner 自动提交范围内确定性推导，不要求额外增加第六轮审查或默认增加一次 Owner 签字。

---

## 九、R4c 最低整改矩阵

本轮剩余四项实际上可以归并为三个实现入口，不需要重新设计启动器、重写事务框架或改变任何科研判据。

<card gap={3}>
  <row align="start">
    <box background="surface-secondary" radius="lg" size="34px" align="center" justify="center">
      <icon name="file-check" size="lg"/>
    </box>
    <box flex={1} gap={1}>
      **A. 终态证据完整性**

      <caption>P1-R4-03</caption>
      <text size="sm">摘要缺失必须拒绝；PID 或等价执行身份不得静默缺失。</text>
    </box>
  </row>
  <divider/>
  <row align="start">
    <box background="surface-secondary" radius="lg" size="34px" align="center" justify="center">
      <icon name="database" size="lg"/>
    </box>
    <box flex={1} gap={1}>
      **B. FINAL 结果身份及终态评分统一验证**

      <caption>P1-R4-04、05</caption>
      <text size="sm">完整任务身份、真实终局内容、登记结果字节、320项闭包及 G-F 重算。</text>
    </box>
  </row>
  <divider/>
  <row align="start">
    <box background="surface-secondary" radius="lg" size="34px" align="center" justify="center">
      <icon name="shield-check" size="lg"/>
    </box>
    <box flex={1} gap={1}>
      **C. SELECTION 与授权来源闭包**

      <caption>P1-R4-07</caption>
      <text size="sm">禁止自述回退；提前锁定评分产物；区分执行授权与入选后派生授权。</text>
    </box>
  </row>
</card>

### 最低新增反例

| 编号 | 测试内容 | 必须结果 |
|---|---|---|
| T17 | 已登记 TERMINAL 后删除 summary | 拒绝 |
| T18 | 已登记 PID，status 不再提供对应身份 | 拒绝或有等价可信绑定 |
| T19 | 64条仅含 seed/swapped 的文件登记320键 | 不得 PASS |
| T20 | selection 文件缺失，admission 预植 selection_result | 拒绝 |
| T21 | selection 文件损坏，admission 预植合法结果 | 拒绝 |
| T22 | 合法 camper candidate 记录替代 hard baseline | 拒绝 |
| T23 | 完成320键后修改一个结果文件，再请求 PASS | 拒绝 |
| T24 | 320键全部完整，但 G-F 至少一项 FAIL | 不得 PASS |
| T25 | completed 为320项，result_files 缺一项 | 拒绝 |
| T26 | FINAL lock 后替换 selection_result | 拒绝 |
| T27 | 自制布尔值及正确 SHA，但无获批授权来源 | 拒绝 |
| T28 | 合法320项、完整身份、G-F 通过、模拟授权成立 | 正向通过 |

T01–T16 继续作为回归保留，不要求逐条重新写设计说明。

特别注意，T28 仍然采用合成比赛记录和 mock 提交入口，不得消费正式 FINAL 池。

---

## 十、当前审查进度与权限

<card gap={3}>
  <row align="center">
    <title>R4 对抗门关闭进度</title>
    <spacer/>
    <title size="xl">42.9%</title>
  </row>
  <box direction="row" gap={1}>
    {#each [true,true,false,false,false,true,false] as ok,i}
      <box flex={1} align="center" gap={1}>
        <box height={16} width="100%" radius="sm" background={ok?"#31966C":"#D39C38"}/>
        <caption>0{i+1}</caption>
      </box>
    {/each}
  </box>
  <row align="center">
    <box width="42px"><text size="sm">R4a</text></box>
    <box flex={1} height={10} radius="sm" background="surface-tertiary" clip>
      <box width="14.29%" height={10} background="#849DAD"/>
    </box>
    <text size="sm">1/7</text>
  </row>
  <row align="center">
    <box width="42px"><text size="sm">R4b</text></box>
    <box flex={1} height={10} radius="sm" background="surface-tertiary" clip>
      <box width="42.86%" height={10} background="#31966C"/>
    </box>
    <text size="sm">3/7</text>
  </row>
  <divider/>
  {#each [{r:"R1",n:"研究方向与机制",s:"通过",c:"success"},{r:"R2",n:"实验合同与文档冻结",s:"通过",c:"success"},{r:"R3",n:"实现与控制套件",s:"通过",c:"success"},{r:"R4",n:"独立对抗复审",s:"整改中",c:"warning"},{r:"R5",n:"最终冻结与执行授权",s:"未准入",c:"secondary"}] as a}
    <row align="center">
      <box width="35px"><text weight="medium" size="sm">{a.r}</text></box>
      <box flex={1}><text size="sm">{a.n}</text></box>
      <text size="sm" color={a.c} weight="medium">{a.s}</text>
    </row>
  {/each}
</card>

R4c 仍属于第4轮，不占用第5轮。

正式执行权限保持不变：允许离线整改、已有工件只读核验、合成记录及 mock 对抗测试；禁止新增有梯度 Smoke、CTRL/R1 正式训练、SELECTION、FINAL 和现役 entry 替换。

---

## 十一、机器可读正式裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R4b",
  "review_round": 4,
  "required_review_rounds": 5,
  "verdict": "NEEDS_REVISION",
  "reviewed_packet": "SUMO-HE-R4b.zip",
  "reviewed_packet_sha256": "6dd27e576f24a197df08f2eba5904a43954ccc66a0045b9e1a7becb21bec1907",
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "route": "A2_FIXED_WALL_CLOCK",
  "registered_training_seed": 1201,
  "document_gate": "PASSED",
  "implementation_gate": "PASSED",
  "adversarial_gate": "NOT_PASSED",
  "packet_integrity": {
    "zip_members": 66,
    "unique_zip_members": 66,
    "manifest_members": 65,
    "registered_sha256_matches": 65,
    "registered_sha256_mismatches": 0,
    "missing_members": 0,
    "extra_payload_members": 0,
    "bidirectional_closure": true,
    "verdict": "PASS"
  },
  "independent_execution": {
    "scope": "TARGETED_ADVERSARIAL_REVIEW",
    "environment": "ISOLATED_TEMPORARY_WORKTREE",
    "production_attempt_functions_executed": true,
    "production_final_guard_functions_executed": true,
    "original_frozen_final_roster_used": true,
    "synthetic_running_state": true,
    "synthetic_episode_records": true,
    "full_historical_suite_reexecution": false,
    "full_launcher_concurrency_reexecution": false,
    "full_submit_executor_reexecution": false,
    "real_training_calls": 0,
    "formal_simulation_calls": 0,
    "real_submission_calls": 0
  },
  "condition_disposition": {
    "P1-R4-01": "CLOSED",
    "P1-R4-02": "CLOSED",
    "P1-R4-03": "NOT_CLOSED",
    "P1-R4-04": "NOT_CLOSED",
    "P1-R4-05": "NOT_CLOSED",
    "P1-R4-06": "CLOSED",
    "P1-R4-07": "NOT_CLOSED"
  },
  "independent_dynamic_findings": {
    "R4b_DOUBLE_CLAIM": {
      "first_claim": "ACCEPTED",
      "second_claim_exit": 2,
      "status_file_required_for_rejection": false,
      "verdict": "PASS"
    },
    "R4b-T17": {
      "case": "TERMINAL_SUMMARY_DELETED_AFTER_REGISTRATION",
      "summary_hash_previously_registered": true,
      "summary_present_at_reverification": false,
      "actual_reverified": true,
      "actual_exit": 0,
      "verdict": "FALSE_ACCEPT_REPRODUCED"
    },
    "R4b-T18": {
      "case": "REGISTERED_PID_BUT_STATUS_PID_ABSENT",
      "registered_attempt_pid": 123,
      "status_pid_present": false,
      "terminal_registration_accepted": true,
      "verdict": "IDENTITY_GAP_REPRODUCED"
    },
    "R4b-T19": {
      "case": "SINGLE_SKELETON_RESULT_REUSED_FOR_ALL_FINAL_TASKS",
      "physical_result_files": 1,
      "episode_count": 64,
      "episode_fields": [
        "seed",
        "swapped"
      ],
      "valid_match_outcome_count": 0,
      "registered_completed_task_count": 320,
      "required_task_count": 320,
      "requested_terminal": "PASS",
      "actual_terminal": "PASS",
      "actual_exit": 0,
      "verdict": "FALSE_ACCEPT_REPRODUCED",
      "real_submission_attempted": false
    }
  },
  "source_confirmed_gaps": [
    "TERMINAL_SUMMARY_ABSENCE_SKIPS_HASH_VALIDATION",
    "STATUS_PID_ABSENCE_ACCEPTED_DESPITE_REGISTERED_PID",
    "COMPLETE_ENTRY_CHECKS_ONLY_SEED_SIDE_SUFFIX",
    "RESULT_RECORD_TERMINAL_CONTENT_NOT_REQUIRED",
    "FINAL_PASS_NOT_DERIVED_FROM_RECOMPUTED_GF",
    "RESULT_FILES_COMPLETION_CLOSURE_NOT_REQUIRED_AT_TERMINAL",
    "EXECUTION_INSTANCE_VALIDITY_REDUCED_TO_ID_AND_DIRECTORY",
    "AUTHORITATIVE_SELECTION_LOAD_CAN_RETAIN_ADMISSION_INPUT",
    "SELECTION_SCORING_IDENTITY_NOT_LOCKED_BEFORE_FINAL",
    "R5_CONSISTENCY_BINDING_DOES_NOT_ESTABLISH_AUTHORIZATION_PROVENANCE"
  ],
  "passed_adversarial_surface_count": 3,
  "unresolved_adversarial_surface_count": 4,
  "newly_closed_conditions": [
    "P1-R4-02",
    "P1-R4-06"
  ],
  "open_conditions": [
    "P1-R4-03",
    "P1-R4-04",
    "P1-R4-05",
    "P1-R4-07"
  ],
  "required_remediation_groups": [
    "TERMINAL_EVIDENCE_COMPLETENESS",
    "FINAL_RESULT_IDENTITY_AND_DERIVED_GF_TERMINAL",
    "AUTHORITATIVE_SELECTION_AND_AUTHORIZATION_PROVENANCE"
  ],
  "required_additional_tests": [
    "T17",
    "T18",
    "T19",
    "T20",
    "T21",
    "T22",
    "T23",
    "T24",
    "T25",
    "T26",
    "T27",
    "T28"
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
  "next_gate": "R4c_ADVERSARIAL_REVIEW",
  "next_review_consumes_round_5": false
}
```

**最终裁决：R4b NEEDS_REVISION。P1-R4-02、06 正式关闭，累计3/7通过，进入 R4c，不进入 R5。**

下一轮优先解决 T19。当前实现已经能够证明320个任务键被登记，却仍然不能证明320项比赛真实、合法地完成。这个区别直接决定了 FINAL 留出池是否具有研究和部署意义。保留已经通过的一次性消费及原子事务框架，在其上完成结果身份、评分推导和授权来源的闭包即可。