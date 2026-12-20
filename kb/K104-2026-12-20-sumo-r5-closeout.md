# K104 · Sumo HE R5 收口：CTRL/R1 双不合格、无提交、研究裁决 NOT_EVALUABLE（2026-12-20）

> 来源：`experiments/sumo-2026-12-20/RESULTS.md`、`contracts/selection_result.json`（sha `a1f21399…`）、
> `contracts/selection_outcome.json`（sha `2c4b290d…`）、`panel_runs/selection/selection_derived.json`
> （sha `a6371772…`）、`contracts/gate_contract.json`、`contracts/seed_registry.json`、
> `leaderboard-sumo-2026-12-20.json`（sha `1fb1f079…`）。
> 依据 SOP v2 §1：本轮有新实测读数（两臂训练 + SELECTION 面板 + 终局），收口须本轮记录；本篇为事实与处置登记。

## 0. 结论（三句话）

1. **两臂 SELECTION 均不合格**（`selected: null`，`candidate_set: []`）：CTRL camper 109 / hard 117；
   R1 camper 77 / hard 94；门槛 camper ≥113、hard ≥121（G1/G2 frozen）。
2. **无提交、FINAL 未开**：truth table row 1（no eligible arm）→ `final_pool_consumed: false`，`final_task_state: UNOPENED`；
   榜面保持 `pvl1vjvewbyn` v8（2026-12-20 快照 1531，#5）。
3. **研究裁决 NOT_EVALUABLE**（非「R1 退化」）：冻结规则 `G_research_CTRL_vs_R1.verdict_rules_frozen[0]`
   —— 任一臂 anomalies ⇒ pair invalid → NOT_EVALUABLE；CTRL.final hard 3 条 anomalies（seeds 39/41/48），
   R1.final hard 1 条（seed 28）。

## 1. 本轮事实

- 授权：R5 REVISION 1 裁决 AUTHORIZE（`kb/external/sumo-he-gpt-r5-revision-raw-2026-12-20.md`，sha `74e1b49d…`），
  范围 CTRL+R1 各 60 min 串行、seed 1201、MLX、all-green 才自动提交；无新增 smoke 额度。
- 训练：CTRL steps 28,516,352 / train_s 3601.5（stopped_by minutes）；R1 steps 24,076,288 / train_s 3602.3；
  mlx_fallback None。导出 pins：CTRL.final `mv_9270b2009a3b`、R1.final `mv_43d4242aa977`。
- SELECTION（seeds 132–167，72 rounds/面板）：

| 臂 | camper hp | hard hp | 合格 |
|---|---|---|---|
| CTRL.final | 109（50-13-9） | 117（57-12-3，3 anomalies） | 否 |
| R1.final | 77（26-21-25） | 94（41-19-12，1 anomaly） | 否 |
| ba60 参照 | 97 | 117 | — |

- 偏差披露：R5-DEV-02（driver 验证探针误用 in-pool seeds 140–141，4 轮，`ACCEPT_AS_DISCLOSED_PRE_EXPOSURE`）；
  R5-DEV-01（r1-smoke，已在 R5-FREEZE REVISION 1 处置）。
- `contracts/selection_outcome.json` 的 `next_action`：「no submission; FINAL single-shot pool NOT consumed (UNOPENED); record outcome in KB」——本篇即入册。

## 2. 预注册判据对照（SOP §2）

| 门 | 冻结要求 | 实测 | 档 |
|---|---|---|---|
| G1 camper | ≥113/144 且 ≥ ba60 同批 | CTRL 109 / R1 77（ba60 97） | FAIL |
| G2 hard | ≥121/144 且 ≥ ba60 同批 | CTRL 117 / R1 94（ba60 117） | FAIL |
| 研究裁决 G_research_CTRL_vs_R1 | anomalies 任一臂 → NOT_EVALUABLE | CTRL hard 3、R1 hard 1 anomalies | **NOT_EVALUABLE** |
| FINAL G-F | 仅入选单臂单次消费 | 无入选 → 未开启 | 合规（不消费） |
| 自动提交 | 全部门禁绿 | 未全绿 | 未提交（合规） |

## 3. 对既有结论的影响

- 不改 K76/K77（sumo 历史）：council/camper 机制 OPEN 不变。
- 「raw host（R1）是否有益」本轮**未被问到**（NOT_EVALUABLE）——不是否证，也不是确认。
- 榜面 entry 不变（`pvl1vjvewbyn` v8）。

## 4. 未解释的残余 / 下一步

- 两臂 camper fixed_bar 均差 4+ hp（CTRL 109 vs 113 最接近），hard 差 4+ hp；R1 camper 远低（77）。
- 下一轮（R6）重开需：新机制假设 + 新预注册 + 新授权；否则 Sumo 保持保守模式（ba60 留任）。
- SOP §1 收口轮：登记后发起 GPT 总结讨论（咨询包 `duck-rl/docs/sumo-r5-closeout-gpt-consult-packet-v1-2026-12-20.md`）；
  不可达则记 `GPT_ROUND_UNAVAILABLE` 欠账。

## 5. 产物

- `experiments/sumo-2026-12-20/RESULTS.md`（本轮新建）
- `experiments/sumo-2026-12-20/leaderboard-sumo-2026-12-20.json`（CLI `--json leaderboard sumo`；@topprism v8 1531 #5，43-37-15）
- `kb/K104-2026-12-20-sumo-r5-closeout.md`（本篇）
