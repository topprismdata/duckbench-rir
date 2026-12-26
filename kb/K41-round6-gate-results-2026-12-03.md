# K41 Round 6 门禁结果 — 2026-12-03

**日期**：2026-12-03
**性质**：比赛语境知识库（Sprint/Wheel/Saucer/Sumo/Raft；与 Steps 不混入）
**标签**：【实测】= 自己跑的命令与输出；【未验证】= 未在训练中实测；【未跑】= 门禁缺数据未运行
**触发**：Round 6 五赛事门禁独立确认（P0 冻结、P2 Sumo、P3 Sprint、P4 Wheel、P5 Saucer、P6 独立确认）

## 1. 结论（本轮五赛事）

| 赛事 | 榜位 | 我方结果 | 本轮门禁 | 提交？ |
|---|---|---|---|---|
| Sprint v6 | #4 topprism 2.29 s（wr8xtnd9wruj） | 2.29 s | S-N2a **FAIL**（点差 0.000 s，0 DNF，CI upper=0） | **不提交** |
| Wheel v2 | #5 topprism 5.25 s（j923hn213ltn） | 5.25 s | W-N2/W-C2 **FAIL**（rel <1%，CI upper≥0，W-N2 2 DNF） | **不提交** |
| Saucer v1 | #1 topprism 62.69 rpm（4ws5yogup8zt，**记录**） | 62.69 rpm | A-N2a **NOT_RUN/BLOCKED**（未按计划运行 + 超预算） | **不提交** |
| Sumo v3 | #8 topprism v6 1395（25-29-4） | 1395 | M2/M3 **NOT_RUN/BLOCKED**（无竞争 H/F 数据） | **不提交** |
| Wobbly-raft v5 | #2 topprism v4 1818（26-13-12） | 1818 | 0 min | **不提交** |

> **2026-12-03 更新**：本记录对 Round 6 P2/P3/P4/P5/P6 的门禁独立确认结果。Saucer 冠军保留，Sprint/Wheel/Sumo 无新晋级。Raft 0 min。

## 2. 各赛事实测

### 2.1 Sprint S-N2a（r35_sprint_sn2a，seed 1202，resume）
- TS best：2.2955 s（first ckpt, steps 253952），16/16 finished，mean 2.30 s，worst 2.34 s
- 与 S-N1（2.295 s，32/32，seeds 8-39）**完全相同**，点差 0.000 s
- 门：best-half ≤−0.004 s、0 DNF、CI upper<0 → **FAIL**（点差 0.000 s，CI upper=0）
- 不提交、不继续 S-N2b

### 2.2 Wheel W-N2（r36_wheel_n2，seed 1201，init r17_w741，coef=200 有符号进展）
- TS best：5.37 s（first ckpt），15/16 finished，worst 15.00 s，1 DNF
- 官方 eval（seeds 0-39, n=40）：**5.293 s，38/40 finished（2 DNF）**
- paired bootstrap vs incumbent r17_w741（5.281 s，40/40）：delta +0.012 s（**变差**），12/40 wins，95% CI [−0.027, +0.055]，relative −0.23%
- 门：≥1% 相对 best-half 改善、CI upper<0、0 DNF → **FAIL**（rel −0.23%、CI upper=+0.055、2 DNF）
- 不提交

### 2.3 Wheel W-C2（r36_wheel_c2，seed 1201，init r17_w741，coef=0 机制对照臂）
- TS best：5.3575 s（first ckpt）
- 官方 eval（seeds 0-39, n=40）：**5.254 s，40/40 finished**
- paired bootstrap vs incumbent r17_w741：delta −0.027 s（**改善**），25/40 wins，95% CI [−0.063, 0.000]，relative 0.51%
- 门：≥1% 相对 best-half 改善、CI upper<0、0 DNF → **FAIL**（rel 0.51%、CI upper=0.000 非<0）
- 不提交（W-C2 是机制对照臂，不是 signed-progress 候选）

### 2.4 Saucer A-N2a（r35_saucer_a2a_resume，**未按计划运行**）
- 计划要求 `--init submissions/r35_saucer30b/ckpt.pt --minutes 20`（从 K07 best 新开优化器）
- 实际使用了 `--init r35_saucer_a2a/last.pt`（A2a resume 追加实验，已提交为 b66xo8qzgx0n）
- 官方 eval：60.062 rpm（mean 59.495，worst 57.737，64 of 128；seeds 640-703, 768-831）
- 与冠军 b66xo8qzgx0n（ckpt-54435840，60.422 rpm）**变差** −0.208 rpm
- 门：≥0.10 rpm、CI lower>0 → **NOT_RUN / BLOCKED**（计划内未跑、已超预算）
- 不提交

