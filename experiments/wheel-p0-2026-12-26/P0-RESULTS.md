# Wheel P0 — 零训练取证 + 装配探针结果（2026-12-26）

**类型**：零训练 / 零官方配额 / 零提交（owner 2026-12-26 授权："1和3都执行，2选graph-decisions直接跑"）。
**前置裁决**：K125 训练线关闭 + WANG/MIN closure TOTAL 的重开条款 = "officially valid program/gait
representation change"；本轮 P0 是该例外通道的第 0 步取证。
**CLI**：duckbench 0.3.87（kit 1.31.2），tgz sha256 `5a1437def696…` 与 12-12 登记值一致，装于
`~/.duckbench-player/cli`（仓外）；评测用隔离 `DUCKBENCH_HOME=/tmp/wheel-p0-home` + `DUCKBENCH_NO_UPLOAD=1`。

## 0. 结论（三句话）

1. **纪录（#1 `8ut9f0b6pifw`，4.5317 s）的 0.55 s 优势全部在 push 段**：launch 窗口（0–1.2 s）与我方
   冠军几乎相同（0.213 vs 0.204 m/s），drive 窗口小差（0.621 vs 0.575）；**push 窗口（1.7 s→完赛）
   0.799 vs 0.646（+24%）**，且纪录在冲线时刻仍在爬升（rim@finish 0.847，斜率 +0.039 m/s/s），
   我方反而从 0.630 衰减到 0.577（斜率 +0.006 ≈ 平）。→ **P1（push 专项训练）被取证数据支持**。
2. **现有 move 的任何装配组合都没有免费午餐**：结构/时序本身无增益（A4b best-half 5.109 vs CTL
   5.115，但 mean +0.63 s、3 DNF——节点切换注入尾部风险）；wz feed 贴到 wz=0 训练的策略仍 OOD
   （A1' 5.191 vs 5.115，与 K102 一致）；rf1 raw launch 仍差（A2 7.265，与 K122 一致）。
3. **纪录赢法不是"守高位"而是"换步态继续泵"**：24 条轨迹显示 push 段约 13 次/seed 减速事件
   （worst −0.351 m/s²），rim 在振荡中爬升——与 12-23 gait 分析的 H-hold 假设一致：维持需要
   不同的步态/接触时序，这不是单策略奖励加权能到达的（WANG 已证 +0.17° 封顶）。

## 1. P0-A 纪录轨迹取证（24 条 DUCKTRJ1，官方 API 下载）

- 数据：`forensics/trajs/seed00-23.traj`（nq=22、751 帧、15 s）；**seed11 与本地存档
  `duck-rl/home/rivals/wheel.record.traj` 逐字节一致（sha256 `1988f745…`）**；官方 per_seed 的
  `traj_sha256` 是另一序列化口径，与下载字节不一致（0/24），已如实记录。解析正确性已按最强
  口径验证：**24/24 条的解析 finish_t 与官方 per_seed finish_t 全部一致（≤1 帧 / 0.02 s）**。
- 分相（纪录程序冻结：run 0–1.2 s → drive 1.2–1.7 s → push 1.7 s→完赛；rim = R·d(hinge)/dt，
  R=0.475，DT=0.02，rim 另做 5-tick 平滑仅用于事件计数）：

| 窗口 | 纪录（24 seeds） | 我方冠军（32 seeds，Python env 回放） | Δ |
|---|---|---|---|
| finish | **4.762**（4.42/6.16） | 5.500（Py env 口径，≈TS 5.085 有 ~8% 系统差） | — |
| launch 0–1.2 s mean | 0.213 | 0.204 | +0.009 |
| rim @1.2 s | 0.531 | 0.495 | +0.036 |
| drive 1.2–1.7 s mean | 0.621 | 0.575 | +0.046 |
| rim @1.7 s | 0.700 | 0.630 | +0.070 |
| **push 1.7 s→完赛 mean** | **0.799** | **0.646** | **+0.153（+24%）** |
| rim @finish | **0.847** | 0.577 | **+0.270** |
| push 斜率（m/s/s） | **+0.039（仍在爬）** | +0.006（平/衰减） | +0.033 |
| 减速事件（>0.15 m/s²） | 12.96/seed，worst −0.351 | — | — |

