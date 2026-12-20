# DuckBench Sumo · H-E 第4轮独立对抗复审裁决（R4e）

<card gap={3}>
  <row align="center">
    <badge color="danger">NEEDS_REVISION</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R4e</caption>
  </row>
  <title size="xl">SELECTION 评分推导通过，仅剩 ba60 基线身份交叉绑定</title>
  <grid columns={3}>
    <grid-item>
      <caption>登记哈希一致</caption>
      <title size="2xl" color="success">83/83</title>
    </grid-item>
    <grid-item>
      <caption>累计对抗面关闭</caption>
      <title size="2xl">6/7</title>
    </grid-item>
    <grid-item>
      <caption>剩余阻断面</caption>
      <title size="2xl" color="danger">1</title>
    </grid-item>
  </grid>
  <divider/>
  <row>
    <text>P1-R4-04 文件及身份替换</text>
    <spacer/>
    <text color="danger" weight="medium">NOT_CLOSED</text>
  </row>
  <row>
    <text>P1-R4-07 提交授权及选择</text>
    <spacer/>
    <text color="success" weight="medium">CLOSED</text>
  </row>
  <divider/>
  <row>
    <text>R4 对抗门</text>
    <spacer/>
    **NOT_PASSED**
  </row>
  <row>
    <text>R5 授权准入</text>
    <spacer/>
    **PENDING**
  </row>
</card>

本轮已实际读取 ZIP、复算全部登记文件哈希、审查生产验证器及 SELECTION 推导实现，并在独立临时工作树中执行四项针对性生产 CLI 测试。

**P1-R4-07 正式关闭。** R4d 中三个占位字节串即可支撑入选的缺陷已经得到实质整改，当前实现能够从结构化比赛记录重新计算成绩、资格与入选臂。

但在 P1-R4-04 中，我独立复现了一个剩余错误接受：保持已冻结的 h2h 对手、SELECTION 原始评分记录、候选导出及所有既有身份声明不变，仅将 FINAL 的 `baseline_export` 替换为一个无关文件，生产 LOCK 仍然成功。

这属于上一轮 T33d 身份一致性要求的剩余路径，不是新增实验要求。

---

## 一、载荷身份与完整性：PASS

本次裁决绑定实际附件：

```text
SUMO-HE-R4e.zip

SHA-256:
91cd47a8b100e40a492149e8b571da8bc3725e0cffbf3b596f0428ba0dca4c29
```

与送审声明一致。

| 核验项目 | 独立结果 |
|---|---:|
| ZIP 实际成员 | 84 |
| MANIFEST 登记载荷 | 83 |
| MANIFEST 自身 | 1 |
| SHA-256 一致 | 83/83 |
| 哈希不一致 | 0 |
| 缺失载荷 | 0 |
| 未登记额外文件 | 0 |
| 双向集合闭包 | PASS |

### 本轮独立执行范围

| 项目 | 复审情况 |
|---|---|
| ZIP 及 MANIFEST | 独立复算 |
| `selection_derive.py` | 实际源码审查 |
| `final_task_guard.py` | 实际源码审查 |
| R4e battery 与 fixture | 实际源码审查 |
| 合法结构化 SELECTION → LOCK | 独立执行 |
| 删除 opponent_paths | 独立执行 |
| 篡改 R1 入选资格汇总 | 独立执行 |
| 替换 FINAL baseline_export | 独立执行 |
| T33–T34 全部17项 | 提交方报告，未独立全量复跑 |
| R4d 18项及五套件回归 | 提交方报告，未独立全量复跑 |
| 真实生产资产 | 未直接访问 |
| 正式训练、正式模拟、真实提交 | 均为0 |

本轮独立测试复用送审包中的合成 fixture 构建器，使用实际生产 LOCK CLI；没有修改生产验证器，也没有启动训练或使用真实 DuckBench 服务。

---

## 二、七面对抗审查总表