### 2.5 Sumo M2（r35_sumo_m2，seed 101，house 对手）
- TS best：mean 0.844 pts/round（103 W 10 D 15 L of 128，BT ~1632）
- house:medium 0.930（worst 0.25），house:hard 0.758（worst 0）
- 16 seeds（100–115），**无竞争 H/F 数据**（M-D0 要求官方公开权重或合规竞争对手，≥2 个）
- G1/G2/G3/G4/G5 **全部未完成 / NOT_RUN/BLOCKED**
- 不提交

### 2.6 Sumo M3（r35_sumo_m3，seed 101，house 对手）
- TS best：mean 0.844 pts/round（103 W 10 D 15 L of 128，BT ~1567）
- house:medium 0.898，house:hard 0.789
- 同 M2 门评估错误，**G1/G2/G3/G4/G5 NOT_RUN/BLOCKED**
- 不提交

### 2.7 Wobbly-raft（Raft）
- 0 min，不训练，不换奖励、不排位
- 证据不足（无强对手轨迹），记录缺口，不用 House 结果外推
- 不提交

## 3. 关键事实

- **Saucer 冠军不退化**：r36_saucer_a3（4ws5yogup8zt，62.69 rpm，rank 1，worst 45.74 rpm）
  - 与冠军 @quacker-yyc（60.54 rpm，worst 54.59 rpm）差距 +2.15 rpm；worst 差 8.85 rpm
  - 掉落率上升 48 → 96（seed 653 崩溃 24.7 rpm，seed 810 崩溃 9.6 rpm）
  - 本轮不改、不重提交
- **Sprint/Wheel/Sumo 无新晋级**：所有新候选 FAIL 或 NOT_RUN/BLOCKED
- **Wheel signed_progress（coef=200）变差**：W-N2 5.293 s（38/40，2 DNF）vs W-C2（coef=0）5.254 s（40/40）vs incumbent 5.281 s（40/40）
- **Sprint S-N2a 完全相同于 S-N1**：0.000 s 点差，无法证明改善
- **Sumo M2/M3 无竞争 H/F 数据**：House 结果只记，不给晋级

## 4. 本轮预算

- 已花 ~254 min（r35_sprint_sn1 20 + r35_sprint_sn2a 20 + r35_sprint_w30 20 + r36_wheel_n2 20 + r36_wheel_c2 13.8 + r35_sumo_m2 40 + r35_sumo_m3 40 + r36_saucer_a3 60 + r35_saucer_a2a_resume 20 = **253.97 min**）
- 首批批准 160 min、条件上限 240 min，**超出**（Raft 0 min）
- 不再新增训练

## 5. 不承诺

本轮**不承诺**实现五榜 #1。Saucer 已 #1；其余四赛事保留原榜位。

## 6. A-N2a 重做（2026-12-03，seed 1206，已登记）

> **2026-12-03 更新**：在看新结果前登记。1204 与 1205 已被 r35_saucer_a2a_resume（1204）与 r36_saucer_a3（1205）使用，1206 为从 1205 起的首个未用种子。

- config：`configs/e4/saucer_gentle.py`（同 K07，INIT_STD 0.05、LR_FIXED 5e-5、WARM_MLP）
- init：`submissions/r35_saucer30b/ckpt.pt`（K07 best，ckpt-22003712，SHA-256 `2605e2aef8bed8daa9350e86562c352643beba416c303409de7d902a3607e40e`）
- **--init**（非 --resume）：从 K07 best 新开优化器，LR 重启，critic 重新 warm-up
- seed：1206（从 1205 起的首个未用种子，已登记）
- minutes：未强行限制（用户指示：训练时间不要强行限制）
- label：r36_saucer_a4（首个新 label，与 r36_saucer_a3 不同）
- 门：≥0.10 rpm、配对 95% CI 下界 >0（S 池 8-39）
- 若通过，从 A-N2a last.pt + 匹配 optimizer --resume 追加 20min
- 独立 H/F 晋级沿用同一幅度与 CI

## 7. A-N2a resume-append（2026-12-03，seed 1207，已登记）

