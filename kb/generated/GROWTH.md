# Growth dashboard (generated)

entities=798 relations=716 tasks=12 claims=131 hypotheses=32

## Evidence distribution

- REPLICATED: 25
- EXPLORATORY: 24
- MEASURED: 21
- STRONG: 17
- SUPPORTED: 12
- ANECDOTAL: 8
- FALSIFIED: 5
- INSUFFICIENT: 4
- CROSS_MODEL_CHALLENGED: 3
- PRIMARY_SOURCE: 3
- SUPPORTED_LOCAL: 2
- UNKNOWN: 1
- INTERPRETED: 1
- VERIFIED: 1
- OFFICIAL_RECEIPT: 1
- MIXED: 1
- WEAK: 1
- None: 1

## Hypothesis status

- TESTABLE: 6
- OPEN: 6
- FALSIFIED: 5
- PROPOSED: 5
- INCONCLUSIVE: 4
- PARTIAL: 2
- SUPPORTED: 1
- REFUTED: 1
- OPEN — 不是新杠杆，而是 K21 的复测（其失效条件『换更强 base 策略后再组合』已满足：base 2.2633 vs 当时 2.41）与 K06 的失效条件（handoff-bank 训练打通）；K58 §2.3② 要求另立 spec + 另批预算；K59 §6.2 奖励错配已非硬门但 H-R2 仍 UNRESOLVED；待 GPT R3 的 Q2 裁决: 1
- SUPPORTED_ON_TESTED_PANEL_OPEN: 1

## Coverage per task

- TASK:duckbench:cliff:v1: claims 2, hypotheses 0
- TASK:duckbench:egg-run:v1: claims 1, hypotheses 0
- TASK:duckbench:hurdles:v4: claims 5, hypotheses 0
- TASK:duckbench:mamas-brood:v2: claims 1, hypotheses 0
- TASK:duckbench:saucer:v1: claims 7, hypotheses 1
- TASK:duckbench:seesaw-race:v1: claims 1, hypotheses 0
- TASK:duckbench:sprint:v6: claims 52, hypotheses 11
- TASK:duckbench:steps:v4: claims 13, hypotheses 2
- TASK:duckbench:sumo:v3: claims 4, hypotheses 0
- TASK:duckbench:turntable:v1: claims 1, hypotheses 1
- TASK:duckbench:wheel:v2: claims 13, hypotheses 1
- TASK:duckbench:wobbly-raft:v5: claims 3, hypotheses 2

## Exclusions (reopen condition)

- EXC:sprint:lr3e-4: 换 KL/critic 配置后
- EXC:saucer:reward-weights: 改机制（角动量/接触）
- EXC:multinode: 有状态分布训练支持
- EXC:e09:launch-timing:timing-grid: a new spec version with a new episode budget and a fresh review; a smaller, earlier or differently-phased intervention, or a different lever (e.g. the first-metre reward), may be tested under a new frozen grid
- EXC:sprint:eval-noise: 官方评估器暴露噪声参数，或规则允许策略带 std 提交

## Decision evidence use

- DEPENDS_ON: 37 edges
- EVALUATED_ON: 11 edges
- SUPPORTS: 6 edges
- DERIVES_FROM: 4 edges
- REVISES: 4 edges
- BOUND_TO: 2 edges
- SUPERSEDES: 2 edges

## Orphan claims (no SUPPORTS/REFUTES)

- CLM:K17:01
- CLM:K21:01
- CLM:S3:04
- CLM:STACK:04
- CLM:STACK:05
- CLM:K26:perf
- CLM:K26:methodology
- CLM:K33:01
- CLM:K33:02
- CLM:K35:01
- CLM:sprint:sn1:generalization
- CLM:wheel:wn1:leaderboard
- CLM:raft:hard:official
- CLM:raft:hard:competitiveness
- CLM:wheel:w50:no-improve
- CLM:sprint:fwd-clip-binds
- CLM:sumo:m1-local-vs-baseline
- CLM:framework:protocol-vs-instance
- CLM:sprint:archive-late-ceiling
- CLM:corr:wobbly:night-2026-12-14
- CLM:corr:wobbly:night-2026-12-14:c4wheel
- OBS:sprint:r48-hinge-best-2.27

## Growth metrics (v0.2, DB-KG-04 honest denominators)

- M01a_task_registration: 12/12 tasks have ≥1 claim or hypothesis (registration, not knowledge coverage)
- M01b_target_knowledge_coverage: NO_TARGET_LIST — 未定义每任务目标知识点，无法计算真正覆盖率
- M02_competency_attainment: 3/3 competencies passed by a CAS whose spec matches
- M03_evidence_distribution: {'REPLICATED': 25, 'STRONG': 17, 'FALSIFIED': 5, 'ANECDOTAL': 8, 'EXPLORATORY': 24, 'SUPPORTED': 12, 'UNKNOWN': 1, 'MEASURED': 21, 'INTERPRETED': 1, 'SUPPORTED_LOCAL': 2, 'VERIFIED': 1, 'OFFICIAL_RECEIPT': 1, 'CROSS_MODEL_CHALLENGED': 3, 'PRIMARY_SOURCE': 3, 'MIXED': 1, 'INSUFFICIENT': 4, 'WEAK': 1, None: 1}
- M04_hypothesis_cycle: 42 min (n=8)
- M05_hypothesis_throughput: 8 closed in session SES:2026-11-28 (window 20:00Z→06:00Z)
- M06_experiment: registered 23/31; protocol-valid 12/31; repeated 1/44
- M07_transfer: METHOD: 1/1 positive; POLICY: 0/1 positive
- M08_decision_evidence: 29/54 decisions cite in-scope, non-retracted, pre-decision evidence
- M08_note: LEGACY 口径（v0.2）：只数“决策引用了当时在域内、未撤回、决策前的证据”，不区分冻结决策与上线前记录，也不区分已结算动作。新的覆盖口径见 `scripts/kb/settle.py coverage()`（请求/查询/入口尝试/真实启动/结算分列，拒绝/未结/失败/零样本单列）；两者不得相加或互相替代。
