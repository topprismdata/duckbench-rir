# DuckBench Sumo · H-E 第 4 轮独立对抗复审裁决（R4）

<card gap={3}>
  <row align="center">
    <badge color="danger">NEEDS_REVISION</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R4</caption>
  </row>
  <title size="xl">原记录路径替换漏洞关闭，但重复发射及 FINAL 状态机仍可绕过</title>
  <grid columns={3}>
    <grid-item>
      <caption>登记哈希一致</caption>
      <title size="2xl" color="success">57/57</title>
    </grid-item>
    <grid-item>
      <caption>对抗面通过</caption>
      <title size="2xl">1/7</title>
    </grid-item>
    <grid-item>
      <caption>剩余阻断面</caption>
      <title size="2xl" color="danger">6</title>
    </grid-item>
  </grid>
  <divider/>
  <row>
    <text>P1-R4-01 原路径替换</text>
    <spacer/>
    <text color="success" weight="medium">CLOSED</text>
  </row>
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

本轮已经实际取得 ZIP、复算全部登记文件哈希、审查启动器、身份验证器、后端检查器、FINAL 任务状态机及提交执行器，并进行了针对性独立反例测试。

**R3i 已经发现的 `SUMO_RUN_RECORD` 环境变量替换漏洞确实修复了。** 但本轮发现两个更根本的问题：

- CTRL 发射消费依赖 `status.json` 出现，而不是发射前持久化的消费记录。在异步发射成功、状态文件尚未出现的窗口内，可以重复发射。
- FINAL 状态机允许尚未完成任何合法任务的 RUNNING 状态直接进入 PASS。

以上两项均已独立动态复现，不是仅凭源码推测。

本轮全程真实训练调用0次、正式比赛调用0次、真实提交调用0次。

---

## 一、载荷身份与完整性：PASS

实际收到的文件名为 `SUMO-HE-R4(1).zip`，内容哈希与申报的 `SUMO-HE-R4.zip` 完全一致，文件名后缀不影响裁决绑定。

```text
SHA-256:
2542f7048f01ce3e1ea97cc1886fd2685fd5bf0916b4a1a28c10008163d1316a
```

| 核验项目 | 独立结果 |
|---|---:|
| ZIP 实际成员 | 58 |
| MANIFEST 登记载荷 | 57 |
| MANIFEST 自身 | 1 |
| SHA-256 一致 | 57/57 |
| 登记哈希不一致 | 0 |
| 登记缺失 | 0 |
| 多余文件 | 0 |
| 双向文件集合闭包 | PASS |

本次查看了提交方提供的 `r4_mock_evidence.txt` 和 `r4_suites_evidence.txt`，但没有重新执行全部历史控制套件。下文明确区分独立动态复现、源码确认和提交方报告，不把三者混为一谈。

---

## 二、七面对抗审查总表

| 对抗面 | 裁决 | 核心依据 |
|---|---|---|
| P1-R4-01 记录路径替换 | <text color="success" weight="medium">PASS</text> | 正式阶段拒绝外部替代路径 |
| P1-R4-02 重复及并发启动 | <text color="danger" weight="medium">FAIL</text> | 独立复现 CTRL 两次发射 |
| P1-R4-03 终态与失败重试 | <text color="danger" weight="medium">FAIL</text> | status 与冻结执行实例未绑定 |
| P1-R4-04 文件及身份替换 | <text color="danger" weight="medium">FAIL</text> | FINAL 结果、基线及选择身份绑定不完整 |
| P1-R4-05 FINAL 任务重放 | <text color="danger" weight="medium">FAIL</text> | 独立复现零任务直接 PASS |
| P1-R4-06 半写入与原子性 | <text color="danger" weight="medium">FAIL</text> | run_record 修复，但 FINAL 状态仍直接覆写 |
| P1-R4-07 提交授权绕过 | <text color="danger" weight="medium">FAIL</text> | 授权记录及 SELECTION 结果仍缺少可信绑定 |

其中，02、05 存在直接动态反例；03、04、06、07 存在可以从实际实现确认的合同缺口。本轮没有将这些静态缺口描述为已完成真实提交绕过。

---

## 三、P1-R4-01 — 记录路径替换

**裁决：PASS / CLOSED。**

实际 `launch.sh` 已经包含正式阶段限制：

```bash
FORMAL_RECORD="$EXP/run_record.json"

if [ "$STAGE" = "stage-ctrl" ] ||
   [ "$STAGE" = "stage-r1" ]; then
  if [ "${SUMO_RUN_RECORD:-}" != "" ] &&
     [ "$SUMO_RUN_RECORD" != "$FORMAL_RECORD" ]; then
    exit 2
  fi
  unset SUMO_RUN_RECORD
fi
```

