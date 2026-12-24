# K123 — Wheel W-B：冠军暖启 + 训练期 wz feed（S3 门 FAIL，零提交）

- 日期：2026-12-24
- 类型：EXPERIMENT_NEGATIVE（预注册单臂；无提交、C3 池未开）
- 预注册：`experiments/wheel-wbf-2026-12-24/PREREG.md`（发射前冻结）
- 结果：`experiments/wheel-wbf-2026-12-24/RESULTS.md`
- 上游：K102 §4（零训练 graft 失败后剩余杠杆 = 带 feed 训练）；K122（raw-host 双臂 FAIL，walk-stand 内带 feed 训练仍开放）。

## 0. 结论（三句话）

1. **训练期带 wz feed 的暖启在 fresh S3 上没超过冠军**：候选 `wheel-wbf1`（mv_c88991aa7ace，
   60 min、seed 1212）S3 seeds 416-447 best-16/32 = **5.254 s**（31/32）vs 5.08 冠军现役提交件
   **5.136 s**（32/32），配对 Δ **+0.282 s**，CI95 [−0.621, +1.185]，6/32 faster → 预注册 G2 门
   与方向门均 FAIL。
2. **机制未见平衡角抬升**：本地 env 回放 S3，候选稳态 θ **22.63°** / rim 0.649 vs 冠军 24.17° /
   0.681；env 回放 finish_mean 候选更低但与官方 CLI 成绩方向相反（env ≠ TS，门以 TS 为准）。
3. **训练内 TS 曲线对起点是正向的**：100-115 起点 5.44 s（13/16）→ best 5.26 s（50:32），
   但 fresh 池上不成立；C3 池 448-511 按顺序纪律未访问。

## 1. 数据（官方 CLI，隔离 `DUCKBENCH_HOME` + `DUCKBENCH_NO_UPLOAD=1`，同池）

| 臂 | pin / 程序 | best-16/32 | 完赛 | worst |
|---|---|---|---|---|
| 参照 | mv_d1c7ce1fb098 / `wheel-run.json`（wz=0，无 feed） | 5.1362 s | 32/32 | 14.28 |
| 候选 | mv_c88991aa7ace / `wheel-run-wzfeed.json` | 5.2538 s | 31/32 | 15.00 |

配对（候选 − 参照，n=32，DNF=15 s）：mean +0.2819 s，sd 2.5041，95% CI [−0.6211, +1.1849]，
faster 6 / slower 26。

- 训练：`wheel-wbf1`，seed 1212，60.27 min，48,005,120 步，train_s 3602.5，state=done，
  stopped=minutes，select best by TS（ckpt-40501248，TS best-8/16 5.26 s，mean 5.71，16/16）；
  2 min smoke exit 0（日志 `fed wz by the duckscript`，WARM_MLP → mv_d1c7ce1fb098，8x16 envs）。
- 机制（Python env，S3）：候选 finished 32、finish_mean 5.433、θ 22.63°（16.2–25.2）、rim 0.649；
  冠军 finished 30、finish_mean 5.898、θ 24.17°（18.6–25.6）、rim 0.681。差值 Δθ −1.55°、
  Δrim −0.032 m/s。

## 2. 解释与边界

- 支持：K102 留下的「feed 在训练期就带」缺口已测——walk-stand host 内、从 5.08 冠军暖启、
  60 min 带 wz feed 训练仍不过 fresh S3 门；K102 的零训练 graft 负结果不再是唯一证据。
- 不否证：更长预算、不同 seed、walk-stand 内可控体态槽训练、raw-host 平地预训再进轮
  （K122 §2 未测方向）；单臂单 seed 且 CI 宽（±0.9 s），不能排除小幅真实收益。
- 未测：C3 池 448-511（顺序纪律未开）、任何新训练（未获 owner 新授权）。

## 3. 工件（均在 `experiments/wheel-wbf-2026-12-24/`）

`PREREG.md`、`RESULTS.md`、`panel-base-S3-416-447.json`、`panel-cand-S3-416-447.json`、
`mechanism-S3-base-416-447.json`、`mechanism-S3-cand-416-447.json`。
配置/程序：`duck-rl/configs/wheel/wheel_wbf.py`、`duck-rl/programs/wheel-run-wzfeed.json`；
导出：`duck-rl/submissions/wheel-wbf1/`；运行记录：`duck-rl/home/runs/wheel-wbf1/`。
