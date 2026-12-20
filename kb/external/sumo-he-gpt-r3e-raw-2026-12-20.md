# DuckBench Sumo · H-E 第 3 轮独立复审裁决（R3e）

<card gap={3}>
  <row align="center">
    <badge color="danger">NEEDS_REVISION</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R3e</caption>
  </row>
  <title size="xl">载荷完整性与离线验证通过，剩余两个实现阻断</title>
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
      <title size="2xl">6/8</title>
    </grid-item>
  </grid>
  <divider/>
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

本轮已实际读取 ZIP、独立复算全部登记哈希、复跑五个测试套件及 seed checker，并额外构造了一个直接穿过生产评分器和 FINAL 聚合器的合成反例。

**F01–F04 原始反例均已获得修复，但 F03 所代表的真实键完整性问题尚未关闭。** 此外，启动器的跨阶段身份检查仍然发生在 R1 已经完成训练之后，而非启动之前。

本轮没有运行训练、没有消费正式模拟池、没有执行真实提交命令，也没有修改原始 ZIP。

---

## 一、R3e-01 — 载荷完整性正式关闭

本次裁决绑定实际收到的载荷：

```text
SUMO-HE-R3e.zip

SHA-256:
d10c02474f219a539547fad185e3581cd682be4190b402a7c7f27cbdc24de741
```

与送审正文声明完全一致。

| 检查项 | 独立核验结果 |
|---|---|
| ZIP 实际成员 | 51 |
| MANIFEST 登记载荷 | 50 |
| MANIFEST 自身 | 1 |
| 唯一 ZIP 成员 | 51 |
| SHA-256 一致 | 50/50 |
| 登记缺失 | 0 |
| 未登记额外载荷 | 0 |
| 双向集合闭包 | PASS |
| 包内 verify_manifest.py | exit 0 |

我独立计算了成员集合及文件哈希，而非只依赖包内验证器输出。随后运行包内验证器，结果为：

```text
MANIFEST closure OK: 50 members, bidirectional, 0 mismatch
```

唯一勘误是送审标题写的“50 成员含内嵌 MANIFEST”，实际为 **50 个登记载荷 + 1 个 MANIFEST，共 51 个 ZIP 成员**。这种结构正是上一轮建议的实现，不构成阻断。

**R3e-01：CLOSED。** 不再要求重构打包机制。

---

## 二、全部五个控制套件独立运行通过

本轮首次在不具备本地 Duck RL kit 的审查环境中，完成了包括表达式验证在内的五个套件复跑。

