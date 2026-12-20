# DuckBench Sumo · H-E 第4轮独立对抗复审裁决（R4f）

<card gap={3}>
  <row align="center">
    <badge color="danger">NEEDS_REVISION</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R4f</caption>
  </row>
  <title size="xl">三方身份交叉绑定已实现，但规范摘要可被单文件冒充</title>
  <grid columns={3}>
    <grid-item>
      <caption>登记哈希一致</caption>
      <title size="2xl" color="success">89/89</title>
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

本轮实际读取了 R4f ZIP，复算全部登记文件哈希、冻结 ba60 规范摘要，审查统一基线验证入口，并针对实际生产函数追加了一个独立动态反例。

**上一轮 R4e-T35 的普通无关文件替换缺陷已经修复。** 三处基线身份现在确实都与冻结 canonical identity 比较，LOCK 和 SUBMIT 也已经共用验证入口。

但本轮发现一个更具体的实现缺陷：规范导出目录的身份计算与普通文件的身份计算存在表示混用。只需将公开的四项成员哈希按规范序列化为一个普通文件，不需要任何真实模型权重，该文件即可获得与已批准 ba60 完全相同的身份，并通过 `verify_baseline_identity()`。

这不是 SHA-256 碰撞，也不是新增科研要求，而是当前统一身份实现中的资产类型约束缺失。

---

## 一、载荷身份与完整性：PASS

本次裁决绑定实际附件：

```text
SUMO-HE-R4f.zip

SHA-256:
8d0a9ca7da2e9f9a8d0b6ddaad14f0688edff2d9e9c09ad1ac9bb6e95d7fde3c
```

与送审声明完全一致。

| 核验项目 | 独立结果 |
|---|---:|
| ZIP 实际成员 | 90 |
| MANIFEST 登记载荷 | 89 |
| MANIFEST 自身 | 1 |
| SHA-256 一致 | 89/89 |
| 哈希不一致 | 0 |
| 缺失文件 | 0 |
| 多余文件 | 0 |
| 双向集合闭包 | PASS |
| ba60 规范摘要独立复算 | PASS |

### 本轮独立执行边界

| 项目 | 实际审查范围 |
|---|---|
| ZIP 与 MANIFEST | 独立复算 |
| `contracts/opponents_frozen.json` | 实际读取 |
| `verify_baseline_identity()` | 源码审查及函数级动态执行 |
| `baseline_identity()` | 实际生产函数执行 |
| `canonical_opponent_identity()` | 实际生产函数执行 |
| LOCK / SUBMIT 共用入口 | 源码确认 |
| T35 原始8项矩阵 | 读取提交方结果，未独立全量复跑 |
| R4d、R4e 及历史套件 | 未独立全量复跑 |
| 真实 ba60 本地目录 | 未直接访问 |
| 正式训练、正式模拟、真实提交 | 均为0 |

本轮动态反例通过 AST 提取送审包内相关生产函数，在隔离临时目录执行，注入实际冻结契约数据；未修改这些函数的验证逻辑。该反例验证到共享身份验证器层级，不扩大为完整生产 CLI 或真实提交绕过。

---

## 二、R4f-01 原始整改逐项裁决

| 整改要求 | R4f 结论 |
|---|---|
| 登记 ba60 四项运行时成员哈希 | <text color="success">PASS</text> |
| canonical identity 独立复算一致 | <text color="success">PASS</text> |
| FINAL baseline 与冻结身份比较 | <text color="success">PASS</text> |
| SELECTION ba60 与冻结身份比较 | <text color="success">PASS</text> |
| h2h 与冻结身份比较 | <text color="success">PASS</text> |
| 合法不可变副本不依赖路径相同 | <text color="success">PASS</text> |
| LOCK 与 SUBMIT 复用统一验证入口 | <text color="success">PASS</text> |
| 普通无关文件替换拒绝 | <text color="success">PASS</text> |
| 强制 ba60 必须为真实 export_dir | <text color="danger">FAIL</text> |
| 禁止单个摘要文件冒充完整导出 | <text color="danger">FAIL</text> |

