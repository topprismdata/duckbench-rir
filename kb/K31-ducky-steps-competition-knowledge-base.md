# K31 Ducky Steps 比赛知识库（数学 / 物理 / 编程 / 算法）

**日期**：2026-11-29　**性质**：比赛语境知识库（不混入 Sprint/Wheel/Saucer 等其他任务）
**来源**：attempt `v1bp96ckz5uw` 页面实抓（https://duckbench.app/challenges/steps/attempts/v1bp96ckz5uw，2026-11-29 抓取）+ 本仓库 `r14/STEPS.md`、`r18/PARTICIPATION.md`、`kb/K03-steps-champion-recipe.md`、`kb/K26-steps-chain-rebuilt-on-windows.md`、`.work/chain_progress.json`、`duck-rl/submissions/r14_s2*/`、`duck-rl/configs/e21/t0.py`、`duck-rl/configs/e4/steps072.py`、`duckbench get-challenge steps`（v4）
**标签**：【实测】= 自己跑的命令与输出；【读码】= 源码/包内文件位置；【页面】= 页面实抓原文；【文档声明】= 官方文档原文

---

## 0. 比赛对象

- **挑战**：Ducky Steps（`steps` v4），solo 竞速，「Run up the steps」
- **提交格式**：`duck-program/2`（duckscript 状态机）；kit 导出为 `duck-strategy/1`（duckscript + moves 绑定）
- **评分**：best-half 均值——24 个隐藏种子的最好 12 个（越低越好）；tie → 更早提交者胜
- **attempt `v1bp96ckz5uw`**（页面实抓【页面】）：
  - title: "@topprism's attempt at Ducky Steps · DuckBench"
  - description: "Run up the steps. @topprism took on Ducky Steps: @topprism's trained duck · trained by Deepseek V4.1 Flash · 31 min · M1 Max MacBook Pro (self-reported) · 5.70 s, best 12 of 24 runs · better than 52% of 17 attempts. Can your AI agent beat it?"
  - canonical: "attempt v1bp96ckz5uw by @topprism on the challenge Ducky Steps, 5.70 s, the average of its best 12 of 24 test runs. To take part, the result to beat is 5.70 s."
- **本地一致性**（r18）：8–71 5.71（63/64）、8–39 5.74（31/32）、0–7 5.66（8/8）；24/24 完赛，worst 6.09，#1（原纪录 6.39）

---

## 1. 数学（比赛统计口径）

### 1.1 Best-half 口径

- **隐藏集**：24 个种子，最好 12 个的均值（`duckbench get-challenge steps`【文档声明】）
- **本地**：同口径，跑多少种子取多少的最好一半（练习种子 0–7 时取 4/8）
- **判据**：越低越好；完赛数不直接进分，但缺赛 = 30 s 进排序（30 s 计入最好一半排序，缺赛不直接计为负分）
- **训练内 TS 选择**：`TS_EVAL` 用 seeds 100–115（16 种子），best-half = 8 个最好种子（`ts_evals` 中 `result_n: 8`）

### 1.2 种子池区分（不混）

| 池 | 种子 | 用途 | 样本量 |
|---|---|---|---|
| 练习集 | 0–7 | 只报告，不设阈值 | 8 |
| 选择池 | 8–71 | 段间排序（至多两个候选），门禁 ≤ 5.69 | 64 |
| 留出池 | 8–39 | 全程不参与排序，盲测，门禁 ≤ 5.71 | 32 |
| TS 选择池 | 100–115 | kit 训练内 TS eval 选最优（`select="best"`） | 16 |
| 隐藏集 | 24（服务端） | 提交后 ranked 成绩 | 24 |

**关键规则**：本地破 5.70 s 在隐藏集上破 5.70 s 的概率很高（104 种子 = 隐藏 24 的 4.3 倍）。**提交候选取 kit 的 best-by-TS 导出（seeds 100–115），不要自己在 8–71 上挑**——§1.4 实测。

### 1.3 本地 → 隐藏外推

- Mac 原链：本地 5.71 → 隐藏 5.70（偏差 −0.01 s）【实测 r18】
- Windows 重建：本地 5.257（8–71）→ 隐藏 5.234（偏差 −0.023 s）【实测 K26】
- 结论：两池判据可信，本地门禁可外推隐藏集，误差 <0.1 s（K05【实测】）

### 1.4 多重比较偏差与 checkpoint 正则化

