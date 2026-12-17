# TASK:duckbench:wheel:v2 (v2)
cutoff: 2026-12-12T00:00:00+08:00
blockers: ['evidence_gaps_present', 'route_binding_unverified']

## adverse (5)
- ATT:wheel:r31_wheel_fast20 | negative_result | CompetitionAttempt | Wheel r31_wheel_fast20 negative result | not submitted (8-71 gate 5.31 s, 63/64, worst seed 12: 15.00 s); worse than current 5.25 s (j923hn213ltn); branch stopped
- CLM:K32:03 | refuted_record | Claim | Wheel r31_wheel_fast20 negative result | Wheel r31_wheel_fast20（clip 1.5 vs gentle 0.8, seed 833）8-71 门禁 5.31 s，比当前 5.25 s（j923hn213ltn）差，不提交，停分支
- CLM:wheel:wn1:regression | negative_result | Claim | Wheel W-N1 regression | Wheel W-N1 未改善：best-half delta -0.0050 s（w50 5.305 s vs init 5.281 s），mean +0.1037，两臂都没有超过 init
- OBS:wheel:dense-reward | negative_result | Observation | Wheel dense reward 10min fails | Wheel dense reward (w_rim=30, w_ang=15, w_metric=30, w_finish=10, w_time=1.0, fall_pen=10, w_smooth=0.1, w_y=30) 10 min (11.24M steps, 20,216 steps/s, seed 833, init r31_wheel_fast20/last.pt): TS best 5.33 s (16/16 finished, worst 5.82 s), gate 5.294 s (31/32), worse than current 5.25 s (j923hn213ltn); curve first 5.64 -> best 5.33 at 76% of run, last third improved by 0.05 s (0.9%)
- RES:wheel:wn2:local | negative_result | MetricResult | Wheel W-N2 local best-half 5.37 s (diagnostic, not formal FAIL) | Wheel W-N2 local best-half 5.37 s (diagnostic, not formal FAIL)

