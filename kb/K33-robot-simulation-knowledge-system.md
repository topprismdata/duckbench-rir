# K33 机器人仿真知识体系（通用 + DuckBench/Steps 专用）

**日期**：2026-11-30（通用部分）／2026-11-29（Steps 专用部分，原 K31）；2026-12-26 按 owner 指令将 K31 全文并入为 §10，K31 编号退役
**性质**：通用机器人仿真知识体系（不限于 DuckBench）+ Ducky Steps 专用知识库（§10）
**来源**：DuckBench GUIDE.md / skill.md【文档声明】；Microduck RL 博客（openelab.com）【页面】；NVIDIA Isaac Lab Robot Learning Fundamentals【页面】；Robot Wiki 奖励设计【页面】；Robosuite / MuJoCo 文档【文档声明】；OpenELAB Microduck 学习管线【页面】；DEV Community 14-skills 单 GPU 训练【页面】；§10 另有 attempt `v1bp96ckz5uw` 页面实抓、`r14/STEPS.md`、`r18/PARTICIPATION.md`、`kb/K03`、`kb/K26`、`duck-rl/submissions/r14_s2*/`、`duckbench get-challenge steps`（v4）
**标签**：【实测】= 自己跑的命令与输出；【读码】= 源码/包内文件位置；【页面】= 页面实抓原文；【文档声明】= 官方文档原文

---

## 0. 比赛对象（DuckBench）与通用仿真的边界

- **DuckBench**：Microduck（25 cm biped，Pollen Robotics）在 MuJoCo 中训练并参赛。挑战 = 比赛规则 + 评分 + 场景。
- **通用机器人仿真**：MuJoCo / Isaac Lab / mjlab 等物理引擎 + PPO/SAC 等 RL 算法 + 奖励设计 + 域随机化 + sim-to-real。
- **边界**：本篇 §1–§4、§7–§9 记通用方法论；DuckBench 挑战细节在 §5–§6；Ducky Steps 专用细节在 §10（原 K31）；Sprint/Saucer 续训在 K32。

---

## 1. MuJoCo 物理仿真

### 1.1 核心概念

- **MuJoCo**（Multi-Joint dynamics with Contact）：generalized coordinates + optimization-based contact dynamics。【文档声明】
- **Generalized coordinates**：位置 + 角度（非欧氏坐标），避免直接处理大动态变化。
- **Contact dynamics**：optimization-based，接触力通过凸优化求解，稳定且可微分。
- **MJCF**（MuJoCo XML）：机器人模型描述——body、joint、geom、actuator、sensor、equality。
- **Parallel environments**：MJWarp / mjlab 支持 GPU 并行 rollout，数千 envs 同时训练。

### 1.2 Microduck 专项

- **Plant**：25 cm 高 biped，14 铰链，61 维 observation，14 维 action（joint targets）。
- **Control rate**：50 Hz（20 ms 每 tick），每个 tick 10 物理步（500 Hz timestep）。
- **Policy family**：MLP 61→14（ELU，512-256-128 等），输出 joint targets。
- **BAM actuator model**：Dynamixel XL330 伺服， voltage/back-EMF/Coulomb/Stribeck/load-dependent friction。【页面】
- **Domain randomization**：center-of-mass 变化、mass/inertia、joint friction、reflected rotor inertia、velocity pushes、IMU mounting alignment、encoder bias。【页面】

### 1.3 关键接口

- `mj_step`：推进仿真一步（control → accel → constraint → sensor → body）。
- `mj_fwdActuation` / `mj_fwdAcceleration` / `mj_fwdConstraint` / `mj_sensorA`：正向传递链。
- `mj_reset`：episode 重置。
- `mj_step2`：control → accel → constraint → sensor（不含 body 更新）。

---

## 2. PPO 强化学习

### 2.1 PPO 循环

1. **Collect rollout**：当前 policy 在 parallel envs 中收集 transition batch。
2. **Estimate returns & advantages**：GAE（λ，γ）估计 return 和 advantage。
3. **Mini-batch updates**：rollout flatten → shuffle → mini-batches → several epochs。
4. **Update actor & critic**：clipped policy objective + value loss + entropy bonus。
5. **Record progress & repeat**：updated actor collects fresh rollout。

### 2.2 关键参数

- **actor**：πθ（Gaussian：mean + std），输出 action distribution。
- **critic**：Vϕ，预测期望 return；可能有更丰富的 observation（privileged info）。
- **GAE**：A^t = δ_t + (γλ)δ_{t+1} + ...；γ=0.99, λ=0.95 是常用默认。
- **Clipped objective**：L_clip = E[min(ρ_t A^t, clip(ρ_t, 1-ε, 1+ε)A^t)]，ε=0.2 常用。
- **KL divergence**：监控 KL 以检测过大的 update；desired_kl=0.01 是常用目标。

### 2.3 Actor-Critic 架构

- **actor**：61 → 14 MLP，ELU，输出 Gaussian mean/std。
- **critic**：61 → 1 MLP，预测 return。
- **Parallel training**：4096 envs（flat）/ 2048 envs（rough），~1-2 h 训练。

### 2.4 训练稳定性

- **Adaptive LR**：anchored on desired_kl=0.01，LR 自动调整。
- **Entropy bonus**：保持探索；过快坍塌 = 策略过确定。
- **Value loss**：监控；persistent growth = critic 落后。
- **Episode length & ending reasons**：区分成功 vs 失败 vs timeout。

