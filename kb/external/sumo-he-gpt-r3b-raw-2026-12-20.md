# DuckBench Sumo · H-E 第 3 轮补审裁决（R3b）

<card gap={3}>
  <row align="center">
    <badge color="warning">NEEDS_REVISION</badge>
    <spacer/>
    <caption>DUCKBENCH-SUMO-HE-R3b</caption>
  </row>
  <title size="xl">设计维持批准，四项证据冲突解除，实现门尚未通过</title>
  <grid columns={3}>
    <grid-item>
      <caption>本轮新增关闭</caption>
      <title size="2xl" color="success">2/7</title>
    </grid-item>
    <grid-item>
      <caption>累计关闭</caption>
      <title size="2xl">3/8</title>
    </grid-item>
    <grid-item>
      <caption>剩余阻断</caption>
      <title size="2xl" color="warning">5</title>
    </grid-item>
  </grid>
  <box direction="row" height={9} radius="full" clip gap={0}>
    <box background="#31966C" width="37.5%"/>
    <box background="#D5A047" width="62.5%"/>
  </box>
  <divider/>
  <row>
    <text>R2 文档门</text>
    <spacer/>
    <text color="success" weight="medium">PASSED</text>
  </row>
  <row>
    <text>find 矛盾根因</text>
    <spacer/>
    <text color="success" weight="medium">ACCEPTED</text>
  </row>
  <row>
    <text>SMOKE-01 合规报告</text>
    <spacer/>
    <text color="success" weight="medium">ACCEPTED</text>
  </row>
  <row>
    <text>R3 实现门</text>
    <spacer/>
    **NOT_PASSED**
  </row>
  <row>
    <text>R4 对抗复审</text>
    <spacer/>
    **PENDING**
  </row>
</card>

**本轮主要阻断已经从实验设计和技术矛盾，转变为实际审查工件的可访问性问题。** 不要求重新设计实验，不要求新增训练，不要求再次冒烟。

我实际检查了当前可访问的文件环境，没有找到 `SUMO-HE-R3b.zip`、`final_task_guard.py` 或你所描述的工作树，也没有发现可用的 GitHub 仓库连接工具。当前 `/mnt/data` 下只有两份此前的粘贴文本。

你提供的本地 worktree 名称、HEAD `08542a7` 和 31 文件哈希名册可以作为定位及身份登记证据，但不能替代文件原件。尤其是工作树还有 35 个本地补丁，仅凭 HEAD 也不能复原实际运行环境。

因此，本次按照**已经实际看到的证据关闭相应条件，不把仓库中声称存在但尚未取得的实现当作已独立核验**。

---

## 一、七项整改逐条裁决

| 编号 | R3 状态 | R3b 裁决 | 判定依据 |
|---|---|---|---|
| P1-R3-01 | PARTIAL | <badge color="warning">NOT_CLOSED</badge> | find 文档矛盾解除，push 报告合理；缺逐 tick 原始 trace 与 face 有效指令证据 |
| P1-R3-02 | PARTIAL | <badge color="success">CLOSED</badge> | 完整 unified diff 与完整 SHA-256 支持源配置唯一 HOST 差异 |
| P1-R3-03 | PARTIAL | <badge color="warning">NOT_CLOSED</badge> | 测试数量冲突解除，评分器源码与逐例 JSON 尚不可访问 |
| P1-R3-05 | PARTIAL | <badge color="warning">NOT_CLOSED</badge> | 数值已知答案正确，尚需核实实际配对、容差和异常传播实现 |
| P1-R3-06 | PARTIAL | <badge color="warning">NOT_CLOSED</badge> | seed checker 输出修正接受，launch 与 run_record 未实际取得 |
| P1-R3-07 | PARTIAL | <badge color="success">CLOSED</badge> | 时间、TS 配置、节点覆盖边界及隔离披露满足本轮冒烟报告要求 |
| P1-R3-08 | NOT_CLOSED | <badge color="warning">NOT_CLOSED</badge> | 准入设计改善，真实 guard、状态机与提交入口仍不可审查 |

