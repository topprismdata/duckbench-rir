# Sprint R9 — forward-clip 2.5 → 2.8 双臂 — 结果（2026-12-15）

按 prereg.md 冻结判据结算。两臂均有效（全剂量 ~20.5M 步、stopped:minutes、32/32 完赛、导出权重
非 warm-start：A=ee49ddd4…、B=ec278852…、warm=dd1af460…）。面板 8-39 官方 CLI，确定性仿真。

| 策略 | result (best 16/32) | worst | falls | vs 现任组装体 |
|---|---|---|---|---|
| 现任组装体 r7_dg11r_finish（同日重跑基线） | 2.2210 s | 2.327 | 44 | — |
| A 臂 clip 2.5 续训对照 | 2.2440 s | 2.293 | 32 | +18.5 ms（6/26 胜） |
| B 臂 clip 2.8 候选 | 2.2510 s | 2.310 | 47 | +26.5 ms（3/29 胜） |

配对读数（逐 seed）：
- B − A：median **+9.0 ms**，mean +9.4 ms，9/23 胜 → B 不优于 A
- A − 现任：median +18.5 ms → 续训 30 min 本身有代价（A3 模式复现：warm-start 策略在新奖励下从首 ckpt 即退化）
- 两臂 TS 带读数也均劣于各自 start（2.23 → 2.24）

## 判定：HOLD（按 prereg §3 冻结规则）

- EXPLOIT 需 B−A<0：未达（+9.0 ms）
- DOSE 需 A 胜现任：未达（A 比现任差 18.5 ms）
- HOLD 成立：**clip 梯 2.5→2.8 关闭，该进度项不是约束**
- 机制读数（B 胜时才要求）：不适用

## 机制注记

两臂的续训本身都退化（A 臂即零改动奖励的续训也 +18.5 ms），说明 30 min 续训在这个
warm-start 血统上是净负的；即便 clip 2.8 有真效应也会被续训代价淹没。下一杠杆必须换面
（奖励面重设计 / 装配确认 / 或接受 2.22 现状），单旋钮 clip 空间已关。

产物：panels/r9_clip25a_8-39.json、panels/r9_clip28_8-39.json；head_pitch 线另行关闭
（experiments/headpitch-scan-r7-2026-12-15/RESULTS.md：8-39 的 −8ms 在 40-63 反转为 +4ms，
winner's curse，保持 0.60）。

## 同结构装配对照（补跑，2026-12-15）

主面板读数是单节点 `run` 导出 vs 两节点 drive+finish 组装体，结构混叠。补跑同结构装配：
两臂权重绑 `drive`，`finish` 用 r7 的 finish 权重（mv_ce82786c9824），program.json 字节与现任相同，
panel 8-39：

| 装配体 | result | worst | vs 现任组装体（配对 median） |
|---|---|---|---|
| A asm（clip 2.5 on drive） | 2.2270 s | 2.279 | +5.5 ms（13/19 胜） |
| B asm（clip 2.8 on drive） | 2.2380 s | 2.438 | +13.5 ms（8/24 胜） |
| 现任组装体 | 2.2210 s | 2.327 | — |

B−A（装配体）= **+10.5 ms**，与单节点读数的 +9.0 ms 同向同量级。

两种口径都维持 HOLD：B−A ≥ 0 且 B 不胜现任。续训代价的干净证据以同结构 TS 读数为准
（start 2.23 → trained 2.24，两臂同）；装配体上 A−inc 的 +5.5 ms 混合了结构对齐后的剂量成本，
不单独归因。判定不变：**HOLD，clip 梯 2.5→2.8 关闭**。


## 勘误/口径澄清（2026-12-17，append-only，不改写上文）

上文 `6/26 胜`、`3/29 胜`、`9/23 胜`、`13/19 胜`、`8/24 胜` 的写法是「胜场 / 负场」（和均 = 32），
不是「胜场 / 非平局数」，分母无缺失。按面板 8-39 全 32 seed 的 `result` 列复核配对 B−A：
中位 **+9.0 ms**、均值 +9.4 ms、B 更快 **9/32**（= 9 胜 23 负，复现原文 9/23）；
`milestones.finish_t`（未取整）中位 +8.98 ms、9/32 胜；`finish_t`（2 位取整，11 对相等）
中位 +10.0 ms、3/21 非零胜。装配 B−A（`result`）中位 **+10.5 ms**、6/32 胜。
判定方向不变（B 不快于 A ⇒ HOLD）。详见 `experiments/sprint-research-2026-12-16/CLOSEOUT-ARCHIVE-2026-12-17.md §2`。
