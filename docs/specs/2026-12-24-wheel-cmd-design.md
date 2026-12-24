# Wheel L2 设计（冠军暖启 + wz feed + 训练期命令分布）

2026-12-24。依据：`docs/specs/2026-12-24-wheel-next-lever-literature-synthesis.md` §4 杠杆排序
（L1 KS 锚已 FAIL 关闭：K123 S3 +0.2819 / K124 S4 +0.3737，两 seed 同配方 fresh 池均负）；
L2 为排序中的下一杠杆，**零代码改动**。

## 1. 假设（H-CMD）

W-B/KS 两轮的诊断一致：单点命令（vx 0.19）下冠军暖启微调在 fresh 池脆（文献综合 §2.4 Cassie
结论：单点命令训练的策略在分布外脆弱）。把训练期命令分布扩到 vx ∈ {0.10, 0.19}（每 episode
等概率抽签，eval 固定 0.19 不变），能抬稳态平衡角盆地（机制 θ > 23.4°）并在 fresh 池超过冠军。

## 2. 机制落点（kit 已支持，零代码）

- `CMD_SCHEDULE = {"mode": "episode", "values": [0.10, 0.19]}`（`duck_rl/env.py` reset 抽签
  `rng.choice(vals)`，step 循环逐 tick `ctrl.vx = self._cmd`；与 program feed 正交：feed 先 tick，
  cmd 覆盖 vx，两者同落 `ctrl.command()`）。
- eval（train=False）固定 `vals[-1]=0.19` = 官方程序 run 节点 params.vx——**评测分布不变**，
  只有训练分布移动。episode 结束打印 exposure 统计（`[cmd] episode done ... exposure=...`）作
  训练期覆盖证据。
- 先例：`configs/t2p/c1.py:18` 同 shape。

## 3. 臂身份与配方（与 wheel_wbf.py 唯一差异 = CMD_SCHEDULE）

| 项 | 值 |
|---|---|
| config | `duck-rl/configs/wheel/wheel_cmd.py`（wheel_wbf.py 逐字 + CMD_SCHEDULE） |
| program | `duck-rl/programs/wheel-run-wzfeed.json`（不变） |
| 暖启 | `submissions/r37_wheel_chain_champ/policy.mlp.json`（mv_d1c7ce1fb098，5.08 冠军） |
| 训练 | `--seed 1214 --minutes 60 --learner mlx`，INIT_STD 0.05，LR 1e-4 自适应，WARMUP_ITERS 30 |
| reward | baseline 逐字（无改动） |
| TS 选带 | 100-115，every_s=50，select=best，final=True |
| smoke | 2 min，seed 1214，验证 `WARM_MLP -> mv_d1c7ce1fb098`、feed 存在、exposure 打印 |

## 4. 池与门（顺序纪律；判据发射前冻结，详见 PREREG）

- **S5 初筛池**：fresh seeds **608-639**（32）。wheel 命名空间已消费 ≤351、S3 416-447（W-B）、
  S4 512-543（L1）；C3 448-511、C4 544-607 随 W-B/L1 关线封存，不复用。
- **C5 确认池**：fresh seeds **704-767**（64），仅 S5 过门后访问；与 sprint H6 640-703 数字完全
  错开，避免跨赛事同号混淆。
- 参照：5.08 冠军现役提交件（`experiments/wheel-raw-feed-2026-12-24/base/submission.json`，
  `wheel-run.json`，wz=0 无 feed）同池同官方 CLI 重跑配对（隔离 `DUCKBENCH_HOME` + `NO_UPLOAD=1`）。
- **S5 门**：32 配对（候选−参照，DNF=15 s），mean Δ ≤ −0.084 s 且 paired-t 95% CI upper < 0。
- **机制杀伤判据（杠杆级停线规则，综合 §4）**：S5 同池 Python 回放稳态 θ 未高于冠军 23.4°
  → 盆地未抬 → 记阴性并停线（无论门是否偶然过，均不进 C5、不提交）。
- 预算：smoke 2 min + 单臂 60 min；不追加。

## 5. 诚实边界

单 seed 单臂；CI 宽（前两轮 ±0.6-0.9 s）；阴性不完全排除小幅真实收益。命令分布课程与 wz feed
同时在场（继承 W-B 配方），归因只对「+命令分布」这一单变量成立。
