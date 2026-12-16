# Sprint R10 最终预注册合同（FROZEN v2，2026-12-15）

冻结依据：GPT 六轮评审收口（R6 GO / APPROVED_FINAL，`gpt-review-r6-verdict.md`）。

**v2 冻结注记（发射前 blocker 修复）**：初版冻结后、发射前自查发现暴露仪表真实
Δr 低计 3×（exp_step 漏乘 config 项内 w_prog=3.0，只用 curriculum 权重 1.0）。
已修复：train.py 导出 DUCK_R10_PROG_COEF + exp_step 两因子；单测重跑 21/21 +
36/36；短冒烟无异常。**无任何训练发射发生在 v1 冻结与 v2 修复之间**，v1 未被花费。
E_B≥0.01 暴露强度门按修复后口径执行。

输入件哈希（v2 冻结时点）：
- PROPOSAL-draft.md（v4 设计稿）sha256 29523739d8d6d3de3adf10a72d8e55171510b479e24edc7bdf66b219cc128f16
- PREREG-PATCH.md（合同补丁，含 blocker 修复）sha256 ad6350b4ff7032d11eaa609c97aadb488bcfc0a439c70f34f5e48c03bcab5e82
- r10_clip25f.py sha256 8db77230fafafb470ab633082f91a37ba7d8a0a0df1a9a561807da830e5c8221
- r10_clip28f.py sha256 8bba1724bc9503dce9d5aae90be1d4833a2d159a1127400ad7fa326885608bb2
- lab/learn.py（exp_step 修复版）sha256 5dbcb2cc5ff40232804cb8b91f9edfe09997071a5c38007306d13be79ebca524
- train.py（系数导出版）sha256 0d08bdd780770fb70e62539acc6dc1900b73b5b40082d0adbf1b98dee2611237
- CALIBRATION-PREREG.md + 执行记录（r10-calib-1999，零暴露，设计值保留）

冻结后禁止就地改写；任何偏离走勘误段。执行授权见 R6 判决留档。

---

# 第一部分：设计方案（v4）


日期：2026-12-15。
修订史：v0 初稿 → v1 采纳 6 条内部意见 → v2 A3 措辞 + INCONCLUSIVE 护栏 →
v3 采纳 GPT 五轮评审（REVISE）8 项整改 → **v4 采纳 GPT R2 确认轮（REVISE，
`gpt-review-r2-canonical.md`）6 项 P0 必改**：真实奖励差 Δr(v) 与可执行暴露判据
（P0-1）、技术有效性与干预信息量拆门（P0-2）、机制三分法 + finish_t 符号修正 +
非劣效边界写死（P0-3）、竞技替代门数学口径（P0-4）、resolved config 全量冻结 +
等剂量披露 + MLX 设备身份（P0-5）、8-39 重定性 + 双层指标（P0-6）；P1-08 补
剂量账本（A/B 各 +30 追加、墙钟 4 h 硬上限）与追加资格限定。
本文是方案草案，不是预注册。冻结 prereg 前禁止任何 simulate / 训练发射。

## 0. 现状与缺口（全部实测）

- 官方榜：#1 2.169155 / #2 2.170867 / #3 我方 **2.217350**（`4kbudvner71w`）。
  缺口 48.195 ms；#1 与 #2 仅差 1.712 ms，改善 <46.483 ms 不改变名次。
  **达标线 ≤2.25 s 已过（超目标 32.65 ms）。**
- 缺口分解（r9 prereg §1.1）：巡航段 1.0–4.0 m 携带几乎全部缺口
  （+16.4/+9.5/+14.8 ms），最后半米 +2.3 ms。
- 巡航速度分布（r9 prereg §1.2）：我们 mean 2.418 / >2.5 占 39.6%，冠军 2.460 / 52.2%；
  现役 clip(fwd,−0.5,2.5) 削平 39% 巡航样本。
- 步频：冠军 3.37 Hz vs 我们 3.17 Hz。

