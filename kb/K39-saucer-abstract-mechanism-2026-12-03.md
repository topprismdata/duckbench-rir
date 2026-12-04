# K39 Saucer 抽象机制研究 — 2026-12-03（GPT 深度研究）

**日期**：2026-12-03
**性质**：比赛语境知识库（Saucer；与 Sprint/Wheel 不混入）
**标签**：【文献】= GPT 深度研究输出；【推断】= 本 agent 归纳；【未验证】= 未在训练中实测
**触发**：用户要求用 GPT 研究与 Saucer 比赛"直接相关的论文"并完善 KB（先前方向过窄，只找"旋转平台平衡"类文献）

## 1. 抽象问题（用户要求）

**正确抽象**：一个行走体（鸭子）通过与倾斜物体（圆盘）的**动态耦合**，把自身运动能量转为物体的角速度。

本质不是"旋转平台平衡控制"，而是**动态非抓持操作 + 行走操作耦合 + 欠驱动能量控制**：
- 鸭子是主动执行器，圆盘是被驱动对象
- 脚盘接触是能量与动量传递接口
- 稳定性是约束而非最终目标

## 2. 文献证据（共 13 篇，GPT 深度研究 2026-12-03）

### 2.1 能量与动量传递（A = 核心机制）

| 论文 | 作者 | 年份 | venue | 关键结论 |
|---|---|---|---|---|
| Dynamic Nonprehensile Manipulation: Controllability, Planning, and Experiments | Lynch, Mason | 1999 | IJRR | 少自由度执行器可控制物体的多自由度运动（滚动/滑动/动态接触耦合） |
| Pivoting a Large Object: Whole-Body Manipulation by a Humanoid Robot | Yoshida, Blazevic, Hugel, Yokoi, Harada | 2006 | Applied Bionics and Biomechanics | 结合全身运动、步态和动量控制实现大型物体旋转 |
| Swinging up a Pendulum by Energy Control | Åström, Furuta | 2000 | Automatica | 通过适时输入能量控制欠驱动系统；启发按盘体相位调节踩踏时机 |
| The Swing Up Control Problem for the Acrobot | Spong | 1995 | IEEE Control Systems Magazine | 主动关节与被动关节间的动力学耦合实现能量传递 |

### 2.2 稳定性与驱动力权衡（A）

| 论文 | 作者 | 年份 | venue | 关键结论 |
|---|---|---|---|---|
| Stability of Surface Contacts for Humanoid Robots | Caron, Pham, Nakamura | 2015 | ICRA | 接触力旋量锥同时约束摩擦、压力中心与偏航力矩，可用于计算最大可行驱动力 |
| The Force-Angle Measure of Tipover Stability Margin | Papadopoulos, Rey | 2000 | Vehicle System Dynamics | 综合作用力、力矩及质心高度评价倾覆裕度，优于单独使用边缘距离 |
| Capture Point: A Step toward Humanoid Push Recovery | Pratt, Carff, Drakunov, Goswami | 2006 | Humanoids | 通过压力中心、身体角动量与迈步恢复动态稳定；启发驱动后的恢复步态 |

### 2.3 奖励与评分一致性（A）

| 论文 | 作者 | 年份 | venue | 关键结论 |
|---|---|---|---|---|
| To the Max: Reinventing Reward in Reinforcement Learning | Veviurko, Boehmer, De Weerdt | 2024 | ICML | 直接优化最大回报而非累积回报；适合改造为官方 top-0.5 s 聚合目标 |
| Defining and Characterizing Reward Gaming | Skalse, Howe, Krasheninnikov, Krueger | 2022 | NeurIPS | 形式化代理奖励与真实目标的排序冲突；用于检验 mass-weighted peak 是否误导优化 |
| Policy Invariance Under Reward Transformations | Ng, Harada, Russell | 1999 | ICML | 满足条件的势函数塑形保持最优策略不变；用于审查辅助奖励是否改变原始目标 |

### 2.4 行走体与物体的耦合动力学（A）

