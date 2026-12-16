# Sprint R10 换面提案（草案 v4 — 未冻结）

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
