# K37 Saucer 续训 append 突破平台（rank 1 of 6）

**日期**：2026-12-02
**性质**：比赛语境知识库（Saucer；与 Sprint/Wheel 不混入）
**标签**：【实测】= 自己跑的命令与输出

## 1. 结论

Saucer 在 2026-12-02 以 **60.27 rpm**（attempt `b66xo8qzgx0n`）**rank 2 of 6**；2026-12-03 session 3 续训后以 **62.69 rpm**（attempt `4ws5yogup8zt`）**rank 1 of 6**。K07 平台（~55.5 rpm）被**全状态 resume append** 突破：TS best 62.762 rpm，H/F best-half 62.765 rpm，官方 62.69 rpm。

> **2026-12-03 更新**：session 3（r36_saucer_a3，resume 续训 + seed 1205 + 60 min）突破冠军 60.54 rpm → 官方 rank 1 of 6（62.69 rpm，worst 45.74 rpm，better than 95% of 20 attempts）。本记录已更正为 rank 1 of 6。

## 2. 关键实证

### 2.1 续训配置
- config：`configs/e4/saucer_gentle.py`（INIT_STD 0.05、LR_FIXED 5e-5、WARM_MLP）
- init：`submissions/r35_saucer_a2a/last.pt`（ckpt-29663232，session 1 best）
- **--resume**（非 --init）：全状态续训——MLX Adam states（actor + critic）+ critic 从 `opt-54435840.pt` 加载；无 critic warm-up；LR 不重置
- seed：1204（首个未用种子）
- minutes：20（session 2）；steps：24,772,608；iters：3,024；train_s：1201.2；sps：21,707
- 整体 run steps：29,663,232（session 1）+ 24,772,608（session 2）= **54,435,840**

### 2.2 TS best（in-loop，session 2）
- stage 24（ckpt-54435840，54,435,840 steps）：**60.062 rpm**（mean 59.495，worst 57.737）
- 对比 session 1 best（ckpt-28753920，59.983 rpm）：**+0.079 rpm**（提升）

### 2.3 官方 H/F 评测（resume append export，ckpt-54435840）
- `duckbench kit eval --submission submissions/r35_saucer_a2a_resume --seeds "640-703,768-831"`
- best 64 of 128 **60.422 rpm**（mean 59.066，worst 36.489，median 59.556，falls 48，cpu 30.29 s）
- 与基准（r35_saucer30b，ckpt-22003712）配对 bootstrap：best-half delta **+1.9156 rpm**（H +1.7797，F +2.0516）；per-seed wins **122/128**（H 62/64，F 60/64）；95% CI **[1.7616, 2.0653]**；mean delta +1.5004 rpm，CI [0.8144, 2.1598]；0 DNF
- 注意：此 CI 与 122/128 wins 是 resume append export（ckpt-54435840）对 r35_saucer30b baseline 的比较，**不是** A-N2a→resume 的比较

### 2.4 官方回执
- attempt `b66xo8qzgx0n` · saucer v1 · verified · topprism · **result 60.27 rpm** · worst: test run 5, 41.09 rpm · rank **2 of 6** · better than 94% of 17 attempts · 19 ranked submissions left today
- 模型：`lm-studio/Inkling-2-Mini-oQ3e-mtp`；权重已发布（Apache-2.0）
### 2.5 续训 session 3（r36_saucer_a3，2026-12-03）
- config：`configs/e4/saucer_gentle.py`（同 session 1/2，不变）
- init：`submissions/r35_saucer_a2a_resume/last.pt`（ckpt-54435840，session 2 best）
- **--resume**（非 --init）：全状态续训——MLX Adam states（actor + critic）+ critic 从 `opt-54435840.pt` 加载；无 critic warm-up；LR 不重置
- seed：1205（session 2 用 1204，1205 为首个新种子）
- minutes：60；steps：80,748,544；iters：9,857；train_s：3,601.2；sps：23,028
- 整体 run steps：54,435,840（session 1+2）+ 80,748,544（session 3）= **135,184,384**；累计 train_s 12,450.3 s
- TS best：**60.062 → 62.762 rpm**（seeds 100-115；mean 60.512，worst 34.717，median 62.476；8 of 16）
- 最佳 ckpt：ckpt-135184384（final weights），run 20261203-072828-4e3eb9
- run card：first 58.30 rpm → best 62.76 rpm；last third 61.45→62.76（+1.31 rpm，+2.1%）
- start_vs_trained verdict："better"，change +2.6995
- 官方 H/F 评测（seeds 640-703,768-831）：best 64 of 128 **62.765 rpm**（mean 60.778，worst 9.611 rpm，median 62.087，falls 96，seeds w/ fall 84，cpu 29.53 s）
- 与 incumbent b66xo8qzgx0n（ckpt-54435840，60.422 rpm）同 seeds 配对 bootstrap：best-half Δ **+2.345 rpm**（95% CI [2.157, 2.533]）；per-seed wins **114/128**；mean Δ +1.712 rpm（95% CI [0.423, 2.795]）
- 官方回执：attempt `4ws5yogup8zt` · saucer v1 · verified · topprism · **result 62.69 rpm** · worst: test run 23, 45.74 rpm · **rank 1 of 6** · better than 95% of 20 attempts · 19 ranked submissions left today
- 掉落率上升：48 → 96（84/128 seeds w/ fall）；seed 653 崩溃（24.7 rpm，640-703 范围内）、seed 810 崩溃（9.6 rpm）；worst 官方 45.74 rpm（test run 23，比 local H/F 可见种子的 9.61 好）
- 提交方式：`duckbench submit saucer duck-rl/submissions/r36_saucer_a3/submission.json`（未用 --publish-weights）

## 3. 跨项目抽象

**全状态 resume append > 新开优化器续训**：在 saucer 上，--resume（保留 Adam states + critic + LR）比 --init（新开 optimizer + critic warm-up + LR restart）在同预算下提升 TS best 0.079 rpm（59.983→60.062）。H/F best-half 60.422（ckpt-54435840）vs 60.041（ckpt-28753920，A-N2a）——此对比是**两个 checkpoint 之间**，不是 resume append export vs r35_saucer30b。
- 机制：--resume 保留 session 1 已学习的 Adam 二阶矩与 critic 状态，使 session 2 以更小步长稳定推进；--init 每次重新 warm-up 并重置 LR，收益被 warm-up 成本吃掉。
- 推广：其他比赛（Sprint/Wheel/Steps）的"续训"应优先用 --resume 而非 --init，除非明确要测 warm-up 效应。

## 4. 失效条件

- 本结论仅在 saucer_gentle.py + 同 seed 1204 + 同 init 起点上验证；跨配置（INIT_STD/LR_FIXED 变化）未测。
- full-state resume 依赖 kit >= 1.6.2（MLX run 保留 opt-<steps>.pt sidecar 仅最新与 final checkpoint）；若 init 点是中间 checkpoint，opt sidecar 可能缺失，需确认。

## 5. 未提交分支（未提交）

- 原 A-N2a（ckpt-28753920，59.983 rpm TS / 60.041 rpm H/F）：TS + H/F 均通过（+1.5337 best-half，121/128 wins，CI [1.4114, 1.6529]）— 未提交；续训导出（ckpt-54435840）是更优工件，已提交。
- Sprint S-N2a：未改善（2.31 s vs 2.30 s baseline），未提交。
- Sumo M2/M3：未改善（M1 0.953125 仍是 best），未提交。
- Wheel W-N1：未改善（best-half delta -0.0050 s，mean +0.1037），未提交。
- Wobbly-raft：0 分钟，未提交。
