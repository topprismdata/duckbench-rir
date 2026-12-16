# Sprint R8 — dg12 w_smooth=0.0（剂量-反应梯第三点·刹车移除）— 预注册

冻结时刻：2026-12-14（夜间自主迭代），在本轮任何 `simulate` 调用与任何训练发射之前写定。
此后对判据的任何改动必须另写勘误段并说明原因，**不得就地改写本节**。

## 1. 本轮问题与边界

冠军缺口：sprint 官方最佳 **2.233 s**（#4/12，DG-11R，policy `dd1af460e71a0f87`），记录 2.17 s @quacker-yyc，**缺口 63.8 ms**。

训练层唯一存活的已映射杠杆是 **smooth 刹车剂量-反应梯**：`smooth = -w_smooth·Σ(action−prev)²` 是遥测里最大的单项惩罚（it2670 时 -0.57/step，是 DG-10 两个泄漏项合计的 1.6 倍）。梯上已测：0.2（baseline 存量）→ 0.1（S-N1，配对 -0.009 s，CI [-0.0199,-0.0036]，24/32 改善）→ 0.05（dg11r，现任最佳）→ **0.0（本臂，未训练）**。

其余杠杆现状（防止把本臂的空判读成"方法全灭"）：
- **DG-14 black-box ES（导出策略末层 1806 参数）= 已证伪**：150 代 4774 评估，best 2.2244 s 仅 +4.25 ms，0/4774 过 10 ms 门，verdict=SEARCH_NEGATIVE_AT_BUDGET。推理期参数扰动无效。
- **装配（A2R finish）= 小杠杆**：+17 ms 且 NOT CONFIRMED（<20 ms 门）。

**期望管理（写死在判据之前）**：剂量梯每步量级 ~10 ms，本臂单变量**不指望**一步补齐 63.8 ms。本轮的目的是 (a) 把剂量梯走完、(b) 若 EXPLOIT 则成为新基座、(c) 若 HOLD 则训练层单旋钮空间关闭，下一杠杆必须换面（奖励面重设计或装配确认），由 GPT 收口决定。

## 2. 臂的字节级身份

| 项 | 值（sha256 前 16） |
|---|---|
| config | `duck-rl/configs/sprint/dg12_smooth_zero.py` · `a590be1b1b1e13d6` |
| TRAINED_NODE | `run`（单节点；program 字段 `programs/sprint-fast.json` · `a929616a28c7abb5`，导出 program.json 的 sha 以导出时为准） |
| warm start | `submissions/r48_sprint_hinge_long/policy.mlp.json` · `22b448ec4b20b642`（现任；its it=0 start eval = 控制） |
| 唯一变量 | `w_smooth=0.0`（0.05→0.0） |
| 其余奖励参数 | 与 r48 血统逐项相同：w_metric=2.0, w_prog=3.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, w_head=0.5, w_fast=40.0, fast_q=2.35；DESIRED_KL adaptive, w_prog 3.0, forward clip 2.5 |

注：config 头注释原写 "0.1 -> 0.05" 是从 dg11 复制的过期文本，已在本轮预备时修正为 0.1 -> 0.0（实际值 `w_smooth=0.0` 未动过，仅注释）。

## 3. 对手（结构对齐，硬性）

| 对照 | 身份 | 隔离的变量 |
|---|---|---|
| **主对照 `dg11r`** | 单 `run` 节点，program `2693698d880ea272`，policy `dd1af460e71a0f87`，同 warm-start 血统（r48） | `w_smooth` 0.05 → 0.0（单变量） |
| 次参照 `r48solo` | 单 `run` 节点，program `2693698d880ea272`，policy `22b448ec4b20b642`，r7 Phase A 面板已存在 | `w_smooth` 0.1 → 0.0 |

**禁止**把单节点面板与两实例对照池（`panel_control_r48r48_8-39.json`）混成一个基线池（r7 §5 同规）。

## 4. 测量协议（与 r7 判据同源）

