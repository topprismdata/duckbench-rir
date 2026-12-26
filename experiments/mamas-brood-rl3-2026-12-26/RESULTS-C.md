# C 层结果 + 执行偏差纠正（2026-12-27）

PREREG：RLR3-PLAN-v3.2 §6.2（C0/C1）｜门禁：官方 CLI simulate winrate（≡pts/round），校准池 seeds 400–431 (64r/臂/档) + CONFIRM 池 seeds 116–179 (128r/臂/档)｜配对 CI = seed 簇 bootstrap 10000 重采样 rng=20261227

## 0. 执行记录与纠正（必须先读）

- **计划**：C0 = `configs/mamas-brood/c0_control.py`（baseline 原 reward + R2 三档对手池，隔离 reward 单 delta）；C1 = c1_carryinit.py（C0 + carry-init 2 只，`DUCKBENCH_CARRY_INIT=2`）。
- **实跑**：wrapper `/tmp/c0c1-wrapper.sh` 的 C0 行指向 **`baseline.py`**（2 档对手 easy+medium），不是 c0_control.py。时间线：wrapper 写于 23:43，c0_control.py 写于 23:48，00:49 重启时只改了配置/装订未改 wrapper 命令行 → C0 的对手池修正 **从未生效**。
- **纠正**：此前口头声明“C0 已修正对手池 / ts_eval 含 house:hard”对 C0 **不成立**。C0 的 ts_eval 全程 n=64（16 seeds×2 side×2 档=64 rounds），per-opponent = easy 0.812 / medium 0.375，**无 hard**；C1 为 n=96（16 seeds×2 side×3 档），含 hard 0.031。
- **C1 不受影响**：C1 用的 c1_carryinit.py 导入 c0_control（3 档），启动日志确证 `[carry-init] pre-joined 2 duckling(s) into slot 0`。
- **按实跑配置，C0 反而精确匹配冻结定义 P2-V2-03**（"formal1 原 reward 等步数续训"，含其原对手分布 easy+medium）——formal1 的 ts_eval 正是 2 档 64r。但这是巧合而非执行正确。

## 1. 门禁（官方 CLI，同池同种子，与训练对手池无关）

| 臂 | 定义 | easy cal (64r) | easy confirm (128r) | hard cal (64r) | hard confirm (128r) |
|---|---|---|---|---|---|
| d0 (P0-W stock walk) | 原生基线 | 53.1% | **57.8%** | 18.8% | 8.6% |
| d1 (formal1 move) | D1 主程序基线 | 20.3% | 20.3% | 3.1% | 5.5% |
| **c0** | formal1 原 recipe 续训 120min（实跑 2 档） | **68.8%** | **73.4%** | 9.4% | 5.5% |
| **c1** | C0 + carry-init 2 只（实跑 3 档） | 43.8% | 45.3% | 6.2% | 8.6% |

（数字与 RESULTS-CONFIRM 的 base/D1 锚点逐项一致：base=57.8/8.6, D1=20.3/5.5 ✓）

## 2. 配对统计（seed 簇 bootstrap，rng=20261227）

| 比较 | 档 | 池 | Δ | 95% CI | 显著 |
|---|---|---|---|---|---|
| **c0 − d1** | easy | confirm | **+53.1pp** | [+42.2, +63.3] | ✓ |
| c0 − d0 | easy | confirm | +15.6pp | [+3.1, +28.1] | ✓（但未过 70 门） |
| c1 − d1 | easy | confirm | +25.0pp | [+14.8, +35.2] | ✓ |
| c1 − d0 | easy | confirm | −12.5pp | [−23.5, −0.8] | ✓ 变差 |
| **c1 − c0** | easy | confirm | **−28.1pp** | [−38.3, −18.0] | ✓ **混杂，见 §3** |
| c0 − d1 | hard | confirm | ±0.0pp | [−5.5, +5.5] | ns |
| c0 − c1 | hard | confirm | −3.1pp | [−8.6, +2.3] | ns |
| c0 − d0 | hard | confirm | −3.1pp | [−8.6, +2.3] | ns |
| d0 − d1 | hard | confirm | +3.1pp | [−3.1, +9.4] | ns |
| c0 − d1 | hard | cal | +6.2pp | [−1.6, +14.1] | ns |
| c1 − d0 | hard | cal | −12.5pp | [−21.9, −4.7] | ✓ |
| d0 − d1 | easy | confirm | +37.5pp | [+26.6, +48.4] | ✓ |