## positive (35)
- ATT:hurdles | supporting_record | CompetitionAttempt | Hurdles champion attempt | Hurdles champion attempt
- ATT:steps:chain | supporting_record | CompetitionAttempt | Steps attempt from the Windows chain rebuild | produced by the chain rebuild (omp_st_s2c); the previous record was 5.70 (attempt v1bp96ckz5uw)
- CAS:reward-audit:hurdles | supporting_record | CompetencyAssessment | Reward audit shown on Hurdles | Reward audit shown on Hurdles
- CLM:K17:01 | supporting_record | Claim | Hurdles reward fix improves | 解除参考节奏约束后 hurdles 8–71 从 2.84 降到 2.40
- CLM:K18:01 | supporting_record | Claim | Hurdles champion 2.03 | hfast50 在服务器隐藏 24 种子取得 2.03 s，#1
- CLM:K26:03 | supporting_record | Claim | the Steps chain reproduces on Windows and the continuation keeps paying | Steps 链在本机（Windows, CPU learner）完整跑通：s2b 8-71 = 5.867 （Mac 5.71，差 +0.16 = 本机 learner 的系统差距），续训段 s2c 把本地 8-71 推进到 5.257，并据此提交
- CLM:W1:01 | supporting_record | Claim | Wheel gap is sustained rim speed | wheel 差距对应持续轮缘速度不足（0.66 vs 0.81 m/s），不是转数计分或奖励上限（clip 已解除）
- CLM:W1:02 | supporting_record | Claim | Wheel bottleneck is deceleration events | 轮缘加速被同量级的减速事件抵消（p05 −0.75 m/s²），持续轮速受限；单纯增加切向加速奖励可能被往返抵消，需先改善接触连续性
- CLM:wheel:w50:no-improve | supporting_record | Claim | Wheel w_rim 30→50 未改善（r35_wheel_w50） | Wheel r35_wheel_w50 (w_rim 30→50) 未改善：local 8-39 5.305 s vs w30 对照 5.318 s vs init(r17_w741) 5.281 s；TS best 8/16 5.36–5.58 s 不如 init 5.32 s；配对 Δ CI [-0.437,+2.238] 含 0；w50 臂 15.9M steps vs w30 臂 14.0M
- CLM:wheel:wn1:leaderboard | supporting_record | Claim | Wheel W-N1 leaderboard | Wheel W-N1 未提交，无官方结果
- CLM:wheel:wn1:local | supporting_record | Claim | Wheel W-N1 local performance | Wheel W-N1 (w_rim 20→30) 本地 TS best 5.31 s，best 8 of 16, mean 5.56 s, worst 6.40 s, 16/16 finished
- DEC:CT07 | supporting_record | Decision | GPT accepts 2/6 | 接受 2/6 为阶段交付；Sprint 最后 20 min 需新假设
- EV:wheel:wn1:local | supporting_record | EvaluationRun | Wheel W-N1 local TS eval | Wheel W-N1 local TS eval
- EV:wheel:wn2:local | supporting_record | EvaluationRun | Wheel W-N2 local TS eval (diagnostic, 16 seeds, no H/F pool) | Wheel W-N2 local TS eval (diagnostic, 16 seeds, no H/F pool)
- EXP:wheel:wn1 | supporting_record | Experiment | Wheel W-N1 rim parameter experiment | Wheel W-N1 rim parameter experiment
- EXP:wheel:wn2 | supporting_record | Experiment | Wheel W-N2 signed progress experiment (diagnostic) | Wheel W-N2 signed progress experiment (diagnostic)
- LA:exp-hurdles | supporting_record | LearningActivity | Hurdles reward-fix experiment | Hurdles reward-fix experiment
- LA:reflect-k17 | supporting_record | LearningActivity | Reflect on Hurdles reward fix | Reflect on Hurdles reward fix
- LB:hurdles | supporting_record | LeaderboardSnapshot | Hurdles LB | Hurdles LB
- LB:steps | supporting_record | LeaderboardSnapshot | Steps LB | Steps LB
- LB:steps:chain | supporting_record | LeaderboardSnapshot | Steps LB after the chain attempt | Steps LB after the chain attempt
- MET:wheel:best-half:v1 | supporting_record | MetricDefinition | wheel best-half | wheel best-half
- OBS:wheel:accel-balance | supporting_record | Observation | Wheel rim accel/decel balance | w741 策略轮内 1693 tick：rim 加速度均值 +0.11 m/s²，p95 +0.84，p05 −0.75；与 pitch 相关 0.27；净加速≈0 于 0.66 m/s
- OBS:wheel:final-result | supporting_record | Observation | Wheel final result | Wheel submission j923hn213ltn (rank 5 of 5, 5.25 s, worst 7.54 s, model deepseek-v4.1-flash, 5.22 min)
- OBS:wheel:rim-saturation | supporting_record | Observation | Wheel rim speed saturates at 0.66 m/s | w741 策略轮内奔跑：rim_speed 0.66 m/s 饱和（6 episodes），episode 末 t≈5.66 s；冠军 4.60 s 需 rim≈0.81 m/s（+23%）
- OBS:wheel:w30-from-r17_w741 | supporting_record | Observation | Wheel wheel_warm30 + w_rim=30.0 + no --init 20min | Wheel wheel_warm30.py + w_rim=30.0 + no --init (from r17_w741 / mv_4dbd502349ee) 20 min (seed 741, 22.3M steps, 22,795 steps/s): TS eval start 5.32 s → best 5.31 s at 0:15 (1% of run), last third no change; worse than current 5.248 s (j923hn213ltn); not submitted
- OBS:wheel:w30-not-submitted | supporting_record | Observation | Wheel wheel_warm30 + w_rim=30.0 + no --init not submitted | Wheel wheel_warm30.py + w_rim=30.0 + no --init (from r17_w741 / mv_4dbd502349ee) 20 min (seed 741, 22.3M steps, 22,795 steps/s): TS eval start 5.32 s → best 5.31 s at 0:15 (1% of run), last third no change; worse than current 5.248 s (j923hn213ltn); not submitted
- RES:omp_st_s2c:0_7 | supporting_record | MetricResult | omp_st_s2c best-half on 0-7 | the 0-7 pool is reported only, never gated (8 seeds, and it is the easiest pool)
- RES:omp_st_s2c:8_39 | supporting_record | MetricResult | omp_st_s2c best-half on 8-39 | the 0-7 pool is reported only, never gated (8 seeds, and it is the easiest pool)
- RES:omp_st_s2c:8_71 | supporting_record | MetricResult | omp_st_s2c best-half on 8-71 | the 0-7 pool is reported only, never gated (8 seeds, and it is the easiest pool)
- RES:tail:s2b | supporting_record | MetricResult | the same full distribution for the previous stage (s2b) | s2b: 9 of 64 seeds (14.1%) did not finish; median 6.019, p90 30.0. So the continuation improved the tail as well as the best half (6.2% vs 14.1% failures).
- RES:tail:s2c | supporting_record | MetricResult | the full distribution of the submitted policy, not its best half | the board shows the best-half mean (5.257); the full distribution is median 5.442, mean 7.023, p90 5.713, p95 30.0, max 30.0, and 4 of 64 seeds (6.2%) did not finish within the 30 s cap. The ranking metric discards the worst half.
- REW:wheel:base | supporting_record | RewardVersion | Wheel baseline reward | Wheel baseline reward
- RUN:wheel:wn1 | supporting_record | TrainingRun | Wheel W-N1 training run | Wheel W-N1 training run
- RUN:wheel:wn2 | supporting_record | TrainingRun | Wheel W-N2 training run | Wheel W-N2 training run

