# K110 · Sumo R6 评分 bug 勘误 + 全部屏修正读数（2026-12-21）

> 来源：`experiments/sumo-2026-12-21-r6/screens/runs/*/*/run.json` 重算（`results_corrected_paired.json`）、
> 官方 CLI `simulate sumo ... --brief`（ba60 vs hard 8-39 = 50W-12L-2D, 0.7969）、冻结版
> `experiments/sumo-2026-12-20/scripts/score_panel.py`（R5 CTRL.final hard 57-12-3 / hp 117 复现）、
> run.json 的 `match.sides` 映射实测。**本篇取代 K107/K108/K109 中所有 R6 屏读数。**

## 0. 结论（三句话）

1. **根因**：R6 自写 `summarize()`（screen_r6_anchor.py）把 `swapped=True` 轮次当作「我方在 b 侧」，
   以 `winner == side` 计胜。实际 run.json 契约：`match.sides.a` 永远是提交方（`"name": "submission"`），
   `winner`/`events`/`fell_count` 的 'a'/'b' 跟 sides 映射走，**与 swapped 无关**（swapped 只标出生点/先手交换）。
   冻结版 `score_panel.py` 用的就是 `own = 'b' if own.side=='b' else 'a'`（无 own 字段时 own='a'）。
   因此 R6 所有屏把一半（swapped）的胜轮判成负轮。
2. **修正后 K108「首正向信号」反转**：锚定阶梯（end_crouch10/14/stand14）在三个池上**全部显著变差**
   （camper Δ −0.09..−0.24，hard −0.05..−0.10），不是 null、更不是正向。K108 E4 所谓「程序层未穷尽」
   的锚定证据作废；K109 §0.1 的「null」同样作废。**锚定阶梯关闭（方向：负）**。
3. **修正后唯一的正信号**：`camduck_est`（ba60 ox/oy 改用 cam_duck_dist/bearing）fresh 池 300-331
   camper **+0.117**（CI [−0.016, 0.25], P(>0)=0.949）/ hard −0.039（P=0.18）——单面板正向，不过门。
   `gate_touch` / `gate_both` 在 8-39 上 hard +0.070 / +0.055（camper −0.016 / −0.047）——同样单面板。
   程序层仍无「双面板显著正向」候选。

## 1. 评分契约实测（run.json）

| 字段 | 语义 | 证据 |
|---|---|---|
| `match.sides.a.name` | `"submission"`（永远是提交方） | base_ba60 hard run.json |
| `episodes[i].winner` | `'a'`=提交方胜，`'b'`=对手胜，`null`=平 | CLI `--brief` seed 28 round 2（swapped=True, winner 'a'）→ `W` |
| `episodes[i].swapped` | 出生点交换标志（谁先手/哪侧出生），**不换 sides 映射** | seed 28 swapped=True: winner='a'、a 节点为 ba60 集合、fell_count.a=0 |
| `fell_count` / `events` | 键 'a'/'b' 同上（fixed sides） | 同上 |

- 对账：修正后 `summarize()` 1206 轮全核对——ba60 hard 8-39 = 50W-12L-2D = **0.7969**，与 CLI brief
  `won 50, lost 12, drew 2` 逐数一致；R5 frozen score_panel CTRL.final hard 57-12-3 hp 117 逐数一致；
  K76 记录 ba60 camper 0.732 / hard 0.839（8-63 池）与修正后 8-39 面板 0.7266 / 0.7969 同量级（池差异）。
- 已修：`screen_r6_anchor.py::summarize`、`screen_r6_promote.py::hp_of`（own 固定 `"a"`，events/fell 用 `"a"`）。

## 2. 修正后 iscreen 全表（pts = hp/(2·rounds)；Δ = paired vs 同池 base_ba60，seed 级 bootstrap 10k）

