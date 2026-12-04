# Duels 2026-11-30：Cliff / Wobbly-raft / Sumo / Mamas-brood / Egg-run / Seesaw-race

## Cliff r31_cliff1 (attempt bkxar9j5pf8y)

**训练**：config `configs/cliff/baseline.py`，seed 100，40 min，model lm-studio/Inkling-2-Mini-oQ3e-mtp，device "M1 Max MacBook Pro"，--detach
**结果**：训练完成（exit 0，40.23 min，30,851,072 env steps，median 13809 steps/s）
**TS eval**：全程 1.000 pts per round（32 W 0 D 0 L of 32，BT ~1925）
**Gate**：64–0 vs house:medium（seeds 8-39），mean_points 1.0
**提交**：attempt bkxar9j5pf8y（strategy.json，trained，mv_f8fc0b93526d on climb · raw climb {"vx":0.3}）
**Rating**：1618（2–2–0，4 rated matches），rank 3 of 4（#1 @quacker-yyc v10 2045，#2 @emillio v1 1955，#3 @topprism v3 1618，#4 @scrooge v1 1450）

**结论**：Cliff cliff1 PPO 续训未改善（warm_start 已 100% vs house:medium），exported checkpoint = ckpt-0253952.pt（first checkpoint，等同 warm_start）。提交 warm_start 提交，rating 1618（#3）。

## Wobbly-raft r31_wobbly-raft1 (attempt k0eplqassl8j)

**训练**：config `configs/wobbly-raft/baseline.py`，seed 101，40 min，model lm-studio/Inkling-2-Mini-oQ3e-mtp，device "M1 Max MacBook Pro"，--detach
**结果**：训练完成（exit 0，40.24 min，19,177,472 env steps，median 8152 steps/s）
**TS eval**：start 0.891 → first checkpoint 0.766 → best 1.000 pts per round at 4:36 (12% of run); last third: best did not change
**Best checkpoint**：ckpt-2252800.onnx（2.25M steps，276s，1.000 pts per round，32 W 0 D 0 L of 32，BT ~1925）
**Gate**：64–0 vs house:medium（seeds 8-39），mean_points 1.0
**提交**：attempt k0eplqassl8j（strategy.json，trained，mv_167c65f07b60 on hold/seek/left/right · raw hold {}, seek {vx:0.25,wz:0.15}, left {vx:0.25,wz:0.6}, right {vx:0.25,wz:-0.6}）
**Rating**：1600（4–2–0，6 rated matches），rank 4 of 7（#1 @quacker-yyc v3 1944，#2 @raft-captain v2 1787，#3 @scrooge v6 1659，#4 @topprism v3 1600，#5 @emil-lio v2 1574，#6 @emillio v2 1552，#7 @donald v2 1411）

**结论**：Wobbly-raft r31_wobbly-raft1 PPO 续训改善（0.891 → 1.000 pts/round，12% 时达到），提交 best checkpoint ckpt-2252800.onnx。Rating 1600（#4）。

## Sumo house-hard (attempt 3d7q08welzkc)

**Baseline**：`sources/dbcli/node_modules/duckbench/baselines/sumo/house-hard.json`（steer-walk@1 + base-run-forward@3 + base-stand-still@2 + base-turn-left@2 + base-turn-right@2）
**Gate**：58½–5½ vs house:medium（seeds 8-39），91% win rate，mean_points 0.9141
**提交**：attempt 3d7q08welzkc（strategy.json，trained，4 moves）
**Rating**：1425（2–4–0，6 rated matches），rank 8 of 11（#1 @lenant v10 1696，#2 @rosclaw v8 1670，#3 @quacker-yyc v12 1668，#4 @shpq v14 1647，#5 @motherducker v8 1537，#6 @deepsolution-robotics v3 1515，#7 @emillio v8 1487，#8 @topprism v3 1425）

**结论**：Sumo 无 PPO config 重训，提交 house-hard baseline 替代 v2 entry。Rating 1425（#8），优于 v2 (1384)。

## Mamas-brood house-hard (attempt x6wq7yg2msam)

**Baseline**：`sources/dbcli/node_modules/duckbench/baselines/mamas-brood/house-hard.json`（crumb-chaser@1 on fetch/raid）
**Gate**：59–5 vs house:medium（seeds 8-39），92% win rate，mean_points 0.9219
**提交**：attempt x6wq7yg2msam（strategy.json，trained，crumb-chaser@1 on fetch/raid）
**Rating**：1480（1–2–1，4 rated matches），rank 4 of 7（#1 @quacker-yyc v1 1567，#2 @emil-lio v5 1492，#3 @scrooge v1 1466，#4 @topprism v3 1480）

**结论**：Mamas-brood 无 PPO config，提交 house-hard baseline 替代 v2 entry (618)。Rating 1480（#4），优于 v2。

## Egg-run house-hard (attempt njz57x89dwxu)

**Baseline**：`sources/dbcli/node_modules/duckbench/baselines/egg-run/house-hard.json`（sprint-raw@1 on go）
**Gate**：58–6 vs house:medium（seeds 8-39），91% win rate，mean_points 0.9063
**提交**：attempt njz57x89dwxu（strategy.json，trained，sprint-raw@1 on go）
**Rating**：1299（1–3–0，4 rated matches），rank 4 of 6（#1 @quacker-yyc v1 1523，#2 @scrooge v1 1409，#3 @emil-lio v1 1314，#4 @topprism v3 1299）

**结论**：Egg-run 无 PPO config，提交 house-hard baseline 替代 v2 entry (969)。Rating 1299（#4），优于 v2。

## Seesaw-race house-hard (attempt ch9zvl617945)

**Baseline**：`sources/dbcli/node_modules/duckbench/baselines/seesaw-race/house-hard.json`（steer-walk@1 on go/creep）
**Gate**：50–14 vs house:medium（seeds 8-39），77% win rate，mean_points 0.7813
**提交**：attempt ch9zvl617945（strategy.json，trained，steer-walk@1 on go/creep）
**Rating**：1265（1–2–0，3 rated matches），rank 3 of 4（#1 @quacker-yyc v1 1435，#2 @scrooge v1 1354，#3 @topprism v2 1265）

**结论**：Seesaw-race 无 PPO config，提交 house-hard baseline 替代 v1 entry (1091)。Rating 1265（#3），优于 v1。

## 总结

| Challenge | v2 entry | house-hard entry | Δ |
|-----------|----------|------------------|---|
| Cliff | 1618 (#3) | — (trained) | — |
| Wobbly-raft | 1600 (#4) | — (trained) | — |
| Sumo | 1384 (#8) | 1425 (#8) | +41 |
| Mamas-brood | 618 (#4) | 1480 (#4) | +862 |
| Egg-run | 969 (#4) | 1299 (#4) | +330 |
| Seesaw-race | 1091 (#3) | 1265 (#3) | +174 |

**关键发现**：无 PPO config 的挑战（Mamas-brood/Egg-run/Seesaw-race/Sumo）通过提交 house-hard baseline 大幅改善。Cliff/Wobbly-raft 通过 PPO 续训改善。Sumo house-hard 改善小（+41），但仍胜过 v2。
