# K40 Steps 抽象机制研究 — 2026-12-03（GPT 深度研究 + 本 agent 归纳）

**日期**：2026-12-03
**性质**：比赛语境知识库（Steps；与 Saucer/Sprint 不混入）
**标签**：【文献】= GPT 深度研究输出；【推断】= 本 agent 归纳；【未验证】= 未在训练中实测；【已验证】= 本轮实测事实
**触发**：用户要求 Steps 不仅用自己的论文检索，还让 GPT 帮忙做深度研究

## 1. 抽象问题

**正确抽象**：Steps 不是单纯的爬楼梯任务，而是**周期性垂直障碍约束下的最短时间运动控制问题**。17 级台阶（2.5 cm 高 × 14 cm 深，累计抬升 0.425 m，等效坡度约 10.1°），6 段飞行（3-3-3-3-3-2），段间 landing，finish line 在 x=3.99 m。metric = torso_reach（越低越好），best 12 of 24，未完赛记 30 s。

官方成绩：#2 topprism 4.91 s（5h12min），#1 quacker-yyc 4.11 s（8h50min），差 0.80 s（约 16.3% 完赛时间）。相同起终点计算，相当于有效平均前进速度提高约 19.5%。

## 2. 文献证据（GPT 深度研究 2026-12-03 + 本 agent 补充）

### 2.1 台阶几何与高速爬升

| 论文 | 年份 | venue | 关键结论 |
|---|---|---|---|
| FastStair: Learning to Run Up Stairs with Humanoid Robots | 2026 | arXiv 2601.10365 | 1.65 m/s 指令速度下稳定爬梯；foothold tracking + stage-split |
| Explicit Stair Geometry Conditioning | 2026 | arXiv 2605.09944 | 显式台阶高度/深度/朝向条件化；PPO 训练；低速保持平衡、高速保持步态 |
| PolygMap: A Perceptive Locomotion Framework for Humanoid Robot Stair Climbing | 2026 | arXiv 2510.12346 | 感知驱动爬梯规划；real-time pose estimation 驱动 footstep 轨迹 |
| Learning to Ascend Stairs and Ramps: Deep RL for Physics-Based Human Musculoskeletal Model | 2022 | Sensors | PPO；奖励 = 10% 目标速度 + 90% 模仿；主因是摆动脚净空与落脚位置 |
| Riener 等（2002）| 2002 | PubMed 11809579 | 楼梯倾角显著影响关节功率需求 |
| ReLoco（2026）| 2026 | arXiv 2611.23916 | 行走/奔跑/起身/跌倒后继续；状态机 RUN→FALL→GET_UP→RUN |

### 2.2 奖励塑形与竞速目标

| 论文 | 年份 | venue | 关键结论 |
|---|---|---|---|
| Ng 等（1999）Policy Invariance Under Reward Transformations | 1999 | ICML | 势函数塑形保持最优策略不变；审查辅助奖励是否改变原始目标 |
| To the Max: Reinventing Reward in RL | 2024 | ICML | 直接优化最大回报而非累积回报；适合改造为官方 best-12-of-24 目标 |
| Agarwal 等（NeurIPS 2021）| 2021 | psc-g.github.io | 稳健统计量与区间估计；不直接验证 best-half 或三池预测 |

### 2.3 机制归纳

**限速因素**：摆动脚净空、落脚位置、支撑期推进力、身体重心协调 —— 而非单纯抬腿高度。
**head_pitch/vx**：head_pitch 通过质量分布、姿态、接触动力学间接影响推进；vx 决定速度目标。偏航 → 有效前进速度 v_x = v·cos(θ)。
**跌倒恢复**：RUN→FALL→GET_UP→RUN 状态机；首级绊倒可能源于平地步态与台阶接触几何不匹配；需要迟滞阈值、稳定接触判据、恢复超时、首级/各梯段/landing 耗时记录。
**竞速统计**：J = (1/12)Σ T_(i)，未完赛记 30 s；best-half 掩盖部分 DNF；8/8 完赛不足以预测隐藏榜成绩。

## 3. 本轮实测事实（r14_s2g 续训 + 持有评估）

**r14_s2g resume session**（seed 725，60 min，init = r14_s2f/last.pt，config steps072，label r14_s2g）：
- 训练过程：heartbeat 活到 09:00:04，约 1210 iters / 398 s / ~25k sps
- **崩溃**：`FloatingPointError: reward term 'smooth' is not finite`（exit 1，ended_at 09:00:04）
- 导出：best ckpt-156450816.onnx，best 8 of 16 = 4.87 s（mean 5.10，worst 5.94，16/16）
- run card：best 5.104 s @ 19.25M/805 s，last 9.993 s，"last third of the run: best so far improved by 0.02 s (0.5%)"

**持有评估（同 seeds 0-7, 8-39, 8-71，104 seeds）**：

| 指标 | r14_s2f（incumbent）| r14_s2g（candidate）|
|---|---|---|
| best 36 of 104 | **4.94 s** | 4.97 s |
| mean | **5.80 s** | 8.25 s |
| finished | **70/104** | 63/104 |
| worst | 30.00 s | 30.00 s |

**裁决**：r14_s2g 在持有池上明显劣于 r14_s2f（finished 63 vs 70，mean 8.25 vs 5.80），不提交。

## 4. 三条可执行提升路径（GPT 建议，待验证）

| 路径 | 机制与执行 | 目标收益 | 风险 |
|---|---|---:|---|
| P1：姿态—速度联合优化 | head 扫描 0.74/0.76/0.78，再逐级提高 vx | 0.10–0.30 s | 中低 |
| P2：奖励重构 | torso progress＋时间成本；降低固定速度跟踪约束 | 0.15–0.40 s | 中高 |
| P3：恢复与梯段优化 | 首级专项课程、恢复迟滞、landing 加速 | 0.05–0.20 s | 中 |

**建议顺序：P1 → P2 → P3**。先寻找速度与稳定性 Pareto 前沿，再重构竞速奖励。

**本轮实测警示**：r14_s2g 续训 + 同配方 → 崩溃 + 持有池退化。说明单变量 resume 在"已接近 Pareto 前沿"时不稳定；应隔离训练时长变量（等训练步数的原配方 resume 控制臂），不应把续训本身当提升手段。

## 5. 失效条件与下一步

- 本研究未核验 Steps 官方评分源码、台阶约束及实际接触参数；假设需在训练中实测
- 下一步：从 steps072 同一 checkpoint 分叉做 head 扫描（0.74/0.76/0.78），等训练步数的原配方控制臂，验证 P1
- r14_s2g 不提交（已证明劣于 incumbent）；r14_s2f 保留作 incumbent

**未提交分支（本轮未提交）**：
- r14_s2g 已导出但不提交（崩溃 + 持有池退化）；r14_s2f 不改
