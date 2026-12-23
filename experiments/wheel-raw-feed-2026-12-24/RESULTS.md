# Wheel W-RF（raw-host + feed 新命令空间）结果 — 2026-12-24

预注册：`PREREG.md`（arm A，冻结于发射前）+ `PREREG-ADDENDUM-B.md`（arm B）。判据不改。
两者均**零提交**；仅本地评测（隔离 `DUCKBENCH_HOME` + `DUCKBENCH_NO_UPLOAD=1`）。

## arm A（W-RF-A：stock alpha_walking 初始化，raw host + feed）

| 项 | 值 |
|---|---|
| run | `home/runs/wheel-rf1`，60.24 min，43.14M 步，seed 1210，MLX，sps ~12151 |
| 导出选择 | kit TS 100-115 select best：ckpt-42254336，TS best-8/16 6.83 s，16/16 完赛 |
| pin | `mv_f856820c6071`（raw host，command run.vx=0.4） |
| S2（320-351，官方 CLI） | 6.722 s（best-16/32），32/32 完赛，worst 7.54 |
| 参照 5.08 冠军（`mv_d1c7ce1fb098`，同池 CLI） | 5.107 s，32/32 |
| 配对 Δ（候选−参照） | **+1.5456 s**，sd 0.2677，95% t-CI [+1.4491, +1.6422]，faster 0 / slower 32 |
| 预注册门 | **FAIL**（mean ≤ −0.084 且 CI upper < 0 不成立；方向门也 FAIL） |
| 机制读数（Python env，320-351） | 完赛 30/32（2 个早期跌倒，15 s 计）；稳态 θ **19.18°**（范围 14.3–20.7），稳态 rim **0.520 m/s**；远低于预测 θ≥28° / rim≥0.78 |
| step 1 冠军参照（8-39） | 稳态 θ 23.4°±1.9，rim 0.652 |

**裁决**：H-RF（从 stock 新盆地 + raw/feed 命令空间）**未获支持**。训练确实从零学到了可完赛的轮上步态
（60 min 内 TS 从 0/16 完赛到 6.83 s，S2 32/32），但稳态平衡角 19.2° 比现役步行盆地 23.4° 低 4°，
因此速度更慢（6.72 vs 5.11 s）。新命令空间本身未把 θ 盆地抬起。

机制脚本修正记录：初版 `mechanism_capture.py` 用「短于 14.9 s 即完赛」判定完赛，把早期跌倒（seed 330
0.36 s 跌倒终止）误判为完赛并导致 `None` 平均崩溃；改为读取 state 的 `finished` 列（Challenge bar 达成）。

## arm B（W-RF-B：sol@1 初始化，同 raw host + feed）

| 项 | 值 |
|---|---|
| run | `home/runs/wheel-rf2`，60.25 min，41.80M 步，seed 1211，MLX，sps ~11964 |
| 导出选择 | kit TS 100-115 全部 15 s（0/16 完赛）→ 选 `ckpt-0253952`（初段） |
| pin | `mv_e1324b241702`（raw host，command run.vx=0.4，warm parent mv_6a60a772a618） |
| S2（320-351，官方 CLI） | **15.0 s**（best-16/32），**0/32 完赛**，worst 15 |
| 配对 Δ（候选−参照 5.08） | +9.6687 s，sd 0.3204，CI95 [+9.5532, +9.7843]，0 faster / 32 slower |
| 预注册门 | **FAIL** |
| 机制读数（Python env，320-351） | 0/32 完赛；θ_max 均值 7.8°，rim_max 均值 0.055 m/s |

**OOD 诊断（非预注册、仅诊断记录）**：warm move `wheel-runner-sol@1` 在其原生 walk-stand 程序下
（baseline config，S2 seeds 320/321）6.62 / 6.54 s 完赛、稳态 θ 18.9–19.3°；但同一权重放进 arm B 的
raw-host env（去 feed 与带 feed 均）**0.34 s 即跌倒**。原因：raw host 改变 obs 掩码（obs 55/56
在 tick 0 即与 walk-stand 差 1.1）且不跑 WalkController 的 yaw 闭环（raw 只喂 13 槽、无 start kick /
航向误差反馈）。因此 arm B 的 warm start 对新命令空间是 OOD，「保留已能转轮的步态」前提不成立，
实际约等于从接近零学起（TS 全程 0 完赛，metric 0.08–0.12 圈从未越过 arm A 第 25 min 的水平）。
最后 ckpt（`ckpt-41803776`，非导出）θ 可到 22–28° 但 rim ~0.02 从不完赛。

## 双臂结论（预注册判据，零提交）

| 臂 | S2 best-16/32 | 完赛 | Δ vs 5.08 冠军 | 95% CI | 门 |
|---|---|---|---|---|---|
| 5.08 冠军（base，`mv_d1c7ce1fb098`） | 5.107 | 32/32 | — | — | — |
| A（stock 初始化，raw+feed） | 6.722 | 32/32 | +1.546 | [+1.449, +1.642] | FAIL |
| B（sol@1 初始化，raw+feed） | 15.000 | 0/32 | +9.669 | [+9.553, +9.784] | FAIL |

- 两臂均不过门 → **不开 C 池（352-415）**（PREREG §3 顺序纪律）。
- 结论：在本 60 min 剂量与 raw-host+feed 配方下，「新命令空间 / 新盆地」（arm A）未把稳态 θ 抬到
  28° 以上（实测 19.2°，低于现役步态 23.4°）；walk-stand warm move 不能直接搬进 raw host（arm B 证实
  OOD，且该失败来自 obs 掩码/控制器差异而非 feed 本身）。这正是 K102 §4 所否证的「换命令空间可免费
  改善」的延长线：需要的是在这些差异下重新训练，而不是搬权重。
- 未测/开放：raw host 下以更贴近的初始化（例如先在 raw host 重训到平地能走再进轮）或更长预算、
  或在 walk-stand 命令空间内引入可控体态槽的新训练；未获授权，未做。
- 产物：`panel-base-S2-320-351.json`（base）、`panel-cand-A-S2-320-351.json`、`panel-cand-B-S2-320-351.json`、
  `mechanism-A-S2-320-351.json`、`mechanism-B-S2-320-351.json`、`eval_gate.py`、`mechanism_capture.py`、
  `base/`（champ submission 副本）。
