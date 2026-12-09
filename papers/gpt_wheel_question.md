# Wheel 平衡角机制问题（新战役，非 r1-10 方法论编号）

送审对象：GPT（chatgpt.com relay）。目标：裁决「如何把 policy 的稳态轮缘角从 ~25° 抬到 ~30°」，并给出可证伪实验。
本文所有数字均为本轮**同窗口重算**结果，已修正上一版两处窗口错配（见 §A.3）。

---

## 0. 任务与冻结判据

- **Wheel**：跑完**一整圈净转角**的时间（15 s 内没跑完记 RACE_S=15）。Metric = WheelTurns，`finish_t` 越低越好。
- **冻结判据**（r35/P0-FREEZE.md）：paired per-seed Δ，seeds **8-39**，95% CI 不含 0 **且** |mean Δ| ≥ **0.084 s**。TS 噪声 ≥ 0.06 s。本地 eval 确定性（bg_212，best-16-of-32，5.281 s）。
- **种子池**：S=8-39，H=128-191，F=256-319，TS=100-115。
- **参照点**：官方最佳 5.248 s；**挑战纪录 4.53 s**（rival，24 seeds，trained=true）；我们 census 最佳 **5.12 s**（seed24）；warm-start 未训（check seeds）5.33 s。

## A. 修正后的证据（同窗口）

### A.1 世界相同
`wheel.xml` vs 纪录 `wheel.record.xml` 逐行 diff → **仅 meshdir 不同**。世界一致，差距在 **policy / reward**，不在资产。

### A.2 纪录轨迹列布局
`/tmp/record_traj_F.npy`（751×25，DUCKTRJ1，dt=0.02，15.02 s）：
- col0-21 = qpos（freejoint 7 + duck 铰 14 + **wheel_hinge**）；
- **col21 = 轮铰 qpos（rad），线性 0→23.312 = 3.71 圈 × 2π**（上一版误标成 rim_angle_deg，已修正）；
- col22 = 累计圈数（0→3.710）；col23 = stage 标志；col24 = 0。
- `rim_speed = R·wheel_omega`（census 里 corr = 1.000，已验证）。

### A.3 窗口错配修正（本文核心更正）
上一版两处**跨窗口比较**错误，本轮用同一脚本重算：
1. **「我们跌到 0.9°」是出生值，不是中途下跌**。census 每条从 ~1°（spawn）单调爬升；纪录从 −3.3°（spawn）爬升。我们 **t≥5 s 的 min = 24.6°**（FAST 子集），**从不触底**。→ **候选 B（θ-floor，「别跌破 13°」）被证伪**：它针对的是一个不存在的下跌。
2. **纪录 t≥5 s 的 min = 13.6°，比我们（24.6°）更低**。「纪录从不跌深」为假：它在续跑段泵动更宽（13.6–33.9°），但**均值更高**。
3. 旧的「24.8° vs 27.5°、+11%」是**整段均值（被发射斜坡拉低）vs 纪录 t≥5 s** 的错配。同窗口后见下。

### A.4 同窗口 rim_angle / rim_speed 表

**Census（我们，32 条，全部第一圈，finish_t 5.12–6.90 s）**

| 窗口 | ra mean | std | min | max | rim_speed |
|---|---|---|---|---|---|
| FAST(fc>.45,n=10) 整段 | 24.8 | 6.8 | 0.9(spawn) | 34.8 | — |
| FAST t≥5 s | 25.0 | 0.2 | **24.6** | 25.4 | — |
| FAST 末 3 s | 24.9 | 0.9 | 23.0 | 26.4 | **0.698** |
| ALL comp(n=31) 末 3 s | 23.7 | 1.4 | 20.8 | 26.2 | 0.660 |

**纪录（单条 15 s，3.71 圈）**

| 窗口 | ra mean | std | min | max | rim_speed |
|---|---|---|---|---|---|
| 整段(15 s) | 28.0 | 6.6 | −3.3(spawn) | 39.0 | 0.738 |
| t≥5 s | 27.5 | 4.8 | 13.6 | 33.9 | 0.777 |
| 末 3 s(t12-15) | 25.5 | 4.4 | 18.9 | 32.4 | 0.718 |
| 第一圈(0-4.62 s) | 28.8 | 9.4 | −3.3 | 39.0 | 0.645 |
| **第一圈末 3 s(t1.6-4.6)** | **30.6** | 1.9 | **26.5** | 33.1 | **0.826** |

### A.5 最干净的因果窗口 = 第一圈稳态
两者都从 spawn 爬升、都在第一圈内。**最 apples-to-apples 的比较是第一圈末 3 s**：

- 我们：**ra 24.9°，rim_speed 0.698 m/s**
- 纪录：**ra 30.6°，rim_speed 0.826 m/s**
- **差距：+5.7°，+18% 速度**。
- 第一圈用时：纪录 4.62 s vs 我们 5.12 s（比 1.108）；稳态速度比 1.183（时间比被发射斜坡压缩，稳态速度是更干净的因果信号）。

## B. 机制：重力-摩擦平衡角

`v_eq(θ) = R(MGR·sinθ − FRIC)/DAMP`，其中 **R=0.475, MGR=3.43, FRIC=0.12, DAMP=0.9**（configs/wheel/baseline.py）。

- `v_eq(24.9°) = 0.698` = 我们实测末 3 s rim_speed ✓（我们**恰好**在 24.9° 的重力-摩擦平衡上）。
- `v_eq(30.6°) = 0.858`（未截断）；纪录实测 0.826（接近平衡、略低 → 仍在缓慢加速）。
- 斜率 `dv/dθ ≈ 0.0286 /度`（25° 处）→ +5.7° → +0.163 m/s，与实测 +0.128 同量级（差异来自泵动/截断）。
- **结论**：差距完全由**平衡角**解释——纪录坐在更高的轮缘角 → 更高的重力驱动平衡速度 → 更快的第一圈。

