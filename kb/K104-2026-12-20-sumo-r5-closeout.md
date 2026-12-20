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
   —— 任一臂 anomalies ⇒ pair invalid → NOT_EVALUABLE；CTRL.final hard 3 条 anomalies（episode ordinals 39/41/48
   = actual seeds 151/152/156；原写 seeds 为误称，见 §8 errata），R1.final hard 1 条（ordinal 28 = actual seed 146）。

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


## 6. GPT 收口裁决（SUMO-R5-CLOSE-1，2026-12-20）

- 原文：`kb/external/sumo-r5-closeout-gpt-verdict-raw-2026-12-20.md`（sha256 `37733257bc06…`，30,175 B，逐字归档自 relay 会话
  `https://chatgpt.com/c/6b270bf9-ba38-83e8-b8d2-e3c9953e8df3`，marker `SUMO-R5-CLOSE-1` ×3）。
- **总裁决：CLOSE_WITH_OPEN_HYPOTHESIS**。本轮收口，不进 FINAL、不提交新 entry、不启动追加训练；保留现役 ba60、训练 HOLD。
- **实质性修订（采纳，见 §7）**：「raw host 是否有益，本轮未被问到」应改为「本轮已经实际检验 raw host 配方，观察到明显不利的描述性结果，
  但由于预注册完整性条件未满足，正式研究判据不可裁决」——NOT_EVALUABLE ≠ 无信息。
- 关键读点：等墙钟≠等训练量（CTRL 28.52M steps / R1 24.08M steps，R1 −15.57%）；CTRL camper 较 ba60 +12 hp（正向信号）；
  R1 比 CTRL camper 少摔 7 次但少 24 个胜轮、多 16 平轮（−32 hp）——「少摔≠更能赢」；R5 执行授权已用尽不可滚动继承；
  FINAL 未消费不等于仍有任意模拟预算；R6 不应以「两面板都差 4 hp」为理由，4 hp 是结果差距不是机制；
  允许的后续仅为存量工件离线诊断（P0/P1/P2 清单见裁决 §5.2），轨迹不存在则登记 NOT_EVALUABLE，不重消费正式池。
- 裁决 §5.3 潜在机制问题（未批准）：冻结 raw 宿主/路由/奖励/预算等条件下，仅恢复 push 节点明确前进条件，是否改善 camper 争胜且不损 hard。
  取得新证据 + 新预注册 + 新授权前不得实施。

## 7. 对裁决修订的采纳（append-only）

- 取代本层 §2 研究裁决表述：「NOT_EVALUABLE（非 raw-host 退化）」→ 正式判据 NOT_EVALUABLE；描述性观察：R1 相对 CTRL 在 camper
  少摔 7 次、少 24 胜轮、多 16 平轮、hp −32（77 vs 109），为明显不利的描述性结果。
- 不改已登记实体字节；以新 OBS/CLM 实体与 `REVISES` 边登记（见 `scripts/kb/register_k103_k104_2026_12_20.py` 追加段或后续登记脚本）。

## 8. OPEN-02/03 errata 与 §5.2 存量工件离线诊断（append-only，2026-12-20）

- **OPEN-03 更正**：本文 §0 第 3 点原写「seeds 39/41/48」「seed 28」为误称——这些数是 SELECTION episode
  **ordinal（0..71）**，不是 seed。实际 seed：CTRL.final hard ord 39/41/48 → **151/152/156**；
  R1.final hard ord 28 → **146**；全部 ∈ 冻结 SELECTION 池 132–167，无池身份错误。归属不变：CTRL.final 3 条、
  R1.final 1 条。`contracts/selection_outcome.json` 与 `panel_runs/selection/selection_derived.json` 内的
  「seeds 39,41,48 / seed 28」字样是已冻结工件原文，不改字节，以本节更正。
- **OPEN-02 语义核实（不改变裁决）**：4 条 hard anomaly 均为 `red_zone` 且 t∈[19.58,19.8]；官方 sumo v3
  规则与 CLI 实现（`challenge JSON what_counts` + `chunk-A3CEHNGJ.js:8089 ringRadiusAt / :8799 redFrom / :8959
  red_zone?'red_zone':null`）规定 15 s 起安全圈由 0.5 m 线性收缩至 20 s 的 0.3 m，圈外即 out——**t∈(15,20] 的
  red_zone 是合法终局**（全 SELECTION 面板共 69 轮 red_zone，其中 t≥19.5 共 13 轮）。轨迹交叉核验：失分方身体
  中心越过当期官方收缩半径的首帧时间 == 记录 `end.t`。因此冻结 parser 的
  `reason != timeout && t >= 19.5 → anomaly` 是过强的反向蕴含；按 SUMO-R5-CLOSE-1 / OPEN-02，
  **anomalies 不删除、pair 仍 INVALID、研究裁决仍 NOT_EVALUABLE**。
- **§5.2 离线诊断**（零训练/零模拟/零提交）：`experiments/sumo-2026-12-20/diagnostics/R5-offline-diagnostics.{json,md}`
  （脚本 `diagnostics/r5_offline_diagnostics.py`，确定性）。要点：camper CTRL→R1 转移矩阵 W→W 16 / W→D 17 /
  W→L 17 / D→D 3 / D→W 5 / D→L 1 / L→D 5 / L→W 5 / L→L 3（hp 109→77，Δ−32）；终局分桶 R1 的 timeout 结束
  由 CTRL 31 升至 67/72（own timeout 负 9→18）；轨迹 own push 秒数 3.30→6.07、home 4.78→2.90、末帧 d_centre
  0.218→0.096、末帧 Δd −0.141→+0.007（R1 更靠中心但更少胜——与「更保守/少接触」描述性相容，非机制证明）；
  训练曲线 CTRL best 0.9336@21.25M/2708.6 s vs R1 best 0.8242@19.51M/2834.3 s；camper 有效面板 seed 配对
  bootstrap（10k）：R1−CTRL −32 hp CI [−56,−8]（仅评估 seed 波动，单训练 seed）。