- 我方稳态 θ 23.18°（2 s→完赛，与 summary-champ 一致）；`v_eq(23.2°)=0.654` ≈ 实测 0.646——
  我方骑在低角平衡线上不动；纪录的 rim 0.847@finish 对应 θ≈30°（v_eq(30°)=0.842），且未到平衡
  （还在爬）。**差距 = push 段步态把工作点持续泵向高角，而不是 launch 或任何单一瞬间。**

## 2. P0-B 装配探针（现有 move × 纪录程序结构）

提交件目录 `assemblies/{ctl,a1w,a4n,a4s,a2}/`（策略文件逐字节复制，pin 复算核验：
champion `mv_d1c7ce1fb098`、rf1 `mv_f856820c6071`）；面板 JSON 与 stderr 全存档。

配对口径与战役门禁一致：**Δ = 候选 − 参照（负 = 更快）**，按 ordinal 配对。

| 臂 | 结构 | practice 0–7（best-8） | 诊断 2000–2031（best-16/32） | mean | DNF | 配对 Δ（2000–2031） |
|---|---|---|---|---|---|---|
| **CTL** | 冠军单节点（现役件复测） | 5.155 | **5.115** | 5.687 | 0 | 参照 |
| A4a | 单节点无 feed（结构对照） | 5.155（与 CTL 逐 seed 相同 ✓） | — | — | — | — |
| A4b | 纪录 3 节点时序，无 feed | 5.240 | 5.109（噪声级平手） | **6.313（+0.626）** | **3** | **+0.626，faster 12/32** |
| A1' | 纪录结构 + run 节点 wz feed | 5.325（2 DNF） | 5.191 | 5.814（+0.127） | 1 | +0.127，faster 11/32 |
| A2 | rf1 raw launch + 冠军 drive/push | 7.265（2 DNF） | — | — | — | — |

归因矩阵：A4b vs CTL = 纯结构/时序效应（**负**：best-half 平、mean 显著差、3 DNF 尾部损伤）；
A1' vs A4b = feed 效应（wz feed 在结构内仍 OOD，方向一致但幅度小）；A2 = 换 run move（rf1）效应（大负）。

**A1（冠军 + body_0..4 相位 feed）被 CLI 拒绝**："a walk feeds only vx, vy and wz"——walk-stand 策略
吃不到相位 feed，**相位 feed 与 raw-host move 结构上不可分**（这正是纪录把 run 绑在 raw host 的原因）。

- A4b 的名义 best-half 5.109 vs 5.115 是噪声级平手，代价是 mean +0.626 s / 3 DNF（尾部损伤）；
  不得把 −0.006 读成正向信号。
- **判定（预注册判据"装配组合有方向性变化"）**：不成立。现有 move 池内装配无收益；
  结构/时序/feed 单独都不产生纪录式 push 行为。

## 3. 判决与 P1 门槛

- P0 冻结判据"纪录增益确在 push 段 → 进 P1"：**命中**（§1）。
- P1 内容（未授权不发射）：训练 **push 专项 move**——`TRAINED_NODE=["drive","push"]`、
  纪录式 3 节点程序（feed 训练期内生，避免 K102 OOD）、`ENV start="handoff" + bank`
  （champion 在 t=1.2 s 进入 drive 的入口状态分布，kit 原生支持，sprint K74/turntable 先例）、
  暖启冠军、baseline reward 逐字、60 min、fresh seed；门 = S 池 **1360–1487**（MIN 预留未动）
  配对 Δ ≤ −0.084 s 且 CI upper < 0；机制门（与成绩分开裁）= push 段 rim 均值 > 0.646
  （Py env 同窗口）且 rim@finish 斜率 > 0；确认池 1488–1615；提交另需 owner 单独授权。
- 记录：预算台账追加 eval 行（simulate 秒级）；本轮零训练、零上传、零官方配额。

## 4. 工件

| 文件 | 说明 |
|---|---|
| `forensics/trajs/seed00-23.traj` + `traj_sha256.json` | 24 条纪录轨迹（API 下载） |
| `forensics/p0_forensics.py` | 取证脚本（解析 + 分相） |
| `forensics/record-phase-metrics.json` / `ours-phase-metrics.json` | 双方分相指标 |
| `assemblies/{ctl,a1w,a4n,a4s,a2}/` | 装配提交件（program.json + submission.json + policy） |
| `assemblies/panel-*.json/.err/.time` | 全部面板原始输出 |