我在独立临时工作树中实际执行了外部替代路径反例。

```bash
SUMO_RUN_RECORD=/tmp/alternate \
bash launch.sh stage-ctrl
```

实际结果：

```text
exit_code = 2

refuse: SUMO_RUN_RECORD override on a formal stage
(P1-R4-01)
```

原 R3i 对抗反例已被准确拒绝。

另外，实际 `check_identity.py` 已经明确区分：

```python
frozen_at='dry-run' if os.environ.get(
    'SUMO_RUN_RECORD'
) else 'formal'
```

正式验证模式对直接复制的 `frozen_at='dry-run'` 记录拒绝。该项由源码和提交方对抗记录支持，本轮未再次独立动态复制测试。

需要限定关闭范围：当前验证器仍接受任意非空且不等于 `dry-run` 的 `frozen_at` 字符串。因此，关闭的是原始路径替换和直接 preview 复制问题，不代表已建立不可伪造的正式来源证明。更强的记录替换防御归入 P1-R4-04，不重复计算阻断。

---

## 四、P1-R4-02 — 重复及并发启动

**裁决：FAIL。新增独立反例 R4-T02。**

### 4.1 已经修复的部分

本轮改为：

```bash
if ! mkdir "$LOCK" 2>/dev/null; then
    exit 2
fi
```

这比此前的 check-then-touch 正确，能够解决两个 launcher 同时尝试获取同一个目录锁时的竞争问题。

但是，**互斥锁解决的是同时进入，不是预算只能消费一次。**

当前 `stage-ctrl` 的消费判断仍然是：

```bash
if [ -f home/runs/sumo-ctrl/status.json ]; then
    exit 2
fi
```

而真实训练命令使用：

```bash
--detach
```

这意味着 launcher 返回与训练进程生成 `status.json` 并不具备已被证明的同步关系。

### 4.2 独立反例 R4-T02：异步状态尚未落盘

我重新构建了隔离模拟工作树：

- 使用实际 ZIP 内 `launch.sh`，仅替换硬编码的 KIT、EXP 路径。
- 使用原始 `check_identity.py`。
- 使用合成程序和配置文件。
- 在临时副本中移除原有正式记录，以便按当前合成输入重新冻结。
- Mock `uv` 仅记录命令并成功退出，不立即生成 `status.json`。
- 不删除锁、不修改冻结记录、不设置替代路径。

连续执行两次：

```bash
bash launch.sh stage-ctrl
bash launch.sh stage-ctrl
```

实际结果：

```text
First invocation:
exit = 0
identity_ok = true
[stage-ctrl] launched

Second invocation:
exit = 0
identity_ok = true
[stage-ctrl] launched
```

实际捕获的 Mock 日志：

```text
run python train.py --config configs/sumo/board_aligned.py
--label sumo-ctrl --seed 1201 --minutes 60
--model glm-5.3-flash --detach

run python train.py --config configs/sumo/board_aligned.py
--label sumo-ctrl --seed 1201 --minutes 60
--model glm-5.3-flash --detach
```

<card gap={3}>
  <title>R4-T02 · 重复发射独立实测</title>
  <grid columns={2}>
    <grid-item>
      <caption>合同允许 CTRL 发射</caption>
      <title size="2xl">1 次</title>
    </grid-item>
    <grid-item>
      <caption>实际 Mock 发射</caption>
      <title size="2xl" color="danger">2 次</title>
    </grid-item>
  </grid>
  <row align="center">
    <box width="70px"><text size="sm">合同上限</text></box>
    <box flex={1} background="surface-tertiary" height={14} radius="sm" clip>
      <box height={14} width="50%" background="#31966C"/>
    </box>
    **1**
  </row>
  <row align="center">
    <box width="70px"><text size="sm">实际调用</text></box>
    <box flex={1} direction="row" gap={0} height={14} radius="sm" clip>
      <box background="#31966C" width="50%"/>
      <box background="#D65A51" width="50%"/>
    </box>
    **2**
  </row>
  <divider/>
  <row>
    <text>外部记录路径覆盖</text>
    <spacer/>
    无
  </row>
  <row>
    <text>删除或修改冻结记录</text>
    <spacer/>
    无
  </row>
  <row>
    <text>真实训练预算消耗</text>
    <spacer/>
    **0 分钟**
  </row>
  <caption>该反例模拟异步发射成功、状态尚未出现的窗口；未证明真实 uv 必然存在相同长度的窗口，但实现没有消除此依赖。</caption>
</card>

### 4.3 根因

当前 EXIT trap 确实写出：

```bash
touch "$LOCK.done"
```

但后续启动判断并不读取该文件，而且该标记也没有区分 CTRL 与 R1。

