# Brood B′ 第 1 轮记录 —— acquire 簇（2026-12-22）

预注册：`runs/r19-prereg-acquire.md`（sha256 75a74351…，结果前冻结）
底座：`arms/c_v15_comb.json`（v15）；选臂带 G4 seeds 8-39 vs house:hard（64 轮双侧，record 口径）
基线：v15 G4 33–31 = 52%（r18）

## 证据依据（v15 G4 run 20261222-010947-2e40ff）
- 31 败中 12 场结束于 acquire 节点；败局在 acquire 均时 2.46 s（胜局 1.25 s）。
- 盲区（stray_dist=5）循环：seek rule4 → acquire 原地自旋（cap 6s≈206° 不足一圈）→ seek 0.1s → 又 acquire；64 轮 123 次 0.1s 交替。
- 假设：acquire 簇（盲区自旋/扫描/偷取触发）是 12 败的来源，可救。

## 结果（10 臂，选臂带 G4 seeds 8-39）

| 臂 | delta | G4 8-39 | vs v15 52% | falls |
|---|---|---|---|---|
| a10_acq_exit_3 | acquire `stray_dist<4→seek` → `<3` | 33–31 52% | 平 | 8 |
| a2_acq_fwd019 | acquire vx 0→0.19 | 33–31 52% | 平 | 6 |
| a6_acq_raid_30 | acquire raid 触发 `<2` → `<3` | 33–31 52% | 平 | 8 |
| a8_acq_cap_105 | acquire cap 6 → 10.5（整圈） | 33–31 52% | 平 | 8 |
| a7_acq_wz_neg | acquire wz 0.6 → -0.6 | 32–32 50% | −2pt | 8 |
| a9_acq_cap_35 | acquire cap 6 → 3.5 | 32–32 50% | −2pt | 10 |
| a1_acq_fwd010 | acquire vx 0→0.10 | 29–35 45% | −7pt | 5 |
| a5_acq_raid_10 | acquire raid 触发 `<2` → `<1` | 28–36 44% | −8pt | 9 |
| a4_seek_blind_1s | seek blind rule 加 `t_state>1` | 24–40 38% | −14pt | 7 |
| a3_seek_blind_2s | seek blind rule 加 `t_state>2` | 22–42 34% | −18pt | 7 |

## 裁决（按预注册）
- 无臂 ≥60% 或 >52%；acquire 簇假设 **FALSIFIED**（盲区自旋不是可救杠杆：取消扫描（盲直）更差 34–38%；延长/缩短/反转扫描/前行扫描/改门槛全部持平或退化）。
- 预注册第 3 条触发：**转 A′ 诚实账面提交**（x15_seekraid_08，合并 55.5%）；不开第 2 轮。
- 确认带 104-135 未消费（本轮无候选晋级，未动用）。
- [勘误·台账] 预注册第 2 条写的"从未被任何 challenge 消费过/所有 challenge 104-135 使用数=0"与 K104 冲突（K104：sumo R5 SELECTION 用过 132–167，与 104-135 尾部重叠；扫描只覆盖了部分 run 目录）。准确口径：**104-135 为 brood 未消费新确认带**（mamas-brood 历史最大种子 71；本批 40-71 校验跑于 2026-12-22 首次成为 brood duel 对 40+ 种子的消费，此后 40-71 不再可用）；若将来用 104-135，避开 sumo 用过的 132-135（或改用 136+）。
- [勘误·证据定位] 预注册引用"31 败中 12 场结束于 acquire 节点"是**位置标签**（v15 G4 run 20261222-010947-2e40ff：败局中位结束 30.72s ≈ 胜局 31.04s；acquire 进入 127 次，其中 dur≤0.1s 的 89 次（80 次恰 0.1s + 9 次 <0.1s；9 次中多为负时长——同一时刻多事件次序导致，非真实负时长）、满 6.1s 盲旋 8 次；repro 脚本 `brood-r1/pstack/r19-erratum-verify.py` + `.out`）。**两个数字定义不同**：123 = seek<->acquire 相邻 node_enter 转换 dt≤0.15s 的次数（含 acquire→seek 5 次），不是 acquire 进入数；89 = acquire 进入中 visit≤0.1s 的次数（含结束/transition 边界）。不是因果耗时。本轮 10 臂已实测证伪，结论不依赖该措辞。

## 产出
- arms：a1..a10（`brood-r1/arms/`）；runs：`runs/r19_g4/*.md`；预注册 `runs/r19-prereg-acquire.md`。
