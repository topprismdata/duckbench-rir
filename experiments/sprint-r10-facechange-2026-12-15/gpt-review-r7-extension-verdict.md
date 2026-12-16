# GPT 评审 R7 追加资格审查（DENY，2026-12-15）

会话 6b20bda2-ac64-83ea-ac80-3106f6e469e4，标记 R10-MARK-7f2a-ROUND7。

R10-MARK-7f2a-ROUND7
EXTENSION_VERDICT: DENY
TECHNICAL_VALIDITY: PASS
INTERVENTION_EXPOSURE: ZERO
MECHANISM_VERDICT: INCONCLUSIVE_AT_DOSE
COMPETITION_VERDICT: UNRESOLVED
SCIENTIFIC_HYPOTHESIS: OPEN_UNTESTED
BUDGET_VERDICT: BUDGET_CLOSE
ADDITIONAL_TRAINING: NOT_AUTHORIZED
FACE_A: BUDGET_CLOSED
FACE_B: OPEN_HYPOTHESIS_HOLD
FACE_C: PROCEED
SPRINT_INCUMBENT: KEEP
R10_STATUS: CLOSED_WITH_OPEN_HYPOTHESIS

## 核心理由
1. INCONCLUSIVE_AT_DOSE 是追加的**必要条件非充分条件**（R3 已明确）——否则任何无法
   触及干预区的实验都可自动拿双倍预算，违背有界探针初衷。
2. **完全零暴露**（非小幅不足）：两臂合计 ~1.067 亿 transitions，clip 干预仍未生效；
   四项暴露门全 0（vs 门槛 ≥10⁴ / ≥25% / ≥20% / ≥0.01）。
3. **速度收敛趋势未建立**：批均速末段 1.6-1.7 m/s vs 2.5 天花板；即便第 55 min 触及
   2.5，剩余 5 min 也未必满足四门——追加后再次 INCONCLUSIVE 风险高。
4. **B 比 A 快 30 ms 不能归因 clip**：两臂实际奖励干预差为零；B transitions 多 19.1%
   可能涉及吞吐/轨迹/随机性，非 clip 效应。TS 读数与现任非同口径竞技对照，不据此给
   NO_GAIN/EXPLORE_ONLY。
5. **更长剂量探针不授权**：会成为第三条训练路径，消耗预算并改变冻结的实验结构。

## 最终结算
- mechanism_verdict = INCONCLUSIVE_AT_DOSE；competition_verdict = UNRESOLVED
  （当前回执无正式竞技面板读数）；budget_verdict = BUDGET_CLOSE
- Formative clip 科学假设 = OPEN_UNTESTED（非证伪）
- Face A 训练预算 CLOSED；Face B OPEN_HYPOTHESIS + 预算 HOLD；Face C PROCEED
- Sprint 现任 KEEP（2.217350 s）；不再开 Sprint R11、不重开 A3、不降暴露门

## 真正的收获（GPT 原文）
确定了 stock walker 在当前配方和 30 min 剂量下尚不能成为有效的高速 clip 干预实验载体，
而不是证明 clip 2.8 无效。Sprint 已达标、官方第三，应遵守六轮设计评审的收口纪律，
把剩余资源投入新赛道。

## 下一步（Face C）
1. 保全 Sprint 现任策略、R10 全部 checkpoint、日志及冻结合同
2. 按原预注册完成 wobbly r66 待结算事项
3. 启动 gpu-rush 20 min 基线探针（未开发赛道第一批有效信息）
