# K106 · Sumo HE R5 存量工件离线诊断（SUMO-R5-CLOSE-1 §5.2，2026-12-20）

> 来源：`experiments/sumo-2026-12-20/diagnostics/R5-offline-diagnostics.json`（sha `3f741177…`）、
> `R5-offline-diagnostics.md`（sha `6ee4e53d…`）、脚本 `diagnostics/r5_offline_diagnostics.py`
> （确定性，rng seed 20261220）、官方 challenge JSON 快照 `sumo_challenge_v3_official.json`（sha `90060bd3…`）。
> 边界：零训练、零模拟、零提交；FINAL 保持 UNOPENED；不改变冻结裁决 **NOT_EVALUABLE**。

## 0. 结论（三句话）

1. **OPEN-03 解决（误称，不是池身份错误）**：`selection_outcome.json` / `selection_derived.json` 中的
   「seeds 39/41/48 / seed 28」是 episode **ordinal（0..71）**；实际 seed 为 CTRL.final hard
   **151/152/156**、R1.final hard **146**，全部 ∈ 冻结 SELECTION 池 132–167；全部面板全部臂的 14 条 anomaly
   实际 seed 均 ∈ 132–167。归属仍为 CTRL.final 3、R1.final 1。
2. **OPEN-02 语义核实**：官方 sumo v3 规则/实现（challenge JSON `what_counts`；CLI bundle `chunk-A3CEHNGJ.js`
   `ringRadiusAt` L8089 / `redFrom` L8799 / `t > redFrom && dist[i] > radius ? "red_zone"` L8959、`TICKS_PER_S=50`
   L665）允许 **t∈(15,20] 的 red_zone 合法终局**；4 条 hard anomaly 在官方轨迹中失分方中心越过当期收缩半径的
   首帧时间 == `end.t`。冻结 parser 的 `reason != timeout && t >= 19.5 ⇒ anomaly` 是过强反向蕴含；按裁决
   **anomalies 不删、pair 仍 INVALID、研究裁决仍 NOT_EVALUABLE**。
3. **§5.2 全部项目已产出**（P0 异常/语义；P1 转移矩阵/终局分桶/轨迹；P2 训练曲线双轴/seed 配对 bootstrap）。

## 1. P0 — anomalies 实际 seed/ordinal（OPEN-03）

| 面板·臂 | ordinal | actual_seed | swapped | reason | end.t | lost_by |
|---|---:|---:|---|---|---:|---|
| hard:CTRL.final | 39 | 151 | true | red_zone | 19.8 | b |
| hard:CTRL.final | 41 | 152 | true | red_zone | 19.7 | b |
| hard:CTRL.final | 48 | 156 | false | red_zone | 19.58 | b |
| hard:R1.final | 28 | 146 | false | red_zone | 19.74 | a |

- 全语料（camper/hard/h2h，全部臂）共 14 条 parser anomaly（全部为 `non-timeout at t>=19.5`，其中 13 条 red_zone
  + 1 条 ba60 hard ord 68 seed 166 的 `down` t=19.72）；所有实际 seed ∈ 132–167。
- `contracts/selection_outcome.json`、`selection_derived.json` 为冻结工件原文（「seeds 39,41,48」字样）不改字节；
  K104 §8 与 sumo `RESULTS.md` §7 已加 errata。

## 2. P0 — 官方末段 red_zone 语义（OPEN-02）

- 规则原文：「…caught in the red zone that creeps in from 15 s. At 20 s the duck nearer the centre wins.」
- 示例 ring 公式 `0.5 - 0.04 * max(t - 15, 0)`（0.5→0.3 m，15→20 s 线性）；CLI `ringRadiusAt` 同式。
- 语料：全 SELECTION 面板 red_zone 结束 69 轮，t ∈ [15.02, 20.0]，t≥19.5 共 13 轮（t=20.0 2 轮）。
- 轨迹核验：4 条 hard anomaly 的失分方 `d_centre` 首超官方当期 `ring radius` 帧 == `end.t`（逐条见 JSON）。
- `score_panel.py` 未改（冻结合同）；裁决不变。

## 3. P1 — camper 同 seed×side 转移矩阵（CTRL.final → R1.final）

| CTRL ↓ / R1 → | W | D | L |
|---|---:|---:|---:|
| W | 16 | 17 | 17 |
| D | 5 | 3 | 1 |
| L | 5 | 5 | 3 |

- W 合计 50→26（−24）、D 9→25（+16）、L 13→21（+8）；hp 109→77（Δ−32 = 2·(−24) + 16）。
- 读法：CTRL 的 50 个胜轮中 17 变平、17 变负（仅 16 保持）；R1 新增胜轮主要来自 CTRL 的 D/L（+10）。
  「胜利减少」具体去向为 W→D 17 + W→L 17，不是单一转移。

## 4. P1 — 终局分桶（72 轮/面板）