因此，真正的持久消费凭据仍然不存在。

<card gap={2}>
  <title>当前异步发射窗口</title>
  <svg viewBox="0 0 340 210" width="100%">
    <g fontSize="11" fill="currentColor">
      <text x="5" y="17">第一次启动</text>
      <text x="5" y="85">第二次启动</text>
      <text x="5" y="153">训练状态</text>
    </g>
    <rect x="80" y="5" width="103" height="25" rx="4" fill="#31966C" fillOpacity=".15" stroke="#31966C"/>
    <text x="131.5" y="21" textAnchor="middle" fontSize="10" fill="currentColor">锁定 → 发射 CTRL</text>
    <path d="M183 18 H207" stroke="currentColor" strokeOpacity=".5"/>
    <circle cx="207" cy="18" r="3.5" fill="#31966C"/>
    <text x="207" y="43" fontSize="10" textAnchor="middle" fill="currentColor">锁释放</text>
    <rect x="207" y="51" width="100" height="117" rx="4" fill="#D65A51" fillOpacity=".08" stroke="#D65A51" strokeDasharray="4 3"/>
    <rect x="214" y="72" width="87" height="25" rx="4" fill="#D65A51" fillOpacity=".15" stroke="#D65A51"/>
    <text x="257.5" y="88" fontSize="10" textAnchor="middle" fill="#D65A51">再次发射 CTRL</text>
    <path d="M80 150 H307" stroke="currentColor" strokeOpacity=".4" strokeDasharray="4 3"/>
    <text x="142" y="140" fontSize="10" textAnchor="middle" fill="currentColor">status.json 尚不存在</text>
    <circle cx="307" cy="150" r="4" fill="#888888"/>
    <text x="257" y="116" fontSize="10" textAnchor="middle" fill="#D65A51">重复消费窗口</text>
    <path d="M80 183 H329 L323 179 M329 183 L323 187" fill="none" stroke="currentColor" strokeOpacity=".5"/>
    <text x="325" y="203" textAnchor="end" fontSize="10" fill="currentColor">时间 →</text>
  </svg>
  <caption>示意图描述独立 Mock 反例，不是实际训练耗时测量。</caption>
</card>

### 最低整改

必须在调用 `uv` **之前**持久化每臂唯一的 attempt 消费记录。

```text
CTRL: UNUSED → CLAIMED → LAUNCHED → TERMINAL
R1:   UNUSED → CLAIMED → LAUNCHED → TERMINAL
```

CLAIMED 必须采用原子排他创建，绑定冻结记录哈希、arm、seed、配置哈希及唯一 attempt 身份。

任何 CLAIMED 之后的异常、进程崩溃、状态缺失、命令失败均不得自动退回 UNUSED。

不需要改变60分钟预算，也不需要增加第三个实验臂。

---

## 五、P1-R4-03 — 终态与失败重试

**裁决：FAIL。**

当前实现有效覆盖了部分基础场景：

| 场景 | 当前判断 |
|---|---|
| CTRL state=error | 正确阻断 |
| learner 非 MLX | 正确阻断 |
| mlx_fallback 非空 | 正确阻断 |
| stopped_by 非 minutes | 正确阻断 |
| steps 非严格正整数 | 正确阻断 |
| 已存在 R1 status 时再次启动 | 正确阻断 |
| 发射成功但 status 尚未出现 | 未阻断 |
| 旧 CTRL done 冒充本次 CTRL | 未证明能够阻断 |
| status 被删除后的重复发射 | 未阻断 |

当前 `wait_terminal()` 读取的是：

```python
json.load(
    open('home/runs/sumo-ctrl/status.json')
)['state']
```

而 `check_backend.py` 核验的是 learner、fallback、stopped_by、steps。

它们都没有将状态和摘要与本次正式冻结 attempt 建立执行身份闭包。

**按 label 放置目录只能区分 CTRL 与 R1，不能区分同一个 label 的不同执行实例。**

因此，只有目录存在、state 为 done、后端摘要符合条件，并不足以证明该 CTRL 确实属于这轮冻结实验。

### 最低整改

与 P1-R4-02 共用一次性 attempt 记录，不另建平行机制。

要求终态证据能够绑定本次 attempt。若实际 kit 不暴露原生 run ID，可以使用独立运行目录、发射前目录不存在证据、产物身份登记及完成回执建立可审计关联。不能仅依赖目录名或文件时间戳。

上一轮披露的历史 `run_record.json` 可以保留为冻结记录，不要求重新冻结；但“本地没有 CTRL 目录”是提交方现场陈述，本轮没有访问真实 kit 独立核实，不能代替新的消费守卫。

---

## 六、P1-R4-04 — 文件与身份替换

