# Knowledge graph (generated — do not edit)

Entities: 257 · relations: 229 · types: 33

## Claims and their evidence

- **CLM:A2:01** — Saucer radius effect is weak *(EXPLORATORY)*
  - ← OBS:saucer:radius-drdt (Observation: Saucer radius vs rpm growth)
- **CLM:K03:01** — Steps recipe *(STRONG)*
  - ← EV:s2b:server (EvaluationRun: steps champion hidden)
  - ← ATT:steps (CompetitionAttempt: Steps champion attempt)
  - ← LB:steps (LeaderboardSnapshot: Steps LB)
- **CLM:K13:01** — Cross-task weights fail *(REPLICATED)*
  - ← ART:t2p:cross (EvidenceArtifact: cross-task eval)
- **CLM:K17:01** — Hurdles reward fix improves *(REPLICATED)*
- **CLM:K18:01** — Hurdles champion 2.03 *(STRONG)*
  - ← ATT:hurdles (CompetitionAttempt: Hurdles champion attempt)
  - ← LB:hurdles (LeaderboardSnapshot: Hurdles LB)
- **CLM:K18:02** — Local-hidden consistency *(REPLICATED)*
  - ← EV:hfast50:local (EvaluationRun: hfast50 on 8-71)
- **CLM:K19:01** — Sprint clip fix *(REPLICATED)*
  - ← ART:sprintf20:json (EvidenceArtifact: sprintf20 8-71 eval)
- **CLM:K19:02** — Sprint 2.40 *(STRONG)*
  - ← EV:sprintf80:local (EvaluationRun: sprintf80 on 8-71)
  - ← ATT:sprint (CompetitionAttempt: Sprint 2.40 attempt)
  - ← ART:sprintf50:json (EvidenceArtifact: sprintf50 8-71 eval)
- **CLM:K21:01** — Handoff finish no gain *(FALSIFIED)*
- **CLM:K24:01** — Accel penalty no gain *(FALSIFIED)*
  - ← EV:sprintf80:local (EvaluationRun: sprintf80 on 8-71)
  - ← RES:sprintf80 (MetricResult: sprint 2.41)
- **CLM:K25:iowrite** — Checkpoint write load is the main cause of the slowdown (superseded) *(FALSIFIED)*
  - ← CEX:K26:iowrite (Counterexample: Write load amortises to nothing; agent interference dominates)
- **CLM:K25:rate** — The steps step-speed discount is 18.4x (superseded) *(FALSIFIED)*
  - ← CEX:K26:rate (Counterexample: The 18.4x ratio was a polluted single sample)
- **CLM:K26:01** — Steps 链可在 Windows 本机复现 *(SUPPORTED)*
  - ← EV:omp_st_t0:8_71 (EvaluationRun: omp_st_t0 local 8-71)
  - ← RES:omp_st_t0:8_71 (MetricResult: omp_st_t0 best-half on 8-71)
  - ← EV:omp_st_s2:8_71 (EvaluationRun: omp_st_s2 local 8-71)
  - ← RES:omp_st_s2:8_71 (MetricResult: omp_st_s2 best-half on 8-71)
- **CLM:K26:02** — Six duel challenges entered for the first time (zero training) *(SUPPORTED)*
  - ← ATT:cliff (CompetitionAttempt: cliff duel entry (first entry))
  - ← ATT:wobbly-raft (CompetitionAttempt: wobbly-raft duel entry (first entry))
  - ← ATT:sumo (CompetitionAttempt: sumo duel entry (first entry))
  - ← ATT:egg-run (CompetitionAttempt: egg-run duel entry (first entry))
  - ← ATT:seesaw-race (CompetitionAttempt: seesaw-race duel entry (first entry))
  - ← ATT:mamas-brood (CompetitionAttempt: mamas-brood duel entry (first entry))
  - ← ATT:saucer (CompetitionAttempt: Saucer attempt (zero-training knob sweep))
- **CLM:K26:03** — the Steps chain reproduces on Windows and the continuation keeps paying *(SUPPORTED)*
  - ← ATT:steps:chain (CompetitionAttempt: Steps attempt from the Windows chain rebuild)
  - ← RES:omp_st_s2c:8_71 (MetricResult: omp_st_s2c best-half on 8-71)
  - ← RES:omp_st_s2c:8_39 (MetricResult: omp_st_s2c best-half on 8-39)
  - ← RES:omp_st_s2c:0_7 (MetricResult: omp_st_s2c best-half on 0-7)
- **CLM:K26:budget** — On a slow machine, spend the budget on the hypothesis, not on re-deriving known baselines *(SUPPORTED)*
  - ← RES:chain:spend (MetricResult: machine minutes spent on baseline reproduction vs the hypothesis)
- **CLM:K26:citations** — the external advice's citations are real, but a quarter of its identifier strings do not resolve *(SUPPORTED)*
  - ← LIT:cite:prechelt1998 (LiteratureSource: Early Stopping – But When?)
  - ← LIT:cite:awac2020 (LiteratureSource: Accelerating Online Reinforcement Learning with Offline Datasets)
  - ← LIT:cite:bendavid2010 (LiteratureSource: A theory of learning from different domains)
  - ← LIT:cite:saltzer1975 (LiteratureSource: The Protection of Information in Computer Systems)
  - ← LIT:cite:meyer1992 (LiteratureSource: Applying Design by Contract)
  - ← LIT:cite:demillo1978 (LiteratureSource: Hints on Test Data Selection: Help for the Practicing Programmer)
  - ← LIT:cite:parnas1972 (LiteratureSource: On the Criteria To Be Used in Decomposing Systems into Modules)
  - ← LIT:cite:humble2010 (LiteratureSource: Continuous Delivery)
  - ← LIT:cite:pythonsignal (LiteratureSource: signal — Set handlers for asynchronous events)
  - ← LIT:cite:intel_337344 (LiteratureSource: 8th and 9th Generation Intel Core Processor Families Datasheet, Vol. 1, 337344-005, Section 5.1.2 / 5.2)
