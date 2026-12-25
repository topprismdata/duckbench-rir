# K128 — Egg Run E4：t_state 分段速度零训练探针（DISCOVERY 全 FAIL，零提交）

- 日期：2026-12-25
- 类型：EXPERIMENT_NEGATIVE（预注册零训练探针；无训练、无提交、CONFIRM 池未开）
- 预注册：`experiments/egg-run-e4-2026-12-25/PREREG_E4.md`（sha256 `d1fb2c5f…`，发射前冻结）
- 结果：`experiments/egg-run-e4-2026-12-25/E4_SUMMARY.md`、`probe/discovery_report.md`、`probe/discovery_analysis.json`
- 上游：K127（E3 收口）；E3-A 裂蛋晚发证据（中位 4.56 s、finish-frac ≥0.93）；E3-B egg_off 阈值减速证伪。

## 结论

分段速度（前快后慢）抬高 S(4.65) 但不降裂蛋率：s2（t_state>4.0 时 0.44→0.38）S(4.65) 配对
+0.0938（CI95 [+0.0234,+0.1719]，含 0 之外），crack 仅 −0.0156（CI95 [−0.1016,+0.0625]），未达
预注册门（crack ≤ −5 pp 且 CI 上界 <0）。s1/s3 同样 FAIL。按 PREREG：不访问 CONFIRM 池
6364-6427、不训练。

## 解释与边界

- 支持：E2/E3 的「速度买早期完赛」在分段形态下复现；晚段减速不防裂，与 E3-A「裂蛋由 egg_off
  水平驱动、非持续高速本身」一致。
- 不否证：更早/更深的减速档位、progress 条件化（非 t_state）、训练期 crack-aware 奖励整形。
- 未测：CONFIRM 池、任何训练（需新 PREREG + 新池 + 训练预算）。

## 工件

`experiments/egg-run-e4-2026-12-25/`（PREREG_E4.md/.sha256、E4_SUMMARY.md、analyze_e4.py、
run_e4_stand.py、arms/{c0,s1,s2,s3}、probe/{discovery,smoke}/）。
