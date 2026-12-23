# Wheel W-RF（新命令空间 / 新盆地 raw-host move）— 预注册（冻结于 2026-12-24，发射前）

依据：K102 §4「真正剩余杠杆需要新训练 move（不同命令空间/带 feed 训练）」；K79「新训练须新授权 +
新预注册」；GPT wheel 裁决 C+G（换 warm-start 盆地，不永久加姿态奖励）；step 1 离线分析
（experiments/wheel-gait-2026-12-23/RESULTS.md）: 差距 = 稳态 θ +5–6°（23.4°→28.5–29.2°），
同一 walk-stand 盆地内奖励重加权已全部失败（K09/K33b/K38/K41/K75/K102/signed5 FAIL），贴 wz feed
到 5.08 权重已证 OOD（K102）。本 PREREG 冻结后不得就地改写判据；任何修订另写 errata 段。

## 1. 本轮问题与假设

**H-RF**：5.08 的瓶颈是「walk-stand 命令空间 + uphill-runner 步态盆地」锁死稳态 θ≈23°；
一个**在新命令空间（raw host 的 13 槽，含 body_0..4 姿态/相位槽）+ 公开相位 feed（wz 航向保持 +
body_0..4 时间相位）**中从 **stock alpha_walking 全新初始化**训练的 move，可以在相同原始奖励下
发现稳态 θ≥28° 的步态（速度 ≥0.78 m/s，第一圈 ≤4.9 s）。

本臂检验的是「**新 move**」整体（新初始化 + raw host + feed + 新程序），**不是**「raw host 单因素」
的干净分离；对照只有现役 5.08 冠军。若失败 → 「换盆地/命令空间」在该配方下未获支持，不否证所有
新 move 设计（记录为单臂阴性结论）。

## 2. 臂的字节级身份（发射前冻结）

| 项 | 值 |
|---|---|
| config | `duck-rl/configs/wheel/wheel_raw_feed.py` |
| program | `duck-rl/programs/wheel-raw-feed.json`（duck-program/2；run 节点 `set launch_heading` + `feed` wz/body_0..4，同公开 #1 `8ut9f0b6pifw` 的 public duckscript 结构，未复制任何权重） |
| TRAINED_NODE | `run` |
| WARM_START | `alpha_walking`（**无 WARM_MLP**：stock 初始，新盆地；stock 在 check seeds 8-39 为 0/32 完赛） |
| HOST / RAW_COMMAND | `raw` / `{"run":{"vx":0.4}}`（raw 单位；alpha_walking 训练命令 0.4≈0.19 m/s）；feed 每 10 Hz 程序 tick 覆盖 wz 与 body_0..4 |
| EVAL_CHALLENGE | `wheel` v2 |
| reward | configs/wheel/baseline.py 逐字（w_rim=20, w_ang=8, w_metric=20, w_finish=5, w_time=0.5, fall_pen=6, w_smooth=0.05, w_y=20, y_free=0.05）；无永久姿态/θ 项 |
| ENV | start spawn, fall tilt45, end_on_finish True, act_rand False |
| learner | MLX（与上次 wheel 运行一致），INIT_STD=0.12, LR=1e-4 自适应, WARMUP_ITERS=20, DESIRED_KL=0.03（kit 默认） |
| seed / 时长 | `--seed 1210`（本轮冻结），`--minutes 60`（预算 60 min，不追加） |
| TS 选带 | seeds 100-115，every_s=50，select="best"，final=True |
| 提交 | **零提交**；过门后仍须 owner 再批准 |

## 3. 种子池与判据（先写死）

- **S2（开发/初筛池）**：fresh seeds **320-351**（32 个；全仓 wheel 历史使用 0-7/8-39/40-71/100-115/
  128-191/256-319/741，320-383 扫描 = 0，K102）。与 S/H/F 不交。
- **C（确认池）**：fresh seeds **352-415**（64 个），仅在 S2 通过后才访问（顺序纪律，同 G3）。
- **参照**：现役 5.08 冠军权重 `mv_d1c7ce1fb098`（submissions/r37_wheel_chain_champ，重建或原 pin），
  同池同 CLI（隔离 `DUCKBENCH_HOME` + `DUCKBENCH_NO_UPLOAD=1`）重跑配对。
- **候选选择**：检查点由 kit 在 TS 100-115 按预注册规则 select="best" 机械选出（export 权重）；
  **禁止**在 S2/C 池上择优或重选。
- **S2 主判据（预注册门，同 r37 G2 口径）**：32 配对（候选 − 参照，DNF=15 s），
  `mean Δ ≤ −0.084 s` **且** paired-t 95% CI upper < 0。best-16-of-32 并报。
- **C 确认腿**：64 配对 `mean Δ < 0`（方向门）；同时披露 t-CI / bootstrap CI、DNF 计数。
- **机制读数（S2）**：Python env 回放（同 step 1 capture 口径）候选稳态 θ（2 s→完赛）与 rim_speed；
  报告是否达到预注册机制预测：θ ≥ 28°、rim ≥ 0.78 m/s。机制与成绩分开裁决。
- **任何一条不过** → 记 FAIL/阴性结果，不提交，不追加池。

## 4. 预设停止 / 否决条件

- 训练崩溃或未跑满 ≥55 min 剂量 → 无效，不评估（可另写 errata 重跑）。
- 导出权重 = 初始 stock 权重（未学到东西）→ 无效。
- 若 S2 候选平均更慢或 DNF 显著增多 → FAIL，关。

## 5. 与 step 1 的关系

step 1 已测 5.08 冠军稳态 θ=23.4°±1.9°（Python env；S 池 8-39）。本臂若成功，S2 机制读数应显示
稳态 θ 抬升 ≥4–5°；若成绩过门但 θ 不变 → 改善来自其他机制，不归功于 H-RF 的高角度假说。