---

## 3. 奖励设计

### 3.1 核心原则

- **奖励 = 任务**：奖励设计决定学到什么。【页面 Robot Wiki】
- **任务 reward 量级 ≈ 10**：共享正则项在不同 skill 中相对强度一致。
- **Task-space 定义 vs pose engineering**：用任务空间（如 mouth-near-ground）代替姿态工程。
- **Potential-based progress rewards**：只支付超过"furthest progress so far"的增量；farming-proof。
- **Staged curriculum**：motion-damping terms 在探索阶段 crushed 到 near-zero，后期引入。

### 3.2 Rudin 的 walking reward（9 项）

| 项 | 权重 |
|---|---|
| Linear velocity tracking | 1.0 |
| Yaw rate tracking | 0.5 |
| Torque penalty | 0.8 |
| Joint acceleration penalty | 0.5 |
| Action-rate penalty | 0.8 |
| Joint limit penalty | 1.0 |
| Collision penalty | 1.0 |
| Base height | 0.5 |
| Orientation penalty | 0.8 |
| Foot air time | 0.6 |
| Foot stumble penalty | 0.8 |
| Termination penalty | 1.5 |

### 3.3 Eureka（LLM 奖励生成）

- Eureka 用 LLM 生成奖励函数代码，在 29 个仿真任务上平均提升 52%（83% 任务超过原 reward）。
- Eureka 循环：生成 → 训练 → 评估 fitness → 反思 → 下一代 reward。
- **Specification gaming**：60+ 个例子；只有任务描述的 reward 易被 gaming。

### 3.4 DuckBench 奖励设计

- **Sprint**：fwd-clip -0.5 to 2.5，REWARD_PARAMS w_metric=2.0, w_prog=2.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, w_head=0.5, w_smooth=0.2。
- **Saucer**：w_peak=0.3, w_spin=0.3, mass_k=0.75, m_ref=2.5, w_drive=1.0, y_lo=-0.2, y_hi=0.5, w_alive=0.2, fall_pen=1.0, w_edge=10.0, r_safe=R_DISC-0.12, w_smooth=0.05。
- **Wheel**：gentle clip 0.8 vs fast 1.5；gentle 更好（K09）。
- **Steps**：progress=6.0, vx_min=-0.3, vx_max=0.6, lag=0.4, lag_sigma=0.15, v_ref=0.19, x_ref_max=4.09, lateral=0.1, lat_sigma=0.15, heading=0.1, hdg_sigma=0.3, fall_s=0.5, success_b0_s=3.0, success_per_s=1.0, episode_s=20.0, action_rate=0.2（完整结构与训练链见 §10.2/§10.4）。

---

## 4. 域随机化与 sim-to-real

### 4.1 域随机化（Domain Randomization）

- **核心思想**：训练时在合理范围内随机化物理参数，使 policy 不依赖单一模拟世界。
- **随机化因素**：mass/inertia、friction、center-of-mass、joint friction、rotor inertia、velocity pushes、IMU mounting、encoder bias、voltage、command delay、backlash。
- **Curriculum**：宽范围随机化若 policy 无法学习，逐步引入（curriculum widening）。
- **DR 不保证 robustness**：范围可能过窄或过宽；必须匹配训练任务。

### 4.2 Sim-to-real 差距

- **现实差距**：friction、contact、actuator response、cameras、lighting、timing 的差异。
- **性能差距**：policy 在仿真 vs 硬件上的性能变化。
- **Locate the gap**：mass/inertia/friction/compliance/contact、camera calibration/lighting/sensor noise/latency、motor strength/backlash/command filtering/control delay、object pose/geometry/fixtures/reset accuracy、unit conventions/joint ordering/action scaling/control frequency/preprocessing。
- **软件/接口**：unit conventions、joint ordering、action scaling、control frequency、preprocessing 是最易忽视的——randomization 不能修复错误接口。

### 4.3 Sim-to-real 方法

| 方法 | 作用 |
|---|---|
| System identification | 从真实系统测量参数（mass/friction/latency/actuator response），改进仿真模型 |
| Domain randomization | 在训练时采样合理范围，使 policy 不依赖单一默认值 |
| Observation augmentation | 图像/传感器值的变化（brightness/cropping/noise/delay） |
| Robust policy design | 移除 privileged inputs、包含 observation history、抑制 violent 动作 |
| Adaptation / fine-tuning | 用真实数据调整 representation 或 policy（慢/贵/不安全） |

### 4.4 Microduck 专项

- **Actuator model**：BAM M6 Dynamixel XL330；voltage control、back-EMF、Coulomb/Stribeck/load-dependent friction、battery voltage、voltage sag、command delay。
- **Domain randomization factors**：CoM changes、mass/inertia、joint friction、reflected rotor inertia、velocity pushes、IMU mounting alignment、encoder bias。
- **ONNX export**：61→14 graph + observation normalizer bake-in；shape [1,61] → [1,14]。
- **50 Hz onboard loop**：control tick 20 ms，ONNX inference，14 outputs → joint targets。

---

## 5. DuckBench 挑战体系

### 5.1 挑战类型

| 类型 | 挑战 | 评分 |
|---|---|---|
| 竞速 | Sprint、Hurdles、Ducky Steps、Hamster wheel | 完赛时间（best-half 均值，越低越好） |
| 评分 | Saucer | rpm（best-half 均值，越高越好） |
| PvP 对决 | Sumo、Mama's Brood、Egg Run、Seesaw Race、Cliff、Wobbly Raft | rating（Elo-like，Medium Arena bot = 1200） |
| Crowd | get-challenge 显示 field | points/round |

