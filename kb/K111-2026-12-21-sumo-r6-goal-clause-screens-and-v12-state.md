# K111 · Sumo R6 收尾：goal/clause 屏 NULL/负 + CTRL 三池复现 + v12 榜面状态（2026-12-21）

> 来源：`experiments/sumo-2026-12-21-r6/screens/results_goal_clause_428_459.json`、
> `results_r5_arms_364_395.json`、`results_ctrl_300_331.json`、`results_ctrl_camduck_396_427.json`、
> 官方 CLI `result 1cww0t4tbr9w` / `leaderboard sumo`。评分口径：K110（winner 'a'=own）。
> 边界：零训练；已提交 1 次（v12）；K110 的勘误与修正表为准。

## 0. 结论（三句话）

1. **两个直指 ba60 缺陷的程序修正是无效/负向**：`goal_*` 环心修正（hard 同款 cx/cy）fresh 池 428-459
   paired 全 null（camper +0.016 P=0.62，hard −0.016 P=0.14）；`outward` 死子句修（<3.2→<0.8）显著负
   （camper −0.039，hard **−0.109** P=0.005）；两者组合更差（−0.070/−0.125）。**关。**
2. **R5 CTRL 权重在 fresh 池三池候选**：CTRL.final 在 300-331（+0.039/−0.008）、364-395（+0.086/−0.031）、
   396-427（+0.039/−0.031）camper 全正，pooled +0.062 P=0.91；hard −0.031 中性；R1.final 两面板全负。
   CTRL+camduck 组合 hard 退化（−0.070 vs CTRL）→ **不组合**。
3. **v12（camduck_est）上榜：rank 4，rating 1643（6 场 2-3-1）**；负局全是强对手（quacker-yyc 2–4、
   lenant 2–4、motherducker 2½–3½）且方式都是 **timeout 距离判定负**（ful 近中心者胜）。榜面：
   rosclaw 1806 > quacker-yyc 1776 > lenant 1698 > topprism v12 1643 > shpq 1649（≈相交）> …

## 1. 428-459 fresh 池屏（64 rounds/面板 paired vs ba60）

| 候选 | camper | Δ camper [CI] | hard | Δ hard [CI] |
|---|---:|---|---:|---|
| base_ba60 | 0.7734 | — | 0.8984 | — |
| goal_center | 0.7891 | +0.016 [−0.063, 0.094] P=0.62 | 0.8828 | −0.016 [−0.055, 0.016] P=0.14 |
| outward_clause | 0.7344 | −0.039 [−0.156, 0.063] P=0.22 | 0.7891 | **−0.109** [−0.203, −0.023] P=0.005 |
| goal_clause | 0.7031 | −0.070 [−0.180, 0.023] P=0.07 | 0.7734 | **−0.125** [−0.211, −0.039] P=0.001 |

读法：ba60 的航位推算环心与恒真子句都不是瓶颈；去掉死子句反而让 push 门误触发更频（hard 掉 0.11）。
「ba60 的缺陷在程序」这一线到此彻底关闭（叠加 K110 的 camper 正、hard 负单面板结论）。

## 2. CTRL.final（R5 重训权重）三池

| 池 | camper pts (Δ) | hard pts (Δ) |
|---|---|---|
| 300-331 | 0.7109 (+0.039) | 0.8594 (−0.008) |
| 364-395 | 0.7422 (+0.086) | 0.8438 (−0.031) |
| 396-427 | 0.7109 (+0.039) | 0.8516 (−0.031) |
| pooled | **+0.062** CI[−0.027, 0.152] P=0.91 | −0.031 CI[−0.109, 0.043] P=0.19 |

CTRL 与 camduck_est 同型信号（camper 正、hard 中性），但量级略小；且二者组合在 396-427 hard 退化
（−0.070 vs CTRL）。**不单独提交 CTRL**（v12 已占同生态位且更强）。

## 3. 下一步（R6 收官后的最高杠杆）

- 强对手败局全是 **timeout 距离判定负**（K110 §9 官方对局 3/3 负局同因）：终局（t→20，ring 收缩 0.5→0.3）
  仍比对手离环心远。程序层（路由/门控/感知估计/锚定/环心修正/子句）已测尽——无候选能同时在两个面板正向。
- **奖励层训练**（K108 §1 AutomataLeague 配方；K110 §9 候选①）：先审计 board_aligned 奖励平衡
  （win=10 vs w_push 最高 2·0.5·20=20 秒级累积 → shaping 可超 win，易学「守中/挤压」退化），
  再重平衡并训练；训练场含 camper（K76 ① 接触分布层）为另一未测臂（此前 fc1 配方失衡）。
