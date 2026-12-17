# sumo 首探针（2026-12-16，换赛道）

- 现状：#8 @topprism 1339（29-15-0）；榜一 @rosclaw 1797；hard yardstick 1438
- 历史：v6 1433 → v7 1339（face-steps 改动致跌，败因多为 20s 终点远离中心）；本地验证不预测榜面（duel 脚本不公开）
- 本地资产：configs/sumo/{baseline,board_aligned}.py；candidates/cand-t1..t4（r35_sumo_m1 策略 mv_2cf99b04f14e）；
  无 sumo 训练 ckpt（不能 --init）
- 本轮：board_aligned.py（OPPONENT 混合 medium 0.5 + hard 0.5；EVAL 同；TS seeds 100-131 select best）
  --minutes 20 --seed 1201，从 stock（alpha_walking）起

## 启动崩溃与修复（2026-12-16）
- sumo-ba1 首次启动 exit 1：`prepare --program programs/sumo-roles.json failed (exit 2): node(s) open, settle, spin_l,
  spin_r carry trained moves ... add --node-moves`
- 根因：本地 duck-rl/train.py（旧版 kit 副本）在 `node_moves()` 之后缺 `program = resolve(cfg_mod.PROGRAM)` 重解析行
  → compile_program 仍用旧路径；kit 原版 train.py 有该行（我们 diff 确认）
- 修复：补该行（2337）；wobbly/cliff 程序无 node moves 故从未触发该路径

## 验收设计（采纳 sumo 的分布迁移教训）
- sumo 的实证：榜面对手弱于 house:hard（v6 榜 57.7% vs hard 26.3%）；hard-only 增益（face-steps +10pp）
  迁移失败（v7 1-5），且 hard 优化侵蚀 medium/easy（-7/-5）——所以 **不要照抄 wobbly 的 hard≥46/48 硬门**
- 本轮验收优先级：**①头对头 vs 现役最佳（cand-t1 策略 mv_2cf99b04f14e 可作本地代理）②medium/easy 保持**
  ③hard 次要/参考
- 备注：ba1 从 stock 起（无 --init：candidate 只有 mlp.json 无 .pt）；w_up 0.2 未改（先做基线探针）；
  后续迭代再按需加 w_up 与本地最佳代理入混合对手
- 提交需用户签署（entry 替换不可回滚——v6 1433→v7 1339 的教训）

## sumo-ba60（2026-12-16 用户指示：继续 sumo，60 min board_aligned）
- config configs/sumo/board_aligned.py（OPPONENT 混合 medium 0.5 + hard 0.5；EVAL 同；TS seeds 100-131）
- --minutes 60 --seed 1201（board_aligned 原设计剂量；从 stock 起）
- 参照：ba1 20 min → TS 0.789（medium .953 / hard .625）；留出 40-63 hard 40%
