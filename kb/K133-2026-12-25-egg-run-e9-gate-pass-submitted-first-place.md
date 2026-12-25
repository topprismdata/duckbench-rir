# K133 — Egg Run E9：两阶段重开门禁 PASS（vx43+w_egg2，−407 ms），已提交，官方榜首（6–0 胜 quacker-yyc）

- 日期：2026-12-25 · 类型：EXPERIMENT_POSITIVE（阶梯重开预注册训练轮；确认门 PASS 后提交）
- 预注册：`experiments/egg-run-e9-2026-12-25/PREREG_E9.md`（6b468c1a）+ ADDENDUM-1（2ffb82ee，
  确认池 256→512 种子，读数前冻结，否则 E7 式功效翻车风险 ~50%）
- 结果：`experiments/egg-run-e9-2026-12-25/`（probe/screen_analysis.json、probe/confirm/、confirm_report.md）

## 设计与执行
筛选段（7100-7227，128 种子，只做选择）：e9a（vx44+w3 短剂量 12 min，E5+1.28M 步）Δt −219 ms、
crack +1.95pp；**e9b（vx43+w2 60 min，seed 1205，负载 300 下 6.74M 步）Δt −400 ms、crack +0.39pp**
→ 胜者 e9b（程序轴：0.43 的物理余量让 w2 就能控住裂蛋）。候选导出规则生效一次：B 的最终 checkpoint
TS 0.99<1.000 → 取最深 TS=1.000 的 ckpt-33669120（85% 剂量）；pin mv_327eee5889aa 与重转换逐字节一致。
确认段（7228-7739，512 种子，一次读数）：Δt_finish **−407 ms** [−413,−401]、ΔS **+8.8pp**、
Δcrack +0.59pp [−0.10,+1.27]（CI 上界 +1.27 ≤ +2pp）——四判据全过。

## 提交与官方
entry 替换 E5（8yaatqgii7ex 停赛）；首 4 局 4–0–0：**6–0 胜 @quacker-yyc**、6–0 @scrooge、
6–0 @emil-lio、6–0 Arena·medium；榜 1（2245 vs quacker-yyc 1731；456 局老分 vs 4 局新分，宽度大，
但头对头 6–0 是直接证据）。

## 教训（机制层）
1. 阶梯关闭不是终点：K132 关掉的是「剂量轴 w≥3」，E9 的重开由两个新轴合法解锁（浅剂量×w3、
   程序轴 vx43×w2）——负结果的边界要写成可重开的条件。
2. 导出深度是训练轮的第一混淆源（E7/E8/E9 三次验证）：best-by-TS 在饱和池上≈首个 1.000 checkpoint
   （~1 min 剂量）；`--ts-select last` 只在会话胜过父 run-best 时生效；可靠做法=读数前冻结
   「最深 TS=1.000」规则 + 重转换 + pin 逐字节核对（E9 两臂 pin 均与重转换一致=kit 导出即候选）。
3. 功效买断运气：E7 死于 128 种子 CI 宽度（+2.34pp 上界），E9 用 512 种子把 +0.8pp 量级的真增量
   实证到上界 +1.27pp——确认门的种子数要按「最小需证增量 ÷ 半宽」预算。
4. 执行 slip：确认段首跑漏掉控制臂（n=0/NaN，无判决即发现）；补跑同池对照后才完成唯一读数。
   run_e9_stand 的 --arms 必须两个臂都进确认池。
