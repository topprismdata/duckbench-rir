# Sumo HE R5 结果（2026-12-20）：CTRL / R1 双不合格，无入选候选，无提交，FINAL 未开启

> 冻结合同：`contracts/experiment_contract.json`、`contracts/gate_contract.json`、`contracts/seed_registry.json`、
> `contracts/r5_execution_contract.json`；冻结与授权：`R5-FREEZE.md`（120 成员包）、
> `kb/external/sumo-he-gpt-r5-revision-raw-2026-12-20.md`（R5 REVISION 1 裁决：AUTHORIZE）。
> 本篇只记录实测；数字均可用下方判据文件逐项复核。

## 1. 执行（授权范围内，零额外训练）

| 臂 | 训练 | steps | train_s | 导出 pins |
|---|---|---|---|---|
| CTRL（board_aligned 对照） | 60 min，seed 1201，MLX（mlx_fallback None），stopped_by minutes | 28,516,352 | 3601.5 | final `mv_9270b2009a3b`；ts_best `mv_56c4677f94e6` |
| R1（raw host 臂） | 60 min，串行、同 seed/后端 | 24,076,288 | 3602.3 | final `mv_43d4242aa977`；ts_best `mv_25de014fd35b` |

- 全部 export 哈希见 `panel_runs/selection/selection_inputs_manifest.json`（CTRL.final `439effd0…`、
  R1.final `636e344c…`、ts_best `005dcd34…`/`a0fb0f9d…`、ba60 canonical `47077ffa…`）。
- 运行记录：`attempts/ctrl.json`、`attempts/r1.json`（双双 TERMINAL done）。

## 2. SELECTION 面板（seeds 132–167，72 rounds/面板，官方 CLI）

判据（`contracts/gate_contract.json`）：G1 camper ≥ 113/144 hp 且 ≥ ba60 同批；G2 hard ≥ 121/144 hp 且 ≥ ba60 同批。

| 臂 | camper hp（w-l-d, falls/rd） | hard hp（w-l-d, falls/rd） | 合格？ |
|---|---|---|---|
| CTRL.final | **109**（50-13-9，falls/rd 13/72=0.1806）<113 | **117**（57-12-3，0.1111）<121 | 否：camper fixed_bar FAIL |
| R1.final | **77**（26-21-25，0.0833）<113 | **94**（41-19-12，0.1250）<121 | 否：camper fixed_bar FAIL |
| ba60 参照 | 97（46-21-5） | 117（58-13-1） | — |

- `contracts/selection_result.json`（sha `a1f21399…`）：`selected: null`，`candidate_set: []`，
  `reason: "no eligible arm (truth table row 1: no submission)"`；`eligibility_reason` 两臂均为
  「final ckpt: camper.fixed_bar not PASS」。
- `contracts/selection_outcome.json`（sha `2c4b290d…`）：`final_pool_consumed: false`，
  `final_task_state: UNOPENED`，`next_action: "no submission; FINAL single-shot pool NOT consumed (UNOPENED); record outcome in KB"`。
- **无提交**；board entry 保持 `pvl1vjvewbyn` v8。

## 3. 研究裁决：NOT_EVALUABLE（按冻结规则）

`contracts/selection_outcome.json` 的 `research_verdict`：
- 规则：`gate_contract.G_research_CTRL_vs_R1.verdict_rules_frozen[0]` — pair invalid (anomalies on either arm) → NOT_EVALUABLE。
- 事实：CTRL.final hard 面板 3 条 `non-timeout at t>=19.5 (red_zone)` anomalies（episode ordinals 39, 41, 48
  = actual seeds 151, 152, 156；原写 seeds 为误称，见 §7）；R1.final hard 1 条（ordinal 28 = actual seed 146）。
- 结论：CTRL-vs-R1 配对研究问题本轮**未被问到**（NOT_EVALUABLE），不是「raw host 导致退化」；
  诊断面板 camper `MIXED_OR_DEGRADED`、hard `INVALID`。

## 4. 偏差/披露