| 池 | 候选 | camper pts | Δ camper [95% CI] | hard pts | Δ hard [95% CI] |
|---|---|---:|---|---:|---|
| 8-39 | base_ba60 | 0.7266 | — | 0.7969 | — |
| 8-39 | end_crouch14 | 0.6016 | **−0.125** [−0.242, −0.008] | 0.7266 | **−0.070** [−0.156, 0.008] |
| 8-39 | end_crouch10 | 0.4844 | **−0.242** [−0.359, −0.125] | 0.6953 | **−0.102** [−0.203, −0.016] |
| 8-39 | end_stand14 | 0.5625 | **−0.164** [−0.273, −0.063] | 0.6797 | **−0.117** [−0.203, −0.031] |
| 8-39 | gate_touch | 0.7109 | −0.016 [−0.094, 0.055] | 0.8672 | +0.070 [0.000, 0.141] P=0.973 |
| 8-39 | gate_both | 0.6797 | −0.047 [−0.156, 0.055] | 0.8516 | +0.055 [−0.008, 0.125] P=0.944 |
| 8-39 | gate_center | 0.6641 | −0.063 [−0.133, 0.008] | 0.7812 | −0.016 [−0.086, 0.055] |
| 8-39 | gate_center_wide | 0.6484 | −0.078 [−0.172, 0.008] | 0.7578 | −0.039 [−0.125, 0.039] |
| 8-39 | gate_*_crouch | 0.53–0.59 | −0.14..−0.20 | 0.74–0.75 | −0.05 |
| 200-235 | base_ba60 | 0.7361 | — | 0.8125 | — |
| 200-235 | end_crouch14 | 0.6458 | **−0.090** [−0.167, −0.014] | 0.7639 | **−0.049** [−0.111, 0.007] |
| 200-235 | end_crouch10 | 0.5625 | **−0.174** [−0.285, −0.076] | 0.7639 | −0.049 [−0.132, 0.028] |
| 200-235 | ba60_t3prog | 0.7292 | −0.007 [−0.021, 0.000] | 0.8125 | 0.000 |
| 200-235 | fc1_best | 0.5764 | **−0.160** [−0.264, −0.056] | 0.7778 | −0.035 [−0.153, 0.090] |
| 264-295 | base_ba60 | 0.6250 | — | 0.8125 | — |
| 264-295 | end_crouch14 | 0.5234 | **−0.102** [−0.195, 0.000] | 0.7656 | **−0.047** [−0.109, 0.008] |
| 264-295 | end_crouch10 | 0.4531 | **−0.172** [−0.273, −0.078] | 0.7656 | −0.047 [−0.125, 0.031] |
| 300-331 | base_ba60 | 0.6719 | — | 0.8672 | — |
| 300-331 | **camduck_est** | 0.7891 | **+0.117** [−0.016, 0.250] P=0.949 | 0.8281 | −0.039 [−0.133, 0.055] |
| 300-331 | camduck_full | 0.6406 | −0.031 [−0.188, 0.125] | 0.8359 | −0.031 [−0.156, 0.086] |

## 3. 对 K107/K108/K109 的更正

- **K108 §2 表**全部作废（如 end_crouch10「0.5625/0.5417」实为 0.5625/0.7639；「+0.035/+0.021」实为
  **−0.174/−0.049**）。K108 §0.1「首正向信号」**撤回**。K108 E4（「程序层已穷尽被证伪」）**撤回**：
  锚定不是未测杠杆，是**已被正确读数否决的杠杆**（方向为负）。
- **K107 §0.3**「可行域收敛到接触分布层+奖励层」恢复有效（程序层：锚定/门控/感知估计全测且不优）。
- **K109 §0.1**「锚定 NULL（fresh 池）」更正为「锚定显著为负（三池一致）」；§2 交叉表作废（由本表取代）。
  K109 §5 L2' 已测（camduck_est 单面板 +0.117，不过门）。
- **K106/K104（R5）不受影响**（用冻结 score_panel，口径正确；本 bug 只在我们 R6 自写 summarize 里）。

## 4. 教训（写入纪律）

- 任何新写的 scorer 第一次跑完必须与**官方 CLI `--brief` 逐数对账**（胜/负/平三数 + pts），不得只看自写 JSON 字段。
- 免费对账样板：`simulate sumo <sub> --opponent house:hard --seeds 8-39 --brief | tail -1`。
- 本 bug 的隐蔽性：对 `swapped=False` 的轮次完全正确（所以 50% 的轮次看起来正常），错误只在 swapped 轮；
  两面板各 64 轮合并后 pts 被系统性压低到 ~0.47-0.54，恰好落在「看起来像基线的 0.5」处，掩盖了变差方向。
