# Brood B′ 第 2 轮预注册 — v16×raid0.8 组合 + 摔倒治理回装 + 偷取收益测量（2026-12-22，结果前冻结）

底座：`x15_seekraid_08`（v15 + seek raid 0.5→0.8；G4 选臂 8-39 = 41–23 64%，校验带 40-71 = 30–34 47%，合并 55.5% < 60% 门）
对比基线：v15 G4 8-39 = 33–31（52%）；v16 G4 = 32–32（50%）；x15_seekraid_08 G4 选臂 = 64%（选臂偏差警告）

## 证据依据（r18 run 记录 `20261222-010947-2e40ff` 及后续 x15 网格）

- **v16 (c_v16_chase)**：G2 中位 36.64s PASS（边际），但 G4 50% 不优于 v15 52%——底盘 delta（house-hard 连续 chase seek）不叠加。
- **x15_seekraid_08**：G4 选臂 64% 但校验带 47%，合并 55.5% < 60%——选臂偏差（64%→47% 回落 17pt）。
- **x15 trade-off**：raid 触发 tail_dist 0.5→0.8 放宽 → raid 入场增多 → 偷取胜利增多，但 fall_count 8→**20**、先摔致败 1→**8**（基线 v15 为 8/1，v13 为 21/15）。
- **结论**：
  - ①v16 底盘 × raid0.8 组合：v16 有 G2 边际 PASS，x15 有 raid 侵略性；两者从未组合，可能同时拿到 G2 PASS 和 G4 提升。
  - ②摔倒治理回装 x15：x15 的 fall_count 20 过高；回装 seek/tow 减速 knob 可能降低摔倒同时保留 raid 收益。**注意**：fg_seek_cmd_vx045 和 fg_tow_vx015 基于 v10 herding，需手动将 delta 应用到 x15_seekraid_08 底座。
  - ③偷取收益测量：x15 vs v15 的差值（64% vs 52%）部分来自 raid 侵略性，但 fall_count 代价未知；禁用 raid 基线可量化偷取净收益。

## 臂清单（单变量，基于 x15_seekraid_08 或 c_v16_chase；每臂恰好一处 delta）

| 臂 | 底座 | delta | 意图 |
|---|---|---|---|
| b1_v16_raid08 | c_v16_chase | seek.until 中 raid 触发 `tail_dist < 0.5` → `< 0.8` | v16 连续 chase + x15 raid 侵略性（两 delta 从未组合） |
| b2_x15_seekcmd045 | x15_seekraid_08 | seek 节点添加 `command: {vx: 0.45}`（来自 fg_seek_cmd_vx045 结构） | 降低 seek 速度防摔倒，保留 raid 0.8 |
| b3_x15_towvx015 | x15_seekraid_08 | tow.params.vx 0.18 → 0.15（来自 fg_tow_vx015） | 降低 tow 速度防摔倒，保留 raid 0.8 |
| b4_noraid | x15_seekraid_08 | 删除 seek.until 中 `tail_dist < 0.8 and brood < 2 → raid` 规则 | 测量偷取净收益（无 raid 基线） |

## 晋级 / 确认协议（结果前冻结）

1. **选臂带**：G4 vs house-hard，seeds **8-39**（64 轮双侧），record 口径 wins/losses（brief 头行不作数）。
   晋级：G4 ≥60%（≥39/64 胜）且 > x15_seekraid_08 选臂 64%。medium seeds 0-7 只用于 G1-G3 报告，**不作为筛选依据**。
2. **确认带（项目级新鲜）**：seeds **1116-1147**（2026-12-22 结构审计：JSON `"seed":` 字段 + 结果文件名 + CLI `--seeds` 全扫描，experiments/ 和 .runtime/ 内 1116-1147 使用数=0；duck-rl/home/banks/ 中的 1116 匹配为哈希/ID 字段非评估种子；brood 历史最大种子 71；wheel r37 最大 319；sumo R6 最大 1115）。
   任何 ≥60% 的臂必须在确认带同命令复跑：确认通过 = 确认带 ≥60% 且 两带合并 ≥60%。
3. **轮次上限**：B′ 共 3 轮（r19 acquire + r20 本轮 + 可能的 r21）。本轮若无臂在确认带过 60% → 转 A′ 诚实账面提交（不再开新轮）。
4. 噪声纪律：64 轮 1 场=1.6pt；不因 1–2 场差宣布胜者；medium 16 轮不迁移（前轮实证）。
5. 所有产物：arms 落 `brood-r1/arms/`，run 记录落 `brood-r1/runs/r20_*`；预注册文件 SHA 先于结果登记。

## 门（对照 ACCEPTANCE.md 冻结草案，未改门值）

- **G1**：medium 8/8（seeds 0-7 双侧 16 轮）
- **G2**：中位 ≤36.7s（4-home 胜局时间中位数）
- **G3**：最慢胜 ≤45.5s（4-home 胜局时间最大值）
- **G4**：≥60% vs house-hard（seeds 8-39 64 轮 record wins/losses）

## 消费台账（2026-12-22 结构审计）

| 区间 | 消费方 | 证据 |
|---|---|---|
| 0-71 | brood duel, wheel, sprint early | experiments/ JSON `"seed":` |
| 100-115 | sumo DEV, wheel, sprint p12 | experiments/ JSON + CLI `--seeds 8-39` |
| 128-191 | wheel r37 | wheel JSON `"seed":` 字段 |
| 200-235 | gpu-rush (200-223) + other (224-235) | experiments/ JSON |
| 264-1115 | sumo R6（几乎连续） | 文件名 `results_XXX_NNN_MMM.json` + JSON |
| 1201+ | training seeds | CLI `--seed 1201` 等 |
| **1116-1147** | **未消费** | **结构审计确认** |

写入时间：2026-12-22 10:3x（结果前）。