## C. Reward 结构与饱和度（关键）

`configs/wheel/baseline.py:32-47`：
- `rim = w_rim·clip(rim_speed, −0.2, 0.8)`，w_rim=20；
- `angle = w_ang·v_eq(θ)`，w_ang=8，`v_eq` 截断在 (−0.2, 0.8) → **θ=28.5° 处饱和**（v_eq(28.5°)=0.8）；
- `metric = w_metric·turns`，w_metric=20；finish 一次性（w_finish=5）；`time = −w_time·(1−fin)`，w_time=0.5；跌倒结束 episode（tilt45，fall_pen=6）；smooth（w_smooth=0.05）；lateral（w_y=20）。

**饱和度洞察**：
- angle 项在 **θ>28.5° 是平的**。**纪录坐在 30.6°（饱和点之上）** → 它越过 28.5° 的爬升**不是** angle reward 驱动的（那里梯度为 0），只能来自 metric（圈数）项或步态副产品。
- **我们坐在 24.9°（饱和点之下，梯度 +0.228/度 仍存在），却不爬**。→ 绑定约束**不是 reward 饱和**，而是 **policy 爬不上去（局部最优 / 步态）**。这一点直接决定候选排序（见 §E）。

## D. Obs 与「最佳总在早期」

- **61 维 obs**（lab/fastenv.py）：gyro3 + R^T3 + jpos-dev14 + jvel14 + prev_action14 + cmd6 + head_EMA4 + body6 = 61。**无 rim_angle、无 wheel_omega、无 contact、无绝对高度**。priv[3] 高度 = 特权（仅 reward/critic）。Encoder = 冻结相机 CNN。「**do not add inputs to actor**」维持。→ actor **对 θ 失明**，只能被 reward 间接塑形。
- **最佳总在早期**（stage0-9）；长训（14-26M）退化 → **warm-start 行走器附近的局部最优**。warm-start = `wheel-uphill-runner-opus@1`，vx0.19 步态（「run up the rim」）。纪录靠**坐得更高**逃脱。

## E. 已被证伪的方案（全部落在 TS 5.295–5.365；最佳总在早期）

| run | diff | init | BEST TS |
|---|---|---|---|
| r20_wheelf20 | w_rim=20 diag | — | 5.295 |
| r31_wheel_fast20 | w_rim=20 | — | 5.325 |
| r35_wheel_w30 | w_rim=30 | stock | 5.3075 |
| r35_wheel_w30_ctrl | w_rim=30 | r17_w741 | 5.365 |
| r35_wheel_w50 | w_rim=50 (K33b) | r17_w741 | 5.3575 |
| r35_wheel_wn1 | w_metric=30 | r17_w741 | 5.315 |
| r35_wheel_dense | 全 ↑ | r31 last | 5.3275 |
| r36_wheel_c2 | signed_prog COEF=0 | r17_w741 | 5.30 |
| r36_wheel_n2 | signed_prog COEF=200 | r17_w741 | 5.365 |

- signed_progress 在 200 处被证伪；K33b：w_rim 30→50 更差；K09：gentle 30 min 无增益。
- **所有 reward 重加权全死**；平台 ~5.30（TS）vs 纪录 4.53。

## F. 候选方案（请裁决）

> 核心问题：**如何让 policy 爬升并守住更高的稳态轮缘角（~30° vs 我们 ~25°）**，在 (a) 所有 reward 重加权已被证伪、(b) actor 对 θ 失明、(c) 最佳总在早期（局部最优）的前提下？

- **A. 解饱和 angle reward**（抬高/移除 v_eq 截断 0.8 @28.5°）。
  *我的读法：偏弱*——我们在 24.9°（饱和点**之下**），梯度本就存在；解饱和只帮爬过 28.5°，不解决 24.9°→28.5° 爬不上去。
- **B. θ-floor / hold 项**（惩罚跌破 ~13°，或付 θ∈[27,30]）。
  ***已证伪***——我们不跌（t≥5 s min 24.6°）；纪录反而跌得更低（13.6°）。针对的是不存在的问题。
- **C. 换 warm init / 从零训**（逃出行走器盆地）。从零训有风险（wheel 难）。
- **D. INIT_STD↑ / 探索**（逃局部最优）。
- **E. θ-curriculum**（先抬目标 → 逼爬升 → 再放松）。**直接瞄准「爬到 30°」**。
- **F. PPO 旋钮**（DESIRED_KL / LR_ANNEAL / entropy）——逃局部最优。
- **G.（新）步态/姿态**：纪录坐在更高轮缘角（COM 更外）；或许该 reward 外倾/俯仰，或爬升需要换步态。（但 actor 对 θ 失明，只能经 reward 塑形。）

## G. 请你做的事

1. **选一个**候选（A–G，可组合，但主刀一个）。
2. **预测其余为什么会失败**（尤其：为什么所有 reward 重加权都死在 ~5.30？为什么 B 已死？A 为什么偏弱？）。
3. 给一个**可证伪实验**，判据冻结：paired Δ seeds **8-39**，95% CI 不含 0，|mean Δ| ≥ **0.084 s**；并说明**预期机制**（哪个量会变、变多少、为什么这能解释 4.53 vs 5.12）。
4. 如果你认为**真正的根因不在以上候选**（例如在 obs 失明、在 spawn 爬升段、在 metric-vs-shaping 冲突），请直接指出并给实验。
