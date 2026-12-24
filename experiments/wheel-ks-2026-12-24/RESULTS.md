# Wheel L1（冠军暖启 + 训练期 wz feed + Kickstarting KL 锚）— 结果（2026-12-24）

预注册：`PREREG.md`（发射前冻结，判据不得改）。设计：`docs/specs/2026-12-24-wheel-ks-design.md`。
零提交；未跑 C4 池。

## 1. 训练

| 项 | 值 |
|---|---|
| run | `wheel-ks1`，seed 1213，60.31 min，46,776,320 步，train_s 3603.6，sps 14119，state=done，exit 0 |
| config / program | `configs/wheel/wheel_ks.py` / `programs/wheel-run-wzfeed.json`（与 W-B 逐字相同；唯一差异 `KS_COEF=1.0`、`KS_DECAY_UPDATES=2000`） |
| 暖启 | `WARM_MLP submissions/r37_wheel_chain_champ/policy.mlp.json` → mv_d1c7ce1fb098（5.08 冠军权重） |
| smoke | 2 min exit 0：`WARM_MLP -> mv_d1c7ce1fb098`，日志含 `fed wz by the duckscript`；`ks_kl` 训练期生效（无 fallback） |
| fallback 门 | 发射前加固 `lab/overlap.py:_fall_back`：`KS_COEF>0` 时 MLX 失败直接 abort，不再静默切 CPU 无锚训练（f303519e）；本轮无 fallback 发生 |
| 导出 | pin `mv_f1c90030a629`（ckpt-31252480），`train.stopped=="minutes"`，`train.choice` = select best by TS 5.25 s（mean 5.57，16/16，worst 6.54）；有效性门（state=done、train_s ≥ 3300、pin ≠ mv_d1c7ce1fb098）全部满足 |
| 训练内 TS 曲线（100-115） | 起点 5.44 s（13/16）→ 首个检查点 5.61 s → best 5.25 s（40:33）。训练内对起点改善 0.19 s，但 fresh S4 上不成立（见 §2） |
| `ks_kl` 轨迹 | 锚生效于 update 7–1901（系数按 0.1 量化线性衰减，1901 后归零）；KL 随学生漂移上升：it 100 = 0.045 → it 1000 = 0.073 → it 1826 峰值 0.324；此后诊断归零 |

## 2. S4 门（512-543，官方 CLI，隔离 `DUCKBENCH_HOME` + `DUCKBENCH_NO_UPLOAD=1`）

| 臂 | pin / 程序 | best-16-of-32 | 完赛 | worst |
|---|---|---|---|---|
| 参照（5.08 冠军现役提交件） | mv_d1c7ce1fb098 / `wheel-run.json`（wz=0，无 feed） | **5.1562 s** | 31/32 | 15.00 |
| 候选（wheel-ks1） | mv_f1c90030a629 / `wheel-run-wzfeed.json` | **5.2062 s** | 30/32 | 15.00 |

配对（候选 − 参照，n=32，DNF=15 s）：mean **+0.3737 s**，sd 1.7155，paired-t 95% CI **[−0.2449, +0.9924]**，faster 12 / slower 18。

- S4 门（mean Δ ≤ −0.084 s 且 CI upper < 0）：**FAIL**
- 方向门（mean < 0）：**FAIL**

→ 按 PREREG §3 顺序纪律，**C4 池 544-607 未访问**。H-KS 否证：叠加 Kickstarting KL 锚（系数 1.0、2000 次更新衰减）没有在 fresh S4 上超过冠军；锚在训练内确实生效（`ks_kl` 轨迹如上），但成绩不成立。

## 3. 机制读数（Python env 回放，同池 S4 512-543，step-1 capture 口径）

| 臂 | 程序 | finished | finish_mean | 稳态 θ | 稳态 rim |
|---|---|---|---|---|---|
| 参照 | base（`wheel-run.json`） | 32 | 5.567 s | 22.97° | 0.644 |
| 候选 | feed（`wheel-run-wzfeed.json`） | 32 | 5.579 s | 22.44° | 0.639 |

差值：Δθ −0.53°，Δrim −0.005 m/s。候选 θ 未高于冠军 23.4° 阈值，盆地未抬；与官方 CLI 的 S4 成绩（候选更慢）方向一致。机制读数与成绩分开裁决。

## 4. 解释与边界

- 支持：K123 的「feed-in-training + 冠军暖启」单变量上叠加 KS 锚仍 FAIL——锚没有把训练期收益带到 fresh 池。两轮（W-B、L1）同配方、不同 seed（1212/1213），fresh 池上候选均慢于冠军（S3 mean +0.2819；S4 mean +0.3737），不是单 seed 噪声的孤例。
- 不否证：更强/更久的锚、不同衰减窗、walk-stand 内可控体态槽训练、raw-host 平地预训再进轮仍未测；单 seed CI 宽（±0.6–0.9 s），小幅真实收益未被排除。
- 预算：smoke + 正式训练 3622 s（budget-ledger 已追加）。

## 5. 工件

`PREREG.md`、`RESULTS.md`、`panel-base-S4-512-543.json`、`panel-cand-S4-512-543.json`、
`mechanism-S4-base-512-543.json`、`mechanism-S4-cand-512-543.json`（均在本目录）。
配置：`duck-rl/configs/wheel/wheel_ks.py`；锚实现：`duck-rl/lab/mlx_ppo.py`、`duck-rl/lab/learn.py`、`duck-rl/lab/overlap.py`、`duck-rl/train.py`；
导出：`duck-rl/submissions/wheel-ks1/`；运行记录：`duck-rl/home/runs/wheel-ks1/`。
评测复用 `experiments/wheel-raw-feed-2026-12-24/{eval_gate.py,mechanism_capture.py}`（未改动）。