## 1. 已关闭面与证据等级

（v3 §1 保留，P1-07 已 ADDRESSED：CLOSED_TESTED_SCOPE / ANALYTICAL_DEPRIORITIZED /
SEARCH_NEGATIVE / SELECTION_BIAS_CONFIRMED / BUDGET_CLOSED 分级；A3 = 跨实验方向
一致性证据，2 有效复现 + 1 VOID，BUDGET_CLOSED；r65 具体 run ID 台账为非阻断档案项。）

## 2. Face A — formative clip bounded probe（本轮唯一训练面）

**定位**（GPT R2 §2 冻结表述采纳）：研究问题 = 在 stock walker 的 formative 阶段，
fwd clip 上限 2.5→2.8 是否能在相同配方下改变巡航速度分布。证据等级
**SINGLE_TRAIN_PAIR_PROBE_WITH_REUSED_EVAL_PANEL**（8-39 为历史复用面板，见 2.5）。
A3 逃逸是待实测假设，不预设为零。

### 2.1 臂与全量运行冻结（P0-5）

| 项 | 冻结值 |
|---|---|
| warm start | `hurdles-fast-walker@1`（唯一合法；r20 HOLD / 随机 BUDGET_CLOSED / dd1af460 PROHIBITED） |
| 初始权重 | **冻结时写入实际 SHA256**（prereg 附录） |
| 训练 seed | **具体整数，A/B 同 seed**（候选 1201，冻结时定死） |
| 网络 | 61→14 MLP（kit 结构，完整结构配置入 resolved config） |
| 优化器 | fresh 状态（不恢复任何历史优化器/归一化统计）；LR 1e-4、DESIRED_KL 0.01、INIT_STD 0.1 |
| 奖励 | hinge 配方逐项沿用（v3 §2.1 数值不变） |
| **唯一变量** | `progress` 项 fwd clip 上界：A=2.5 / B=2.8；**A/B resolved config 自动 diff，唯一允许差异即此项** |
| 环境/代码 | MuJoCo 环境资产 + duck-rl 代码 commit 哈希入 prereg |
| rollout/batch | kit 默认（数值入 resolved config：env 数、每更新样本数） |
| 剂量 | 各 30 min 墙钟；**同时记录 wall-clock、transitions、optimizer updates、每次更新有效样本数；两臂实际剂量差异如实披露，禁止事后把剂量差解释为 clip 效应** |
| 后端 | MLX；**记录设备身份/计算后端可审计标识**（不只 failures==0）；`minutes`/`stopped:minutes` 违者 VOID |
| checkpoint 选择 | TS band 100-115，每 30 s 一次，select = band 内 best-half finish_t 最小 |
| RNG | Python/NumPy/框架/环境随机数初始化方式入 resolved config |

### 2.2 干预暴露合同（P0-1）

**真实奖励差**（从 reward 实现算，不用几何代理下结论）：
`Δr(v) = r_B(v) − r_A(v)`——同一原始 transition 分别按 A/B 配置计算完整奖励项
（含权重与 /0.02 折算），记录系数与差值；`d(v)=clip(v,−0.5,2.8)−clip(v,−0.5,2.5)`
保留为几何暴露指标；两臂不同轨迹上的 d(v) 不作因果配对解释。

训练期逐 update 记录：① 每次 optimizer update 的有效暴露 transition 数；
② 累计暴露 transition 数；③ 累计 Δr；④ 暴露 episode 数及占比；
⑤ 暴露的时间分布（不只首次暴露）。

**可执行充分暴露判据（预注册，不做事后人工判断）**——B 臂干预区（fwd>2.5）
满足全部三条才算「暴露充分」：
1. 累计暴露 transition ≥ 10⁴（设计值，冻结前用 warm-start 血统首轮 TS 速度分布复核）；
2. ≥ 25% 的 optimizer updates 含 ≥ 1 个暴露样本（持续暴露，排除孤帧）；
3. 暴露 episode 占比 ≥ 20%。
A 臂无此门（A 的贴顶样本由 B 的 Δr 承担对照）。任一不满足 → 干预信息量不足，
判 INCONCLUSIVE_AT_DOSE（不是 VOID）。

