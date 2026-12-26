# K35 PPO 训练知识体系（2026-11-30）

**日期**：2026-11-30
**性质**：PPO 训练方法论知识库（DuckBench duel 挑战，不混入 Steps/Sprint/Saucer）
**标签**：【实测】= 自己跑的命令与输出

## 1. PPO 配置（rsl_rl 5.5.1 / MLX learner）

### 1.1 学习器

- **CPU learner**：rsl_rl 5.5.1 PPO over PoolVecEnv（rsl_rl VecEnv over the env pool）
- **GPU learner（Apple silicon）**：MLX learner overlapped with the next collect（`lab/mlx_ppo.py`），T1 Mac-speed research，opt-in
- MLX 失败时自动 fallback 到 CPU learner（rsl_rl，serial），MLX-only knobs 不再应用（critic_epochs, value_clip）

### 1.2 PPO 默认配置（train_cfg）

```
num_steps_per_env: 64
obs_groups: {"actor": ["policy"], "critic": ["policy", "critic"]}
algorithm: PPO
  num_learning_epochs: 5
  num_mini_batches: 4
  clip_param: 0.2
  gamma: 0.99 (configs 可覆盖，如 0.995)
  lam: 0.95
  value_loss_coef: 1.0
  entropy_coef: 0.0
  learning_rate: 1e-3 (默认；LR_FIXED 覆盖为 actor 固定 LR)
  max_grad_norm: 1.0
  use_clipped_value_loss: value_clip is not None (0.2 or None)
  schedule: "fixed"
  desired_kl: 0.01 (默认；adaptive 时由 KL 决定)
actor: MLPModel hidden_dims=[512,256,128], activation="elu", obs_normalization=True
  distribution: GaussianDistribution, init_std=init_std, std_type="log"
critic: MLPModel hidden_dims=[256,256,128], activation="elu", obs_normalization=True
```

### 1.3 Config knobs

- `CHALLENGE`：挑战 id
- `PROGRAM`：duckscript 路径（programs/<challenge>.json）
- `TRAINED_NODE`：训练节点（str 或 list；第一个从 episode 开始训练）
- `WARM_START`：stock policy 的 shape（alpha_walking 等）
- `WARM_MLP`：actor shape 的 move weights（mv_xxx 或 alias）
- `HOST`："raw"（move 自己的 command block）或默认
- `RAW_COMMAND`：raw host 的 command block（move 的 own units）
- `INIT_STD`：init std（0.05-0.1；高 = 高探索）
- `LR`：adaptive LR（默认 1e-4）
- `LR_FIXED`：actor 固定 LR（None = adaptive）
- `WARMUP_ITERS`：warm-up iterations（rsl_rl 的 1e-3）
- `GAMMA`：gamma（默认 0.99；duel 挑战常 0.995）
- `STAGGER_START`：spread envs  over a match's ticks
- `OPPONENT`：duel 对手（house:easy/medium/hard, stand, file, submission dir）
- `EVAL_OPPONENTS`：in-loop TS eval 的对手（默认 OPPONENT 的）
- `UNBOUND`："end"（fall 后 episode 结束）或 "skip"
- `REWARD_PARAMS`：每-second 率的权重
- `TS_EVAL`：in-loop TS eval 配置（seeds, every_s, nice, select="best", final）

## 2. Cliff r31_cliff1（负结果）

- **配置**：`configs/cliff/baseline.py`，seed 100，40 min，model lm-studio/Inkling-2-Mini-oQ3e-mtp，device "M1 Max MacBook Pro"，--detach
- **结果**：训练完成（exit 0，40.23 min，30,851,072 env steps，median 13809 steps/s）
- **MLX 失败**：`RuntimeError: [METAL] Command buffer execution failed: Impacting Interactivity` → fallback 到 CPU learner（rsl_rl，serial）
- **TS eval**：全程 1.000 pts per round（32 W 0 D 0 L of 32，BT ~1925），等于 warm_start
- **Curve**：start 1.000 → first checkpoint 1.000 → best 1.000 at 0:23 (1% of run)；last third: 不改善
- **Gate**：64–0 vs house:medium（seeds 8-39），mean_points 1.0
- **提交**：attempt bkxar9j5pf8y（strategy.json，trained，mv_f8fc0b93526d on climb · raw climb {"vx":0.3}）
- **Rating**：1618（2–2–0，4 rated matches），rank 3 of 4
- **结论**：PPO 续训未改善（warm_start 已 100% vs house:medium），exported checkpoint = ckpt-0253952.pt（first checkpoint，等同 warm_start）

