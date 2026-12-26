# PREREG — RLR3 C 层去混杂补跑（C0-3tier，2026-12-27 冻结于点火前）

**背景**：RESULTS-C.md §3 记录 C0 as-run 实际用 `baseline.py`（2 档对手 easy+medium），
C1 用 `c1_carryinit.py`（导入 c0_control：3 档 easy+medium+hard + carry-init 2 只）。
C0 vs C1 差两个维度（对手池 + carry-init），carry-init 孤立效应未测。

**本次补跑（单臂）**：`mamas-brood-c0-3tier`
- config：`duck-rl/configs/mamas-brood/c0_control.py`（sha256 dc015dd331cffdef…，baseline 原 reward + 3 档 OPPONENT）
  - 与 C1 的唯一差别：未设置 `DUCKBENCH_CARRY_INIT`（wrapper 显式 unset；= stock reset）
  - 与 C0 as-run 的唯一差别：OPPONENT 多一档 house:hard
- label：`mamas-brood-c0-3tier`；seed 1301；minutes 120；init `home/runs/mamas-brood-formal1/ckpt-10002432.pt`
  （md5 4bc53ec24aaea7eb37ddcbf5da278320，与 C0/C1 相同）
- 导出规则：train.py 原生 TS_EVAL select=best（与 C0/C1 相同）

**对比合同（预注册）**：
| 对比 | 隔离因子 | 说明 |
|---|---|---|
| C1 − C0-3tier | carry-init（开 vs 关） | 同 3 档对手池、同 reward、同 init/seed/minutes；**主检验** |
| C0-3tier − C0 as-run | 对手池（3 档 vs 2 档） | 同 reward/init/seed；次检验（描述性） |
| C0-3tier − D0/D1 | 锚点 | D0=stock walk，D1=formal1 move（已跑，不重跑） |

**门禁（官方 CLI simulate，唯一真源）**：
- 输入：`submissions/mamas-brood-c0-3tier/submission.json`（duck-strategy/1，带 moves/command/pin）
- 档位：house:easy、house:hard
- 池：calibration seeds 400–431（64 rounds/档）、CONFIRM seeds 116–179（128 rounds/档）
- 隔离：`DUCKBENCH_HOME=/tmp/gate-iso-home`、`DUCKBENCH_NO_UPLOAD=1`、`DUCKBENCH_SYNC_DETACHED=1`
- 口径：winrate（≡pts/round，mamas-brood v2 实测等价）；配对 CI = seed 簇 bootstrap 10000 重采样 rng=20261227（与 RESULTS-C 同法，已复算对上）
- 判读：Δ 点估计 + 95% CI；CI 不含 0 判显著。G-COMP 门槛（easy≥70%、hard≥55%）按冻结表并列披露，不因本补跑更改。
- 训练有效性：stats.json learner.requested==learner.name=='mlx' 且 fallback None；日志行 `duel: ... house:easy x1, house:medium x1, house:hard x1`；不满足 ⇒ VOID。
- HOLDOUT 零消耗；不上报/不提交。