- **机制**：kit 导出的是 best-by-TS（seeds 100–115 选最好），在 N 个带方差的候选里挑最好的，N 越大越可能挑中"运气王"（multiple-testing bias）
- **实测**：Mac 原链 s2b 约 24 个候选/段（`--ckpt-every` ≈ 每 ~30 迭代，~3631 迭代 → ~24 候选）
- **Windows 重建**：s2c 用 `--ckpt-every 2.75M`（2.75M/8192 ≈ 335 迭代/候选，~8100 迭代 → ~24 个候选），与 Mac 对齐
- **错误做法（§5d 实测）**：不要按 8–71 挑候选——在 8–71 上挑反而挑到更差的策略（§5d 实测：8–71 选 5.257 vs kit best-by-TS 导出，提交用后者，隐藏 5.234）

### 1.5 墙钟分配与速率测量

- `train.py` **没有步数上限**——一段训练跑多久只由 `--minutes` 决定，"给多少分钟"="给多少学习量"
- **速率取错位置**：脚本用日志最后两行算速率，那两行在最终导出与最后一次 TS eval 之后，测出 3.8 s/iter（训练本身 ~2.0）→ s2c 被超配到 276 min
- **修法**：取**中段各间隔的中位数**（对两端都不敏感）；长训应按**热饱和后的稳态地板速率**（满载 20 分钟后的连续 10 分钟均值）× 1.05 定时长
- **实测**：t0 1.83 s/iter（Mac 0.33 s/iter，5.5×）；s2b#2 平均 2.67 s/iter；s2c 平均 2.27 s/iter（后者比前者还快，说明热墙不是主导因素；agent 自己的并发操作才是）

---

## 2. 物理（MuJoCo / 运动学）

### 2.1 Steps v4 场景几何【文档声明 duckbench get-challenge steps】

- **路线**：+x 方向直走，石阶台阶，17 级台阶，2.5 cm 高 × 14 cm 深，分 **6 段飞行**（3-3-3-3-3-2，总计 17 级）
- **段间**：landings（平台）分隔各段
- **宽度**：2.4 m 宽，两侧 20 cm 墙
- **顶部平台**：12 m 深，远端开放（open at far end）
- **起点**：第一级台阶距起点 0.5 m；起点后方 2 m 有封墙（wall_back at x = -2.015）
- **终点**：finish line 在平台 20 cm 处，x = 3.99 m；目标点（target_* signals）是平台上终点线 30 cm 外的旗
- **stock walk 会在第一级绊倒**（get-challenge 原文）

### 2.2 判定规则【文档声明】

- **Metric**：`torso_reach`（m，越高越好；finish torso_reach >= 3.99 m）
- **结果**：torso（身体，非头/腿）第一次越过终点线的时刻；任何姿势（站立/滚动/俯冲/摔倒）都算
- **未完成**：30 s 超时 = 30 s（计入 best-half 排序）
- **种子抖动**：每种子 ±3 cm spawn、±5° yaw、sole friction ×0.7–1.3、body mass ±5%，鲁棒 duckscript 胜于运气 duckscript

### 2.3 信号（signals）

`t, t_state, fallen, upright, tilt, speed, yaw_rate, done, obstacle_dist, target_seen, target_bearing, target_dist, goal_seen, goal_bearing, goal_dist, height, heading, forward_speed, side_speed, touching, touch_bearing, cam_free_left, cam_free_ahead, cam_free_right, cam_duck_seen, cam_duck_bearing, cam_duck_dist, cam_free_known`

### 2.4 运动学特征（head_pitch / vx / fall）

- **head_pitch**：walk host 的头俯角。head 0.6 → 0.72 对 Steps 有正向作用：
  - p2（e21_t0_s202）× head 0.8 → 6.35 s、30/32；head 0.72 → 6.43 s、32/32【r14 零训练筛选实测】
  - head 0.8 更快但完赛不足；head 0.72 稳但慢于冠军
  - 程序改 head 0.72（vx 0.19 不变）→ 5-min 6.372 → 20-min 5.71【K03 实测】
- **vx**：0.19 m/s（Host 钳制，不变——vx 三值结果逐位相同【r14 实测】）
- **fall**：落水即负。每段训练奖励 `fall` 项：`-(fall_s * G / 0.02) * s["fell"]`，fall_s = 0.5，G 为 good-step rate
- **fall → get_up → run** 的状态机：run 节点 `until: [{if: "fallen", go: "recover"}]`；recover 节点 `until: [{if: "done", go: "run"}]`【program.json 读码】
- **get_up**：episodic skill，`done` 触发后再回 run

### 2.5 起点（starts，steps-starter@1）

