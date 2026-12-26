# K58 — 本体与知识库全面审计框架（AUDIT-PROTOCOL，2026-12-26）

> **性质**：可定期复用的审计协议 + 工具说明。工具：`scripts/kb/audit.py`（本文件是其规范）。
> **出处**：所有者 2026-12-26 指示「对整个本体、知识库做全面检查：每一个定义、关系、论文、引用
> 重新确认，检查遗漏论文；先建框架，以后定期使用」。

## 0. 方法论依据（外部文献锚点）

| 文献/工具 | 取什么 |
|---|---|
| ISO/IEC 25012 数据质量模型（15 特性） | 维度骨架：accuracy / completeness / consistency / credibility / currentness / traceability |
| Brank et al. 2005《A Survey of Ontology Evaluation Techniques》+ Raad & Cruz 2010（质量 vs 正确性二分） | 评估二分：**结构正确性**（机器可查）与**领域质量**（人审）；本框架把前者自动化、后者清单化 |
| OntoClean（Guarino & Welty） | "定义要有判据"的纪律：类型必须可判成员；落地为 D3 的必填字段与类型判据 |
| OOPS! 陷阱目录（Poveda-Villalón et al.） | 常见坑清单化：多义元素（P01）、重复元素、关系方向误用 → D1/D4 的检查项 |
| SHACL（W3C Shapes Constraint Language） | "形状约束"思想：按类型声明必填/允许值/引用目标 → D2/D3 的约束表实现方式 |
| Noy & McGuinness《Ontology 101》Competency Questions | 完备性以"本库要回答什么问题"为准 → D5 的覆盖缺口以 scope/任务簇为分母 |

## 1. 六个维度（D1–D6）

| 维 | 名称 | 查什么 | 严重级 |
|---|---|---|---|
| D1 | 结构一致 | 关系类型 ∈ ontology；端点存在；自环；重复边；类型 ∈ ontology.types | HARD |
| D2 | 关系语义 | 每个关系类型的目标类型范围（**以 2026-12-26 观测用法冻结于 audit.py RANGE 表**，如 SUPPORTS→Claim/Scope/Hypothesis/MetricResult/LiteratureSource）；偏离 → WARN 人审，不自动拒绝 | WARN |
| D3 | 定义完备 | 按类型必填字段（§3）；空 label/statement；`"sha256": "TODO"` 占位；data.source_refs 非对象项 | HARD/WARN |
| D4 | 引用论文 | LIT 无 VERIFIED 引文；大小写/标题重复 LIT；孤儿 LIT（零边）；调用 `verify_citations.py`（standing gate） | WARN/INFO |
| D5 | 覆盖缺口 | §4 领域基线清单 vs LIT 库存 → 缺哪篇；有 Claim 的 scope 簇零 LIT 支持 | INFO |
| D6 | 时效与账实 | 重跑 freshness_check；重跑 belief --check；README 计数 vs build 实数；孤儿 K-doc（无任何记录引用） | HARD/WARN |

**产物**：`kb/generated/audit-report.json`（findings + 各维汇总 + git HEAD）+ stdout 人读摘要。
**退出码**：存在 HARD = 1，否则 0。全库确定性输出（无时间戳）。

## 2. 运行时机（定期）

1. **每次批量改动后**：新增/合并 K-doc、批量改记录、重建图谱之后（随手跑，秒级）。
2. **例行**：每月一次，或每个新实验事件收口时；owner 可指定任意时点。
3. **触发式**：外部评审质疑引用/论文时，先跑 D4/D5。

## 3. 按类型必填字段（D3 约束表，冻结于此；改表须同步 audit.py）

| 类型 | 必填（data 内） |
|---|---|
| Claim | statement、scope、evidence_level（HARD）；epistemic_status（WARN——0.1.0 时代旧记录普遍没有，人工回填项） |
| Observation | statement、observed_at、source_refs |
| EvaluationRun | run_key、evaluation_role、sample_count、valid_count、execution_status |
| MetricResult | value、unit、n_total、n_valid、verification_status |
| EvidenceArtifact | path、sha256、verification |
| LiteratureSource | title、url |
| CompetitionAttempt | challenge、score、unit（HARD）；submitted_at（WARN——旧记录回填项） |
| Decision | statement（HARD）；decided_by、decided_at（WARN——同上，旧记录回填项） |
| Hypothesis | statement、status（HARD）；opened_at（WARN——旧记录回填项） |
| TrainingRun | run_key、train_seed、actual_steps |

## 4. 领域基线文献清单（D5 分母，冻结于此；补文献须同步此表）

| 主题 | 应有文献（关键词匹配） | 库内状态（首审） |
|---|---|---|
| PPO / 策略梯度 | PPO2017、ENGSTROM2020、WANG2020 | ✅（2026-12-26 已合并 LIT:engstrom2020→ENGSTROM2020；WANG2020 仅 URL 引文 VERIFIED） |
| 可复现性 / 评估纪律 | henderson2018、agarwal2021、pineau2021 | ✅（2026-12-26 已合并 LIT:AGARWAL2021→agarwal2021） |
| 并行 RL / 训练方法论 | RUDIN2022、HILTON2022、andrychowicz2021 | ✅（2026-12-26 已合并 LIT:rudin2022→RUDIN2022；andrychowicz2021 仍缺 VERIFIED 引文→D4 WARN） |
| 时间限制 / 部署 | pardo2018 | ✅（引文空） |
| 奖励塑形 | ngharadarussell1999 | ✅（引文空） |
| MuJoCo 环境论文（Todorov et al. 2012） | mujoco / todorov | ✅ `LIT:cite:mujoco2012`（2026-12-26 补） |
| Domain Randomization（Tobin et al. 2017） | tobin / domain random | ✅ `LIT:cite:tobin2017`（2026-12-26 补） |
| Sim-to-real 综述/迁移 | zhao 2020 survey / sim-to-real survey | ✅ `LIT:cite:zhao2020`（2026-12-26 补；bendavid2010 作理论侧补充） |

## 5. 修复纪律

- HARD 项：当场修（工具自动修的必须可机器复核，如 TODO 哈希回填一律先 sha256 实算）。
- WARN/INFO 项：进审计报告 backlog，按 owner 裁决逐批清；**不自动合并/删除任何实体**（重复 LIT 的合并涉及改 id，须人工裁决后另行提交）。
- 每轮审计在 git 提交信息里引用 `audit-report.json` 的 findings 计数，形成历史序列。
- **范围表与必填表都是冻结基线**：改任何一档必须同一提交里同步 audit.py 与本文件，并全套门禁重跑。
