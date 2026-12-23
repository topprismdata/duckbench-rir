# W-RF addendum B（2026-12-24，发射 arm B 前写定；不改动 PREREG.md）

PREREG.md 冻结后新增第二臂（不改 arm A 的定义与判据）：

- **arm B（W-RF-B）**：`duck-rl/configs/wheel/wheel_raw_feed_sol.py`
  - 与 arm A 唯一不同：`WARM_MLP = "wheel-runner-sol@1"`（mv_6a60a772a618，库内 walk-stand 上坡
    move，单圈约 6.7 s），其余逐字相同（program、HOST raw、RAW_COMMAND vx 0.4、reward、INIT_STD 0.12、
    LR 1e-4、seed 1211、minutes 60、TS 100-115 select best）。
  - 理由：arm A 从 stock 学 wheel 步态很慢（30 min 时 TS metric 仅 ~0.17 圈 / 15 s，远未完赛）；
    arm B 保留一个已能转轮的步态初始化，只测「新命令空间 + 相位 feed 能否把稳态 θ 盆地抬起」。
- **判据**：与 PREREG §3 完全相同（S2 seeds 320-351 配对 vs 5.08 冠军 `mv_d1c7ce1fb098`，
  `mean Δ ≤ −0.084 s` 且 paired-t 95% CI upper < 0；C 池 352-415 仅在 S2 通过后访问；零提交）。
- **两臂关系**：arm A 与 arm B 各自独立对照 5.08 冠军；不互相择优。任一臂 S2 过门才开 C 池；
  两臂都不过 → 记两臂阴性，不追加池。
- 执行：arm B 在 arm A 结束后顺序启动（同一台机器，不并行，避免负载污染 sps）。
