# Prereg — sumo board-aligned arm (2026-12-14)

## 为什么这条臂不是又一遍 house-bot
知识库两次登记了同一失败模式（非推断）：
- `OBS:sumo:hard-40min-gate-hard` / `-rank-lesson`: 本地 gate hard 84%（54/64）→ 榜面 1404, rank 8；"本地 TS 0.816→0.863、gate 72%→84% 未转化为榜上增益"
- `CLM:sumo:m1-local-vs-baseline`: 本地 hard 84% 胜率 → 官方 1391, rank 8 of 8；"house-bot 收益不能解释 player-board ratings"
- 今晚 v7: 本地 hard +10.3pp → 榜面 1–5、1–5

机制：榜面实际对手**弱于** hard bot（v6 榜面 57.7% vs 对 hard 26.3%）。

## 单变量
相对 `configs/sumo/baseline.py` 只改 **OPPONENT**：`house:easy` → `[(house:medium,0.5),(house:hard,0.5)]`，并显式 `EVAL_OPPONENTS=[medium,hard]`。
程序（programs/sumo-roles.json）、训练节点（home/face/push/find）、奖励、LR、warm start（alpha_walking）全部不动。

## 预期观测
- 在 hard 不显著退化（不劣于 baseline 起点 0.323 pts/round 的 90%）
- 在 medium 维持 ≥0.80 pts/round（baseline 0.850）
- 判据以**两档同权的最小值**为准（board 混合 vs 单档极值）

## 反证条件
- medium <0.75 或 hard <0.29 ⇒ 否定"混合场能兼顾"的假设
- SIGTERM/截断 ⇒ INVALID

## 纪律
- 训完**只在本地验证**（house 两档 + 8-63 面板），不提交
- 提交与否另行请示（本挑战 entry 替换不可逆、日限位一次）

## 预算（待 owner 注册；GOV-1）
需要 owner 在 `~/.local/state/duckbench-rir/graph-decisions/plan-budgets.json` 注册 `sumo-board-aligned`（建议 60 min）。
**agent 不得写该文件**（GOV-1；表单选 60 只是期望值）。未注册前不 freeze、不训练。