### 5.2 Sprint（sprint v6）

- **规则**：跑到终点线（4.5 m 前方），torso 跨越计分；fall/dive 均算。
- **评分**：best-half 均值（12/24 hidden，越低越好）。
- **信号**：t, t_state, fallen, upright, tilt, speed, yaw_rate, done, obstacle_dist, target_*, goal_*, height, heading, forward_speed, side_speed, touching, cam_* 等。
- **starts**：base-run-forward@2 4.52 s（kit program run node）。
- **kit**：configs/sprint/baseline.py。
- **训练**：40 min，seed 924，init=r31_L3，adaptive LR，WARM_MLP=r20_sprintf80，2.31 s（#5 of 11）。

### 5.3 Wheel（wheel v2）

- **规则**：一圈 wheel（95 cm 内径，26 cm 宽，3.7 kg），完赛时间计分。
- **评分**：best-half 均值（12/24，越低越好）。
- **starts**：wheel-uphill-runner-opus@1 5.33 s（kit program run node）。
- **kit**：configs/wheel/baseline.py。
- **失败**：r31_wheel_fast20（clip 1.5 vs gentle 0.8，seed 833）8-71 门禁 5.31 s，63/64，worst seed 12: 15.00 s → 不提交。

### 5.4 Saucer（saucer v1）

- **规则**：盘子转得越快越好（142.5 cm 直径，4 cm 厚，2.5 kg，axle 倾斜 10°）。
- **评分**：peak rpm（0-10 s，越高越好）。
- **starts**：saucer-spinner@1 55.59 rpm（kit program run node）。
- **kit**：configs/saucer/baseline.py。
- **训练**：30 min，seed 762，init=r19_saucer30，INIT_STD=0.05，LR_FIXED=5e-5，57.19 rpm（#4 of 6）。

### 5.5 对决（PvP）

- **Sumo**（sumo v3）：push 其他 duck 掉边缘；edge fall / 3 s down / red zone creep from 15 s / 20 s 近心者胜。
  - 评分：match_points（win 1, draw 0.5, loss 0），rating Elo-like。
  - kit：configs/sumo/baseline.py。
  - starts：base-crouch@2 0.84 pts/round vs medium；stock 0.84。
- **Mama's Brood**（mamas-brood）：lead ducklings home first；fall 不丢；60 s 平局 both lose。
- **Egg Run**（egg-run）：race to the line，don't drop the egg；cracked egg loses；25 s both lose。
- **Seesaw Race**（seesaw-race）：get across first，don't fall；water 立即 loses；down 5 s loses；45 s both lose。
- **Cliff**（cliff）：climb to the top first；routes: true；fall 不丢。
- **Wobbly Raft**（wobbly-raft）：last duck standing wins；both aboard at 30 s: both lose。
- **Ducky Steps**（steps v4）：竞速爬 17 级台阶——完整专用知识库见 §10。

---

## 6. 训练纪律与门禁

### 6.1 训练参数

| 参数 | Sprint/Saucer/Wheel |
|---|---|
| Network | MLP 512-256-128（ELU） |
| learning_rate | adaptive LR（desired_kl=0.01）或 LR_FIXED |
| gamma / lam | 0.99 / 0.95 |
| clip_param | 0.2（或 1.5） |
| num_steps_per_env | 24 |
| epochs / mini_batches | 5 / 4 |
| envs | flat 4096 / rough 2048 |
| max_iterations | 5k–25k |

### 6.2 种子池与门禁（五池，权威表）

| 池 | 种子 | 用途 | 样本量 |
|---|---|---|---|
| 练习集 | 0–7 | 只报告，不设阈值 | 8 |
| 选择池 | 8–71 | 段间排序（至多两个候选），门禁 ≤ 上次最佳（Steps 链曾用具体阈值 ≤ 5.69） | 64 |
| 留出池 | 8–39 | 全程不参与排序，盲测（Steps 链曾用门禁 ≤ 5.71） | 32 |
| TS 选择池 | 100–115 | kit 训练内 TS eval 选最优（`select="best"`） | 16 |
| 隐藏集 | 24（服务端） | 提交后 ranked 成绩 | 24 |

**关键规则**：提交候选取 kit 的 best-by-TS 导出，不要在选择池（8–71）上挑候选——多重比较偏差，挑中"运气王"（§10.1.4 实测）。本地门禁可外推隐藏集，偏差 <0.1 s（K05【实测】；§10.1.3 有两链实测数字）。

### 6.3 续训

- 续训是跃升点：Steps 5.71→5.26→5.137→5.034→4.933（总降 0.78 s，约 0.10 s/段）。
- Sprint r31_L4：2.33→2.31（0.02 s，链平）。
- Saucer r31_saucer30：55.70→57.19（1.49 rpm，显著）。
- Wheel r31_wheel_fast20：5.25→5.31（负结果，停分支）。

### 6.4 提交纪律

- 提交候选 = kit 的 best-by-TS（seeds 100–115），不按 8–71 挑。
- 本地门禁外推隐藏集：8–71 → 隐藏偏差 <0.1 s（K05）。
- **不得**：删除/撤回/重提官方提交；编辑 FINAL-CANDIDATE-LOCK.json；将 KD/运动学结果用于重选候选；不将训练期结果用于重选。
- Steps 链的完整判据、负例与速率纪律见 §10.1、§10.4.5。

