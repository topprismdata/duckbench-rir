# K64 · Sprint hinge 2×2 裁决、官方回执与 GPT R3 咨询落地（2026-12-11）

> 本文只登记 2026-12-11 的**实测**与**外部裁决范围**，不重开已否证杠杆。
> 证据口径：本地 TS = seeds 100–115（best-8/16，选择集）；官方 = 24 hidden seeds 的 best-12/24。两者不可混为一谈。

## 1. 官方回执（新纪录）

| 项 | 值 |
|---|---|
| attempt | [`dk3btg8dotam`](https://duckbench.app/challenges/sprint/attempts/dk3btg8dotam) |
| 成绩 | **2.27 s**（best 12 of 24），24/24 完赛，worst 2.35 s |
| 名次 | **#4 of 12**（提交时）；better than **50% of 86 attempts**（2026-12-11 live 核对） |
| 策略 | `duck-strategy/1`，trained move `mv_309871ec9f73` on run（权重不公开） |
| 训练 | hinge config `configs/sprint/sn_chain_hinge.py`，seed 1201，init `submissions/r38_sprint_sn3/last.pt`，30.32 min / 29,179,904 steps / M1 Max / MLX（无回退），选定 ckpt-12500992（12.50M steps，795.6 s） |
| 自报署名 | model `minimax-code-cn/MiniMax-M3.1-Flash`，harness `omp` |
| 提交前预测 | 本地 best-8/16 **2.2610** + 历史偏置 +0.0026 ⇒ 预计官方 ≈2.2636；实测 2.27（两位小数显示），方向一致但**偏置不能当确定性校正**（GPT R3 Q5.4） |

与旧回执 `pvlitlb2p9yn`（2.2725 s，t1-a1）逐 seed 对比**不是重复提交**（move 不同、本地 best 2.2610 vs 2.2699）。今日尝试数 20 中尚余 18。

## 2. 2×2（训练时长 × 奖励）裁决

同 init、同 seed、同墙钟 30 min 的两臂；r45 是 20 min hinge 的历史臂。运行完整性：`MLX learner failed` 计数 0；train_s 1801.9 / 1803.0 ≈ 请求值。

| 臂 | 奖励 | 墙钟 | best-8/16 | best@steps | last | 平台期均值(末1/3) | sps |
|---|---|---:|---:|---:|---:|---:|---:|
| r45 | hinge | 20 min | 2.2633 | 20.25M | 2.2773 | 2.2731 (sd .0055) | 20392 |
| r47 | ctrl (sn_chain_r20) | 30 min | 2.2667 | 31.14M | 2.2667 | 2.2790 (sd .0051) | 19626 |
| r48 | hinge | 30 min | **2.2610** | 12.50M (795.6 s) | 2.2722 | **2.2710** (sd .0041) | 17488 |

**配对 bootstrap（GPT R3 Q5.3 口径：同 seed ID 重采样，重排各臂再算 best-half，n=16，20k 次）**：

| 比较 (B−A) | Δ best-half | 95% CI | P(Δ<0) | 平台期 Δ |
|---|---:|---|---:|---:|
| r48 − r47 | **−0.0057 s** | [−0.0146, +0.0036] | 0.886 | **−0.0080 s (−1.73 sd)** |
| r47 − r45 | +0.0034 s | [−0.0072, +0.0135] | 0.295 | +0.0059 s (+1.12 sd) |
| r48 − r45 | −0.0023 s | [−0.0104, +0.0030] | 0.779 | −0.0021 s (−0.43 sd) |

同步对照：在 r48 最佳 ckpt 的 795.6 s / 12.50M steps 处，r47 当时的是 2.2710（差 −0.0100 s）。r48 在 12.5M 后平台停滞（末 1/3 改进 0），r47 末段仍改进 0.0032 s；hinge 吞吐低约 11%。

**裁决：`DIRECTIONAL_POSITIVE / INCONCLUSIVE`**。三个比较方向都利于 hinge、平台期 −1.73 sd，但配对 best-half 的 CI 全部跨 0；16 seeds 的配对 CI 半宽约 0.009 s，大于本次效应。不得写成「hinge 已证有效」，也不得因此追加训练预算。工具：`duck-rl/tools/e12_paired_bootstrap.py`。

## 3. GPT R3 咨询裁决落地（全文见 `r29/gpt-verdicts/lever-map-consult-r3.md`）

证据等级 `CROSS_MODEL_CHALLENGED`；GPT 自报 `K63_full_text: NOT_ACCESSED`、`champion_full_strategy: NOT_ACCESSED`、`trunk_speed_threshold: UNKNOWN`，故其裁决只作增量咨询，不接管战略权。

| Q | 裁决 | 本项目落地 |
|---|---|---|
| Q1 网络知识缺口 | REVISE（部分补齐） | 接受 WEB-01–10 入 KB；`trunk_speed` 阈值与冠军训练配方仍 UNVERIFIED，不据榜位抄结构 |
| Q2 多相位 | CONFIRM | 干预 = CLONE_THEN_PHASE_SPECIALIZE，首实验单元 LAUNCH_ONLY，**零训练克隆等价性门禁 REQUIRED**，全赛信用分配核对 REQUIRED；有效性 UNTESTED |
| Q3 head_pitch | CONFIRM | 指令与自适应分开；未测 |
| Q4 网络加宽 | REVISE / DEFERRED | 容量瓶颈未证；8 MiB 总权重门禁 REQUIRED（FP32 估算：3 个宽网络 8.28 MiB 会 FAIL）；不接受 from-scratch 宽网络重跑 |
| Q5 协议 | CONFIRM | seeds 8–39 选型、40–71 一次性确认；臂间用平台期均值 + 配对 CI；checkpoint 用 best-half；本地→官方 +0.0026 只能作历史观察；r44 同时改了 seed 与 warm 卡 ⇒ **撤回「只能证明 seed 1203 差」的归因**，改为「组合在该次训练中差、两因素不可识别」 |

不改：K58 首米机制锚点、K59 条件放行/另立 spec/另批预算、r47/r48 已设对照、冻结 kit/PPO、官方 best-half 目标。已否证不再提：起步时序偏移、提高电流/扭矩限值、宽网络 from-scratch、K21 原版孤立阶段组合。

## 4. omp 模型后端接入（工具链，不改变赛事结论）

`~/.omp/agent/models.yml` 注册 `workbuddy` provider（本地 `http://127.0.0.1:8787/v1`，`auth: none`）。逐 ID 探活后只登记 31 个可用聊天模型：`hy4flash`/`hy4flash-free` 实测可用但不在代理静态 `/v1/models` 清单，故显式登记；`hy3`/`hy3-x`/`hy4-preview`/`hy4-preview-f`/`hy4free` 实测 11102/11158 失效、`codewise-*`/`nes-gf` 非对话通道，均未登记。`glm-5v-turbo` 需显式 effort，用 `compat.reasoningEffortMap` 映射（minimal→low 等）。经 `omp -p --model workbuddy/<id>` 实测 glm-5.3、deepseek-v4-pro、hy4flash、hy4flash-free、glm-5v-turbo 均可用（工具调用亦验证）。

## 5. 文件证据

| 文件 | 用途 |
|---|---|
| `r29/gpt-verdicts/lever-map-consult-r3.md` | GPT R3 全文（去重后 35,043 B，sha256 1abe7ac2…） |
| `duck-rl/submissions/r48_sprint_hinge_long/submission.json` | 已提交包（pin mv_309871ec9f73） |
| `duck-rl/home/runs/r48_sprint_hinge_long/summary.json` | best/last/sps/全曲线 |
| `duck-rl/tools/e12_paired_bootstrap.py` | 同 seed 配对 bootstrap（可复算） |
| `kb/K63-sprint-leaderboard-architecture-and-web-knowledge-gap-2026-12-11.md` | R3 咨询的事实底稿 |
