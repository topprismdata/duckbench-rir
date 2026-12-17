# TASK:duckbench:steps:v4 (v4)
cutoff: 2026-12-04T00:00:00+08:00
blockers: ['evidence_gaps_present', 'route_binding_unverified']

## adverse (8)
- CEX:K26:iowrite | counterexample | Counterexample | Write load amortises to nothing; agent interference dominates | 5.3 MB/每 30 迭代 ≈ 0.06 MB/s，均摊不足 0.002 s/迭代；而同一台机器上只要 agent 一跑批量 eval，速率立刻 2.3–2.7 → 4.0…15.1 s/迭代，一停立刻回来
- CEX:K26:rate | counterexample | Counterexample | The 18.4x ratio was a polluted single sample | 18.4× 来自被并发污染的单点瞬时采样；干净校准得 1.83 s/迭代（≈5.5×），且长跑 9.4 小时稳态 2.27–2.67 s/迭代无衰减
- CLM:K13:01 | negative_result | Claim | Cross-task weights fail | 跨任务权重复用在 wheel/hurdles 失败
- CLM:K25:iowrite | refuted_record | Claim | Checkpoint write load is the main cause of the slowdown (superseded) | checkpoint 写盘是掉速主因（每 30 迭代写 5.3 MB，落到已用 95% 的盘上）
- CLM:K25:rate | refuted_record | Claim | The steps step-speed discount is 18.4x (superseded) | 本机 steps 的步速折扣为 18.4×（据一次瞬时 1.4k sps 采样），据此 Steps 链需 567 Win-min，装不进预算
- CLM:K26:tail | negative_result | Claim | the leaderboard's best-half metric hides that the submitted policy fails about 6% of seeds | 我们提交的 s2c 策略在 64 个本地种子上有 4 个(6.2%)在 30 s 上限内没有完赛；榜上显示的 5.234/5.257 是 best-half 口径，主动丢弃了最差的一半。上一段 s2b 的失败率是 14.1%，所以续训不仅改善了 best-half，也改善了尾部——但两个策略都不是'不会崩'的。
- RES:select:pick | negative_result | MetricResult | how much worse the 8-71-selected candidate is | toolkit export 6.529 on 8-71; the three best 8-71 candidates were 6.563 / 6.606 / 6.632
- TRA:policy-steps-hurdles | negative_result | TransferAssessment | Steps policy does not transfer | Steps policy does not transfer