| 面板·臂 | W-L-D | hp | ends T/RZ/FO/DOWN | own losses T/RZ/FO/DOWN | own falls | penetration-flag eps |
|---|---|---:|---|---|---:|---:|
| camper:CTRL.final | 50-13-9 | 109 | 31/5/34/2 | 9/1/2/1 | 13 | 9 |
| camper:R1.final | 26-21-25 | 77 | 67/1/4/0 | 18/0/3/0 | 6 | 1 |
| camper:ba60 | 46-21-5 | 97 | 32/4/35/1 | 15/3/2/1 | 14 | 10 |
| hard:CTRL.final | 57-12-3 | 117 | 27/7/35/3 | 10/0/1/1 | 8 | 13 |
| hard:R1.final | 41-19-12 | 94 | 66/1/4/1 | 16/1/2/0 | 9 | 1 |
| hard:ba60 | 58-13-1 | 117 | 18/6/46/2 | 5/1/6/1 | 15 | 18 |

- R1 两个面板的 timeout 结束占比均很高（67/72、66/72），own timeout 负由 9→18 / 10→16；R1 自身 fall 事件
  偏少（camper 6 vs 13），但胜轮大幅减少 → 「少摔 ≠ 更能赢」。

## 5. P1 — 轨迹机制统计（官方 DUCKTRJ2，行 r ↔ t=r/50 s，按 seed×swapped 配对 72 轮）

| 指标（own side a） | camper CTRL | camper R1 | camper Δ | hard CTRL | hard R1 | hard Δ |
|---|---:|---:|---:|---:|---:|---:|
| push 节点秒数 | 3.3031 | 6.0653 | +2.7622 | 2.5719 | 6.3792 | +3.8072 |
| home 节点秒数 | 4.7781 | 2.8986 | −1.8794 | 5.1925 | 3.0789 | −2.1136 |
| 末帧离中心距离 m | 0.2183 | 0.0962 | −0.1221 | 0.2251 | 0.1009 | −0.1242 |
| 末帧 Δd = d_own − d_opp | −0.1407 | +0.0068 | +0.1475 | −0.1611 | −0.0198 | +0.1412 |

- R1 更多时间处于 push 节点、更靠中心（末帧 d 更小）但末帧 Δd 从显著为负变为近零/略正；与「R1 更保守、
  更少摔但更少赢」描述性相容。**不构成机制因果证明**；OPEN-01（raw push 节点有效前进条件）的因果角色仍需
  新预注册实验。
- 接触/推送/回中按结果分组与事件统计（interrupted 盲区：部分 events 位于 end.t 之后，本脚本按轨迹截断到
  end.t 行）见 JSON `P1_trajectory_diagnostics`。

## 6. P2 — 训练曲线双轴（已有 summary.curve）

| 量 | CTRL | R1 |
|---|---:|---:|
| steps | 28,516,352 | 24,076,288 |
| train_s | 3601.5 | 3602.3 |
| points | 56 | 42 |
| best | 0.9336 @ 21.25M steps / 2708.6 s | 0.8242 @ 19.51M steps / 2834.3 s |
| final | 0.9141 @ 28.52M / 3601.5 s | 0.7422 @ 24.08M / 3602.3 s |
| last third | 0.8906→0.9336 (+4.83%) | 0.8125→0.8242 (+1.44%) |

- 等步数 24.08M：CTRL 0.8698 vs R1 0.7422；等墙钟 3600 s：CTRL 0.9143 vs R1 0.7428。R1 在训练期评估指标上
  全程低于 CTRL（除最早约 5M 步之前），不支持「R1 只是步数不足」的简单解释；但曲线为训练期评估，不等于
  SELECTION hp。
- OPEN-04：步数差 −15.57% 是等墙钟设计的合法组成；不能由本曲线推断补训可恢复。

## 7. P2 — camper 有效面板 seed 配对 bootstrap（10,000 次，36 seed 聚类）

| 对比 | 观测 hp 差 | bootstrap 均值 | 95% CI |
|---|---:|---:|---|
| R1.final − CTRL.final | −32 | −32.132 | [−56, −8] |
| CTRL.final − ba60 | +12 | +11.99 | [−8, +32] |
| R1.final − ba60 | −20 | −20.142 | [−44, +3] |

- 仅描述评估 seed 波动（单训练 seed、单次评估）；ba60 camper 有 2 条 red_zone parser anomaly（ord 39/71），
  涉及 ba60 的对比为描述性。区间不改变 NOT_EVALUABLE，也不是统计非劣证明。

## 8. 对既有结论的影响

- K104 裁决不变（NOT_EVALUABLE、无入选、无提交、FINAL UNOPENED、训练 HOLD）。
- K104/RESULTS 的 ordinal-as-seed 误称已更正（append-only），归因不变。
- 对 R6 的唯一新增信息：OPEN-02/03 清理后，硬判据的阻塞是退化（CTRL/R1 均不达门）而非「未知异常」——
  但仍需新机制假设 + 新预注册 + 新授权（§5.3），不得以 4 hp 差距重开。
