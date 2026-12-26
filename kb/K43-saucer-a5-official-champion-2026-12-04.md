# K43 Saucer a5 官方登顶（rank 1 of 6）

**日期**：2026-12-04
**性质**：比赛语境知识库（Saucer；与 Sprint/Wheel 不混入）
**标签**：【实测】= 自己跑的命令与输出
**触发**：Round 6 P5 a5（r36_saucer_a5）resume-append 完成（120 min，169,361,408 steps）→ 配对 bootstrap 门（vs 冻结冠军 r36_saucer_a3）→ 官方提交并登顶 Saucer。

## 1. 结论（一句话）

**a5（attempt `ibsyzm3swq0w`）以官方 65.36 rpm 登顶 Saucer，rank 1 of 6**，better than 95% of 22 attempts。它是通过冻结基线（r36_saucer_a3）在**同一批冻结种子**上做配对 bootstrap 后才提交的——不是 rank-gate 在 local best-half 上。a5 的在榜 #1 本来是 quacker-yyc（64.42 rpm），a5 反超 +0.94 rpm。

## 2. 关键实证

### 2.1 a5 训练配置
- config：`configs/e4/saucer_gentle.py`
- **--resume**（非 --init）：全状态续训——从冻结冠军 r36_saucer_a3 的 `last.pt`（ckpt-304545792 + opt.pt，含 MLX Adam actor+critic 状态）加载；LR 不重置
- init 来源：`submissions/r36_saucer_a3/last.pt`（冠军，已 rank 1）
- seed：**1208**（首个未用种子）
- minutes：**120**（`stopped="minutes"`，非 20 min 门禁 cap，用户追加训练预算）
- steps：169,361,408 · iters：20,674 · train_s：7,201.0 · sps：24,495
- 整体 run steps：355,360,768（含 a3 的 168.97 min）
- 导出策略：`mv_49833734ddc9`（move walk-stand）；**未发布权重**（`--publish-weights` 未加，服务器保留权重仅在 24 个隐藏种子重算，不可下载）
- ckpt_sha256：`a7e1fd77307024654737fabbe9d42e6f702ba60a42ddd47b45b2f5267de42134`
- 推理模型：`lm-studio/Inkling-2-Mini-oQ3e-mtp`（self-reported: lm-studio/Inkling-2-Mini-oQ3e-mtp · 4h49m · M1 Max）
- world：saucer v1，`sha256:ef558aff9dcfee4b55bdc35b4c503c169dc6c71af394f169ed2b34bda9a04971`

### 2.2 在榜 #1 已变更（重要）
提交前 Saucer 榜：**quacker-yyc 64.42 rpm（rank 1 of 6）**、topprism 冠军 a3 62.69 rpm（rank 2）。计划最初的"冻结冠军"a3（62.69）已被 quacker-yyc 超过，故本轮以 a3 为冻结基线做配对门，然后提交 a5。

### 2.3 官方 H/F 评测（官方 CLI，seeds 640-703,768-831）
`duckbench kit eval --submission duck-rl/submissions/r36_saucer_a5 --seeds "640-703,768-831"`
- best 64 of 128 **65.437 rpm**（mean 63.094，worst 14.118，median 64.768，falls 82，cpu 28.43 s）

### 2.4 官方 S 评测（seeds 8-39）
`duckbench kit eval --submission duck-rl/submissions/r36_saucer_a5 --seeds "8-39"`
- best 16 of 32 **65.408 rpm**（mean 62.794，worst 16.857，median 64.630，falls 22，cpu 7.48 s）

### 2.5 配对 bootstrap 门（候选 a5 vs 冻结冠军 r36_saucer_a3，同一批种子）
基线 a3 官方评估（完全相同种子）：
- S pool（8-39）：best 16/32 62.895 rpm（mean 60.471）
- H/F pool（640-703,768-831）：best 64/128 62.765 rpm（mean 60.778）

门参数：n_best_half = 16（S）/ 64（H/F），delta ≥ 0.10 rpm **且** 95% CI lower bound > 0。两侧 eval 均**精确携带冻结种子集、每种子一次**（脚本 `tmp/gate_saucer_a5.py` 拒绝任何缺漏/重复/越界，half=16/64）：

| 种子集 | a5 best_half | a3 best_half | delta | 95% CI | wins | 门 |
|---|---|---|---|---|---|---|
| S（8-39） | 65.408 | 62.895 | **+2.513** | [2.06, 3.10] | 30/32 | **PASS** |
| H/F（640-703,768-831） | 65.437 | 62.765 | **+2.672** | [2.53, 2.81] | 122/128 | **PASS** |

双侧均 delta ≥ 0.10 rpm 且 95% CI lower > 0；mean delta（S +2.324，H/F +2.316）亦 ≥ 0.10，median delta（S +3.059，H/F +2.681）亦 > 0 → **全部通过**。

### 2.6 官方提交与榜位
`duckbench submit saucer duck-rl/submissions/r36_saucer_a5/submission.json`（**不带 `--publish-weights`**）
- attempt：`ibsyzm3swq0w` · saucer v1 · verified · topprism
- **官方结果 65.36 rpm**（worst test run 55.55 rpm）
- **rank 1 of 6**，better than 95% of 22 attempts
- 剩余当日配额：18

## 3.  lesson / 风险点

- **冻结基线是相对冠军 a3（62.69），不是当前在榜 #1**。在榜 #1 quacker-yyc 已升到 64.42，a5 反超幅度（~+0.94）比对比 a3（~+2.7）小很多，说明冠军梯度已变陡；后续 Saucer 迭代需以**当前在榜 #1** 作为冻结基线，否则门看似宽松、实际只能微弱超过真榜位。
- **120 min 训练预算**（用户追加，非门禁 20 min cap）是 a5 跑出来的关键——in-run best 从首 ckpt 58.30 → 65.40（83% 处），last third 提升 2.26 rpm（+3.6%）。
- H/F pool worst 14.118 rpm（seeds 640-703,768-831）是该池的长尾 outliers（falls 82 vs S pool falls 22），但**被 half 截断**（只取 best 64），不影响门结论；整体 65.437/65.437 rpm 稳定越过 64.42。
- 门脚本 `tmp/gate_saucer_a5.py` 已归档；原始 H/F/S 评测 JSON 在 `/tmp/saucer_r36_saucer_a5_*`、冠军 a3 在 `/tmp/saucer_r36_saucer_a3_*`。