最后两行属于同一个根因，不拆分为新的 P1。

**三方交叉绑定架构可以保留，不需要重写。**

---

## 三、冻结 ba60 身份复算：PASS

实际冻结契约中的四项成员如下：

| 成员 | SHA-256 前缀 |
|---|---|
| submission.json | `b3248ed3ea5aca01` |
| policy.mlp.json | `5aa032007522c5a2` |
| policy.mlp.bin | `3e3da6044667a9e5` |
| program.json | `d844c1d2ad5edb6c` |

我从实际契约读取全部64位成员哈希，独立执行：

```python
canonical = hashlib.sha256(
    json.dumps(
        sorted(members.items()),
        separators=(',', ':')
    ).encode()
).hexdigest()
```

独立复算得到：

```text
47077ffa7e4774da189ec54c477341be20fb7ca147189a1466cc10d0d25cc065
```

与冻结契约中的 `sha256` 和 `canonical_export_sha256` 均完全一致。

这说明当前规范摘要计算方式内部自洽，**不需要修改已冻结 ba60 身份值，也不需要重新导出 ba60。**

这里确认的是成员哈希与规范摘要之间的数学一致性，不是对本地真实四个成员文件的直接复核。

---

## 四、独立反例 R4f-T36：规范摘要文件冒充完整模型导出

### 4.1 根因定位

实际 `selection_derive.py` 中：

```python
def canonical_opponent_identity(path):
    if os.path.isdir(path):
        return canonical_export_identity_from_members(
            export_member_hashes(path)
        )

    if os.path.isfile(path):
        return _sha_file(path)

    raise ValueError('asset path missing')
```

而本轮新增的基线身份函数为：

```python
def baseline_identity(path):
    return canonical_opponent_identity(path)
```

这意味着，同一个 ba60 验证入口接受两种不同语义的资产：

| 输入类型 | 实际身份算法 |
|---|---|
| export 目录 | SHA256（规范化成员摘要列表） |
| 普通文件 | SHA256（文件原始字节） |

这两种身份计算没有类型隔离。

当普通文件的原始字节，恰好就是规范化成员摘要列表本身时，两者输入 SHA-256 的字节完全相同。

