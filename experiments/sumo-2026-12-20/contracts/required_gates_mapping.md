# REQUIRED_GATES 与冻结合同的逐项对应（R3c 版：两套名册，不再混写）

## 名册一：SELECTION 准入（final_task_guard.REQUIRED_GATES，12 项）

全部来自 gate_contract G1-G5 的 SELECTION 门（8-63 禁用、池 132-167、72 轮/面板）；由 score_panel.gate_verdicts 生成，arm_admission.ckpt_green 聚合。G_research / G6 / Δd **不在名册**（结构上无法进入：它们不产出 pass_ 字段）。

| 名册项 | 冻结来源 | 生成点 |
|---|---|---|
| camper.fixed_bar | G1 ≥113 hp（0.78472） | gate_verdicts('camper') |
| camper.non_degradation_pts | G1 AND ba60 同批 hp | 同上 |
| camper.non_degradation_falls | G4（camper 桶） | 同上 |
| camper.G5 | G5_timeout 冻结算法（camper） | g5(cand, base) |
| camper.parse_integrity | R1-07/R2-06 枚举+一致性（含 provisional 标志） | score_run/gate_verdicts |
| hard.* 五项 | G2 ≥121 hp（0.84028）+ 同上四项（hard 面） | 同上 |
| h2h.fixed_bar | G3 ≥80 hp（0.55556，工程准入） | gate_verdicts('h2h') |
| h2h.parse_integrity | 同 parse 契约 | 同上 |

## 名册二：FINAL 部署（arm_admission.gf_verdicts，12 行）

来自 gate_contract.G_final 表 A（池 232-263、64 轮/面板、与 ba60 配对）——**不复用 SELECTION 固定阈值**（113/121/80 hp 明确不搬）：

| FINAL 行 | 判据 |
|---|---|
| G_F_input_integrity | camper/hard 两面 rounds 与基线完全配对（缺失→整体 False） |
| G_F.camper.hp_noninferior | cand hp ≥ ba60 配对 hp |
| G_F.camper.falls_noninferior | falls/round ≤ ba60 |
| G_F.camper.red_zone_noninferior | red_zone 负轮 ≤ ba60（**R3c 显式补上**） |
| G_F.camper.G5_timeout | 冻结 G5 算法（base=ba60 配对） |
| G_F.hard.*（同上四行） | 同上（hard 面） |
| G_F.h2h_hp_min | h2h hp ≥ 64（128 hp 满分的 0.50） |

gf_green(rows) = 全部 pass_ 且无 provisional/inconclusive；submit_allowed 只消费 gf_green（FINAL）+ REQUIRED_GATES（SELECTION）两组结果。

## R4-01 附录（2026-12-20）：正式阶段的记录路径锁定

launch.sh 在 stage-ctrl/stage-r1 上拒绝任何 SUMO_RUN_RECORD 覆盖（路径必须 = run_record.json，
P1-R4-01 的重复发射绕过已封死）；只有 --dry-run 允许 preview 重定向。实跑证据：
dry-run 正常（override 生效于 preview）；stage-ctrl 带 override → exit 2。