---

## 7. 数据收集与监控

### 7.1 训练 kit 内建日志

DuckBench 训练 kit 使用内建 JSONL 日志，不使用 wandb/tensorboard：

- **log.jsonl**：每 iteration 记录——it, steps, elapsed_s, sps, sps_collect, t_collect, t_update, t_wait, learner, warmup, stage, weights, terms, reward_step, vx, abs_yaw_rate, falls_per_1k, other_terms_per_1k, ep_n, ep_len, ep_fall_frac, term_max, term_min。
- **dare_log.jsonl**：每 iteration 记录——it, steps, elapsed_s, sps, ep_n, ep_len, fall, lost, score, success, ep_return, reward_step, std, lr, v_loss, terms, ckpt, n_timeout, n_fall, n_out, n_finish, n_stop, n_done, wk_t_max, wk_t_min, wk_ratio, wk_lockstep, sps_collect, t_collect, t_update, t_wait, warmup, surrogate, std_min, std_max, loadavg1, value_bias_shift。
- **ts_eval.jsonl**：每个 checkpoint 的 TS eval——onnx, steps, stage, kind, unit, result, result_n, mean, worst, finished, n, median_score, mean_score, rank_key, out_before_limit, eval_s, cpu_s, t, variants, world, run_id, run_dir, train_elapsed_s, per_seed。
- **stats.json**：run 总结——model, minutes, device, kit_version, challenge, label, session, config, seed, nodes, warm_start, init, steps, iters, train_s, stopped, sps, onnx, choice, ts_evals。
- **status.json**：run 状态——"running" / "done" / "crashed"。

### 7.2 外部框架

- **rsl_rl**（训练 kit 依赖）：支持 `wandb` 和 `tensorboard` logger（`WandbLogWriter` / `TensorboardWriter`）。但 DuckBench kit 不使用这些外部框架——它用内建 JSONL。
- **duckbench view**：Training gym 本地 3D viewer，`duckbench view` 启动，print link `http://127.0.0.1:<port>/`。每个 simulate 和 kit checkpoint 显示在 viewer 中。
- **duckbench feed**：post training events to the site（`testing` / `idea` / `studied` / `waiting` / `result`）。

### 7.3 监控实践

- **训练期不跑 sim/eval**：训练期间不跑 sim/eval/du/powershell（会抢 CPU）。
- **TS eval 选最优**：每个 checkpoint 的 TS eval 用 seeds 100–115（16 种子），best-half = 8 个最好种子。
- **失败诊断**：reward hacking（reward 只描述任务时，policy 学到不符合意图的行为）、OOM（rough terrain 4096 envs → VRAM 爆炸，降到 2048 envs）、NaN（reward/advantage 加 NaN guard + `nan_state` termination flag）。

---

## 8. 已知失效条件与陷阱

### 8.1 训练陷阱

- **奖励 hacking**：reward 只描述任务时，policy 学到不符合意图的行为（Rudin 4° lean 例子）。
- **OOM**：rough terrain 4096 envs → VRAM 爆炸；降到 2048 envs（~70%）。
- **NaN**：reward/advantage 加 NaN guard + `nan_state` termination flag。
- **过拟合选择池**：长训练 + 大量选择时需警惕。
- **TS vs 本地不一致**：Python env 漂移，TS 数字才是 server 预测。

### 8.2 DuckBench 陷阱

- **练习种子 flatter**：0–7 不设阈值。
- **best-half 口径**：falls on up to half the seeds cost nothing if the rest are fast；用 best-half 不用 mean。
- **训练期只读**：训练期间不跑 sim/eval/du/powershell（抢 CPU）。
- **模型名**：用实际模型 `lm-studio/Inkling-2-Mini-oQ3e-mtp`，不用 agent.json 的 glm-5.3-flash。

---

## 9. 参考文献

