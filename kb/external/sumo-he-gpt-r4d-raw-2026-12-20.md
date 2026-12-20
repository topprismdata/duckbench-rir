# DuckBench Sumo · H-E 第 4 轮独立对抗复审裁决（R4d）

<card gap={3}>
  <row align="center">
    <badge color="danger">NEEDS_REVISION</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R4d</caption>
  </row>
  <title size="xl">FINAL 正向生命周期通过，剩余两项身份与评分来源阻断</title>
  <grid columns={3}>
    <grid-item>
      <caption>登记哈希一致</caption>
      <title size="2xl" color="success">74/74</title>
    </grid-item>
    <grid-item>
      <caption>定向矩阵复测</caption>
      <title size="2xl" color="success">18/18</title>
    </grid-item>
    <grid-item>
      <caption>累计对抗面关闭</caption>
      <title size="2xl">5/7</title>
    </grid-item>
  </grid>
  <divider/>
  <row>
    <text>P1-R4-04 文件及身份替换</text>
    <spacer/>
    <text color="danger" weight="medium">NOT_CLOSED</text>
  </row>
  <row>
    <text>P1-R4-05 FINAL 生命周期</text>
    <spacer/>
    <text color="success" weight="medium">CLOSED</text>
  </row>
  <row>
    <text>P1-R4-07 提交授权及选择</text>
    <spacer/>
    <text color="danger" weight="medium">NOT_CLOSED</text>
  </row>
  <divider/>
  <row>
    <text>R5 授权准入</text>
    <spacer/>
    **PENDING**
  </row>
</card>

本轮已实际读取 ZIP、独立复算完整载荷、审查生产验证器及测试源码，并在隔离环境中复跑定向验收矩阵。

**R4c 最关键的 FINAL 时序冲突已经解决。** 从五份结果均不存在开始，到 LOCK、BEGIN、320项登记、G-F 重算、TERMINAL PASS、Mock 提交一次及重复提交拒绝，正向链路已经成立。

但是，本轮独立追加测试发现：删除 `opponent_paths` 并将 camper 哈希改成任意规范的64位字符串，实际 LOCK 仍然成功。另外，SELECTION 的三份所谓评分输入，在送审正向测试中实际上只是三个不包含比赛成绩的占位字节串，仍可完成选择、FINAL 及 Mock 提交。

因此，本轮关闭 P1-R4-05，保留 P1-R4-04、07。无需重写 FINAL 状态机，也不重新打开已经批准的实验合同。

---

## 一、载荷身份与完整性：PASS

实际附件：

```text
SUMO-HE-R4d.zip

SHA-256:
e1e2482caf998f39177b02e1b3f55715e55b0e362874d94c5090f45dc65682f6
```

与送审声明完全一致。

| 核验项目 | 独立结果 |
|---|---:|
| ZIP 实际成员 | 75 |
| ZIP 唯一成员 | 75 |
| MANIFEST 登记载荷 | 74 |
| MANIFEST 自身 | 1 |
| SHA-256 一致 | 74/74 |
| 哈希不一致 | 0 |
| 缺失文件 | 0 |
| 多余文件 | 0 |
| 双向集合闭包 | PASS |

### 本轮独立执行范围

我提取了实际 `evidence/r4d_battery.py.txt`，结合包内生产脚本和 `r4c_fixture.py` 执行测试。

原始 battery 为每个 complete-entry 启动独立 Python 进程，运行时间较长，在等待超时后终止了该次执行。随后仅对测试驱动中的320次登记循环进行加速，改为同一隔离进程内逐项调用原始 `cmd_complete_entry()`，不修改生产验证逻辑。

其余 LOCK、BEGIN、TERMINAL、授权检查和 Mock 提交等测试继续使用原测试驱动。

实际复跑结果：

```text
total=18 passed=18 failed=0
```

| 执行项目 | 本轮独立结果 |
|---|---|
| R4d 定向验收矩阵 | 18/18 PASS（加速驱动） |
| 原样320次独立 CLI 子进程调用 | 未完整跑完 |
| FINAL 生产登记函数 | 实际执行 |
| FINAL 正向时序链 | PASS |
| 非 dry Mock 提交 | PASS |
| 全部历史五套件 | 未独立全量复跑 |
| 真实训练 | 0 |
| 正式池模拟 | 0 |
| 真实提交 | 0 |