| 原始条件 | R4d | R4e | 裁决依据 |
|---|---|---|---|
| P1-R4-01 记录路径替换 | CLOSED | <text color="success">CLOSED</text> | 保持此前结论 |
| P1-R4-02 一次性训练消费 | CLOSED | <text color="success">CLOSED</text> | 保持此前结论 |
| P1-R4-03 终态证据完整性 | CLOSED | <text color="success">CLOSED</text> | 保持此前结论 |
| P1-R4-04 文件及身份替换 | OPEN | <text color="danger">NOT_CLOSED</text> | FINAL 基线可独立替换 |
| P1-R4-05 FINAL 生命周期 | CLOSED | <text color="success">CLOSED</text> | 保持此前结论 |
| P1-R4-06 原子事务 | CLOSED | <text color="success">CLOSED</text> | 保持此前结论 |
| P1-R4-07 提交授权及选择 | OPEN | <text color="success">CLOSED</text> | 已从实际评分记录推导 |

本轮新增关闭一项，累计6/7。不重新打开 R2 实验合同、R3 实现门和此前已关闭的五个对抗面。

---

## 三、P1-R4-07 — SELECTION 评分结果独立推导

**裁决：CLOSED。**

本轮的 `selection_derive.py` 已经解决上一轮指出的核心证据链断点。

### 3.1 不再只依赖文件哈希

R4d 的问题是两套计算链彼此分离：

```text
评分文件 → 哈希
成绩汇总 → select_arm
```

R4e 已经通过实际结构化评分推导将两者连接起来。

