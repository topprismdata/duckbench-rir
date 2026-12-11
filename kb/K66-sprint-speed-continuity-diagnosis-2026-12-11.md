# K66 · Sprint 挤时间的真实位置：不是速度能力，是速度持续性（2026-12-11）

> 目标：冠军（当前记录 2.17 s @quacker-yyc）。我们官方 2.27 s（r48 `dk3btg8dotam`），本地 best-half **2.2610**、最快种子 **2.2523**。
> 本文全部数字来自 `m0_replay`（32 seeds，8–39）与 `eval_ts`（32 seeds）；口径分离：本地 best-half ≠ 官方 best-12/24。

## 1. 决定性算术：我们自己的速度足以破记录

逐 seed 的区段速度（`/tmp/r48_m0.json`，32 seeds）：

| 区段 | 距离 | 用时 | vx 均值 | vx 最大 |
|---|---:|---:|---:|---:|
| start | 1.0 m | **0.820 s** | **1.275** | 1.316 |
| accel | 1.0 m | 0.440 s | 2.368 | 2.500 |
| cruise | 1.5 m | 0.640 s | 2.488 | 2.586 |
| finish | 1.0 m | 0.400 s | **2.531** | **2.632** |

**关键算术**：若全程以我们**已经达到**的 2.63 m/s 跑完 4.5 m ⇒ **1.711 s**。即：记录 2.17 s 不需要新速度能力，只需要**把已有峰值速度维持住**。

现状是速度沿赛道单调上升（1.28 → 2.37 → 2.49 → 2.53）：前 2 m 平均只有 1.8 m/s。把 start+accel 抬到 cruise 水平即可省 ≈0.35 s。

## 2. 已排除：零训练调参不可行（实测，非常数事实）

| 变体 | best-half | 完赛 | 结论 |
|---|---:|---|---|
| `head_pitch=0.6`（现状） | **2.2700** | 32/32 | 基准 |
| `head_pitch=0.0` | 8.5384 | 15/32 | **步态崩** |
| `head_pitch=-0.3` | 23.1729 | 6/32 | **崩** |
| `head` 覆盖 0.0 / 1.1 / -0.6 / 带 yaw | 23.2 / 30 / 30 / 30 | 6/32 或 0/32 | **崩** |
| 追加 `feed.wz` 纠偏 | 2.2884 | 31/32 | **变差** |

⇒ 头部姿态是策略的**硬耦合**（训练态的一部分），不是可自由调的旋钮；策略已内建航向控制，外挂纠偏是干扰。

## 3. 已排除：加大 speed 奖励无效（20 min 实测）

`configs/sprint/sn_chain_hinge_q24.py`：`w_fast 40→60`、`fast_q 2.35→2.40`，从 r48 best ckpt 续训 20 min（`r50_q24`，23.4M steps，MLX 无回退，train_s 1201 s）：

- 训练侧 reward 由 **28.0 → 31.3（+12%）**；
- TS 时间 **2.2612**（vs r48 2.2610，Δ=+0.0002 s，噪声级）；
- 曲线 12.5M 后停滞（与 r48 同型）。

⇒ **奖励提升与计时脱钩**。与 K59 的记录一致（reward↔speed 仅 r≈0.19 弱相关）。这不是"奖励不够大"，是**该奖励表达不了"维持速度"**。

## 4. 剩余杠杆（按可验证性排序）

| 杠杆 | 依据 | 最小验证 | 风险 |
|---|---|---|---|
| **A. 多相位 + 分段提速**（榜首 Q1 结构）：push→launch→drive/step→accel→stride→finish，每段独立 move | Q1 2.17 s 的公开脚本；本仓 `programs/sprint-phase3.json` 已有雏形 | 需训练 ≥2 个分段 move（每段约 20 min） | G0 门禁（已建，NOT_EVALUABLE） |
| **B. raw host + command 条件化**：`sprint-raw@1` 卡 + `COMMAND_RANGES` 训练 0.45–0.65 速度指令 | `configs/sprint/raw.py` 现成（未训练，7.40 s 起点） | 20–40 min 训练 | 需重训，策略 obs 多 11 维 |
| **C. body/姿态偏置**（Q1 的 `body_0` 槽） | Q1 脚本 | 需 raw host | 上表 §2 显示姿态极敏感，风险高 |
| **D. 追 worst-tail**（Q1 worst 30 s 仍登顶） | 榜首 worst 30.00 s | 无（结构选择） | 只是允许更激进，不直接提速 |