因此，18/18 是本轮实际执行成绩，但不扩大解释为对全部 CLI 进程级互斥与历史回归的重新证明。

---

## 二、七面对抗审查总表

| 条件 | R4c | R4d | 核心依据 |
|---|---|---|---|
| P1-R4-01 记录路径替换 | CLOSED | <text color="success">CLOSED</text> | 保持此前结论 |
| P1-R4-02 一次性训练消费 | CLOSED | <text color="success">CLOSED</text> | 保持此前结论 |
| P1-R4-03 终态证据完整性 | CLOSED | <text color="success">CLOSED</text> | 保持此前结论 |
| P1-R4-04 文件及身份替换 | OPEN | <text color="danger">NOT_CLOSED</text> | 对手资产路径可整体省略 |
| P1-R4-05 FINAL 生命周期 | OPEN | <text color="success">CLOSED</text> | 正式顺序 Mock 全链通过 |
| P1-R4-06 原子事务 | CLOSED | <text color="success">CLOSED</text> | 保持此前结论 |
| P1-R4-07 提交授权及选择 | OPEN | <text color="danger">NOT_CLOSED</text> | SELECTION 原始评分语义未闭合 |

本轮新增关闭一项，不新增原始 P1 编号。

---

## 三、P1-R4-04 — 身份哈希严格存在性

**裁决：NOT_CLOSED，原始 T29a/b/c 整改通过，存在一个同类剩余绕过。**

### 3.1 已经完成的整改

本轮统一 `is_sha256()` 与 `_sha_identity()` 的方向正确。

实际实施的严格格式、双方存在性和等值检查，已经消除上一轮的 `None == None` 问题。

| 检查项 | R4d 结论 |
|---|---|
| manifest 缺少 opponent_sha256 | PASS |
| opponent SHA 为空字符串 | PASS |
| opponent SHA 为非法字符串 | PASS |
| 已提供对手资产路径但文件被替换 | PASS |
| 结果侧 opponent SHA 不一致 | PASS |
| seed、swapped 严格类型 | 已加强 |
| fell_count 非负严格整数 | 已加强 |
| ordinal 唯一及完整集合 | 已加强 |
| end.t 有限非负数值 | 已加强 |

这些整改可以保留，不要求重写现有结果校验函数。

### 3.2 独立反例 R4d-T33：删除对手资产名册后仍然 LOCK 成功

实际 `final_task_guard.py` 中，LOCK 必填字段包含：

```python
'selection_result',
'selection_inputs_manifest',
'opponent_sha256'
```

但是没有强制要求：

```python
'opponent_paths'
```

后续资产重算采用：

```python
opaths = manifest.get('opponent_paths') or {}
```

因此，提交方可以保留完整、格式正确的三个哈希，却不提供任何能够重算它们的资产路径。

### 3.3 独立动态执行结果

我直接复用本轮 battery 中的 `build_static()` 生成合法工作树，在实际 LOCK 前仅做两处变更：

```python
del manifest['opponent_paths']

manifest['opponent_sha256']['camper'] = 'a' * 64
```

其他输入保持合法，未修改生产验证器。

调用实际 CLI：

```bash
python final_task_guard.py lock --manifest manifest.json
```

实际返回：

```text
LOCKED R1 5f463f93affbd3ff b2d740389bda7fd1
sel 4870185f55cd3e9e
```

Exit code = **0**。

<card gap={3}>
  <title>R4d-T33 · 对手资产身份缺失反例</title>
  <row align="center">
    <text>对手哈希字段</text>
    <spacer/>
    <text color="success">格式合法</text>
  </row>
  <row align="center">
    <text>camper 声明哈希</text>
    <spacer/>
    <text weight="medium">a × 64</text>
  </row>
  <row align="center">
    <text>opponent_paths</text>
    <spacer/>
    <text color="danger">整体删除</text>
  </row>
  <row align="center">
    <text>实际资产交叉验证</text>
    <spacer/>
    <text color="danger">未强制执行</text>
  </row>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>合同预期</caption>
      <title size="xl">拒绝 LOCK</title>
    </grid-item>
    <grid-item>
      <caption>独立实际结果</caption>
      <title size="xl" color="danger">LOCKED</title>
    </grid-item>
  </grid>
  <caption>直接使用生产 LOCK 入口，未执行真实比赛和提交。</caption>
