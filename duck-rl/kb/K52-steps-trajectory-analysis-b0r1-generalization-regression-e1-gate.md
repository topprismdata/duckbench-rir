# K52: steps 轨迹分析 — B0r1 泛化回归 + E1 门裁决 + 统计口径修正

- **日期**: 2026-12-05
- **背景**: B0r1 官方回归（4.42 s vs fall07 4.33 s #2）后，做完整 0–123 配对轨迹分析 + E1 vx_max 门审计。GPT 战役咨询（marker `CAMPAIGN-CONSULT-20261205`，conv `6b135f5a-08ec-83ea-b40f-54f065438b93`）裁决采纳。
- **关联**: K49（fall07 重训获胜）、K50（head-pitch 耦合）、K51（官方度量错配/隐藏种子/B0r1 过拟合）。

## 1. `.traj` 二进制格式（已解码 + 验证）

- magic `DUCKTRJ1`/`DUCKTRJ2`；bytes 8-11 uint32 LE `nq`=**21**；bytes 12-15 uint32 LE `n`=帧数；bytes 16+ = **n × 24 float32 LE row-major**（24 = nq + 3 extra；`rowlen=(filesize-16)//(4*n)`）。
- 每帧：**`q[0:3]`=trunk xyz，`q[3:7]`=trunk quat (w,x,y,z)，`q[7:21]`=14 关节角**。
- yaw = `atan2(2*(w*z+x*y), 1-2*(y*y+z*z))`。
- 解析器：
  ```python
  b=open(p,'rb').read(); nq,n=struct.unpack('<II',b[8:16])
  data=np.frombuffer(b[16:],dtype='<f4'); rowlen=(len(b)-16)//(4*n)
  F=data.reshape(n,rowlen); q=F[:,:nq]   # q[:,0]=trunk x; q[:,3:7]=quat; q[:,7:21]=joints
  ```

## 2. simulate 时序（DT 修正）

- `lab/duck.py:19` **DT = 0.02（50 Hz）**。全量记录 **1501 帧 = 30 s @ 50 Hz**（frame 0 = reset/spawn t=0；frame i = t=i·0.02）。
- **DNF = 30.00 s**。完赛种子也记录全 1501 帧；finish 为 post-hoc（首个 trunk_x ≥ 3.99 的帧）。

## 3. finish 判据 = torso_reach proxy

- **torso_reach = max(trunk_x) ≥ 3.99**。seed-4 验证（fall07 chunk-a DNF：max_x=3.851 < 3.99，final_x=1.446 回落）。trunk_x↔torso_reach offset **< 0.14 m**。
- finish_t = 首越线帧 × 0.02。

## 4. `seed-N.signals.json` 结构

- `every_s`=0.5；`names`(19)=[forward_speed, goal_bearing, goal_dist, goal_seen, heading, height, obstacle_dist, side_speed, speed, t, t_state, target_bearing, target_dist, target_seen, tilt, touch_bearing, touching, upright, yaw_rate]；`values`=60 timesteps × 19（t 0→29.5）。
- **无 position/torso_reach** → finish/time **必须**来自 `.traj`。
- **`forward_speed` 是策略 OBSERVATION 信号（lin_vel/filtered，0.5 s 采样），不是 reward-clipped vx** → 勿用于 E1 gating（其 max 仅 1.19，定义不同）。

## 5. 本地 0–123 结果（fall07 vs B0r1，248 条 .traj）

| 指标 | fall07 (hp090) | B0r1 (续训) |
|---|---|---|
| 完成 | 118/124（6 DNF） | 119/124（5 DNF） |
| finish_t mean / median | 4.546 / 4.540 | 4.478 / 4.480 |
| **best-half (59)** | **4.421** | **4.320** |
| min / max | 4.30 / 5.26 | 4.22 / 5.26 |
| max_vx p50 / MAX | 1.299 / 1.427 | 1.273 / 1.554 |
| launch_vx mean | 0.808 | 0.827 |

- **配对（113 共同完成）**：finish_t delta mean **−0.063 s**，median −0.100 s，**B0r1 更快 75/113**；max_vx delta mean −0.016，B0r1 更高仅 32/113。
- **B0r1 本地更快、官方更慢（4.42 vs 4.33）= 泛化回归**。finish_t min（4.30/4.22）≈ 官方 best（~4.3）→ 验证 finish_t 计算。
- **B0r1 DNF = near-miss**：seed 17/53 max_x=3.939/3.852（差 0.05–0.14 m 到 3.99）= 快而脆。fall07 DNF：[(4,3.851),(35,1.381),(69,2.238),(72,2.108),(75,3.72),(105,3.717)]；B0r1：[(17,3.939),(53,3.852),(71,3.704),(94,3.264),(96,3.325)]。
- **yaw_range 指标（fall07 6.145 / B0r1 5.561 rad）atan2-wrap 敏感，非判别量**，降级。

## 6. GPT 统计修正（§1.2）— 重要