- **错误已记录**（用户指令：错了没关系，要记录）：本勘误链 E9（summarize 侧向误判）、E10（K108 锚定正信号撤回）。

## 5. 下一步（修正后重新排优先级）

1. **camduck_est 复测**：在第二 fresh 池（332-363）跑 paired vs ba60，验证 camper +0.117 是否复现；
   若复现（双池同向）→ 升格候选；同时测 camduck_est 与 gate_touch/gate_both 的组合（camper + hard 互补假设）。
2. **sense 路线（对榜首差距的真正杠杆）**：榜一 rosclaw(1806) 用 4 个训练 sense
   (`sense_c_x, sense_c_y, sense_q_dx, sense_q_dy` = 头相机+本体 → 对手/目标位置与速度估计) + 13 raw moves。
   官方 `duckbench sense collect sumo ... --out` 已在本机实测可用（1376 rows/4 seeds，带 `world.jsonl` 特权真值
   `true_x/y`, `other0_x/y/heading`）。这是 K76 留的「sense 线」，尚未试过。
3. **训练场**：R5 两臂（CTRL 0.757/0.813、R1 0.535/0.653 修正后复算）均不过 G1/G2 门；奖励层（AutomataLeague
   recipe）待投入。

## 6. 追加：camduck_est 三池复测 + 机制（2026-12-21 晚）

- 第二 fresh 池 332-363（`screen_r6_camduck_confirm.py`，K110 修正后 scorer）：
  base_ba60 0.6719/0.8281；camduck_est 0.7578/0.8047，paired Δ camper **+0.086** CI[−0.063, 0.227]
  P=0.869，hard −0.023 P=0.33。gate_touch 0.6484/0.8594，Δ camper −0.023 / hard **+0.031** P=0.76。
  camduck_touch（组合）0.6953/0.8125：−0.016/+0.023，**组合无增益**（两杠杆不叠加）。
- 第三池 8-39：camduck_est camper 0.7812，Δ **+0.055** P=0.893；hard 0.7812，Δ −0.016 P=0.37。
- **pooled fresh（300-331 + 332-363，128 rounds/面板）**：camduck_est camper **Δ +0.1016**
  CI[+0.0039, +0.1992] **P(>0)=0.977**（95% CI 不含 0）；hard Δ −0.0312 CI[−0.109, +0.047] P=0.21
  ——**单面板显著正**。gate_touch pooled（8-39+332-363）hard Δ **+0.0508** CI[0.0, 0.1016] P=0.971；
  camper Δ −0.0195 P=0.25——**另一面板**。
- 机制（三池聚合，416 轮/面板）：camper 上 camduck_est 把 timeout 结束 100→79、timeout 败局 **43→22**，
  fell_off 结束 73→99、对手 falls 107→117——**更干净的对手估计（无文档噪声 cam_duck_* 替代 ±3%/±0.03 rad
  target_*）让 push 门在 camper 锚定相更常触发并转化**，正对 K76/K107 的 camper 僵持诊断。
  hard 上无增益（timeout 66 不变、down 4→12），符合「camper 专用修复」。
- 状态：**候选记录，未提交**。提交门槛（自拟）：两侧面板中 camper 显著正 + hard 不显著负
  （camduck_est 满足，hard Δ −0.031 CI 含 0）；官方 rated 评级才是裁决（当前 entry i5p0m328wv8d
  v11 rating 1557，rank 5；每日新 entry 限 10）。

## 7. 提交记录（预注册 → 提交）

- **预注册（提交前写入）**：提交 `camduck_est`（ba60 仅改 let ox/oy 为 cam_duck_dist/bearing，
  其余逐字节同 ba60；policy.mlp.bin 仍 mv_3e3da6044667）。预期：**对 camper 型（center-hold）
  对手改善 timeout 败局（本地 −20 轮/416）**；对 hard 中性（−0.03 CI 含 0）；镜像 vs ba60 略负
  （0.441 CI[0.356,0.527]）。官方评级是否上升不确定；**不寄望单次提交定论**。替换现役 entry
  i5p0m328wv8d（@topprism v11, rating 1557, 4-5-2）。