- **sense 线**（榜一 rosclaw 1806 的 4 个训练感知 + 13 raw moves）：`duckbench sense collect` 本机可用。
- 种子暴露新登记：364-395、396-427、428-459 已消费（fresh 屏）。后续 fresh 池 460+。

## 4. 追加：侧翼攻击屏（460-491 fresh 池）+ 奖励平衡审计更正

- 文献首选机制（SumoPaperScout.md 机制 2：侧翼/斜角接触）在 ba60 push/face 节点 feed 上单变量测试：
  `flank_push_l`（push 时 wz 偏 +0.5 rad 瞄侧）、`flank_push_r`（−0.5）、`flank_face_push`（face + push 都偏左）、
  `flank_touch`（偏左 + touching 门）——**全部显著变差**：
  | 候选 | Δ camper | Δ hard |
  |---|---:|---:|
  | flank_push_l | −0.070 | −0.063 |
  | flank_push_r | **−0.133** | **−0.133** |
  | flank_face_push | **−0.227** | **−0.242** |
  | flank_touch | −0.070 | **−0.125** |
  读法：ba60 的正面接触（ob≈0）已是本地最优；侧向偏移让己方远离推力线并增摔（falls 10→16/24）。
  **程序层至此全部可测杠杆关闭**（锚定/门控/环心/子句/感知估计/侧翼），只剩「camduck_est camper +0.086」
  与「CTRL 权重 camper +0.062」两个单面板正信号（已在 v12 与候选）。
- **自我更正（奖励平衡审计）**：前一条把 `w_push·clip(0.5)·T=20` 当上界有误——`opp_out_speed` 是对手
  径向速度的每秒速率积分≈对手半径净位移（telescoping，20 s 内 |Δr| 最大 ~0.5 m 量级），上界 ≈ 2·0.5=1–2
  < win 10；`w_centre·d_self` 积分 ≈ 0.5·0.25·20=2.5 也是量级 1–2。**board_aligned 奖励不违反
  AutomataLeague balance（shaping ≤ win）**；R5 两臂失败不能归因于平衡违反。

## 5. 追加：中心死区收紧屏（492-523 fresh 池）+ 程序层最终收盘

| 候选 | Δ camper | Δ hard |
|---|---:|---:|
| tight_hold（home<0.03/face>0.06） | −0.031 [−0.180, 0.125] | 0.000 [−0.117, 0.109] |
| tight_endgame（t≥14 时收紧到 0.03/0.06） | −0.016 [−0.094, 0.055] | −0.008 [−0.078, 0.063] |
| tight_hold_push15（+允许 t<19 push） | −0.055 [−0.195, 0.086] | −0.023 [−0.141, 0.094] |

全部 null/负。**程序层（duckscript 路由/门控/参数/感知估计）至此完全关闭**。R6 程序层净结果：
仅 `camduck_est`（camper +0.086 pooled，v12 已提交 rank4/1643）与 `CTRL.final` 权重（camper +0.062）
两个单面板正信号；其余 20+ 变体全 null 或负（K110/K111 逐表）。

## 6. 训练臂 + sense 线状态

- **sumo-bc1 训练中**（`configs/sumo/board_camper.py`，CTRL 配方单变量 + camper 0.2 对手，
  seed 1202，60 min，05:12 启动，pid 16082，label lab 评估）。判据：fresh 池 camper/hard paired
  vs ba60 与 CTRL 同法（K110）。
- **sense 线**：`duckbench sense collect sumo <sub> --seeds ... --out` 实测可用（1376 rows/4 seeds，
  world.jsonl 含 other0_x/y/heading、true_x/y、cam_*、目标）。ba60 航位推算环心误差 mean|err| 仅
  0.011–0.023 m（最大 0.03）→ **环心估计不是瓶颈，不需 sense 修中心**；sense 的可测价值在对手速度
  预测（rosclaw 的 sense_q_dx/q_dy）与对手位置（cam_duck 已覆盖）。作为训练臂失败后的备选。

## 7. 追加：home 换 raw move 屏（556-587，单变量）→ 大幅负

- `home_raw_move`：home 节点从 walk-0.19 改成 base-run-forward@3 raw vx=0.5（face/push/find 保持 policy）。
  camper **0.2188**（falls 65）/ hard **0.4062**（falls 73）vs base 0.766/0.875 → **显著负**（raw 高速
  回中+原地转身失控）。**关。** 程序层无新正信号。
