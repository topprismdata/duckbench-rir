# K103 · Sprint p15 收口：本地冻结门双过 + 官方 attempt `h777dr76ypoo` 2.1650885 s / 榜 #1（2026-12-20）

> 来源：`experiments/seesaw-rl-2026-12-19/RESULTS.md`（p15 门预注册段 + 结果段）、
> 官方回执原始 JSON `experiments/seesaw-rl-2026-12-19/attempt_h777dr76ypoo.official.json`
> （sha256 `cac1d1f9e21309f7eb1638bf74b529cb42a25855a560e0ce939226f0a3a8b66b`，CLI `duckbench --json result h777dr76ypoo`）、
> 官方榜快照 `experiments/seesaw-rl-2026-12-19/leaderboard-sprint-2026-12-20.json`
> （sha256 `cd32210eaa2670aed7bd3fedf79ccd1d6d4c47958d53cd27cffa4b043e37c62b`，CLI `duckbench --json leaderboard sprint`）、
> `.duckbench-home/rivals/sprint.record.json`（result 全精度 2.1650885104136512）。
> 本篇不改 K92 字节；K92 §2「p15 IN_FLIGHT」以本层取代（KB `REVISES` 边）。

## 0. 结论（三句话）

1. **p15 冻结门两面板全过**：8–39 paired mean −5.10 ms（t −5.71，CI [−8.31, −4.28] ms，27W/5L，0 DNF）；
   40–71 paired mean −5.49 ms（t −7.50，CI [−7.18, −4.83] ms，30W/2L，0 DNF），对照为已部署 p14 装配体。
2. **官方提交 `h777dr76ypoo` 取得榜 #1**：official result **2.165 s**（回执 3 位小数；全精度 2.1650885104136512），
   24/24 完赛，worst 2.215，**rank 1 of 12**，better than 99% of 103 attempts；父提交 `wdio7jqumw0d`。
3. **K92 登记时留下的两处漂移**：`RESULTS.md` 在 K92 登记后追写了 p15 结果段（sha `964da850…` → `8314bd3b…`），
   20 条既有实体引用记为旧哈希（drift 报告、不自动愈合）；K92 §2「IN_FLIGHT」由本篇取代。

## 1. 本轮事实（p15-finish-cont）

- 臂：`duck-rl/configs/sprint/p15_finish_cont.py`，与 p14 逐项相同，单变量 = 更多步数：
  `--resume submissions/p14-finish/last.pt`，45 min。
- 训练：steps **50,692,096**，train_s **2702.9**，whole-run best `ckpt-71835648`
  （TS 100–115 select 带 2.1568）；导出 submission `duck-rl/submissions/p15-finish-cont/submission.json`
  moves：finish `mv_415fac532ab6`（policy.mlp.json）+ drive `mv_51ea583c3d02`（base-0.mlp.json 权重沿用 p12s）；
  train.session `p15-finish-cont-20261220-054216`，train.minutes 241.75（累计，含继承）。
- 冻结门（结果前写入 RESULTS.md，官方 `kit eval --submission` 装配体）：
  - 8–39：cand 2.166907 vs p14 2.173245，paired mean **−5.10 ms**（t −5.71），
    best-half bootstrap CI **[−8.31, −4.28] ms**，27W/5L，DNF 0 → **PASS**。
  - 40–71：cand 2.160601 vs p14 2.166543，paired mean **−5.49 ms**（t −7.50），
    CI **[−7.18, −4.83] ms**，30W/2L，DNF 0 → **PASS**。
- 面板披露：8–39（comparison band）、40–71（spent fresh panel）均为复用面板，不声称未读。

## 2. 官方回执 `h777dr76ypoo`（原始 JSON 字段）

| 字段 | 值 |
|---|---|
| challenge | sprint v6 |
| status / handle | verified / topprism |
| result | 2.165（result_text "2.17 s"）；全精度 rivals 记录 2.1650885104136512 |
| finished / worst | 24/24；worst 2.215（test run 5） |
| board_rank | position 1, of 12 |
| percentile | better than 99% of 103 attempts |
| parent_attempt_id | wdio7jqumw0d |
| moves | finish `mv_415fac532ab6`；drive `mv_51ea583c3d02`（weights not shared） |
| trained | minutes 241.75，M1 Max MacBook Pro (self-reported) |
| test_runs | 24 条，逐条 result 3 位小数；best-12-of-24 重算 = 2.165083（舍入差 ~5e-6 s 源于回执小数截断） |

- 榜快照（CLI leaderboard sprint，2026-12-20）：#1 topprism `h777dr76ypoo` 2.165；
  #2 quacker-yyc `4k2cu6fd2ukn` 2.169；#3 bonuck `4evrui8rkyk4` 2.171；
  #4 astro-super-duck 2.222；记录持有者（to_beat）= @topprism。
