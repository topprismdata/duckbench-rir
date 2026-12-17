# 下一轮研究提案：Cliff v1 单一“速度指令缩放”零训练扫描

## 1. 假设与唯一改动

**假设 H1**：当前 `cliff-climber@1` 已达到 64/64 完成且 TS=1.000，瓶颈不是完成率或策略容量，而是现有攀爬/接近段的线性速度指令偏保守。只对现有脚本中 `finish` 触发前的第一个非 finish 移动段的**速度指令向量施加一个统一缩放标量 s**（方向不变），可在不损失完成率的前提下缩短本地完成时间，从而提高 duel 胜率/评分。

**唯一改动（单变量）**：  
- 变量：`s`，作用于现有 `cliff-climber@1` 第一非 finish 段的 `(vx, vy)` 速度向量：`(vx,vy) <- s·(vx,vy)`。  
- 网格：`s ∈ {0.94, 0.96, 0.98, 1.00, 1.02, 1.04, 1.06}`，共 7 组。  
- `s=1.00` 为对照组，即当前 `cliff-climber@1`。  
- 不新增节点、不改节点切换时刻、不改 finish move、不改 reward、不训练、不改评估器、不改 seed、不改权重拼接。  
- 若现有脚本存在多个非 finish 段，只作用于第一个非 finish 段；其余段完全冻结。

**为什么不是训练**：已有 `CLM:K34:01` / `CLM:K35:02`：Cliff cliff1 40 min PPO 续训 seed 100 未改善，TS 1.000 pts/round（32 W 0 D 0 L of 32）等于 warm_start，curve 无提升，exported checkpoint 仍是 `ckpt-0253952.pt`。在 TS 已饱和时继续 PPO 不是本轮单变量实验。

## 2. 关键变量与测量协议

### 2.1 变量与对照

- 自变量：`s`，7 点网格。  
- 对照组：`s=1.00`，同一二进制、同一机器、同一评估器、同一 seed 集，配对运行。  
- 历史记录 `2.873 s, 64/64 finished` 仅作 sanity check，不作主判据；主判据必须用本轮 fresh 运行配对对照。

### 2.2 种子池

- Dev 选择集：seeds `8–31`，共 24 个非重叠 seed。  
- Holdout 确认集：seeds `32–63`，共 32 个非重叠 seed。  
- 先用 fresh JSONL 核对 baseline 与 seed 可用性；若 seed 冲突或 baseline 不复现，立即停止并改用预注册的 `100–155` 备用池，不进入正式扫描。  
- 每个 `(s, seed)` 记录：是否完成、完成时间、是否 timeout/fall、最差时间。

### 2.3 指标

主指标：  
- **Holdout 配对平均时间差** `Δ̄t = mean_i(t_s(i) - t_control(i))`，负值更好。  
- **Holdout 配对胜率**：`t_s(i) < t_control(i) - 0.001 s` 记为 1 胜；平局/更慢记 0。

护栏指标：  
- 完成率：candidate 必须在 dev 24/24、holdout 32/32 完成。  
- 最差完成时间：holdout worst ≤ `3.05 s`。  
- p95 完成时间：holdout p95 ≤ `3.00 s`。  
- 任一组出现 timeout（30 s）或 fall，直接淘汰该 `s`。  
- 控制组重复运行 3 次估计噪声 `σ`；若 `σ > 0.014 s`，效应门槛提高到 `max(0.043 s, 3σ)`。

### 2.4 判定门槛

候选 `s` 只有同时满足以下条件才可提交：

1. Dev：`24/24` 完成，且 dev 平均 `Δ̄t ≤ -0.020 s`。  
2. Holdout：`32/32` 完成，`Δ̄t ≤ -0.043 s`（约为 2.873 s 的 1.5%），且 holdout 配对胜 ≥ `22/32`（68.75%）。  
3. 方向一致：dev 与 holdout 的平均时间差同号，且 holdout 不是由 1–2 个极端 seed 拉动；剔除最好/最差各 2 个 seed 后 `Δ̄t` 仍 ≤ `-0.025 s`。  
4. 控制组自身复现：fresh `s=1.00` 在 64 个 seed 上完成率 ≥ `63/64`，平均时间与 `2.873 s` 偏差 ≤ `0.020 s`；否则本轮只做 baseline 校准，不提交。

**成功定义**：提交后官方 rating 从约 `2339` 上升；最低目标 `>2339`，期望 `≥2399`（+60），不要求一轮到 `2473`。若官方 rating 更新不在 30 min 内，则以 holdout 配对通过作为“可提交成功”，rating 作为后续验证。

