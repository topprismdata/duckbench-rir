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

**机制**：节点切换时 `t_state` 重置，且 walk 的 kick/控制器状态在切换点被重建；r48 的策略在训练时从未见过节点边界。

**含义**：多相位不是"把时间切开"就自动变快——必须**同时训练**切换后的恢复行为（这正是 GPT 要求的 CLONE_THEN_PHASE_SPECIALIZE 与 G0 的用意）。零训练切段不可行。
