# GPT KB 优化审计（2026-12-03）

## 1. 证据链审计

### K37 结构问题（3处，全部认同）
1. RES → EVALUATED_ON → EV → 删除；官方评价与本地评价独立
2. EXP → SUPPORTS → CLM → EXP → PRODUCES → RUN/ART；再由评价证据支持Claim
3. CLM → SUPPORTS → SCP → CLM → SCOPED_BY → SCP

### K37 审计发现（CLM:K37:01/02, HYP:K37:01/02/03）
- CLM:K37:01 → CONDITIONAL SUPPORTED（性能观察层）
- CLM:K37:02 → CONDITIONAL SUPPORTED（Checkpoint差异层）
- resume > init → NOT SUPPORTED（处理效应不可识别）
- Adam 因果机制 → OPEN
- 跨赛事迁移 → OPEN
- 三篇论文 → MOTIVATES（不支撑 claim）
- SHA256 链 → NEED_EVIDENCE
- 建议拆成三个独立知识单元：K37-PERFORMANCE / K37-RESTART-EFFECT / K37-OPTIMIZER-MECHANISM

## 2. 四项实验入库（Sprint S-N1, Saucer A2a, Wheel W-N1, Wobbly-raft）

### Sprint S-N1
- SPRINT-SN1-PERFORMANCE: 2.2862 s → CONDITIONAL_SUPPORTED
- SPRINT-SN1-OFFICIAL: 2.29 s rank 4/11 → CONDITIONAL_SUPPORTED
- SPRINT-SN1-GENERALIZATION: 能稳定优于此前最佳 → OPEN

### Saucer A2a
- SAUCER-A2A-LOCAL: TS 60.062 rpm → CONDITIONAL_SUPPORTED
- SAUCER-A2A-HF: H/F 60.422 rpm → CONDITIONAL_SUPPORTED
- SAUCER-A2A-OFFICIAL: 60.27 rpm rank 1/6 → CONDITIONAL_SUPPORTED
- SAUCER-A2A-RESUME-EFFECT: resume优于init → OPEN
- SAUCER-A2A-ADAM-MECHANISM: Adam状态保留导致收益 → OPEN

### Wheel W-N1
- WHEEL-WN1-LOCAL: 5.31 s → CONDITIONAL_SUPPORTED
- WHEEL-WN1-REGRESSION: 未达改善门槛 → SUPPORTED（仅限该实验合同）
- WHEEL-WN1-LEADERBOARD: 未提交 → NOT_APPLICABLE

### Wobbly-raft
- RAFT-HARD-LOCAL: 1.000 pts/round → CONDITIONAL_SUPPORTED
- RAFT-RATING: 1819 rating → CONDITIONAL_SUPPORTED
- RAFT-OFFICIAL: 无正式提交 → NOT_APPLICABLE
- RAFT-COMPETITIVENESS: 是否接近冠军1931 → OPEN

## 3. 文献支撑评估

- Engstrom2020 → PPO实现细节 → MOTIVATES（不支撑具体成绩）
- Andrychowicz2021 → On-policy Actor-Critic设计 → MOTIVATES（不支撑具体成绩）
- Agarwal2021 → 统计不确定性 → MOTIVATES（不支撑具体成绩）

关系分为：SUPPORTS / MOTIVATES / CONTRADICTS / QUALIFIES / IMPLEMENTS

## 4. 缺口与下一步

### Sprint: HOLD 长程训练
- SN-R1/R2/R3 剂量响应实验（10min/20min/40min）
- S/H/F 分离，H池配对比较

### Wheel: STOP rim参数方向
- WN-D1/D2/D3 运动学分解实验
- 记录角速度、轮缘切向速度、滑移率、轮面接触状态、单位转动对应前进位移、DNF比例

### Wobbly-raft: DON'T train
- RF-01/02/03/04 提交验证（检查格式 → 本地重跑 → 提交 → 对比）

### Saucer: P2 后续研究
- Matched restart 对比

## 5. 自动化验证流程（两阶段）

### 自动生成阶段
01 · EXP (实验合同)
02 · RUN (训练执行)
03 · ART + EV (原始日志 + SHA256)
04 · RES (官方提交回执)
05 · CLM Draft (候选Claim)

### 独立验证阶段
- G-E (Evidence completeness)
- G-S (Statistical validity)
- G-C (Claim scope validity)
- 人工/独立审查者批准 Claim 认识论状态

## 6. KB架构

保留三层（ontology.json + JSONL + SQLite），逻辑拆分为：
- Knowledge Ledger (knowledge.jsonl)
- Experiment Ledger (experiments.jsonl)
- Evidence Ledger (evaluations.jsonl)
- 统一关系账本 (relations.jsonl)
- graph.sqlite (查询投影)

新增实体类型：Limitation, SubmissionAttempt, EvaluationProtocol, ResearchDecision

## 7. 最终GO/NO-GO

| 工作 | 裁决 |
|------|------|
| 保留Ontology + JSONL + SQLite | GO |
| 逻辑拆分三个账本 | GO |
| 物理拆成三个独立事实源 | NO-GO |
| 四项实验入库 | GO |
| K37关系修复 | GO |
| 三篇论文直接支持具体成绩 | NO-GO |
| 自动生成候选Claim | GO |
| 自动批准Claim | NO-GO |
| Sprint继续长程训练 | HOLD |
| Wheel继续调rim | NO-GO |
| Wobbly-raft立即续训 | NO-GO |
| Saucer直接宣称resume优于init | NO-GO |

## 8. 应用结果（2026-12-03）

### K37 结构修复（已执行）
1. RES:saucer:a2a-resume:official → EVALUATED_ON → EV:saucer:a2a-resume:hf **已删除**
2. EV:saucer:a2a-resume:official **已创建**（官方评价，独立于本地H/F）
3. RES:saucer:a2a-resume:official → EVALUATED_ON → EV:saucer:a2a-resume:official **已创建**
4. RUN:saucer:a2a-resume **已创建**（r35_saucer_a2a_resume）
5. EXP:saucer:a2a-resume → PRODUCES → RUN:saucer:a2a-resume **已创建**
6. 验证：entities=421 relations=348 warnings=0 errors=0

### 三项实验入库（已执行）
Sprint S-N1: EXP:sprint:sn1, RUN:sprint:sn1, EV:sprint:sn1:local, RES:sprint:sn1:official, CLM:sprint:sn1:performance/official/generalization
Wheel W-N1: EXP:wheel:wn1, RUN:wheel:wn1, EV:wheel:wn1:local, CLM:wheel:wn1:local/regression/leaderboard
Wobbly-raft: EXP:raft:hard, RUN:raft:hard, EV:raft:hard:local, CLM:raft:hard:local/rating/official/competitiveness

### 文献入库（已执行）
- LIT:engstrom2020 (arXiv:2005.12729, ICLR 2020) — VERIFIED
- LIT:andrychowicz2021 (arXiv:2106.06860, ICLR 2021) — VERIFIED
- LIT:agarwal2021 (arXiv:2108.13264, NeurIPS 2021) — VERIFIED

### 未执行（待 ontology 扩展）
- LIT → MOTIVATES → HYP 关系 — MOTIVATES 不在 ontology 中，需用户批准后扩展
- CLM → SCOPED_BY → SCP 关系 — SCOPED_BY 不在 ontology 中，需用户批准后扩展
- EXP → PRODUCES → ART 关系 — ART 实体需创建（checkpoint/log/JSON）
- Limitation/SubmissionAttempt/EvaluationProtocol/ResearchDecision 实体类型 — 需用户批准后扩展 ontology