- R5-DEV-02（`contracts/r5_deviation_disposition_selection_probe.json`，sha `a4b4cc2e…`）：
  SELECTION 池正式开跑前的 driver 验证探针误用 in-pool seeds 140–141（4 轮），
  处置 `ACCEPT_AS_DISCLOSED_PRE_EXPOSURE`；roster 未改。
- R5-DEV-01（r1-smoke 175.1s 未获 SMOKE-01）：在 R5-FREEZE REVISION 1 中已披露处置。
- 两臂训练均 60 min 整（预算 2×60 min，串行，seed 1201）；无 FINAL 消费。

## 5. 下一步

- 本轮无提交、FINAL UNOPENED；下一轮（R6）如需重开必须：新机制假设（camper fixed_bar 差 4 hp / hard 差 4 hp
  是最接近的卡点）+ 新预注册 + 新授权。
- SOP §1 收口轮：登记后发起 GPT 总结讨论（咨询包 `duck-rl/docs/sumo-r5-closeout-gpt-consult-packet-v1-2026-12-20.md`）；
  若不可达记 `GPT_ROUND_UNAVAILABLE` 欠账。
- 关键文件 sha：selection_result `a1f21399…`、selection_outcome `2c4b290d…`、selection_derived `a6371772…`、
  leaderboard sumo 快照 `1fb1f079…`（`leaderboard-sumo-2026-12-20.json`，@topprism v8 1531 #5）。


## 6. GPT 收口裁决修订（SUMO-R5-CLOSE-1，2026-12-20）

- 原文：`kb/external/sumo-r5-closeout-gpt-verdict-raw-2026-12-20.md`（sha256 `37733257bc06…`，30,175 B，marker `SUMO-R5-CLOSE-1`）。
- 总裁决 **CLOSE_WITH_OPEN_HYPOTHESIS**：R5 收口，不进 FINAL、不提交、不追加训练；保留 ba60、训练 HOLD。
- 对 §3 的修订（采纳）：正式研究判据 NOT_EVALUABLE 不变，但本轮**实际检验了** raw-host 配方并观察到明显不利的描述性结果——
  R1 vs CTRL camper：少摔 7 次（6 vs 13）但少 24 个胜轮、多 16 个平轮、hp −32（77 vs 109，50-13-9）；等墙钟 R1 步数少 15.57%
  （24.08M vs 28.52M）。「NOT_EVALUABLE ≠ 无信息」。
- R6 重开不能以「两面板都差 4 hp」为由（4 hp 是结果差距不是机制）；仅允许存量工件离线诊断（裁决 §5.2 P0/P1/P2）；
  潜在机制假设（未批准）：raw 宿主/路由/奖励/预算冻结，仅恢复 push 节点明确前进条件。

## 7. OPEN-02/03 更正与 §5.2 离线诊断（2026-12-20，append-only）

- 更正 §3 的编号误称：39/41/48/28 是 episode **ordinal**，实际 seed 为 CTRL.final hard **151/152/156**、
  R1.final hard **146**，均在冻结池 132–167 内（OPEN-03：仅误称，非池身份错误）。`contracts/selection_outcome.json`
  原文保留不改。
- OPEN-02：官方 sumo v3 规则与 CLI 实现允许 t∈(15,20] 的 `red_zone` 合法终局；4 条 hard anomaly 在轨迹中
  均于 `end.t` 恰好越过当期官方收缩半径。冻结 parser 的 `t>=19.5 ⇒ timeout` 反向蕴含过强，但 anomalies 不删、
  pair 仍 INVALID、裁决仍 NOT_EVALUABLE。
- §5.2 离线诊断（零训练/零模拟/零提交）产出：`diagnostics/R5-offline-diagnostics.json` /
  `.md` + 脚本 `diagnostics/r5_offline_diagnostics.py`（确定性）。含：全 anomaly ordinal→seed 映射；
  camper 同 seed×side 转移矩阵（W 50→26，Δhp −32）；timeout/red_zone/fell_off/down 分桶；轨迹 push/home/Δd
  统计；训练曲线步数×墙钟双轴；camper seed 配对 bootstrap（R1−CTRL CI [−56,−8]）。