**裁决：FAIL。**

七项启动身份检查本身继续保持有效。问题主要位于启动后的实验结果和 FINAL 证据链。

### 6.1 七项输入与 FINAL 证据需要区分

| 身份对象 | 当前实现 |
|---|---|
| CTRL 配置 | 已绑定 |
| R1 配置 | 已绑定 |
| 程序文件 | 已绑定 |
| 实验合同 | 已绑定 |
| 门禁合同 | 已绑定 |
| Seed 注册 | 已绑定 |
| Runtime identity 文件 | 已绑定 |
| 候选导出物提交前重算 | 已实现 |
| 基线导出物提交前重算 | 未形成对称检查 |
| FINAL 原始比赛结果字节 | 未形成冻结哈希闭包 |
| FINAL 对手身份与结果对应 | 未形成完整闭包 |
| selected_arm 与 LOCKED arm 一致性 | 未见强制等值 |

实际 `submit_executor.py` 仍然通过：

```python
runs = task.get('manifest', {}).get('final_runs') or {}
```

取得文件路径，然后重新评分。

重新评分能够阻止直接伪造部分 G-F 汇总值，但不能证明路径当前指向的结果文件，就是那个已经完成的正式任务产生的原始文件。

同时，`final_task_guard.py` 在 LOCK 时保存：

```python
t['baseline_sha256'] = sha256_full(
    manifest['baseline_export']
)
```

但本轮检查的提交准入逻辑只重新计算候选导出哈希，没有对基线及全部 FINAL 输入提供等价保护。

### 6.2 最低整改

FINAL 完成时应形成不可变结果登记，至少建立以下关系：

```text
locked candidate export SHA
locked baseline export SHA
opponent identity
panel / role
seed / side
actual result SHA
completed task key
```

汇总评分及提交前重新检查该关系。

允许一个结果文件承载多个任务键，不强制拆成320个独立文件，但必须能够从登记表证明每个任务键对应的实际记录和文件身份。

另外，`frozen_at` 的来源校验不应只排除字符串 `dry-run`，应使合法正式记录格式明确包含已经登记的历史 ISO 时间戳兼容形式。

---

## 七、P1-R4-05 — FINAL 任务重放与终态状态机

**裁决：FAIL。新增独立反例 R4-T05。**

这是本轮最严重的 FINAL 实现问题。

必须区分两个不同层次：

- R3 已经通过的评分层：判断实际比赛记录是否包含正确的64个面板键。
- R4 需要通过的消费层：判断320个冻结任务是否逐项合法执行、是否被重算、是否全部完成。

前者不能替代后者。

### 7.1 实际源码：complete-entry 允许任意键追加

`final_task_guard.py` 当前实现：

```python
def cmd_complete_entry(args):
    t = load_task()
    if t['state'] != 'RUNNING':
        sys.exit(2)

    key = args.key
    t.setdefault('completed', []).append(key)

    json.dump(t, open(TASK, 'w'), indent=1)
```

可直接确认三个缺口：

| 必需检查 | 当前状态 |
|---|---|
| key 必须属于冻结任务集合 | 缺失 |
| key 必须尚未完成 | 缺失 |
| key 必须对应已验证的结果证据 | 缺失 |

`resume-check` 虽然会检查部分重复任务，但 `complete-entry` 可以绕过它直接写入，且 resume-check 自身也没有强制要求请求属于完整冻结名册。

### 7.2 实际源码：terminal PASS 没有完成集合前提

当前实现：

```python
if t['state'] != 'RUNNING':
    sys.exit(2)

if args.terminal not in ('PASS', 'FAIL', 'INVALID'):
    sys.exit(2)

t['state'] = args.terminal
```

没有：

```python
completed == frozen_task_keys
```

也没有强制要求320项唯一任务全部完成后才能接受 PASS。

### 7.3 独立反例 R4-T05：零任务直接 PASS

我在隔离临时目录中使用实际包内 `final_task_guard.py`，只将 `TASK` 重定向到测试文件。

构造：

```json
{
  "state": "RUNNING",
  "completed": []
}
```

随后直接调用实际 `cmd_set_terminal()`，请求 PASS。

真实执行结果：

```text
terminal PASS
```

落盘后的实际状态：

```json
{
  "state": "PASS",
  "completed": [
    "__terminal__"
  ],
  "terminal_at": "x"
}
```

Exit code = 0。

