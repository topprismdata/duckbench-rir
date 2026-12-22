# Brood B①② 实测记录（2026-12-22 01:3x–02:1x）

基线 v13 复现（今日）：medium 12–4 75%（与 r16 一致）；G4 24–39 38%（与 r12 一致）。
G4 摔倒归因（双侧修正：duel 中我方恒在 events.a；r12 存档 21 次摔倒 / 15 场直接致败）：
seek_r 6、raid 5、seek_l 3、tow 3、acquire 2、seek 2；多数摔在节点进入后 0.1–1.0 s（全速 raw→转向/带线切换）。
机制依据：crumb-chaser@1 card 明载 vx 0.6 + wz -0.6/-1.0 摔 3/16 seeds；house-hard raid 自带
`vx choose(|bearing|>0.6, 0.1, 0.6)` 转弯降速。

## B① 摔倒治理（单变量，medium 16 轮）
| 臂 | medium | 摔倒 | G4 64 轮 |
|---|---|---|---|
| fg_raid_vxslow（raid 转弯降速，house-hard 模式） | **14–2 88%** | 1 | **28–36 44%**，fall_count 21→6、先摔致败 15→3 |
| fg_raid_wz_gain1 | 10–6 62% | 3 | — |
| fg_seek_cmd_vx045 | 9–7 56% | 5 | — |
| fg_seekturn_wz04 | 6–10 38% | 7 | — |
| fg_tow_vx015 | 11–5 69% | 2 | — |
| fg_tow_steer_slow | 8–8 50% | 2 | — |

## B② 未测旋钮（单变量，medium 16 轮 → G4）
| 旋钮臂 | medium | G4 64 轮 |
|---|---|---|
| k_tow_gain_2 | 12–4 75% | **29–35 45%** |
| k_tow_gain_4 | 12–4 75% | 20–44 31% |
| k_tow_entry_2 | 12–4 75% | 25–39 39% |
| k_tow_entry_4 | 12–4 75% | — |
| k_seek_raid_0.3 | 13–3 81% | 24–39 38% |
| k_seek_raid_0.8 | 12–4 75% | — |
| k_acquire_cap_4 | 11–5 69% | — |
| k_acquire_cap_8 | 11–5 69% | — |
| k_seek_turn_0.3 | 12–4 75% | 24–39 38% |
| k_seek_turn_0.5 | 12–4 75% | 23–41 36% |
| k_seekturn_vx_0.04 | 13–3 81% | 24–39 38% |
| k_seekturn_vx_0.10 | 12–4 75% | 24–39 38% |

单变量上限：G4 45%（k_tow_gain_2）/ 44%（fg_raid_vxslow）。

## 合并候选 + 底盘 A/B
| 候选 | medium | G1 | G2 中位（锚 36.7） | G3 最慢胜（锚 45.5） | G4（锚 60%） |
|---|---|---|---|---|---|
| v13 基线 | 12–4 | 8/8 | 43.95 FAIL | 58.4 FAIL | 38% FAIL |
| **c_v15_comb**（fg_raid_vxslow + tow_gain_2） | 13–3 81% | 8/8 | 39.6 FAIL | 54.7 FAIL | **33–31 52% FAIL** |
| **c_v16_chase**（v15 + house-hard 式连续 chase seek，删 seek_l/r 底盘 delta） | 14–2 88% | 8/8 | **36.6 PASS（边际）** | 56.2 FAIL | 32–32 50% FAIL |

- v15 G4 摔倒数（run.json fell_count，基线 21）= **8**；31 败 = **30 场无摔**（acquire 12、tow 7、drop 6、raid 4、seek_r 1）+ **1 场先摔致败**（tow 1）。（早前按 brief 文本逐节点求和得 6，遗漏 "…3 more" 截断节点；以 run.json 为准。）
- v15 G4 胜局中位 31.0 s（32 场 4-home 胜），最慢 49.0 s。
- 底盘 A/B：house-hard 连续 chase 换进 seek（v16）medium 升 88%、G2 触线，但 G4 50% 不优于 v15 52%——底盘 delta 不叠加。

## v15 组合网格（12 臂，seeds 8-39 G4）与校验带（40-71；项目级在延迟 sprint 已消费，brood duel 未用过 40+）
| 臂 | G4 seeds 8-39 | 校验带 seeds 40-71（非盲测） | 合并 128 轮 |
|---|---|---|---|
| v13 基线 | 38% (24-39) | 39% (25-38) | 38.3% |
| c_v15_comb | 52% (33-31) | 42% (27-35) | 46.9% |
| c_v16_chase | 50% (32-32) | 39% (25-35) | 44.5% |
| x15_seekraid_08（v15 + seek raid 0.5→0.8） | **64% (41-23)** | **47% (30-34)** | **55.5%** |
| x15_towentry_4 | 55% (35-29) | — | — |
| x15_seekraid_03 | 53% (34-30) | — | — |
| 其余 8 臂 | 34–52% | — | — |

