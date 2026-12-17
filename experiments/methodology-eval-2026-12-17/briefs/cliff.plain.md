# TASK:duckbench:cliff:v1 (v1)
cutoff: 2026-12-16T00:00:00+08:00
blockers: ['evidence_gaps_present', 'route_binding_unverified']

## adverse (1)
- CLM:K34:01 | negative_result | Claim | Cliff cliff1 PPO training negative result | Cliff cliff1 40 min PPO 续训（seed 100）未改善：TS 1.000 pts/round (32 W 0 D 0 L of 32)，等于 warm_start，curve 无提升；exported checkpoint = ckpt-0253952.pt (first checkpoint, same as warm_start)

## positive (20)
- ATT:cliff | supporting_record | CompetitionAttempt | cliff duel entry (first entry) | cliff-climber@1, 64/64 finished, 2.873 s locally
- ATT:cliff:cliff1 | supporting_record | CompetitionAttempt | Cliff cliff1 1618 attempt | attempt bkxar9j5pf8y; 2-2-0 (W-L-D, 4 rated matches); model lm-studio/Inkling-2-Mini-oQ3e-mtp; 40 min; M1 Max MacBook Pro; TS 1.000 pts/round (32 W 0 D 0 L of 32); gate 64-0 vs house:medium
- ATT:egg-run | supporting_record | CompetitionAttempt | egg-run duel entry (first entry) | the official example program
- ATT:mamas-brood | supporting_record | CompetitionAttempt | mamas-brood duel entry (first entry) | the official example program
- ATT:saucer | supporting_record | CompetitionAttempt | Saucer attempt (zero-training knob sweep) | library move saucer-spinner@1 + our own script, command knobs vy -0.03/wz 0.05 -> vy -0.04/wz 0.03; won on all three local seed sets
- ATT:seesaw-race | supporting_record | CompetitionAttempt | seesaw-race duel entry (first entry) | the official example program
- ATT:sumo | supporting_record | CompetitionAttempt | sumo duel entry (first entry) | base-crouch@2, 0.828 pts/round; placement match beat the Arena medium bot 4.5-1.5
- ATT:wobbly-raft | supporting_record | CompetitionAttempt | wobbly-raft duel entry (first entry) | raft-holder@1, 0.766 pts/round (runner-up 0.711)
- ATT:wobbly-raft:wobbly-raft1 | supporting_record | CompetitionAttempt | Wobbly-raft wobbly-raft1 1600 attempt | attempt k0eplqassl8j; 4-2-0 (W-L-D, 6 rated matches); model lm-studio/Inkling-2-Mini-oQ3e-mtp; 40 min; M1 Max MacBook Pro; TS 1.000 pts/round (32 W 0 D 0 L of 32); gate 64-0 vs house:medium
- CLM:K26:02 | supporting_record | Claim | Six duel challenges entered for the first time (zero training) | 本会话首次进入全部 6 个 duel 赛事：cliff 1583 / wobbly-raft 1408 / sumo 1305 / egg-run 1123 / seesaw-race 967 / mamas-brood 705（rating）
- CLM:K35:02 | supporting_record | Claim | PPO warm_start 已 100% 时不需训练 | Cliff cliff1 40 min PPO 续训（seed 100）未改善：TS 1.000 pts/round (32 W 0 D 0 L of 32)，等于 warm_start，curve 无提升；exported checkpoint = ckpt-0253952.pt (first checkpoint, same as warm_start)
- LB:cliff | supporting_record | LeaderboardSnapshot | cliff duel leaderboard | cliff-climber@1, 64/64 finished, 2.873 s locally
- LB:wobbly-raft | supporting_record | LeaderboardSnapshot | wobbly-raft duel leaderboard | raft-holder@1, 0.766 pts/round (runner-up 0.711)
- OBS:cliff:final-result | supporting_record | Observation | Cliff final result | Cliff submission bkxar9j5pf8y (rank 3 of 4, 1657, margin ±130, 4-4-1, 9 matches, model None, trained by lm-studio/Inkling-2-Mini-oQ3e-mtp · 40 min)
- OBS:sprint:r7-3node-collapse | supporting_record | Observation | 3-node split collapses to 0/24 (t1.0 transition unstable) | Adding a 3rd node with a t>=1.0 transition into the finish-move makes 0/24 finish (30.00s). The untrained transition at t1.0 feeds the finish-move a state it never saw -> falls. GPT's warning confirmed.
- OBS:sprint:r7-3safe-nogain | supporting_record | Observation | 3-node same-move split = 2.22s, no gain | Splitting drive->finish->finish2 with the SAME finish move at t2.4 = 2.22s identical to 2-node; node count alone adds nothing (vx clamps at 0.19). Champion's edge needs DISTINCT trained moves per phase, not more nodes.
- OBS:wobbly-raft:final-result | supporting_record | Observation | Wobbly-raft final result | Wobbly-raft submission k0eplqassl8j (rank 5 of 5, 1575, margin ±90, 4-5-2, 11 matches, model None, trained by lm-studio/Inkling-2-Mini-oQ3e-mtp · 40 min)
- RES:wobbly:r62-selfplay-mixed | supporting_record | MetricResult | r62 self-play (init raft-holder@1, opponent r35, CPU, seed777, operator-stopped at 393s/2.63M steps): best mix | r62 self-play (init raft-holder@1, opponent r35, CPU, seed777, operator-stopped at 393s/2.63M steps): best mixed points-per-round on seeds 200-215 = 0.312 (19W 4D 41L/64); vs r35 rose 0.000->0.094; did not exceed r35 itself
- RES:wobbly:r63-selfplay-mixed | supporting_record | MetricResult | r63 init-from-r35 self-play (opponent house:hard, eval house:hard+r35, CPU, seed778, operator-stopped at 950s/ | r63 init-from-r35 self-play (opponent house:hard, eval house:hard+r35, CPU, seed778, operator-stopped at 950s/6.59M steps): best mixed = 0.789 (house:hard 0.969 / vs r35 0.609); independent seeds8-31 vs house:hard = 48/48 worst 1.00
- RES:wobbly:r64-antifall-unseen | supporting_record | MetricResult | r64 antifall (init r63, w_unbound 5->9, opponent house:hard, CPU seed779, stopped 353s/2.42M): unseen seeds8-3 | r64 antifall (init r63, w_unbound 5->9, opponent house:hard, CPU seed779, stopped 353s/2.42M): unseen seeds8-31 vs house:hard 47/48 (worst 0.50) WORSE than r63 48/48 (worst 1.00); unseen vs r35 0.417 vs r63 0.375; selection-band 0.812 is biased; NOT an upgrade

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