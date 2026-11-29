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
- `scripts/kb/test_gates.py`：变异测试，证明门禁真的会拦（4/4 通过）。

## 纪律

1. 事实只写 JSONL；`generated/` 不手改；旧 K 文档移入 `legacy/` 或保留原文并在 `source_refs` 引用。
2. 每轮实验：EXP → RUN/EV/RES → CLM（或 CEX）→ 更新 relations；`validate.py` 必须 exit 0。
3. 结论被推翻不删，新增 CEX/REFUTES 与 `supersedes` 边。
4. 提交 champion 前，`query.py support <CLM>` 必须能列出到 ATT/LB/EV 的证据链。

## 当前规模（2026-11-29，HEAD 62f40a7）

380 实体 / 331 关系 / 0 errors / 1 pre-existing warning（OBS:T1:bank，Turntable 历史问题，非阻塞）。

| 类型 | 数量 |
|---|---|
| Claim | 71 |
| EvidenceArtifact | 36 |
| Observation | 35 |
| LiteratureSource | 30 |
| MetricResult | 26 |
| EvaluationRun | 25 |
| Hypothesis | 12 |
| Task | 12 |
| Experiment | 12 |
| Scope | 13 |
| LearningResource | 10 |
| LeaderboardSnapshot | 10 |
| LearningActivity | 8 |
| RewardVersion | 8 |
| EvaluationProtocol | 7 |
| MetricDefinition | 6 |
| SeedSet | 4 |
| TransferAssessment | 3 |
| CompetencyAssessment | 3 |
| AssessmentSpec | 3 |
| Competency | 3 |
| Exclusion | 3 |
| TrainingRun | 4 |
| Counterexample | 4 |
| Decision | 9 |
| CompetitionAttempt | 11 |
| Competition | 1 |
| Environment | 2 |
| HostContract | 2 |
| PolicyAsset | 1 |
| ProgramAsset | 1 |
| ResearchSession | 1 |
| Learner | 1 |
| LearningObjective | 1 |
| BudgetAllocation | 2 |

champions：Steps 5.234 s #1（po1f7ho7z8i4）、Hurdles 2.03（赛事已下线）；Sprint 2.40 #4、Saucer 55.699 #3、Wheel 5.25 #4、Turntable 10.27 #3。

> 历史快照（2026-11-29，HEAD cb6b6ab）：380 实体 / 326 关系。
> 历史快照（2026-11-29，HEAD be26d78）：380 实体 / 331 关系。
> 历史快照（2026-11-28）：175 实体 / 155 关系；claims 19；hypotheses 7；exclusions 3。
> 历史统计不代表当前状态，仅供对比。

## 最新的 K 文档

| 文件 | 内容 |
|---|---|
| [K25](K25-windows-training-and-knob-sweep.md) | Windows 上把 duck-rl kit 跑通 + 零训练旋钮扫描拿到 Saucer 升名次 + 两条训练链的预算算术 |
| [K26](K26-steps-chain-rebuilt-on-windows.md) | Steps 链在本机重建并跑到 s2c（t0/s2 已复现）+ **把这一类错误下沉成三层机制** |

## 长时资源受限任务的算力契约（本仓侧）

`scripts/rl/` —— 长训启动前必须过契约校验，否则拒绝启动：

| 文件 | 作用 |
|---|---|
| `run_manifest.json` | 每段声明目标步数 / 墙钟 / seed / init / 门禁种子集 / **速率来源**（源日志、冷机丢弃、尾部丢弃、P90 速率） |
| `validate_budget.py` | 七条门禁 R1–R7（冷机速率、尾部污染、窗口太小、谎报速率、欠分配、init 不存在、负载下采样） |
| `test_budget_gates.py` | 变异测试：6 个变异体必须全被拦，且**本轮实际执行的计划**作为回归样本也必须被拦 |
| `run_with_lock.sh` | 运行时资源锁包装器（`~/.omp/run-locks/<pid>.json`），配合 harness 侧的 `resource-guard.ts` hook |

通用部分在用户级 harness：`~/.omp/agent/extensions/resource-guard.ts`、
`~/.omp/agent/rules/enforce-budget-contract.md`、
`~/.omp/agent/skills/long-horizon-resource-gate/`。