**推荐先 A**：分段是唯一能同时解释"start 慢"与"cruise 掉速"的结构性手段；且 Q1 的公开脚本证明它是 2.17 s 的实现方式。

## 5. 证据与复算

| 文件 | 内容 |
|---|---|
| `/tmp/r48_m0.json` | 32 seeds 区段/遥测（4 s 可重建） |
| `/tmp/g0v/out_hp06/summary.json` 等 | 6 个零训练变体逐 seed 结果 |
| `duck-rl/home/runs/r50_q24/summary.json` | 20 min speed-reward 实验 |
| `duck-rl/configs/sprint/sn_chain_hinge_q24.py` | 本轮实验配置 |
| `r29/gpt-verdicts/gpt-g0-gate-ruling-2026-12-11.md` | 上游 G0 裁决（G0 搁置，另行） |

复算：`duck-rl/.venv/bin/python tools/m0_replay.py --submission submissions/r48_sprint_hinge_long --config configs/sprint/sn_chain.py --seeds 8-39 --json /tmp/x.json`

## 6. 多相位结构惩罚（实测，2026-12-11 追加）

同一 r48 策略，单节点 vs 切成 phase3 三段（launch 0–0.3 / drive 0.3–1.8 / finish）：

| 结构 | best-half | 完赛 |
|---|---:|---|
| 单节点（`sprint-fast.json`） | **2.2700** | **32/32** |
| phase3 三段（三节点同绑 r48） | 2.3355 | **20/32** |

⇒ 切段本身损失 **0.066 s 且跌 12 个种子**。这与 G0 的担忧一致：程序结构改变策略行为。

**机制 `[推断，未实测]`**：候选解释有两条——(a) 节点切换重置 `t_state`（程序信号，restart on every transition）；(b) walk 控制器在切换点重建 kick/控制状态。二者都会让策略遇到训练时未见的输入分布。**本轮未做机制分离实验**，因此不得据此归因到具体一项；要归因需在同一程序上做「只切节点不换 move」与「换 move 不切节点」的对照。

**含义**：多相位不是"把时间切开"就自动变快——必须**同时训练**切换后的恢复行为（这正是 GPT 要求的 CLONE_THEN_PHASE_SPECIALIZE 与 G0 的用意）。零训练切段不可行。

## 7. 段训练的两条操作规则（2026-12-11 实测，比"此路不通"更可复用）

本轮试训 launch 段时先后踩了两个坑，各自都有干净对照。它们不是"某个配置失败"，而是**任何分段训练的流程规则**。

### 7.1 段窗口必须包含能被奖励感知的终点事件，否则梯度枯竭

`configs/sprint/sn_launch_seg.py`：`END_S=1.5`、`end_on_finish=False`，训练节点 `launch`（0–0.3 s）。

| 指标 | 全程 16 万步的表现 |
|---|---|
| `ret` | **恒 11.0**（11.03 / 10.82 / 11.07 / 11.05 …） |
| `metric@end` | **恒 2.56–2.58 m** |
| 变化 | 无 |

机制：1.5 s 窗口内跑不到 4.5 m ⇒ `finish` 与 `fast` 两项**永不触发**，只剩 `progress`，而 progress 在步态平台期饱和 ⇒ 梯度为零。

**对照（同一节点、同一 init、同一 config，只改窗口）** ——`sn_launch_full.py`：`end_on_finish=True`（整场 episode，仍只训练 `launch` 节点）：

| 指标 | 全程 |
|---|---|
| `ret` | **26.7 → 27.1**（缓慢上升） |
| `metric@end` | 4.52 m（跑完全场） |
| `success` | 1.00 |

