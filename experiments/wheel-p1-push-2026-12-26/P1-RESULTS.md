# Wheel P1 — push-phase specialist 结果：S 门 FAIL + 机制门 FAIL（零提交，2026-12-26）

**预注册**：`PREREG.md`（sha `1a95c353…`，commit `369c9957`，发射前冻结）。
**Owner 授权**：P1 发射（chat 12-26）+ 预算裁决 "raise_and_go"（cap→8400，union 8260.45 披露在内）。
**结果**：`gate/gate-stats.json`（128 配对）+ `mechanism-from-gate-trajs.json`（官方轨迹机制读数）。
**C 池 1488–1615 未访问（顺序纪律）**；零上传、零提交；现役榜面不变（5.085，`mv_d1c7ce1fb098`）。

## 0. 结论（三句话）

1. **S 门 FAIL**：候选（drive+push 专项件）对冠军在 fresh S 池 1360–1487（128 配对，官方 CLI，
   隔离 HOME）**慢 0.446 s**（Δ=+0.446，t95CI [+0.073, +0.819] 不含 0，faster 35/128；
   cand bh 5.208/mean 6.316/7 DNF vs ref 5.165/5.870/5 DNF）。
2. **机制门 FAIL（同口径官方轨迹读数）**：候选 push 窗 rim **0.595** < 同池冠军 **0.632**
   （斜率 cand −0.003/+0.002 ≈ 冠军 −0.006）——专项化没有抬升 push 段，反而更差；
   与 12-23 机制账（差距=push 段步态）方向一致：这个配方没有产生纪录式 push 步态。
3. **选择退化如实披露**：TS 开发带（100-115）全程未超越暖启（best 5.18 s 出现在 2% 处），
   kit 机械 select=best 选中 **ckpt-0253952（0.25M steps，2.5% 剂量）**——60 min 训练的导出件
   实际是"冠军 + 1/40 剂量适配、绑定 drive/push"。K79 记载的开发池选择失效再次出现；
   候选 pin `mv_766d863e8d00`（与 2-min smoke 的导出相同——同种子确定性 + 同一早期 ckpt）。

## 1. S 门（1360–1487，128 配对，官方 CLI，隔离 DUCKBENCH_HOME=/tmp/wheel-p1-gate-home + NO_UPLOAD=1）

| 臂 | result（best-64/128） | mean | DNF |
|---|---|---|---|
| 候选 wheel-p1-push（mv_766d863e8d00） | 5.226 / bh 5.208 | 6.316 | 7 |
| 参照冠军（mv_d1c7ce1fb098，同池重跑） | 5.180 / bh 5.165 | 5.870 | 5 |

配对 Δ = 候选 − 参照：**mean +0.4459**，sd 2.130，t95CI [**+0.073, +0.819**]，
boot95CI [+0.089, +0.826]，faster **35/128** → 门（mean ≤ −0.084 且 tCI 上界 < 0）**FAIL**
（且方向相反：显著更慢，不只是不改善）。

## 2. 机制读数（官方轨迹管线；PREREG 实施层 errata）

PREREG 原文写"Python env 回放"；实际改用**官方 CLI 本地 sim 落盘的 per-seed DUCKTRJ1**
（`DUCKBENCH_HOME/runs/<run-id>/seed-*.traj`，advisory 提示的同口径路径）——同一物理、与
P0/纪录取证完全同一条解析管线，证据强度更高。臂归属用 gate_run.sh 确定性执行序
（每半池先 ref 后 cand）+ 面板均值交叉验证（ref 5.870 / cand 6.316 逐半吻合）。

| 半池 | 臂 | push 窗 rim | finish 斜率 | finish mean |
|---|---|---|---|---|
| 1360–1423 | ref | 0.631 | −0.0061 | 5.931 |
| 1360–1423 | cand | 0.599 | −0.0029 | 6.268 |
| 1424–1487 | ref | 0.632 | −0.0055 | 5.809 |
| 1424–1487 | cand | 0.591 | +0.0017 | 6.364 |

候选 push rim 低于同池冠军 **−0.036 m/s**（Py-env 口径的 0.646 阈值下同样 FAIL）→
**机制门 FAIL**（与成绩门同向，无 discrepancy）。

## 3. 剂量与选择披露

- 剂量：60.33 min 墙钟（charged 3624 s），~30M steps @8-9k sps（起步 3.4k 的饥饿是
  start-scoring eval 争用，未复发）；满足 ≥55 min 条款，非无效。
- 但 **选择退化**使导出件只含 0.25M steps 的适应量（§0.3）。这意味着本轮实际检验的是
  "轻量适配 + 分相绑定"，不是满剂量专项化。按预注册的冻结选择规则这就是候选；
  "换选后期 ckpt 重评"属于未预注册干预，不做（MIN/WANG 同款纪律）。
- SCHEDULE（drive→push @0.5s）在训练 episode 内的触发无法从 log.jsonl 直接验证
  （无 node 字段）；物理上无影响——两节点绑同一策略，切换仅重置 t_state
  （ch_wheel.json 明文）。TS eval（真实程序 max_time 切换）16/16 完赛佐证程序正确。

## 4. 家族判词（累积）

「冠军暖启 + walk-stand 内改造」家族在 fresh 池全负：

| 臂 | 变量 | 池 | 配对 Δ | 判决 |
|---|---|---|---|---|
| W-B（K123） | +wz feed 训练 | S3 | +0.282 | FAIL |
| L1（K124） | +KL 锚 | S4 | +0.374 | FAIL |
| L2（K125） | +命令分布 | S5 | +0.292 | FAIL |
| **P1（本轮）** | **分节点专项 + 入口分布 bank（无 feed）** | **S 1360–1487** | **+0.446** | **FAIL** |

机制类 "per-node specialization + handoff entry distribution" 在可达剂量/冻结选择规则下
**未获支持**。纪录（4.53 s）的 push 段优势（0.799 vs 冠军同窗 0.632-0.646）依然存在，
但其生成机制（对手的分 move 训练配方/剂量/可能 raw-host run 节点）仍未被我们的可及杠杆复现。

## 5. 预算与治理

- P1 训练 charged 3624 s（kit 自动入账）；gate 面板 ~30 s（本文件同提交追加 eval 行）。
- cap 8400（owner "raise_and_go"）；治理修复（合并两账/统一 cap/K57 追记）= owner 批准的
  KB 跟进项，**未做**——列为 backlog 指针：`kb/PLAN.md` 治理段 + 本文件 §5。

## 6. 工件

| 文件 | 说明 |
|---|---|
| `PREREG.md` + `PREREG.sha256` | 发射前冻结（`1a95c353…`） |
| `train.out` / `train.err` | 60 min 训练全日志 |
| `gate/panel-{cand,ref}-{1360-1423,1424-1487}.json` | 官方面板原始输出 |
| `gate/gate-stats.json` | 128 配对统计（Δ/tCI/bootCI/per-seed） |
| `mechanism-from-gate-trajs.json` | 官方轨迹机制读数 |
| `gate_run.sh` / `gate_stats.py` / `mechanism_replay.py` | 评测工具（gate_stats 经 P0 已知答案自检：+0.626/12-32 复现） |
| `bank-archive.json` | champion drive-entry bank 存档（sha `33c7805d…`；重录命令见 PREREG §2） |