P1-R3-04（官方 invalid 判定器合同）保持 CLOSED，不重新打开。

本次关闭属于相应证据范围内的关闭；已经关闭的源配置比较和冒烟披露不需要在下一轮重新撰写说明。

---

## 二、上一轮四项证据冲突的处理

| 冲突 | R3b 处理 | 裁决 |
|---|---|---|
| FIND_FEED_CONTRADICTION | 更正文档；三阶段 params/feed 语义一致性登记 | CLOSED |
| NINE_NODE_COVERAGE_UNSUPPORTED | 撤销九节点全部经过的断言，改为具名访问计数 | CLOSED |
| SEED_CHECKER_EXCLUDED_CARDINALITY | 修正 64、32、96 的集合语义 | CLOSED |
| CONTROL_SUITE_HEADER_COUNT_MISMATCH | 统一为 30+23+30=83 | CLOSED |

这里的 CLOSED 是指原有材料矛盾已经解决，并不等同于全部相关程序已完成独立执行验证。

### 2.1 find 根因：接受为文档转写错误

本轮提供的登记关系中：

```text
program.plain.json
d844c1d2ad5edb6c4bc2bc995bc53a9529b5c07fce26907911f099585f3694b1

submission program.json
d844c1d2ad5edb6c4bc2bc995bc53a9529b5c07fce26907911f099585f3694b1
```

两项登记哈希完全一致，并与 R2c 提供的 program.json 哈希一致。

结合 R2c 明确存在的 find.feed，以及 R3b 对四个节点三阶段语义相等的登记，当前最合理的解释确实是 R3 的 trace 文档转写错误，而非编译或导出丢失 feed。

正式采用以下更正后的有效指令预期：

| 节点 | raw vx | raw wz |
|---|---|---|
| home | 0.19 / −0.16 / 0 | cb 驱动 |
| face | 0 | ob 或 fresh 驱动 |
| push | 0 | clamp(2·ob) |
| find | 0 | ob<0 时 −0.6，否则 +0.6 |

**不要求修改程序，不要求增加对照臂。**

### 2.2 seed checker：修正后的数量关系成立

<card gap={3}>
  <title>历史暴露与正式池隔离</title>
  <caption>历史保守暴露并集：96 个种子</caption>
  <box direction="row" height={32} radius="md" clip gap={0}>
    <box width="66.6667%" background="#8A96A8" align="center" justify="center">
      <text color="#ffffff" weight="medium" size="sm">EXCLUDED 64</text>
    </box>
    <box width="33.3333%" background="#D09A39" align="center" justify="center">
      <text color="#ffffff" weight="medium" size="sm">DEV 32</text>
    </box>
  </box>
  <row>
    <text>SMOKE practice 独立登记</text>
    <spacer/>
    **0–7**
  </row>
  <divider/>
  <row>
    <text>SELECTION ∩ 历史暴露</text>
    <spacer/>
    <text color="success" weight="medium">0（报告值）</text>
  </row>
  <row>
    <text>FINAL ∩ 历史暴露</text>
    <spacer/>
    <text color="success" weight="medium">0（报告值）</text>
  </row>
  <row>
    <text>SELECTION ∩ FINAL</text>
    <spacer/>
    <text color="success" weight="medium">0（区间核算）</text>
  </row>
</card>

实际冻结区间的基数与修正输出一致。practice 0–7 与所有正式池分开登记也是合理的。

P1-R3-06 的后续审查不再纠缠这一报表措辞，而集中在启动、冻结以及实际执行绑定。

---

## 三、P1-R3-01：Raw runtime trace 复核

### 3.1 push.vx=0 的报告获得进一步支持

你提供的连续 150 tick 观察结果：

```text
effective_command.vx = 0.0
effective_command.wz = 0.4553 → -0.042
```

与修订后的静态代码解释相容。

这比上一轮仅依靠 `Actor.feed()` 的源码片段更有价值，因为它报告了连续运行时行为，而非仅列举一个初始化状态。

本轮维持前述定性：

> raw 与 walk-stand 的 push 指令语义差异属于完整宿主训练配方的内在差异，不构成推翻 A2 的理由。

