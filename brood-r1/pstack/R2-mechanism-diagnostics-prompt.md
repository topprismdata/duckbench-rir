【BROOD-PSTACK-R2】这是 5 个连续审查回合的第 2 轮，只审机制诊断，不预设后三轮结论。

你的 R1 裁决（APPROVE_WITH_CONDITIONS）已归档并落实：三带并列（8-39 探索性 64.06% / 40-71 校验 46.88% / 8-71 合并 55.47%）；both-lose 补列（8-39: a41 b21 bl2；40-71: a30 b33 bl1）；候选/对手/CLI 哈希冻结（x15_sr08 f07e4b94…、house-hard 3a3b8edc…、duckbench 0.3.87 dist 9558b9dc…）；G1 PASS / G2 FAIL / G3 FAIL / G4 FAIL；104-135 未消费。

候选 x15_seekraid_08 = v15 底盘 + seek raid 触发 tail_dist 0.5→0.8。v15 = v13 + 两个单变量杠杆：
- 杠杆 A：raid 节点转弯降速（house-hard 同款模式 feed vx choose(|tail_bearing|>0.6, 0.1, 0.6)；原 v13 无 vx feed，raid 全速 0.6 硬转）。
- 杠杆 B：tow 节点 wz 增益 3→2（clamp(2*nest_bearing,-0.6,0.6)）。
- x15 杠杆 C：seek 的 raid 触发放宽 tail_dist 0.5→0.8（更早进入偷尾）。

机制证据（均为实测，v13 基线 G4 64 轮 run 20261221-151938 / v15 run 20261222-010947 / x15_sr08 G4 8-39 run 20261222-011638-abcce3；校验带 40-71 run 20261222-011944-dac62e）：
1) v13 G4：21 次摔倒/15 场先摔致败；节点归因（摔倒时所在节点，非因果节点）：seek_r 6 raid 5 seek_l 3 tow 3 acquire 2 seek 2；多数摔在进入节点后 0.1-1.0s（0.54 m/s 全速 raw 切入转向/带线）。
2) v15 G4：fall 21→8，先摔致败 15→1，G4 38→52%。败局 31 场 = 30 无摔（acquire 12 tow 7 drop 6 raid 4 seek_r 1）+1 先摔致败。
3) x15_sr08 G4 8-39：41-23（64%），但 fall 8→20、先摔致败 1→8（部分回退摔倒治理换偷取胜利）；41 胜中 40 场 ate_three 4-home + 1 场 60s 超时 more_crumbs（seed 17）；胜局中位 32.74s、最慢 60s。
4) B′ acquire 簇 10 臂预注册后全 ≤52%（盲区直行 a3/a4 22-42/24-40 明显更差）→ acquire 盲区自旋假设 FALSIFIED（限已测干预集合）。
5) 正文时间分配（v15 G4）：胜局 acquire 1.25s/败局 2.46s；tow 胜 18.5s/败 15.8s；raid 胜 2.9s/败 4.4s。v13/v15 的 seat 策略：tow 0.18 m/s 带线（>0.20 证伪，r15）。
6) 对照 house-hard 自身：其 raid 本就带 vx choose(|bearing|>0.6,0.1,0.6)；其 G4 对手 house:medium 同仪器 14-2/16（87.5%）、4-home 中位 36.7s、最慢 45.5s；x15_sr08 medium 13-3/16、中位 39.62s、最慢 54.66s。
7) 机制事实（文档）：入队=16cm 内 nearest on feet 的 free duckling（需走动收集）；偷取=20cm 内且比其鸭更近；交付=巢心 36cm 内站着等排干；走 vx 参数硬上限 0.19，快速追击仅靠 raw crumb-chaser vx 0.6（双方对称）；raw card 载 vx0.6+wz-0.6/-1.0 会摔（3/16 seeds）。
8) 前四轮序列（本轮之前）：B①② 18 单变量臂：raid 转弯降速 G4 44%（摔 21→6）；tow gain2 45%；其余 ≤39%；v16 底盘 A/B（house-hard 式连续 chase seek）medium 88% G4 50%；x15 网格 12 臂中 seekraid_0.8 最高 64%（其余 34-55%）。

请回答（中文，约 600 字）：
1. 候选的收益归因能否分离（杠杆 A/B/C 各自贡献有多少实测/只能关联）？哪些只剩关联证据、哪些可以说不成立。
2. x15_sr08 的"偷取换胜率"机制在现有证据下成立到哪一步？摔倒代价（fall 8→20、先摔致败 1→8）是否被正确计入"诚实账面"（即门表已 FAIL，但机制叙述是否完整）？
3. 有没有尚未核实或需要补一个零训练诊断的机制点？若需要，请给最小诊断（用已有 run.json/episode 事件即可，不要求重跑）。
4. 给 R2 裁决（APPROVE / APPROVE_WITH_CONDITIONS / REJECT）。最后独立一行写 BROOD-PSTACK-R2-DONE。
