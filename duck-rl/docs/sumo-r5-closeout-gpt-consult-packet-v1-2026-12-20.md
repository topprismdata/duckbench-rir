# Sumo HE R5 收口轮 · GPT 总结讨论咨询包 v1（2026-12-20）

标记：**SUMO-R5-CLOSE-1**（请在回复开头回显此标记）

> 依据 SOP `kb/SOP-round-close-gpt-v2-2026-12-17.md` §1–§2：R5 已完成并产生新实测读数（两臂训练 + SELECTION 终局），
> 收口以一轮 GPT 总结讨论收尾。数字来自仓内 artifact。

## 0. 要你回答的问题

请按 SOP §2 五项（本轮事实 / 预注册判据对照 / 对既有结论影响 / 未解释残余 / 下一步与停机规则）给出
收口裁决（CONFIRM / REVISE / FALSIFY / INCONCLUSIVE / CLOSE_WITH_OPEN_HYPOTHESIS），并指出任何
过度声明、遗漏的混杂或应保留为 OPEN 的假设。

## 1. 本轮事实

- 授权：R5 REVISION 1 裁决 AUTHORIZE（`kb/external/sumo-he-gpt-r5-revision-raw-2026-12-20.md`，sha `74e1b49d…`）；
  CTRL + R1 各 60 min 串行，seed 1201，MLX，all-green 才自动提交；无新增 smoke。
- 训练：CTRL steps 28,516,352 / train_s 3601.5（stopped_by minutes）；R1 steps 24,076,288 / train_s 3602.3；mlx_fallback None。
  导出：CTRL.final `mv_9270b2009a3b`、R1.final `mv_43d4242aa977`（ts_best 另录）。
- SELECTION（seeds 132-167，72 rounds/面板，官方 CLI；门 G1 camper ≥113/144 且 ≥ba60 同批；G2 hard ≥121/144 且 ≥ba60 同批）：
  - CTRL.final：camper **109**（50-13-9，falls/rd 13/72=0.1806）；hard **117**（57-12-3，falls/rd 0.1111，**3 anomalies** seeds 39/41/48 "non-timeout at t>=19.5 red_zone"）。
  - R1.final：camper **77**（26-21-25，0.0833）；hard **94**（41-19-12，0.1250，**1 anomaly** seed 28）。
  - ba60 参照：camper 97、hard 117。
- 终局：`selected: null`，`candidate_set: []`，`reason: "no eligible arm (truth table row 1: no submission)"`；
  `final_pool_consumed: false`，`final_task_state: UNOPENED`；未提交任何 entry（board 保持 `pvl1vjvewbyn` v8，1531 #5）。
- 研究裁决：`NOT_EVALUABLE` —— 冻结规则 `G_research_CTRL_vs_R1.verdict_rules_frozen[0]`：pair invalid (anomalies on either arm) → NOT_EVALUABLE。
  诊断面板：camper `MIXED_OR_DEGRADED`、hard `INVALID`。
- 偏差披露：R5-DEV-02（driver 验证探针误用 in-pool seeds 140-141，4 轮，`ACCEPT_AS_DISCLOSED_PRE_EXPOSURE`）；R5-DEV-01（r1-smoke，已在 R5-FREEZE REVISION 1 处置）。
- 文件：`experiments/sumo-2026-12-20/contracts/selection_outcome.json`（sha `2c4b290d…`）、`selection_result.json`（`a1f21399…`）、
  `panel_runs/selection/selection_derived.json`（`a6371772…`）、`RESULTS.md`、榜快照 `leaderboard-sumo-2026-12-20.json`。

## 2. 预注册判据对照

| 门 | 冻结要求 | 实测 | 档 |
|---|---|---|---|
| G1 camper | ≥113/144 且 ≥ba60 | CTRL 109 / R1 77 | FAIL |
| G2 hard | ≥121/144 且 ≥ba60 | CTRL 117 / R1 94 | FAIL |
| G_research | anomalies ⇒ NOT_EVALUABLE | CTRL hard 3、R1 hard 1 | **NOT_EVALUABLE** |
| FINAL | 仅入选单臂单次消费 | 无入选 → 未开 | 合规 |
| 自动提交 | 全部门禁绿 | 未绿 | 未提交（合规） |

## 3. 对既有结论的影响

- 不改 K76/K77 的 sumo 历史；camper 机制 OPEN 不变。
- 「raw host（R1）是否有益」本轮**未被问到**（NOT_EVALUABLE）——不是否证，也不是确认。
- 榜面 entry 不变（`pvl1vjvewbyn` v8）。

## 4. 未解释的残余

- CTRL 的 camper 109 vs 门 113（差 4 hp）与 hard 117 vs 121（差 4 hp）均最接近；R1 camper 77 远低。为何 raw host 臂 camper 低、且 hard 出现 3 条 anomalies 未解释。
- 两臂训练均为 60 min，seed 1201（单 seed）；panel 有限；没有 FINAL。

## 5. 下一步与停机规则

- 本轮终止：无提交、FINAL UNOPENED。
- R6 重开需：新机制假设（camper/hard 门差 4 hp 的卡点）+ 新预注册 + 新授权；否则保持保守模式（ba60 留任、训练 HOLD）。