<card gap={2}>
  <title>本轮已建立的 SELECTION 评分证据链</title>
  {#each [{n:"01",a:"实际导出及对手身份",b:"四个 checkpoint、ba60、三面板对手"},{n:"02",a:"结构化比赛记录",b:"132–167 × 双侧，每评分对象72轮"},{n:"03",a:"score_run",b:"重算面板成绩、falls、timeout 等指标"},{n:"04",a:"gate_verdicts",b:"重算各 checkpoint 的 G1–G5"},{n:"05",a:"arm_eligible",b:"final 与 TS-best 双绿资格"},{n:"06",a:"select_arm",b:"按冻结选择规则推导获胜臂"},{n:"07",a:"LOCK 与 SUBMIT 交叉校验",b:"推导结果、汇总、导出身份及冻结摘要"}] as a,i}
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
    {#if i<6}<box padding={{left:"15px"}}><box background="surface-tertiary" height="8px" width="1px"/></box>{/if}
  {/each}
</card>

### 3.2 评分对象覆盖符合已批准合同

按实际源码定义：

| 面板 | 评分对象数 | 每对象轮数 | 合计 |
|---|---:|---:|---:|
| camper | 5 | 72 | 360 |
| hard | 5 | 72 | 360 |
| h2h | 4 | 72 | 288 |
| **总计** | **14** | — | **1,008** |

其中包含四个 checkpoint 的864轮，以及 ba60 在 camper/hard 的144轮对照。

这一数量与此前批准的 SELECTION 及对照预算一致，不增加训练预算，也没有扩大正式池范围。

### 3.3 资格及选择逻辑复用正确

实际代码已执行：

```python
ok, why = arm_eligible(final_v, ts_v)
```

并从 final 实际评分重建：

```python
arms[arm] = dict(
    eligible=bool(ok),
    camper_hp=int(f_camper['hp']),
    hard_hp=int(f_hard['hp']),
    falls_per_round=falls / rounds
)
```

随后：

```python
selected, cands, why = select_arm(arms)
```

这符合此前冻结的纪律：

- 两个 checkpoint 均满足资格，才允许该臂入选。
- 选择排序依据实际 final 成绩。
- 不允许从任一 checkpoint 单独挑选最佳成绩替代部署对象。
- 双臂最终仍平时，不强行选择。
- CTRL 获胜不等同于 raw 机制研究成功。

`selection_arms_match()` 对 eligibility 采用严格布尔类型，对两个 hp 分数采用严格整数类型，对 falls_per_round 采用有限值检查及 `1e-9` 容差。

最后一项并非逐浮点位完全相等，但在当前固定144轮合并分母下，该容差远小于一次摔倒所对应的差异，不构成本轮阻断。

### 3.4 独立动态复现 T34c

我使用实际 fixture 生成一份合法结构化 SELECTION 工作树，保持实际比赛记录不变，仅将汇总中的：

```python
arms['R1']['eligible'] = False
```

生产 LOCK 实际返回：

```text
refuse: selection scoring derivation mismatch:
R1.eligible differs
(derived=True, summary=False) (R4e-02)
```

Exit code = **2**。

对应合法正向基准则返回：

```text
LOCKED R1 5f463f93affbd3ff b2d740389bda7fd1
sel c780c261069013e7
```

Exit code = **0**。

这证明生产入口已经不再信任资格汇总自述，而是以实际评分推导结果作为准入依据。

### 3.5 T34 矩阵处置

| 用例 | 本轮处置 |
|---|---|
| T34a 占位评分文件 | CLOSED |
| T34b 原始成绩与入选臂冲突 | CLOSED |
| T34c 伪造 eligibility | CLOSED，独立动态验证 |
| T34d 缺少必需面板 | CLOSED |
| T34e 合法 R1 入选 | CLOSED |
| T34f 合法 CTRL 入选 | CLOSED |
| T34g 无资格或最终平手 | CLOSED |
| T34h 合法全链 Mock 提交 | CLOSED |

除明确注明的独立动态用例外，以上处置结合生产源码及提交方报告作出，不表示本轮独立重新执行了全部完整链路。

**P1-R4-07 至此正式关闭。** 后续无需再次重写选择评分架构或授权回执框架。

---

## 四、P1-R4-04 — 对手身份来源强制闭包

**裁决：NOT_CLOSED。原始路径省略缺陷已经关闭，剩余一个基线交叉绑定缺陷。**

### 4.1 R4d-T33 原始错误接受已修复

本轮正式 LOCK 的必填名册已经包含：

```python
'opponent_sha256',
'opponent_paths'
```

`verify_opponent_sources()` 对冻结契约、manifest 声明及实际资产来源进行三方核验。

我直接删除整个 `opponent_paths`，保留其他合法输入，生产 CLI 返回：

```text
refuse: manifest missing ['opponent_paths']
```

Exit code = **2**。

这与上一轮同类反例返回 LOCKED 的行为已经不同。

| 身份来源整改 | 处置 |
|---|---|
| 整体省略 opponent_paths | CLOSED |
| 缺失单个面板来源 | CLOSED |
| 仅声明 SHA、没有实际来源 | CLOSED |
| 实际来源与冻结对手契约不一致 | CLOSED |
| SUBMIT 重验真实资产 | 已实现 |
| h2h 对手与 FINAL 基线必须为同一 ba60 | **NOT_CLOSED** |

### 4.2 剩余缺陷：三处 ba60 身份没有形成完整闭包

当前设计中存在三个与 ba60 有关的独立来源。

| 使用位置 | 身份来源 |
|---|---|
| SELECTION 对照 | `ba60.baseline_export` |
| FINAL camper/hard 对照 | `manifest.baseline_export` |
| FINAL h2h 对手 | `opponent_paths.h2h` |

它们均应指向同一个已批准的现役 ba60。

实际 `cmd_lock()` 已执行：

```python
opp_ok, opp_why, opp_facts = (
    verify_opponent_sources(manifest)
)
```

然后另外计算：

```python
base_sha = sha256_full(
    manifest['baseline_export']
)
```

并登记：

```python
t['baseline_sha256'] = base_sha
```

问题是，当前入口能够证明 FINAL 的 `baseline_export` 文件存在、具有可计算的哈希，但没有充分证明它与前两处已经冻结的 ba60 是同一个模型资产。

换句话说，**对手身份来源已经锁定，实际作为 FINAL 对照使用的基线仍可以独立指定。**

### 4.3 独立反例 R4e-T35：仅替换 FINAL baseline_export

我使用与合法正向控制完全相同的合成工作树。

保持以下内容不变：

- 原始冻结对手契约。
- `opponent_paths.h2h`。
- 三个对手 SHA。
- SELECTION 三个结构化评分文件。
- SELECTION 输入名册及其组合摘要。
- SELECTION 结果汇总。
- R1 候选导出。

仅执行：

```python
alt = baseline_path + '.alt'

with open(alt, 'wb') as f:
    f.write(b'unrelated')

manifest['baseline_export'] = alt
```

随后调用未经修改的生产 LOCK CLI。

实际结果如下。

<card gap={3}>
  <title>R4e-T35 · 独立基线替换反例</title>
  <caption>同一 SELECTION、同一候选、同一冻结对手</caption>
  <grid columns={2}>
    <grid-item>
      <box border radius="lg" padding={3} gap={2}>
        <text weight="medium">合法正向控制</text>
        <caption>候选导出 SHA 前缀</caption>
        <text size="sm" tabularNums={true}>5f463f93affbd3ff</text>
        <caption>FINAL 基线 SHA 前缀</caption>
        <text size="sm" color="success" tabularNums={true}>b2d740389bda7fd1</text>
        <caption>SELECTION SHA 前缀</caption>
        <text size="sm" tabularNums={true}>c780c261069013e7</text>
        <divider/>
        <title size="lg" color="success">LOCKED · 0</title>
      </box>
    </grid-item>
    <grid-item>
      <box border radius="lg" padding={3} gap={2}>
        <text weight="medium">替换无关基线</text>
        <caption>候选导出 SHA 前缀</caption>
        <text size="sm" tabularNums={true}>5f463f93affbd3ff</text>
        <caption>FINAL 基线 SHA 前缀</caption>
        <text size="sm" color="danger" tabularNums={true}>c2703a7ddf6c74b3</text>
        <caption>SELECTION SHA 前缀</caption>
        <text size="sm" tabularNums={true}>c780c261069013e7</text>
        <divider/>
        <title size="lg" color="danger">LOCKED · 0</title>
      </box>
    </grid-item>
  </grid>
  <row>
    <text>预期结果</text>
    <spacer/>
    **拒绝，exit 2**
  </row>
  <row>
    <text>实际结果</text>
    <spacer/>
    <text color="danger" weight="medium">错误接受，exit 0</text>
  </row>
  <caption>独立调用生产 LOCK 入口。未继续执行 FINAL 或提交，不将此扩大为已证实的完整提交绕过。</caption>
</card>

替换后的生产 CLI 原始输出：

```text
LOCKED R1 5f463f93affbd3ff c2703a7ddf6c74b3
sel c780c261069013e7
```

这是本轮唯一新增确认的阻断反例。

### 4.4 为什么必须阻断

如果该路径进入正式执行，就可能出现以下情况：

<card gap={2}>
  <svg viewBox="0 0 340 221" width="100%">
    <rect x="83" y="5" width="174" height="35" rx="6" fill="#888888" fillOpacity=".08" stroke="#888888"/>
    <text x="170" y="26" fontSize="12" fontWeight="600" textAnchor="middle" fill="currentColor">已批准的现役 ba60</text>
    <path d="M170 40 V57 H57 V76 M170 57 H283 V76" stroke="#31966C" strokeWidth="1.5" fill="none"/>
    <path d="M170 57 V76" stroke="#D65A51" strokeDasharray="4 3" strokeWidth="1.5"/>
    <circle cx="170" cy="65" r="8" fill="#D65A51"/>
    <path d="M166 61 L174 69 M174 61 L166 69" stroke="white" strokeWidth="1.5"/>
    {#each [{x:3,t:"SELECTION",s:"实际基线 A",c:"#31966C"},{x:116,t:"FINAL 对照",s:"可替换为 B",c:"#D65A51"},{x:229,t:"FINAL h2h",s:"冻结对手 A",c:"#31966C"}] as a}
      <rect x={a.x} y="78" width="108" height="54" rx="6" fill={a.c} fillOpacity=".07" stroke={a.c}/>
      <text x={a.x+54} y="99" fontSize="11" textAnchor="middle" fill="currentColor">{a.t}</text>
      <text x={a.x+54} y="118" fontSize="11" fontWeight="600" textAnchor="middle" fill={a.c}>{a.s}</text>
    {/each}
    <path d="M57 132 V151 H283 V132 M170 132 V162 M166 157 L170 162 L174 157" stroke="#888888" fill="none"/>
    <rect x="31" y="165" width="278" height="46" rx="6" fill="#D65A51" fillOpacity=".07" stroke="#D65A51"/>
    <text x="170" y="184" fontSize="11" fontWeight="600" textAnchor="middle" fill="#D65A51">同一实验可能使用不同的比较基线</text>
    <text x="170" y="201" fontSize="10" textAnchor="middle" fill="currentColor">G-F 相对非退化结论失去统一参照</text>
  </svg>
  <caption>这是已复现 LOCK 缺陷可能造成的后果示意，并非真实比赛结果。</caption>
</card>

此前批准的 G-F 包含候选相对于 ba60 的成绩、跌倒、timeout 及 red_zone 等非退化约束。

如果 FINAL 的 camper/hard 对照不再是 SELECTION 和 h2h 使用的同一 ba60，那么即使320项完整、G-F 重算正确，也不能证明候选相对于当前现役 entry 没有退化。

考虑到真实 entry 替换不可逆，该项不能降级为非阻断建议。

---

## 五、R4f 唯一最低整改：统一 ba60 身份

**只修一个问题，不再扩展审查范围。**

建议建立统一的基线身份验证入口：

```python
verify_baseline_identity(
    manifest,
    selection_inputs_manifest,
    opponents_frozen
)
```

其业务不变量为：

```text
SELECTION ba60
    ==
FINAL camper/hard baseline
    ==
FINAL h2h opponent
    ==
approved frozen ba60
```

但这里需要注意你本轮采用的不同哈希表示。

### 5.1 不要直接比较不同语义的 SHA

你声明的 h2h 使用的是 canonical export directory identity：

```text
SHA256(
    sorted([
        [name, SHA256(file_bytes)],
        ...
    ])
)
```

而当前 `baseline_export` 可能表示单个文件。

因此，不能简单地写成：

```python
sha256_full(baseline_export) == h2h_sha256
```

两者可能属于不同身份表示，即使真实资产相同，摘要也不应天然相等。

### 5.2 推荐最小实现

在冻结契约中登记同一个 ba60 导出的规范目录身份及对应成员身份。

| 身份字段 | 含义 |
|---|---|
| canonical_export_sha256 | 完整 ba60 导出身份 |
| submission_sha256 | submission.json 实际字节哈希 |
| program_sha256 | program.json 实际字节哈希 |
| policy_metadata_sha256 | policy.mlp.json 实际字节哈希 |
| policy_binary_sha256 | policy.mlp.bin 实际字节哈希 |

随后：

- SELECTION 的 ba60 来源必须对应该已冻结导出。
- FINAL 的 baseline_export 必须对应同一个导出或其明确指定的成员。
- h2h 的 canonical identity 必须对应同一个导出。
- LOCK 和 SUBMIT 共用实际来源重算入口。

如果三个路径本来就能统一为同一个 canonical export directory，则直接统一，甚至不需要增加额外的平行身份字段。

**不要求路径字符串相同，要求规范资产身份相同。** 合法的不可变副本可以接受。

---

## 六、R4f 最低验收矩阵

下一轮只新增以下五个定向用例。

| 编号 | 测试内容 | 必须结果 |
|---|---|---|
| T35a | 保持 SELECTION 与 h2h 不变，仅替换 FINAL baseline_export 为无关文件 | LOCK 拒绝 |
| T35b | 保持 FINAL 与 h2h 不变，将 SELECTION ba60 替换为另一导出，并重算相关声明摘要 | LOCK 拒绝 |
| T35c | LOCK 后替换基线实际资产或其受保护成员 | SUBMIT 拒绝 |
| T35d | 三方使用同一冻结 ba60 的合法副本 | LOCK 通过 |
| T35e | 三方统一身份，结构化 SELECTION → FINAL 320项 → 授权 Mock 提交 | 首次恰好1次，重复拒绝 |

T33–T34 保持回归即可。

不要求重新设计训练启动器、attempt 状态机、FINAL 事务、选择评分器和授权回执。

如果 T35 全部通过，且没有直接导致此前关闭条件回退的改动，则可以关闭 R4，进入 R5 最终冻结及执行授权审查。

---

## 七、五轮审查进度与执行权限

<card gap={3}>
  <row align="center">
    <title>R4 对抗门累计关闭进度</title>
    <spacer/>
    <title size="xl">85.7%</title>
  </row>
  <box direction="row" gap={1}>
    {#each [true,true,true,false,true,true,true] as ok,i}
      <box flex={1} align="center" gap={1}>
        <box height={16} width="100%" radius="sm" background={ok?"#31966C":"#D39C38"}/>
        <caption>0{i+1}</caption>
      </box>
    {/each}
  </box>
  {#each [{r:"R4a",n:1},{r:"R4b",n:3},{r:"R4c",n:4},{r:"R4d",n:5},{r:"R4e",n:6}] as a}
    <row align="center">
      <box width="40px"><text size="sm">{a.r}</text></box>
      <box flex={1} height={10} radius="sm" background="surface-tertiary" clip>
        <box width={`${a.n/7*100}%`} height={10} background={a.n===6?"#31966C":"#849DAD"}/>
      </box>
      <text size="sm">{a.n}/7</text>
    </row>
  {/each}
  <divider/>
  {#each [{r:"R1",n:"研究方向与机制",s:"通过",c:"success"},{r:"R2",n:"实验合同及文档冻结",s:"通过",c:"success"},{r:"R3",n:"实现与控制套件",s:"通过",c:"success"},{r:"R4",n:"独立对抗复审",s:"剩余1项",c:"warning"},{r:"R5",n:"最终冻结与执行授权",s:"未准入",c:"secondary"}] as a}
    <row align="center">
      <box width="35px"><text weight="medium" size="sm">{a.r}</text></box>
      <box flex={1}><text size="sm">{a.n}</text></box>
      <text size="sm" color={a.c} weight="medium">{a.s}</text>
    </row>
  {/each}
</card>

R4f 仍属于第4轮，不占用第5轮。

| 操作 | 当前权限 |
|---|---|
| R4f 离线整改及 Mock 测试 | 允许 |
| 已有工件只读身份核验 | 允许 |
| 合成 SELECTION 和 FINAL 记录 | 允许 |
| 新增有梯度 Smoke | 禁止，额度0 |
| CTRL 正式训练60分钟 | 禁止 |
| R1 正式训练60分钟 | 禁止 |
| SELECTION 正式池 | 禁止 |
| FINAL 正式留出池 | 禁止 |
| 真实提交及现役 entry 替换 | 禁止 |

---

## 八、机器可读正式裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R4e",
  "review_round": 4,
  "required_review_rounds": 5,
  "verdict": "NEEDS_REVISION",
  "reviewed_packet": "SUMO-HE-R4e.zip",
  "reviewed_packet_sha256": "91cd47a8b100e40a492149e8b571da8bc3725e0cffbf3b596f0428ba0dca4c29",
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "route": "A2_FIXED_WALL_CLOCK",
  "registered_training_seed": 1201,
  "document_gate": "PASSED",
  "implementation_gate": "PASSED",
  "adversarial_gate": "NOT_PASSED",
  "packet_integrity": {
    "zip_members": 84,
    "manifest_members": 83,
    "registered_sha256_matches": 83,
    "registered_sha256_mismatches": 0,
    "missing_members": 0,
    "extra_payload_members": 0,
    "bidirectional_closure": true,
    "verdict": "PASS"
  },
  "independent_execution": {
    "scope": "TARGETED_PRODUCTION_LOCK_CLI_AND_SOURCE_REVIEW",
    "isolated_temporary_worktree": true,
    "submitted_synthetic_fixture_used": true,
    "production_validator_modified": false,
    "independent_lock_cases": 4,
    "expected_behavior_cases": 3,
    "false_accept_cases": 1,
    "full_r4e_battery_reexecution": false,
    "full_r4d_battery_reexecution": false,
    "full_historical_suite_reexecution": false,
    "live_production_asset_reverification": false,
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
    "P1-R4-07": "CLOSED"
  },
  "selection_derivation_review": {
    "structured_scoring_records": "PASS",
    "required_panel_object_count": 14,
    "rounds_per_panel_object": 72,
    "expected_total_scoring_rounds": 1008,
    "score_run_reused": true,
    "gate_verdicts_reused": true,
    "arm_eligible_reused": true,
    "select_arm_reused": true,
    "tampered_eligibility_independently_rejected": true,
    "tampered_eligibility_actual_exit": 2,
    "verdict": "CLOSED"
  },
  "independent_findings": {
    "POSITIVE_LOCK_CONTROL": {
      "expected_exit": 0,
      "actual_exit": 0,
      "actual_state": "LOCKED",
      "candidate_sha256_prefix": "5f463f93affbd3ff",
      "baseline_sha256_prefix": "b2d740389bda7fd1",
      "selection_sha256_prefix": "c780c261069013e7",
      "verdict": "PASS"
    },
    "T33a": {
      "case": "OPPONENT_SOURCE_MAP_OMITTED",
      "expected_exit": 2,
      "actual_exit": 2,
      "verdict": "PASS"
    },
    "T34c": {
      "case": "SUMMARY_ELIGIBILITY_CONTRADICTS_DERIVED_SCORE",
      "derived_eligible": true,
      "claimed_eligible": false,
      "expected_exit": 2,
      "actual_exit": 2,
      "verdict": "PASS"
    },
    "R4e-T35": {
      "case": "FINAL_BASELINE_EXPORT_INDEPENDENT_SUBSTITUTION",
      "production_lock_cli_executed": true,
      "frozen_opponent_sources_unchanged": true,
      "selection_scoring_inputs_unchanged": true,
      "selection_result_unchanged": true,
      "candidate_export_unchanged": true,
      "replacement_baseline_content": "unrelated",
      "original_baseline_sha256_prefix": "b2d740389bda7fd1",
      "replacement_baseline_sha256_prefix": "c2703a7ddf6c74b3",
      "expected_exit": 2,
      "actual_exit": 0,
      "actual_state": "LOCKED",
      "verdict": "FALSE_ACCEPT_REPRODUCED",
      "full_submit_bypass_demonstrated": false
    }
  },
  "closed_subconditions": [
    "MANDATORY_OPPONENT_PATH_MAP",
    "OPPONENT_FROZEN_CONTRACT_SOURCE_RECOMPUTATION",
    "OPPONENT_SOURCE_REVERIFICATION_AT_SUBMIT",
    "STRUCTURED_SELECTION_SCORE_RECORDS",
    "INDEPENDENT_SELECTION_GATE_DERIVATION",
    "INDEPENDENT_ARM_ELIGIBILITY_DERIVATION",
    "SELECTION_SUMMARY_DERIVATION_CROSS_CHECK"
  ],
  "remaining_blocker": {
    "condition": "P1-R4-04",
    "id": "R4e-T35",
    "description": "FINAL baseline_export can be replaced independently of the frozen h2h opponent and SELECTION ba60 baseline",
    "required_invariant": "SELECTION_BASELINE_IDENTITY == FINAL_BASELINE_IDENTITY == H2H_OPPONENT_IDENTITY == APPROVED_BA60_CANONICAL_IDENTITY"
  },
  "passed_adversarial_surface_count": 6,
  "unresolved_adversarial_surface_count": 1,
  "newly_closed_conditions": [
    "P1-R4-07"
  ],
  "open_conditions": [
    "P1-R4-04"
  ],
  "required_remediation_groups": [
    "R4f-01_UNIFIED_BA60_BASELINE_IDENTITY_CROSS_BINDING"
  ],
  "required_additional_tests": [
    "T35a",
    "T35b",
    "T35c",
    "T35d",
    "T35e"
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
  "next_gate": "R4f_ADVERSARIAL_REVIEW",
  "next_review_consumes_round_5": false
}
```

**最终裁决：R4e NEEDS_REVISION。P1-R4-07 正式关闭，累计6/7通过，仅剩 P1-R4-04，进入 R4f。**

下一轮只需要证明一件事：SELECTION 用来比较的 ba60、FINAL 用来比较的 ba60，以及 h2h 实际面对的 ba60，确实是同一个已批准的现役模型。其余已经通过的机制保持冻结。