### 2.3 判决树（P0-2：技术有效性与干预信息量拆门）

```
门 1 · Technical validity（后端/时长/更新执行/日志与评估完整/MLX 设备身份）
      —不过→ VOID（技术或剂量执行无效）
门 2 · Intervention exposure（§2.2 三条判据）
      —不过→ INCONCLUSIVE_AT_DOSE（有效运行、信息量不足；剂量裁决交 GPT）
门 3 · 机制效应（§2.4 三分法）
      → MECHANISM_POSITIVE / FALSIFY_AT_DOSE / INCONCLUSIVE
门 4 · 竞技效应（§2.6，独立判定）→ EXPLOIT / EXPLORE_ONLY / NO_GAIN / UNRESOLVED
门 5 · 预算裁决（独立记录）→ BUDGET_CLOSE / ELIGIBLE_FOR_EXTENSION
```
三种「失败」不得混用：训练没跑满 30 min = 技术无效；跑满但没进干预区 =
信息量不足；跑满、暴露充分、但效应上界 < MDE = FALSIFY_AT_DOSE。

### 2.4 统计合同（P0-3）

主指标 Δv = mean 巡航速度(B) − mean 巡航速度(A)（时间窗 1.0–1.8 s）。
配对 bootstrap（评估 seed 为单位，10⁴ 重采样，95% percentile CI；
**注明：固定训练产物的评估不确定性，不含跨训练随机性**）。

**机制三分法（写死）**：

| 条件 | 判决 |
|---|---|
| 95% CI 下界 > +0.020 m/s | MECHANISM_POSITIVE |
| 95% CI 上界 < +0.020 m/s | FALSIFY_AT_DOSE |
| 其余 | INCONCLUSIVE |

佐证（方向一致性，禁止事后二选一）：>2.5 m/s 占比差 ≥ +5 pp。
次指标 **Δt = t̄_A − t̄_B**（⚠️ 符号修正：正数 = B 更快 = 改善），
竞技改善门 Δt ≥ 10 ms。
MDE 数值（+0.020 m/s / +5 pp / 10 ms）为设计值，冻结前用现行 8-39 面板
bootstrap 噪声复核后写死，来源注明。

**非劣效边界（写死，分别定义）**：跌倒率增加 ≤ +3 pp；完成率下降 ≤ −1 个 seed
（32 中 1 个）；非劣效检验用与主指标同法配对 bootstrap CI（falls 差值 95% CI 上界
≤ +3 pp；完成数差值 95% CI 下界 ≥ −1）。

**双层指标（P0-6b，防幸存者偏差）**：

| 层 | 指标 | 角色 |
|---|---|---|
| 条件巡航速度 | 进入 1.0–1.8 s 窗 episode 的巡航速度 | 机制诊断（§2.4 主指标） |
| 全 episode 运动收益 | 固定分母（全部 32 seed）在固定时间窗（0–1.8 s）的累计前进距离；窗口前跌倒 episode 的跌倒后位移记 0，不静默排除 | 安全护栏，必须与主指标同报 |

同时报告距离窗 1.0–4.0 m 的同口径统计。两臂进入窗口 episode 数、有效时长、
完成率、跌倒率全部披露。

### 2.5 面板定性与独立确认（P0-6a）

- 8-39：**固定历史可比面板**（r8/r9 等多轮已用过），不参与本轮 checkpoint 选择与
  臂间调参，但**不得宣称独立确认性**。
- 100-115：训练期 checkpoint 选择带（in-loop）。
- **新增独立确认带 64-95**（预冻结前扫描历史面板登记确认从未参与候选选择；
  成本 2 策略 × ~5 s）用于 EXPLOIT 判定的最终确认。无独立确认带通过 → EXPLOIT
  只能降级为 EXPLORE_ONLY。