## 3. 混杂声明（关键）

- **C0 vs C1 差两个维度**（对手池 2 档 vs 3 档 + carry-init 开/关）→ **"carry-init 降低 easy（73→45）"是混杂的**，carry-init 的孤立效应 **as-run 未测**。
- **跨臂 TS 峰值不可比**：C0 峰 0.594（2 档/64r 分母）vs C1 峰 0.229（3 档/96r，含 hard）——不同对手池/分母，禁止直接比较峰值。
- C1 训练 1/3 回合打 hard（3 档），C0 没有；hard 项的引入本身就会消耗训练信号。

## 4. 崩缩观察（两臂均复现，但需区分）

- **C0**（曲线 31 点，2 档）：峰 0.594 @8.0M → 首次 0 在 18.5M；19.5M 一个 0.031 闪烁；此后 13 连 0 至 37.6M（共 14 个 0 + 1 个闪烁）。best-by-TS = ckpt-8003584。
- **C1**（32 点，3 档）：峰 0.229 @4.75M → 12.5M 起 0（共 23 个 0）；44.0M 一个 0.010 闪烁；末态 49.6M。best-by-TS = ckpt-4751360。
- **崩缩在两种对手池下都出现**（C0 2 档崩、C1 3 档崩）→ "先逼近后崩"是训练动力学问题，与对手池无关。但两臂都受 "best-by-TS 选择"影响：导出门禁的是峰值 ckpt，不是末态。

## 5. 门禁裁决（G-COMP）

- easy：C0 73.4%（confirm）**≥70%** ✓；C1 45.3% ✗
- hard：C0 5.5% / C1 8.6%（confirm）**≪15% STOP 线** ⇒ **G-COMP 不通过**（hard 全在 STOP 线下）
- 裁决：**C 层 as-run HOLD**；carry-init 效应未测（需去混杂），不得声称"carry-init 有害"或"有益"。
- 未发现可晋级候选；HOLDOUT 零消耗维持。

## 6. 遗留与建议（需 owner 决定）

1. **去混杂补跑**：`2 档 + carry-init`（or `3 档 无 carry-init`）2h — 才可分离 carry-init 效应。若做，C0 应真正跑 c0_control.py（3 档）以匹配 R2 对照设计。
2. wrapper 修正：C0 行改 `--config configs/mamas-brood/c0_control.py`。
3. gate 工具用法：strategy 文件（duck-program/2 裸节点）不驱逐 raw-host move；**必须用 train.py 导出的 `submissions/<label>/submission.json`**（duck-strategy/1，带 moves/command/pin）作为 `duckbench simulate` 输入。
4. 本表的数值来源：16 个官方 CLI run（iso-home `/tmp/gate-iso-home/runs/`），逐 seed 明细来自各 run 的 `match.episodes`。

## 7. carry-init 作用域核查（2026-12-27 追加）

- hook 位置：`duck_rl/duel.py` 的 `DuelWorld._begin`（经 `reset()` 调用），Python 训练 rollout 专用。
- ts_eval 走 `node ts/eval.ts`（`bridge.py:56-70`），**不经 Python `duel.py`**；全仓 `DUCKBENCH_CARRY_INIT` 仅 Python 本地读者（patch 本身）。
- 实证：`/tmp/c0c1-train.log` 中 `[carry-init] pre-joined` 打印 22463 次（≈ C1 训练 reset 次数，非 eval）。
- 结论：**C1 的 ts_eval 曲线与门禁 sim 均为标准 reset**，与 C0/锚点同口径；不存在 eval 分布错配。C0 vs C1 的 easy 差异仍按 §3 属于"对手池+carry-init 两维混杂"，非评测口径问题。
