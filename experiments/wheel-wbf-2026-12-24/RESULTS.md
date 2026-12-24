# Wheel W-B（冠军暖启 + 训练期 wz feed）— 结果（2026-12-24）

预注册：`PREREG.md`（发射前冻结，判据不得改）。设计：`docs/specs/2026-12-24-wheel-wbf-design.md`。
零提交；未跑 C3 池。

## 1. 训练

| 项 | 值 |
|---|---|
| run | `wheel-wbf1`，seed 1212，60.27 min，48,005,120 步，train_s 3602.5，sps 13765，state=done，exit 0 |
| config / program | `configs/wheel/wheel_wbf.py` / `programs/wheel-run-wzfeed.json`（run 节点 vx=0.19 + `set launch_heading=heading` + feed.wz=`clamp(1.5 * wrap(launch_heading - heading), -0.45, 0.45)`；walk-stand host，reward = baseline 逐字） |
| 暖启 | `WARM_MLP submissions/r37_wheel_chain_champ/policy.mlp.json` → mv_d1c7ce1fb098（5.08 冠军权重） |
| smoke | 2 min exit 0（127 s）：`WARM_MLP -> mv_d1c7ce1fb098`，日志含 `fed wz by the duckscript`，8x16 envs |
| 导出 | pin `mv_c88991aa7ace`（ckpt-40501248），`train.stopped=="minutes"`，`train.choice` = select best by TS 5.26 s（mean 5.71，16/16，worst 10.10）；有效性门（state=done、train_s ≥ 3300、pin ≠ mv_d1c7ce1fb098）全部满足 |
| 训练内 TS 曲线（100-115） | 起点 5.44 s（13/16）→ 首个检查点 5.57 s → best 5.26 s（50:32）。训练内对起点改善 0.18 s，但 fresh S3 上不成立（见 §2） |

## 2. S3 门（416-447，官方 CLI，隔离 `DUCKBENCH_HOME` + `DUCKBENCH_NO_UPLOAD=1`）

| 臂 | pin / 程序 | best-16-of-32 | 完赛 | worst |
|---|---|---|---|---|
| 参照（5.08 冠军现役提交件） | mv_d1c7ce1fb098 / `wheel-run.json`（wz=0，无 feed） | **5.1362 s** | 32/32 | 14.28 |
| 候选（wheel-wbf1） | mv_c88991aa7ace / `wheel-run-wzfeed.json` | **5.2538 s** | 31/32 | 15.00 |

配对（候选 − 参照，n=32，DNF=15 s）：mean **+0.2819 s**，sd 2.5041，paired-t 95% CI **[−0.6211, +1.1849]**，faster 6 / slower 26。

- G2 门（mean Δ ≤ −0.084 s 且 CI upper < 0）：**FAIL**
- 方向门（mean < 0）：**FAIL**

→ 按 PREREG §3 顺序纪律，**C3 池 448-511 未访问**。H-WBF 否证：在 walk-stand host 内、从 5.08 冠军暖启、带 wz feed 训练 60 min，没有在 fresh S3 上超过冠军。

## 3. 机制读数（Python env 回放，同池 S3 416-447，step-1 capture 口径）

| 臂 | 程序 | finished | finish_mean | 稳态 θ | 稳态 rim |
|---|---|---|---|---|---|
| 参照 | base（`wheel-run.json`） | 30 | 5.898 s | 24.17° | 0.681 |
| 候选 | feed（`wheel-run-wzfeed.json`） | 32 | 5.433 s | 22.63° | 0.649 |

差值：Δθ −1.55°，Δrim −0.032 m/s。候选在本地 env 回放中完赛更多、finish_mean 更低，但稳态 θ/rim 不高于冠军——没有观察到 feed 带来的平衡角盆地抬升；与官方 CLI 的 S3 成绩（候选更慢）方向相反，机制 env ≠ TS，门以 TS 为准。机制读数与成绩分开裁决。

## 4. 解释与边界

- 支持：K102 的「feed 在训练期就带」缺口已测——在 walk-stand host 内暖启训练带 feed 仍 FAIL；K102 零训练 graft 的负结果不再是唯一证据，feed-in-training 这一杠杆在该配方（60 min、seed 1212、冠军暖启、baseline reward）下未获支持。
- 不否证：更长预算、不同 seed、walk-stand 内可控体态槽训练、raw-host 平地预训再进轮（K122 §2 未测方向仍开放）；单个 60 min 臂的噪声下 CI 宽（±0.9 s），单 seed 不足以排除小幅真实收益。
- 预算：smoke 127 s + 正式训练 3618 s（budget-ledger 已追加）。

## 5. 工件

`PREREG.md`、`RESULTS.md`、`panel-base-S3-416-447.json`、`panel-cand-S3-416-447.json`、
`mechanism-S3-base-416-447.json`、`mechanism-S3-cand-416-447.json`（均在本目录）。
配置/程序：`duck-rl/configs/wheel/wheel_wbf.py`、`duck-rl/programs/wheel-run-wzfeed.json`；
导出：`duck-rl/submissions/wheel-wbf1/`；运行记录：`duck-rl/home/runs/wheel-wbf1/`。
评测复用 `experiments/wheel-raw-feed-2026-12-24/{eval_gate.py,mechanism_capture.py}`（未改动）。
