# LAUNCH 记录 — mamas-brood RL-R2（2026-12-26 晚）

- **18:29** smoke `mamas-brood-rl2-smoke` 2min 绿（rival 项进 weights、761k steps、ckpt 正常）。
- **18:33** formal 臂首拉：`launchctl submit -l mamas-brood-rl2` → pid 49935。
- **18:36 blocker 处置**：`launchctl submit` 隐式 KeepAlive（wheel-p1-train 越权重启同机理，
  print 不显式暴露该键）。`launchctl bootout` 杀掉 49935（~3min 训练量），kit 语义
  `duck_rl.budget.reap()` 入账 **191.9s（last heartbeat）**；运行目录归档
  `mamas-brood-rl2-pbrs.old-183707`。
- **18:37 重拉**：plist `com.duckbench.mamas-brood-rl2`（**KeepAlive=false / RunAtLoad=false**，
  plutil OK，副本 `launchd-mamas-brood-rl2.plist`）+ kickstart → pid 52979，65s 处 213k steps
  ~3.9k sps，暖启生效（it 24 即 stage 0 常规训练）。
- 退出语义：120min 到点正常退出后 launchd **不再重启**（KeepAlive=false）→ 无 wheel-p1-train 式
  无限拉起。台账行由 kit 正常收口（end=exit）。
- 时间线：~20:37 训练结束 → `gate.py baseline / sanity60 / promote120`（官方 CLI，隔离 home）。