但不能进一步推断该策略已经学会主动发力或有效接触控制。

### 3.2 当前 trace 有两项需要解释的地方

根据报告的直方图，我独立加总得到：

<card gap={3}>
  <title>实际报告的 trace tick 分布</title>
  <title size="2xl" tabularNums={true}>2,000 ticks</title>
  {#each [{n:"push",v:1250},{n:"home",v:650},{n:"open",v:40},{n:"settle",v:30},{n:"find",v:30},{n:"face",v:0}] as a}
    <row align="center">
      <box width="48px">
        <text size="sm">{a.n}</text>
      </box>
      <box flex={1}>
        <box height={12} radius="sm" background="surface-tertiary" clip>
          <box height={12} radius="sm" background={a.n==="push"?"#31966C":"#658DBD"} width={`${a.v/1250*100}%`}/>
        </box>
      </box>
      <box width="92px">
        <text size="sm" textAlign="end" tabularNums={true}>{a.v} · {(a.v/20).toFixed(1)}%</text>
      </box>
    </row>
  {/each}
  <caption>根据本次提交的节点直方图计算，不是从原始 runtime_trace.json 重提取。</caption>
</card>

**第一，face 未出现在本次 runtime trace 直方图中。** 先前 medium reload 中 face 被访问八次，能够证明节点路径进入的报告，但不能自动证明该节点的 effective command 与策略观测一致。

**第二，时间口径需要更正。** 如果每 tick 为此前合同中的 0.02 秒，则：

\[
2000\times0.02=40\text{ s}
\]

而不是本轮材料所写的：

\[
21\times2=42\text{ s}
\]

这可能只是 21 秒的请求上限与每局 20 秒正常终止之间的区别，也可能是日志只记录有效比赛时段。当前不能据此判定运行错误，但应该以原始时间戳澄清。

### 3.3 关于未捕获 ob/cb 的裁决

**不强制要求通过 intrusive instrumentation 修改 kit 核心来暴露 let 状态。**

如果现有解释器本身不暴露 ob/cb，允许采用以下替代证据：

- 提供实际 tick 的 command base、feed 计算结果、effective command 和策略输入对应槽位。
- 同一节点连续多个 tick 显示未覆写维度稳定、覆写维度变化。
- 通过独立的离线表达式测试验证 find 的正负分支，以及 face 的 fresh 分支。

不能仅凭 wz 序列发生变化，证明其精确满足 `clamp(2·ob)`。变化只能支持动态驱动存在，不能独立验证表达式的输入与数值计算。

下一次首先提交现有 `runtime_trace.json` 和 `trace_runtime.py`。如果已有数据仍无法覆盖 face，可以在原授权区间使用已有冒烟导出进行无梯度补证，无需重新训练。

---

## 四、P1-R3-02：配置差异正式关闭

本次提供的完整 unified diff 对 CTRL 与 R1 的数值配置差异展示为：

```diff
 PROGRAM = "programs/sumo-roles.json"
 TRAINED_NODE = ["home", "face", "push", "find"]
 WARM_START = "alpha_walking"
+HOST = "raw"
 INIT_STD = 0.1
 LR = 1e-4
 LR_FIXED = 5e-5
```

其余显示的差异为 docstring 与注释。

R1 与 SMOKE 的实际配置差异为：

```diff
-TS_EVAL = dict(enabled=True, seeds="100-131",
-               every_s=60.0, nice=10,
-               select="best", final=True)
+TS_EVAL = dict(enabled=False)
```

上述差异符合既定实验设计及 SMOKE-01 授权约束。三个配置的完整 SHA-256 也与前一轮提供的前缀保持一致。

因此，**P1-R3-02 CLOSED，限于源配置差异审查。**

有一个需要在正式记录中保持精确的表述：CTRL 的 HOST 在源配置中是 absent，R1 是显式 raw。CTRL 实际解析为 walk-stand 仍依赖当前工作树默认值。这应当由 R3-06 的实际执行配置快照确认，不需要重新打开配置设计条件。

---

## 五、P1-R3-03 / 05：评分与 Δd

### 5.1 控制套件数量已经闭合

<card gap={3}>
  <caption>提交方报告的离线控制结果</caption>
  <row align="center">
    <title size="2xl" color="success">83 / 83</title>
    <spacer/>
    <caption>尚未独立执行</caption>
  </row>
  {#each [{n:"score_panel",v:30},{n:"final_task_guard",v:23},{n:"admission_and_deltad",v:30}] as a}
    <box gap={1}>
      <row>
        <text size="sm">{a.n}</text>
        <spacer/>
        **{a.v}/{a.v}**
      </row>
      <box height={7} radius="full" background="#31966C"/>
    </box>
  {/each}
</card>

计数关系正确：

\[
30+23+30=83
\]

从两个版本名册对比，还能确认：

| 文件 | R3 → R3b 登记状态 |
|---|---|
| score_panel.py | 哈希不变 |
| test_score_panel.py | 哈希变化 |
| arm_admission.py | 哈希不变 |
| diag_delta_d.py | 哈希变化 |
| final_task_guard.py | 哈希变化 |
| test_final_task_guard.py | 哈希变化 |
| test_admission_and_deltad.py | 哈希变化 |

这与本轮主要修改测试、诊断和执行保护的叙述相容。

但是，结果 JSON 只有哈希，没有其内容；测试源码同样只有哈希。因此数量矛盾可以关闭，评分实现本身仍需阅读。

### 5.2 配对 Δd 已知答案：数学复核通过

给出的合成样本：

| 样本 | base | cand | cand−base |
|---|---:|---:|---:|
| 1 | 0.00 | 0.09 | +0.09 |
| 2 | 0.10 | 0.10 | 0.00 |
| 3 | 0.11 | 0.01 | −0.10 |

各重复四次后，共 12 对。

正确配对统计为：

\[
\operatorname{median}(cand-base)=0
\]

错误的边际中位数相减为：

\[
0.09-0.10=-0.01
\]

你的已知答案正确，这个反例确实能够区分两种实现。

### 5.3 尚需确认：`tol=1e-6` 的适用范围

R2 冻结的决策一致性容差使用 `1e-9`，本次则声明 3cm 分类使用 `1e-6`。

两者不能在未解释的情况下混用。

例如当：

\[
|dd|=0.0300005
\]

| 判断规则 | 分类 |
|---|---|
| `0.03 + 1e-9` | 超出平局带 |
| `0.03 + 1e-6` | 仍在平局带内 |

这不是要求禁止轨迹浮点容差，而是区分实际官方判决与诊断解码误差。

可接受的处理是：官方比赛结果始终取官方 JSON，轨迹解码存在边界不确定性时明确标记；不能用较宽诊断容差重新定义官方结果，也不能静默改变此前冻结的一致性合同。

如果 `1e-6` 仅用于合成 float32 测试的数值近似断言，则不存在合同回退。当前需要实际源码才能确认属于哪一种。

---

## 六、P1-R3-06：启动、冻结与补丁身份

本轮声明增加完整 SHA-256、`.launch.lock` 和 `check_backend()`，方向正确。但存在一个实际的证据缺口：

**31 文件名册中尚未包含 run_record.json 实例及 launch dry-run 原始记录。**

即使仓库中已经有这些文件，本次提供的权威登记表也没有覆盖它们。

此外，本轮首次明确披露存在 35 个长期工作树补丁，使正式运行时身份不能只由：

```text
HEAD = 08542a7
kit_version = 1.31.2
```

两项决定。

不要求提交全部无关补丁历史，也不要求恢复到干净官方 kit。建议直接登记当前实际使用的工作树身份：

```json
{
  "kit_version": "1.31.2",
  "git_head": "<full-commit-sha>",
  "dirty_worktree": true,
  "tracked_patch_sha256": "<full-sha256>",
  "runtime_source_manifest_sha256": "<full-sha256>",
  "training_seed": 1201,
  "required_backend": "MLX"
}
```

其中运行时关键源码至少覆盖实际使用的 program、env、train、metrics 以及配置解析路径。若存在未跟踪但参与执行的文件，同样纳入登记。

这是本次针对已经披露的实际运行环境采取的身份绑定要求，不是新增实验因素。

### 后端检查另一个必须核对的边界

仅检查：

```python
summary.get("mlx_fallback") is None
```

在逻辑上并不能证明 learner 是 MLX，因为字段缺失也可能返回 None。

应当确认实现至少核验实际 learner、fallback 字段存在及其合法类型、训练终止原因和 summary 与当前 run 身份的对应关系。

当前没有看到 `check_backend()` 源码，不能断言现有实现存在该漏洞，也不能认定它已经关闭。

---

## 七、P1-R3-07：SMOKE-01 正式关闭

本次对节点覆盖的处理已经符合诚实证据披露要求。

| 节点 | medium reload 报告 | 证据状态 |
|---|---:|---|
| open | 8/8 | NAMED_OBSERVED |
| settle | 8/8 | NAMED_OBSERVED |
| home | 8/8 | NAMED_OBSERVED |
| face | 8/8 | NAMED_OBSERVED |
| push | 8/8 | NAMED_OBSERVED |
| find | 2/8 | NAMED_OBSERVED |
| spin_l | 未具名 | NOT_CONFIRMED |
| spin_r | 未具名 | NOT_CONFIRMED |
| recover | 未具名 | STATIC_ONLY |

对于 `…2 more`，更准确的说法是未确认具体身份，而不是证明两个 spin 节点一定未执行。当前采用保守未确认口径是可以接受的。

我不要求为了制造 recover 节点访问而刻意进行摔倒模拟。此次冒烟的核心目标是技术导出及重载验证，而不是完成全部比赛状态空间覆盖。

同时接受以下报告信息：

| 合规项 | 处理 |
|---|---|
| 一次训练发射 | 接受报告 |
| 62.2 秒训练窗 | 接受迭代边界解释 |
| 84.9 秒 setup | 接受单独计时 |
| MLX、无 fallback | 接受报告 |
| TS_EVAL 禁用 | 与配置 diff 一致 |
| checkpoint 隔离 | 接受当前隔离声明 |
| 新增梯度训练额度 | 0 |

**P1-R3-07 CLOSED。**

但建议继续只读保留现有冒烟工件，直到 P1-R3-01 完成 runtime trace 核验。关闭合规条件不意味着允许重新使用该模型训练或部署。

---

## 八、P1-R3-08：自动提交与 FINAL 状态机

四个不变量的整改方向均正确，但仍有两个实现层面的关键问题不能通过摘要作出结论。

### 8.1 `recompute_hash_of` 是否属于强制路径？

你描述的是：

> recompute_hash_of 参数对待提交工件重算 sha256。

需要核实实际代码是否存在这样的可选绕过：

```python
if recompute_hash_of is not None:
    verify_hash(recompute_hash_of)
```

如果实际提交入口能够不传该参数，而其他声明字段保持相等，则真实工件绑定仍可能失效。

相反，如果该参数在真实提交路径强制存在、文件缺失即拒绝、实际完成复算，那么该设计可以接受。

这不是已经确认的漏洞，是本次必须查阅实现的分支。

### 8.2 FINAL task key 使用 SHA-256 前 16 位

当前任务键为：

```text
{panel}|{opponent_identity}|{seed}:{side}|{export_sha256[:16]}
```

这比裸 seed × side 明显改善，但前 16 位只代表 64 bit 身份。

我的裁决不是简单要求所有显示键都必须使用完整字符串，而是：

**允许任务键使用短前缀作为索引，不允许短前缀成为唯一身份校验依据。**

如锁定清单分别保存完整 export SHA-256，并且 begin、resume、complete、terminal 每个入口均验证完整哈希，则短索引可以保留。

如果实际任务身份只凭前 16 位判断，则应改成完整哈希。

### 8.3 12 项 REQUIRED_GATES 必须与冻结语义逐项对应

本轮首次披露 12 项强制门名册，但尚未展示其名称和生成规则。

由于研究门、G6 和 Δd 均为非部署硬门，而 G5 又有 camper/hard 两个独立子门，单看“12 项”无法确认其是否正确覆盖冻结合同。

需要看到实际名册，以及每项如何从候选、基线和 FINAL 结果生成，防止两类错误：

- 漏掉冻结硬门，但程序内部固定名册与自身输出仍然彼此一致。
- 将研究判据或诊断可评估性错误升级为部署硬门。

### 8.4 自动提交调用链仍需实际入口代码

<card gap={2}>
  <title>当前可确认的执行保护范围</title>
  {#each [{n:"严格布尔与非空门名册",s:"设计接受",c:"#31966C"},{n:"候选及锁定身份重算",s:"待源码核验",c:"#CA943A"},{n:"320 项 FINAL 任务闭包",s:"待源码核验",c:"#CA943A"},{n:"Owner / R5 授权记录绑定",s:"待源码核验",c:"#CA943A"},{n:"实际提交入口不可绕过",s:"待调用链核验",c:"#CA943A"},{n:"真实 entry 替换",s:"未授权",c:"#B75E59"}] as a,i}
    <row align="center">
      <box background={a.c} size="9px" radius="full"/>
      <box flex={1}>
        <text size="sm">{a.n}</text>
      </box>
      <text color={a.c} size="sm" weight="medium">{a.s}</text>
    </row>
    {#if i!==5}<divider color="subtle"/>{/if}
  {/each}
</card>

特别需要区分 `submit-gate` 仅输出一个 PASS/FAIL，还是实际提交执行器必须经过这个 gate。

如果真实提交入口尚未编写，可以直接声明 `SUBMISSION_EXECUTOR_NOT_IMPLEMENTED`，不应以纯函数通过代替端到端执行保护通过。

在 R5 前两个授权字段保持 false 是正确的，可以用隔离的合成授权和 mock submitter 检查调用链，不允许使用真实 entry 测试。

---

## 九、R3c 最小收件要求：只补实际文件，不再增加设计工作

下一轮请**直接上传 ZIP 文件本体**，而不是继续展开更长的证据摘要。

现有 31 文件名册可以直接作为基础，不需要重新组织一套文档。

<card gap={3}>
  <row align="center">
    <icon name="file-archive" size="2xl" color="secondary"/>
    <box flex={1} gap=0>
      **SUMO-HE-R3c.zip**
      <caption>现有 31 文件 + 必要执行证据</caption>
    </box>
  </row>
  <divider/>
  {#each [{n:"01",t:"实际源码与测试文件",d:"现有名册中的 scripts、launch.sh、contracts 和配置原件。",p:"R3-03 / 05 / 06 / 08"},{n:"02",t:"实际 runtime trace",d:"runtime_trace.json、trace_runtime.py、四节点命令样本及时间戳说明。",p:"R3-01"},{n:"03",t:"逐例控制结果",d:"三个 results JSON、必要离线 fixtures、执行命令。",p:"R3-03 / 05"},{n:"04",t:"执行冻结记录",d:"dry-run 原始输出、run_record 实例、工作树关键运行时身份登记。",p:"R3-06"},{n:"05",t:"提交调用链",d:"guard 实现、REQUIRED_GATES 名册、实际入口或明确未实现声明、mock dry-run。",p:"R3-08"}] as a}
    <row align="start" gap={3}>
      <box background="surface-tertiary" radius="md" size="31px" align="center" justify="center">
        <text weight="medium" size="sm">{a.n}</text>
      </box>
      <box flex={1} gap={1}>
        **{a.t}**
        <text size="sm">{a.d}</text>
        <caption>{a.p}</caption>
      </box>
    </row>
  {/each}
</card>

不需要上传模型权重、完整历史比赛库、训练数据、访问凭证或整个用户目录。运行时 trace 如较大可以压缩。

本轮没有要求新增控制数量、增加训练臂或改变评分门槛。后续重点是对已完成的工作进行实际独立核验。

---

## 十、正式机器可读裁决

```json
{
  "review_id": "DUCKBENCH-SUMO-HE-R3b",
  "review_round": 3,
  "required_review_rounds": 5,
  "verdict": "NEEDS_REVISION",
  "document_gate": "PASSED",
  "implementation_gate": "NOT_PASSED",
  "research_direction": "APPROVED",
  "experiment_design": "APPROVED",
  "route": "A2_FIXED_WALL_CLOCK",
  "registered_training_seed": 1201,
  "review_scope": "SUBMITTED_TEXT_DIFFS_AND_EVIDENCE_REGISTRY",
  "repository_access": false,
  "review_archive_received": false,
  "independent_control_execution": false,
  "independent_file_hash_recomputation": false,
  "reported_repository_head": "08542a7",
  "reported_local_patch_file_count": 35,
  "reported_manifest_member_count": 31,
  "condition_disposition": {
    "P1-R3-01": "NOT_CLOSED",
    "P1-R3-02": "CLOSED",
    "P1-R3-03": "NOT_CLOSED",
    "P1-R3-04": "CLOSED",
    "P1-R3-05": "NOT_CLOSED",
    "P1-R3-06": "NOT_CLOSED",
    "P1-R3-07": "CLOSED",
    "P1-R3-08": "NOT_CLOSED"
  },
  "newly_closed_count": 2,
  "cumulative_closed_count": 3,
  "unresolved_implementation_conditions": 5,
  "previous_material_evidence_conflicts": {
    "FIND_FEED_CONTRADICTION": "CLOSED",
    "NINE_NODE_COVERAGE_UNSUPPORTED": "CLOSED",
    "SEED_CHECKER_EXCLUDED_CARDINALITY": "CLOSED",
    "CONTROL_SUITE_HEADER_COUNT_MISMATCH": "CLOSED"
  },
  "push_vx_finding": {
    "design_disposition": "ACCEPTED_AS_HOST_RECIPE_DIFFERENCE",
    "reported_runtime_raw_vx": 0.0,
    "runtime_evidence": "REPORTED_NOT_INDEPENDENTLY_VERIFIED",
    "program_change_required": false,
    "additional_training_arm_required": false,
    "isolated_host_capability_claim": "FORBIDDEN",
    "equal_effective_command_claim": "FORBIDDEN"
  },
  "runtime_trace": {
    "reported_total_ticks": 2000,
    "reported_push_ticks": 1250,
    "reported_find_ticks": 30,
    "face_in_supplied_histogram": false,
    "time_accounting": "CLARIFICATION_REQUIRED",
    "intrusive_kit_instrumentation_required": false
  },
  "reported_controls": {
    "score_panel": 30,
    "final_task_guard": 23,
    "admission_and_deltad": 30,
    "total": 83,
    "reported_passed": 83,
    "independently_executed": 0
  },
  "smoke_01": {
    "compliance_report": "ACCEPTED",
    "gradient_launch_allowance_remaining": 0,
    "additional_gradient_training": "NOT_AUTHORIZED",
    "existing_artifact_no_gradient_checks": "AUTHORIZED_SEEDS_0_TO_7",
    "checkpoint_reuse": "FORBIDDEN",
    "retain_isolated_artifacts_until_runtime_review": true
  },
  "automatic_submission": {
    "design_principle": "ACCEPTED",
    "implementation": "NOT_VERIFIED",
    "actual_submission": "NOT_AUTHORIZED"
  },
  "formal_training_authorization": "NOT_AUTHORIZED",
  "selection_pool_consumption": "NOT_AUTHORIZED",
  "final_holdout_consumption": "NOT_AUTHORIZED",
  "entry_replacement": "NOT_AUTHORIZED",
  "r2_reopening_required": false,
  "r4_admission": "PENDING",
  "next_gate": "R3c_OFFLINE_ARTIFACT_VERIFICATION",
  "next_review_consumes_round_4": false
}
```

**最终裁决：R3b 暂不放行 R4，但不再扩大实验设计审查范围。**

当前没有发现足以否决 H-E 的新增技术事实。尤其是 find 矛盾已经有合理解释，push.vx 的处理也维持批准。剩下最有效的工作是把已存在的实现文件真正交付给评审端，完成源码阅读、哈希复算和离线控制复跑，而不是继续用摘要证明源码已经存在。