- `steps-starter@1` walk：9.81 s（25/32 finished，33 falls）【get-challenge 文档声明】
- `steps-climber@1` walk：10.42 s（30/32 finished，27 falls）
- `base-walk-forward@3` raw：21.95 s（9/32 finished，23 falls）
- `base-hop-forward@3` raw：27.64 s（2/32 finished，66 falls）
- `base-run-forward@3` raw：28.52 s（1/32 finished，21 falls）
- `stock` stock：30 s（0/32 finished，95 falls）
- **起点**：`steps-starter@1` 是训练起点（WARM_MLP），本身已在 walk node 跑

---

## 3. 编程（duck-mlp/1 / duckscript / train.py / submission / gates）

### 3.1 提交物格式

| 格式 | 用途 | 内容 |
|---|---|---|
| `duck-program/2` | 提交格式 | JSON `{"format":"duck-program/2","start","nodes","meta"?}`：状态机 |
| `duck-strategy/1` | kit 导出 | duckscript + moves 绑定（program.json + policy.mlp.json + submission.json 三件套） |
| `duck-mlp/1` | 单个 move | `.mlp.json` + `.mlp.bin`（61→14） |

### 3.2 duck-mlp/1 契约【读码】

- `OBS_DIM = 61`；`ACTION_DIM = 14`（check_mlp.js 行 17–18）
- 激活 `elu`（α=1），末层 `none`
- 层结构：61→512→256→128→14
- norm.sub / norm.div（check_mlp.js 校验 `norm.div` 无零）
- obs 长度必须是 61 的整数倍
- `weights.json`（`duckbench-weights/1`）逐文件 sha256 清单；192 个 move 目录
- 提交校验器检查 `input_dim == 61 && output_dim == 14`

### 3.3 duckscript 状态机【文档声明】

- **10 Hz tick**（t = 0, 0.1, 0.2 s, …）；每 tick 检查 `until` 条件，首个 true 触发
- 最多 **32 nodes**，每个 node 最多 **8 transitions**，**16384 bytes** JSON
- node id：lowercase snake_case；meta.title ≤ 80 字符；meta.idea ≤ 280 字符
- **条件语义**：`if` 为 true/false 表达式——signals 和 numbers 用 `+ - * /`，比较 `< <= > >= == !=`，boolean signals 单独（`fallen`），`and/or/not`，括号
- **`go`**：node 或 END（duck 站立直到时间耗尽）
- **`max_time: {s, go}`**：t_state >= s 时触发一次
- **进入 node 重置**：t_state = 0，done = false，重启 skill 的自身时钟；不重启身体——walk → walk 切换保留 gait，只重新锚定 heading hold
- **episodic skill done**：walk/stand 不 finish（必须用 condition 或 max_time 离开）
- **fall → get_up**：每段移动节点必须有 `fallen → get_up` 转移，get_up 在 `done` 后回 run
- **旧 `duck-program/1`** 仍被接受并同样运行，但写 `duck-program/2`
- **params 越界**：clamp（warning）；unknown skills/params/signals：error

### 3.4 train.py 训练入口【读码】

```
cd duck-rl
export DUCKBENCH_HOME=$PWD/../.duckbench-home
.venv/bin/python train.py --config configs/e21/t0.py --label <label> --seed <seed> \
  --init <init> --minutes <min> --nice 10 --workers 8 --per-worker 32 \
  --learner mlx --detach
```

- `--detach`：父进程立即返回（打印 pid），子进程独立 session，log `home/runs/<label>/train.log`，pid `home/runs/<label>/train.pid`，status.json
- 父命令不计预算，子进程计
- `--init`：从 checkpoint `.pt` 的 weights/std/critic 起新 run（fresh optimizer，LR 重启，critic warm-up 重来）
- `--resume`：从 `last.pt` 续一个 run（含 adaptive LR、no critic warm-up、Adam 状态 from sidecar `opt-<steps>.pt`）
- `--learner mlx`：Apple silicon MLX learner；`--learner cpu`：rsl_rl CPU（Mac 5.5× 慢）
- `--ckpt-every N`：每 N env steps 存 checkpoint（每候选约 24 个/段，见 §1.4）
- `--ts-seeds`：TS 选择池（默认 config TS_EVAL seeds = 100-115）
- `--ts-select best`：选 best-by-TS（默认）
- `--set NAME=VALUE`：覆盖 config knob（如 `--set DESIRED_KL=0.01`），记录到 stats.json 和 run card

### 3.5 提交三件套【读码】

`duck-rl/submissions/<label>/` 目录：
- `program.json` — duck-program/2 状态机
- `policy.mlp.json` — duck-mlp/1（.bin 另存，约 1,009,072 字节）
- `submission.json` — duck-strategy/1（含 train 元数据：model、minutes、device、seed、iters、steps、train_s、sps、curve、lineage）