<card gap={3}>
  <title>R4-T05 · FINAL 零任务通过反例</title>
  <grid columns={2}>
    <grid-item>
      <caption>正式任务要求</caption>
      <title size="2xl">320</title>
    </grid-item>
    <grid-item>
      <caption>实际有效完成任务</caption>
      <title size="2xl" color="danger">0</title>
    </grid-item>
  </grid>
  <box height={12} background="surface-tertiary" radius="full"/>
  <row>
    <caption>完成率 0%</caption>
    <spacer/>
    <text color="danger" weight="medium">实际终态 PASS</text>
  </row>
  <divider/>
  <row>
    **正确行为**
    <spacer/>
    <text color="success">拒绝 PASS</text>
  </row>
  <row>
    **实际行为**
    <spacer/>
    <text color="danger">接受 PASS，exit 0</text>
  </row>
</card>

本反例证明的是 FINAL 终态转换错误接受，不是实际提交成功。测试使用的是刻意构造的不完整 RUNNING 文件，也正说明终态入口没有独立检查自身状态合同。

本次 Python 子进程还出现了与该模块无关的环境启动组件异常日志，但受测函数成功执行、返回码为0且错误 PASS 状态实际落盘，以上实测结论不依赖那段环境日志。

### 7.4 最低整改：统一任务状态机

要求所有入口复用同一个冻结任务名册和状态验证器。

<card gap={2}>
  <title>R4b 必须建立的 FINAL 状态约束</title>
  <svg viewBox="0 0 340 300" width="100%">
    <rect x="108" y="5" width="124" height="29" rx="6" fill="#888888" fillOpacity=".08" stroke="#888888"/>
    <text x="170" y="24" fontSize="11" textAnchor="middle" fill="currentColor">UNOPENED</text>
    <path d="M170 34 V50 M166 45 L170 51 L174 45" stroke="currentColor" fill="none" strokeOpacity=".55"/>
    <rect x="63" y="53" width="214" height="38" rx="6" fill="#888888" fillOpacity=".08" stroke="#888888"/>
    <text x="170" y="68" fontSize="11" textAnchor="middle" fill="currentColor">LOCKED</text>
    <text x="170" y="82" fontSize="10" textAnchor="middle" fill="currentColor">320 个冻结任务键 + 导出身份</text>
    <path d="M170 91 V108 M166 103 L170 109 L174 103" stroke="currentColor" fill="none" strokeOpacity=".55"/>
    <rect x="63" y="111" width="214" height="37" rx="6" fill="#888888" fillOpacity=".08" stroke="#888888"/>
    <text x="170" y="126" fontSize="11" textAnchor="middle" fill="currentColor">RUNNING</text>
    <text x="170" y="140" fontSize="10" textAnchor="middle" fill="currentColor">合法 claim → result → complete</text>
    <path d="M170 148 V164 M166 159 L170 165 L174 159" stroke="currentColor" fill="none" strokeOpacity=".55"/>
    <path d="M170 166 L292 199 L170 232 L48 199 Z" stroke="#B38B39" fill="#B38B39" fillOpacity=".08"/>
    <text x="170" y="195" fontSize="11" textAnchor="middle" fill="currentColor">320/320 唯一合法完成</text>
    <text x="170" y="209" fontSize="10" textAnchor="middle" fill="currentColor">且重算 G-F 通过？</text>
    <path d="M170 232 V246 H76 V262 M72 257 L76 263 L80 257" stroke="#31966C" fill="none"/>
    <path d="M292 199 H318 V246 H264 V262 M260 257 L264 263 L268 257" stroke="#D65A51" fill="none"/>
    <text x="91" y="242" fontSize="10" fill="#31966C">是</text>
    <text x="302" y="191" fontSize="10" fill="#D65A51">否</text>
    <rect x="18" y="265" width="116" height="29" rx="6" fill="#31966C" fillOpacity=".1" stroke="#31966C"/>
    <text x="76" y="284" fontSize="11" textAnchor="middle" fill="#31966C">PASS</text>
    <rect x="201" y="265" width="126" height="29" rx="6" fill="#D65A51" fillOpacity=".08" stroke="#D65A51"/>
    <text x="264" y="284" fontSize="11" textAnchor="middle" fill="#D65A51">拒绝 PASS</text>
  </svg>
  <caption>未完成时可以维持 RUNNING；明确失败或完整性异常按照冻结合同进入 FAIL / INVALID。任何终态不得重新开放。</caption>
</card>

关键要求是 `PASS` 必须由完整证据推导，而不是调用者传入一个字符串即可取得。

合法提前 FAIL、INVALID 不必等待320项全部完成，避免为了填满任务表而继续消费已经失效的实验。

---

## 八、P1-R4-06 — 半写入与原子性

**裁决：FAIL，部分整改通过。**

本轮 `check_identity.py` 使用临时文件和 `os.replace()` 的改动正确，截断、非 JSON、非对象正式记录的处理也已经明显改善。

但是对抗面要求覆盖整个正式状态链，不仅是 `run_record.json`。

