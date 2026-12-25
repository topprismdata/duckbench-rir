# K129 — Egg Run E5：首轮训练（feed.vx 0.42 + w_egg 2.0/阈值 0.5）门 PASS，已提交

- 日期：2026-12-25
- 类型：EXPERIMENT_POSITIVE（预注册训练轮；门 PASS 后提交）
- 预注册：`experiments/egg-run-e5-2026-12-25/PREREG_E5.md`（sha256 `44813025…`，发射前冻结）
- 结果：`experiments/egg-run-e5-2026-12-25/E5_SUMMARY.md`、`probe/gate_report.md`、`probe/gate_analysis.json`
- 上游：K126/K127（feed.vx 权威）；E0-E2（vx042 S(4.65)）；E3（egg_off 减速证伪）；E4（t_state 分段
  速度：S 升裂不降，K128）。

## 结论

60 min 训练（seed 1202，26,927,104 步）导出 ckpt-18751488：fresh stand-still 池 6500-6563 上
S(4.65) 0.9219 vs 零训练 vx042 0.6953（配对 +0.2266，CI95 [+0.1482,+0.3047]），crack 0.0156 vs
0.2422（−0.2266，CI95 [−0.2969,−0.1562]）——双判据全过。官方提交 entry `8yaatqgii7ex`
（mv_be57fa09fe49），首 4 局 2–0–2，rating 1640（取代 1239 旧 entry）。

## 解释与边界

- 训练同时改善 S(4.65) 与裂蛋率，是 E3/E4 零训练杠杆均未能达到的组合——策略学会了
  「0.42 速度 + 护蛋」而非靠程序层减速。
- in-loop TS eval（200-215，easy/medium/hard）1.000 pts 为选带读数，fresh 池门禁才是确认口径。
- 边界：门禁为 stand-still Tier2；官方 ladder 对抗结果随时间累积，以 `duckbench result` 为准。
- 后续：第二轮训练（house:hard 课程 / w_egg 剂量）需新 PREREG + 新池。

## 工件

`experiments/egg-run-e5-2026-12-25/`（PREREG_E5.md/.sha256、E5_SUMMARY.md、analyze_e5.py、
run_e5_stand.py、arms/{c0,e5-train}、probe/gate/）；`duck-rl/configs/egg-run/e5_vx42_egg2.py`、
`duck-rl/programs/egg-run-vx42.json`；训练运行 `duck-rl/home/runs/egg-e5-vx42-egg2/`；
提交工件 `duck-rl/submissions/egg-e5-vx42-egg2/`。
