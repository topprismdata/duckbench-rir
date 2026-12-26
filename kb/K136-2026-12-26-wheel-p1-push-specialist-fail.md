# K136 · Wheel P1 push-phase specialist 双门 FAIL（2026-12-26）

**类型**：EXPERIMENT_NEGATIVE（预注册单臂；C 池 1488–1615 未访问；零提交；榜面不变 5.085）。
**预注册**：`experiments/wheel-p1-push-2026-12-26/PREREG.md`（sha `1a95c353…`，commit `369c9957`，
发射前冻结）。**结果**：同目录 `P1-RESULTS.md` + `gate/gate-stats.json` + `mechanism-from-gate-trajs.json`。
**上游**：P0 取证（24/24 官方 finish_t 交叉验证：纪录 0.55 s 优势全在 push 段 0.799 vs 0.646、
冲线仍爬升）+ MIN/WANG 重开条款（"program/gait representation change"）。

## 结论

1. **S 门 FAIL**（fresh 1360–1487，128 配对，官方 CLI 隔离 HOME）：候选（drive+push 专项
   mv_766d863e8d00）对冠军 **Δ +0.446 s**，t95CI [+0.073, +0.819] 不含 0，faster 35/128；
   cand bh 5.208 / mean 6.316 / 7 DNF vs ref 5.165 / 5.870 / 5 DNF。
2. **机制门 FAIL（同向）**：官方轨迹读数（advisory 提示的 `DUCKBENCH_HOME/runs/<id>/seed-*.traj`
   管线，与 P0/纪录取证同口径）——候选 push 窗 rim **0.595** < 同池冠军 **0.632**，finish 斜率
   ≈0/负；未产生纪录式 push 步态，无 discrepancy。
3. **选择退化披露**：TS 开发带全程未超暖启（best 5.18 s @2%）→ kit 机械 select=best 选中
   **ckpt-0253952（0.25M steps，2.5% 剂量）**（K79 式开发池选择失效再现）；候选 pin 与 2-min
   smoke 相同（同种子确定性）。60 min 墙钟剂量满足（charged 3624 s，~30M steps）。
4. **家族判词**：冠军暖启 walk-stand 内改造 4 连负（K123 +0.282 / K124 +0.374 / K125 +0.292 /
   **P1 +0.446**）。「per-node specialization + 真实入口分布 + 分相结构（无 feed）」机制类在
   可达剂量与冻结选择规则下未获支持；wheel 与 K125 关闭裁决一致的最终状态不变——剩余方向
   （对手 move 配方复刻、raw-host 高剂量、超预算重训）均需 owner 单独授权。

## 预算披露

- P1 前预算红线对账：**union 8260.45 min > 6000 cap（+2260）** → owner 裁决 **cap 8400**
  （**DEC:P1-budget-raise-8400**，见 K135）；P1 训练 charged 3624 s + 门禁 ~30 s。
- 预注册实施层 errata：机制读数由"Python env 回放"改为官方 sim 轨迹管线（同物理同口径、
  含同池冠军参照），阈值语义不变（候选低于同池冠军即 FAIL——两种口径下均 FAIL）。
- SCHEDULE（drive→push @0.5s）训练内触发无日志字段可验；物理上无影响（两节点同策略，
  切换仅重置 t_state，ch_wheel.json 明文）——如实记录。