- **CLM:K26:interference** — On this box the agent's own evaluations are the dominant source of training slowdown *(SUPPORTED)*
  - ← RES:rate:interference (MetricResult: worst per-iteration rate while evaluations ran)
- **CLM:K26:rate** — Size a long run by the P90 floor rate, measured on the machine that will run it *(SUPPORTED)*
  - ← RES:rate:floor (MetricResult: P90 floor rate of the steps training)
  - ← LIT:cite:prechelt1998 (LiteratureSource: Early Stopping – But When?)
  - ← LIT:cite:awac2020 (LiteratureSource: Accelerating Online Reinforcement Learning with Offline Datasets)
- **CLM:K26:select** — Do not pick a checkpoint on the pool you report from *(SUPPORTED)*
  - ← RES:select:pick (MetricResult: how much worse the 8-71-selected candidate is)
  - ← LIT:cite:prechelt1998 (LiteratureSource: Early Stopping – But When?)
- **CLM:REP:01** — Local evaluation is deterministic per seed *(REPLICATED)*
  - ← ART:hfast50:rep1 (EvidenceArtifact: hfast50 repeat eval #1)
  - ← ART:hfast50:rep2 (EvidenceArtifact: hfast50 repeat eval #2)
- **CLM:S3:01** — Capacity arm needs weight grafting *(EXPLORATORY)*
  - ← OBS:S3:scratch-wide (Observation: Wide net from scratch cannot walk)
- **CLM:S3:02** — Net2Wider is function-preserving here *(REPLICATED)*
  - ← OBS:net2wider (Observation: Net2Wider preserves the policy function)
  - ← OBS:wide:seed-flips (Observation: Widened policy fall flips)
  - ← OBS:wide:noisy-start (Observation: Symmetry-broken wide start keeps 2.41)
- **CLM:S3:03** — Capacity arm requires identical reward and start function *(ANECDOTAL)*
  - ← OBS:S3:null-test (Observation: Identical-replica net2wider is a null test)
- **CLM:S3:04** — Capacity arm: wider net gives no gain at 10 min *(EXPLORATORY)*
- **CLM:T1:01** — Turntable bank is representative by construction *(ANECDOTAL)*
  - ← OBS:T1:bank (Observation: Turntable bank recorded from stock pre-roll)
- **CLM:W1:01** — Wheel gap is sustained rim speed *(EXPLORATORY)*
  - ← OBS:wheel:rim-saturation (Observation: Wheel rim speed saturates at 0.66 m/s)
- **CLM:W1:02** — Wheel bottleneck is deceleration events *(EXPLORATORY)*
  - ← OBS:wheel:accel-balance (Observation: Wheel rim accel/decel balance)

## Hypotheses

- HYP:A2 [PARTIAL] 接触半径/力矩臂可提升 saucer rpm
- HYP:H1 [SUPPORTED] 奖励的参考节奏约束是 Hurdles 瓶颈
- HYP:S1 [FALSIFIED] 前 2 s 加速不足是 Sprint 差距主因
- HYP:S3 [FALSIFIED] Sprint 2.40→2.17 的差距来自策略容量或训练栈，而不是奖励塑形（H-S1 已证伪）
- HYP:S4 [FALSIFIED] finish 节点在前序状态分布上训练可提升组合
- HYP:T1 [REFUTED] roll 入口状态代表性限制 turntable
- HYP:W1 [PARTIAL] 轮缘切向加速度奖励可提升 wheel

## Exclusions (do not repeat without reopening condition)

- EXC:multinode: 节点拆分/异权重拼接 — reopen if 有状态分布训练支持
- EXC:saucer:reward-weights: w_spin/w_peak/end_s 调整 — reopen if 改机制（角动量/接触）
- EXC:sprint:lr3e-4: REW:sprint:fast + LR_FIXED=3e-4 — reopen if 换 KL/critic 配置后

## Types

- AssessmentSpec: 3
- BudgetAllocation: 2
- Claim: 28
- Competency: 3
- CompetencyAssessment: 3
- Competition: 1
- CompetitionAttempt: 11
- Counterexample: 3
- Decision: 3
- Environment: 2
- EvaluationProtocol: 7
- EvaluationRun: 24
- EvidenceArtifact: 22
- Exclusion: 3
- Experiment: 11
- HostContract: 2
- Hypothesis: 7
- LeaderboardSnapshot: 10
- Learner: 1
- LearningActivity: 8
- LearningObjective: 1
- LearningResource: 7
- LiteratureSource: 14
- MetricDefinition: 6
- MetricResult: 24
- Observation: 9
- ResearchSession: 1
- RewardVersion: 7
- Scope: 13
- SeedSet: 3
- Task: 12
- TrainingRun: 4
- TransferAssessment: 2