| 论文 | 作者 | 年份 | venue | 关键结论 |
|---|---|---|---|---|
| A Unified MPC Framework for Whole-Body Dynamic Locomotion and Manipulation | Sleiman, Farshidian, Minniti, Hutter | 2021 | IEEE RA-L | 将机器人质心动力学与被操作物体动力学统一建模，本任务最匹配的控制框架 |
| A Direct Method for Trajectory Optimization of Rigid Bodies Through Contact | Posa, Cantu, Tedrake | 2014 | IJRR | 统一处理碰撞、库仑摩擦和接触切换，无须预先固定接触模态序列 |
| Centroidal Dynamics of a Humanoid Robot | Orin, Goswami, Lee | 2013 | Autonomous Robots | 通过质心动量矩阵描述全身运动与动量关系，为鸭子与盘体之间的动量交换建模提供基础 |

### 2.5 物理约束（GPT 推导）

60.27 → 60.54 rpm（冠军差距 0.27 rpm），在恒定转动惯量、近似恒速条件下对应约 **0.90% 的旋转动能增量**。

应优化的不是鸭子运动幅度或踩踏力量本身，而是：
- **有效角冲量**（正向接触功）
- **正向机械功**（相位协调）
- **动态稳定裕度**（摩擦锥/倾覆裕度）

## 3. 三个可证伪假设（PROPOSED，未验证）

| 编号 | 假设 | 可检验预测 | 反证 |
|---|---|---|---|
| H-ABS1 能量传递 | 步态与盘体运动相位协调，比单纯增加推力更有效 | 正向接触功增加、反向接触功减少；同等执行器能耗下 rpm 提升 | 相位协调改善，但净传递功及官方得分均无提升 |
| H-ABS2 稳定驱动 | 最大可行驱动力矩随转速、姿态、接触模态动态变化，存在优于固定力臂策略的控制包络 | 高速阶段摩擦裕度改善、首次触地风险降低，且有效驱动力不下降 | 稳定裕度提高却损失更多驱动能力，官方得分下降 |
| H-ABS3 目标对齐 | mass-weighted peak 与官方得分存在策略排序冲突；直接优化官方聚合量可以减少偏差 | 历史轨迹出现代理奖励与真实得分排序逆转；替换奖励后，同预算训练得分提高 | 不存在实质排序冲突，或直接优化后没有可重复的得分收益 |

## 4. 执行顺序与不适用条件

**顺序**：H-ABS3 → H-ABS1 → H-ABS2（先离线审计已有轨迹的奖励排序，再测量接触功与动量传递，最后优化稳定驱动包络）

**不适用条件（明确禁止直接迁移）**：
- 传统固定地面捕获点模型、独立机器人平衡控制及 Acrobot 的固定铰接模型——只能借鉴机制，不能直接移植控制律
- "外部支撑面固定或运动预先给定"的控制模型——Saucer 的支撑面同时是被驱动对象
- 外部强制旋转平台平衡控制目标（Xi 等人的平台运动是外部扰动，而 Saucer 中盘体运动是鸭子主动产生的结果）

## 5. 关键裁决（GPT 建议）

- **优先阅读**：Sleiman（2021）、Lynch（1999）、Caron（2015）、Veviurko（2024）
- **验收门槛建议**：单变量消融、相同训练预算、配对 seeds、bootstrap 95% CI；官方同口径得分增益超过 0.27 rpm（冠军差距），且配对增益 CI 下界 > 0
- **三个假设均以 PROPOSED / UNVERIFIED 状态入库**，不得作为已验证结论入库

## 6. 失效条件与下一步

- 本研究未核验 Saucer 官方评分源码、盘体关节约束及实际接触参数；假设需在训练中实测
- 下一步：离线审计已有轨迹（r35_saucer_a2a_resume/stats.json + TS_EVAL 输出）的 reward-score 排序，验证 H-ABS3；若排序冲突存在，再设计 H-ABS1/H-ABS2 的单变量消融
- session 3 正在后台跑（60 min，pid 8505）；本研究是 session 3 之外的文献补充，不影响训练

**未提交分支（本轮未提交）**：
- 本研究不产生训练命令；不修改 config、不提交；假设仅以 PROPOSED 状态记录