- 证据等级：SINGLE_TRAIN_PAIR_PROBE_WITH_REUSED_EVAL_PANEL（若 64-95 就位，
  竞技确认升格，机制证据等级不变——仍是单训练对）。

### 2.6 竞技合同（P0-4）

**Δt_BA = t̄_A − t̄_B**（正 = B 快）；配对 CI 同 §2.4。
**Δt_BI = t̄_inc − t̄_B(装配)**（现任同面板同 seed 同环境版本同 best-16/32 聚合）。

| 判决 | 条件（全部满足） |
|---|---|
| EXPLOIT | ① Δt_BA 配对改善 ≥ 10 ms；② Δt_BI ≥ 10 ms 且其 95% CI 下界 > 0 且 best-16/32 赛制聚合不劣化；③ falls/完成非劣效（§2.4 边界）；④ 独立确认带 64-95 同向 |
| EXPLORE_ONLY | ① 成立但 ②④ 任一不成立（B 胜 A 但未达现任替代门） |
| NO_GAIN | 有效实验中未取得预注册竞技收益 |
| UNRESOLVED | CI 或评估覆盖不足以裁决 |

四方对照同 v3 §2.5（B vs A 单节点 / B vs A 装配 / B 装配 vs 冻结现任 / A 装配 vs
现任）。机制未证而装配有增益 → 竞技候选保留但不得归因巡航机制。

### 2.7 Face B / Face C

同 v3 §2.6：Face B OPEN_HYPOTHESIS + 预算 HOLD（Face A 失败只 HOLD 不 FALSIFY）；
Face C DEFAULT（资源政策，探针结束后默认转 gpu-rush 探针 + wobbly r66 收尾）。

## 3. 预算（P1-08 补齐）

**剂量账本**：

| 项 | 剂量 |
|---|---|
| A 臂基础 | 30 min |
| B 臂基础 | 30 min |
| A 臂条件追加 | +30 min（累计 60） |
| B 臂条件追加 | +30 min（累计 60） |
| 合计训练 | **120 min 硬上限** |
| 工作流墙钟 | **4 h 硬上限**（超时：不缩减面板、不放宽判据，停机如实报） |

**追加资格（预注册，禁止事后扩大）**：仅当门 2 判 INCONCLUSIVE_AT_DOSE
（暴露不足）且 GPT 复审放行 → A/B 各 +30 min。MECHANISM_POSITIVE + NO_GAIN
**不触发追加**（转预算裁决，默认 Face C）。90 min 及以上 NOT_AUTHORIZED。
串行发射（A→B→追加A→追加B）；MLX 设备身份守卫。

## 4. 评审裁决记录与冻结前待办

Q1–Q5 裁决记录同 v3 §4。冻结前待办（送 GPT R3）：
1. §2.2 暴露判据三条数值（10⁴ / 25% / 20%）与 §2.4 非劣效边界（+3 pp / −1 seed）
   为设计值——冻结前标定来源（现行面板噪声 + warm-start 血统首轮 TS 分布）。
2. 64-95 历史使用扫描（预冻结检查项）。
3. 暴露仪表工程核查（train.py 逐 update 记录 Δr/暴露数可行性）。
4. 追加资格是否也涵盖「机制正向但竞技未兑现且有预注册可检验解释」——本轮
   按「不涵盖」冻结（见 §3），请确认。


---

# 第二部分：合同补丁（R3/R4/R5 闭合件 + blocker 修复）

# Sprint R10 prereg 合同补丁（GPT R3/R4 闭合件，2026-12-15）

依据：GPT R3 验收轮收口指示（不再写 v5，交最终 prereg 补丁+核查回执）与 **R4 终审**
（REVISE → 6 项最终整改：两个符号错误、判据闭合、校准治理、仪表非零路径、resolved
config）。本补丁叠加在 `PROPOSAL-draft.md`（v4）之上，冻结时与本文件合并为最终
prereg。R4 治理状态：DESIGN_APPROVED / PREREG_HOLD / TRAINING_HOLD；本补丁即
解除 HOLD 的送审件。

