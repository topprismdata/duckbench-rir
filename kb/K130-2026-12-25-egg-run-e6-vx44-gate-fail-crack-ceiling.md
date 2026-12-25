# K130 — Egg Run E6：vx44 续训门 FAIL（过线 −446 ms 但裂蛋 +6.25 pp 超上限，未提交）

- 日期：2026-12-25
- 类型：EXPERIMENT_NEGATIVE（预注册训练轮；门 FAIL 未提交）
- 预注册：`experiments/egg-run-e6-2026-12-25/PREREG_E6.md`（sha256 冻结发射前）
- 结果：`experiments/egg-run-e6-2026-12-25/probe/gate_report.md`、`gate_analysis.json`
- 上游：K129（E5 门 PASS，rating 1640）；官方 ladder 逐局证据（quacker-yyc 胜局全在 4.5s 先过线，
  我方 4.6s——差距 ≈100 ms 过线时间）。

## 结论

E6（唯一变量 feed.vx 0.42→0.44，E5 last.pt 续训，60 min seed 1203，14.3M 步）在 fresh
stand-still 池 6575-6638：t_finish 中位 4.12 s vs E5 4.56 s（配对 −0.4463 s，CI95
[−0.4602,−0.4330]），S(4.65) +0.0312（CI 含 0，非劣），但 crack 0.0781 vs 0.0156（+0.0625，
CI95 [+0.0156,+0.1172]）——超过预注册裂蛋上限 +2 pp，**门 FAIL，按预注册不提交**。

## 解释与边界

- 支持：过线时间差确实就是 ladder 差距的主因（−446 ms 远超所需 100 ms）；速度训练有效。
- 未支持：w_egg 2.0/阈值 0.5 在 vx44 下不足以把裂蛋压回 vx42 水平——0.44 的物理余量更小。
- 边界：单 seed；E6 未提交，官方影响 0；E7（vx44 + 更强护蛋项）为预注册的下一步。

## 工件

`experiments/egg-run-e6-2026-12-25/`（PREREG_E6.md/.sha256、analyze_e6.py、run_e6_stand.py、
arms/{e5-ctrl,e6-train}、probe/gate/）；`duck-rl/configs/egg-run/e6_vx44_resume.py`、
`duck-rl/programs/egg-run-vx44.json`；运行 `duck-rl/home/runs/egg-e6-vx44-resume/`。