<card gap={2}>
  <title>实际存在的身份表示混用</title>
  <svg viewBox="0 0 340 285" width="100%">
    <rect x="5" y="5" width="155" height="105" rx="7" fill="#31966C" fillOpacity=".06" stroke="#31966C"/>
    <text x="82.5" y="23" fontSize="11.5" fontWeight="600" textAnchor="middle" fill="currentColor">真实 ba60 导出目录</text>
    {#each ["submission.json","policy.mlp.json","policy.mlp.bin","program.json"] as a,i}
      <rect x="16" y={31+i*18} width="133" height="15" rx="3" fill="#31966C" fillOpacity=".1"/>
      <text x="82.5" y={42+i*18} fontSize="10" textAnchor="middle" fill="currentColor">{a}</text>
    {/each}
    <rect x="180" y="5" width="155" height="105" rx="7" fill="#D65A51" fillOpacity=".06" stroke="#D65A51"/>
    <text x="257.5" y="23" fontSize="11.5" fontWeight="600" textAnchor="middle" fill="currentColor">伪造的普通文件</text>
    <path d="M242 34 H264 L275 45 V75 H242 Z M264 34 V45 H275" stroke="#D65A51" fill="none" strokeWidth="1.3"/>
    <path d="M248 52 H269 M248 58 H269 M248 64 H265" stroke="#D65A51"/>
    <text x="257.5" y="89" fontSize="10" textAnchor="middle" fill="#D65A51">只有成员哈希列表</text>
    <text x="257.5" y="102" fontSize="10" textAnchor="middle" fill="#D65A51">没有模型权重</text>
    <path d="M82 110 V132 M78 127 L82 132 L86 127 M258 110 V132 M254 127 L258 132 L262 127" stroke="#888888" fill="none"/>
    <rect x="5" y="134" width="155" height="39" rx="5" stroke="#888888" fill="#888888" fillOpacity=".05"/>
    <rect x="180" y="134" width="155" height="39" rx="5" stroke="#888888" fill="#888888" fillOpacity=".05"/>
    <text x="82.5" y="150" fontSize="10.5" textAnchor="middle" fill="currentColor">计算四项成员哈希</text>
    <text x="82.5" y="164" fontSize="10.5" textAnchor="middle" fill="currentColor">规范化 JSON 字节</text>
    <text x="257.5" y="150" fontSize="10.5" textAnchor="middle" fill="currentColor">直接读取文件</text>
    <text x="257.5" y="164" fontSize="10.5" textAnchor="middle" fill="currentColor">相同的 JSON 字节</text>
    <path d="M82 173 V189 H258 V173 M170 189 V205 M166 200 L170 205 L174 200" stroke="#888888" fill="none"/>
    <rect x="39" y="207" width="262" height="34" rx="6" stroke="#D39C38" fill="#D39C38" fillOpacity=".07"/>
    <text x="170" y="228" fontSize="11.5" fontWeight="600" textAnchor="middle" fill="currentColor">相同 SHA-256：47077ffa7e4774da…</text>
    <path d="M170 241 V256 M166 251 L170 256 L174 251" stroke="#D65A51" fill="none"/>
    <text x="170" y="274" fontSize="12" fontWeight="600" fill="#D65A51" textAnchor="middle">共享验证器错误接受</text>
  </svg>
  <caption>两个分支进入 SHA-256 的输入字节相同，因此不涉及密码学碰撞。</caption>
</card>

### 4.2 第二处关键短路

实际 `verify_baseline_identity()` 中，四成员复核使用：

```python
if (
    isinstance(froz_h2h.get('members'), dict)
    and os.path.isdir(base_path)
):
    ...
```

因此，当 `base_path` 为普通文件时：

- 规范身份比较可能通过。
- `os.path.isdir(base_path)` 为 False。
- 四项真实成员校验被整个跳过。

SELECTION 与 h2h 的相应身份计算也允许普通文件分支。

这正是本轮唯一剩余阻断。

### 4.3 独立动态反例

我从实际送审包的 `contracts/opponents_frozen.json` 读取已冻结的 ba60 成员哈希，构造一个普通文件：

```python
payload = json.dumps(
    sorted(frozen_h2h['members'].items()),
    separators=(',', ':')
).encode()

fake_file.write_bytes(payload)
```

该文件不包含：

- 实际 submission.json。
- 实际 policy.mlp.json。
- 实际 policy.mlp.bin。
- 实际 program.json。

随后，将三个逻辑资产来源都指向这个普通文件，并保持生产冻结契约完全不变。

执行实际生产函数逻辑：

```python
verify_baseline_identity(
    manifest,
    selection_inputs_manifest,
    opponents_frozen
)
```

实际返回：

```python
(
    True,
    None,
    '47077ffa7e4774da189ec54c477341be20fb7ca147189a1466cc10d0d25cc065'
)
```

<card gap={3}>
  <title>R4f-T36 · 独立实测结果</title>
  <row>
    <text>冻结契约发生变化</text>
    <spacer/>
    **否**
  </row>
  <row>
    <text>真实模型权重文件数量</text>
    <spacer/>
    <text color="danger" weight="medium">0</text>
  </row>
  <row>
    <text>真实导出目录数量</text>
    <spacer/>
    <text color="danger" weight="medium">0</text>
  </row>
  <row>
    <text>实际提供的普通文件数量</text>
    <spacer/>
    **1**
  </row>
  <row>
    <text>摘要与冻结 ba60 身份相等</text>
    <spacer/>
    **是**
  </row>
  <divider/>
  <grid columns={2}>
    <grid-item>
      <caption>合同预期</caption>
      <title size="xl">拒绝</title>
    </grid-item>
    <grid-item>
      <caption>实际函数返回</caption>
      <title size="xl" color="danger">True</title>
    </grid-item>
  </grid>
  <caption>FALSE_ACCEPT_REPRODUCED · 共享身份验证器层级</caption>
</card>

范围必须准确：这是一个已经独立复现的身份验证器错误接受，尚未证明完整模拟器能够加载该文件，亦未证明能够完成真实提交。

但 R4f-01 明确要求三处来源均代表真实 ba60 导出资产。当前共享验证器无法独立保证这一点，因此不能关闭 P1-R4-04。

---

## 五、T35 原始矩阵处置

此前要求的 T35a–T35e 与本轮新增反例并不冲突。

| 用例 | 提交方结果 | 复审处置 |
|---|---|---|
| T35a 普通无关文件替换 FINAL | PASS | 原反例关闭 |
| T35b SELECTION 替换其他导出 | PASS | 原反例关闭 |
| T35c LOCK 后替换成员 | PASS | 原反例关闭 |
| T35c2 替换 h2h/baseline 成员 | PASS | 原反例关闭 |
| T35d 三份合法副本 | PASS | 正向设计认可 |
| T35e 全链一次性 Mock 提交 | PASS | 保持认可 |
| T36 规范摘要文件冒充目录 | — | <text color="danger">独立实测 FAIL</text> |

T35a 中使用的普通无关文件内容不会产生正确规范摘要，因此拒绝是符合预期的。

而 T36 使用的是**正确规范摘要的原始输入字节**，它针对的是资产类型约束，而非摘要值是否正确。

---

## 六、R4g 唯一最低整改：强制 ba60 的资产类型

本轮不要求改变冻结摘要算法，不要求重新导出任何模型，不要求引入签名系统，也不要求重写其他验证器。

**只需要让 ba60 身份验证严格执行冻结契约中已经声明的 `kind=export_dir`。**

### 6.1 建议最小实现

将 ba60 专用身份函数改为严格目录入口：

```python
def baseline_identity(path):
    if not isinstance(path, str) or not path:
        raise ValueError(
            'ba60 export directory path missing'
        )

    if not os.path.isdir(path):
        raise ValueError(
            'ba60 must be an export directory'
        )

    members = export_member_hashes(path)

    return canonical_export_identity_from_members(
        members
    )
```

然后确保三个逻辑来源均使用该严格入口。

```python
base_id = sd.baseline_identity(base_path)

sel_id = sd.baseline_identity(sel_path)

h2h_id = sd.baseline_identity(
    opp_paths['h2h']
)
```

其中 h2h 不再走允许普通文件回退的通用 `canonical_opponent_identity()`。

一般的 camper 和 house:hard 可以继续使用已有文件身份计算，不需要改变。

### 6.2 强制冻结契约中的类型及成员约束

建议统一验证器同时检查：

```python
if froz_h2h.get('kind') != 'export_dir':
    refuse('invalid frozen ba60 asset kind')

if not isinstance(
    froz_h2h.get('members'), dict
):
    refuse('frozen ba60 members missing')

if set(froz_h2h['members']) != set(
    sd.EXPORT_RUNTIME_FILES
):
    refuse('frozen ba60 member roster mismatch')
```

保留四项运行时成员的现有 SHA 以及当前 canonical identity，不新增需要冻结的运行时文件。

### 6.3 不要为了这项修改扩大需求

以下内容均不要求改变：

| 项目 | 处置 |
|---|---|
| ba60 现有 canonical SHA | 保留 |
| ba60 现有四成员名册 | 保留 |
| 路径不同但字节相同的合法副本 | 继续接受 |
| camper 文件型资产 | 保留 |
| house:hard 文件型资产 | 保留 |
| SELECTION 评分推导 | 不修改评分语义 |
| FINAL 320项任务事务 | 不修改 |
| G-F 非退化规则 | 不修改 |
| R5 回执框架 | 不修改 |
| 训练启动及一次性消费 | 不修改 |

如果现有 Mock 正向 fixture 的 ba60 使用单文件表示，只需将其替换为四成员合成导出目录。不得为测试保留生产单文件豁免。

---

## 七、R4g 最低验收矩阵

下一轮只要求以下同一根因的定向测试。

| 编号 | 反例或正控 | 必须结果 |
|---|---|---|
| T36a | 仅 FINAL baseline_export 替换为规范成员摘要普通文件 | LOCK 拒绝 |
| T36b | 仅 SELECTION ba60 替换为规范成员摘要普通文件 | LOCK 拒绝 |
| T36c | 仅 h2h 对手替换为规范成员摘要普通文件 | LOCK 拒绝 |
| T36d | 三处同时使用同一规范成员摘要普通文件 | 共享验证器及 LOCK 均拒绝 |
| T36e | 合法 LOCK 后，将任一 ba60 导出目录替换为相同摘要普通文件 | SUBMIT 拒绝 |
| T36f | 三个合法四成员副本，结构化 SELECTION → FINAL → 授权 Mock 提交 | 首次1次，重复拒绝 |

T35 保持回归即可。

建议 T36a–T36e 除了记录拒绝结果，还明确断言拒绝原因与 `export directory` 或资产类型不匹配相关，避免因为其他无关字段错误而形成假阳性。

通过这些测试且没有引入既有关闭项的直接回退，即可关闭 R4。

---

## 八、五轮审查进度及当前权限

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
  {#each [{r:"R4a",n:1},{r:"R4b",n:3},{r:"R4c",n:4},{r:"R4d",n:5},{r:"R4e",n:6},{r:"R4f",n:6}] as a}
    <row align="center">
      <box width="40px"><text size="sm">{a.r}</text></box>
      <box flex={1} height={10} radius="sm" background="surface-tertiary" clip>
        <box width={`${a.n/7*100}%`} height={10} background={a.r==="R4f"?"#31966C":"#849DAD"}/>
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

虽然累计关闭数量没有变化，但剩余问题已经从三方基线交叉绑定缺失，缩小到单一资产类型短路。

R4g 仍属于第4轮，不消耗第5轮。

| 操作 | 当前权限 |
|---|---|
| R4g 离线整改及 Mock 测试 | 允许 |
| 已有资产只读核验 | 允许 |
| 合成四成员模型导出目录 | 允许 |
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
  "review_id": "DUCKBENCH-SUMO-HE-R4f",
  "review_round": 4,
  "required_review_rounds": 5,
  "verdict": "NEEDS_REVISION",
  "reviewed_packet": "SUMO-HE-R4f.zip",
  "reviewed_packet_sha256": "8d0a9ca7da2e9f9a8d0b6ddaad14f0688edff2d9e9c09ad1ac9bb6e95d7fde3c",
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "route": "A2_FIXED_WALL_CLOCK",
  "registered_training_seed": 1201,
  "document_gate": "PASSED",
  "implementation_gate": "PASSED",
  "adversarial_gate": "NOT_PASSED",
  "packet_integrity": {
    "zip_members": 90,
    "manifest_members": 89,
    "registered_sha256_matches": 89,
    "registered_sha256_mismatches": 0,
    "missing_members": 0,
    "extra_payload_members": 0,
    "bidirectional_closure": true,
    "verdict": "PASS"
  },
  "independent_execution": {
    "scope": "TARGETED_SHARED_VALIDATOR_FUNCTION_AND_SOURCE_REVIEW",
    "isolated_temporary_directory": true,
    "production_functions_extracted_by_ast": true,
    "production_validation_logic_modified": false,
    "actual_frozen_contract_data_used": true,
    "canonical_identity_recomputed": true,
    "independent_false_accept_cases": 1,
    "full_lock_cli_bypass_demonstrated": false,
    "full_submit_bypass_demonstrated": false,
    "full_r4f_battery_reexecution": false,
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
  "baseline_identity_review": {
    "frozen_asset_kind": "export_dir",
    "frozen_runtime_member_count": 4,
    "canonical_export_sha256": "47077ffa7e4774da189ec54c477341be20fb7ca147189a1466cc10d0d25cc065",
    "independently_recomputed_canonical_sha256": "47077ffa7e4774da189ec54c477341be20fb7ca147189a1466cc10d0d25cc065",
    "canonical_digest_consistency": "PASS",
    "three_source_digest_cross_binding": "PASS",
    "shared_lock_submit_validator": "PASS",
    "mandatory_export_directory_type": "FAIL",
    "ordinary_unrelated_file_substitution": "CLOSED",
    "canonical_preimage_file_substitution": "NOT_CLOSED"
  },
  "independent_findings": {
    "R4f-T36": {
      "case": "CANONICAL_MEMBER_DIGEST_SERIALIZATION_FILE_IMPERSONATES_EXPORT_DIRECTORY",
      "frozen_contract_modified": false,
      "real_export_directories_present": 0,
      "real_policy_weight_files_present": 0,
      "single_regular_file_used_for_all_three_sources": true,
      "file_content": "CANONICAL_SERIALIZATION_OF_FROZEN_MEMBER_NAME_AND_SHA256_PAIRS",
      "regular_file_sha256": "47077ffa7e4774da189ec54c477341be20fb7ca147189a1466cc10d0d25cc065",
      "expected_validator_result": false,
      "actual_validator_result": true,
      "actual_validator_reason": null,
      "actual_validator_identity": "47077ffa7e4774da189ec54c477341be20fb7ca147189a1466cc10d0d25cc065",
      "sha256_collision_required": false,
      "verdict": "FALSE_ACCEPT_REPRODUCED"
    }
  },
  "closed_subconditions": [
    "R4e_T35_ORDINARY_UNRELATED_BASELINE_FILE_REPLACEMENT",
    "THREE_SOURCE_BASELINE_DIGEST_CROSS_BINDING",
    "FROZEN_CANONICAL_DIGEST_CONSISTENCY",
    "SHARED_BASELINE_VERIFICATION_ENTRYPOINT",
    "LEGAL_IMMUTABLE_COPY_IDENTITY_DESIGN"
  ],
  "remaining_blocker": {
    "condition": "P1-R4-04",
    "id": "R4f-T36",
    "root_cause": "EXPORT_DIRECTORY_AND_REGULAR_FILE_IDENTITIES_SHARE_AN_UNTYPED_DIGEST_REPRESENTATION",
    "required_invariant": "ALL_THREE_BA60_SOURCES_MUST_BE_ACTUAL_EXPORT_DIRECTORIES_WITH_THE_FOUR_FROZEN_RUNTIME_MEMBERS",
    "canonical_digest_change_required": false,
    "model_reexport_required": false
  },
  "passed_adversarial_surface_count": 6,
  "unresolved_adversarial_surface_count": 1,
  "newly_closed_conditions": [],
  "reopened_conditions": [],
  "open_conditions": [
    "P1-R4-04"
  ],
  "required_remediation_groups": [
    "R4g-01_STRICT_BA60_EXPORT_DIRECTORY_ASSET_TYPE"
  ],
  "required_additional_tests": [
    "T36a",
    "T36b",
    "T36c",
    "T36d",
    "T36e",
    "T36f"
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
  "next_gate": "R4g_ADVERSARIAL_REVIEW",
  "next_review_consumes_round_5": false
}
```

**最终裁决：R4f NEEDS_REVISION。累计6/7关闭，P1-R4-04 保持 NOT_CLOSED，进入 R4g。**

下一轮只修资产类型：既然冻结契约明确规定 ba60 是 `export_dir`，三处验证就必须实际读取完整导出目录，不能允许一个保存成员摘要的普通文件代替模型本身。其余架构、冻结身份和已关闭条件全部保持不变。