## 3. 预算与停止条件

总硬预算：**30 min**，到 28 min 强制停止，未完成不提交。

| 阶段 | 时间 | 内容 |
|---|---:|---|
| T0–T2 | 2 min | fresh JSONL 核对 baseline；跑控制组 3 次小重复估 `σ` |
| T2–T12 | 10 min | 7 组 × 24 dev = 168 episodes；约 8.0 min 纯运行，余量 2 min |
| T12–T16 | 4 min | 取 dev 前 2 名 × 32 holdout = 64 episodes；约 3.1 min |
| T16–T23 | 7 min | winner 与 control 在 holdout 上各重复 2 次，共 128 episodes；约 6.1 min |
| T23–T28 | 5 min | 若通过门槛，提交 1 个候选；否则不提交 |
| T28–T30 | 2 min | 记录结果与停止 |

停止条件：  
- baseline 不复现或控制组完成率 < `63/64`：停止，不扫描。  
- 任一 `s` 在 dev 出现 ≥2 次 timeout/fall：淘汰该 `s`，不进入 holdout。  
- 7 组 dev 全部 `Δ̄t > -0.010 s`：提前停止，判定速度缩放无信号。  
- 只允许 **1 次** duel 提交，避免 rating 方差污染。  
- 最多运行 360 episodes；超过 28 min 未完成则停止。

## 4. 明确引用证据、反例与不能重做的路线

1. **不能重做 PPO 续训**：`CLM:K34:01` 与 `CLM:K35:02` 已给出 40 min PPO 续训 seed 100 阴性结果；TS=1.000 与 warm_start 相同，checkpoint 未变。继续 PPO 会重复同一阴性路线，且 30 min 内无法改变“TS 已饱和”的事实。  
2. **不能重做节点拆分/异权重拼接**：`EXC:multinode` 已排除“节点拆分/异权重拼接”；`OBS:sprint:r7-3node-collapse` 显示第 3 个节点带 `t≥1.0` 转移导致 `0/24` 完成、30.00 s；`OBS:sprint:r7-3safe-nogain` 显示同 move 拆成 3 节点仍为 `2.22 s`、无增益。没有状态分布训练支持时，多节点不是本轮单变量。  
3. **不能重做 E09 launch timing-shift grid**：`EXC:e09:launch-timing:timing-grid` 的 `leg × delay_ticks × active_ticks` 8  schedule 无信号，`CLM:e09:launch-timing:no-signal` 为理由。本轮不做 delay/active ticks 网格，只做速度指令标量缩放，不改变切换时刻。  
4. **不能改 eval noise 或固定 LR=3e-4**：`EXC:sprint:eval-noise` 与 `EXC:sprint:lr3e-4` 已排除；本轮不碰评估噪声、不碰学习率、不训练。  
5. **正向先例**：`ATT:saucer` 的零训练 command knob sweep 通过 `vy/wz` 小步调整在三个本地 seed 集全胜，支持“先做指令级标量扫描”而非训练。  
6. **证据限制**：`route_binding_unverified`、`derived_db_not_fresh_jsonl_is_authoritative`、`namespace_affinity_unverified` 仍成立；因此本轮不把 wobbly/sprint 的具体数值外推到 Cliff，只把它们作为排除路线的反例；所有基线以 fresh JSONL 复核为准。

## 5. 预期结果与否证条件

**预期**：  
- 最优 `s` 大概率在 `1.02–1.04`；`s=1.06` 可能因过快导致滑落/超时。  
- 若 H1 成立，holdout 平均完成时间从 `2.873 s` 降到 `2.82–2.85 s`，`Δ̄t` 约 `-0.02 ~ -0.05 s`，完成率保持 `64/64`，配对胜 `22–26/32`。  
- 官方 rating 期望 +20 到 +60；单轮不保证到 `2473`。

**否证条件**：  
- 7 个 `s` 在 dev 上均无 `Δ̄t ≤ -0.020 s`；或  
- 最优 dev 候选在 holdout 上 `Δ̄t > -0.043 s`；或  
- holdout 配对胜 < `22/32`；或  
- 任一候选 holdout 完成率 < `32/32`、worst > `3.05 s`、p95 > `3.00 s`；或  
- 改进只出现在 dev、holdout 方向反转，或剔除极端 seed 后 `Δ̄t > -0.025 s`。  

若触发否证：判定“仅缩放现有速度指令”不足以缩小与 top 的差距，**不提交**，保留 `cliff-climber@1`；下一轮才考虑不同机制（例如分阶段不同速度剖面），但不得在本轮同时改动。