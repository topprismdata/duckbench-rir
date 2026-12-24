# K124 — Wheel L1：冠军暖启 + 训练期 wz feed + Kickstarting KL 锚（S4 门 FAIL，零提交）

- 日期：2026-12-24
- 类型：EXPERIMENT_NEGATIVE（预注册单臂；无提交、C4 池未开）
- 预注册：`experiments/wheel-ks-2026-12-24/PREREG.md`（发射前冻结）
- 结果：`experiments/wheel-ks-2026-12-24/RESULTS.md`
- 上游：K123（W-B 同配方无锚 FAIL）；L1 在 W-B 配方上叠加 Kickstarting KL 锚（系数 1.0、2000 次更新衰减）。

## 0. 结论（三句话）

1. **KL 锚没把训练期收益带到 fresh S4**：候选 `wheel-ks1`（mv_f1c90030a629，60 min、seed 1213）
   S4 seeds 512-543 best-16/32 = **5.206 s**（30/32）vs 5.08 冠军现役提交件 **5.156 s**（31/32），
   配对 Δ **+0.374 s**，CI95 [−0.245, +0.992]，12/32 faster → 预注册 S4 门与方向门均 FAIL。
2. **锚在训练内确实生效**：`ks_kl`（教师 π 相对学生的 KL）update 7–1901 期间 0.17 → 峰值 0.324
   （系数按 0.1 量化衰减，1901 后归零）；机制回放稳态 θ **22.44°** / rim 0.639 vs 冠军 22.97° /
   0.644，均未高于冠军 23.4° 阈值，盆地未抬。
3. **两轮同配方不同 seed 均负**：W-B（seed 1212）S3 Δ +0.282 s、L1（seed 1213）S4 Δ +0.374 s；
   C4 池 544-607 按顺序纪律未访问。

## 1. 数据（官方 CLI，隔离 `DUCKBENCH_HOME` + `DUCKBENCH_NO_UPLOAD=1`，同池）

| 臂 | pin / 程序 | best-16/32 | 完赛 | worst |
|---|---|---|---|---|
| 参照 | mv_d1c7ce1fb098 / `wheel-run.json`（wz=0，无 feed） | 5.1562 s | 31/32 | 15.00 |
| 候选 | mv_f1c90030a629 / `wheel-run-wzfeed.json` | 5.2062 s | 30/32 | 15.00 |

配对（候选 − 参照，n=32，DNF=15 s）：mean +0.3737 s，sd 1.7155，95% CI [−0.2449, +0.9924]，
faster 12 / slower 18。

- 训练：`wheel-ks1`，seed 1213，60.31 min，46,776,320 步，train_s 3603.6，state=done，
  stopped=minutes，select best by TS（ckpt-31252480，TS best-8/16 5.25 s，mean 5.57，16/16）；
  2 min smoke exit 0（日志 `fed wz by the duckscript`，WARM_MLP → mv_d1c7ce1fb098，8x16 envs）。
- fallback 门：发射前加固 `lab/overlap.py:_fall_back`——`KS_COEF>0` 时 MLX 失败直接 abort，
  不再静默切 CPU 无锚训练（f303519e）；本轮无 fallback 发生。
- 机制（Python env，S4）：候选 finished 32、finish_mean 5.579、θ 22.44°（16.7–25.3）、rim 0.639；
  冠军 finished 32、finish_mean 5.567、θ 22.97°（16.6–25.8）、rim 0.644。差值 Δθ −0.53°、
  Δrim −0.005 m/s。

## 2. 解释与边界

- 支持：K123 的 W-B 配方叠加 KS 锚仍 FAIL——锚训练内生效但 fresh 池不成立；两轮（1212/1213）
  候选均慢于冠军，不是单 seed 孤例。
- 不否证：更强/更久的锚、不同衰减窗、walk-stand 内可控体态槽训练、raw-host 平地预训再进轮
  均未测；单 seed CI 宽（±0.6–0.9 s），不能排除小幅真实收益。
- 未测：C4 池 544-607（顺序纪律未开）、任何新训练（未获 owner 新授权）。

## 3. 工件（均在 `experiments/wheel-ks-2026-12-24/`）

`PREREG.md`、`RESULTS.md`、`panel-base-S4-512-543.json`、`panel-cand-S4-512-543.json`、
`mechanism-S4-base-512-543.json`、`mechanism-S4-cand-512-543.json`。
配置：`duck-rl/configs/wheel/wheel_ks.py`；锚实现：`duck-rl/lab/mlx_ppo.py`、`duck-rl/lab/learn.py`、
`duck-rl/lab/overlap.py`、`duck-rl/train.py`；导出：`duck-rl/submissions/wheel-ks1/`；
运行记录：`duck-rl/home/runs/wheel-ks1/`。
