# Wheel step 1 — 零训练离线分析（2026-12-23）

目标（owner 授权）：攻 wheel 的方案第 1 步，零训练离线分析，找「换步态盆地」所需的结构级
证据。零训练、零提交、零官方预算。

## 方法
- 用 Python `ChallengeEnv`（与 TS 同物理；`configs/wheel/baseline.py` + `programs/wheel-run.json`）
  回放现役 5.08 冠军权重 `submissions/r37_wheel_chain_champ/policy.mlp.json`（pin **mv_d1c7ce1fb098**，
  bin sha256 `d1c7ce1fb098…`），seeds 8–39（S 池，32 条）。
- 每 tick 记录：`rim_angle_deg`（θ）、`rim_speed`、`prop_omega`、14 关节 qpos/qvel、14 动作、
  action、heading、height、up32、y 等。脚本 `capture_gait.py`；数据 `duck-rl/home/wheel_gait/capture-champ.npz`。
- 对照：`capture-r37c.npz`（r37c 权重 mv_338fb2270396，仅作同程序对照）。
- 纪录轨迹本地无文件（`/tmp/record_traj_F.npy` 已不存在；对手 move `mv_295d916cc79d` 未在公开 move
  索引中，无法下载），故纪录的对照数字沿用 `papers/gpt_wheel_question.md` 的同窗口重算表
  （第一圈末 3 s：θ 30.6°±1.9，rim 0.826 m/s，finish 4.62 s；官方 hidden 4.53 s）。

## 主要实测

### A. 冠军策略的 θ 时间序列（32 seeds）
| 窗口 | θ 均值 | rim_speed |
|---|---|---|
| 0–0.5 s（起步） | 6.4° | 0.05 |
| 0.5–1.0 s（冲角） | **30.7°** | 0.25 |
| 1.0–1.5 s（峰值 34–38°，冲角后回落） | 32.7° | 0.50 |
| 1.5–2.0 s | 23.7° | 0.63 |
| 2.0–4.5 s（稳态） | **21.8–24.0°** | 0.64 |
| 第一圈末 3 s（与纪录同窗） | **23.4° ± 1.9** | **0.652** |

- 单圈耗时：Python env 回放均值 5.52 s（best-half 5.22，32/32 完赛）。**注意：Python env 与 TS 官方
  读数有 ~8% 系统差**（Python 5.52 vs TS S 池 champ 5.159 / hidden 5.085），下文目标 θ 表是
  **Python-env 相对口径**（如 5.08 s 目标并非 TS hidden 5.085），不与 TS 数字混用。
- per-seed 稳态 θ（2 s→完赛）均值 23.2°，范围 20.4–25.8°。
- 冠军**在起步 0.5–1.5 s 能到 30–38°**（每 seed 峰值 33.8–38.3°，t≈1.0 s），但 0.04–0.14 s 内
  回落到 ~23°，此后概率 ≥28° 仅 4.4% 的 tick ——不是不能到达，是**不能维持**。

### B. 速度由 θ 平衡点决定（物理一致性）
- 稳态残差 rim_speed − v_eq(θ)（$v_{eq}=\frac{0.475}{0.9}(3.43\sin\theta-0.12)$）：
  第一圈末 3 s 为 **−0.0013 ± 0.066 m/s**（n=4825）→ 策略确实骑在重力-摩擦平衡线上。
- 灵敏度：dv/dθ ≈ 0.029 m/s/°（23.5° 附近），θ=30° 时 v_eq=0.842 m/s（未截断；奖励里截到 0.8）。
- 从 Python-env 5.52 s 到所需稳态 θ（固定起步 1.2 s 的 0.084 圈，**Python-env 口径**）：
  | 目标 finish | 需要的稳态 rim | 需要的 θ_eq |
  |---|---|---|
  | 5.08 s（Python-env 推演） | 0.705 m/s | 25.1° |
  | 4.62 s（Python-env 推演；纪录 TS 读数 4.62 仅作量级参照） | 0.799 m/s | 28.5° |
  | 4.53 s（推演目标；Python-env 口径，非 TS hidden 4.53） | 0.821 m/s | 29.2° |
- 观测到的稳态 rim 差（跨口径，量级参照）：0.826 − 0.652 = **0.174 m/s（+27%）**，落在 θ 28.5–29.2° 的平衡点。
  → **差距 = 稳态 θ 维持问题**（+5–6°），不是起步、不是动作上限。
- 每 seed 内完成时间与稳态 θ 强负相关：corr(finish_t, steady θ) = **−0.92**（θ 越高越快）。

### C. 已有 P0 高角探针（r17_w741 权重，先前实测）
`r37_wheel_theta/calibration/probe-full.json`：从 θ=26.3° / 28.4° / 29.9° 的轨迹态恢复后
自由跑，**0.04–0.14 s 内回落到 ~26° 盆地且不摔倒**（FELL_BACK，4 臂全）。说明旧权重的
θ 吸引子在 ~25–26°；冠军（5.08）的稳态 23.4° 是同型更低的吸引子。

### D. 步态结构
- 稳态主导频率 **3.17 Hz**（关节 qpos FFT 峰值 2.78–3.17 Hz，步频稳定）。
- 关节幅度（qpos FFT，索引未映射到关节名）：joint 12 amp 0.467，joint 8 amp 0.389，joint 0/2/3 ≈ 0.22–0.29。
- 时间分布：起步阶段 θ 冲高再回落，之后 3 s+ 平直 23°（无泵动，无高角段）。
- 控制量：14 维动作 std 在稳态为 dim 12 = 2.07、dim 3 = 1.71、dim 8 = 1.46。
- 接触/相位字段（feet_contact/feet_z/gyro/grav）本次回放未采集（npz 中为空），接触时序结论待补采。

## 结论（证据 vs 假设）
**已证（MEASURED）**
1. 5.08 冠军的稳态 θ = 23.4°±1.9，rim 0.652 m/s，残差 ~0，稳态速度由 θ 平衡点决定。
2. 差距仅需稳态 θ 从 23.4° 提到 ~28.5–29.2°（+5–6°）；冲角阶段已能到 34–38°，不需要更大动作空间。
3. 稳态 θ 与完成时间强相关（−0.92）；旧的 θ-curriculum 链 G2 局部赢（−0.117 s）但 G3-F 反向，
   标明这不是同一局部的单调旋钮。
4. 纪录 #1 的 wz heading feed 与多相位结构来自公开 duckscript（run→drive→push + body_0..4 feed）；
   但我们的单节点 move 训练时 wz=0，贴 feed 已证 OOD（K102）。

**假设（未验证，交第 2 步设计）**
- H-hold：在 θ≈29–30° 维持 3 s+ 需要**不同的步态/接触时序**（当前 3.17 Hz 的步态在 29° 以上
  无法保持平衡，任何纯奖励加权只会把现有步态推饱和——与 K68 的吸引子锁死同型）。
- H-feed：用 `body_0..4` + heading feed 的多相位程序（参照 #1 `8ut9f0b6pifw` 的公开 duckscript；#2 shpq
  的结构未取到，不引用）并**从头/换盆地训练**新 move，是唯一未被否证的杠杆（K102 §4）；需新授权 + 预注册。

## 产物
- `capture_gait.py`（回放脚本）
- `duck-rl/home/wheel_gait/capture-champ.{npz,json}`、`capture-r37c.{npz,json}`、`summary-champ.json`
- `duck-rl/home/wheel_gait/compiled.json`