⇒ **唯一差别是窗口是否包含终点事件**。规则：段训练用整场 episode + 训练节点限定，不要用短窗口硬截。
（代价：整场窗口下首 0.3 s 只占 episode 的 ~13%，信号被稀释；这是可接受的折衷，短窗口的代价是零信号。）

### 7.2 训练内 TS eval 在段训练配置下不可用 ⇒ 盲训

实测日志（两次训练都出现，跨两个 config）：

```
[duck-rl] TS eval of ckpt-8257536.onnx failed (exit 1)
```

根因（手工复现）：`tools/eval_ts.py --policy <ref>` 只接受 **`.mlp.json`**；训练中期的 checkpoint 只有 `.onnx`，`moves.resolve_path` 抛 `FileNotFoundError`。

⇒ 段训练期间**拿不到质量信号**，40 min 相当于盲训。可用的只有训练侧 `ret` / `metric@end`，而 7.1 已证明二者在错误窗口下会静默饱和。

**规避**：段训练不看 in-loop TS eval，改为训练结束后对**导出目录**（含 `policy.mlp.json`）跑多节点评估。多节点用法：程序里已有 `move` 的节点**不能**再传 `--policy`（`Error: node "X" has two policies`），只给没有内置 move 的节点传。

### 7.3 与既有记录的关系

- 7.1 补充 K66 §3（"奖励加大无效"）——那里是**奖励权重**饱和，这里是**窗口**饱和，同一失效类（奖励感知不到目标）。
- 7.2 补充技能 `duckbench-zone-telemetry-diagnostic` 的"multi-phase training reality"段。
- 两条都不改变 §6 的结论（切段本身有代价），但说明：**要评估切段收益，必须先能训出段策略，而段训练有这两个前置条件。**

## 8. 首米假设的方差分解（GPT 要求的最小量测，2026-12-11）

GPT 的审计（`SPRINT-K66-DATA-INTEGRITY-AUDIT`，`INSUFFICIENT_FOR_STRATEGIC_DECISION`）要求先测 `PER_SEED_FIRST_METER_TIME`。用已有 `m0_replay` 数据直接算（r48，32 seeds，零新训练）：

| 量 | mean | sd | 范围 |
|---|---:|---:|---|
| 首米时间 `first_m` | 0.824 s | **0.011** | 0.800–0.840 |
| 总时间 `total_t` | 2.305 s | **0.019** | 2.260–2.360 |

**corr(first_meter, total) = 0.384，R² = 0.147**（n=32）。

### 这意味着什么（重要修正）

在我们**自己的 32 个种子里**，首米时间只解释总时间方差的 **14.7%**，且首米 sd（0.011 s）比总 sd（0.019 s）还小。
⇒ 首米快慢**几乎不决定**同一策略不同种子之间的名次差异。

### 与既有记录的张力（必须显式列出，不得静默择一）

| 记录 | 主张 | 本轮量测 |
|---|---|---|
| K55 / K66 §1 | "首米占时间赤字 86%" | 该 86% 是**跨策略**的算术推演（把 sn3 的首米时间换成冠军的），不是**同策略跨种子**的方差分解。两者问的不是同一个问题。 |

⇒ 修正表述：首米是**跨策略**的赤字主因（若真能把它压到冠军水平，收益大），但它**不是**同策略种子间差异的解释。任何以"优化首米"为名的干预，必须先在**跨策略对照**上证明确实压缩了首米时间；仅在同一策略的种子上调首米不会改变总时间。

### 仍未回答的问题（GPT 指出的核心缺口）

`为什么我们的鸭子还是比冠军慢`——这需要**冠军的逐 seed 数据**，而公开 duckscript 不含权重（WEB-09），无法直接量测。可用的只有：
1. 冠军公开的 24 次官方成绩（2.17 s best-12/24，worst 30 s）；
2. 其程序结构（五段 + `body_0` 槽 + `feed.wz` 纠偏）。

⇒ **现状**：我们能解释"我们自己的种子差异"（14.7%，首米），但不能解释"我们 vs 冠军"的 0.10 s 差距来源。这是 GPT 判 `INSUFFICIENT_FOR_STRATEGIC_DECISION` 的直接理由。