## 0. R4 六项整改落位索引

| R4 项 | 落位 | 状态 |
|---|---|---|
| 1 完成数差符号 | §1 P0-3：ΔN = N_B − N_A | 已修 + 单测 |
| 2 官方聚合符号 | §1 P0-4：Δt_agg = S(t_inc) − S(t_B)；确认带补聚合门；判词优先级 | 已修 + 单测 |
| 3 暴露/运动收益判据闭合 | §1 P0-1：E_B 分母=全部有效 transition；§1 P0-6：护栏失败判词表 | 已修 |
| 4 校准治理 | 独立 `CALIBRATION-PREREG.md`（已冻结）+ §2.4 执行记录 | 已冻结，执行中 |
| 5 仪表非零路径 | §2.2：合成 transition 单测 20/20 PASS（含真实 Δr 与跨 update 归属） | 已完成 |
| 6 配置冻结 | §2.3：seed 锁定 1201 + resolved config diff（唯一差异=clip_upper） | 已完成 |

## 1. 合同补丁

### P0-1 暴露强度门（R4 修正：E_B 分母）

在 v4 §2.2 三条暴露门（累计暴露 transition ≥10⁴、≥25% updates 含 ≥1 暴露样本、
暴露 episode 占比 ≥20%）之外，新增**实际干预强度门**：

- **干预强度 E_B（R4 修正：分母 = B 臂全部有效训练 transition，含未触发干预的）**：
  `E_B = Σ Δr_i / N_B`，其中 Δr_i = 同 state 下 r_B − r_A 的**真实奖励差**（含
  progress 项权重与 DT 折算，从 learner 实际计算的 r 提取，非几何代理）。
  E_B ≥ 0.01 reward 单位/step（设计值；标定治理见 §1 P0-1b 与 `CALIBRATION-PREREG.md`）。
  几何 clip 差 sumd 仍记录（暴露几何指标），E_B 只由真实奖励差计算。

### P0-1b 校准治理（R4 item 4）

校准 run 属于数据驱动的实验标定：**独立冻结** `CALIBRATION-PREREG.md`（配置/seed/
剂量/阈值生成规则），执行记录见 §2.4。规则：校准产物不得成为正式 A/B 臂初始权重、
不参与候选选择；若零暴露则**保留设计值并声明未经经验标定**，不得把暴露门降到接近零；
校准时间单列于 120 min 正式预算之外，计入资源账本。

### P0-2 判决树（三态互斥，v4 §2.3 固化）

- 训练未完成 30 min / 后端身份不符 / 日志或评估缺失 → **VOID**（技术或剂量执行无效）
- 训练完成但暴露门任一不满足 → **INCONCLUSIVE_AT_DOSE**（有效运行、信息量不足）
- 训练完成、暴露充分、但效应 CI 上界 < MDE → **FALSIFY_AT_DOSE**

### P0-3 统计合同闭合（R4 修正符号）

1. **+5 pp 佐证无否决权**：主指标唯一。高速占比未达 +5 pp 时记录
   `SUPPORT_NOT_CONFIRMED`，不改变主指标判词，不事后二选一。
2. **falls 分母写死**：跌倒率 = 发生 ≥1 次跌倒事件的 episode 数 / 32（episode 级占比；
   事件总数另行披露）。非劣效：跌倒率差 95% CI 上界 ≤ +3 pp。
   注：32 seed 下 1 seed = 3.125 pp，+3 pp 边界严于 1 个 seed——**有意识的设计选择**
   （保守），冻结时不再放宽。
3. **完成数差（R4 修正符号）**：**ΔN = N_B − N_A**（正 = B 完成更多）；非劣效：
   95% CI 下界(ΔN) ≥ −1。单测正反例见 §2.2。
