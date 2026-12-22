【BROOD-PSTACK-R1】这是 5 个连续审查回合的第 1 轮，只审证据与计量，不预设后四轮结论。

背景：DuckBench mamas-brood（牧鸭 4/7 → 4-home 赢）纯 duckscript 程序。我方尚未提交过 brood。候选 = x15_seekraid_08（v15 合并 + seek raid 触发 tail_dist 0.5→0.8）；v15 = v13 + raid 转弯降速（raw crumb-chaser vx: |tail_bearing|>0.6 时 0.1 否则 0.6）+ tow wz 增益 3→2。

证据（全部本地 CLI simulate，duel 双侧、seeds 区间每 seed 两轮）：
1) G4 选臂带（vs 现役 entry house-hard 文件，seeds 8-39，64 轮）：v13 24-39 (38%)；fg_raid_vxslow 28-36 (44%)；v15 33-31 (52%)；v16 32-32 (50%)；x15_seekraid_08 41-23 (64%)。
2) 校验带 seeds 40-71（64 轮）：v13 25-38 (39%)；v15 27-35 (42%)；v16 25-35 (39%)；x15_seekraid_08 30-34 (47%)。合并 128 轮：x15_sr08 71-57 = 55.5%。
3) medium 弱对手 seeds 0-7（16 轮）：G1 8/8 全候选 PASS；G2 4-home 中位锚 36.7s（=现役同仪器）——v13 43.96 v15 39.62 v16 36.64(边际) x15_sr08 39.62；G3 最慢胜锚 45.5s——全 FAIL（x15_sr08 54.66）。
4) 外部锚门（用户已签字冻结口径）：G1 8/8 seed≥1胜；G2 ≤36.7s；G3 ≤45.5s；G4 ≥60%。诚实判定：G1 PASS / G2 FAIL / G3 FAIL / G4 FAIL（55.5% pooled；选臂带 64% 系 12 臂网格选最高，属选择偏差）。
5) 过程：B′ 第 1 轮 acquire 簇 10 单变量臂预注册后实测全 ≤52%（盲区直行 34-38% 更差）→ acquire 假设 FALSIFIED，按预注册转 A′（诚实账面提交）。
6) 历史口径坑已纠：brief 头行不计 both-lose 场（record 才准）；40-71 非「未使用盲测」——项目级在延迟 sprint 面板消费过（K92/K103），仅对本批 brood 选臂未读；mamas-brood 历史最大种子 71，104-135 从未被任何 challenge 消费。
7) 失败结构（v15 G4）：21 摔→8，先摔致败 15→1；x15_sr08 反向：fall 8→20、先摔致败 1→8（用更多偷取换胜率）。
8) 已知判断：我们准备按「诚实账面」提交（门表如实写 FAIL），提交后由官方榜自然评价。此前流程要求 pstack 五轮审完才提交。

请回答（中文，约 600 字）：
1. 以上证据与计量的口径是否自查一致？哪些数字/估计量有问题（特别：选臂带 vs 校验带 vs 合并的正确报告方式；64% 是否可称"达标"；是否该把 55.5% 作为主估计并如实写 FAIL）。
2. 有没有隐藏的混淆或选择偏差未披露（例如 x15 网格 12 臂未预注册、B′ 轮次预注册、校验带已消费）。
3. 对"诚实账面提交"这一决定，给 R1 裁决（APPROVE / APPROVE_WITH_CONDITIONS / REJECT）与必要条件。最后独立一行写 BROOD-PSTACK-R1-DONE。