## positive (99)
- ART:chain:spend | supporting_record | EvidenceArtifact | the chain's budget ledger | the chain's budget ledger
- ART:omp_st_s2:8_71 | supporting_record | EvidenceArtifact | omp_st_s2 local 8-71 gate | omp_st_s2 local 8-71 gate
- ART:omp_st_s2c:0_7 | supporting_record | EvidenceArtifact | omp_st_s2c local 0-7 gate | omp_st_s2c local 0-7 gate
- ART:omp_st_s2c:8_39 | supporting_record | EvidenceArtifact | omp_st_s2c local 8-39 gate | omp_st_s2c local 8-39 gate
- ART:omp_st_s2c:8_71 | supporting_record | EvidenceArtifact | omp_st_s2c local 8-71 gate | omp_st_s2c local 8-71 gate
- ART:omp_st_t0:8_71 | supporting_record | EvidenceArtifact | omp_st_t0 local 8-71 gate | omp_st_t0 local 8-71 gate
- ART:rate:floor | supporting_record | EvidenceArtifact | steps training log, thermally saturated (rate source) | steps training log, thermally saturated (rate source)
- ART:rate:interference | supporting_record | EvidenceArtifact | the same log, showing the agent-interference spikes | the same log, showing the agent-interference spikes
- ART:select:pick | supporting_record | EvidenceArtifact | candidate scores on 8-71 vs the toolkit's export | candidate scores on 8-71 vs the toolkit's export
- ART:steps:s2b | supporting_record | EvidenceArtifact | steps s2b 8-71 | steps s2b 8-71
- ART:t2p:cross | supporting_record | EvidenceArtifact | cross-task eval | cross-task eval
- ART:tail:s2c | supporting_record | EvidenceArtifact | the full seed distribution of the s2c policy (64 seeds) | the full seed distribution of the s2c policy (64 seeds)
- ATT:hurdles | supporting_record | CompetitionAttempt | Hurdles champion attempt | Hurdles champion attempt
- ATT:steps | supporting_record | CompetitionAttempt | Steps champion attempt | Steps champion attempt
- ATT:steps:chain | supporting_record | CompetitionAttempt | Steps attempt from the Windows chain rebuild | produced by the chain rebuild (omp_st_s2c); the previous record was 5.70 (attempt v1bp96ckz5uw)
- CAS:reward-audit:hurdles | supporting_record | CompetencyAssessment | Reward audit shown on Hurdles | Reward audit shown on Hurdles
- CLM:K03:01 | supporting_record | Claim | Steps recipe | 自有弱策略 + 长续训使 steps 6.37→5.71
- CLM:K17:01 | supporting_record | Claim | Hurdles reward fix improves | 解除参考节奏约束后 hurdles 8–71 从 2.84 降到 2.40
- CLM:K18:01 | supporting_record | Claim | Hurdles champion 2.03 | hfast50 在服务器隐藏 24 种子取得 2.03 s，#1
- CLM:K26:01 | supporting_record | Claim | Steps 链可在 Windows 本机复现 | Steps v4 的 t0/s2 链在本机(Windows, CPU learner)复现成功: t0 本地 8-71 6.747 (Mac 6.60), s2 6.529 (Mac 6.372)
- CLM:K26:03 | supporting_record | Claim | the Steps chain reproduces on Windows and the continuation keeps paying | Steps 链在本机（Windows, CPU learner）完整跑通：s2b 8-71 = 5.867 （Mac 5.71，差 +0.16 = 本机 learner 的系统差距），续训段 s2c 把本地 8-71 推进到 5.257，并据此提交
- CLM:K26:budget | supporting_record | Claim | On a slow machine, spend the budget on the hypothesis, not on re-deriving known baselines | 本轮 12 小时机时里只有 s2c 一段能产生新知识，t0/s2/s2b 三段只是重新推导已知的 5.71；复现基线是被迫的（Mac 的 .mlp.bin 不在仓里也下载不到），但此前没有把它写进契约，于是它看起来像普通训练计划。现已固化为契约第 8 条门禁：每段须声明 TEST_HYPOTHESIS / REPRODUCE_BASELINE，且假设段墙钟不得少于基线段
- CLM:K26:citations | supporting_record | Claim | the external advice's citations are real, but a quarter of its identifier strings do not resolve | Gemini 给出的 10 个出处里, 9 个经注册机构(Crossref / OpenLibrary / arXiv / Python 文档)核实为真实存在, 0 个是编造的; 但它给出的标识符串有 4 个解析不了(Prechelt 1998 的 DOI、DeMillo 1978 的 DOI、Parnas 1972 的 DOI、Humble & Farley 2010 的 ISBN)——作品本身是真的, 只是标识符不对。Intel 数据手册被出版商反爬挡住, 记为'未核实', 不能记为'假'。
- CLM:K26:interference | supporting_record | Claim | On this box the agent's own evaluations are the dominant source of training slowdown | 本机连续满载 9.4 小时稳态速率无衰减（s2b#2 2.67 s/iter、s2c 2.27 s/iter）；掉速由 agent 的并发 eval/sim 主导，已由运行时资源锁 hook 机制化拦截
- CLM:K26:rate | supporting_record | Claim | Size a long run by the P90 floor rate, measured on the machine that will run it | 长训的墙钟预算就是它的学习量预算；换算率必须用干净机器上实测的 P90 地板速率（本次 4.75 s/迭代）乘 1.05，而不是单点瞬时 sps、冷机校准值或日志尾部
- CLM:K26:select | supporting_record | Claim | Do not pick a checkpoint on the pool you report from | 用 8-71 从候选里挑策略反而挑到比 kit 自己导出更差的策略（kit 导出 6.529，按 8-71 挑的三个最好是 6.563/6.606/6.632）；候选应取 kit 的导出（它在 seeds 100-115 上选），8-71 只用于排段次，8-39 才是纯盲测
- DEC:CT07 | supporting_record | Decision | GPT accepts 2/6 | 接受 2/6 为阶段交付；Sprint 最后 20 min 需新假设
- EPR:budget-ledger | supporting_record | EvaluationProtocol | machine time accounting from the budget ledger | machine time accounting from the budget ledger
- EPR:local-0-7 | supporting_record | EvaluationProtocol | Local 0-7 best-half | Local 0-7 best-half
- EPR:local-8-39 | supporting_record | EvaluationProtocol | Local 8-39 best-half | Local 8-39 best-half
- EPR:local-8-71 | supporting_record | EvaluationProtocol | Local 8-71 best-half | Local 8-71 best-half
- EPR:rate-floor | supporting_record | EvaluationProtocol | training rate floor measurement | training rate floor measurement
- EPR:selection-bias | supporting_record | EvaluationProtocol | selection-bias check on the reporting pool | selection-bias check on the reporting pool
- EPR:server-hidden | supporting_record | EvaluationProtocol | Server hidden 24 | Server hidden 24
- EV:chain:spend | supporting_record | EvaluationRun | machine time spent per chain segment | machine time spent per chain segment
- EV:omp_st_s2:0_7 | supporting_record | EvaluationRun | omp_st_s2 local 0-7 | omp_st_s2 local 0-7
- EV:omp_st_s2:8_39 | supporting_record | EvaluationRun | omp_st_s2 local 8-39 | omp_st_s2 local 8-39
- EV:omp_st_s2:8_71 | supporting_record | EvaluationRun | omp_st_s2 local 8-71 | omp_st_s2 local 8-71
- EV:omp_st_s2c:0_7 | supporting_record | EvaluationRun | omp_st_s2c local 0-7 | omp_st_s2c local 0-7
- EV:omp_st_s2c:8_39 | supporting_record | EvaluationRun | omp_st_s2c local 8-39 | omp_st_s2c local 8-39
- EV:omp_st_s2c:8_71 | supporting_record | EvaluationRun | omp_st_s2c local 8-71 | omp_st_s2c local 8-71
- EV:omp_st_t0:0_7 | supporting_record | EvaluationRun | omp_st_t0 local 0-7 | omp_st_t0 local 0-7
- EV:omp_st_t0:8_39 | supporting_record | EvaluationRun | omp_st_t0 local 8-39 | omp_st_t0 local 8-39
- EV:omp_st_t0:8_71 | supporting_record | EvaluationRun | omp_st_t0 local 8-71 | omp_st_t0 local 8-71
- EV:rate:floor | supporting_record | EvaluationRun | floor rate of the steps training on this box | floor rate of the steps training on this box
- EV:rate:interference | supporting_record | EvaluationRun | rate degradation while the agent ran batch evaluations | rate degradation while the agent ran batch evaluations
- EV:s2b:server | supporting_record | EvaluationRun | steps champion hidden | steps champion hidden
- EV:select:pick | supporting_record | EvaluationRun | does picking a checkpoint on the reporting pool help? | does picking a checkpoint on the reporting pool help?
- EV:tail:s2c | supporting_record | EvaluationRun | tail-risk evaluation of the submitted s2c policy | tail-risk evaluation of the submitted s2c policy
- EXP:steps:s2b | supporting_record | Experiment | Steps 20-min continuation | Steps 20-min continuation
- LA:adopt-gemini-framework | supporting_record | LearningActivity | 把 Gemini 的两轮建议落成机制 | the advice was adopted as mechanisms, not as prose; every rule it produced has a mutation test or a command-level acceptance
- LA:exp-hurdles | supporting_record | LearningActivity | Hurdles reward-fix experiment | Hurdles reward-fix experiment
- LA:reflect-k17 | supporting_record | LearningActivity | Reflect on Hurdles reward fix | Reflect on Hurdles reward fix
- LB:hurdles | supporting_record | LeaderboardSnapshot | Hurdles LB | Hurdles LB
- LB:steps | supporting_record | LeaderboardSnapshot | Steps LB | Steps LB
- LB:steps:chain | supporting_record | LeaderboardSnapshot | Steps LB after the chain attempt | Steps LB after the chain attempt
- LIT:cite:awac2020 | supporting_record | LiteratureSource | Accelerating Online Reinforcement Learning with Offline Datasets | Accelerating Online Reinforcement Learning with Offline Datasets
- LIT:cite:bendavid2010 | supporting_record | LiteratureSource | A theory of learning from different domains | A theory of learning from different domains
- LIT:cite:demillo1978 | supporting_record | LiteratureSource | Hints on Test Data Selection: Help for the Practicing Programmer | Hints on Test Data Selection: Help for the Practicing Programmer
- LIT:cite:humble2010 | supporting_record | LiteratureSource | Continuous Delivery | Continuous Delivery
- LIT:cite:intel_337344 | supporting_record | LiteratureSource | 8th and 9th Generation Intel Core Processor Families Datasheet, Vol. 1, 337344-005, Section 5.1.2 / 5.2 | 8th and 9th Generation Intel Core Processor Families Datasheet, Vol. 1, 337344-005, Section 5.1.2 / 5.2
- LIT:cite:meyer1992 | supporting_record | LiteratureSource | Applying Design by Contract | Applying Design by Contract
- LIT:cite:parnas1972 | supporting_record | LiteratureSource | On the Criteria To Be Used in Decomposing Systems into Modules | On the Criteria To Be Used in Decomposing Systems into Modules
- LIT:cite:prechelt1998 | supporting_record | LiteratureSource | Early Stopping – But When? | Early Stopping – But When?
- LIT:cite:pythonsignal | supporting_record | LiteratureSource | signal — Set handlers for asynchronous events | signal — Set handlers for asynchronous events
- LIT:cite:saltzer1975 | supporting_record | LiteratureSource | The Protection of Information in Computer Systems | The Protection of Information in Computer Systems
- LR:citations:verification | supporting_record | LearningResource | the citation verification run | the citation verification run
- LR:gemini:round1-adjudication | supporting_record | LearningResource | Gemini 裁决原文（第一轮） | Gemini 裁决原文（第一轮）
- LR:gemini:round2-framework | supporting_record | LearningResource | Gemini 框架设计原文（第二轮） | Gemini 框架设计原文（第二轮）
- MET:steps:best-half:v1 | supporting_record | MetricDefinition | steps best-half | steps best-half
- RES:acc:local | supporting_record | MetricResult | sprintacc on 8-71 value | sprintacc on 8-71 value
- RES:chain:spend | supporting_record | MetricResult | machine minutes spent on baseline reproduction vs the hypothesis | t0 40.5 + s2 38.3 = 78.8 min plus s2b 215 min; only s2c (the TEST_HYPOTHESIS segment) can produce a number that is not already published
- RES:fin18:local | supporting_record | MetricResult | fin18 on 8-71 value | fin18 on 8-71 value
- RES:hfast20:local | supporting_record | MetricResult | hfast20 on 8-71 value | hfast20 on 8-71 value
- RES:hfast50 | supporting_record | MetricResult | hurdles 2.025 | hurdles 2.025
- RES:omp_st_s2:0_7 | supporting_record | MetricResult | omp_st_s2 best-half on 0-7 | omp_st_s2 best-half on 0-7
- RES:omp_st_s2:8_39 | supporting_record | MetricResult | omp_st_s2 best-half on 8-39 | omp_st_s2 best-half on 8-39
- RES:omp_st_s2:8_71 | supporting_record | MetricResult | omp_st_s2 best-half on 8-71 | omp_st_s2 best-half on 8-71
- RES:omp_st_s2c:0_7 | supporting_record | MetricResult | omp_st_s2c best-half on 0-7 | the 0-7 pool is reported only, never gated (8 seeds, and it is the easiest pool)
- RES:omp_st_s2c:8_39 | supporting_record | MetricResult | omp_st_s2c best-half on 8-39 | the 0-7 pool is reported only, never gated (8 seeds, and it is the easiest pool)
- RES:omp_st_s2c:8_71 | supporting_record | MetricResult | omp_st_s2c best-half on 8-71 | the 0-7 pool is reported only, never gated (8 seeds, and it is the easiest pool)
- RES:omp_st_t0:0_7 | supporting_record | MetricResult | omp_st_t0 best-half on 0-7 | omp_st_t0 best-half on 0-7
- RES:omp_st_t0:8_39 | supporting_record | MetricResult | omp_st_t0 best-half on 8-39 | omp_st_t0 best-half on 8-39
- RES:omp_st_t0:8_71 | supporting_record | MetricResult | omp_st_t0 best-half on 8-71 | omp_st_t0 best-half on 8-71
- RES:rate:floor | supporting_record | MetricResult | P90 floor rate of the steps training | median 3.50, max 15.10 in the same window
- RES:rate:interference | supporting_record | MetricResult | worst per-iteration rate while evaluations ran | the clean window right after was 2.2-2.9 s/iter; over 9.4 h of continuous load the steady rate did not decay (s2b#2 2.67 s/iter average, s2c 2.27 s/iter average)
- RES:s2b | supporting_record | MetricResult | steps 5.70 hidden | steps 5.70 hidden
- RES:sprintf20:local | supporting_record | MetricResult | sprintf20 on 8-71 value | sprintf20 on 8-71 value
- RES:sprintf50:local | supporting_record | MetricResult | sprintf50 on 8-71 value | sprintf50 on 8-71 value
- RES:sprintf80 | supporting_record | MetricResult | sprint 2.41 | sprint 2.41
- RES:sprintf80:local2 | supporting_record | MetricResult | sprintf80 on 8-71 (2) value | sprintf80 on 8-71 (2) value
- RES:tail:s2b | supporting_record | MetricResult | the same full distribution for the previous stage (s2b) | s2b: 9 of 64 seeds (14.1%) did not finish; median 6.019, p90 30.0. So the continuation improved the tail as well as the best half (6.2% vs 14.1% failures).
- RES:tail:s2c | supporting_record | MetricResult | the full distribution of the submitted policy, not its best half | the board shows the best-half mean (5.257); the full distribution is median 5.442, mean 7.023, p90 5.713, p95 30.0, max 30.0, and 4 of 64 seeds (6.2%) did not finish within the 30 s cap. The ranking metric discards the worst half.
- RES:turn20:local | supporting_record | MetricResult | turn20 on 8-71 value | turn20 on 8-71 value
- RES:turnscore:local | supporting_record | MetricResult | turnscore on 8-71 value | turnscore on 8-71 value
- RUN:omp_st_s2 | supporting_record | TrainingRun | omp_st_s2 (Windows, steps chain rebuild) | omp_st_s2 (Windows, steps chain rebuild)
- RUN:omp_st_s2c | supporting_record | TrainingRun | omp_st_s2c (steps chain, Windows CPU learner) | omp_st_s2c (steps chain, Windows CPU learner)
- RUN:omp_st_t0 | supporting_record | TrainingRun | omp_st_t0 (Windows, steps chain rebuild) | omp_st_t0 (Windows, steps chain rebuild)
- TRA:reward-method-sprint | supporting_record | TransferAssessment | Reward audit transfers to Sprint | Reward audit transfers to Sprint

## transferable (1)
- CLM:CROSS:01 | cross_task_record | Claim | 方法论有效：奖励隐性上限审计 + 长续训 | 观察→假设→最小实验→门禁→入库→复盘的方法论在 Hurdles（K17/K18：2.32→2.03，榜#1）和 Steps（s2f：5.71→4.91，榜#1）上各验证一次有效

## pending_exclusions
- EXC:multinode | 节点拆分/异权重拼接 | reason=CLM:K21:01 | reopen=有状态分布训练支持
- EXC:saucer:reward-weights | w_spin/w_peak/end_s 调整 | reason=CLM:K17:01 | reopen=改机制（角动量/接触）
- EXC:sprint:lr3e-4 | REW:sprint:fast + LR_FIXED=3e-4 | reason=HYP:S1 | reopen=换 KL/critic 配置后

## required_caveats
- brief_is_input_not_qualification
- derived_db_not_fresh_jsonl_is_authoritative
- namespace_affinity_unverified
- negative_result_token_heuristic_used
- cross_task_reference_requires_review
## conflicts
- shared_scope | SCP:hurdles:v4 | ['CLM:CROSS:01', 'CLM:K17:01', 'CLM:K18:01']