4. finish_t 符号（v4 已修正）：Δt = t̄_A − t̄_B，正 = B 更快。

### P0-4 竞技合同（R4 修正聚合符号与判词优先级）

1. **Δt_BA 口径 = 装配对装配**（B 装配 vs A 装配，臂绑 drive、r7 finish、program 字节
   一致）；单节点读数只作诊断，不作竞技判据。
2. **配对均值与官方聚合分离定义（R4 修正聚合符号）**：
   - Δt_pair = mean(t̄_I − t̄_B)（逐 seed 配对，8-39 面板）
   - **Δt_agg = S(t_inc) − S(t_B)**（S = 冻结的官方兼容计分函数，best-16/32 聚合；
     成绩越低越好，故现任减候选，正数 = B 改善）。单测正反例见 §2.2。
   - EXPLOIT 要求 Δt_pair ≥ 10 ms **且** Δt_agg ≥ 10 ms **且** Δt_pair CI 下界 > 0。
3. **独立确认门（64-95）写明**：与主面板同判据（**含 Δt_agg ≥ 10 ms**）、CI 下界 > 0、
   非劣效同 §P0-3，不只看「同向」。
4. **竞技判决函数（R5 修正：恢复 BA_PASS 必要条件，三独立布尔判据）**：

| 判据 | 定义 |
|---|---|
| `BA_PASS` | B 装配相对 A 装配改善 ≥10 ms（Δt_BA 配对，装配对装配口径） |
| `INC_PASS` | B 相对现任：配对改善 ≥10 ms **且** 聚合改善 ≥10 ms **且** 配对 CI 下界 >0 |
| `CONFIRM_PASS` | 独立确认带（64-95）达到预注册确认要求（含 Δt_agg ≥ 10 ms、CI 下界 >0、非劣效） |

```python
def competition_verdict(evaluation_complete, safety_pass, ba_pass, inc_pass, confirm_pass):
    if not evaluation_complete:
        return "UNRESOLVED"          # 统计量不可计算/评估未完成：缺失值≠门槛失败
    if not safety_pass:
        return "FAIL_SAFE"           # 禁止替代现任，记录原因（非劣效未证实≠安全性恶化）
    if ba_pass and inc_pass and confirm_pass:
        return "EXPLOIT"
    if ba_pass or inc_pass:
        return "EXPLORE_ONLY"        # 必须记录未通过的具体门及原因，
                                     # 区分干预改善 / 现任替代潜力 / 确认不足
    return "NO_GAIN"
```

`INCOMPLETE_BUDGET` 继续作为**独立预算状态**记录，不进竞技判决函数。真值表测试
（全部 32 组合 + R5 反例：B 胜现任 21 ms 但比 A 退化 10 ms → EXPLORE_ONLY 非
EXPLOIT）见 `test_competition_verdict.py`。

### P0-5 运行冻结（v4 §2.1 补充两条）

- 等墙钟设计接受；结论限定为**固定墙钟预算下的干预效果**；两臂实际
  transitions/updates 差异披露，不事后归因。
- MLX 设备身份：stats.json `learner.name`/`fallback` 字段 + 运行时后端记录
  （冒烟已验证字段存在且 fallback=None）。

### P0-6 全 episode 护栏（R4 要求接入判决函数）

- 条件巡航速度的配对样本 = **两臂均进入 1.0–1.8 s 窗的共同有效 seed 集**。
- 全 episode 运动收益护栏：固定分母 32、固定时间窗 0–1.8 s 累计前进距离；
  B − A 距离差 95% CI 下界 ≥ −0.05 m（设计值，冻结前标定）；窗口前跌倒 episode
  跌倒后**增量位移记 0**（保留跌倒前已取得的累计位移），不静默排除。
- **护栏失败判词表**：

