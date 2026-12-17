# TASK:duckbench:sumo:v3 (v3)
cutoff: 2026-12-16T00:00:00+08:00
blockers: ['evidence_gaps_present', 'route_binding_unverified']

## adverse (2)
- RES:sumo:m2:local | negative_result | MetricResult | Sumo M2 local mean 0.844 pts/round (negative) | Sumo M2 local mean 0.844 pts/round (negative)
- RES:sumo:m3:local | negative_result | MetricResult | Sumo M3 local mean 0.844 pts/round (negative) | Sumo M3 local mean 0.844 pts/round (negative)

## positive (39)
- ATT:cliff | supporting_record | CompetitionAttempt | cliff duel entry (first entry) | cliff-climber@1, 64/64 finished, 2.873 s locally
- ATT:egg-run | supporting_record | CompetitionAttempt | egg-run duel entry (first entry) | the official example program
- ATT:mamas-brood | supporting_record | CompetitionAttempt | mamas-brood duel entry (first entry) | the official example program
- ATT:saucer | supporting_record | CompetitionAttempt | Saucer attempt (zero-training knob sweep) | library move saucer-spinner@1 + our own script, command knobs vy -0.03/wz 0.05 -> vy -0.04/wz 0.03; won on all three local seed sets
- ATT:seesaw-race | supporting_record | CompetitionAttempt | seesaw-race duel entry (first entry) | the official example program
- ATT:sumo | supporting_record | CompetitionAttempt | sumo duel entry (first entry) | base-crouch@2, 0.828 pts/round; placement match beat the Arena medium bot 4.5-1.5
- ATT:sumo:sumo-hard | supporting_record | CompetitionAttempt | Sumo house-hard 1425 attempt | attempt 3d7q08welzkc; 2-4-0 (W-L-D, 6 rated matches); house-hard baseline (steer-walk@1 + base-run-forward@3 + base-stand-still@2 + base-turn-left@2 + base-turn-right@2); gate 58½-5½ vs house:medium (91%)
- ATT:wobbly-raft | supporting_record | CompetitionAttempt | wobbly-raft duel entry (first entry) | raft-holder@1, 0.766 pts/round (runner-up 0.711)
- ATT:wobbly-raft:wobbly-raft1 | supporting_record | CompetitionAttempt | Wobbly-raft wobbly-raft1 1600 attempt | attempt k0eplqassl8j; 4-2-0 (W-L-D, 6 rated matches); model lm-studio/Inkling-2-Mini-oQ3e-mtp; 40 min; M1 Max MacBook Pro; TS 1.000 pts/round (32 W 0 D 0 L of 32); gate 64-0 vs house:medium
- CLM:K26:02 | supporting_record | Claim | Six duel challenges entered for the first time (zero training) | 本会话首次进入全部 6 个 duel 赛事：cliff 1583 / wobbly-raft 1408 / sumo 1305 / egg-run 1123 / seesaw-race 967 / mamas-brood 705（rating）
- CLM:K34:03 | supporting_record | Claim | Sumo house-hard baseline beats v2 entry | Sumo house-hard baseline (4 moves, steer-walk@1 + base-run-forward@3 + base-stand-still@2 + base-turn-left@2 + base-turn-right@2) 58½-5½ vs house:medium (91%), 优于 v2 entry (1384, 7-5-1); rating 1425 (#8)
- CLM:raft:hard:competitiveness | supporting_record | Claim | Wobbly-raft competitiveness | Wobbly-raft 是否接近冠军 1931（70-5-3）
- CLM:raft:hard:local | supporting_record | Claim | Wobbly-raft local performance | Wobbly-raft hard 本地 TS best 1.000 pts/round，mean 0.9688, worst 0.5, 32 W 0 D 0 L of 32
- CLM:raft:hard:official | supporting_record | Claim | Wobbly-raft official result | Wobbly-raft 当前没有本次正式提交结果
- CLM:raft:hard:rating | supporting_record | Claim | Wobbly-raft official rating | Wobbly-raft 当前 rating 1819，rank 4 of 7，16-10-5
- CLM:sumo:m1-local-vs-baseline | supporting_record | Claim | Sumo M1 local 显著优于 baseline（H seeds） | Sumo M1 (r35_sumo_m1) vs baseline (r35_sumo_hard_40) 在 H seeds 400-463 (house:hard)：111½ vs 86 points，108W-13L-7D vs 77W-33L-18D，round 胜率 84% vs 60%，Δ+25½ points；官方收口 rating 1391 rank 8 of 8 (11-23-0, K38)——house-bot 收益不能解释 player-board ratings
- EV:raft:hard:local | supporting_record | EvaluationRun | Wobbly-raft hard local TS eval | Wobbly-raft hard local TS eval
- EV:sumo:m2:local | supporting_record | EvaluationRun | Sumo M2 local TS eval | Sumo M2 local TS eval
- EV:sumo:m3:local | supporting_record | EvaluationRun | Sumo M3 local TS eval | Sumo M3 local TS eval
- EXP:raft:hard | supporting_record | Experiment | Wobbly-raft hard submission preparation | Wobbly-raft hard submission preparation
- EXP:sumo:m2 | supporting_record | Experiment | Sumo M2 opponent mix experiment (diagnostic) | Sumo M2 opponent mix experiment (diagnostic)
- EXP:sumo:m3 | supporting_record | Experiment | Sumo M3 opponent mix experiment (diagnostic) | Sumo M3 opponent mix experiment (diagnostic)
- LB:sumo | supporting_record | LeaderboardSnapshot | sumo duel leaderboard | base-crouch@2, 0.828 pts/round; placement match beat the Arena medium bot 4.5-1.5
- LB:wobbly-raft | supporting_record | LeaderboardSnapshot | wobbly-raft duel leaderboard | raft-holder@1, 0.766 pts/round (runner-up 0.711)
- OBS:sumo:final-result | supporting_record | Observation | Sumo final result | Sumo submission tc27cw4jvfvd (rank 8 of 8, 1361, margin ±90, 4-8-0, 12 matches, model None)
- OBS:sumo:final-result-updated | supporting_record | Observation | Sumo final result updated | Sumo submission hzkoxs4137e5 (rank 8 of 11, 1404, margin ±120, 3-2-1, 6 rated matches, model None)
- OBS:sumo:hard-20min-probe | supporting_record | Observation | Sumo hard 20min probe (OPPONENT=house:hard) | Sumo baseline.py + OPPONENT=house:hard + EVAL_OPPONENTS=[house:medium,house:hard] 20 min (seed 101, 8.84M steps, 6,949 steps/s, machine loaded/throttled): TS eval start 0.602 pts → best 0.816 pts at 13:16 (66% of run), vs house:medium 0.922 / vs house:hard 0.711; gate 72% (46/64, 11L); submit deferred (server unreachable)
- OBS:sumo:hard-20min-probe-deferred | supporting_record | Observation | Sumo hard 20min probe deferred | Sumo baseline.py + OPPONENT=house:hard + EVAL_OPPONENTS=[house:medium,house:hard] 20 min (seed 101, 8.84M steps, 6,949 steps/s, machine loaded/throttled): TS eval start 0.602 pts → best 0.816 pts at 13:16 (66% of run), vs house:medium 0.922 / vs house:hard 0.711; gate 72% (46/64, 11L) against medium; submit deferred (already_entered tc27cw4jvfvd); best at 66% → 20 min not enough
- OBS:sumo:hard-40min-gate-hard | supporting_record | Observation | Sumo hard 40min gate against house:hard | Sumo hard 40min gate against house:hard (seeds 8-39): 66% (42/64, 14L 8D), vs medium 84% (54/64, 6L 4D). TS eval best 0.863 pts at 18:28 (46%), last third no change. The 20min probe (best 0.816 at 13:16, frac 0.663) was init from last.pt (final ckpt 0.7148), not ckpt-6004736 (best 0.8164). Init 0.688 [medium 0.883 / hard 0.492], best 0.863 at 18:28 [medium 0.906 / hard 0.742]. Both gates beat untrained baseline (medium 0.84, hard 0.42).
- OBS:sumo:hard-40min-init-lesson | supporting_record | Observation | Sumo hard 40min continuation init lesson | Sumo hard 40min continuation: --init submissions/r35_sumo_hard/last.pt (final ckpt of 20min probe, 0.7148), not ckpt-6004736 (best 0.8164 at 13:16, frac 0.6632). Init 0.688 [medium 0.883 / hard 0.492], best 0.863 at 18:28 (46% of run). All 方案 A 续训 init last.pt start from the end, not the best. ckpt-6004736.pt exists in home/runs/r35_sumo_hard/; next run should init = 最近一轮 select-best ckpt (r35_sumo_hard_40 的 best, 0.863), not last.pt. Sprint/Wheel same lesson.
- OBS:sumo:hard-40min-landed | supporting_record | Observation | Sumo hard 40min continuation landed | Sumo baseline.py + OPPONENT=house:hard + EVAL_OPPONENTS=[house:medium,house:hard] + --init submissions/r35_sumo_hard/last.pt 40 min (seed 101, 14.9M steps, 5,498 steps/s, machine loaded/throttled): TS eval start 0.688 pts → best 0.863 pts at 18:28 (46% of run), last third no change; gate 84% (54/64, 6L 4D); submission hzkoxs4137e5 landed (replaces previous Sumo entry tc27cw4jvfvd)
- OBS:sumo:hard-40min-rank-lesson | supporting_record | Observation | Sumo hard 40min rank lesson | Sumo rank 8 v5 (hzkoxs4137e5) 1404 margin ±120 vs rank 8 v4 (tc27cw4jvfvd) 1374 margin ±40: margin-内不可区分, 本地 TS 0.816→0.863, gate 72%→84% 未转化为榜上增益. 6 rated matches (3W-2L-1D). 不应再投时间除非有新的证据.
- OBS:wobbly-raft:final-result | supporting_record | Observation | Wobbly-raft final result | Wobbly-raft submission k0eplqassl8j (rank 5 of 5, 1575, margin ±90, 4-5-2, 11 matches, model None, trained by lm-studio/Inkling-2-Mini-oQ3e-mtp · 40 min)
- RES:wobbly:r62-selfplay-mixed | supporting_record | MetricResult | r62 self-play (init raft-holder@1, opponent r35, CPU, seed777, operator-stopped at 393s/2.63M steps): best mix | r62 self-play (init raft-holder@1, opponent r35, CPU, seed777, operator-stopped at 393s/2.63M steps): best mixed points-per-round on seeds 200-215 = 0.312 (19W 4D 41L/64); vs r35 rose 0.000->0.094; did not exceed r35 itself
- RES:wobbly:r63-selfplay-mixed | supporting_record | MetricResult | r63 init-from-r35 self-play (opponent house:hard, eval house:hard+r35, CPU, seed778, operator-stopped at 950s/ | r63 init-from-r35 self-play (opponent house:hard, eval house:hard+r35, CPU, seed778, operator-stopped at 950s/6.59M steps): best mixed = 0.789 (house:hard 0.969 / vs r35 0.609); independent seeds8-31 vs house:hard = 48/48 worst 1.00
- RES:wobbly:r64-antifall-unseen | supporting_record | MetricResult | r64 antifall (init r63, w_unbound 5->9, opponent house:hard, CPU seed779, stopped 353s/2.42M): unseen seeds8-3 | r64 antifall (init r63, w_unbound 5->9, opponent house:hard, CPU seed779, stopped 353s/2.42M): unseen seeds8-31 vs house:hard 47/48 (worst 0.50) WORSE than r63 48/48 (worst 1.00); unseen vs r35 0.417 vs r63 0.375; selection-band 0.812 is biased; NOT an upgrade
- RUN:raft:hard | supporting_record | TrainingRun | Wobbly-raft hard training run | Wobbly-raft hard training run
- RUN:sumo:m2 | supporting_record | TrainingRun | Sumo M2 training run | Sumo M2 training run
- RUN:sumo:m3 | supporting_record | TrainingRun | Sumo M3 training run | Sumo M3 training run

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