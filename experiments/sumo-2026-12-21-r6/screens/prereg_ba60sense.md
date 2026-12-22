# 预注册：sumo-ba60sense fresh 屏（池 1116-1147，冻结于跑池前 2026-12-22）

## 候选与身份

- **候选**：`duck-rl/submissions/sumo-ba60-sense/`（2026-12-21 21:58 组装，gitignore 目录，身份哈希见 K116）
  - policy 权重 = ba60 原权重 `mv_3e3da6044667`（逐字节未动，`policy.mlp.json` sha16 `5aa032007522c5a2`）
  - sense = `opp_vel05`（sha16 json `73884863bad99331` / bin `a854144dd5c94f7f`），绑定 `"as": "opp_vel"`
  - program sha16 `f6e76ccf0ad7f88d`；submission sha16 `4ca41a322e257056`
- **对照**：`duck-rl/submissions/sumo-ba60/`（ba60，同池重跑）

## 单一概念 delta（已逐项核对）

`ob`/`od` 的输入从最后目测位置 `ox`/`oy` 改为速度外推位置 `opx = ox + sense_opp_vel_opp_vx * min(fresh, 0.8)`（`opy` 同）；
`outward = od > cd + 0.03 and …`（push 进出门）随之使用外推位置。nodes/start/meta 与 ba60 逐字节相同
（`felt` 内联进 `ox`/`oy`，语义等价的书写改动）。权重、对手、奖励零改动。

## 质检先验（跑池前记录，不作通过依据）

- 训练数据：`sense-oppvel/train_a`（seeds 924-987）+ `train_b`（988-1019），全 vs house:medium；标签 = 对手
  未来 0.5 s 平均线速度（world.jsonl `other0_x/y` 有限差分）。
- 组内 holdout（`diag_corr.py`，seed 级 split，20% units held out，2014 行）：vx corr +0.331 / sign 0.619 /
  mae 0.0746（零基线 0.0794，**lift +6%**）；vy corr +0.301 / sign 0.601 / mae 0.0694（零基线 0.0710，lift +2.4%）。
- **外部 holdout**（`diag_ext_holdout.py`，seeds 200-201，完全在训练区间 924-1019 之外，189 行）：
  vx corr +0.393 / sign 0.735 / mae 0.0845（零基线 0.0975，**lift +13.4%**）；vy corr +0.411 / sign 0.619 /
  mae 0.0863（零基线 0.0956，lift +9.8%）。
- 解读：预测信号真实但弱；外推位移误差 ~0.07 m 与 `outward` 门 0.03 m 余量同量级——sense 项在高 fresh
  时可主导门翻转。先验方向不确定，屏决。
- 干跑：practice seeds 0-7 vs camper 16 episodes W7-L7-D2 无崩溃，sense 绑定生效。

## 池与判据（冻结）

- **判定池**：fresh **1116-1147**（32 seeds × 2 sides = 64 rounds/panel/候选），panels：camper（`camper.json`）
  + house:hard。与候选全部训练数据（924-1019）**不相交**；与 R6 所有已消费判定池不相交；此前无任何实验
  触碰 1116+（台账核验 2026-12-22）。
- 统计口径：`screen_r6_promote.paired_bootstrap`（K110 口径：seed 级 bootstrap 10k，固定 rng），
  candidate 为 a 侧。
- **通过（单次检验，无多重性）**：camper Δ > 0 且 P(Δ>0) ≥ 0.95，且 hard Δ ≥ −0.03。
- **失败处置**：sense 绑定路线关闭；不追加池、不重跑（K113 §13c 纪律：第三池确认地位已被偷看污染）。
  记 K117，转其余主线。
- 通过 ≠ 提交授权：提交须另走 submission contract（先例 v13，K112 §14）；本预注册只覆盖屏判定。
- 结果落盘：`screens/results_ba60sense_1116_1147.json` + runs 原始 episodes（`DUCKBENCH_NO_UPLOAD=1`）。

## 披露

- sense 训练数据覆盖 924-1019（medium），与 R6 rawfix/eg1 等**屏池**重叠（那些池当时已消费，用于采集
  不用于本判定）；判定池 1116+ 与训练不相交——统计干净的关键论据。
- sense 只在 medium 对手数据上训练；camper/hard 面板的迁移本身就是被测内容之一。
- 训练/组装发生于 2026-12-21（K113 之后、brood r19/r20 期间线程切换前），组装后从未评测；本预注册写于
  2026-12-22，晚于组装——**组装不是判定**，判定池在预注册冻结后才消费。
