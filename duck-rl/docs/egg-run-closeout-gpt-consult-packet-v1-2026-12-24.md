# Egg Run 轮次收口评审请求（DuckBench egg-run 线，2026-12-24）

你是独立评审。按 5 轮渐进式给出评审（每轮聚焦一层，最后给总裁决 CONFIRM / REVISE / REJECT per 项）。这是 SOP v2 的「每轮收口 GPT 总结讨论」（轮次有新的实测读数后必须做）。

## 冻结事实（全部已发生，读数原样）

### 1. 起点（2026-12-23 移植 + 提交）
- kit port（judge egg/cracked + adapter + parity + config）。CTRL 与 R1 各 60 min（seed 1201，MLX，暖启 steer-walk@1 mv_515d077e9b30，TRAINED_NODE go，HOST raw）。
- R1 设计声称唯一变量 = `RAW_COMMAND go vx 0.3 -> 0.45`。R1 训练内 TS eval 1.000/64（easy+medium）→ 提交 entry `2pwuitaczs52`（@topprism v4），live 值一度 1345，最终 1238（1–24–2）。

### 2. K126 零训练诊断（2026-12-24，零训练零提交阶段）
- 根因：`programs/egg-run.json` 的 `go.feed.vx = "0.3"` 经 `SkillLayer.feed`（`duck_rl/program.py:459-461`）无条件覆盖 raw host 的 command，`program.py:504` 取 `self.fed`；策略观测 `obs[48]` 恒 0.30。把 submission 的 `command.vx` 在 0.30/0.50/0.55/0.60/0.65 间改：对 house:hard（seeds 200-215，32 局）全部 12.5/32，**32/32 局 traj_sha256 逐字节相同**。R1 的 vx 0.45 从未到达策略；CTRL/R1 训练观测同构。R1 的「速度上限」假设**未被检验**（不是被证伪）。
- 修正 feed（零训练，权重 = R1 60 min 导出 `mv_6e559ee516b8`，未改任何权重）对 house:hard（200-215）：
  - feed 0.30（原）= 12.5/32 (0.391)；0.15 = 2/32；**0.38 = 29/32 (0.906)**；0.42 = 26/32；0.45 = 25/32；0.48 = 22/32；0.52 = 9/32；0.56 = 7/32；0.65 = 0/32（32/32 cracked）。
  - 删 feed.vx + command.vx=0.38 = 29/32（与 feed 0.38 相同）；删 feed + command 0.45 = 25/32（同 feed 0.45）→ 根因确认。
  - 动态 `feed.vx = clamp(0.60 - 0.5*egg_off, 0.28, 0.60)`：hard 200-215 = 26/32 (0.812)；fresh 0-31 hard = 60/64 (0.938)。
  - feed 0.38 在 fresh 0-31：easy 0.906 / medium 0.906 / hard 0.914（58.5/64，n=192 总和）。
- TS 1.000/64 vs ladder 1–24–2 的落差：训练 eval 只打 easy+medium（`EVAL_OPPONENTS=None` 继承二档 OPPONENT），两档对 0.30 档已满分。
- K126 记录：`kb/K126-2026-12-24-egg-run-feed-override-diagnosis.md`，实验目录 `experiments/egg-run-2026-12-24/`（16 份 eval summary + 4 候选副本 + DIAGNOSIS.md）。

### 3. 两次零训练提交（owner 授权「提交吧」「dyn 也提交一次试试」）
- 候选 B feed038（`feed.vx="0.38"`，权重不变）→ `duck-rl/submissions/egg-feed038/`，entry `j1n4jo4rzuwq`（@topprism v5），首 4 局 rating **1401**，1–3–0（胜 Arena medium 5–1；负 @emil-lio 2–4、@quacker-yyc 0–6、@scrooge 2½–3½）。回执 `experiments/egg-run-2026-12-24/submit-receipt-feed038-20261224.json`。
- 候选 A dyn（`feed.vx="clamp(0.60 - 0.5 * egg_off, 0.28, 0.60)"`，权重不变）→ `duck-rl/submissions/egg-dyn/`，entry `zujkg2v9sifx`（@topprism v6），首 4 局 rating **1381**，1–3–0（胜 Arena medium 5–1；负 @scrooge 1–5、@emil-lio 2–4、@quacker-yyc 1–5）。回执 `submit-receipt-dyn-20261224.json`。
- **平台状态异常**（2026-12-24 12:1x–13:1x UTC 复核）：`zujkg2v9sifx` 与 `j1n4jo4rzuwq` 均 `retired`（replaced by a newer entry）；榜单与 current 是旧 entry **`njz57x89dwxu`（@topprism v3，sprint-raw@1 stock，1239，3–526–15，544 场，active，每小时 daily 对局）**。两次提交的 placement 4 场已入 rating（v5 1397→1401 校验、v6 1382→1381），但当前无活跃新 entry；公开 API 无 activate/promote 路由。未再第三次提交。