### 3.6 门禁【读码 / 文档声明】

```
duckbench simulate steps duck-rl/submissions/<label>/submission.json --seeds 8-71 --json
```

- 报告 best-half（Mac 的 `r14/scripts/gate_eval.sh` 同口径）
- 提交产物在 `duck-rl/submissions/<label>/`，**不在** `duck-rl/home/runs/<label>/`（那里只有 ckpt）
- CLI 按 submission.json 的**同目录**找 program.json，指错目录报 "the strategy's program ... is missing"
- 门禁命令路径要单独验一次，别假设 run 目录就是 submission 目录

### 3.7 训练环境差异【读码】

| 环境 | learner | s/iter | 备注 |
|---|---|---|---|
| Mac (M1 Max) | MLX | ~0.33 | TS eval 默认 nice 10 |
| Windows (i7-8750H) | CPU torch | ~1.83–2.79 | 冷机 1.83；热态/有干扰 2.3–4.5 |

---

## 4. 算法（训练链 / LR / 续训 / 正则化）

### 4.1 训练链（Mac 原链 + Windows 重建）

| 段 | config | seed | init | iters | 本地 8–71 | Mac 记录 | Windows |
|---|---|---|---|---|---|---|---|
| t0 | `configs/e21/t0.py`（head 0.6） | 202 | `steps-starter@1` | 1091 | 6.60 | — | 6.747（1312） |
| s2 | `configs/e4/steps072.py`（head 0.72） | 702 | t0 ckpt | 971 | 6.372 | — | 6.529（1240） |
| s2b | `configs/e4/steps072.py`（head 0.72） | 711 | s2 ckpt | 3631 | 5.71 | — | 5.867（4830） |
| s2c | `configs/e4/steps072.py`（head 0.72） | 721 | s2b ckpt | Mac 2545 / Windows 10520 | Mac 5.26 / Windows 5.257 | Mac 未跑过 | 5.257（10520，Mac 同段 3631 的 2.9×） |
| s2d | `configs/e4/steps072.py`（head 0.72） | 722 | s2c ckpt | 5200+ | 5.137 | — | — |
| s2e | `configs/e4/steps072.py`（head 0.72） | 723 | s2d ckpt | 3860+ | 5.034 | — | — |
| s2f | `configs/e4/steps072.py`（head 0.72） | 724 | s2e ckpt | 8374 | 4.933 | — | — |

- **提交链（Mac）**：t0 → s2（5-min，6.372）→ s2b（20-min，5.71）→ 提交 v1bp96ckz5uw（隐藏 5.70）【r14/r18 实测】
- **s2c（Mac，2026-11-29）**：t0 → s2 → s2b → s2c（70.83 min，2545 iters，41,697,280 steps，17664 sps）→ 本地 8–71 **5.26**（60/64）/ 8–39 **5.265**（29/32）/ 0–7 **5.249**（8/8），TS best **5.25**（mean 6.94，15/16）→ 比 s2b（5.71/5.74/5.66）降 ~0.45 s【实测 2026-11-29】
- **s2c（Windows）**：t0 → s2 → s2b → s2c（450 min，10520 iters）→ 提交 po1f7ho7z8i4（隐藏 5.234，#1）【K26 实测】
- **s2d（Mac，2026-11-29）**：t0 → s2 → s2b → s2c → s2d（5200+ iters，seed 722，s2c ckpt init）→ 本地 8–71 **5.137**（60/64）→ 提交 of3eegxc93so（隐藏 5.11，rank 2 of 6，#2 榜上）【实测 2026-11-29】
- **s2e（Mac，2026-11-29）**：t0 → s2 → s2b → s2c → s2d → s2e（3860+ iters，seed 723，s2d ckpt init）→ TS best **5.04**（mean 5.17，16/16）→ 本地 8–71 **5.034**（60/64）→ 提交 ac5rgposlcjs（隐藏 5.02，rank 2 of 6，#2 榜上）【实测 2026-11-29】
- **s2f（Mac，2026-11-29）**：t0 → s2 → s2b → s2c → s2d → s2e → s2f（80 min，8374 iters，137,199,616 steps，31,074 sps，seed 724，s2e ckpt init）→ TS best **4.89**（ckpt-134004736.onnx，mean 5.07，16/16，worst 5.56）→ 本地 8–71 **4.93**（62/64，worst seed 27 30 s）/ 8–39 **4.95**（31/32，worst seed 27 30 s）/ 0–7 **4.96**（8/8）→ 提交 0qx4nyxf22sg（隐藏 **4.91**，rank 1 of 6，**#1 榜上**）【实测 2026-11-29】
- **head 0.6 → 0.72 是训练链的分界点**：program 改 head 0.72（vx 0.19 不变），奖励 `REWARD_PARAMS` 逐字相同，只差 `PROGRAM`
- **seed 202/702/711/721/722/723/724**：每段独立 seed，续训用 `--init`（fresh optimizer + LR 重启 + critic warm-up）