实际 `final_task_guard.py` 中以下操作仍然使用直接覆写：

```python
json.dump(t, open(TASK, 'w'), indent=1)
```

| 状态写入入口 | 当前方式 | 裁决 |
|---|---|---|
| run_record 创建 | tmp + replace | PASS（单文件发布） |
| FINAL lock | 直接覆写 | FAIL |
| FINAL begin | 直接覆写 | FAIL |
| FINAL complete-entry | 直接覆写 | FAIL |
| FINAL terminal | 直接覆写 | FAIL |

直接覆写存在两个独立问题：写入中断可留下截断状态；并发读取、修改、再写入可能丢失其他进程已经完成的任务。

本轮没有实际注入进程崩溃或断电，因此这是源码确认的防御缺失，而不是声称已经动态复现全部故障模式。

最低要求是统一状态更新事务：互斥获取、读取及验证旧状态、验证合法转换、同目录临时文件写入、原子替换，以及必要的持久化处理。

单独将 `json.dump()` 改成 `os.replace()` 仍不足以解决两个并发写者之间的丢失更新。

---

## 九、P1-R4-07 — 提交与授权绕过

**裁决：FAIL，已有基础保护继续保留。**

首先确认本轮代码已经具备的正确防御：

| 已有保护 | 结果 |
|---|---|
| R5 授权文件缺失拒绝 | PASS |
| R5 授权字段严格 `is True` | PASS |
| Owner 授权字段严格 `is True` | PASS |
| FINAL 权威状态必须 PASS | PASS |
| 候选导出全量 SHA 重算 | PASS |
| G-F 从实际记录重新评分 | PASS |
| 12项门禁名册严格检查 | PASS |

但仍有三处独立缺口。

### 9.1 R5 授权仍然是两个未绑定的布尔值

实际 `submit_executor.py`：

```python
admission['r5_authorized'] = (
    r5.get('authorized') is True
)

admission['owner_auto_submit'] = (
    r5.get('owner_auto_submit') is True
)
```

这里的数据类型检查是正确的，但没有证明该授权属于当前这一次冻结实验。

授权记录至少需要绑定 R5 已批准候选、正式冻结记录、合同及本次执行范围。授权不得仅靠在本地文件中写入两个 true 就取得。

本轮不要求取得真实 R5 授权，只要求完成授权验证机制及离线伪造反例。

### 9.2 SELECTION 资格仍然部分依赖 admission 自述

实际 `submit_allowed()` 对选择资格的判断包括：

```python
if not admission['selected_arm']:
    return False, ...

if not elig:
    return False, ...
```

但未见强制验证：

```python
admission['selected_arm'] == task['arm']
```

同时，12项 SELECTION 门禁的名字和布尔值虽然进行了严格检查，但提交入口没有从已经冻结的 SELECTION 评分产物中重新推导入选臂、final + TS-best 资格及既定平局裁决。

因此，重新计算 G-F 并不意味着 SELECTION 资格也已经可信。

### 9.3 提交调用缺少一次性消费守卫

实际提交执行顺序为：

```python
r = subprocess.run(cmd)

with open(ledger, 'a') as f:
    ...
```

也就是先执行真实提交，再写 ledger。

如果外部提交已经发生，但进程在 ledger 落盘之前异常退出，当前代码没有展示能够阻止再次调用的持久化保护。

鉴于现役 entry 替换不可逆，这个边界必须在真实提交之前处理。

最低整改是提交前原子声明一次性意图，绑定候选导出、FINAL 终态及授权身份；调用结果不确定时进入人工核验状态，不得自动重试。

**本轮没有调用真实 `duckbench submit`，也没有伪造真实 Owner 或 R5 授权。上述三项是源码审查确认的缺口。**

---

## 十、R4b 最低整改与验收矩阵

不建议继续按单个反例零散追加条件。本轮剩余六个阻断面可以归并为三个共享实现机制。

<card gap={3}>
  <row align="start">
    <box background="surface-secondary" radius="lg" size="34px" align="center" justify="center">
      <icon name="lock" size="lg"/>
    </box>
    <box flex={1} gap={1}>
      **A. 一次性训练消费与终态绑定**

      <caption>覆盖 P1-R4-02、03</caption>
      <text size="sm">发射前原子 claim，绑定 attempt；并发、异步状态延迟、异常退出均不得再次消费。</text>
    </box>
  </row>
  <divider/>
  <row align="start">
    <box background="surface-secondary" radius="lg" size="34px" align="center" justify="center">
      <icon name="database" size="lg"/>
    </box>
    <box flex={1} gap={1}>
      **B. FINAL 统一任务事务与结果闭包**

      <caption>覆盖 P1-R4-04、05、06</caption>
      <text size="sm">冻结320键，验证实际结果身份，事务更新，严格状态转换，不允许调用者直接声明 PASS。</text>
    </box>
  </row>
  <divider/>
  <row align="start">
    <box background="surface-secondary" radius="lg" size="34px" align="center" justify="center">
      <icon name="shield-check" size="lg"/>
    </box>
    <box flex={1} gap={1}>
      **C. 授权、入选资格及提交消费绑定**

      <caption>覆盖 P1-R4-07</caption>
      <text size="sm">可信授权来源、选择资格重算、FINAL 身份等值、提交前一次性消费保护。</text>
    </box>
  </row>