| 条件 | 处理 |
|---|---|
| 共同有效 seed < 24 | INCONCLUSIVE，原因码 **INSUFFICIENT_COVERAGE** |
| 条件速度过门，但运动收益非劣效未建立 | INCONCLUSIVE，保留条件速度正向读数 |
| 条件速度过门，运动收益护栏通过 | MECHANISM_POSITIVE |
| 暴露充分、覆盖充分、效应上界排除 MDE | FALSIFY_AT_DOSE |

### P1-08 追加合同（v4 §3 修正三条）

1. **追加从各臂真实 30 min 终点 checkpoint 恢复完整训练状态**（含优化器状态；
   不从 TS select-best checkpoint 重新开始）。
2. **独立确认面板只在最终候选确定后开启**：若已查看 30 min 的 64-95 结果，
   60 min 追加实验不得再称该面板为未见确认面板（改用新 seed 带或降级为历史复用）。
3. 预算耗尽/墙钟超时导致评估未完成 → 记录 **INCOMPLETE_BUDGET**，不归入 NO_GAIN。

## 2. 冻结前核查结果（2026-12-15）

### 2.1 面板历史审计：64-95 从未使用 ✓

历史面板登记扫描（experiments/ + submissions/ 全部 seed 范围）：
用过 0-7 / 0-31 / 8-31 / 8-39 / 32-39 / 32-63 / 40-63 / 8-63 / 100-115 / 200-215 /
400-423 / 472-855 / 1264。**64-95 未出现在任何面板、策略或实验记录中**。

### 2.2 暴露仪表：合成单测 20/20 PASS（R4 item 5 非零路径）

`test_exp_step.py`（duck-rl venv 实跑，20/20）：
- 区间计数边界值 2.4/2.5/2.6/2.8/3.0：gt24=4、gt25=3、b25_28=1、ge28=2、steps=3
  （严格不等号语义全部正确）
- **真实奖励差（生产系数路径，blocker 修复后）**：config 的 reward() 在项内已乘
  REWARD_PARAMS["w_prog"]=3.0，learner 的 curriculum 权重为 1.0/项（spec.py weights()
  默认）——真实差 = **DT · curriculum_w(1.0) · prog_coef(3.0) · up · d_geo**。
  train.py 在 DUCK_R10_EXPOSURE 下导出 DUCK_R10_PROG_COEF=REWARD_PARAMS["w_prog"]，
  exp_step 同时使用两因子。单测驱动生产路径：curriculum 1.0 × coef 3.0 → sum_dr=0.042；
  负对照（无导出，默认 1.0）→ 0.014（证明修复改变数值 3×）。E_B = sum_dr/n 入 rec.exp
- **跨 update episode 归属**：exposed 行跨 update 保留 flag、ended 时计数并清 flag、
  未暴露 ended 行不计数——正反两例均 PASS
- **两个符号错误正反例**：ΔN = N_B − N_A（30,32→+2 / 30,30→0 / 30,28→−2，非劣效
  边界 −2 正确拒绝）；Δt_agg = S(t_inc) − S(t_B)（2.221 vs 2.201→+0.020，
  2.241→−0.020）

实现：`lab/learn.py` 模块级 `exp_step()`（诊断-only，无奖励/PPO/权重/pool 改动；
kit_files.json 变更跟踪机制覆盖），`DUCK_R10_EXPOSURE=1` 门控；逐 update 记录
exp{steps, gt24, gt25, b25_28, ge28, sumd（几何差）, **sum_dr（真实奖励差 =
DT·curriculum_w·prog_coef·up·d_geo，prog_coef 由 train.py 从 REWARD_PARAMS 导出）**,
first_step, eps_ended, eps_exposed, frac_gt25, **E_B**}；episode 归属用持久 per-row
暴露标志 + term|tout 边界精确计数。
**生产系数路径 blocker（冻结前自查发现并修复）**：初版 exp_step 只用 curriculum
权重（1.0）漏掉 config 项内 w_prog=3.0，真实 Δr 低计 3×；已修复（train.py 导出
DUCK_R10_PROG_COEF + exp_step 两因子），单测 21/21 + 判决函数 36/36 重跑通过，
短冒烟 r10-smoke-coef 无异常。修复后哈希：`lab/learn.py`
`5dbcb2cc5ff40232804cb8b91f9edfe09997071a5c38007306d13be79ebca524`，
`train.py` `0d08bdd780770fb70e62539acc6dc1900b73b5b40082d0adbf1b98dee2611237`。