- 对照：p14 前作 `wdio7jqumw0d` 2.170207（#2 at 12-20 05:54 快照）；p13 `h08j3dl0sflr` 2.17737。

## 3. 预注册判据对照（SOP §2）

| 判据（结果前冻结） | 实测 | 档 |
|---|---|---|
| 8–39 best-half bootstrap 95% CI 不跨零、方向快 | −5.10 ms，CI [−8.31, −4.28] | PASS |
| 40–71 同上、方向一致 | −5.49 ms，CI [−7.18, −4.83] | PASS |
| DNF 如实报告 | 0 / 0 | 合规 |
| 两面板全过才提交 | 全过 → 提交 `h777dr76ypoo` | 合规 |

## 4. 对既有结论的影响

- `CLM:sprint:p14-chain-2026-12-20` 的「Board 2026-12-20: #2, 1.05 ms behind #1」为 05:54 快照的历史事实，不改；
  当前榜面 #1 由本篇 `ATT:sprint:p15-finish-cont` / `LB:sprint:2026-12-20-live` 记录。
- K92 §2（IN_FLIGHT，无数字结论）→ 由本篇取代：p15 已完成、已提交、已得 #1。
- K92 登记的 20 条 `RESULTS.md` 引用（记录时 sha `964da850…`）在 K92 之后 RESULTS.md 追加了 p15 结果段
  （当前 sha `8314bd3b…`）→ `refresh_refs.py --dry` 报告为 drifted；**不自动愈合**，新实体按当前 sha 登记。

## 5. 未解释的残余 / 下一步

- 面板复用（8–39 / 40–71 均为已用面板）：本地增益不构成独立确认；官方 hidden 24 seeds 才是排名依据。
- p15 已是 #1（领先 #2 quacker 4.07 ms、#3 bonuck 5.78 ms（2.170867−2.1650885；榜面显示 2.171−2.165≈6 ms 为三位舍入））→ 无提交需求；继续续训链边际收益低，
  需新预注册与新授权才开 p16。
- SOP §1 收口轮：本篇登记后需发起一轮 GPT 总结讨论（咨询包 `duck-rl/docs/sprint-p15-gpt-consult-packet-v1-2026-12-20.md`）；
  若会话不可达按 SOP §4 记 `GPT_ROUND_UNAVAILABLE` 欠账。

## 6. 产物

- `experiments/seesaw-rl-2026-12-19/attempt_h777dr76ypoo.official.json`（sha `cac1d1f9…`）
- `experiments/seesaw-rl-2026-12-19/leaderboard-sprint-2026-12-20.json`（sha `cd32210e…`）
- `experiments/seesaw-rl-2026-12-19/RESULTS.md`（p15 门预注册段 L336–364、结果段 L365–373；当前 sha `8314bd3b…`）
- `kb/K103-2026-12-20-sprint-p15-official-1.md`（本篇）


## 7. GPT 收口裁决（SPRINT-P15-CLOSE-1，2026-12-20）

- 原文：`kb/external/sprint-p15-closeout-gpt-verdict-raw-2026-12-20.md`（sha256 `c77b200c552a…`，6,876 B，逐字归档自 relay 会话
  `https://chatgpt.com/c/6b250ca2-6b74-83ea-be08-ca8a1662c486`，marker `SPRINT-P15-CLOSE-1`）。
- **收口裁决：CONFIRM**；竞争目标 ACHIEVED；训练链 CLOSED_AT_P15；p16 执行授权 HOLD；
  「更多 PPO 步数是否具有稳定边际收益」保留 OPEN。
- 裁决要点：结束本轮续训链、冻结当前榜首候选；保留模型/优化器状态及装配体（APPROVE）；追加官方提交 NOT_NEEDED。
  p16 仅在三条件之一出现时可重新讨论（榜首被超越 / 有明确机制依据的新改进假设 / 获得独立评测面板与新增训练授权），且触发不自动构成授权。
- **REQUIRED 项**：修复历史证据引用漂移（20 条）记为 `OPEN_INTEGRITY_DEBT`——裁决明确「独立处理，优先恢复历史版本证据绑定，
  不允许批量替换哈希制造表面一致性」。我方处置：已记 `OBS:sprint:p15-k92-drift-2026-12-20`；不自动愈合（与 `refresh_refs.py --dry`
  的 drift 报告策略一致）；恢复历史版本证据绑定的独立处理列为待办（见 PLAN 下一轮）。
- 审计边界：裁决基于送审摘要，未独立复算原始 artifact。