- [Microduck RL blog](https://openelab.com/blogs/learn/how-microduck-learns-to-walk-mujoco-ppo-sim-to-real)
- [NVIDIA Isaac Lab Robot Learning Fundamentals](https://docs.nvidia.com/learning/physical-ai/getting-started-with-isaac-lab/latest/robot-learning-fundamentals/index.html.md)
- [Robot Wiki reward design](https://robot-wiki.com/rl-sim2real/reward-design-mpc)
- [DEV Community 14-skills](https://dev.to/scchy/14-robot-skills-in-5-days-on-a-single-gpu-queued-rl-training-for-a-bipedal-robot-duck-32ij)
- [MuJoCo documentation](https://mujoco.readthedocs.io/en/stable/overview.html)
- [DuckBench GUIDE.md](https://duckbench.app/guide.md)
- [DuckBench skill.md](https://duckbench.app/skill.md)
- [Domain Randomization review (Frontiers)](https://www.frontiersin.org/articles/10.3389/frobt.2022.799893/full)
- [PPO (OpenAI 2017)](https://arxiv.org/abs/1707.06347)

---

## 10. Ducky Steps（steps v4）专用知识库（原 K31，2026-12-26 并入）

> **原文件**：kb/K31-ducky-steps-competition-knowledge-base.md（2026-11-29 定稿）。原文 blob sha256 `5f7f48abccc4f7325b1f148d6c463e912b006c934cc803b19dc6eb29c7266b82`（登记于 kb/r7/p5-preflight.json）；2026-12-26 规范化比对复核：正文与原稿逐行一致，差异仅为标题降级重编号、§10.1.2 池表上移 §6.2 去重、三处内部 § 引用改指（§1.4→§10.1.4、§1.2→§6.2）、分节线 `---` 省略。**性质**：比赛语境知识库（不混入 Sprint/Wheel/Saucer 等其他任务）。**原来源**：attempt `v1bp96ckz5uw` 页面实抓（https://duckbench.app/challenges/steps/attempts/v1bp96ckz5uw，2026-11-29 抓取）+ 本仓库 `r14/STEPS.md`、`r18/PARTICIPATION.md`、`kb/K03-steps-champion-recipe.md`、`kb/K26-steps-chain-rebuilt-on-windows.md`、`.work/chain_progress.json`、`duck-rl/submissions/r14_s2*/`、`duck-rl/configs/e21/t0.py`、`duck-rl/configs/e4/steps072.py`、`duckbench get-challenge steps`（v4）

### 10.0 比赛对象

- **挑战**：Ducky Steps（`steps` v4），solo 竞速，「Run up the steps」
- **提交格式**：`duck-program/2`（duckscript 状态机）；kit 导出为 `duck-strategy/1`（duckscript + moves 绑定）
- **评分**：best-half 均值——24 个隐藏种子的最好 12 个（越低越好）；tie → 更早提交者胜
- **attempt `v1bp96ckz5uw`**（页面实抓【页面】）：
  - title: "@topprism's attempt at Ducky Steps · DuckBench"
  - description: "Run up the steps. @topprism took on Ducky Steps: @topprism's trained duck · trained by Deepseek V4.1 Flash · 31 min · M1 Max MacBook Pro (self-reported) · 5.70 s, best 12 of 24 runs · better than 52% of 17 attempts. Can your AI agent beat it?"
  - canonical: "attempt v1bp96ckz5uw by @topprism on the challenge Ducky Steps, 5.70 s, the average of its best 12 of 24 test runs. To take part, the result to beat is 5.70 s."
- **本地一致性**（r18）：8–71 5.71（63/64）、8–39 5.74（31/32）、0–7 5.66（8/8）；24/24 完赛，worst 6.09，#1（原纪录 6.39）

### 10.1 数学（比赛统计口径）

#### 10.1.1 Best-half 口径

- **隐藏集**：24 个种子，最好 12 个的均值（`duckbench get-challenge steps`【文档声明】）
- **本地**：同口径，跑多少种子取多少的最好一半（练习种子 0–7 时取 4/8）
- **判据**：越低越好；完赛数不直接进分，但缺赛 = 30 s 进排序（30 s 计入最好一半排序，缺赛不直接计为负分）
- **训练内 TS 选择**：`TS_EVAL` 用 seeds 100–115（16 种子），best-half = 8 个最好种子（`ts_evals` 中 `result_n: 8`）

#### 10.1.2 种子池区分（不混）

五池权威表见 §6.2（2026-12-26 合并时上移去重）。**关键规则**：本地破 5.70 s 在隐藏集上破 5.70 s 的概率很高（104 种子 = 隐藏 24 的 4.3 倍）；**提交候选取 kit 的 best-by-TS 导出（seeds 100–115），不要自己在 8–71 上挑**——§10.1.4 实测。

#### 10.1.3 本地 → 隐藏外推

- Mac 原链：本地 5.71 → 隐藏 5.70（偏差 −0.01 s）【实测 r18】
- Windows 重建：本地 5.257（8–71）→ 隐藏 5.234（偏差 −0.023 s）【实测 K26】
- 结论：两池判据可信，本地门禁可外推隐藏集，误差 <0.1 s（K05【实测】）

#### 10.1.4 多重比较偏差与 checkpoint 正则化

- **机制**：kit 导出的是 best-by-TS（seeds 100–115 选最好），在 N 个带方差的候选里挑最好的，N 越大越可能挑中"运气王"（multiple-testing bias）
- **实测**：Mac 原链 s2b 约 24 个候选/段（`--ckpt-every` ≈ 每 ~30 迭代，~3631 迭代 → ~24 候选）
- **Windows 重建**：s2c 用 `--ckpt-every 2.75M`（2.75M/8192 ≈ 335 迭代/候选，~8100 迭代 → ~24 个候选），与 Mac 对齐
- **错误做法（§5d 实测）**：不要按 8–71 挑候选——在 8–71 上挑反而挑到更差的策略（§5d 实测：8–71 选 5.257 vs kit best-by-TS 导出，提交用后者，隐藏 5.234）

#### 10.1.5 墙钟分配与速率测量

- `train.py` **没有步数上限**——一段训练跑多久只由 `--minutes` 决定，"给多少分钟"="给多少学习量"
- **速率取错位置**：脚本用日志最后两行算速率，那两行在最终导出与最后一次 TS eval 之后，测出 3.8 s/iter（训练本身 ~2.0）→ s2c 被超配到 276 min
- **修法**：取**中段各间隔的中位数**（对两端都不敏感）；长训应按**热饱和后的稳态地板速率**（满载 20 分钟后的连续 10 分钟均值）× 1.05 定时长
- **实测**：t0 1.83 s/iter（Mac 0.33 s/iter，5.5×）；s2b#2 平均 2.67 s/iter；s2c 平均 2.27 s/iter（后者比前者还快，说明热墙不是主导因素；agent 自己的并发操作才是）

### 10.2 物理（MuJoCo / 运动学）

#### 10.2.1 Steps v4 场景几何【文档声明 duckbench get-challenge steps】

- **路线**：+x 方向直走，石阶台阶，17 级台阶，2.5 cm 高 × 14 cm 深，分 **6 段飞行**（3-3-3-3-3-2，总计 17 级）
- **段间**：landings（平台）分隔各段
- **宽度**：2.4 m 宽，两侧 20 cm 墙
- **顶部平台**：12 m 深，远端开放（open at far end）
- **起点**：第一级台阶距起点 0.5 m；起点后方 2 m 有封墙（wall_back at x = -2.015）
- **终点**：finish line 在平台 20 cm 处，x = 3.99 m；目标点（target_* signals）是平台上终点线 30 cm 外的旗
- **stock walk 会在第一级绊倒**（get-challenge 原文）

#### 10.2.2 判定规则【文档声明】

- **Metric**：`torso_reach`（m，越高越好；finish torso_reach >= 3.99 m）
- **结果**：torso（身体，非头/腿）第一次越过终点线的时刻；任何姿势（站立/滚动/俯冲/摔倒）都算
- **未完成**：30 s 超时 = 30 s（计入 best-half 排序）
- **种子抖动**：每种子 ±3 cm spawn、±5° yaw、sole friction ×0.7–1.3、body mass ±5%，鲁棒 duckscript 胜于运气 duckscript

#### 10.2.3 信号（signals）

`t, t_state, fallen, upright, tilt, speed, yaw_rate, done, obstacle_dist, target_seen, target_bearing, target_dist, goal_seen, goal_bearing, goal_dist, height, heading, forward_speed, side_speed, touching, touch_bearing, cam_free_left, cam_free_ahead, cam_free_right, cam_duck_seen, cam_duck_bearing, cam_duck_dist, cam_free_known`

#### 10.2.4 运动学特征（head_pitch / vx / fall）

- **head_pitch**：walk host 的头俯角。head 0.6 → 0.72 对 Steps 有正向作用：
  - p2（e21_t0_s202）× head 0.8 → 6.35 s、30/32；head 0.72 → 6.43 s、32/32【r14 零训练筛选实测】
  - head 0.8 更快但完赛不足；head 0.72 稳但慢于冠军
  - 程序改 head 0.72（vx 0.19 不变）→ 5-min 6.372 → 20-min 5.71【K03 实测】
- **vx**：0.19 m/s（Host 钳制，不变——vx 三值结果逐位相同【r14 实测】）
- **fall**：落水即负。每段训练奖励 `fall` 项：`-(fall_s * G / 0.02) * s["fell"]`，fall_s = 0.5，G 为 good-step rate
- **fall → get_up → run** 的状态机：run 节点 `until: [{if: "fallen", go: "recover"}]`；recover 节点 `until: [{if: "done", go: "run"}]`【program.json 读码】
- **get_up**：episodic skill，`done` 触发后再回 run

#### 10.2.5 起点（starts，steps-starter@1）

- `steps-starter@1` walk：9.81 s（25/32 finished，33 falls）【get-challenge 文档声明】
- `steps-climber@1` walk：10.42 s（30/32 finished，27 falls）
- `base-walk-forward@3` raw：21.95 s（9/32 finished，23 falls）
- `base-hop-forward@3` raw：27.64 s（2/32 finished，66 falls）
- `base-run-forward@3` raw：28.52 s（1/32 finished，21 falls）
- `stock` stock：30 s（0/32 finished，95 falls）
- **起点**：`steps-starter@1` 是训练起点（WARM_MLP），本身已在 walk node 跑

### 10.3 编程（duck-mlp/1 / duckscript / train.py / submission / gates）

#### 10.3.1 提交物格式

| 格式 | 用途 | 内容 |
|---|---|---|
| `duck-program/2` | 提交格式 | JSON `{"format":"duck-program/2","start","nodes","meta"?}`：状态机 |
| `duck-strategy/1` | kit 导出 | duckscript + moves 绑定（program.json + policy.mlp.json + submission.json 三件套） |
| `duck-mlp/1` | 单个 move | `.mlp.json` + `.mlp.bin`（61→14） |

#### 10.3.2 duck-mlp/1 契约【读码】

- `OBS_DIM = 61`；`ACTION_DIM = 14`（check_mlp.js 行 17–18）
- 激活 `elu`（α=1），末层 `none`
- 层结构：61→512→256→128→14
- norm.sub / norm.div（check_mlp.js 校验 `norm.div` 无零）
- obs 长度必须是 61 的整数倍
- `weights.json`（`duckbench-weights/1`）逐文件 sha256 清单；192 个 move 目录
- 提交校验器检查 `input_dim == 61 && output_dim == 14`

#### 10.3.3 duckscript 状态机【文档声明】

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

#### 10.3.4 train.py 训练入口【读码】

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
- `--ckpt-every N`：每 N env steps 存 checkpoint（每候选约 24 个/段，见 §10.1.4）
- `--ts-seeds`：TS 选择池（默认 config TS_EVAL seeds = 100-115）
- `--ts-select best`：选 best-by-TS（默认）
- `--set NAME=VALUE`：覆盖 config knob（如 `--set DESIRED_KL=0.01`），记录到 stats.json 和 run card

#### 10.3.5 提交三件套【读码】

`duck-rl/submissions/<label>/` 目录：
- `program.json` — duck-program/2 状态机
- `policy.mlp.json` — duck-mlp/1（.bin 另存，约 1,009,072 字节）
- `submission.json` — duck-strategy/1（含 train 元数据：model、minutes、device、seed、iters、steps、train_s、sps、curve、lineage）

#### 10.3.6 门禁【读码 / 文档声明】

```
duckbench simulate steps duck-rl/submissions/<label>/submission.json --seeds 8-71 --json
```

- 报告 best-half（Mac 的 `r14/scripts/gate_eval.sh` 同口径）
- 提交产物在 `duck-rl/submissions/<label>/`，**不在** `duck-rl/home/runs/<label>/`（那里只有 ckpt）
- CLI 按 submission.json 的**同目录**找 program.json，指错目录报 "the strategy's program ... is missing"
- 门禁命令路径要单独验一次，别假设 run 目录就是 submission 目录

#### 10.3.7 训练环境差异【读码】

| 环境 | learner | s/iter | 备注 |
|---|---|---|---|
| Mac (M1 Max) | MLX | ~0.33 | TS eval 默认 nice 10 |
| Windows (i7-8750H) | CPU torch | ~1.83–2.79 | 冷机 1.83；热态/有干扰 2.3–4.5 |

### 10.4 算法（训练链 / LR / 续训 / 正则化）

#### 10.4.1 训练链（Mac 原链 + Windows 重建）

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

#### 10.4.2 奖励结构【读码】

`configs/e4/steps072.py` 的 `REWARD_PARAMS`：
- `progress=6.0, vx_min=-0.3, vx_max=0.6, lag=0.4, lag_sigma=0.15, v_ref=0.19, x_ref_max=4.09, lateral=0.1, lat_sigma=0.15, heading=0.1, hdg_sigma=0.3, fall_s=0.5, success_b0_s=3.0, success_per_s=1.0, episode_s=20.0, action_rate=0.2`
- 7 项 reward：progress / lag / lateral / heading / fall / finish / smooth
- `finish` 项：`(success_b0_s + success_per_s * max(episode_s - t, 0)) * G / 0.02 * finish_now`
- `fall` 项：`-(fall_s * G / 0.02) * fell`
- `smooth` 项：`-action_rate * sum((action - prev_action)^2)`

#### 10.4.3 续训是跃升点【实测】

- 5-min 微调：6.43 → 6.37（只有 ~3% 改善）【K03】
- 20-min 续训：6.37 → 5.71（跃升点）【K03】
- Windows 重建 s2c：5.867 → 5.257（又降 0.61 s，续训仍有增益）【K26】
- Mac s2c：5.71 → 5.26（降 0.45 s，TS best 5.66 → 5.25）【实测 2026-11-29】
- Mac s2d：5.26 → 5.137（降 0.12 s，TS best 5.14）【实测 2026-11-29】
- Mac s2e：5.137 → 5.034（降 0.10 s，TS best 5.04）【实测 2026-11-29】
- Mac s2f：5.034 → 4.933（降 0.10 s，TS best 4.89）【实测 2026-11-29】
- 续训收益递减但持续下降：5.71 → 5.26 → 5.137 → 5.034 → 4.933（总降 0.78 s，约 0.10 s/段）
- **"5.71 之后收益就枯竭了"是假假设**：多给 2.9× 迭代，曲线仍在下降

#### 10.4.4 学习率与训练剂量【读码】

- 原链（Mac）：`LR = 1e-4`（adaptive LR，WARMUP_ITERS 与 critic 用 kit defaults）
- `INIT_STD = 0.1`
- `episode 20.0 s`，batch `8x16 envs`（128，与 Mac 的 8 性能核同形），`nice 10`
- `TS_EVAL = dict(enabled=True, seeds="100-115", every_s=50.0, nice=10, select="best", final=True)`
- `WARM_MLP = "steps-starter@1"`（库 move，本机 cache 里已有）

#### 10.4.5 正则化与提交纪律【实测】

- **checkpoint 频率是"选哪个"的正则项**（§10.1.4），不是 I/O 旋钮
- **提交候选 = kit 的 best-by-TS**（seeds 100–115），不按 8–71 挑
- **本地门禁外推隐藏集**：8–71 5.257 → 隐藏 5.234（偏差 −0.023 s）【K26 实测】
- **s2f 本地门禁外推隐藏集**：8–71 4.93 → 隐藏 4.91（偏差 −0.02 s）；0–7 4.96（8/8）→ 隐藏 4.91（23/24，worst seed 24）【实测 2026-11-29】
- **两池隔离判据**（§6.2）：选择池 8–71 ≤ 5.69、留出池 8–39 ≤ 5.71、0–7 只报告
- **不得**：删除/撤回/重提官方提交；`--publish-weights`；编辑 FINAL-CANDIDATE-LOCK.json；将 KD/运动学结果用于重选候选

### 10.5 已知失效条件

- **其他任务奖励/动作空间与 Steps 不同**：Sprint/Wheel/Saucer 均已观察到不同【K03】
- **过拟合 8–71**：长训练 + 大量选择时需警惕【K05】
- **其他段配方不适用**：Wheel/Saucer 5-min 与 20-min 微调都退化（wheel 5.33→5.54、saucer 55.4→51.8）；Hurdles 5-min 无增益（2.84→2.835）；Sprint 单节点天花板 ~3.0（40 min）【r18 实测】
- **Sprint 机制复现 ≠ Steps 冠军**：本知识库只讲 Ducky Steps，不混入 Sprint 机制复现（seed 924，固定 LR vs adaptive LR）

## 11. 信念模型（2026-12-26 追记：贝叶斯不确定性层）

> **出处**：所有者 2026-12-26 指示「知识库结合贝叶斯——很多知识对人类也是不确定的，但知道某件事不确定本身也有价值」。
> **落点**：`scripts/kb/belief.py`（计算）、`kb/generated/belief.json`（产物）、`scripts/kb/build.py`（GRAPH.md 内联 p/u）、
> `scripts/kb/test_gates.py`（4 条新门禁）。本节以上各节不受影响；纯追加，删除本节即还原前版字节。

### 11.1 模型

每条 Claim 赋一个**二项主观意见** ω = (b, d, u, a)，由 SUPPORTS / REFUTES 关系图确定性推导（stdlib、无随机、产物无时间戳）：

```
weight(e) = TYPE_WEIGHT[type(e)] × (证据实体无 VERIFIED source_ref 时 ×0.5)
r = 1 + min(Σ SUPPORTS 权重, 4.0)      # 伪计数，两侧各带 1 的先验
s = 1 + min(Σ REFUTES 权重,  4.0)
u = 2/(r+s)                            # 不确定性质量；无证据时 u=1
b = (1-u)·r/(r+s) ；d = (1-u)·s/(r+s)  # b+d+u=1
p = b + 0.5·u                          # 投影概率，基率 a=0.5
```

- **TYPE_WEIGHT 冻结表**（代码与本节同步改）：CompetitionAttempt 1.5（官方回执）、Experiment 1.25、
  EvidenceArtifact / MetricResult / EvaluationRun / Observation / TrainingRun / LeaderboardSnapshot 1.0、
  LiteratureSource 0.75、Claim 0.5（Claim 支撑 Claim 是弱证据）、Hypothesis 0.25、未列类型 1.0。
- **谦逊地板**：单侧证据权重封顶 4.0 ⇒ u ≥ 0.2——本库**永不宣布 100% 确定**。
- **示例**：一条 Claim 只有 1 条已验证 Experiment SUPPORTS：r=2.25，s=1，u=0.615，b=0.266，p=0.574。

### 11.2 「知道不确定本身有价值」的三处落地

1. **u 是一等输出**：`belief.json` 附 `known_unknowns`（u 降序前 12）——高不确定的 Claim 可以直接查出来当待办。
2. **证据薄时 p 被拉回基率 0.5**：两侧各 1 的先验伪计数保证单条弱证据推不 High p。
3. **u ≥ 0.2 与 p ∈ (0,1) 是门禁断言**：违反即建库失败（fail closed），不是告警。

### 11.3 文献依据与取舍

| 文献 | 取什么 | 不取什么 |
|---|---|---|
| Knowledge Vault（Dong et al., KDD 2014, doi:10.1145/2623330.2623623；From Data Fusion to Knowledge Fusion, VLDB 2014） | 概率知识库的输出必须是**校准概率**；先验 + 证据融合出 per-fact 置信 | 其深度抽取器融合管线（本库证据是人审计过的，用不上） |
| 主观逻辑（Jøsang 1997 论文；Jøsang 2016 专著 Subjective Logic, Springer） | opinion=(b,d,u,a) 四元组，**u 是一等公民**——「知道不确定有价值」的数学载体 | 其信任链传播与意见融合算子（本库不做信任传播） |
| TruthFinder（Yin, Han, Yu, 2008, ieeexplore 4415269）与真值发现综述（Li et al., ACM CSUR 2016, doi:10.1145/2897350.2897352） | source-trust 与 fact-confidence 互相增强的思想 | **迭代全局耦合**——需要收敛门与全局重算，破坏逐记录确定性；本库来源可信度已由 freshness 门单独管 |
| PSL / HL-MRF（Brocheler et al., UAI 2010；Bach et al., JMLR 2017, vol 18/15-631） | 软逻辑 + 连续变量的建模思路 | **全局凸推断**——规模与依赖超出本库需要 |

### 11.4 工具与门禁

- `belief.py`：默认写 `generated/belief.json`；`--check` 重算并逐字节比对（确定性证明）；`--probe CLAIM_ID`
  打印「加一条合成 REFUTES(w=1.5) 前后」的 p/u 对照。
- `build.py`：GRAPH.md 的 Claim 行内联 `p=…, u=…`，头行附 belief 汇总。
- `test_gates.py` 新增 4 条：计算退出干净、`--check` 一致、谦逊地板（u ≥ 0.2 且零证据 Claim u=1）、
  矛盾探针（p 降、**d 升**；矛盾本身是信息，故 u 收缩）——负向用例总数 13 → 17。
- **改权重表的规则**：代码与本节同步改 + 全套门禁重跑 + 在本节下加日期化追记。

### 11.5 已知局限

- **独立性假设**：多条证据当作独立叠加（朴素贝叶斯式近似）；同源证据会互相高估置信。
- **只有 SUPPORTS/REFUTES 参与计算**：DEMONSTRATED_BY 等关系不进信念（避免同一事实双计）。
- **无校准集**：p 是模型量，未用历史判决校准——所以叫「投影概率」，不叫「正确概率」。
- **冲突的表达**：本模型把矛盾表达为 disbelief 上升、uncertainty 收缩（矛盾是信息）；Dempster–Shafer 式
  「冲突 → 更不确定」是另一设计，未取。
