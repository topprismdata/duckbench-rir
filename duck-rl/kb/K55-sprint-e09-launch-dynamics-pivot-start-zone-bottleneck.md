# K55: sprint E09 方向转向 — 起步区是结构性速度瓶颈，launch 动力学 + reward 对齐是主 lever

- **日期**: 2026-12-10
- **背景**: T1 KL lever 实验 pair 1201 FAIL_STABILITY（A1 KL0.01 最快 2.279s 但 1 fall，B1 KL0.03 最稳 0 falls 但更慢 2.315s）后，GPT 战役方向评审（会话 `6b19a3f2-26b4-83e9-8b9d-72a1ff284152`，裁决 APPROVE_WITH_CONDITIONS / E09 立项 GO）重新定位 Sprint 战役：**不要把 Sprint 变成 PPO 超参数优化战役**，转向「E09 — Launch Dynamics & Stable Operating Point」。
- **关联**: K53（N 冻结/分层门禁）、K49（steps fall07 retrain / GPT consult 模式）、K52（泛化回归）、`docs/E09-launch-dynamics-stable-operating-point-v1-2026-12-10.md`（E09 拟议合同）

## 1. 核心教训：速度瓶颈是结构性的（起步区），不是超参

- sn3 分区账（all32 口径）：时间赤字中**起步区 410 ms = 86%**，加速区 35 ms、巡航区 20 ms、冲线区 12 ms。数学赤字的 86% 集中在第一个 1 米。
- 冠军路径敏感性：固定 sn3 后 3.5m 耗时 1.502 s，仅把首米从 0.820→0.658 s（平均速度 1.22→1.52 m/s，约 25% 提升），总成绩恰为 2.160 s。**这比 KL 调参更具体、更具可证伪性。**
- 裁决：单靠训练更久也许拿几十 ms，但无证据证明能关闭 120 ms 差距。真正的问题是「这只鸭子为什么不能更快地跑出第一个 1 米」。

## 2. KL lever 裁决（观测性证伪，但≠「死亡」）

- KL0.03（B1）更稳（0 falls）但更慢（best16 2.315 vs A1 2.279；start 区 0.832 vs 0.824，比 sn3 0.820 还差）→ **KL 速度假设观测性证伪（高 KL 更慢）**。
- 但「KL lever 已经死亡」**尚不能成立**：高 KL 早期平台与低 KL 持续改善可能分别进入不同步态吸引域；低 KL 未必最终更快更稳（证据不足）。
- 机制对比：KL0.03 = 快速收敛 + 稳 + 平台；KL0.01 = 持续改善 + 不稳。两臂都远离 2.16。

## 3. 操作点缺陷（吞吐污染）

- 相同配置训练吞吐 run 间方差 ~3.9×（dry-run 7.2k / A1 16.1k / B1 28.0k steps/s），dry-run 测得最低（疑似 agent LM Studio 推理竞争，**但根因未证**）。B1 实际跑到 33.6M 步。
- N=7.5M 是欠训练 mid-training 操作点。**K53 无须修改**——E09 是不同问题（固定 KL=0.01，增加训练量能否持续改善速度并形成稳定高性能操作点）。E09-C 先用已有 checkpoint 做零成本轨迹重放，再决定长训（站点 7.5/15/22.5/30/33.6M，33.6M 是预算上限非收敛点）。
- **不要把平台期定义为收敛**：速度停改善但仍有 fall → 记 PLATEAU_UNSTABLE，不能称成功收敛。收敛定义须冻结六维（速度/起步/稳定性/策略/优化器/步态）。
- DESIRED_KL 不必然是对实际策略 KL 的硬约束（自适应 LR 主要经 LR 改变优化路径），需核对源码。

## 4. 主 lever（E09-P2，零训练成本）

- **Launch 前向冲量**：把净前向冲量拆成正向推进 + 负向制动——**减少制动有时比增加推进更有效，且可能同时改善稳定性**。对 sn3/A1/B1 做前 0.8s 动力学对照（前向/负向接触冲量、首次有效推进时刻、脚底滑移、torque saturation、COM/pitch）。
- **Reward Counterfactual Audit**：对快慢轨迹逐步重算 reward，检查累计回报排序是否与实际完赛时间排序一致。核心问题：**起步更快、完赛更早、不跌倒的轨迹是否反而获得更低训练回报？** 若是，调 KL 只是更高效地优化错误目标。
- **阶段化目标**：先观测 launch/accel/cruise/finish 四阶段，找一个明确阶段矛盾（如起步 action-rate penalty 过强），再单变量修改；不立即做四套 policy。
- 次一级：初始姿态/动作相位、步频×步幅（保守局部最优）、credit assignment（gamma/GAE λ/rollout horizon/分区 advantage——可能解释「训练量增加→更快但不稳」；先取证，暂不授权改 gamma/GAE）。

## 5. 可迁移边界（K49 steps → sprint）

- Steps fall penalty 提升（0.5→0.7）同时改善速度+完成率，但**数值不可直接移植**（steps 台阶/落脚 vs sprint 平跑/加速，失败机制不同），必须重新标定；failure-family 分析方法可迁移。
- A1 seed30 是机制研究样本，不是训练目标；须先做跌倒前因果诊断树（对照 sn3/A1/B1 同 seed 轨迹 + 正常完赛样本），**不得专门优化冻结评估集中的 seed30**。failure-family curriculum 若获准，用独立训练种子或训练分布同类扰动。
- 32/32 PASS 只证明通过当前门禁，不证明真实跌倒概率为零。

## 6. E09 工作包与门禁（详见 E09 合同）

- WP：P0 操作点/吞吐/checkpoint 审计（GO）→ P1 E06 Pair 2 收口（GO*，遵守 E06 §7 停止规则→停 pair 2 记录筛查失败）→ P2 Launch/Reward 机制取证（GO，零训练）→ P3 KL0.01 长程（条件 GO，上限 33.6M）→ P4 单变量干预（HOLD）→ P5 Chain+泛化（HOLD）。
- 新门禁 E09-G0..G5（G1 工程意义改善初拟 20ms，须按 Sprint 噪声标定 + 配对 CI，不单独作统计显著性判据）；holdout 集不参与 best checkpoint 选择。
- 最终裁决：E09 立项 GO；K53 修改 NO-GO；直接移植 fall_s=0.7 NO-GO；多变量组合训练 HOLD；不批准无依据搜索 KL 中间值（0.015/0.02/0.025）。