## 9. 双层裁决首次应用：r52 launch 段训练（2026-12-11）

按 GPT 方法论咨询（`r29/gpt-verdicts/gpt-method-consultation-2026-12-11.md`，`Q5 = STRUCTURAL_REVISION_REQUIRED`）的两维表，对 r52 做第一次正式裁决。

### 9.1 实验身份（补齐 GPT 要求的字段）

| 字段 | 值 |
|---|---|
| `hypothesis_id` | H-launch-specialise |
| 机制假设 | 训练 launch 段（0–0.3 s 专用策略）能压缩起步加速时间 |
| 预期方向 | best-half 下降 ≥ 0.0129 s（GPT 给的 16-seed MDE） |
| 否证条件 | 机制未发生（launch 段行为不变）**或** 机制发生但整体不改善 |
| `control_id` | r48_sprint_hinge_long（单节点，2.2610 本地 / 2.27 官方） |
| 配置差异 | PROGRAM phase3-r48；TRAINED_NODE launch；BASE_STRATEGY=r48；整场 episode |
| 初始权重 SHA | r48 ckpt（同 control） |
| 训练 seed | 1201（与 control 相同） |
| 执行 | 54,050,816 步 / train_s 2401.9 / MLX 无回退（`MLX learner failed` 计数 0） |
| 异常 | **训练内 TS eval 全部失败**（`.onnx` vs `--policy` 只收 `.mlp.json`）⇒ 40 min 盲训 |
| 导出缺陷 | `submission.json` 混入 `run` 节点 base move，而 program 无 `run` 节点 ⇒ 首次评估 `Error: no node "run"`；删该条目后可用 |

### 9.2 机制层：launch 段行为**改变了**

`duckbench probe`（同 control，仅换 launch 节点候选，32 seeds）：

| launch 候选 | best-half | 完赛 |
|---|---:|---|
| r48 policy | 2.335 | **20/32** |
| r52 policy（训练后） | 2.368 | **27/32** |

⇒ 训练**确实改变了 launch 段**：完赛率 20→27（更稳健），但该段本身慢了 0.033 s。

### 9.3 成绩层：整体**未改善**

`eval_ts --submission submissions/r52_launch_full`（32 seeds，删无效 move 后）：

| 结构 | best-half | 完赛 |
|---|---:|---|
| r48 单节点（control） | **2.2700** | **32/32** |
| r52 三段（launch=trained） | 2.37 | 27/32 |

⇒ 差 **0.10 s**，且跌 5 个种子。

### 9.4 裁决（二维表第二行）

| 机制 | 成绩 | 获得的知识 |
|---|---|---|
| **发生** | **未改善** | launch 段可以训得更稳健（完赛率 +7），但稳健的代价是慢；**起步段的瓶颈不是稳健性，是速度** |

**这不是"launch 训练无效"**（旧二分类会这么写），而是"训练达成了它被奖励的目标（少摔/稳），但该目标不是计分瓶颈"。

### 9.5 对下一步的直接含义

1. 若要训练 launch 段，**奖励必须显式奖励速度/时间**，而不是只奖励"跑完全程"——本轮用的是整场奖励，其中 `finish`/`fast` 项在 0.3 s 的 launch 节点上几乎不产生梯度（节点只有 0.3 s，但 episode 是整场；策略在 launch 段看不到终点）。
2. 更强的结论：**切段本身损失 0.066 s**（§6），而 launch 段可压缩的空间经 §8 量测只有约 0.011 s sd ⇒ **即使完美训练 launch 段，净收益也可能为负**。
3. ⇒ 多相位路线在当前证据下**不是冠军路径**。要拿 0.09 s，必须改变"速度持续性"本身（§1），而不是靠切段分配。

### 9.6 方法论变更（本轮的真正产出）

采纳 GPT 的四表账本与双层裁决，**研究单位从 Run 提升为 Hypothesis**。最小必记字段：
`hypothesis_id` / `control_id` / `falsification_rule` / 机制遥测 / Δ+CI+MDE(0.0129 s) / 知识更新。
缺这三项的实验，只能算运行，不能算实验。