- 轨迹：官方引擎逐 seed `seed-N.traj`（`DUCKTRJ1`，50 Hz，`tail = [torso_reach, feet_on_ground, y]`）。
- 阈值一律作用在 **`tail[0]`（torso_reach）**：`0 → 1.0 m`、`1.0 → 3.2 m`、`3.2 m → 线`。不用 root x（恒差 18–21 ms）。
- 过线时刻＝首次越阈相邻两帧间**线性插值**到 20 ms 网格。
- 自校验：traj 算出的 `t_finish` 对面板行 `milestones.finish_t`（未取整浮点）偏差 ≤ 1 帧（20 ms），否则该 seed 记 `REJECT`。
- 测量带 **`8-39`**（32 seeds，官方面板，逐 seed 配对）；TS 选择带 `100-115`；跨带 `1264-1295` 允许但本轮 Phase 不做；bank `1000-1255`；**确认带 `2002-2385` SEALED，禁止触碰**。
- 统计：配对差 bootstrap 95% CI（`seed=1204`，20000 次重采样），中位数与 CI 同报。
- config 内旧 READOUT 写的 472-855 带是过期协议；**以本文件 8-39 带为准**，机制读出的判据（频率）不变。

## 5. 判据（先冻结，后测量）

对主对照 `dg11r` 逐 seed 配对：

- **EXPLOIT**：CLI headline 改善 **≥ 10 ms**，**且**逐 seed 配对差中位数 < 0（不是均值被尾部拉动）。
- **EXPLORE**：至少一段逐 seed 配对差中位数 **≤ −15 ms**，**且**总时间不退化（中位 ≥ 0 不允许），**且** 32/32 完赛。
- **HOLD**：其余情况；**任何 DNF 直接 HOLD**（配对完整性破坏）。
- **风险报告义务**：`falls_per_1k` 必须上报。w_smooth=0 移除的是稳定项，falls 小涨可接受（领先者本身容忍 24 seeds 上 24–39 次跌倒），但**必须报告，不得隐藏**。
- **机制读出**（判 EXPLOIT 时须同报）：导出 move 重放的 trunk-attitude 主频（qpos[3:7]→roll，0.4 s..finish FFT，1–12 Hz）从 3.17 Hz **≥ 3.30 Hz**，且 steps-to-line 不变（步数下降而时间改善 = 步态变了，本臂没回答问题）。
- CI 跨零 = **NO EVIDENCE**，不是机制被证伪。

## 6. 预算与治理（GOV-1，硬约束）

- 前置：owner 在 `~/.local/state/duckbench-rir/graph-decisions/plan-budgets.json` 落盘新条目，建议 `{"plans": {"r8-dg12": {"budget_minutes": 30}}}`（单 TRAIN 动作；r7 先例 30 min/动作）。
- **代理绝不代 owner 写预算表**（GOV-1：请求方自批 = forge，且写进永不重写的 registry.jsonl 锚）。
- 发射链：owner 落盘预算 → `decide.freeze`（绑 `--plan-id r8-dg12 --hypothesis-id <本轮假设>`，写 registry 锚）→ `scripts/rl/train_gate.py` → action_store 事务内 re-check balance。消费侧只计 TRAIN。
- r7-donor 预算 60/60 耗尽，无结转；本轮不借用。

## 7. 轮后决策树

- **EXPLOIT** → dg12 成为新基座；下一轮在"继续拆刹车已无空间"的前提下，转向装配确认（A2R，需 ≥20 ms 门）或奖励面新项，经 GPT 收口后再开轮。
- **HOLD** → 剂量梯 0.2/0.1/0.05/0.0 全部测完，训练层单旋钮空间关闭；诚实记录"推理期 ES 死路 + 训练层旋钮到底 + 装配小杠杆"三线全测的事实，冠军路径重估（换奖励面/换机构假设），送 GPT 评审。
- 两种结局都落盘：decisions.tsv、KB 证据、GPT 收口（SOP）。

## 8. 现状快照（写本文件时）

- r8 **未发射**：无预算条目、无 run、无 submission。
- 待 owner 醒后落盘 `r8-dg12` 预算即可按 §6 链路发射；config 与判据已冻结就绪。