- 官方 = **best-12 of 24 隐藏种子**。**20 完赛 + 4 DNF 时，DNF 不进 best-12 均值**（20 完赛已够选最快 12）。
- 所以 B0r1 的 **0.09 s 回归来自完赛种子的时间分布**（隐藏种子上完赛成绩更慢），**不是 DNF 数量**。best-half / paired 分析量的正是这个量。
- **登记口径**：`GENERALIZATION_REGRESSION / SEED_DISTRIBUTION_SENSITIVITY`，**不**直接宣布 `CHECK_SEED_OVERFITTING`（保留训练随机性/初始化/难度分布/行为差异等竞争解释）。定论需 §3.3 三实验：同配置×3 续训 / 困难种子分层（Easy/Medium/Hard/Full cohort）/ 失败行为机制对比（yaw 漂移·pitch·支撑脚接触·摔倒前角速度·单步推进·恢复后再摔率）。

## 7. E1 门裁决（re-gated by 实测 max 瞬时 vx）

- reward vx = `(s["disp"][:,0] - s["prev_disp"][:,0]) / 0.02`（`aggressive1.0_hp090_diag_fall07.py:37`，"along the lane, m/s"）= **50 Hz 位置差分**，与实测 `d(trunk_x)/dt` 同法。`disp=self.disp_now`（env.py:878，trunk 位移）。
- 实测 max_vx 全 248 条 = **1.2–1.554，全部 ≥1.2** → vx_max=1.2 的 cap **确实 binding** → **E1（1.3/1.4）不被 redirect，值得跑**。
- **但 binding 仅 ~0.5% tick**（fall07 mean 0.55%/max 1.27%，~8 tick/traj；b0r1 mean 0.60%），最长持续段 **<100 ms**（fall07 mean 57 ms/max 80 ms；b0r1 mean 48 ms/max 100 ms）→ 仅瞬时爆发；**持续速度 0.9–1.1 在 cap 下** → **预期收益有限**（不限制持续爬升速度）。
- **勿用 `forward_speed` 信号 gate E1**（错误量、0.5 s 采样、max 1.19）。

## 8. r36 修正

- `home/runs/r36_steps_072/compiled.json` head_pitch=**0.72**（非 config docstring 声称的 0.6）。r36 = stock-init(0.6-trained) + 0.72 + vx_max 0.6 + progress 6.0，训到 ckpt-245506048 后死。ts_eval seeds 100-115，summary 字段 **`result`**（best-half，result_n=8）非 `time`。r36 best → **result 5.10 s**，16/16，mean 5.83，worst 14.18。「0.72 from stock 难」**但不否定 A6**（A6 = fall07 warm-start + 0.72 + vx_max 1.2 + progress 7.0 + fall_s 0.7）。

## 9. env-confound 排除

- 未提交编辑 `duck_rl/env.py`/`lab/duck.py`/`lab/fastenv.py` = **单一语义改动 `ACT_CLIP = 5.0` 动作钳制**（K47 修复），三个 step 函数 `np.clip(action,-ACT_CLIP,ACT_CLIP)`；env.py:742 同。mtime 早于 fall07 启动 ~7 h；**fall07 与 B0r1 共享同一工作副本** → **B0r1 回归非 env confound**；「续训 → 泛化回归」成立。git diff --stat：3 files, 7 insertions, 5 deletions。

## 10. steps.json landmine

- `programs/steps.json` 现为 head_pitch **0.72**，而 config 注释说 0.6。**决定：不 revert；记录 + repoint**。A6/E1/B2 显式指向 `programs/steps_hp072.json` / `programs/steps_hp090.json`。（`configs/e4/steps072.py` SAFE — PROGRAM 指向 hp072；仅 docstring 陈旧。）

## 11. GPT 战役裁决摘要（R01 批次）

- **Fall07 保持 incumbent**；B0r2-r4 长链续训 **HOLD**。
- 共同起点 = fall07 best ckpt（`ckpt-77750272.pt`，sha `e2c2900c…`），保持 optimizer/normalizer 状态。
- **WP1 A6**（head_pitch 0.72 单变量，P0）→ **WP2 E1**（vx_max 1.3/1.4 分叉）→ **WP3 B2**（fall_s 0.8，重检困难种子）→ **WP4 组合**（只组合已分别证明有效，如 A6+E1）→ **WP5 独立验收 + 官方提交**。
- **Gate v2**（G1 本地 Best-12 不劣于 incumbent + 冻结改进要求 / G2 完赛鲁棒：全量 DNF ≤ incumbent 且困难族不恶化 / G3 配对泛化 / G4 行为回归 / G5 官方最终裁决）；种子分层 S0–S3（按独立物理特征，防结果泄漏）；**门禁不得事后为通过某 ckpt 而修改**。
- **战略**：与榜首差 ~220 ms；榜首 head_pitch=0.72 是最值得解剖的结构性线索。目标 = 回答「是否找到比当前对角步态更高效、且隐藏种子稳定的爬楼机制」，而非仅从 4.42 回到 4.30。

## 产物

- 轨迹脚本/结果：`home/runs/steps_fall07_b0r1/pstack/traj_analysis.py` + `traj_results.csv`（列：policy,seed,finish,finish_t,max_vx,launch_vx,yaw_range,max_x,final_x,frames）。
- GPT 回执：`home/runs/steps_fall07_b0r1/pstack/gpt-campaign-consult-answer-2026-12-05.md`（961 行）。
- 4 个 simulate run 目录（均 head_pitch 0.9，run.json 验证）：fall07 seeds 0-61/62-123 + B0r1 seeds 0-61/62-123，各 62 条 `.traj`。