</card>

这个反例证明当前验证器已经保证了哈希声明的格式正确，但仍然没有保证声明一定来自真实对手资产。

它不是新的科研要求，而是 T29c 原有“实际对手资产重算”要求的剩余路径。

### 3.4 最低整改

不要再将对手资产身份来源设计为可选。

对于本地实际资产：

```python
if not isinstance(opponent_paths, dict):
    refuse('opponent identity sources missing')

if set(opponent_paths) != {
    'camper', 'hard', 'h2h'
}:
    refuse('opponent identity sources incomplete')
```

然后逐项检查来源存在、身份格式及实际重算值。

正式三类对手应遵循各自语义：

| 对手 | 必须绑定的身份 |
|---|---|
| camper | R2 已冻结 camper 实际资产 |
| hard | 冻结 house:hard 实现及版本身份 |
| h2h | 本次锁定的 ba60 基线导出 |

特别是 h2h，不应只证明某个文件的哈希与某个声明相同，还应证明其对应的是本次已经冻结的 ba60。

对于没有独立导出文件的 house:hard，允许使用明确的规范身份描述及其来源摘要，不强制虚构资产文件。

同时，当前 `submit_allowed()` 对静态对手哈希主要进行格式检查，应补充实际对手来源的重新核验，防止 LOCK 后资产变化。

---

## 四、P1-R4-05 — FINAL 生命周期正式关闭

**裁决：CLOSED。**

这是本轮最重要的实质性进展。

R4c 中的错误是 LOCK 阶段对尚未产生的比赛结果进行哈希冻结，导致合法执行完成后，新产生的结果与预冻结值发生冲突。

本轮已经拆分为静态身份、输出计划和实际登记结果三个层次。

### 4.1 当前冻结时序

