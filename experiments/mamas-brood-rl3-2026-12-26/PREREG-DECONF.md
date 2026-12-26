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

## Addendum（2026-12-27 06:50，点火后、结果前；未触碰任何结果）

- **R2 臂补测**：C0-3tier 跑完后同池同种子追加 `mamas-brood-rl2-pbrs`（3 档 reward 臂，submission.json 存在）4 个 simulate
  ⇒ 与 C0-3tier 构成 reward 单 delta 对照（同 3 档池）；R2 原门禁只在 rl2 的 seeds 8-39/0-31 跑过，本池为新数字。
- **PROGRAM 注记**：formal1 原快照 PROGRAM=`programs/mamas-brood-train.json`（carry 2）；baseline/c0_control/C1/R2
  全部用 `programs/mamas-brood-train3.json`（carry 3）——「formal1 原配方续训」的准确含义是「原 reward + train3 程序底座 + formal1 权重 init」，与 R2/C1 同构；全臂（含锚点 d0/d1 的 train3 策略）同程序，单变量性不受影响。
- **步数不可比声明（第三混杂维）**：同 120min wall-clock 下各臂步数不同：R2 24.24M、C0 as-run 37.64M、C1 49.58M
  （init 同为 10.0M）。因此 C0-3tier−C0 as-run 的对手池效应里会混入步数预算差（若 C0-3tier 步数与 C1 接近而与 C0 as-run 不同，需在比较时并列各臂 end steps）；C1−C0-3tier 为同时段同步数，不受此影响。RESULTS 表逐臂记 end steps。
- **启动方式**：launchd `com.duckbench.mamas-c0-3tier`（wrapper 从 experiments 目录读，入库）；无 decision permit（与 C0/C1 同模式），授权 = owner 2026-12-27 指令「去做去混杂补跑」；训练环境为 launchd 裸环境（无 DUCKBENCH_HOME），门禁段显式 export 隔离 home。
