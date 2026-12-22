# Brood B′ 第 1 轮预注册 — acquire 簇（2026-12-22，结果前冻结）

底座：`c_v15_comb.json`（v15 = raid 转弯降速 + tow gain 2；canonical 内容即 r18 产物）
对比基线：v15 G4 8-39 = 33–31（52%）；v13 = 24–39（38%）

## 证据依据（r18 run `20261222-010947-2e40ff`，v15 G4 64 轮）
- 31 败中 12 场结束于 acquire 节点；败局在 acquire 均时 2.46 s（胜局 1.25 s）。
- 盲区（stray_dist=5）行为循环：seek rule4 `brood<0.5 and stray_dist>4 → acquire` 先于转向规则触发
  → acquire 原地自旋（vx=0, wz=0.6, cap t_state>6 ≈ 206° 不足一圈）→ seek 0.1s → 立回 acquire。
  64 轮内 123 次 0.1s seek↔acquire 交替；seed 21 于 20.56 s 对手吃完时我们刚入 acquire。
- 结论：败因是盲区自旋耗时间，而对手在同时收集；干预面 = 盲区行为（自旋/前进覆盖/扫描弧/偷取触发）。

## 臂清单（单变量，基于 v15；每臂恰好一处 delta）

| 臂 | delta（相对 v15） | 意图 |
|---|---|---|
| a1_acq_fwd010 | acquire params vx 0→0.10（保持 wz 0.6） | 边扫边走，覆盖地面 |
| a2_acq_fwd019 | acquire params vx 0→0.19（z=0.19 上限） | 最大速度螺旋扫 |
| a3_seek_blind_2s | seek rule4 `brood<0.5 and stray_dist>4` → 加 `and t_state>2` | 盲区先全速直行 2s（raw 0.54m/s）再扫 |
| a4_seek_blind_1s | 同上但 `t_state>1` | 直行 1s 变体 |
| a5_acq_raid_10 | acquire raid 触发 `tail_dist<2` → `<1` | 少追远处尾（更聚焦） |
| a6_acq_raid_30 | acquire raid 触发 `tail_dist<2` → `<3` | 更早转入偷尾 |
| a7_acq_wz_neg | acquire wz 0.6→-0.6 | 反转扫描方向（场地/对手非对称试探） |
| a8_acq_cap_105 | acquire `t_state>6` → `t_state>10.5` | 完整 360° 扫描（2π/0.6=10.47s） |
| a9_acq_cap_35 | acquire `t_state>6` → `t_state>3.5` | 缩短盲区驻留 |
| a10_acq_exit_3 | acquire `stray_dist<4 → seek` → `<3` | 更近才退出扫描 |

## 晋级 / 确认协议（结果前冻结）

1. **选臂带**：G4 vs house-hard，seeds **8-39**（64 轮双侧），record 口径 wins/losses（brief 头行不作数）。
   晋级：G4 ≥60%（≥39/64 胜）且 > v15 52%。medium seeds 0-7 只用于 G1-G3 报告，**不作为筛选依据**。
2. **确认带（从未被任何 challenge 消费过）**：seeds **104-135**（2026-12-22 扫 run 历史：所有 challenge 104-135 使用数=0；mamas-brood 历史最大种子 71）。
   任何 ≥60% 的臂必须在确认带同命令复跑：确认通过 = 确认带 ≥60% 且 两带合并 ≥60%。
3. **轮次上限**：B′ 共 2 轮。本轮若无臂在确认带过 60% → 转 A′ 诚实账面提交（不再开新轮）。
4. 噪声纪律：64 轮 1 场=1.6pt；不因 1–2 场差宣布胜者；medium 16 轮不迁移（前轮实证）。
5. 所有产物：arms 落 `brood-r1/arms/`，run 记录落 `brood-r1/runs/r19_*`；预注册文件 SHA 先于结果登记。

写入时间：2026-12-22 03:0x（结果前）。
