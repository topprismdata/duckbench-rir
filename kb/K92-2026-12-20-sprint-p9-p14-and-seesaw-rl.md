# K92 · Sprint p9–p14 链与 Seesaw RL 移植（2026-12-19/20）

> 来源：`experiments/seesaw-rl-2026-12-19/RESULTS.md`（PROBE-SETUP.md、p15_gate.py、sprint_sweep_artifacts/）。
> 训练/提交按既有 kit ledger 记账；本轮 p15 仍在运行（IN_FLIGHT，不给数字结论）。
> 说明：本文件是摘要；数字以 RESULTS.md 与官方 attempt JSON 为准。

## 1. Sprint p9–p14（2026-12-19/20）

| 臂 | 改动 | 结果 |
|---|---|---|
| p9 | drive 从 spawn 训练（无 handoff），warm=base-0 | 45 min 零改善（曲线 start 2.23 → best 2.24） |
| p10 | p9 + launch 奖励项（`w_launch=3.0`，t<1.2s 加速权重） | TS best 2.2053；提交后纠察：门的对照曾写成 base-0 单节点而非现役装配体 |
| p11 | p10 续训（--resume） | 提交 attempt `q2zm9519yea6`，2.19 s；本地对现役配对 8-39 −22.4ms (t=−5.4, 29/32)、40-71 −15.3ms (t=−6.6, 28/32) |
| p12s | 第三段续训 | 对现役不显著（8-39 −4.4ms t=−1.30；40-71 −5.9ms t=−2.40），不提交 |
| p13 | 零训练 finish 换绑：drive=p12s（mv_51ea583c3d02）+ finish=r7 训练步态（mv_ce82786c9824） | 提交 `h08j3dl0sflr`，**2.17737 s**，−13.2ms vs p11 |
| p14 | finish 节点在 p12s 交接 bank 上重训 30 min（warm=r7 finish，launch 奖励） | 提交 `wdio7jqumw0d`，**2.170207 s**（best-12-of-24），#2 |

- **p14 提交与官方面板**：result **2.170207 s**，worst 2.2165，0 DNF，median 2.179，best seed 2.1443；优于 98 次提交中的 95 次（96%）。
- **p14 冻结门（两面板全过，官方装配体评估）**：对 p13（drive=p12s mv_51ea583c3d02 + finish=r7 mv_ce82786c9824）
  - 8-39：paired mean **−8.2678 ms**，t=−10.23，31/32 胜，best-half bootstrap 95% CI **[-9.1235,-5.9126] ms**，DNF 0
  - 40-71：paired mean **−14.5913 ms**，t=−2.34，32/32 胜，CI **[-8.5537,-5.4303] ms**，DNF 0
- **榜位（2026-12-20）**：#1 quacker-yyc 2.169155（attempt 4k2cu6fd2ukn），#2 topprism 2.170207（wdio7jqumw0d），#3 bonuck 2.170867（4evrui8rkyk4）——**差 #1 1.05 ms**。
  名次对齐：我们 top-2 更快（−8.6/−5.3 ms），rank 3–6 慢 2.4–7.5 ms。
- **p14 曲线**：best ckpt `ckpt-23003136` 2.1638 出现在 96% 处（23.00M/1765s）；90% 增益在 20.25M/1545s；末段 2.1641。
- **p14 元数据**：trained.model = "glm-5.3-flash drive + MiniMax-M3.1-Flash finish warm + glm-5.3-flash p14 finish"，
  minutes=196.45（p12s drive 135.82 + r7 warm 30.27 + p14 finish 30.36），parent=`h08j3dl0sflr`（p13）。
- **零训练扫描（p13 base）**：vx 0.19 硬钳制；head_pitch / t_switch / feed wz 扫描面平坦（feed −0.15 在 8-39 配对 −5.6ms CI[-10.1,-0.4] 但 40-71 跨零，未过门）。

## 2. p15（IN_FLIGHT，2026-12-20）

- 臂：`configs/sprint/p15_finish_cont.py`，与 p14 逐项相同，单变量 = 更多步数：`--resume submissions/p14-finish/last.pt`，45 min。
- 结果前冻结门已写入 RESULTS.md（对照=p14 装配体，8-39/40-71 两面板 best-half boot CI 不跨零 + 方向一致 + DNF 如实）。
- 启动状态：pid 28492，日志确认 `MLX Adam states ... from opt.pt`、whole-run best 捕获 `ckpt-23003136`。
- 训练早段 TS 面板（100-115，select 带）：2.1641 → 2.1613（~12.8M 步）。**最终结果待训练结束后按冻结门评估，本文件不预判。**

## 3. Seesaw RL 移植与守擂（2026-12-19/20）

- 移植：`duel.py`、`metrics.py`、`program.py`、`challenges/seesaw.py`、`tools/seesaw_parity.py`；16/16 replay parity，变异负控制 2/3 抓到（course_y 预期盲区）。
- p0 RL：20 min，TS 面板 start 0.562 → 峰 0.922 → 劣化 0.36（select best 锁定峰值）；全池 vs warm start：8-39 medium 1.000 / hard 0.781；40-71 medium 0.938 / hard 0.945。
- 提交：entry **@topprism v4**（替换 v5 7gvk9vozvijd），首战 W 5–1 vs scrooge、6–0 vs Arena medium、L 1–5 vs quacker-yyc。
- 守擂：2026-12-20 最新核实 **1560，9–8–3，#1**（quacker 1545、scrooge 1521）；期间 1572 → 1565 → 1555 → 1560 波动。
- 续训臂 p1（--init, std 0.05）/ p2 / p3（--resume）全部回归（medium 0.844/0.750/0.906 < p0 0.938），p12 lead 项 72-103 配对不显著（+0.0156, t=+0.33），不提交。路线：继续训练自 p0 best 关闭，守擂由 ladder 自行发生。

## 4. 边界与未决

- p15 未出结果；所有 p15 面板数字在训练结束后以官方 `kit eval --submission` 评估为准。
- 面板复用如实披露：8-39（comparison band）、40-71（spent fresh panel）均非未见面板。
- 本地 vs 官方差值：官方 best-12-of-24 与本地 best-16/32 口径差异（p14 本地 16 种子 select 面板 best 2.1638；官方 24 隐种子 2.170207）。