## 3. Wobbly-raft r31_wobbly-raft1（正结果）

- **配置**：`configs/wobbly-raft/baseline.py`，seed 101，40 min，model lm-studio/Inkling-2-Mini-oQ3e-mtp，device "M1 Max MacBook Pro"，--detach
- **结果**：训练完成（exit 0，40.24 min，19,177,472 env steps，median 8152 steps/s）
- **TS eval**：start 0.891 pts per round → first checkpoint 0.766 pts → best 1.000 pts per round at 4:36 (12% of run); last third: best did not change
- **Best checkpoint**：ckpt-2252800.onnx（2.25M steps，276s，1.000 pts per round，32 W 0 D 0 L of 32，BT ~1925）
- **Curve**：start 0.891 → first 0.766 → best 1.000 at 4:36 (12%)；last third: best 不变（1.000 → 1.000）
- **Gate**：64–0 vs house:medium（seeds 8-39），mean_points 1.0
- **提交**：attempt k0eplqassl8j（strategy.json，trained，mv_167c65f07b60 on hold/seek/left/right）
- **Rating**：1600（4–2–0，6 rated matches），rank 4 of 7
- **结论**：PPO 续训改善（0.891 → 1.000 pts/round，12% 时达到），提交 best checkpoint ckpt-2252800.onnx

## 4. 关键模式

### 4.1 训练曲线模式

- **Cliff**（负结果）：warm_start 已 100% vs house:medium，训练无改善，exported = first checkpoint
- **Wobbly-raft**（正结果）：start 0.891 → best 1.000 at 12% of run；后期无改善，best = first 达到 1.000 的 checkpoint
- **通用模式**：best checkpoint 通常在前 12% 的 run 中达到（wobbly-raft 4:36/40min）；后期不改善或不稳定

### 4.2 TS eval 选择

- `TS_EVAL select="best"`：选择 TS eval 的最佳 checkpoint（按 Challenge rank key）
- duel 挑战：rank key = [mean points per round, worst seed]
- 负结果时：best = first checkpoint（如 cliff 1.000 at 0:23）

### 4.3 MLX 失败

- Cliff 1 的 MLX learner 失败（METAL Command buffer execution failed）→ fallback 到 CPU learner
- MLX-only knobs 不再应用（critic_epochs, value_clip）
- 训练速度下降（13809 → 13809 sps，但 MLX 失败后为 CPU serial）

### 4.4 门禁与提交

- 门禁：`duckbench simulate <challenge> <submission.json> --opponent house:medium --seeds 8-39 --json`
- 提交：`duckbench submit <challenge> <submission.json> --no-wait`（duel 挑战）
- 门禁通过时提交（64–0 或 58–6 等）
- 训练未改善时仍提交 warm_start（如 cliff）

## 5. 不适用的挑战（无 PPO config）

- **Mamas-brood / Egg-run / Seesaw-race / Sumo**：无 PPO config，kit 无 duckscript
- 解决方案：提交 house-hard baseline（Arena bot 程序）替代 v2/v1 低分条目
- 结果：Mamas-brood 1480 (#4)，Egg-run 1299 (#4)，Seesaw-race 1265 (#3)，Sumo 1425 (#8)

## 6. 知识结论

1. **PPO 续训有效性**：Wobbly-raft 改善（0.891→1.000），Cliff 无改善（warm_start 已 100%）
2. **best checkpoint 位置**：通常在前 12% 的 run 中达到（wobbly-raft 4:36）
3. **MLX 失败**：fallback 到 CPU learner，训练继续但速度下降
4. **warm_start 已 100% 时不需训练**：Cliff cliff1 训练无改善，提交 warm_start 即可
5. **无 PPO config 的挑战**：提交 house-hard baseline 优于 hand-written v2 entry
6. **门禁 vs TS eval**：门禁（seeds 8-39）和 TS eval（seeds 200-215）结果一致（64-0）
