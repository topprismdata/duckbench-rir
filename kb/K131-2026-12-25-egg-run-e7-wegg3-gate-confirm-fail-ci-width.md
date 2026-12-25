# K131 — Egg Run E7：vx44 + w_egg 3.0 门禁两次读数均败于 CI 宽度条款（点估计全过），候选关闭

- 日期：2026-12-25
- 类型：EXPERIMENT_NEGATIVE（预注册训练轮 + 一次性确认轮；候选关闭，未提交）
- 预注册：`experiments/egg-run-e7-2026-12-25/PREREG_E7.md`（+ADDENDUM-1 seed 1203）+ `PREREG_E7-CONFIRM.md`
- 结果：`experiments/egg-run-e7-2026-12-25/E7_SUMMARY.md`、`probe/{gate,confirm}_report.md`
- 上游：K130（E6 vx44 w_egg 2.0 裂蛋超限）；官方 ladder 差距 = ~100 ms 过线时间。

## 结论

E7（vx44 + w_egg 3.0，E5 续训 seed 1203）两次独立门禁读数（128 种子池 6639-6702；一次性确认池
6715-6842）均为：t_finish −223/−228 ms（CI 全负，过线 4.34 vs 4.54 s）、S(4.65) +7.4~+10.9 pp、
crack 点估计 +0.78 pp（≤+2pp）——唯 CI95 上界 +2.34/+2.73 pp 超过 +2 pp 判据。按预注册：
**候选关闭，未提交，不再对该候选重读门禁**。官方 entry 仍为 E5（`8yaatqgii7ex`，1640）。

## 解释与边界

- 结构性教训：当裂蛋差只有 1–2 事件时，128 种子配对 bootstrap 的 CI 上界 ≈ +2.3–2.7 pp——
  ≤+2 pp 的 CI 条款在该效应量下功效不足；两轮都败于宽度、无一败于点估计。
- E6↔E7 同种子（1203）干净对照成立：w_egg 2.0→3.0 把 vx44 裂蛋从 +6.25 pp 压回 +0.78 pp，
  速度收益保留（−228 ms vs E5）。
- 下一步：E8（w_egg 4.0 + 256 种子门禁池，CI 收窄）按新 PREREG 预注册后执行。

## 工件

`experiments/egg-run-e7-2026-12-25/`（两份 PREREG + addendum、E7_SUMMARY.md、analyze_e7.py、
run_e7_stand.py、arms/{e5-ctrl,e6-train,e7-train,e5-ctrl2}、probe/{gate,confirm}/）；
`duck-rl/configs/egg-run/e7_vx44_egg3.py`；运行 `duck-rl/home/runs/egg-e7-vx44-egg3/`。