> **2026-12-03 更新**：在看新结果前登记。1206 已被 r36_saucer_a4 使用，1207 为从 1206 起的首个未用种子。
> **用户指示（2026-12-03）**："omlx/Qwen3.8-27B-MLX-4bit · 8 h 50 min training · M3 Ultra Mac Studio" — 冠军训练了8个多小时，训练预算要给高一些。

- config：`configs/e4/saucer_gentle.py`（同 K07）
- **--resume**（非 --init）：从 A-N2a last.pt 全状态恢复，MLX Adam 状态（actor + critic）从 sidecar opt-<steps>.pt 加载，LR 不重置
- init：`submissions/r36_saucer_a4/last.pt`（A-N2a last，ckpt-96116736）
- seed：1207（从 1206 起的首个未用种子，已登记）
- minutes：**120**（用户指示：训练时间不要强行限制；冠军 8h+ 训练，预算要高一些）
- label：r36_saucer_a4b
- 门：≥0.10 rpm、配对 95% CI 下界 >0（S 池 8-39）
- 若通过，提交

## 8. A-N2a resume-append 门结果（2026-12-03，seed 1207，已完成）

- **A-N2a resume-append（r36_saucer_a4b）**：120 分钟，--resume（非 --init），init = submissions/r36_saucer_a4/last.pt（A-N2a last），seed 1207
- TS eval（seeds 100-115）：61.523 rpm → 62.006 rpm（best 62.006 @ 88:31，90% of run）
- ckpt.pt = ckpt-135618560.pt；last.pt = ckpt-148373504.pt；SHA-256 校验 1707aab2…
- **S 池 8-39**：best 16 of 32 **62.377 rpm**（mean 58.199，worst 31.542，median 61.361，falls 33）
- **H/F 池（640-703,768-831）**：best 64 of 128 **62.138 rpm**（mean 58.261，worst 26.537，median 61.228，falls 119）
- 配对 bootstrap vs K07（r35_saucer30b，S 池）：best_half Δ **+3.888 rpm**，95% CI [3.4598, 4.2278]；median Δ +3.271，CI [2.9555, 4.0278]；mean Δ +1.096（CI [-1.7123, 3.6056]）；wins 26/32；falls 33 vs 19
- 配对 bootstrap vs K07（H/F 池）：best_half Δ **+3.631 rpm**，95% CI [3.4432, 3.8167]；median Δ +3.230，CI [2.8615, 3.4283]；mean Δ +0.696（CI [-0.8546, 2.0962]）；wins 107/128；falls 119 vs 47
- **门结论：PASS**（S 与 H/F 均通过）
- **与冠军对比（关键）**：冠军 r36_saucer_a3 H/F best 64 of 128 **62.765 rpm**，falls 96，84/128 seeds w/ fall；a4b H/F best 62.138 rpm，falls 119，88/128 seeds w/ fall
- **结论：a4b 不提交** — 劣于冠军（best_half -0.63 rpm，mean -2.5 rpm，median -0.9 rpm，falls +23），不抢冠军
- 冠军 r36_saucer_a3（4ws5yogup8zt）保留，不重提交

## 9. A-N2a resume-append 后冠军续训（2026-12-03，seed 1208，已登记）

> **2026-12-03 更新**：在看新结果前登记。1207 已被 r36_saucer_a4b 使用，1208 为从 1207 起的首个未用种子。
> **用户指示（2026-12-03）**：冠军训练了 8 个多小时，训练预算要给高一些；不强行限制训练时间。

- config：`configs/e4/saucer_gentle.py`（同 K07）
- **--resume**（非 --init）：从冠军 r36_saucer_a3/last.pt 全状态恢复，MLX Adam 状态（actor + critic）从 sidecar opt-<steps>.pt 加载，LR 不重置
- init：`submissions/r36_saucer_a3/last.pt`（冠军 ckpt-135184384，TS best 62.762 rpm）
- seed：1208（从 1207 起的首个未用种子，已登记）
- minutes：**120**（用户指示：训练时间不要强行限制；冠军 8h+ 训练，预算要高一些）
- label：r36_saucer_a5（首个新 label，与冠军 r36_saucer_a3 不同）
- 门：≥0.10 rpm、配对 95% CI 下界 >0（S 池 8-39，与冠军同 seeds）
- 若通过且 H/F 优于冠军 → 提交；否则保留冠军
