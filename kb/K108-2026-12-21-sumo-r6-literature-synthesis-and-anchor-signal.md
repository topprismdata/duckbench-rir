# K108 · Sumo R6 文献综合 + 锚定屏正向信号 + 勘误记录（2026-12-21）

> 来源：`experiments/sumo-2026-12-21-r6/screens/results.json` + `results_anchor.json`（seeds 200-235，
> exploratory，非 gate 裁决）、`kb/K107-2026-12-21-sumo-r6-winning-method-hypothesis.md`、
> 外部文献（见 §1，全部带出处）。边界：零训练、零提交；不改冻结裁决；本记录是 R6 的修订输入。

## 0. 结论（三句话）

1. **获胜方法仍未找到，但 R6 出现第一个正向信号**：end_crouch10（t≥10 低重心锚定，bound
   base-crouch@2，cd>0.15 滞回退出）在 camper 0.5625 / hard 0.5417，双面板均优于 ba60 基线
   （0.5278 / 0.5208），Δ=+0.035 / +0.021。与真实相扑「低重心」智慧及 quacker（#2，crouch@2 锚定）
   指纹 convergent。
2. **K107 的「程序层已穷尽」被证伪**：锚定阶梯是程序层未测杠杆（见 §3 E4）；T3 晚段 push 已屏为
   null（0.5347 vs 0.5278），fc1 camper-injection 已屏为更差（0.4236），K107 ①③ 关闭，② 保留。
3. **文献给出奖励层配方与测量纪律**（AutomataLeague sumo）：push=对手半径 delta（telescoping 不可
   farm）、centre=贴边罚、win=10 终局、shaping 预算不得超 win、reward_balance 审计；
   「plausible idea 必须测量」（lean 基线 2.5% < still 22.3%）。

## 1. 文献综合（四条，带出处）

| 来源 | 可迁移结论 | 与 R6 的关系 |
|---|---|---|
| **AutomataLeague/automataleague-sumo**（Apache-2.0，README+rewards 表） | 奖励=win 10 终局 + push 3（**对手半径 delta，telescoping，推出去再进来不可 farm**）+ alive 2 + centre 贴边罚 1 + reg 0.5；RewardConfig 拒绝 shaping 可超 win；`reward_balance.py` 先审计再训练（历史缺陷：贴 spawn 半径存活为 −0.13/step ⇒ 最优策略=向内 creep，曲线假装进步）；self-play 无对手池（0/336 三元环测）；round-robin 是唯一绝对度量；last ckpt 常非 best；碰撞模型审计（56% 机器人-机器人接触缺失）曾顶住 1B 帧平台 | K107 ② 奖励层的**已验证配方**；「creep 退化解」= K107 警告的「守中不推」退化 |
| **RoboSumo→TripleSumo**（arXiv 2302.05528, DDPG, 混合稠密+稀疏奖励） | 对抗物理接触中获胜需**对对手动作的 awareness**（infer 对方策略） | 支持 rival_*（干净全向对手感知）与 senses 路线 |
| **真实相扑机器人**（RoboJackets 2023 dohyo/blade；BrooksBots ExSpurt；Cytron 策略教程） | 低重心/好 blade、持续前压、边线感知；BrooksBots：无 line sensor 也赢（策略>传感） | end_crouch10 低重心锚定与之一致 |
| **bounded pursuit-evasion 涌现行为**（Sci Rep s41598-025-15057-x, K-means 轨迹聚类） | 有界竞技场中涌现 herding/corraling | 支持「收缩环=强制 confront，中心控制为获胜结构」 |

## 2. R6 实测状态（seeds 200-235，exploratory）

| 候选 | camper pts | hard pts | 判定 |
|---|---:|---:|---|
| base_ba60 | 0.5278 | 0.5208 | 参考 |
| ba60_t3prog（K107 ③） | 0.5347 | 0.5208 | **null**，③ 关闭 |
| fc1_best（K107 ① camper-injection） | 0.4236 | 0.4306 | **更差**，① 关闭 |
| end_stand14 | 0.5486 | 0.4861 | 混合（hard 退化） |
| end_crouch14 | 0.5347 | 0.5139 | 微正 |
| **end_crouch10** | **0.5625** | **0.5417** | **首正，双面板 +0.035/+0.021** |

## 3. 勘误记录（用户指令：错了要记录）

- **E4**：K107 §2「程序层微调已穷尽」§3「程序层仅存 T3 一条」**漏读了同日锚定屏**
  （screen_r6_anchor.py，end_crouch10 双面板正）。内部正典漏检（stuck-retrospective skill step 0b
  的 failure signature：spec 设计时未发现已跑的屏）。**修订**：程序层未穷尽，锚定阶梯 + rival_*
  感知升级为开放杠杆。
- **E5**：K107 ① 把「camper-injection 训练」列为主赌注，但 fc1 即该臂且 K76 已否决、r6 屏实测
  0.4236<基线。**修订**：① 撤回主赌注地位。
- E1–E3（obs 形态、self-play 否决、K76 rival_* 漏读）保留原记录。

## 4. R6 修订杠杆（按性价比）

| # | 杠杆 | 状态 | 下一步 |
|---|---|---|---|
| L1 | **end_crouch10 锚定升格** | 首正（exploratory） | 官方池 seeds（ranked 24）paired vs ba60；过门→候选提交 |
| L2 | **rival_* 感知手术**（ba60 程序：target_*/touch 估计 → rival_bearing/rival_dist 干净全向）+ 锚定组合 | 未测 | 零训练屏；修 F2 中心估计死代码 |
| L3 | 奖励层（AutomataLeague 配方：telescoping push delta + centre 罚 + balance 审计） | 未测，需 duel_env 奖励支持 | 仅 L1/L2 失败后投入 |

## 5. 边界

- 所有屏为 exploratory（seeds 200-235，out-of-pool），非 gate 裁决；升格须官方池 paired。
- 零训练、零提交；K76/K104/K106/K107 冻结裁决不变。