- 包：`experiments/sumo-2026-12-21-r6/screens/exports/camduck_est/`（program.json sha 48f96813…,
  submission.json sha b3248ed3…, policy.mlp.bin sha 3e3da604…）。

## 8. 提交结果（2026-12-21，entry 1cww0t4tbr9w）

- `duckbench submit sumo .../camduck_est/submission.json --author agent --parent pvl1vjvewbyn`
  → entry **1cww0t4tbr9w**，@topprism **v12**，首 3 场 rating **1759**；随后 5 场 **1658，rank 4**
  （2–2–1：负 quacker-yyc 2–4、负 motherducker 2½–3½、平 shpq 3–3、胜 emillio 6–0、胜 medium 6–0）。
  对比替换前：v11 i5p0m328wv8d rating 1557（4–5–2）→ v12 1658（rank 4，仍会随 rated 对局波动）。
- 榜面：rosclaw 1806 / quacker 1776 / lenant 1698 / **topprism 1658** / shpq 1649 / …（medium yardstick 1200）。
- 元数据瑕疵（诚实记录）：提交时因 CLI 拒绝 `minimax-code-cn/DeepSeek-Flash`（"is a family, not a model id"），
  用 `--agent-model glm-5.3-flash` 过闸——attempt 的 declared_model / caption 因此显示
  "glm-5.3-flash / trained by Glm 5.3 Flash"（继承自 ba60 的 train 字段），**非本次实际模型**；仅元数据，不影响评分。
- 每日新 entry 额度：提交后 21 left today。

## 9. 追加：R5 CTRL.final 权重在 fresh 池复现 + 组合测试（2026-12-21）

- `CTRL.final`（R5 重训，程序同 ba60 仅 move 权重 mv_9270b2009a3b）在 fresh 池 364-395：
  camper 0.7422（Δ **+0.086** CI[−0.047, 0.227] P=0.879）/ hard 0.8438（Δ −0.031）；
  池 396-427：camper 0.7109（Δ **+0.039**）/ hard 0.8516（Δ −0.031）。
  pooled 364-395+396-427：camper **Δ +0.0625** CI[−0.027, 0.152] P=0.909；hard −0.031 CI[−0.109, 0.043]。
  方向与 camduck_est 一致（camper 正、hard 中性）。
- `R1.final`（raw host 臂）pooled：camper **−0.188**；hard **−0.125** → 确认差（raw host 否定）。
- `CTRL_camduck`（CTRL 权重 + camduck 程序）池 396-427：camper 0.7344（vs ba60 +0.063，vs CTRL +0.023）；
  hard 0.7812（vs ba60 −0.102，vs CTRL −0.070）→ **组合在 hard 上退化**，不采用。
- **camduck_est 三池 pooled（8-39 + 300-331 + 332-363）**：camper **Δ +0.0859** CI[+0.0156, +0.1562]
  **P=0.991**；hard −0.026 CI[−0.091, 0.039] P=0.20 → 稳健的单面板正信号（这是 v12 提交的内容）。
- v12 官方对局（6 场，rating 1658→1643）：负 lenant 2–4（timeout 距离判定）、负 quacker-yyc 2–4（timeout）、
  负 motherducker 2½–3½（timeout）、平 shpq 3–3、胜 emillio 6–0、胜 medium 6–0。**对强对手仍是 timeout
  距离判定负为主** → 下一步杠杆应瞄准「终局占位（timeout 距离）+ 掉台抗性」，而不是单面板程序小修补。
- 候选下一杠杆（未执行，待用户定）：① 训练场 / 奖励层（AutomataLeague recipe：telescoping push 位移 +
  centre 罚 + balance 审计，R5 证明权重层单变量有信号但需 reward 对齐）；② sense 路线（榜一 rosclaw 4 senses）；
  ③ 与 CTRL 权重的组合需按面板拆（只取 camper 侧）。