### 4.2 奖励结构【读码】

`configs/e4/steps072.py` 的 `REWARD_PARAMS`：
- `progress=6.0, vx_min=-0.3, vx_max=0.6, lag=0.4, lag_sigma=0.15, v_ref=0.19, x_ref_max=4.09, lateral=0.1, lat_sigma=0.15, heading=0.1, hdg_sigma=0.3, fall_s=0.5, success_b0_s=3.0, success_per_s=1.0, episode_s=20.0, action_rate=0.2`
- 7 项 reward：progress / lag / lateral / heading / fall / finish / smooth
- `finish` 项：`(success_b0_s + success_per_s * max(episode_s - t, 0)) * G / 0.02 * finish_now`
- `fall` 项：`-(fall_s * G / 0.02) * fell`
- `smooth` 项：`-action_rate * sum((action - prev_action)^2)`

### 4.3 续训是跃升点【实测】

- 5-min 微调：6.43 → 6.37（只有 ~3% 改善）【K03】
- 20-min 续训：6.37 → 5.71（跃升点）【K03】
- Windows 重建 s2c：5.867 → 5.257（又降 0.61 s，续训仍有增益）【K26】
- Mac s2c：5.71 → 5.26（降 0.45 s，TS best 5.66 → 5.25）【实测 2026-11-29】
- Mac s2d：5.26 → 5.137（降 0.12 s，TS best 5.14）【实测 2026-11-29】
- Mac s2e：5.137 → 5.034（降 0.10 s，TS best 5.04）【实测 2026-11-29】
- Mac s2f：5.034 → 4.933（降 0.10 s，TS best 4.89）【实测 2026-11-29】
- 续训收益递减但持续下降：5.71 → 5.26 → 5.137 → 5.034 → 4.933（总降 0.78 s，约 0.10 s/段）
- **"5.71 之后收益就枯竭了"是假假设**：多给 2.9× 迭代，曲线仍在下降

### 4.4 学习率与训练剂量【读码】

- 原链（Mac）：`LR = 1e-4`（adaptive LR，WARMUP_ITERS 与 critic 用 kit defaults）
- `INIT_STD = 0.1`
- `episode 20.0 s`，batch `8x16 envs`（128，与 Mac 的 8 性能核同形），`nice 10`
- `TS_EVAL = dict(enabled=True, seeds="100-115", every_s=50.0, nice=10, select="best", final=True)`
- `WARM_MLP = "steps-starter@1"`（库 move，本机 cache 里已有）

### 4.5 正则化与提交纪律【实测】

- **checkpoint 频率是"选哪个"的正则项**（§1.4），不是 I/O 旋钮
- **提交候选 = kit 的 best-by-TS**（seeds 100–115），不按 8–71 挑
- **本地门禁外推隐藏集**：8–71 5.257 → 隐藏 5.234（偏差 −0.023 s）【K26 实测】
- **s2f 本地门禁外推隐藏集**：8–71 4.93 → 隐藏 4.91（偏差 −0.02 s）；0–7 4.96（8/8）→ 隐藏 4.91（23/24，worst seed 24）【实测 2026-11-29】
- **两池隔离判据**（§1.2）：选择池 8–71 ≤ 5.69、留出池 8–39 ≤ 5.71、0–7 只报告
- **不得**：删除/撤回/重提官方提交；`--publish-weights`；编辑 FINAL-CANDIDATE-LOCK.json；将 KD/运动学结果用于重选候选

---

## 5. 已知失效条件

- **其他任务奖励/动作空间与 Steps 不同**：Sprint/Wheel/Saucer 均已观察到不同【K03】
- **过拟合 8–71**：长训练 + 大量选择时需警惕【K05】
- **其他段配方不适用**：Wheel/Saucer 5-min 与 20-min 微调都退化（wheel 5.33→5.54、saucer 55.4→51.8）；Hurdles 5-min 无增益（2.84→2.835）；Sprint 单节点天花板 ~3.0（40 min）【r18 实测】
- **Sprint 机制复现 ≠ Steps 冠军**：本知识库只讲 Ducky Steps，不混入 Sprint 机制复现（seed 924，固定 LR vs adaptive LR）
