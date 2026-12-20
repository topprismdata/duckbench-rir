# Sumo HE R5 · 存量工件离线诊断（SUMO-R5-CLOSE-1 §5.2）

> 依 `SUMO-R5-CLOSE-1` §5.2：仅使用已有工件（SELECTION 面板 JSON / 官方轨迹 / 训练 summary）；零训练、零模拟、零提交。
> 冻结裁决 **NOT_EVALUABLE 不变**；本篇不删除 anomalies、不重签本轮研究结论（OPEN-02/03 只做语义与编号更正）。

## P0 — anomalies 实际 seed/ordinal 与官方末段 red_zone 语义

### P0-1 anomaly 编号核实（OPEN-03）

`selection_outcome.json` / `selection_derived.json` 报的 39/41/48/28 是 **episode ordinal（0..71）**，不是 seed。实际：

| 面板·臂 | ordinal | actual_seed | swapped | reason | end.t | lost_by |
|---|---:|---:|---|---|---:|---|
| hard:CTRL.final | 39 | 151 | True | red_zone | 19.8 | {'a': None, 'b': 'red_zone'} |
| hard:CTRL.final | 41 | 152 | True | red_zone | 19.7 | {'a': None, 'b': 'red_zone'} |
| hard:CTRL.final | 48 | 156 | False | red_zone | 19.58 | {'a': None, 'b': 'red_zone'} |
| hard:R1.final | 28 | 146 | False | red_zone | 19.74 | {'a': 'red_zone', 'b': None} |

- 全部 4 条 hard anomaly 的实际 seed ∈ 132–167（frozen SELECTION 池）；所有面板所有臂的 anomaly 实际 seed 均 ∈ 132–167。
- 归属：hard CTRL.final 3 条、R1.final 1 条（与 verdict OPEN-02 更正一致）。

### P0-2 官方末段 red_zone 终局语义（OPEN-02）

- 官方 challenge JSON（sumo v3，sha `90060bd3fcef…`）`what_counts`：A duck loses the round if it goes off the edge, stays down for 3 s, or is caught in the red zone that creeps in from 15 s. At 20 s the duck nearer the centre wins.
- 官方示例 ring 公式：`0.5 - 0.04 * max(t - 15, 0)`（0.5 m → 0.3 m，15 s → 20 s 线性）
- 官方 CLI bundle `chunk-A3CEHNGJ.js`（sha `e8a8bd046b3d…`）行号：{"ringRadiusAt": [8089], "redFrom": [8799], "red_zone_condition": [8959], "TICKS_PER_S": [665]}
- 判定条件：`t > redFrom && dist[i] > radius ? "red_zone"`（redFrom = 15 s）。因此 **t∈(15,20] 的 red_zone 是合法终局**；冻结 parser 的 `reason != timeout && t >= 19.5 → anomaly` 是过强的反向蕴含（`t≥19.5 ⇒ timeout` 不成立）。
- 语料实测：全 SELECTION 面板 red_zone 结束共 69 轮，t 范围 15.02–20.0 s，其中 t≥19.5 共 13 轮（含 t=20.0 的 2 轮）。
- 轨迹交叉核验（4 条 hard anomaly）：失分方身体中心越过官方收缩半径的首帧时间 == 记录 `end.t`（见 JSON `late_red_zone_trajectory_cross_check`）。
- 处置：**仍按冻结规则记 anomalies ⇒ pair INVALID ⇒ NOT_EVALUABLE**；不得删异常重签。OPEN-02 记录为「验证合同过严」的语义发现。

## P1 — 终局分桶、W/L/D 转移矩阵、轨迹机制

### P1-1 camper 同 seed × side 转移矩阵（CTRL.final → R1.final）

| CTRL ↓ / R1 → | W | D | L |
|---|---:|---:|---:|
| W | 16 | 17 | 17 |
| D | 5 | 3 | 1 |
| L | 5 | 5 | 3 |

hp from matrix: CTRL 109, R1 77, Δ(R1−CTRL) = -32；按行合计：W→ 50, D→ 9, L→ 13。

### P1-2 终局分桶（SELECTION 臂，72 轮/面板）