冒烟（r10-smoke-instr，1.76 min，已披露）：290/290 updates 带 exp 字段；episode
归属正常；MLX fallback=None；零暴露（0.75 m/s 起步未触及 2.5 m/s——信息量护栏的
预期形态）。

### 2.3 双配置 + resolved config（R4 item 6）

- `configs/sprint/r10_clip25f.py` sha256 `8db77230fafafb470ab633082f91a37ba7d8a0a0df1a9a561807da830e5c8221`
- `configs/sprint/r10_clip28f.py` sha256 `8bba1724bc9503dce9d5aae90be1d4833a2d159a1127400ad7fa326885608bb2`
- **resolved config（运行时展开）**：`resolved_config_A.json` / `resolved_config_B.json`
  （config sha、warm card id+sha、REWARD_PARAMS、ENV、TS_EVAL、**seed=1201 锁定**、
  仪表开关）。机器 diff：白名单外**唯一差异 = clip_upper（2.5/2.8）**；
  config_file/config_sha256 为身份字段（白名单内）。
- 源码 auto-diff（`ab_config_diff.txt`）：docstring 措辞 + clip 行 + 校验常量（白名单三类）。
- 两臂 self-check 均 PASS（warm card sha 65074cfb… = stock walker mv_f37c68365a05）。
- **配方修正**：v4 §2.1 误写 w_smooth=0.1；r9 臂配方实际 **w_smooth=0.05**，两配置
  已用 0.05，以配置为准。
- 初始权重：warm card = 65074cfb255366eda825540931ae0e7c874aa311d6152dc012c8b9835a395d88；
  fresh 优化器/归一化统计。**训练 seed 锁定：1201**（A/B 同 seed；不复用 r9 的 1209）。

### 2.4 校准 run 执行记录（COMPLETED，2026-12-15）

`r10-calib-1999`（config r10_clip28f / seed 1999 / 5.27 min / MLX fallback=None /
DUCK_R10_EXPOSURE=1）：**零暴露**——6.96M transitions、30,764 episodes、exposed=0、
E_B=0、850/850 updates 无暴露。按 `CALIBRATION-PREREG.md` 规则 2：**保留 v4 设计值
（10⁴ / 25% / 20% / E_B≥0.01），声明未经经验标定**，不降低暴露门。校准 run 单列
+5.27 min 于 120 min 正式预算之外（资源账本已记）。

## 3. 剩余开放项（R5 归档修正已落实）

1. ~~校准执行结果回填~~ → COMPLETED（§2.4；GPT R5 §三正式接受四道暴露门为
   **预先指定、未经经验标定的设计值**：≥10⁴ / ≥25% / ≥20% / E_B≥0.01，不再校准、
   不降门）。
2. 非劣效/运动收益边界（+3 pp / −1 seed / −0.05 m）：**保守设计值**（来源：评审
   建议 + 32-seed 分辨率 + K70 差距量级），标注未经经验标定，冻结后不调整。
3. 追加资格已按 GPT R4 专项裁决 **APPROVED_FINAL** 冻结：仅 INCONCLUSIVE_AT_DOSE
   触发一次，MECHANISM_POSITIVE+NO_GAIN 不触发，90 min 及以上 NOT_AUTHORIZED。
4. 奖励折算口径（修正）：真实 Δr = `DT · curriculum_w · REWARD_PARAMS["w_prog"] · up · d_geo`
   （两因子缺一不可；§2.2 生产路径单测 + 负对照为证）。此前「DT·w_prog 单因子」
   表述作废——单因子在 curriculum=1.0 时低计 3×。
