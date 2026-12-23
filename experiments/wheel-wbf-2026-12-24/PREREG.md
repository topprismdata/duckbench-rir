# Wheel W-B（5.08 冠军暖启 + 训练期 wz 航向保持 feed）— 预注册

冻结于 2026-12-24（发射前）。依据：docs/specs/2026-12-24-wheel-wbf-design.md；K102（零训练 graft 失败，
留下「feed 在训练期就带」未测缺口）；W-RF 双臂阴性（K122）；step 1 机制读数（冠军稳态 θ 23.4°）。
本 PREREG 冻结后不得就地改写判据；任何修订另写 errata。

## 1. 问题与假设

**H-WBF**：把 K102 的 wz 航向保持 feed 放进训练期（不是事后贴到 wz=0 训练的权重上），从 5.08 冠军
权重暖启的 move 能适应 feed，并在 fresh S3 池上比现役冠军提交件快 ≥ 0.084 s。

## 2. 臂的字节级身份（发射前冻结）

| 项 | 值 |
|---|---|
| config | `duck-rl/configs/wheel/wheel_wbf.py` |
| program | `duck-rl/programs/wheel-run-wzfeed.json`（duck-program/2；run: params.vx=0.19 + set launch_heading=heading + feed.wz=`clamp(1.5 * wrap(launch_heading - heading), -0.45, 0.45)`；recover get_up→run；vars launch_heading=0；与 K102 treatment 程序逐字） |
| TRAINED_NODE | `run` |
| HOST / RAW_COMMAND | walk-stand（默认；不设 HOST/RAW_COMMAND） |
| WARM_START / WARM_MLP | alpha_walking / `submissions/r37_wheel_chain_champ/policy.mlp.json`（mv_d1c7ce1fb098，ckpt-44007424，K102） |
| reward | `configs/wheel/baseline.py` 逐字（w_rim=20, w_ang=8, w_metric=20, w_finish=5, w_time=0.5, fall_pen=6, w_smooth=0.05, w_y=20, y_free=0.05；无 SIGNED_PROGRESS、无 w_rim 改动） |
| ENV | start spawn, fall tilt45, end_on_finish True, act_rand False |
| learner / 超参 | MLX，INIT_STD=0.05，LR=1e-4 自适应（LR_FIXED=None），WARMUP_ITERS=30 |
| seed / 时长 | `--seed 1212`，`--minutes 60`（不追加），label `wheel-wbf1` |
| TS 选带 | seeds 100-115，every_s=50，select="best"，final=True |
| 提交 | **零提交**；过门后仍须 owner 再批准 |

## 3. 种子池与判据（先写死）

- **S3（初筛池）**：fresh seeds **416-447**（32）。fresh 按赛事隔离口径（agent.md P0：Wheel/Saucer 同号
  按赛事隔离）；实测全仓 wheel panel/experiment 最大 seed = 351，416-447 无 wheel 记录。
- **C3（确认池）**：fresh seeds **448-511**（64），仅 S3 过门后访问。
- **参照**：5.08 冠军现役提交件原样（`experiments/wheel-raw-feed-2026-12-24/base/submission.json`，
  程序 `wheel-run.json`，wz=0 无 feed），同池同 CLI（隔离 `DUCKBENCH_HOME` + `DUCKBENCH_NO_UPLOAD=1`）配对。
- **候选选择**：仅用 kit 在 TS 100-115 按 select="best" 导出的 `submissions/wheel-wbf1`；禁止在 S3/C3 择优。
- **有效性（先写死）**：`status.json` state=done 且 `submission.json` train.stopped=="minutes" 且
  train.train_s ≥ 3300（≥55 min）且导出 pin != `mv_d1c7ce1fb098`。不满足 → 无效，不评。
- **S3 门（同 r37 G2 / W-RF 口径）**：32 配对（候选−参照，DNF=15 s），`mean Δ ≤ −0.084 s` 且
  paired-t 95% CI upper < 0。best-16-of-32 并报。
- **C3 腿**：64 配对 `mean Δ < 0`（方向门），披露 t-CI / bootstrap CI / DNF。
- **机制读数（S3）**：Python env 回放（step-1 capture 口径）候选（feed 程序）与冠军（base 程序）同池重测
  稳态 θ（2 s→完赛）与 rim；报告差值，不与 8-39 旧数直接相减。机制与成绩分开裁决。
- **任何一条不过** → 记 FAIL/阴性，不提交，不追加池。

## 4. 预设停止 / 否决条件

- 训练崩溃或未跑满 ≥55 min → 无效，不评估（可另写 errata 重跑）。
- 导出权重 = 冠军权重（pin 不变）→ 无效。
- 若 S3 候选平均更慢或 DNF 显著增多 → FAIL，关；不开 C3。
- 不修改任何已登记文件字节；KB 用 register 脚本追加，validate errors 保持 20 基线。
