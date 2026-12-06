# DuckBench 研究知识库（KG v0.1）

设计依据：GPT 的《DuckBench Research Ontology & Knowledge Graph v1.0》。

## 结构

- `ontology/ontology.json`：29 个实体类型（ID 前缀 + 必填字段）、关系类型、枚举。
- `data/*.jsonl`：**唯一权威事实源**（Git 版本化）：
  - `domain.jsonl`（Competition/Task/Metric/Environment/Host）
  - `assets.jsonl`（RewardVersion 等资产）
  - `experiments.jsonl`（Experiment/TrainingRun/EvaluationRun/MetricResult）
  - `evaluations.jsonl`（同上补充）
  - `knowledge.jsonl`（Hypothesis/Claim/Counterexample/Exclusion/Decision/Literature/Session/Budget/Scope/SeedSet/Protocol/Artifact/Attempt/Leaderboard）
  - `relations.jsonl`（SUPPORTS/REFUTES/TESTED_BY/…）
- `scripts/kb/validate.py`：结构 + 引用 + 闭环门禁（claim 必须有证据、closed 假设必须有 TESTED_BY、排除必须有 reason）。
- `scripts/kb/build.py`：生成 `generated/graph.sqlite` 与 `generated/GRAPH.md`（只读生成物）。
- `scripts/kb/query.py`：`support <id>` / `open` / `exclusions` / `chain <id>`。
- `scripts/kb/test_gates.py`：变异测试，证明门禁真的会拦（11/11 通过）。

## 纪律

1. 事实只写 JSONL；`generated/` 不手改；旧 K 文档移入 `legacy/` 或保留原文并在 `source_refs` 引用。
2. 每轮实验：EXP → RUN/EV/RES → CLM（或 CEX）→ 更新 relations；`validate.py` 必须 exit 0。
3. 结论被推翻不删，新增 CEX/REFUTES 与 `supersedes` 边。
4. 提交 champion 前，`query.py support <CLM>` 必须能列出到 ATT/LB/EV 的证据链。

## 当前规模

470 实体 / 390 关系；Claim 77、Observation 62、EvaluationRun 38、Hypothesis 18、Exclusion 3、Counterexample 3（2026-12-06 validate 0 errors 0 warnings）。
最新官方：Steps 4.667 #2（record 4.106）· Saucer 65.36 #1/6 · Sprint 2.29 #4/11 · Sumo 1404 #8/11 · Wheel 5.25 #5/5 · Wobbly-raft 1575 #5/5 · Cliff 1657 #3/4 · egg-run 1245 #4/4 · seesaw 1220 #3/3 · mamas 1462 #4/4；Hurdles/Turntable 已下线。A7（12-06）gate FAIL 未提交。

## 最新的 K 文档

| 文件 | 内容 |
|---|---|
| [K38](K38-five-event-closeout-2026-12-02.md) | 五赛收口（12-02）：sprint/saucer/sumo/wheel/raft 官方结果 + 收敛 |
| [K41](K41-round6-gate-results-2026-12-03.md) | Round 6 gate 结果（12-03） |
| [K43](K43-saucer-a5-official-champion-2026-12-04.md) | Saucer a5 官方冠军 65.36 #1（12-04） |
| [K44–K48](K48-steps-fall-count-vs-speed-tradeoff-and-gpt-strategy.md) | Steps 链（12-04/05）：reward audit / v8 / 对角步态 / 发散 clamp / fall-count vs speed |
| [K33b](K33b-wheel-rim50-worse.md) · [K34b](K34b-sprint-clip-binds.md) · [K35b](K35b-sumo-m1-vs-baseline.md) | 孤儿改名（原 K33/K34/K35）：wheel w50 / sprint clip / sumo m1 负结果 |
| duck-rl/kb/K49–K53 | Steps 深查：fall07 retrain / 赛道几何 / 官方指标 mismatch / 轨迹分析 / gate v2 冻结 |

## 长时资源受限任务的算力契约（本仓侧）

`scripts/rl/` —— 长训启动前必须过契约校验，否则拒绝启动：

| 文件 | 作用 |
|---|---|
| `run_manifest.json` | 每段声明目标步数 / 墙钟 / seed / init / 门禁种子集 / **速率来源**（源日志、冷机丢弃、尾部丢弃、P90 速率） |
| `validate_budget.py` | 八条门禁 R1–R8（冷机速率、尾部污染、窗口太小、谎报速率、欠分配、init 不存在、负载下采样、目的声明/假设饿死） |
| `test_budget_gates.py` | 变异测试：8 个变异体必须全被拦，且**本轮实际执行的计划**作为回归样本也必须被拦 |
| `run_with_lock.sh` | 运行时资源锁包装器（`~/.omp/run-locks/<pid>.json`），配合 harness 侧的 `resource-guard.ts` hook |

通用部分在用户级 harness：`~/.omp/agent/extensions/resource-guard.ts`、
`~/.omp/agent/rules/enforce-budget-contract.md`、
`~/.omp/agent/skills/long-horizon-resource-gate/`。