### 4. 新增：官方 ladder 对局逐 episode 分析（`ladder-episodes-20261224.json`，24 ep each）
- feed038（v5, 4 matches = 24 ep）：我们 finish_first 胜 8（t 中位 4.64，范围 4.52–4.74）；对手 finish_first 胜 13（中位 4.52，范围 4.28–4.72）；我们 cracked 1；对手 cracked 1；both_finished 1。
- dyn（v6, 24 ep）：我们 finish_first 胜 7（中位 4.62，4.56–4.82）；对手 finish_first 胜 15（中位 4.58，4.34–5.90）；我们 cracked 0；对手 cracked 2。
- 对比本地 house:hard（feed038）：29/32 胜，3 负全为 cracked，**对手 finish_first 胜 0 次**；我们本地胜时 t 中位 4.74。→ 官方 ladder 对手明显快于本地 house:hard 代理（完成 4.28–4.72 s vs 本地代理从未先到线）。
- 落败模式：ladder 上两候选主要被「跑赢」（rival_finished），不是蛋裂。

## 预注册判据对照

- K126 阶段：诊断，无预注册门；根因判定有非空转对照（command 变 32/32 traj 相同；删 feed 后同值复现）。
- 两次提交：owner 授权，零训练候选，不是预注册训练臂；无「过门」门槛，实际 ladder 1–3–0 对两位候选相同（均首 4 局），且平台已 retired。
- 速度上限假设：修正 feed 后方向成立（0.38 峰 29/32），但仅在本地 house 代理上；ladder 实测未显示超过对手（两候选各 1 胜 3 负）。
- 状态：Egg Run 训练线**未关闭**（K126 建议：若开训先修 feed/command 语义，EVAL_OPPONENTS 加 house:hard，单臂 60 min 预注册门）。至今零训练新臂、零提交后。

## 请评审的问题（按轮次）

1. **R1 前提与诊断**：K126 的根因链（feed 覆盖 raw command → obs[48] 恒 0.30 → 32/32 traj 相同）与「速度上限假设未被检验」的表述是否成立？有无遗漏的混杂/更简单解释？
2. **R2 TS→ladder 落差与代理效度**：本地 house:hard 对 feed038 29/32（对手 finish_first 0 次），但 ladder 两候选均 1–3–0 且输局以 rival_finished 为主、对手 4.28–4.72 s。如何规范最终判读：house:hard 代理对未来训练/提交门是否失格？首次提交 4 局评级的统计效力如何表述？dyn 与 feed038 都是 1–3–0/同档 rating，能否下「谁更好」结论？
3. **R3 平台异常处置**：v5/v6 retired、active 指针回退旧 v3（每小时 daily 对局）、允许无 activate API。记录为服务端异常、不再盲提是否恰当？若继续该赛事，此状态如何标注/隔离开？
4. **R4 下一步与停机规则**：K126 建议「修 feed 后单臂 60 min（EVAL_OPPONENTS 加 house:hard，预注册门）」是否足够/是否该在开训前先有新的机制证据？还是应先换代理（ladder 对手级速度）做零训练标定？建议明确的准入判据与停机条件。
5. **R5 本轮总体裁决**：本轮（K126 诊断 + 两次零训练提交 + ladder episode 分析）SOP 收口取哪一档（CONFIRM / REVISE / FALSIFY / INCONCLUSIVE）？对既有结论的影响（R1 方案作废/修正、K126 的「house:hard 代理」限定、平台状态异常注记），残余未解释项，以及下一步是否授权新训练（需 owner 单独批准，请给建议）。

## 评审输出格式

每轮：聚焦结论 + 证据引用 + 对应行动（改/不改/改判据）。最后总表：每问题 CONFIRM / REVISE（给出具体修正）/ REJECT；总体裁决取一档。