## transferable (1)
- CLM:CROSS:01 | cross_task_record | Claim | 方法论有效：奖励隐性上限审计 + 长续训 | 观察→假设→最小实验→门禁→入库→复盘的方法论在 Hurdles（K17/K18：2.32→2.03，榜#1）和 Steps（s2f：5.71→4.91，榜#1）上各验证一次有效

## pending_exclusions
- EXC:e09:launch-timing:timing-grid | E09 launch single-leg timing-shift grid (leg x delay_ticks x active_ticks, 8 schedules, dev seeds 8-15) | reason=CLM:e09:launch-timing:no-signal | reopen=a new spec version with a new episode budget and a fresh review; a smaller, earlier or differently-phased intervention, or a different lever (e.g. the first-metre reward), may be tested under a new frozen grid
- EXC:multinode | 节点拆分/异权重拼接 | reason=CLM:K21:01 | reopen=有状态分布训练支持
- EXC:saucer:reward-weights | w_spin/w_peak/end_s 调整 | reason=CLM:K17:01 | reopen=改机制（角动量/接触）
- EXC:sprint:eval-noise | REW:EVAL_NOISE | reason=OBS:sprint:eval-deterministic | reopen=官方评估器暴露噪声参数，或规则允许策略带 std 提交
- EXC:sprint:lr3e-4 | REW:sprint:fast + LR_FIXED=3e-4 | reason=HYP:S1 | reopen=换 KL/critic 配置后

## required_caveats
- brief_is_input_not_qualification
- derived_db_not_fresh_jsonl_is_authoritative
- namespace_affinity_unverified
- negative_result_token_heuristic_used
- cross_task_reference_requires_review
## conflicts
- shared_scope | SCP:hurdles:v4 | ['CLM:CROSS:01', 'CLM:K17:01', 'CLM:K18:01']
- shared_scope | SCP:steps:v4 | ['CLM:CROSS:01', 'CLM:K26:03']