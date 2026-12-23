# Wheel W-B（5.08 冠军暖启 + 训练期 wz 航向保持 feed）— 设计

日期：2026-12-24　状态：**待批准**（未执行任何训练）
上游：K102（graft 零训练失败 5.159→5.326，明确留下「feed 在训练期就带」未测缺口）；W-RF 双臂阴性（K122）；
step 1 机制读数（冠军稳态 θ 23.4°，差距需 +5–6°）；用户选定方案 B。

## 1. 意图与为什么

回答单一问题：**把 K102 的 wz 航向保持 feed 放进训练期（而非事后贴到 wz=0 训练的权重上），
能否让 5.08 冠军的步态适应 feed 并提速 ≥ 0.084 s？**

为什么是它：
- 奖励重加权路线（K09/K33b/K38/K41/K75/K102/signed5）全部失败或退化。
- W-RF 新命令空间（raw host + body 相位 feed）双臂 FAIL：stock 起步 60 min 稳态 θ 19.2° < 23.4°；
  walk-stand 权重进 raw host 是 OOD（0.34 s 跌倒）。
- K102 的零训练 graft 失败原因明确是 OOD（冠军训练时 wz=0）；「训练期带 feed」是该假设的
  未测对照，改动最小、单变量最干净。

## 2. 目标 / 非目标 / 反目标

**目标**
1. 从 5.08 冠军权重（`mv_d1c7ce1fb098`）做 60 min 满剂量训练：walk-stand host、baseline reward 逐字、
   程序只在 `run` 节点加 `set launch_heading` + `feed wz`（与 K102 treatment 程序逐字相同）。
2. 在全新未用初筛池 S3（seeds 416-447，32）用官方 CLI 与冠军同池配对；过门则开确认池 C3（448-511，64）。
3. 机制读数：候选稳态 θ / rim（Python env，同 step-1 口径）。

**非目标**
- 不碰奖励、不碰 host（保持 walk-stand）、不加 body_0..4 feed、不调 LR/INIT_STD。
- 不提交（过门后仍需 owner 再批准）。
- 不重开 W-RF，不消费 C（352-415，W-RF 保留未开池，不用它）。

**反目标（技术上成立也算失败）**
- 训练未跑满 ≥55 min 或选带/池与历史重叠。
- 用 S3/C3 择优检查点（只能用 kit 在 TS 100-115 的 select=best 导出）。
- 把机制读数与成绩混判。

## 3. 约束

| 项 | 值 | 来源 |
|---|---|---|
| 挑战 | wheel v2 | 现役 |
| 起点 | `submissions/r37_wheel_chain_champ/policy.mlp.json`（mv_d1c7ce1fb098，ckpt-44007424） | K102 |
| host | walk-stand（默认；不设 HOST/RAW_COMMAND） | 单变量 |
| program | `programs/wheel-run-wzfeed.json`：duck-program/2，run 节点 `params vx 0.19` + `set launch_heading=heading` + `feed wz=clamp(1.5*wrap(launch_heading-heading),-0.45,0.45)` + fallen→recover→run | K102 treatment 逐字 |
| config | `configs/wheel/wheel_wbf.py`：WARM_MLP=冠军路径，INIT_STD=0.05, LR=1e-4 自适应, WARMUP_ITERS=30, reward=baseline 逐字 | signed5 同暖启配方 |
| 剂量 / seed | `--seed 1212`，`--minutes 60`，MLX，不追加 | 预注册 |
| TS 选带 | seeds 100-115，every_s=50，select=best，final=True | kit 默认 |
| 预算 | 60 min 训练 + 评测 ~1 min | budget.json limit=null |

## 4. 判据（先写死，PREREG.md 冻结）

- **S3 初筛池**：fresh seeds **416-447**（32）。「fresh」按赛事隔离口径（`agent.md` P0：Wheel/Saucer 同号按赛事隔离，登记前核对本赛事未用过）：全仓 wheel panel/experiment 实测最大 351（351 以后无 wheel 记录）；别赛事用过同号不影响 wheel，但 PREREG 里会写明本检查。
- **C3 确认池**：fresh seeds **448-511**（64），仅 S3 过门后访问。
- **参照**：5.08 冠军 `mv_d1c7ce1fb098` **按现役提交件原样**（`experiments/wheel-raw-feed-2026-12-24/base/submission.json`，程序 `wheel-run.json`、wz=0、无 feed）同池同 CLI（隔离 `DUCKBENCH_HOME` + `DUCKBENCH_NO_UPLOAD=1`）重跑配对。参照程序不加 feed——门问的是「训练后带 feed 的 move 能否胜过现役 5.08 榜面工件」。K102 的零训练 graft 对照只作机制解释，不进主门。
- **S3 门**（同 W-RF/r37 G2 口径）：32 配对（候选−参照，DNF=15 s），`mean Δ ≤ −0.084 s` 且 paired-t 95% CI upper < 0。
- **C3 腿**：64 配对 `mean Δ < 0`（方向门），并披露 CI / DNF。
- **机制读数（S3）**：稳态 θ（2 s→完赛）、rim；报告相对冠军 23.4°/0.652 的变化，与成绩分开裁决。

## 5. 备选与取舍

| 方案 | 取舍 | 结论 |
|---|---|---|
| **B（本轮）** | 60 min 单臂，改动=程序 feed，暖启冠军；风险：wz 扰动可能小幅退化（K102 graft −0.17 s，signed5 也是从冠军出发微退化） | **选** |
| A（续训 arm A raw+feed） | 需先确认 19.2° 盆地能否继续爬升；成本 90–120 min | 否：盆地已低于现役 4°，上限未知 |
| C（raw host 平地预训两阶段） | 最干净但两段训练、成本高、需新设计 | 否：本轮先测最小改动缺口 |

## 6. 风险与停止条件

- **有效性规则（先写死，数值）**：有效 iff `status.json` state=done 且 `submission.json` train `stopped=="minutes"` 且 `train_s ≥ 3300`（≥55 min）且导出 pin `!= mv_d1c7ce1fb098`（权重至少改变）。不满足 → 无效，不评（另写 errata 重跑）。
- 训练崩溃 / 未满 ≥55 min → 无效，不评估（可另写 errata 重跑）。
- 导出权重 = 冠军权重（未学到，pin 等于 `mv_d1c7ce1fb098`）→ 无效。
- S3 FAIL → 记阴性、关线、不追加池、不提交。
- **机制参照同池重测**：冠军在 S3 上用 base 程序（`configs/wheel/baseline.py`）跑同一 `mechanism_capture.py`，与候选（feed 程序）同池比较 θ/rim；不与 8-39 旧数直接相减。
- 不写 KB 之外的任何新产物到已登记文件；新 K 条目用 register 脚本追加 JSONL，validate errors 保持 20 基线。
