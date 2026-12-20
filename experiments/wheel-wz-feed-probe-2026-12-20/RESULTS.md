# Wheel 零训练 wz-feed 单变量探针（2026-12-20）

## 目的

在 5.08 榜面权重（重建 `mv_d1c7ce1fb098` = `ckpt-44007424.onnx` 经 `to_mlp.py`）与同一 program 上，
只加 quacker 的 `wz` 航向保持 feed（单变量），检验「结构性/feed 移植能否补上 0.45–0.55 s 差距」。
零训练、零提交；隔离 `DUCKBENCH_HOME` + `DUCKBENCH_NO_UPLOAD=1`。

## 臂定义

- **base**：`program-base.json`（sha `afc33d44…`，`run`+`recover`，`vx 0.19`，无 feed）。
- **treatment**：`program-treatment.json`（sha `b7bc3b0c…`），唯一差异：
  `run.set.launch_heading = heading`、`run.feed.wz = clamp(1.5 * wrap(launch_heading - heading), -0.45, 0.45)`、
  `vars.launch_heading = 0`。
- 权重（两臂相同）：`policy/policy.mlp.json`（sha `e0fd3963…`）、`policy/policy.mlp.bin`
  （sha `d1c7ce1fb098345c4f78b4d3fbfdc1ba4242c7ccf3abda68d5921ef72714894a`，gitignored，可重建）。
- 提交件：`submission-base.json` / `submission-treatment.json`（train 来源 = champ：minutes 81.85，
  session `r37_wheel_chain-20261208-103313`，pin `mv_d1c7ce1fb098`）。

## 结果（官方 CLI `simulate wheel`，best-half-of-n）

| 面板 | base result | trt result | Δ̄ 全种子（95% CI） | Δ̄ 双方完赛（n, 95% CI） | 完赛 base→trt | falls base→trt | worst base→trt |
|---|---|---|---|---|---|---|---|
| 0–7 | 5.155 | 5.505 | +1.560 [−0.988, +4.108] | +0.494 [+0.047, +0.942] (7) | 8→7 | 8→4 | 6.16→15 |
| 8–39 | 5.159 | 5.326 | +1.409 [−0.004, +2.823] | +0.245 [+0.101, +0.390] (26) | 31→27 | 16→20 | 15→15 |
| 40–71 | 5.130 | 5.268 | +1.576 [+0.388, +2.765] | +0.381 [−0.272, +1.034] (27) | 32→27 | 16→21 | 10.74→15 |

- 三面板一致更慢、更多 DNF；S 面板双方完赛配对显著更慢（+0.245 s，CI 不含 0）。
- 复跑一致性：S 8–39 两臂各重复一次，逐种子 result 完全相同
  （base `20261220-112354-8913a7` vs `20261220-112407-262de7`；trt `20261220-112357-992498` vs `20261220-112410-09c382`）。
- run_id：base 0–7 `20261220-112349-63fa84`；trt 0–7 `20261220-112351-b45619`；
  base 40–71 `20261220-112401-b7e406`；trt 40–71 `20261220-112404-5a59bb`。

## 5.08 权重 S 池诊断（base 面板）

best-16-of-32 = **5.15875**（31/32 完赛，seed 20 DNF，worst 15.00）。与既有 S 面板比较（Δ = cand − base）：
r37c 5.1375（双方完赛 −0.040 [−0.123,+0.043] n=31）；ckpt-75005952 5.21125（+0.017 [−0.048,+0.082]）；
bg_212 5.28125（+0.130 [+0.034,+0.225]）。S 池已按 K79 登记，仅诊断，不作独立确认。

## 解释

策略以 `wz=0` 训练，wz 是其 OOD 输入；库 move 卡亦实测 walk-stand move 在平地 `wz≠0` 4/4 摔。
因此本实验否证「把 wz 航向保持 feed 贴到现役 5.08 move 上可补差距」，不否证「带 feed 训练新 move」。
剩余杠杆需新训练 move + 新授权/新预注册（K79 STOP 仍生效；EXC:multinode 须重开条件）。

## 文件

`panel-{base,treatment}-{0-7,8-39,40-71}.json`、`panel-{base,treatment}-8-39-rerun.json`、
`program-{base,treatment}.json`、`submission-{base,treatment}.json`、`policy/`、`audit/`（五步自审脚本与证据）。
