# Sprint p15 收口轮 · GPT 总结讨论咨询包 v1（2026-12-20）

标记：**SPRINT-P15-CLOSE-1**（请在回复开头回显此标记）

> 依据 SOP `kb/SOP-round-close-gpt-v2-2026-12-17.md` §1–§2：本轮有新实测读数（训练 + 本地门 + 官方提交），
> 收口以一轮 GPT 总结讨论收尾。所有数字来自仓内 artifact，摘要如下。

## 0. 要你回答的问题

请按 SOP §2 五项（本轮事实 / 预注册判据对照 / 对既有结论影响 / 未解释残余 / 下一步与停机规则）给出
收口裁决（CONFIRM / REVISE / FALSIFY / INCONCLUSIVE / CLOSE_WITH_OPEN_HYPOTHESIS），并指出任何
过度声明、遗漏的混杂或应保留为 OPEN 的假设。

## 1. 本轮事实

- 臂：`duck-rl/configs/sprint/p15_finish_cont.py`，与 p14 逐项相同，单变量 = 更多步数：
  `--resume submissions/p14-finish/last.pt`（权重+std+critic+Adam moments），45 min，MLX。
- 训练：steps 50,692,096；train_s 2702.9；whole-run best `ckpt-71835648`（TS 100-115 select 带 2.1568）。
- 导出：`duck-rl/submissions/p15-finish-cont/submission.json`；moves：finish `mv_415fac532ab6` + drive `mv_51ea583c3d02`。
- 本地冻结门（结果产生前写入 `experiments/seesaw-rl-2026-12-19/RESULTS.md` L336-364；官方 `kit eval --submission` 装配体，对照=已部署 p14 装配体 `wdio7jqumw0d`）：
  - 8-39：cand 2.166907 vs p14 2.173245，paired mean **−5.10 ms** (t −5.71)，best-half bootstrap CI **[−8.31, −4.28] ms**，27W/5L，DNF 0 → PASS。
  - 40-71：cand 2.160601 vs p14 2.166543，paired mean **−5.49 ms** (t −7.50)，CI **[−7.18, −4.83] ms**，30W/2L，DNF 0 → PASS。
  - 面板披露：8-39（comparison band）与 40-71（spent fresh panel）均为复用面板，不声称未读。
- 官方提交：`duckbench submit sprint submissions/p15-finish-cont/submission.json --parent wdio7jqumw0d`；
  attempt **`h777dr76ypoo`**：官方 result **2.165 s**（回执 3 位小数；全精度 rivals 记录 2.1650885104136512），
  24/24 完赛，worst 2.215，**board_rank 1 of 12**，better than 99% of 103 attempts。
  同行：#2 quacker-yyc 2.169、#3 bonuck 2.171；p14 前作 2.170207；p13 2.17737。
- 回执原始 JSON：`experiments/seesaw-rl-2026-12-19/attempt_h777dr76ypoo.official.json`（sha `cac1d1f9…`）；
  榜快照 `leaderboard-sprint-2026-12-20.json`（sha `cd32210e…`）。

## 2. 预注册判据对照

| 判据（结果前冻结） | 实测 | 档 |
|---|---|---|
| 8-39/40-71 best-half bootstrap 95% CI 不跨零（方向快）+ 方向一致 | −5.10 ms / −5.49 ms，均 CI<0 | PASS |
| DNF 如实报告 | 0/0 | 合规 |
| 两面板全过才提交 | 全过 → 提交 | 合规 |

## 3. 对既有结论的影响

- K92 §2 的「p15 IN_FLIGHT，无数字结论」→ 由 K103 取代（实际已完成、已提交、#1）。
- `CLM:sprint:p14-chain-2026-12-20` 的「board #2 差 #1 1.05 ms」是 05:54 快照的历史事实，不改。
- K92 登记后 RESULTS.md 追写了 p15 结果段（sha 964da850… → 8314bd3b…），20 条旧引用 drift；未自动愈合。
- 「更多 PPO 步数（同配方续训）继续改善 finish 一致性」在本次 45 min 剂量上得到方向性支持（本地双面板 PASS，官方 #1）。

## 4. 未解释的残余

- 面板复用（8-39/40-71 已用）；本地增益不是独立确认，官方 hidden 24 seeds 才是排名依据。
- 领先余量小：官方 #2 与 #1 差 4.07 ms，#2 quacker 的 worst 30.00（有 DNF）而我们有 24/24 完赛。
- 单次续训剂量（45 min）上的效应；训练随机性未分离。

## 5. 下一步与停机规则

- 已 #1：无提交需求。继续链（p16）需新预注册 + 新授权；边际收益与过拟合/面板复用的风险由你裁决。
- 停机：保持当前 entry `h777dr76ypoo`，不因「已登顶」追加实验。