<card gap={3}>
  <row align="center">
    <box gap={0}>
      <caption>按送审登记口径</caption>
      <title size="2xl" color="success">128 项</title>
    </box>
    <spacer/>
    <badge color="success">全部套件 exit 0</badge>
  </row>
  {#each [{n:"score_panel",v:30},{n:"final_task_guard",v:30},{n:"admission_and_deltad",v:44},{n:"feed_expressions（离线）",v:17},{n:"submit_executor",v:7}] as a}
    <box gap={1}>
      <row>
        <text size="sm">{a.n}</text>
        <spacer/>
        <text color="success" weight="medium">{a.v}/{a.v}</text>
      </row>
      <box background="surface-tertiary" radius="full" height={8} clip>
        <box background="#31966C" radius="full" height={8} width={`${a.v/44*100}%`}/>
      </box>
    </box>
  {/each}
  <divider/>
  <row>
    <text>seed registry checker</text>
    <spacer/>
    <text color="success" weight="medium">PASS</text>
  </row>
  <caption>数量采用送审登记口径；独立确认所有套件成功退出，未将输出中重复出现的 PASS 字符串视为独立 case 数。</caption>
</card>

种子检查器实际输出也与冻结口径一致：

```text
DEV 32 (declared-exposed)
SELECTION 36
FINAL 32
conservative-exposed union = 96
EXCLUDED covers 64
DEV covers 32
SELECTION & exposed = 0
FINAL & exposed = 0
```

保留此前已经批准的种子隔离设计。

需要说明的是，本轮独立运行的是 offline mini evaluator，没有本地 Duck RL V2 环境，因此 kit 交叉复算仍为提交方报告结果，不冒充独立运行。

---

## 三、R3e-04 — 表达式独立验证正式关闭

**对应 P1-R3-01：CLOSED。**

本轮实际设置：

```bash
SUMO_FEED_TEST_OFFLINE=1 \
python scripts/test_feed_expressions.py
```

成功退出，末尾输出：

```text
PASS home: vx -0.16 when cb large
PASS home: vx 0 in between
evaluator: mini_eval (standalone, SUMO_FEED_TEST_OFFLINE)
all feed expressions verified
```

上一轮第 56 行无条件导入 `duck_rl.controller` 的阻塞已经消失。

结合此前已接受的运行时证据，本项所需的证据层次现在完整：

| 证据层 | 裁决 |
|---|---|
| 源程序、plain、导出程序语义对应 | 保持接受 |
| face 实际运行时观察 | 保持接受 |
| push.vx=0 实际观察 | 保持接受 |
| command 与 obs[48:61] 已保存样本对应 | 保持接受 |
| 4,000 world ticks = 80s | 保持接受 |
| runtime trace 文件身份 | 本轮通过 |
| 编译 AST 离线表达式复算 | 本轮通过 |

继续保留以下解释边界：

- 没有独立捕获所有运行时 let 状态。
- 已保存样本不等于全部 4,000 tick 原始内存逐位验证。
- 比较的是完整 HOST 配方差异，不是严格等效命令下的单变量物理机制证明。
- 不根据这些证据预判 raw 将获得更好的比赛成绩。

上述边界不再构成实现门阻断。

**不需要重新冒烟，不需要重新录制 trace，不需要追加表达式控制。**

---

## 四、R3e-02 — FINAL 生产重算已经接通，但真实键完整性仍可绕过

**对应 P1-R3-08：NOT_CLOSED。**

这一项需要区分已经落实的部分与仍然存在的漏洞。

### 4.1 方案 A 的生产接线已经实际存在

我已检查 `scripts/submit_executor.py`，确认存在实际实现：

```python
runs = task.get('manifest', {}).get('final_runs') or {}

if runs:
    from score_panel import score_run
    from arm_admission import gf_verdicts

    fp = {
        p: score_run(runs[f'{p}.cand'])
        for p in ('camper', 'hard', 'h2h')
    }

    bp = {
        p: score_run(runs[f'{p}.base'])
        for p in ('camper', 'hard')
    }

    admission['gf_rows'] = gf_verdicts(fp, bp)
    admission['gf_source'] = 'rebuilt_from_locked_records'
```

没有 `final_runs` 时，执行器将 `gf_rows` 置为 None。

因此，上一轮提出的“不能只信任 admission 自述 G-F 结果”已经获得实质修复。生产重算接线这一子项予以关闭。

### 4.2 F01、F02、F03 原始回归均通过

独立执行 `test_admission_and_deltad.py`，原始输出包含：

```text
PASS F01: both-camper-60 (equal but not frozen 64) refuses
PASS F02: h2h parse anomalies refuse
PASS F03: unequal hard key sets refuse
```

其中：

| 上轮反例 | 本轮结果 |
|---|---|
| F01：双方 Camper 同为60轮 | CLOSED |
| F02：H2H 存在解析异常 | CLOSED |
| F03：显式提供两个不相等的键集合 | CLOSED |

但是 F03 只覆盖了**调用方主动提供键集合**的情况。

实际生产评分器并不输出这些键。

### 4.3 关键缺陷：score_run() 没有返回 keys

实际执行 `score_run()` 后，我取得的返回对象字段为：

```text
run_path
own
rounds
hp
pts
w
l
d
invalid
falls
falls_per_round
timeout_rounds
timeout_hp
timeout_losses
red_zone_losses
anomalies
invariants
```

其中没有：

```text
keys
round_keys
seed_side_keys
```

与此同时，`gf_verdicts()` 的相应逻辑从这里开始：

```python
ck = final_panels[name].get('keys')
bk = baseline_panels[name].get('keys')
```

键检查是条件性的。

这就产生了一个明确的实现矛盾：测试可以人为注入 keys 来证明检查器有效，而生产提交入口调用 `score_run()` 得到的对象根本不含该字段。

<card gap={2}>
  <title>测试路径与生产路径的差异</title>
  <grid columns={2} gap={3}>
    <grid-item>
      <caption>F03 回归测试</caption>
      <box border radius="md" padding={2} align="center">
        <text size="sm">构造面板字典</text>
      </box>
      <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
      <box border radius="md" padding={2} align="center">
        <text size="sm">主动注入 keys</text>
      </box>
      <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
      <box border radius="md" padding={2} align="center">
        <text size="sm">gf_verdicts 检查</text>
      </box>
      <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
      <box border radius="md" padding={2} align="center">
        <text color="success" weight="medium" size="sm">正确拒绝</text>
      </box>
    </grid-item>
    <grid-item>
      <caption>实际生产重算路径</caption>
      <box border radius="md" padding={2} align="center">
        <text size="sm">读取比赛 JSON</text>
      </box>
      <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
      <box border radius="md" padding={2} align="center">
        <text size="sm">score_run 不返回 keys</text>
      </box>
      <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
      <box border radius="md" padding={2} align="center">
        <text size="sm">键检查未触发</text>
      </box>
      <box align="center"><icon name="arrow-down" color="secondary" size="sm"/></box>
      <box border radius="md" padding={2} align="center">
        <text color="danger" weight="medium" size="sm">可能错误接受</text>
      </box>
    </grid-item>
  </grid>
</card>

这不是要求新增 R4 对抗机制，而是上一轮已经明确要求的 R3e-02 生产路径完整性尚未实现。

### 4.4 新增独立反例 F05：同一条比赛记录复制64次，FINAL 仍然全绿

我没有直接构造伪造的 `gf_rows`，也没有人为向面板注入 keys。

这次从一个实际临时 JSON 文件开始，调用包内生产函数。合成样本仅包含一条重复的获胜记录，复制64次：

```python
episode = {
    "ordinal": 1,
    "seed": 232,
    "end": {
        "reason": "timeout",
        "t": 20
    },
    "winner": "a"
}

payload = {
    "episodes": [episode] * 64
}
```

随后实际执行：

```python
q = score_run(str(path))

result = gf_green(
    gf_verdicts(
        dict.fromkeys(
            ["camper", "hard", "h2h"], q
        ),
        dict.fromkeys(
            ["camper", "hard"], q
        )
    )
)
```

独立运行实际返回：

```python
(True, [])
```

<card gap={3}>
  <row align="center">
    <title>F05 · 重复样本错误接受</title>
    <spacer/>
    <badge color="danger">FALSE ACCEPT</badge>
  </row>
  <caption>冻结要求：32 个 seed × 双 side</caption>
  <grid columns={16} gap={1}>
    {#each Array.from({length:64},(_,i)=>i) as i}
      <grid-item>
        <box aspectRatio="1" radius="sm" background="#31966C"/>
      </grid-item>
    {/each}
  </grid>
  <row>
    <text size="sm">所需独立任务键</text>
    <spacer/>
    **64**
  </row>
  <divider/>
  <caption>合成反例：同一条记录重复64次</caption>
  <grid columns={16} gap={1}>
    {#each Array.from({length:64},(_,i)=>i) as i}
      <grid-item>
        <box aspectRatio="1" radius="sm" background={i===0?"#6389B9":"#CE6262"}/>
      </grid-item>
    {/each}
  </grid>
  <row>
    <box size="10px" background="#6389B9" radius="sm"/>
    <caption>1 条不同记录</caption>
    <box size="10px" background="#CE6262" radius="sm"/>
    <caption>63 条重复记录</caption>
  </row>
  <divider/>
  <row>
    <text>score_run 计入轮数</text>
    <spacer/>
    **64**
  </row>
  <row>
    <text>gf_green 实际返回</text>
    <spacer/>
    <text color="danger" weight="medium">True</text>
  </row>
  <row>
    <text>按冻结合同应当返回</text>
    <spacer/>
    <text color="success" weight="medium">False</text>
  </row>
</card>

必须准确限定这个结果的证明范围：

这是生产 `score_run → gf_verdicts → gf_green` 函数链的实际错误接受，不是已经完成的真实 CLI 提交攻击，也不是服务器会产生这种 JSON 的断言。合成记录本身缺少可验证的双侧任务身份，正确行为恰恰应当是拒绝。

该测试没有模拟正式种子，只是在离线文件中使用数字 232 构造输入。

### 4.5 最小整改处方

不要再使用“当 runner 提供 keys 时检查”的可选合同。

应当在 FINAL 专用路径中建立一个强制的原始记录身份提取步骤：

```python
EXPECTED = {
    (seed, side)
    for seed in range(232, 264)
    for side in ("a", "b")
}

keys = extract_actual_round_keys(
    raw_records,
    locked_manifest
)

if len(keys) != 64:
    return invalid("wrong cardinality")

if len(set(keys)) != 64:
    return invalid("duplicate round keys")

if set(keys) != EXPECTED:
    return invalid("frozen key mismatch")
```

其中 `extract_actual_round_keys()` 是需要实现的逻辑示意，并非假设已有该函数。

如果官方 CLI 原始 episode 不直接包含全部 seed、side 字段，可以使用真实调用记录、输出文件、候选所处 side 和 episode 序号建立可审计的一一对应关系。**不得仅根据列表长度或预期范围反向生成64个合法键。**

五个面板全部必须检查，包括 H2H，不能只比较 Camper 和 Hard 双方是否相等。

---

## 五、R3e-03 — 后端检查通过，启动前冻结仍然没有闭合

**对应 P1-R3-06：NOT_CLOSED。**

### 5.1 F04 独立重放通过

我重新构造了上一轮的等价异常 summary：

```json
{
  "learner": "mlx",
  "mlx_fallback": null,
  "steps": 1,
  "stopped_by": "error"
}
```

独立执行实际 `scripts/check_backend.py`，返回：

```json
{
  "verdict": "ABNORMAL_STOP",
  "checks": {
    "learner_is_mlx": true,
    "fallback_key_present": true,
    "fallback_is_none": true,
    "completed_minutes": false,
    "has_steps": true
  }
}
```

Exit code：

```text
3
```

F04 正式关闭。现在异常停止与后端漂移已经具备区分能力。

本轮还确认了以下源码变化：

| 实现项 | 裁决 |
|---|---|
| `completed_minutes` 参与 verdict | PASS |
| steps 严格正整数 | PASS |
| 既有 run_record 不再无条件重写 | PASS |
| 环境 S1 与已冻结记录冲突时拒绝 | PASS |
| R1 发射后等待终态 | PASS |
| R1 终态调用独立 backend 检查 | PASS |
| 首次冻结强制 S1=1201 | FAIL |
| CTRL 发射前重算完整身份 | FAIL |
| R1 发射前重算完整身份 | FAIL |

### 5.2 首次创建 run_record 时仍可接受任意环境种子

实际脚本为：

```bash
S1="${S1:-1201}"
```

如果 `run_record.json` 已存在，则读取冻结 S1 并比较。这确实修复了在已有冻结记录的情况下修改环境变量的问题。

但是，如果冻结记录尚不存在，实际进入以下分支：

```python
rec = dict(
    S1=int(S1),
    ...
)
```

没有要求：

```python
int(S1) == 1201
```

所以首次冻结时，环境变量仍然可以成为冻结值本身。

同时，当前 `--dry-run` 和真实启动共用正式记录创建路径。首次从未建立记录的工作目录执行 dry-run，也可以创建正式冻结记录。

这是源码审查发现的确定性路径。由于脚本硬编码了提交方 Mac 工作目录和 `.venv` 路径，本轮没有实际执行该 shell 启动器，也没有把此路径计为独立动态复现。

### 5.3 跨阶段身份检查发生得太晚

实际 `stage_r1()` 的顺序是：

```text
等待 CTRL 完成
检查 CTRL backend
启动 R1 训练
等待 R1 完成
检查 R1 backend
重算 R1 config 与 program 身份
```

换句话说，若在 CTRL 完成后、R1 启动前配置发生变化，当前实现要等 R1 训练已经结束后才会发现。

而且最终只重算：

```python
r1_config_sha256
program_sha256
```

没有在发射前重新检查此前已经登记的全部身份字段。

<card gap={2}>
  <title>身份检查应当位于不可逆预算消费之前</title>
  <svg viewBox="0 0 340 230" width="100%">
    <text x="80" y="15" fontSize="11" textAnchor="middle" fill="currentColor">R3e 实际顺序</text>
    <text x="260" y="15" fontSize="11" textAnchor="middle" fill="currentColor">最低合格顺序</text>
    {#each ["CTRL 完成","检查 CTRL 后端","启动 R1","等待 R1 完成","检查配置身份"] as a,i}
      <rect x="5" y={26+i*40} width="150" height="28" rx="5" fill={i===2?"#D39C38":i===4?"#CE5555":"#888888"} fillOpacity=".1" stroke={i===2?"#D39C38":i===4?"#CE5555":"#888888"} strokeOpacity=".7"/>
      <text x="80" y={44+i*40} fontSize="11" fill={i===4?"#CE5555":"currentColor"} textAnchor="middle">{a}</text>
      {#if i<4}<path d={`M80 ${54+i*40} v10 m-3 -4 l3 4 l3 -4`} fill="none" stroke="currentColor" strokeOpacity=".5"/>{/if}
    {/each}
    {#each ["CTRL 完成","检查 CTRL 后端","重算冻结身份","身份一致才启动 R1","完成并检查后端"] as a,i}
      <rect x="185" y={26+i*40} width="150" height="28" rx="5" fill={i===2?"#31966C":"#888888"} fillOpacity=".1" stroke={i===2?"#31966C":"#888888"} strokeOpacity=".7"/>
      <text x="260" y={44+i*40} fontSize="11" fill={i===2?"#31966C":"currentColor"} textAnchor="middle">{a}</text>
      {#if i<4}<path d={`M260 ${54+i*40} v10 m-3 -4 l3 4 l3 -4`} fill="none" stroke="currentColor" strokeOpacity=".5"/>{/if}
    {/each}
  </svg>
  <caption>训练结束后的身份检查可以保留，但不能替代训练启动前的拒绝机制。</caption>
</card>

### 5.4 最小修复处方

不需要再次重写整个 launcher。只需将身份验证提取成一个共享的预检函数，在两个实际发射点之前调用。

```bash
stage_ctrl() {
    verify_frozen_inputs || exit 2
    # existing CTRL launch
}

stage_r1() {
    # existing CTRL terminal/backend checks
    verify_frozen_inputs || exit 2
    # existing R1 launch and final checks
}
```

共享函数至少应确认：

```text
S1 == 1201
ctrl_config_sha256
r1_config_sha256
program_sha256
gate_contract_sha256
experiment_contract_sha256
seed_registry_sha256
runtime_identity_sha256
```

上述全部字段已经在现有冻结记录内，不属于增加新设计。

首次正式冻结时强制 S1=1201，正式记录不存在时禁止 `stage-r1` 自行创建记录。dry-run 使用独立临时目录或 preview 文件即可。

无梯度验收时，用 mock launch command 记录调用次数，证明错误配置在任何训练进程启动前即被拒绝。无需发射真实训练。

---

## 六、R3e 四个整改面的正式裁决

| 整改项 | 本轮裁决 | 说明 |
|---|---|---|
| R3e-01 载荷闭包 | <badge color="success">CLOSED</badge> | 50/50 SHA、51 个 ZIP 成员完整闭合 |
| R3e-02 FINAL 输入与生产绑定 | <badge color="danger">NOT_CLOSED</badge> | 生产重算已接通；F05 真实记录键绕过 |
| R3e-03 启动冻结与终态 | <badge color="danger">NOT_CLOSED</badge> | F04 与 R1 收尾通过；发射前身份核验缺失 |
| R3e-04 表达式离线验证 | <badge color="success">CLOSED</badge> | mini evaluator 独立运行通过 |

### 原始八项 P1 累计裁决

| 原始条件 | R3d | R3e |
|---|---|---|
| P1-R3-01 Runtime | NOT_CLOSED | **CLOSED** |
| P1-R3-02 配置差异 | CLOSED | CLOSED |
| P1-R3-03 基础评分 | CLOSED | CLOSED |
| P1-R3-04 Invalid | CLOSED | CLOSED |
| P1-R3-05 Δd | CLOSED | CLOSED |
| P1-R3-06 启动编排 | NOT_CLOSED | **NOT_CLOSED** |
| P1-R3-07 Smoke | CLOSED | CLOSED |
| P1-R3-08 提交保护 | NOT_CLOSED | **NOT_CLOSED** |

<card gap={3}>
  <row align="center">
    <title>R3 实现门累计关闭进度</title>
    <spacer/>
    <title size="xl">75%</title>
  </row>
  <box direction="row" gap={1}>
    {#each [true,true,true,true,true,false,true,false] as ok,i}
      <box flex={1} align="center" gap={1}>
        <box height={15} width="100%" radius="sm" background={ok?"#31966C":"#D39C38"}/>
        <caption>0{i+1}</caption>
      </box>
    {/each}
  </box>
  <divider/>
  {#each [{r:"R3b",n:3},{r:"R3c",n:4},{r:"R3d",n:5},{r:"R3e",n:6}] as a}
    <row align="center">
      <box width="35px"><text size="sm">{a.r}</text></box>
      <box flex={1} background="surface-tertiary" height={10} radius="sm" clip>
        <box background="#31966C" height={10} width={`${a.n/8*100}%`} radius="sm"/>
      </box>
      <text size="sm" weight="medium">{a.n}/8</text>
    </row>
  {/each}
  <caption>本轮新增关闭 P1-R3-01，同时解除独立的 packet integrity 阻断。</caption>
</card>

---

## 七、R3f 最小整改清单：只剩两个实现面

不重开前六个 CLOSED 项，不新增算法研究、训练臂、评分指标、种子池或预算要求。

| 编号 | 整改内容 | 最低验收标准 |
|---|---|---|
| R3f-01 | FINAL 原始记录键强制绑定 | 生产路径从实际记录提取键；五面板各64个冻结键；缺键、重复键、错误集合拒绝 |
| R3f-02 | 首次冻结及双发射前身份检查 | S1 首次即强制1201；正式记录不可重写；CTRL/R1 启动前完整哈希核验 |

建议将以下四个定向反例纳入现有回归套件，不要求重新组织测试架构。

| Case | 反例 | 必须结果 |
|---|---|---|
| F05 | 同一条 episode 复制64次，经实际 score_run 进入 G-F | 拒绝 |
| F06 | 五面板双方相同但使用非冻结键集合 | 拒绝 |
| F07 | 无既有 run_record，首次冻结 S1=999 | 拒绝，训练调用0次 |
| F08 | CTRL 完成后、R1 启动前修改配置或程序 | 拒绝，R1 调用0次 |

F05 是本轮已独立复现的错误接受；F06–F08 是根据现有源码缺口提出的验收反例，并非宣称已经独立运行。

R4 仍保留并发、TOCTOU、文件替换、断点恢复、重复消费、提交重试等全面对抗审查。本轮不提前扩大到这些范围。

---

## 八、机器可读正式裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R3e",
  "review_round": 3,
  "required_review_rounds": 5,
  "verdict": "NEEDS_REVISION",
  "reviewed_packet": "SUMO-HE-R3e.zip",
  "reviewed_packet_sha256": "d10c02474f219a539547fad185e3581cd682be4190b402a7c7f27cbdc24de741",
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
    "independent_verification": "PASS",
    "packet_verifier_exit": 0,
    "verdict": "PASS"
  },
  "independent_execution": {
    "score_panel": "PASS",
    "final_task_guard": "PASS",
    "admission_and_deltad": "PASS",
    "feed_expressions_offline": "PASS",
    "submit_executor": "PASS",
    "seed_registry_checker": "PASS",
    "reported_control_count": 128,
    "independently_passed_test_suites": 5,
    "independently_blocked_test_suites": 0,
    "duck_rl_v2_execution": "NOT_INDEPENDENTLY_RUN"
  },
  "previous_regressions": {
    "F01_MATCHED_INCOMPLETE_ROUNDS": "CLOSED",
    "F02_H2H_PARSE_ANOMALY": "CLOSED",
    "F03_EXPLICIT_UNEQUAL_PANEL_KEYS": "CLOSED",
    "F04_ABNORMAL_STOP": "CLOSED"
  },
  "independent_additional_tests": {
    "F04_backend_verdict": "ABNORMAL_STOP",
    "F04_exit_code": 3,
    "F05_repeated_episode_count": 64,
    "F05_distinct_episode_records": 1,
    "F05_score_run_returns_round_keys": false,
    "F05_gf_green_actual": true,
    "F05_gf_green_expected": false,
    "F05_verdict": "FALSE_ACCEPT_REPRODUCED",
    "F05_scope": "SCORE_RUN_TO_GF_GREEN",
    "new_independent_false_accept_count": 1
  },
  "production_binding": {
    "executor_rebuilds_gf_from_final_runs": true,
    "executor_overwrites_admission_gf_rows": true,
    "actual_round_key_extraction": false,
    "mandatory_frozen_key_validation": false,
    "all_five_panels_key_closure": false
  },
  "launch_orchestration": {
    "abnormal_stop_rejection": "VERIFIED",
    "r1_terminal_wait": "IMPLEMENTED",
    "r1_backend_check": "IMPLEMENTED",
    "existing_record_seed_conflict_check": "IMPLEMENTED",
    "first_freeze_fixed_seed_enforcement": "NOT_IMPLEMENTED",
    "prelaunch_full_identity_check_ctrl": "NOT_IMPLEMENTED",
    "prelaunch_full_identity_check_r1": "NOT_IMPLEMENTED",
    "post_r1_partial_identity_check": "IMPLEMENTED",
    "launcher_dynamic_execution": "NOT_RUN"
  },
  "remediation_disposition": {
    "R3e-01": "CLOSED",
    "R3e-02": "NOT_CLOSED",
    "R3e-03": "NOT_CLOSED",
    "R3e-04": "CLOSED"
  },
  "condition_disposition": {
    "P1-R3-01": "CLOSED",
    "P1-R3-02": "CLOSED",
    "P1-R3-03": "CLOSED",
    "P1-R3-04": "CLOSED",
    "P1-R3-05": "CLOSED",
    "P1-R3-06": "NOT_CLOSED",
    "P1-R3-07": "CLOSED",
    "P1-R3-08": "NOT_CLOSED"
  },
  "cumulative_closed_count": 6,
  "unresolved_original_implementation_conditions": 2,
  "additional_packet_integrity_blockers": 0,
  "open_conditions": [
    "R3f-01_FINAL_ACTUAL_ROUND_KEY_CLOSURE",
    "R3f-02_FIRST_FREEZE_AND_PRELAUNCH_IDENTITY"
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
  "next_gate": "R3f_IMPLEMENTATION_REVIEW",
  "next_review_consumes_round_4": false
}
```

**最终裁决：R3e NEEDS_REVISION，进入 R3f，不进入 R4。**

本轮已经彻底解决此前反复出现的载荷交付、哈希闭包及离线依赖问题。剩余两个整改面的核心非常明确：**不能把64条记录当作64个独立任务，也不能等60分钟训练结束后才检查是否使用了正确的配置。** 两项均应在不可逆资源被消费之前完成验证。