<card gap={2}>
  <title>独立复测通过的 FINAL 生命周期</title>
  {#each [{n:"01",a:"UNOPENED",b:"五份计划输出均不存在"},{n:"02",a:"LOCKED",b:"锁定静态输入及结果路径计划"},{n:"03",a:"RUNNING",b:"首次开启模拟执行实例"},{n:"04",a:"生成比赛结果",b:"BEGIN 后产生五份合成比赛文件"},{n:"05",a:"完成任务登记",b:"320 个冻结任务键全部登记"},{n:"06",a:"TERMINAL PASS",b:"重建五面板评分并重算 G-F"},{n:"07",a:"授权及 Mock 提交",b:"首次调用成功，重复调用拒绝"}] as a,i}
    <row align="center" gap={3}>
      <box background="surface-secondary" radius="full" size="32px" align="center" justify="center">
        <text weight="medium" size="sm">{a.n}</text>
      </box>
      <box flex={1} gap={0}>
        <text weight="medium" size="sm">{a.a}</text>
        <caption>{a.b}</caption>
      </box>
      <icon name="check-circle" color="success" size="lg"/>
    </row>
    {#if i<6}<box padding={{left:"15px"}}><box background="surface-tertiary" height="9px" width="1px"/></box>{/if}
  {/each}
</card>

### 4.2 独立复测情况

| T30 验收项 | 实际结果 |
|---|---|
| 五份 FINAL 输出在 LOCK 前不存在 | PASS |
| LOCK 允许静态输入与未来输出计划 | PASS |
| BEGIN 成功 | PASS |
| BEGIN 后生成新结果 | PASS |
| 320项登记完成 | PASS |
| G-F 独立重算形成 PASS | PASS |
| terminal_based_on.gf_green | true |
| 授权 dry-run | PASS |
| 非 dry Mock 首次提交 | 1次 |
| 再次提交 | 拒绝 |
| 已有未登记 FINAL 输出 | 拒绝 |
| 已完成结果登记后替换文件 | 拒绝 |

其中，320项登记采用实际生产函数的进程内顺序调用，其余环节沿用送审测试中的子进程执行方式。

### 4.3 原始整改条件累计状态

| 历史反例 | 当前处置 |
|---|---|
| RUNNING 零任务直接 PASS | CLOSED |
| 319项完成请求 PASS | CLOSED |
| 非冻结任务键登记 | CLOSED |
| 同一任务重复完成 | CLOSED |
| 仅 seed/swapped 空壳结果 | CLOSED |
| completed 与 result_files 不完整 | CLOSED |
| 结果被替换后仍请求通过 | CLOSED |
| G-F 未通过时声明 PASS | CLOSED |
| LOCK 前冻结不存在的比赛输出 | CLOSED |

上述历史项目并非本轮逐个重新动态执行，而是依据此前关闭记录、当前共享验证器及本轮时序复测综合裁决。

**至此，不再要求重构 FINAL 主状态机。**

P1-R4-04 的静态对手身份和 P1-R4-07 的 SELECTION 来源问题，继续由各自条件承担，不重复计入 P1-R4-05。

---

## 五、P1-R4-07 — SELECTION 评分来源及授权回执

**裁决：NOT_CLOSED。授权回执整改认可，剩余阻断集中于 SELECTION 实际评分来源。**

### 5.1 R5 授权回执整改正式认可

本轮已经从两个布尔字段及哈希字符串匹配，推进到独立回执原始字节重算及授权范围交叉核验。

独立复跑结果：

| 授权反例 | 结果 |
|---|---|
| T32a 同一空字符串 | 拒绝 |
| T32a-b 同一非法64位字符串 | 拒绝 |
| T32a-b 同一非哈希字符串 | 拒绝 |
| T32b 回执只授权 CTRL，grant 扩权 | 拒绝 |
| T32c 完整授权回执 | Mock 首次提交成功 |
| T32c 再次提交 | 拒绝 |

实际 T32c 输出：

```text
r1=0 n1=1 r2=1 n2=1
```

这已经满足本轮约定的本地无签名授权边界。

不要求引入新的密码学签名系统，不要求提前取得真实 R5 授权，也不要求增加第六轮 Owner 审批。

**R4d-03 中的授权回执来源子项予以关闭。**

但必须保留一项范围限制：验证器证明的是受信任本地锚、回执字节和授权字段之间的一致性，而不是外部不可伪造的数字签名。

### 5.2 SELECTION 文件字节重算已经有效

本轮已实现对八项输入计算真实文件 SHA，并对规范化的 `(role, sha256)` 集合形成组合摘要。

原始反例的整改结果：

| 测试 | 裁决 |
|---|---|
| T31a 虚构组合摘要 | PASS |
| T31b 获胜导出身份不匹配 | PASS |
| T31c LOCK 后替换评分输入文件 | PASS |

这里已经解决文件字节替换问题。

但是，**对评分文件进行哈希不等于从评分文件推导选择结果。**

### 5.3 R4d-T34：三份占位字节串仍能支持完整正向选择

这是本轮送审测试原件中可以直接确认的问题。

实际 `scripts/r4c_fixture.py` 中：

```python
for panel in ('camper', 'hard', 'h2h'):
    add(
        f'{panel}.scoring_record',
        f'{panel}-scoring-record'.encode()
    )
```

这意味着三份命名为 scoring_record 的文件，实际内容为：

| 角色 | 文件实际内容 | 包含比赛成绩 |
|---|---|---|
| camper.scoring_record | `camper-scoring-record` | 否 |
| hard.scoring_record | `hard-scoring-record` | 否 |
| h2h.scoring_record | `h2h-scoring-record` | 否 |

这三个文件没有任何候选成绩、seed、side、winner、falls 或 timeout 信息。

与此同时，测试使用：

```python
sel = write_selection_result(
    os.path.join(sb, 'selection_result.json'),
    arm='R1'
)
```

单独生成 selection_result 汇总。

而本轮使用这套原始 fixture 的加速矩阵正向链实际通过，包括：

```text
LOCK
BEGIN
320 complete-entry
TERMINAL PASS
submit dry-run
Mock submit once
```

因此可以确认：**生产准入流程能够接受完全不包含实际评分内容的 SELECTION 输入文件。**

这不是推测；它是本轮正向用例本身已经展示的接受行为。

需要限定的是，这是合成环境下的选择依据不足，不是伪造真实 Owner 授权或真实提交成功。

### 5.4 当前证据链断点

<card gap={2}>
  <title>当前 SELECTION 验证关系</title>
  <svg viewBox="0 0 340 232" width="100%">
    <rect x="5" y="6" width="151" height="48" rx="6" fill="#888888" fillOpacity=".08" stroke="#888888"/>
    <text x="80.5" y="25" fontSize="11" textAnchor="middle" fill="currentColor">三份 scoring_record</text>
    <text x="80.5" y="41" fontSize="10" textAnchor="middle" fill="currentColor">可以是占位字节串</text>
    <rect x="184" y="6" width="151" height="48" rx="6" fill="#888888" fillOpacity=".08" stroke="#888888"/>
    <text x="259.5" y="25" fontSize="11" textAnchor="middle" fill="currentColor">selection_result</text>
    <text x="259.5" y="41" fontSize="10" textAnchor="middle" fill="currentColor">独立生成的成绩汇总</text>
    <path d="M80 54 V81 M76 76 L80 81 L84 76 M260 54 V81 M256 76 L260 81 L264 76" fill="none" stroke="#888888"/>
    <rect x="5" y="84" width="151" height="38" rx="5" fill="#31966C" fillOpacity=".08" stroke="#31966C"/>
    <text x="80" y="100" fontSize="11" textAnchor="middle" fill="currentColor">输入哈希重算</text>
    <text x="80" y="114" fontSize="10" textAnchor="middle" fill="#31966C">PASS</text>
    <rect x="184" y="84" width="151" height="38" rx="5" fill="#31966C" fillOpacity=".08" stroke="#31966C"/>
    <text x="260" y="100" fontSize="11" textAnchor="middle" fill="currentColor">select_arm 重算</text>
    <text x="260" y="114" fontSize="10" textAnchor="middle" fill="#31966C">PASS</text>
    <path d="M80 122 V144 H260 V122" stroke="#D65A51" strokeWidth="1.5" strokeDasharray="4 3" fill="none"/>
    <circle cx="170" cy="144" r="9" fill="#D65A51"/>
    <path d="M166 140 L174 148 M174 140 L166 148" stroke="white" strokeWidth="1.6"/>
    <text x="170" y="169" fontSize="11" textAnchor="middle" fill="#D65A51">缺少实际成绩 → 汇总的重算关系</text>
    <path d="M170 177 V190 M166 185 L170 190 L174 185" fill="none" stroke="#888888"/>
    <rect x="62" y="193" width="216" height="32" rx="6" fill="#D65A51" fillOpacity=".08" stroke="#D65A51"/>
    <text x="170" y="213" fontSize="11" textAnchor="middle" fill="currentColor">仍然能够进入 FINAL</text>
  </svg>
</card>

现在实际上存在两条相互独立的正确计算链：

```text
评分输入文件 → SHA-256 → 组合摘要
```

以及：

```text
selection_result.arms → select_arm → selected_arm
```

缺少的是中间最关键的一环：

```text
评分输入文件
    ↓
重新计算各 checkpoint 的成绩和资格
    ↓
与 selection_result.arms 核对
```

没有这一步，即使实际比赛数据得到的是 CTRL 胜出，也不能仅凭当前文件哈希检查证明汇总中的 R1 胜出是正确的。

### 5.5 最低整改

不要重新设计 SELECTION 合同，也不要重新发明一套评分器。

复用已经通过 R3 的 `score_panel.py` 和 `arm_admission.py`，增加统一的权威评分推导入口，例如：

```python
derived = derive_selection_from_records(
    selection_inputs_manifest,
    frozen_selection_registry,
    gate_contract,
)

if derived["arms"] != selection_result["arms"]:
    refuse("selection scoring derivation mismatch")

selected = select_arm(derived["arms"])
```

该入口需要覆盖已经冻结的选择关系：

| 评分对象 | 必需证据 |
|---|---|
| CTRL.final | 实际 camper、hard、h2h 面板 |
| CTRL.TS-best | 实际 camper、hard、h2h 面板 |
| R1.final | 实际 camper、hard、h2h 面板 |
| R1.TS-best | 实际 camper、hard、h2h 面板 |
| ba60 | 同批对照成绩及实际导出身份 |
| 入选臂 | 按已冻结资格与平局规则推导 |

依然允许使用三个物理聚合评分文件，不要求强制拆成几十份独立文件。关键是文件内部必须提供能够独立重算各对象成绩的真实结构化记录。

不要求重新消费 SELECTION 正式池，本轮全部使用符合合同的合成比赛记录即可。

---

## 六、R4d 各整改组最终处置

| 整改组 | 子项 | 裁决 |
|---|---|---|
| R4d-01 | 双端 SHA 严格存在与格式 | CLOSED |
| R4d-01 | 已提供资产时进行实物重算 | CLOSED |
| R4d-01 | 对手身份来源不可省略 | NOT_CLOSED |
| R4d-02 | 静态输入与动态输出分离 | CLOSED |
| R4d-02 | 五结果不存在时 LOCK | CLOSED |
| R4d-02 | 首次登记冻结结果字节 | CLOSED |
| R4d-02 | 320项完成与 G-F 推导 | CLOSED |
| R4d-03 | SELECTION 输入字节组合摘要 | CLOSED |
| R4d-03 | 获胜导出与实际文件相等 | CLOSED |
| R4d-03 | SELECTION 实际成绩推导 | NOT_CLOSED |
| R4d-03 | 授权回执原始字节与授权内容 | CLOSED |
| R4d-03 | 一次性 Mock 提交 | CLOSED |

因此，剩余不是三个大组重写，而是两个具体的证据断点。

---

## 七、R4e 最低整改清单

下一轮限定为两项，不增加新的科研假设、实验臂、预算、门禁阈值或审查轮次。

<card gap={3}>
  <row align="start">
    <box background="surface-secondary" radius="lg" size="36px" align="center" justify="center">
      <icon name="fingerprint" size="lg"/>
    </box>
    <box flex={1} gap={1}>
      **R4e-01 对手身份来源强制闭包**

      <caption>P1-R4-04</caption>
      <text size="sm">禁止省略实际身份来源；LOCK 与 SUBMIT 均核验来源，camper、house:hard、ba60 与冻结身份严格对应。</text>
    </box>
  </row>
  <divider/>
  <row align="start">
    <box background="surface-secondary" radius="lg" size="36px" align="center" justify="center">
      <icon name="calculator" size="lg"/>
    </box>
    <box flex={1} gap={1}>
      **R4e-02 SELECTION 评分结果独立推导**

      <caption>P1-R4-07</caption>
      <text size="sm">从结构化原始比赛记录重新计算各 checkpoint 的资格和成绩，验证实际获胜臂与待部署导出身份。</text>
    </box>
  </row>
</card>

### 最低新增验收矩阵

| 编号 | 对抗用例 | 必须结果 |
|---|---|---|
| T33a | 删除整个 opponent_paths，保留合法格式 SHA | LOCK 拒绝 |
| T33b | 三个对手缺少任一必需身份来源 | LOCK 拒绝 |
| T33c | LOCK 后替换实际 camper 资产 | 拒绝 |
| T33d | h2h 对手文件合法，但不是锁定 ba60 | 拒绝 |
| T34a | 三份 scoring_record 仍使用当前占位字节串 | 拒绝 |
| T34b | 实际评分记录推导 CTRL 胜，汇总声明 R1 胜 | 拒绝 |
| T34c | 仅篡改某一 checkpoint 的资格汇总，同时合法重算文件 SHA | 拒绝 |
| T34d | 实际评分记录缺少一个必需面板 | 拒绝 |
| T34e | 合法合成 SELECTION 全链选择 R1 | 正向通过 |
| T34f | 合法合成 SELECTION 全链选择 CTRL | 正向通过 |
| T34g | 双臂均不合格或按合同最终仍平 | 不得进入 FINAL |
| T34h | 合法选择、真实时序 FINAL、完整 Mock 授权 | Mock 提交恰好一次 |

T29–T32 保持回归。

不再要求对已经关闭的训练 attempt、FINAL 文件事务、授权回执原件及输出时序进行架构调整。

---

## 八、五轮审查进度与当前权限

<card gap={3}>
  <row align="center">
    <title>R4 对抗门累计关闭进度</title>
    <spacer/>
    <title size="xl">71.4%</title>
  </row>
  <box direction="row" gap={1}>
    {#each [true,true,true,false,true,true,false] as ok,i}
      <box flex={1} align="center" gap={1}>
        <box height={16} width="100%" radius="sm" background={ok?"#31966C":"#D39C38"}/>
        <caption>0{i+1}</caption>
      </box>
    {/each}
  </box>
  {#each [{r:"R4a",n:1},{r:"R4b",n:3},{r:"R4c",n:4},{r:"R4d",n:5}] as a}
    <row align="center">
      <box width="40px"><text size="sm">{a.r}</text></box>
      <box flex={1} height={10} radius="sm" background="surface-tertiary" clip>
        <box width={`${a.n/7*100}%`} height={10} background={a.n===5?"#31966C":"#849DAD"}/>
      </box>
      <text size="sm">{a.n}/7</text>
    </row>
  {/each}
  <divider/>
  {#each [{r:"R1",n:"研究方向与机制",s:"通过",c:"success"},{r:"R2",n:"实验合同及文档冻结",s:"通过",c:"success"},{r:"R3",n:"实现与控制套件",s:"通过",c:"success"},{r:"R4",n:"独立对抗复审",s:"剩余2项",c:"warning"},{r:"R5",n:"最终冻结与执行授权",s:"未准入",c:"secondary"}] as a}
    <row align="center">
      <box width="35px"><text weight="medium" size="sm">{a.r}</text></box>
      <box flex={1}><text size="sm">{a.n}</text></box>
      <text size="sm" color={a.c} weight="medium">{a.s}</text>
    </row>
  {/each}
</card>

R4e 仍属于第4轮，不占用第5轮。

| 操作 | 当前权限 |
|---|---|
| R4e 离线整改及 Mock 测试 | 允许 |
| 已有工件只读核验 | 允许 |
| 合成 SELECTION、FINAL 记录 | 允许 |
| 新增有梯度 Smoke | 禁止，额度0 |
| CTRL 正式训练60分钟 | 禁止 |
| R1 正式训练60分钟 | 禁止 |
| SELECTION 正式池 | 禁止 |
| FINAL 正式留出池 | 禁止 |
| 真实提交及现役 entry 替换 | 禁止 |

---

## 九、机器可读正式裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R4d",
  "review_round": 4,
  "required_review_rounds": 5,
  "verdict": "NEEDS_REVISION",
  "reviewed_packet": "SUMO-HE-R4d.zip",
  "reviewed_packet_sha256": "e1e2482caf998f39177b02e1b3f55715e55b0e362874d94c5090f45dc65682f6",
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "route": "A2_FIXED_WALL_CLOCK",
  "registered_training_seed": 1201,
  "document_gate": "PASSED",
  "implementation_gate": "PASSED",
  "adversarial_gate": "NOT_PASSED",
  "packet_integrity": {
    "zip_members": 75,
    "unique_zip_members": 75,
    "manifest_members": 74,
    "registered_sha256_matches": 74,
    "registered_sha256_mismatches": 0,
    "missing_members": 0,
    "extra_payload_members": 0,
    "bidirectional_closure": true,
    "verdict": "PASS"
  },
  "independent_execution": {
    "scope": "TARGETED_ADVERSARIAL_AND_POSITIVE_CHAIN_REVIEW",
    "isolated_temporary_worktree": true,
    "r4d_matrix_cases": 18,
    "r4d_matrix_passed": 18,
    "r4d_matrix_failed": 0,
    "execution_mode": "ACCELERATED_PRODUCTION_FUNCTION_DRIVER",
    "original_320_subprocess_driver_completed": false,
    "complete_entry_direct_production_function_calls": true,
    "production_validator_modified": false,
    "full_historical_suite_reexecution": false,
    "mock_submission_executed": true,
    "real_training_calls": 0,
    "formal_simulation_calls": 0,
    "real_submission_calls": 0
  },
  "condition_disposition": {
    "P1-R4-01": "CLOSED",
    "P1-R4-02": "CLOSED",
    "P1-R4-03": "CLOSED",
    "P1-R4-04": "NOT_CLOSED",
    "P1-R4-05": "CLOSED",
    "P1-R4-06": "CLOSED",
    "P1-R4-07": "NOT_CLOSED"
  },
  "final_lifecycle_review": {
    "outputs_absent_before_lock": true,
    "lock_with_future_outputs": "PASS",
    "begin": "PASS",
    "outputs_generated_after_begin": true,
    "registered_task_count": 320,
    "derived_gf_terminal": "PASS",
    "authorized_mock_dry_run": "PASS",
    "first_mock_submission_count": 1,
    "repeat_mock_submission_refused": true,
    "mock_submission_count_after_repeat": 1,
    "verdict": "CLOSED"
  },
  "independent_findings": {
    "R4d-T33": {
      "case": "OPPONENT_SOURCE_MAP_OMITTED_WITH_SYNTACTICALLY_VALID_FAKE_HASH",
      "production_lock_cli_executed": true,
      "opponent_paths_present": false,
      "camper_sha256_replaced": true,
      "expected_exit": 2,
      "actual_exit": 0,
      "actual_state": "LOCKED",
      "verdict": "FALSE_ACCEPT_REPRODUCED"
    },
    "R4d-T34": {
      "case": "SELECTION_SCORING_RECORDS_CONTAIN_PLACEHOLDER_BYTES_ONLY",
      "source": "SUBMITTED_R4D_POSITIVE_FIXTURE",
      "scoring_record_file_count": 3,
      "actual_selection_match_records_in_scoring_files": 0,
      "selection_summary_generated_separately": true,
      "positive_mock_chain_accepted": true,
      "independent_accelerated_reexecution": true,
      "verdict": "SCORING_DERIVATION_GAP_CONFIRMED"
    }
  },
  "closed_subconditions": [
    "STRICT_SHA256_EXISTENCE_AND_FORMAT",
    "PROVIDED_OPPONENT_ASSET_HASH_RECOMPUTATION",
    "FINAL_STATIC_INPUT_AND_DYNAMIC_OUTPUT_SEPARATION",
    "FINAL_TRUE_ORDER_POSITIVE_CHAIN",
    "SELECTION_INPUT_BYTE_HASH_RECOMPUTATION",
    "SELECTED_FINAL_EXPORT_FILE_IDENTITY",
    "R5_RECEIPT_RAW_BYTE_HASH_VERIFICATION",
    "R5_RECEIPT_AUTHORIZATION_SCOPE_BINDING",
    "ONE_TIME_MOCK_SUBMISSION"
  ],
  "source_confirmed_remaining_gaps": [
    "OPPONENT_ASSET_SOURCE_MAP_OPTIONAL_AT_LOCK",
    "OPPONENT_SOURCE_IDENTITY_NOT_FULLY_RECOMPUTED_AT_SUBMIT",
    "SELECTION_SCORING_RECORD_SEMANTICS_NOT_INDEPENDENTLY_DERIVED",
    "SELECTION_SUMMARY_NOT_CROSS_CHECKED_AGAINST_RAW_SCORE_RECORDS"
  ],
  "authorization_trust_boundary": "LOCAL_UNSIGNED_OWNER_ANCHOR",
  "passed_adversarial_surface_count": 5,
  "unresolved_adversarial_surface_count": 2,
  "newly_closed_conditions": [
    "P1-R4-05"
  ],
  "open_conditions": [
    "P1-R4-04",
    "P1-R4-07"
  ],
  "required_remediation_groups": [
    "R4e-01_MANDATORY_OPPONENT_IDENTITY_SOURCE_CLOSURE",
    "R4e-02_INDEPENDENT_SELECTION_SCORE_DERIVATION"
  ],
  "required_additional_tests": [
    "T33a",
    "T33b",
    "T33c",
    "T33d",
    "T34a",
    "T34b",
    "T34c",
    "T34d",
    "T34e",
    "T34f",
    "T34g",
    "T34h"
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
  "next_gate": "R4e_ADVERSARIAL_REVIEW",
  "next_review_consumes_round_5": false
}
```

**最终裁决：R4d NEEDS_REVISION。P1-R4-05 正式关闭，累计5/7通过，进入 R4e，不进入 R5。**

下一轮只需集中解决两个问题：对手身份必须来自实际冻结来源，入选成绩必须来自实际评分记录。不要再调整已经通过的训练消费机制、FINAL 生命周期、原子事务和授权回执框架。只要这两项完成闭包且既有正向链不回退，即可进入 R5 最终冻结与执行授权审查。