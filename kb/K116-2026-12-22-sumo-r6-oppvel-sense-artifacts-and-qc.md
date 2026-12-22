# K116 · Sumo R6 产物补记：opp_vel sense 训练线与 ba60-sense 候选（2026-12-22）

> 来源：`duck-rl/sense-oppvel/`（label_opp_vel05.py、5 个 duck-sense、diag_corr.py、diag_ext_holdout.py）、
> `duck-rl/submissions/sumo-ba60-sense/`（gitignore 目录，身份哈希下表）、
> `experiments/sumo-2026-12-21-r6/screens/prereg_ba60sense.md`。
> 边界：组装于 2026-12-21 21:58（K113 写就后、线程被 brood 切走前），**组装后未评测**直至 12-22；
> 本节点记录产物与质检，判定见 K117。

## 0. 结论（三句话）

1. **产物**：`opp_vel05` sense（对手未来 0.5 s 平均线速度，body+cam+prev 输入）+ 4 个变体
   （opp_vel/opp_vel_h/opp_vel05_h64/opp_vel05_emb1）；`sumo-ba60-sense` 候选 = ba60 原权重
   `mv_3e3da6044667` + opp_vel05 绑定 + program 的 `ob`/`od`/`outward` 改用外推位置。
2. **单一概念 delta**：`opx = ox + sense_opp_vel_opp_vx * min(fresh, 0.8)`（opy 同）→ `ob`/`od`
   → `outward`（push 门）。nodes/start/meta 与 ba60 逐字节相同（`felt` 内联，语义等价）。
3. **质检先验**：信号真实但弱——组内 holdout lift 仅 +6%/+2.4%（vx/vy over 零基线），外部 holdout
   （seeds 200-201，训练区间外）+13.4%/+9.8%；外推位移误差 ~0.07 m 与 push 门 0.03 m 余量同量级。

## 1. 身份哈希（sha256 前 16）

| 文件 | sha16 |
|---|---|
| `submissions/sumo-ba60-sense/submission.json` | `4ca41a322e257056` |
| `submissions/sumo-ba60-sense/program.json` | `f6e76ccf0ad7f88d` |
| `senses/opp_vel05.sense.json` | `73884863bad99331` |
| `senses/opp_vel05.sense.bin` | `a854144dd5c94f7f` |
| `policy.mlp.json`（= ba60 权重） | `5aa032007522c5a2`（pin mv_3e3da6044667） |
| `duck-rl/sense-oppvel/opp_vel05.sense.json` | 同上（副本） |

（`duck-rl/submissions/` 按 .gitignore 惯例不入库；本表即该候选的引用身份。）

## 2. 训练数据与统计边界（披露）

- `train_a`：seeds **924-987**（15014 行）；`train_b`：**988-1019**（6878 行）；全部 vs house:medium。
- 标签：对手 t+0.5 s 平均线速度（world.jsonl `other0_x/y` 有限差分；sense 只见 current+prev 0.1 s
  ⇒ 真预测目标）。
- 训练区间与 R6 rawfix/eg1/league1 等**已消费屏池重叠**（采集发生在其消费之后，不影响那些已冻结判定）；
  **判定池 1116-1147 与训练数据不相交**（台账核验 2026-12-22，此前无任何实验触碰 1116+）。
- sense 未在 camper/hard 对手数据上训练；跨对手迁移本身是被测内容。

## 3. 质检（跑判定池前完成）

| 评测 | 行数 | vx corr / sign / mae / lift | vy corr / sign / mae / lift |
|---|---|---|---|
| 组内 holdout（`diag_corr.py`，seed 级 split 20%） | 2014 | +0.331 / 0.619 / 0.0746 / **+6.0%** | +0.301 / 0.601 / 0.0694 / +2.4% |
| 外部 holdout（`diag_ext_holdout.py`，seeds 200-201） | 189 | +0.393 / 0.735 / 0.0845 / **+13.4%** | +0.411 / 0.619 / 0.0863 / +9.8% |
| （零基线 = 预测 0：组内 0.0794/0.0710；外部 0.0975/0.0956） | | | |

- 解读：MAE lift 一位数百分比量级；`min(fresh,0.8)` 放大后位移噪声 ~0.07 m ≈ 2× 门余量 0.03 m。
- 干跑：practice seeds 0-7 vs camper 16 episodes W7-L7-D2 无崩溃，sense 绑定生效（practice 池复用惯例）。
- 工具补记：`diag_ext_holdout.py` 为本次新增（外部 holdout 需要训练区间外种子，复用 ref.py 推理链）。

## 4. 大文件处置（2026-12-22 追记）

- `sense-oppvel/*/picture.f32`（ray-palette 调色板张量）共 4 件 54-118M（合计 ~172M）：
  **train_a 118M `8742163b6abf39b1`、train_b 54M `44889c51ad228f14`、probe 1.5M `d62bdc655dba5af5`、
  qc_ext 3.2M `3bb4ee7f0937726a`**。opp_vel05 输入仅 body+cam（`picture` 非模型输入），
  已 `git rm --cached` 退出现在树 + `.gitignore` 规则防再入；**sha256 以本节为准**。
  注意：blob 仍在 git 历史（commit 199b76d），克隆体积不变；要真正瘦身需 history rewrite，**须 owner 单独决定**。
- `body/cam .f32`（<5M 合计）保留入库。