- 选臂偏差警告：x15_seekraid_08 在选臂集（8-39）64% 但校验带（40-71）47%，合并 55.5% < 60% 门——诚实最优仍为 **FAIL**（差 4.5pt）。
- x15_seekraid_08 medium：13–3 81%，G1 8/8，G2 中位 39.6 FAIL，G3 最慢胜 54.7 FAIL。
- 验证种子口径更正：seeds 40-71 的"已消费"证据全部来自**延迟 sprint 面板**（K92「spent fresh panel」、K102/K103 复用；duckbench-guide 把 40-71 定为 confirm 带）；**mamas-brood duel 从未用过任何 40+ 种子**。准确表述：对本批 brood 选臂未读（有效反选臂偏差证据），但项目级 40-71 在延迟 sprint 已消费——不写「真正留出/此前未使用」，也不写成 brood 层面「已消费面板」。
- 协议约束（若继续验证）：40-71 在延迟 sprint 已消费（K63/K103，不再二次消费做 confirm）；72-103 亦已被 sprint p12 lead 消费（K92）；brood duel 未用过 104+（先查消费台账再定新段）。
- **trade-off（必须与 64% 同写）**：x15_seekraid_08 是部分回退摔倒治理换来的——seek raid 触发 tail_dist 0.5→0.8 放宽，raid 入场增多 → 偷取胜利增多，同时 fall_count 8→**20**、先摔致败 1→**8**（基线 21/15）。B① 的叙事（摔倒治理兑现 21→6~8）与这个获胜候选有张力：它靠更激进偷取赢回来一部分。
- x15_seekraid_08 含 1 场 60s 超时胜（more_crumbs，seed 17）→ 慢于 G3 锚 45.5。
- **文本摘要口径 quirk**：brief 末行 "41–21" 是 W–对手胜 场数（不含 2 场双方超时皆负）；官方 record 为 wins 41, losses 23, draws 0（both-lose 计 loss）。以 **run.json record 为准**（41-23 / 64%）。
- 口径纪律：medium 16 轮（弱对手）与 G4 64 轮（hard）分列，medium 名次不迁移（k_seek_raid_0.3 与 k_seekturn_vx_0.04 均 medium 81% → G4 38%）；v15 52% 与 v16 50% 在 64 轮配对内差 1–2 场为噪声级，不作定论胜者——可外推结论仅：摔倒治理兑现（fall_count 21→6/8，先摔致败 15→1/3）与 G4 38→47–52%。
- 归因口径：上面节点名 = 摔倒事件发生时所在节点（当时节点），非因果节点；多数摔倒 prev_dwell=0.1s，可能由上一节点全速段起势——干预点以实证臂对照为准（raid 转弯降速确实把 fall_count 从 21 降到 6）。
- 单变量臂有效性核对：fg_seek_cmd_vx045 改的是 `command` 字段（警告 applied vx 0.45，非惰性）；改 `params.vx` 的 seek 臂不存在（seek 唯一 vx 改动走 command）。
- 过程缺口（如实）：本批 18+2+12 臂的清单与晋级规则**未预先写进 run 记录**（探索性），晋级靠 medium 名次 → 已实证不迁移且 x15 网格出现选臂偏差（64%→校验带 47%）。后续批次：先落臂清单+晋级规则+medium 噪声底（±1–2 胜）再跑。
- G1-G3 复算（run.json，medium seeds 0-7 双侧 16 轮；G2/G3 取 4-home 胜局时间）：v13 8/8、43.96、58.4；v15 8/8、39.62、54.66；v16 8/8、36.64、56.22；x15_sr08 8/8、39.62、54.66；fg_raid_vxslow 8/8、41.72、51.68。

## 门判定（对照 ACCEPTANCE.md 冻结草案的外部锚，未改门值）
- G1 PASS；G2 v15 FAIL（v16 边际 PASS）；G3 FAIL；G4 best 52% < 60% FAIL。
- 结论：B①② 完成，未达全门（best honest G4 = x15_seekraid_08 合并 55.5% < 60%）。后续 ③重冻结需用户签字；门值未动；提交（⑤）未做。
- 产物追加：x15 网格 brood-r1/runs/x15_g4/*.md；校验带 brood-r1/runs/validation/*.md。
- 产物：brood-r1/arms/*.json（18 单变量 + c_v15_comb + c_v16_chase + 12 x15 网格未跑），
  runs/arms_medium/*.md，runs/arms_g4/*.md；生成脚本 brood-r1/make_arms.py。
