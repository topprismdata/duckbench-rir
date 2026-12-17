# Sprint 收口轮 · GPT 总结讨论咨询包 v1（2026-12-17）

标记：**SPRINTCLOSE-1**（请在回复开头回显此标记）

> 依据 SOP `kb/SOP-round-close-gpt-2026-12-12.md`：每轮有新读数的实验收口须以一轮 GPT
> 总结讨论收尾。本包覆盖三轮尚未做过结果后 GPT 收口的 Sprint 工作：**R9 clip 双臂**、
> **R10 formative clip bounded probe**、**P0–P4 零训练探针 + 所有者收口决策 c**。
> 所有数字来自仓内 artifact；给的是摘要与文件路径，不要求你独立复算原始 JSON。

## 0. 要你回答的问题（一句话版）

请按 SOP §2 五项（本轮事实 / 预注册判据对照 / 对既有结论影响 / 未解释残余 / 下一步与停机规则），
对本轮三组工作给出收口裁决（CONFIRM / REVISE / FALSIFY / INCONCLUSIVE / CLOSE_WITH_OPEN_HYPOTHESIS），
并指出任何**过度声明、遗漏的混杂或应保留为 OPEN 的假设**。

## 1. R9 — forward-clip 2.5 → 2.8 双臂（2026-12-14/15）

- 设计：`experiments/sprint-r9-clip-2026-12-14/prereg.md`。A = 原配方（clip 2.5）续训对照，
  B = clip 上限 2.8；同 warm start（dg11r move mv_1eb43cdeffba）、同 seed、各 30 min、CPU learner。
  面板 seeds 8-39（官方 CLI，确定性）。
- 结果（`RESULT.md`，同结构装配补跑）：
  - 单节点导出：现任 2.2210 s / A 2.2440 s / B 2.2510 s；B−A 逐 seed 配对中位 **+9.0 ms**（9/23 胜）。
  - 同结构装配（两臂权重绑 drive + r7 finish）：现任 2.2210 / A 2.2270 / B 2.2380；
    B−A 配对中位 **+10.5 ms**。
  - 两臂续训均劣于各自 start（A 即零改动奖励续训也 +18.5 ms 单节点 / +5.5 ms 装配）。
- 预注册判定：EXPLOIT 需 B−A<0（未达）；DOSE 需 A 胜现任（未达）⇒ **HOLD**，clip 梯 2.5→2.8 关闭。
- 后续：R10 转向 formative clip bounded probe；R9 未提交、未改现任。
- 同轮 head_pitch 扫描（零训练，`experiments/headpitch-scan-r7-2026-12-15/RESULTS.md`）：
  8-39 上 0.65 看似 −8 ms，但 40-63 新鲜带反转 +4.0 ms ⇒ 判 selection-band winner's curse，
  保持 0.60 关闭。

## 2. R10 — formative clip bounded probe（2026-12-15）

- 设计经过 GPT 六轮评审（`experiments/sprint-r10-facechange-2026-12-15/gpt-review-r1..r7`），
  PREREG v2 冻结（sha e375052c…）。
- 结果（`RESULT.md`）：门1 技术有效性两臂 PASS（30.25/30.26 min，MLX fallback None）；
  门2 干预暴露两臂 FAIL **全零**（暴露 transitions 0 / updates 0% / episodes 0% / E_B 0）；
  ⇒ mechanism **INCONCLUSIVE_AT_DOSE**，competition UNRESOLVED，budget BUDGET_CLOSE，
  科学假设 **OPEN_UNTESTED**（非证伪）。
- 所有者覆盖追加：GPT R7 DENY 后所有者授权 A/B 各 +30 min（120 min 硬上限恰满）；
  追加后暴露仍近零（A 10 steps / 0.1% updates；B 5 steps / 0.06% updates）⇒ 结论不变。
  （`OVERRIDE-2026-12-15.md`，resume RNG 限制已披露）
- 结论：stock walker 在当前配方 + ≤60 min 累计剂量下不能成为有效的高速 clip 干预载体；
  R10 彻底收口，不开 Sprint R11、不重开 A3、不降暴露门。

## 3. P0–P4 零训练探针 + 所有者收口决策 c（2026-12-16/17）

- P0 **DG-4** LATE-IMPULSE（现役组装体逐脚接触冲量，31 闭合 seed，双仪器交叉验证）：
  判词 **H1 UNRESOLVED**（动量闭合过门；|J−|/J+ 判据被稳态动量平衡混淆；冠军力数据不可得）。
  新事实：TS 官方回放竞速窗 duty 0.187/脚、81% 双脚腾空、只有 {0,2} 同步双足跳；
  bonuck（KB 来源）duty≈0.65 连续双支撑 {1,2}。
- P1 **DG-5** 晚期 dense 速度项梯度形状：**DEAD**（gate 8.2% 晚 tick 激活，
  |Δg| 仅 progress 的 0.05%，w=10 仍 0.5%，cos≈0）。
- P2 **DG-8** air_time 速度门控梯度形状：**DEAD**（摆动相梯度占比 0.613 ≈ 相位翻转对照 0.614 ≈
  自然占比 0.640 ⇒ 无相位特异性）。
- P3 **DG-13** 接触形态奖励塑形臂梯度门（8 候选 × 三批种子 8-39/40-71/72-103，零训练）：
  **零 ALIVE**；flight_pen w=1 signal 0.030（89% 与长度梯度同向）；stance_late_bonus 与
  zone_poscontrol cos 0.92–0.96 判 POSCONTROL_CLONE。
- P4 **DG-15** BC 动作标签可模仿性门（23 条 quacker 竞速轨迹，provenance 已核 23/23
  torso_reach finish_t == per_seed finish_t；quacker 10 raw move id 权重不可得）：
  合成阳性对照自身失败（action rms 0.889，开环根 x 误差 4.07 m）⇒
  **NOT_EVALUABLE_INSTRUMENT_CANNOT_RECOVER**（冻结规则：阳性对照失败 ⇒ 不对 quacker 作断言）。
  qpos-only 逆解不可恢复 14 维动作（隐藏状态未观测）；若救 BC 需多步 shooting 联合解 + 新 prereg。
- 所有者决策 c（2026-12-17）：**接受 2.217350 s（官方 #3，达标线 ≤2.25 已过），Sprint 收口**；
  H3 剩余路径关闭：a 实验关闭 / b 装置不可恢复关闭 / c 新 donor（R7 Phase B，GOV-1 预算表未落盘）
  决策关闭。状态记 **CLOSED_BY_OWNER_DECISION**（项目选择收口，非科学证伪）。

## 4. 治理现状

- 累计：零训练分钟（本轮 P0–P4）、零提交、零 RUN decision；`plan-budgets.json` 当前不存在（GOV-1 未触碰）。
- 记录：`experiments/sprint-research-2026-12-16/{RESEARCH.md,RESULTS.md,CLOSEOUT-2026-12-17.md}`。
- 本咨询包之前，R9/R10/P0–P4 均未做结果后的 GPT 总结讨论（SOP 欠账）；本轮补做。

## 5. 请裁决

1. R9 的 HOLD 判定与 R10 的 INCONCLUSIVE_AT_DOSE/BUDGET_CLOSE 是否按预注册正确、有无遗漏混杂？
2. P0–P4 的判词（H1 UNRESOLVED / H2·H4 DEAD / H3 a 零 ALIVE、b NOT_EVALUABLE）是否有过度声明？
3. 「接受 2.217、Sprint 收口、H3 CLOSED_BY_OWNER_DECISION（非证伪）」的记录是否诚实完整？
4. 下一轮开工前需要补什么（若有）？
