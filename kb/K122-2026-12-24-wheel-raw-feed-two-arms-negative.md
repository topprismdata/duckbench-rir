# K122 — Wheel W-RF：raw-host + 相位 feed 新命令空间双臂（均 FAIL，零提交）

- 日期：2026-12-24
- 类型：EXPERIMENT_NEGATIVE（预注册双臂；无提交、无 C 池消费）
- 预注册：`experiments/wheel-raw-feed-2026-12-24/PREREG.md`（arm A，发射前冻结）+ `PREREG-ADDENDUM-B.md`（arm B，发射前写定）
- 结果：`experiments/wheel-raw-feed-2026-12-24/RESULTS.md`
- 上游：K102 §4（真正剩余杠杆 = 新训练 move，不同命令空间/带 feed 训练）；step 1 机制分析
  （`experiments/wheel-gait-2026-12-23/RESULTS.md`：5.08 冠军稳态 θ 23.4°、差距需 +5–6°）。

## 0. 结论（三句话）

1. **arm A（stock alpha_walking 新盆地，raw host + feed）在 60 min 内学到了可完赛步态，但更慢**：
   S2 seeds 320-351 best-16/32 = **6.722 s**（32/32 完赛）vs 5.08 冠军 5.107 s，配对 Δ **+1.546 s**，
   CI95 [+1.449, +1.642]，0/32 faster → 预注册门 FAIL。
2. **机制未达**：稳态 θ **19.18°**（范围 14.3–20.7，30/32 完赛），rim 0.520 m/s；预注册预测 θ≥28°、
   rim≥0.78 未达，且低于现役步态 23.4° / 0.652。新命令空间没有把平衡角盆地抬起。
3. **arm B（sol@1 初始化）也是 FAIL，且证实 warm move 进 raw host 是 OOD**：同一 `wheel-runner-sol@1`
   权重在原生 walk-stand 程序 S2 320/321 跑 6.62/6.54 s（θ 19°），在 arm B 的 raw-host env 去/留 feed
   均 0.34 s 跌倒——raw 改变 obs 掩码（55/56 位 tick 0 即差 1.1）且不跑 WalkController yaw 闭环。
   arm B 60 min TS 全程 0/16 完赛，S2 **0/32 完赛（15.0 s）**。

## 1. 双臂数据（官方 CLI，隔离 `DUCKBENCH_HOME` + `DUCKBENCH_NO_UPLOAD=1`，同池）

| 臂 | 初始化 | run / 剂量 | 导出 pin | S2 320-351 best-16/32 | 完赛 | Δ vs 5.08 冠军 | 95% CI | 门 |
|---|---|---|---|---|---|---|---|---|
| base | 5.08 冠军 `mv_d1c7ce1fb098` | — | — | 5.107 s | 32/32 | — | — | — |
| A | stock alpha_walking（无 WARM_MLP） | wheel-rf1 / 60.24 min / 43.14M 步 / seed 1210 | `mv_f856820c6071` | 6.722 s | 32/32 | +1.5456 s | [+1.4491, +1.6422] | FAIL |
| B | `wheel-runner-sol@1`（mv_6a60a772a618） | wheel-rf2 / 60.25 min / 41.80M 步 / seed 1211 | `mv_e1324b241702` | 15.000 s | 0/32 | +9.6687 s | [+9.5532, +9.7843] | FAIL |

- 两臂均不过门 → **C 池 352-415 未访问**（PREREG §3 顺序纪律）；零提交。
- 程序：`programs/wheel-raw-feed.json`（duck-program/2；run 节点 `set launch_heading` + feed wz/body_0..4，
  公开 #1 `8ut9f0b6pifw` 的公开 duckscript 结构，无权重复制）；config `configs/wheel/wheel_raw_feed.py`、
  `wheel_raw_feed_sol.py`（唯一差异 WARM_MLP）；HOST raw，RAW_COMMAND `{"run":{"vx":0.4}}`（=alpha_walking
  训练命令≈0.19 m/s，见 controller.walk_command_vx）；reward = baseline 逐字，无永久 θ/姿态项。
- TS 选带：100-115，select best；arm A 导出 ckpt-42254336（TS best-8/16 6.83 s）；arm B 全程 15 s 选初段 ckpt-0253952。
- 机制：arm A 30/32 完赛（2 个早期跌倒 15 s 计），θ 19.18°（14.3–20.7），rim 0.520；arm B 0/32，θ_max 均值 7.8°，rim_max 0.055。
  注：`mechanism_capture.py` 初版以「<14.9 s 即完赛」误把 seed 330 0.36 s 跌倒判完赛致 None 崩溃，已改读
  state `finished` 列并复算（修正前后 arm A 的 S2 CLI 成绩不受影响，CLI 由官方模拟器判定）。

## 2. 解释与边界

- 支持：在 60 min、从 stock 或 walk-stand 权重起步、raw-host+feed 配方下，「新命令空间」假设（H-RF）**未获支持**；
  raw host 与 walk-stand 的 obs 掩码/控制器差异使库内 wheel move 不能直接迁移（arm B 的 OOD 证据）。
- 不否证：更长预算下 raw host 从零重学；先在 raw host 平地重训再进轮；其他命令空间设计（如 walk-stand 内
  可控体态槽）；「wz feed 本身有害」——arm B 失败在 raw host 差异而非 feed（去/留 feed 均跌倒）。
- 未测：C 池、任何新训练（未获 owner 新授权，K79）。任何后续需新预注册 + 新种子池（320-351 S2 已消费）。

## 3. 工件（均在 `experiments/wheel-raw-feed-2026-12-24/`）

`PREREG.md`、`PREREG-ADDENDUM-B.md`、`RESULTS.md`、`eval_gate.py`、`mechanism_capture.py`、
`panel-base-S2-320-351.json`、`panel-cand-A-S2-320-351.json`、`panel-cand-B-S2-320-351.json`、
`mechanism-A-S2-320-351.json`、`mechanism-B-S2-320-351.json`、`base/`（冠军 submission 副本）。
配置/程序：`duck-rl/configs/wheel/wheel_raw_feed.py`、`duck-rl/configs/wheel/wheel_raw_feed_sol.py`、
`duck-rl/programs/wheel-raw-feed.json`。