| 面板·臂 | W-L-D | hp | ends timeout/red_zone/fell_off/down | own losses timeout/red_zone/fell_off/down | own falls | penetration-flag eps |
|---|---|---:|---|---|---:|---:|
| camper:CTRL.final | 50-13-9 | 109 | 31/5/34/2 | 9/1/2/1 | 13 | 9 |
| camper:R1.final | 26-21-25 | 77 | 67/1/4/0 | 18/0/3/0 | 6 | 1 |
| camper:ba60 | 46-21-5 | 97 | 32/4/35/1 | 15/3/2/1 | 14 | 10 |
| hard:CTRL.final | 57-12-3 | 117 | 27/7/35/3 | 10/0/1/1 | 8 | 13 |
| hard:R1.final | 41-19-12 | 94 | 66/1/4/1 | 16/1/2/0 | 9 | 1 |
| hard:ba60 | 58-13-1 | 117 | 18/6/46/2 | 5/1/6/1 | 15 | 18 |

### P1-3 轨迹机制统计（camper/hard，CTRL.final 与 R1.final，按同 seed×side 配对）

| 指标（own side a） | camper CTRL | camper R1 | camper Δ(R1−CTRL) | hard CTRL | hard R1 | hard Δ(R1−CTRL) |
|---|---:|---:|---:|---:|---:|---:|
| push 节点秒数 | 3.3031 | 6.0653 | 2.7622 | 2.5719 | 6.3792 | 3.8072 |
| home 节点秒数 | 4.7781 | 2.8986 | -1.8794 | 5.1925 | 3.0789 | -2.1136 |
| 末帧离中心距离 m | 0.2183 | 0.0962 | -0.1221 | 0.2251 | 0.1009 | -0.1242 |
| 末帧 Δd = d_own − d_opp | -0.1407 | 0.0068 | 0.1475 | -0.1611 | -0.0198 | 0.1412 |

- 接触/推送/回中统计与按结果分组见 JSON `P1_trajectory_diagnostics.panels.*.aggregate/by_outcome`。

## P2 — 训练曲线双轴比较 + camper 有效面板 seed 配对 bootstrap

| 量 | CTRL | R1 |
|---|---:|---:|
| steps | 28516352 | 24076288 |
| train_s | 3601.5 | 3602.3 |
| curve_n_points | 56 | 42 |
| best training metric | 0.9336 @ 21250048 steps / 2708.6 s | 0.8242 @ 19505152 steps / 2834.3 s |
| final training metric | 0.9141 @ 28516352 steps / 3601.5 s | 0.7422 @ 24076288 steps / 3602.3 s |

等步数网格（线性插值，描述性）：`{"5000000": {"CTRL": 0.5956, "R1": 0.7127}, "10000000": {"CTRL": 0.7927, "R1": 0.7304}, "15000000": {"CTRL": 0.8249, "R1": 0.7774}, "20000000": {"CTRL": 0.8847, "R1": 0.7972}, "24076288": {"CTRL": 0.8698, "R1": 0.7422}}`

等墙钟网格（线性插值，描述性）：`{"300": {"CTRL": 0.633, "R1": 0.7699}, "600": {"CTRL": 0.5823, "R1": 0.6923}, "1200": {"CTRL": 0.7327, "R1": 0.6846}, "1800": {"CTRL": 0.7838, "R1": 0.7325}, "2400": {"CTRL": 0.89, "R1": 0.7088}, "3000": {"CTRL": 0.8612, "R1": 0.8023}, "3600": {"CTRL": 0.9143, "R1": 0.7428}}`

camper 有效面板 seed 配对 bootstrap（10,000 次，按 36 个 seed 聚类重采样，rng seed 20261220）：

| 对比 | 观测 hp 差 | bootstrap 均值 | 95% percentile CI |
|---|---:|---:|---|
| R1.final_minus_CTRL.final | -32.0 | -32.132 | [-56.0, -8.0] |
| CTRL.final_minus_ba60 | 12.0 | 11.99 | [-8.0, 32.0] |
| R1.final_minus_ba60 | -20.0 | -20.142 | [-44.0, 3.0] |

- camper CTRL.final/R1.final 无 parser anomaly；ba60 camper 有 2 条 red_zone anomaly（ord 39/71），ba60 对比为描述性。
- 上述区间仅描述评估 seed 波动（单训练 seed、单次评估），不是统计非劣证明，也不改变 NOT_EVALUABLE。

## 边界

- 全部为离线存量分析；未开始任何训练/模拟/提交；FINAL 保持 UNOPENED；R5 授权不滚动继承。
- R6 重开仍需新机制假设 + 新预注册 + 新授权（§5.3）。
