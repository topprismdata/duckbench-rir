# Sprint 奖励反事实审计 · 证据包（2026-12-10，E09 Task 2 / BLK-04 首跑）

本目录是 `campaign_id = e09-reward-audit-2026-12-10` 的**证据包**。它是本仓内该次审计的
唯一权威字节来源；`duck-rl/home/evals/e09-reward-audit/` 只是运行工作目录，**不是**证据来源。

审计对象：E09 冻结 plan `duck-rl/docs/plans/2026-12-10-e09-sprint-launch.md` 的 **Task 2
（BLK-04）**——"在不改训练奖励的前提下给历史/改动轨迹打分"，其范围由 Task 3 第 62 行给出：
"Use Task 1 and 2 for sn3/A1/B1 on 8–15"。

## 结论摘要（机器可核，见 `provenance.json`）

- **逐步 reward vs 前向速度**：三臂一致为**正相关** —— sn3 `r=+0.197`、A1 `r=+0.193`、
  B1 `r=+0.197` ⇒ 探针冻结判据："reward RISES with speed（步级与速度对齐）"。
- **跨臂 H-R1-OBJECTIVE（plan 措辞：更快且更早完赛的干净轨迹是否反而拿到更低回报）**：
  **0 inversions / 8 pairs** ⇒ 在本池上**没有**出现这种奖励排序反转。
- **跨臂 H-R2（跌倒分层）**：**0 pairs**（三臂在 8–15 上均不跌倒）⇒ 该分层**不可判定**。
- 探针自身裁决键 `UNRESOLVED` 指"无跌倒 ⇒ 无对比"，**不是**"速度对齐性未判定"。
- 跨臂打分的前提已核：三臂两个 config 的 `REWARD_PARAMS` **完全相同**
  （`w_metric=2.0, w_prog=3.0, w_finish=5.0, w_time=0.5, fall_pen=2.0, w_head=0.5, w_smooth=0.1`），
  仅 `DESIRED_KL` / `WARM_MLP`（优化器侧）不同 ⇒ 跨臂奖励打分有效（工具在不一致时 fail-closed）。
- **episode 账**：3 臂 × 8 种子（dev 池 8–15）= **24 次重放**；新训练 **0** 步；未动权重；
  未提交；非官方计分口径（Python 环境重放，与 TS 计分无关）。

## 文件与生成器（产物 / 生成器 / 复现）

| 文件 | 是什么 | 谁生成 | 怎么复算 |
|---|---|---|---|
| `three-arm.json` | 审计原始输出（逐臂逐步对齐、分层、跨臂 H-R1/H-R2、H-R1-OBJECTIVE、轨迹表） | `tools/e09_reward_audit_three_arm.py --seeds 8-15` | `.venv/bin/python tools/e09_reward_audit_three_arm.py --seeds 8-15 --json <out>`（**再花 24 次重放**；固定种子 + 冻结物理/config/program，重放确定性） |
| `provenance.json` | 生成器 / config / 策略 / plan 的 sha256、逐臂统计、episode 账、工具语义注记 | 同一次运行 | 随 `three-arm.json` 一起产出；digest 见 `MANIFEST.sha256` |
| `MANIFEST.sha256` | 包内每个文件的 sha256 | `sha256sum` | `sha256sum -c MANIFEST.sha256` |

## 工具语义注记（结论之前先读）

- `probe.analyze_contrast` 的 **H-R1** 统计的是"当前奖励与**替代奖励**（去掉跌倒剩余时间项）
  对同一对的排序是否相反"。替代奖励只在 `fell>0` 处与当前奖励不同 ⇒ 在 **clean_finish 分层上
  当前 ≡ 替代**，故该工具的 H-R1 在该分层**结构恒为 0**，无法回答 plan 措辞里的"排序反转"。
- 本包因此**并列报告两个口径**：工具自身的 H-R1/H-R2，以及按 plan 措辞直接计算的
  `hr1_objective_inversions`（同 seed 内、更快且更早完赛的干净轨迹里，当前折扣回报更偏好
  **较慢**者的对数）。**未改动既有探针的实现**（冻结 plan），只是并列报告。