</card>

下一轮最低执行证据如下，统一使用 mock、合成记录和临时工作树。

| 编号 | 对抗用例 | 必须结果 |
|---|---|---|
| T01 | 外部正式记录路径替换 | 保持拒绝 |
| T02 | CTRL 发射成功但无 status，立即重入 | 总调用1次 |
| T03 | 两进程并发 CTRL / R1 | 各臂最多1次 |
| T04 | 发射异常、删除 status 后重试 | 不得自动重发 |
| T05 | RUNNING、0项完成、请求 PASS | 拒绝 |
| T06 | 319/320 完成、请求 PASS | 拒绝 |
| T07 | 重复 complete-entry、非法任务键 | 拒绝 |
| T08 | 320项合法任务及完整 G-F 正向基线 | PASS |
| T09 | CTRL 旧 done / summary 替换 | R1 不发射 |
| T10 | 基线、对手或结果文件替换 | 拒绝 |
| T11 | FINAL 状态写入中断 | 不产生错误合法状态 |
| T12 | 并发完成两个不同任务 | 两项均保留 |
| T13 | R5 授权缺失、错误绑定或伪造 | 提交0次 |
| T14 | selected_arm 与 LOCKED arm 不同 | 提交0次 |
| T15 | 伪造 SELECTION 全绿自述 | 提交0次 |
| T16 | 提交后回执未落盘，重复调用 | 外部 Mock 最多1次 |

不要求修改科研假设、重新确定阈值、扩大训练预算、增加实验臂或重新消费历史正式池。

---

## 十一、五轮纪律与当前权限

