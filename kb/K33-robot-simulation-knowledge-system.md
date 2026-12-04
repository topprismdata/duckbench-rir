# K33 机器人仿真知识体系（通用）

**日期**：2026-11-30　**性质**：通用机器人仿真知识体系（不限于 DuckBench）
**来源**：DuckBench GUIDE.md / skill.md【文档声明】；Microduck RL 博客（openelab.com）【页面】；NVIDIA Isaac Lab Robot Learning Fundamentals【页面】；Robot Wiki 奖励设计【页面】；Robosuite / MuJoCo 文档【文档声明】；OpenELAB Microduck 学习管线【页面】；DEV Community 14-skills 单 GPU 训练【页面】
**标签**：【实测】= 自己跑的命令与输出；【读码】= 源码/包内文件位置；【页面】= 页面实抓原文；【文档声明】= 官方文档原文

---

## 0. 比赛对象（DuckBench）与通用仿真的边界

- **DuckBench**：Microduck（25 cm biped，Pollen Robotics）在 MuJoCo 中训练并参赛。挑战 = 比赛规则 + 评分 + 场景。
- **通用机器人仿真**：MuJoCo / Isaac Lab / mjlab 等物理引擎 + PPO/SAC 等 RL 算法 + 奖励设计 + 域随机化 + sim-to-real。
- **边界**：本知识库记录通用方法论；DuckBench 具体挑战细节放入 K32/K31 等专用知识库。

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
- **Steps**：progress=6.0, vx_min=-0.3, vx_max=0.6, lag=0.4, lag_sigma=0.15, v_ref=0.19, x_ref_max=4.09, lateral=0.1, lat_sigma=0.15, heading=0.1, hdg_sigma=0.3, fall_s=0.5, success_b0_s=3.0, success_per_s=1.0, episode_s=20.0, action_rate=0.2。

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

### 6.2 门禁

- **选择池**：8–71（64 seeds），段间排序，门禁 ≤ 上次最佳。
- **留出池**：8–39（32 seeds），全程不参与排序，盲测。
- **练习集**：0–7，只报告，不设阈值。
- **TS 选择池**：100–115（16 seeds），kit 训练内 TS eval 选最优。

### 6.3 续训

- 续训是跃升点：Steps 5.71→5.26→5.137→5.034→4.933（总降 0.78 s，约 0.10 s/段）。
- Sprint r31_L4：2.33→2.31（0.02 s，链平）。
- Saucer r31_saucer30：55.70→57.19（1.49 rpm，显著）。
- Wheel r31_wheel_fast20：5.25→5.31（负结果，停分支）。

### 6.4 提交纪律

- 提交候选 = kit 的 best-by-TS（seeds 100–115），不按 8–71 挑。
- 本地门禁外推隐藏集：8–71 → 隐藏偏差 <0.1 s（K05）。
- **不得**：删除/撤回/重提官方提交；编辑 FINAL-CANDIDATE-LOCK.json；将 KD/运动学结果用于重选候选；不将训练期结果用于重选。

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