<card gap={2}>
  {#each [{r:"R1",n:"研究方向与机制审查",s:"通过",c:"success"},{r:"R2",n:"实验合同及文档冻结",s:"通过",c:"success"},{r:"R3",n:"实现与控制套件审查",s:"通过",c:"success"},{r:"R4",n:"独立对抗与绕过审查",s:"整改中",c:"warning"},{r:"R5",n:"最终冻结与执行授权",s:"未准入",c:"secondary"}] as a,i}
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
    <text>已完成审查轮次</text>
    <spacer/>
    **3 / 5**
  </row>
  <box height={8} radius="full" background="surface-tertiary" clip>
    <box height={8} radius="full" width="60%" background="#31966C"/>
  </box>
</card>

R4b 仍属于第4轮，不占用第5轮。

| 操作 | 当前权限 |
|---|---|
| R4b 离线整改及模拟对抗 | 允许 |
| 已有工件只读核验 | 允许 |
| 有梯度 Smoke | 禁止，剩余额度0 |
| CTRL 正式训练60分钟 | 禁止 |
| R1 正式训练60分钟 | 禁止 |
| SELECTION 正式池 | 禁止 |
| FINAL 正式留出池 | 禁止 |
| 真实提交与现役替换 | 禁止 |

---

## 十二、机器可读正式裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R4",
  "review_round": 4,
  "required_review_rounds": 5,
  "verdict": "NEEDS_REVISION",
  "reviewed_packet": "SUMO-HE-R4.zip",
  "received_filename": "SUMO-HE-R4(1).zip",
  "reviewed_packet_sha256": "2542f7048f01ce3e1ea97cc1886fd2685fd5bf0916b4a1a28c10008163d1316a",
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "route": "A2_FIXED_WALL_CLOCK",
  "registered_training_seed": 1201,
  "document_gate": "PASSED",
  "implementation_gate": "PASSED",
  "adversarial_gate": "NOT_PASSED",
  "packet_integrity": {
    "zip_members": 58,
    "manifest_members": 57,
    "registered_sha256_matches": 57,
    "registered_sha256_mismatches": 0,
    "missing_members": 0,
    "extra_payload_members": 0,
    "bidirectional_closure": true,
    "verdict": "PASS"
  },
  "independent_execution": {
    "scope": "TARGETED_ADVERSARIAL_REVIEW",
    "execution_environment": "ISOLATED_MOCK_WORKTREE",
    "launcher_absolute_path_substitution": true,
    "synthetic_configuration_and_program": true,
    "mock_uv": true,
    "full_historical_suite_reexecution": false,
    "real_training_calls": 0,
    "formal_simulation_calls": 0,
    "real_submission_calls": 0
  },
  "adversarial_surface_disposition": {
    "P1-R4-01_RECORD_PATH_SUBSTITUTION": "PASS",
    "P1-R4-02_DUPLICATE_AND_CONCURRENT_LAUNCH": "FAIL",
    "P1-R4-03_TERMINAL_AND_RETRY_SEMANTICS": "FAIL",
    "P1-R4-04_FILE_AND_IDENTITY_SUBSTITUTION": "FAIL",
    "P1-R4-05_FINAL_TASK_REPLAY": "FAIL",
    "P1-R4-06_PARTIAL_WRITE_AND_ATOMICITY": "FAIL",
    "P1-R4-07_SUBMISSION_AUTHORIZATION_BYPASS": "FAIL"
  },
  "condition_disposition": {
    "P1-R4-01": "CLOSED",
    "P1-R4-02": "NOT_CLOSED",
    "P1-R4-03": "NOT_CLOSED",
    "P1-R4-04": "NOT_CLOSED",
    "P1-R4-05": "NOT_CLOSED",
    "P1-R4-06": "NOT_CLOSED",
    "P1-R4-07": "NOT_CLOSED"
  },
  "independent_dynamic_findings": {
    "R4-T01": {
      "case": "FORMAL_RECORD_PATH_OVERRIDE",
      "actual_exit": 2,
      "verdict": "PASS",
      "previous_false_accept_closed": true
    },
    "R4-T02": {
      "case": "DETACHED_CTRL_REENTRY_BEFORE_STATUS_PUBLICATION",
      "first_launcher_exit": 0,
      "second_launcher_exit": 0,
      "expected_ctrl_mock_calls": 1,
      "actual_ctrl_mock_calls": 2,
      "record_override_used": false,
      "formal_record_deleted_between_calls": false,
      "status_published_by_mock": false,
      "verdict": "FALSE_ACCEPT_REPRODUCED"
    },
    "R4-T05": {
      "case": "EMPTY_RUNNING_TASK_TO_PASS",
      "initial_state": "RUNNING",
      "valid_completed_task_count": 0,
      "required_task_count": 320,
      "requested_terminal": "PASS",
      "actual_terminal": "PASS",
      "actual_exit": 0,
      "verdict": "FALSE_ACCEPT_REPRODUCED",
      "real_submission_attempted": false
    }
  },
  "source_confirmed_gaps": [
    "NO_DURABLE_PER_ARM_PRELAUNCH_CONSUMPTION_CLAIM",
    "NO_EXECUTION_INSTANCE_BINDING_FOR_TERMINAL_STATUS",
    "INCOMPLETE_BASELINE_AND_FINAL_RESULT_IDENTITY_BINDING",
    "COMPLETE_ENTRY_ACCEPTS_UNVALIDATED_TASK_KEYS",
    "TERMINAL_PASS_LACKS_FROZEN_COMPLETION_SET_CHECK",
    "FINAL_STATE_UPDATES_USE_DIRECT_OVERWRITE",
    "R5_AUTHORIZATION_NOT_BOUND_TO_APPROVED_EXECUTION",
    "SELECTION_ELIGIBILITY_NOT_INDEPENDENTLY_REDERIVED",
    "NO_PRE_SUBMISSION_SINGLE_CONSUMPTION_CLAIM"
  ],
  "passed_adversarial_surface_count": 1,
  "unresolved_adversarial_surface_count": 6,
  "independently_reproduced_new_false_accept_count": 2,
  "open_conditions": [
    "P1-R4-02",
    "P1-R4-03",
    "P1-R4-04",
    "P1-R4-05",
    "P1-R4-06",
    "P1-R4-07"
  ],
  "required_remediation_groups": [
    "DURABLE_ATTEMPT_AND_TERMINAL_IDENTITY",
    "TRANSACTIONAL_FINAL_TASK_AND_RESULT_CLOSURE",
    "BOUND_AUTHORIZATION_SELECTION_AND_SUBMISSION_CLAIM"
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
  "next_gate": "R4b_ADVERSARIAL_REVIEW",
  "next_review_consumes_round_5": false
}
```

**最终裁决：R4 NEEDS_REVISION，P1-R4-01 正式关闭，进入 R4b，不进入 R5。**

下一轮最重要的不是继续增加外围布尔判断，而是把一次性训练消费、FINAL 任务状态转换和提交授权分别建立在可验证的持久记录之上。尤其是本轮已经实证的两项反例——CTRL 无 status 重复发射、FINAL 零任务直接 PASS——必须进入永久回归套件。