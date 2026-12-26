# K58 — 本体与知识库全面审计框架（AUDIT-PROTOCOL v2，2026-12-26）

> **性质**：可定期复用的审计协议 + 工具说明。工具：`scripts/kb/audit.py`（本文件是其规范），
> v2 起在线腿在 `scripts/kb/lit_audit.py`（D7/D8）。
> **出处**：所有者 2026-12-26 指示「对整个本体、知识库做全面检查：每一个定义、关系、论文、引用
> 重新确认，检查遗漏论文；先建框架，以后定期使用」；v2 增加在线文献核验与漏论文探测
> （设计：`docs/specs/2026-12-26-kb-audit-v2-online-design.md`）。

## 0. 方法论依据（外部文献锚点）

| 文献/工具 | 取什么 |
|---|---|
| ISO/IEC 25012 数据质量模型（15 特性） | 维度骨架：accuracy / completeness / consistency / credibility / currentness / traceability |
| Brank et al. 2005《A Survey of Ontology Evaluation Techniques》+ Raad & Cruz 2010（质量 vs 正确性二分） | 评估二分：**结构正确性**（机器可查）与**领域质量**（人审）；本框架把前者自动化、后者清单化 |
| OntoClean（Guarino & Welty） | "定义要有判据"的纪律：类型必须可判成员；落地为 D3 的必填字段与类型判据 |
| OOPS! 陷阱目录（Poveda-Villalón et al.） | 常见坑清单化：多义元素（P01）、重复元素、关系方向误用 → D1/D4 的检查项 |
| SHACL（W3C Shapes Constraint Language） | "形状约束"思想：按类型声明必填/允许值/引用目标 → D2/D3 的约束表实现方式 |
| Noy & McGuinness《Ontology 101》Competency Questions | 完备性以"本库要回答什么问题"为准 → D5 的覆盖缺口以 scope/任务簇为分母 |
| OpenAlex works API（**实现的数据源**）；Crossref works API（方法论参照，未实现） | 在线腿（D7/D8）的数据源：单实体与 list 查询、`referenced_works`、`cited_by`、全文检索。实现仅接 OpenAlex——arXiv 条目经 OpenAlex 的 `10.48550/arXiv.*` DOI 过滤核验；**无 Crossref 回退**（§7） |
| citeverify 类 bib 核验工具的判定分类模式 | D7 的诚实判定分类：FOUND/MISMATCH/NOT_FOUND，外加 BLOCKED/BAD_KEY/NO_INDEX（取不到 ≠ 伪造） |
| Citationchaser（Haddaway et al. 2022）与 CoCites | 引文雪球（forward/backward citation chasing）→ D8 漏论文探测的方法论原型 |

## 1. 维度（D1–D6 离线；D7/D8 需 `--online`）

| 维 | 名称 | 查什么 | 严重级 |
|---|---|---|---|
| D1 | 结构一致 | 关系类型 ∈ ontology；端点存在；自环；重复边；类型 ∈ ontology.types | HARD |
| D2 | 关系语义 | 每个关系类型的目标类型范围（**以 2026-12-26 观测用法冻结于 audit.py RANGE 表**，如 SUPPORTS→Claim/Scope/Hypothesis/MetricResult/LiteratureSource）；RANGE 未覆盖的观测对 → INFO；偏离 → WARN 人审，不自动拒绝 | WARN/INFO |
| D3 | 定义完备 | 按类型必填字段（§3，含 ontology required 与 REQUIRED_FIELDS/K58 表的三方一致性元检查）；空 label/statement；`"sha256": "TODO"` 占位；data.source_refs 非对象项 | HARD/WARN |
| D4 | 引用论文 | **离线**：LIT 无 VERIFIED 引文；大小写/标题重复 LIT；孤儿 LIT（零边）。**在线**：D7 对全部 LIT 重核 OpenAlex 元数据（verdict 分类见 §6）；`lit_audit --check` 把 `verify_citations.py` standing gate 结果并入在线报告 | WARN/INFO |
| D5 | 覆盖缺口 | §4 领域基线清单 vs LIT 库存 → 缺哪篇；有 Claim 的 scope 簇零 LIT 支持 | INFO |
| D6 | 时效与账实 | 重跑 freshness_check；重跑 belief --check；README 计数 vs build 实数；validate 无错误；孤儿 K-doc（无任何记录引用） | HARD/WARN |
| D7 | 文献核验（在线） | 全部 LiteratureSource 重向 OpenAlex 核验 title/authors/year（venue 只随 matched_work 记录供人查，**不参与判定**：库内/索引 venue 均为自由文本，做相等比较只会误报），逐条诚实判定（§6）；standing gate 的 NOT_FOUND 也并入 | WARN/INFO（永不 HARD） |
| D8 | 漏论文探测（在线） | 引文雪球 + 冻结查询集（§8）产出候选清单，只进报告、交 owner 裁决，不自动入库、不改 §4 | INFO（永不 HARD） |

**产物**：`kb/generated/audit-report.json`（findings + 各维汇总 + git HEAD；`--online` 时含 D7/D8 findings）+ `--online` 时落 `kb/generated/lit-audit-report.json` + stdout 人读摘要。
**退出码**：存在 HARD = 1，否则 0——**D7/D8 的 WARN/INFO 不改变退出码**（lit_audit 自身的退出码语义见 §6）。全库确定性输出（无时间戳）。

## 2. 运行时机（定期）

1. **每次批量改动后**：新增/合并 K-doc、批量改记录、重建图谱之后（随手跑，秒级）。
2. **例行**：每月一次，或每个新实验事件收口时；owner 可指定任意时点。
3. **触发式**：外部评审质疑引用/论文时，先跑 D4/D5。
4. **在线腿（D7/D8）**：人工触发（联网、耗 credits），不进例行秒级审计；怀疑文献元数据漂移或想找漏论文时跑 `python3 scripts/kb/audit.py --online` 或 `python3 scripts/kb/lit_audit.py`。

## 3. 按类型必填字段（D3 约束表，冻结于此；改表须同步 audit.py）

`validate.py` 已对 ontology.json 的**全部 37 类型**强制 `types[*].required`（errors，exit 1）；
下表是 audit.py 对其中 10 类的**严重级细分**：ontology required 字段为 HARD，历史遗留/回填字段
（表内标 WARN）与 ontology 不强制、audit 保留的 legacy 字段为 WARN。D3 的元检查会抓
ontology ↔ REQUIRED_FIELDS ↔ 本表三方漂移（WARN table-drift）。

| 类型 | 必填（data 内） |
|---|---|
| Claim | statement、scope、evidence_level（HARD）；limitations（WARN——旧记录为空串，回填项）；epistemic_status（WARN——0.1.0 时代旧记录普遍没有，人工回填项） |
| Observation | statement、observed_at、source_refs |
| EvaluationRun | run_key、evaluation_role、sample_count、valid_count、execution_status |
| MetricResult | value、unit、n_total、n_valid、verification_status |
| EvidenceArtifact | path、sha256、verification |
| LiteratureSource | title、url、published_at（HARD，同步 ontology required） |
| CompetitionAttempt | challenge、score、unit（HARD）；rank（WARN——旧记录为 None，回填项）；submitted_at（WARN——旧记录回填项） |
| Decision | statement、authority、decided_at（HARD，同步 ontology required）；decided_by（WARN——旧记录回填项） |
| Hypothesis | statement、status、prediction、falsifier（HARD，同步 ontology required）；opened_at（WARN——旧记录回填项） |
| TrainingRun | run_key、train_seed、started_at、actual_steps、termination_reason、effective_parameters（HARD，同步 ontology required） |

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
- **D7 裁决**：METADATA_MISMATCH / NOT_FOUND → 进 backlog 人工裁决（改 id、修字段、补/删 LIT 须 owner 批准后另行提交）；**BLOCKED 是"取不到证据"，永不据此判伪造**（换时间重试）；BAD_KEY 是操作问题（修 key 重跑即可），不是论文问题。
- **D8 裁决**：候选只进报告，是否入库、以什么 id 入库由 owner 决定；不自动改 §4 基线表。
- 每轮审计在 git 提交信息里引用 `audit-report.json` 的 findings 计数，形成历史序列（`--record` 追加 `kb/generated/audit-history.jsonl`，by_dim 覆盖 D1–D8）。
- **范围表与必填表都是冻结基线**：改任何一档必须同一提交里同步 audit.py 与本文件，并全套门禁重跑。

## 6. D7 判定分类、退出码与预算（lit_audit.py）

| verdict | 语义 |
|---|---|
| `VERIFIED` | 索引有记录，标题归一化相等；年份差 ≤1、作者姓氏有重叠（索引缺该字段或库内该字段不可解析 → unknown，不惩罚） |
| `METADATA_MISMATCH` | 记录存在但字段冲突（标题归一化不等、年份差 >1、作者姓氏零重叠） |
| `NOT_FOUND` | 索引正常应答但查无此文献 |
| `BLOCKED` | 网络失败 / 429 / 5xx / 传输错误（有界重试耗尽后的终态）—— 操作性问题，**不是伪造证据**；择时重跑 |
| `BAD_KEY` | API key 被拒（HTTP 403 / invalid api key）——修 key 重跑；与 BLOCKED 严格区分 |
| `NO_INDEX` | 非学术文献（官方文档/厂商手册/ISBN 书），不适用学术索引核验；不算通过也不算失败 |

**lit_audit.py 退出码**：0 = 全部 VERIFIED/NO_INDEX/BLOCKED；1 = 出现任一 METADATA_MISMATCH / NOT_FOUND（含 standing gate 的 NOT_FOUND）——可疑、需人工看；2 = BAD_KEY 或 pyalex 未安装——操作性问题（报告先落盘再退出）；`--offline-replay --check` 组合被拒（用法错误，退 2，不落报告、不联网）。`audit.py --online` 把在线 findings 并为 WARN/INFO，**其退出码仍只看 HARD**。

**预算上限（冻结）**：backward 用种子响应自带的 `referenced_works`（免费），元数据解析每种子前 **10** 条；forward 每种子 1 次 list 调用取前 **50**（`cited_by_count:desc`）；查询检索每条取前 **10**；候选合并去重后按 `(-score, title)` 排序取前 **20**。**礼貌延迟**：真实传输层（stdlib / pyalex）每次 HTTP 调用前默认停 `POLITE_DELAY_S=0.15` 秒（env `LIT_AUDIT_DELAY` 覆盖，0 关闭；replay/测试不 sleep）。**有界重试**：可重试失败（HTTP 429/5xx、传输异常）最多重试 `MAX_RETRIES=2` 次（共 3 次调用），重试间隔 env `LIT_AUDIT_RETRY_BACKOFF`（默认 0 秒，测试确定性）；403/404 及其它终态**永不重试**；重试耗尽 → 该记录判 `BLOCKED`，人工择时重跑。一次全量 34 条 LIT 的请求数控制在 ~40 次，加雪球 ~60–100 次（有 key 100k/day，无压力）。

## 7. 在线运行方式（D7/D8）

- **依赖**：`python3 -m pip install pyalex==0.21`——pyalex 是默认传输层（`--transport pyalex`，key 经 `pyalex.config.api_key` 走 Bearer）；stdlib 兜底 `--transport stdlib`；离线路径（audit.py 不带 `--online`、全部测试）stdlib-only，不需要 pyalex。
- **Key**：只读环境变量 `OPENALEX_API_KEY`（回退 `~/.config/duckbench-rir/openalex_key`，0600 权限，在仓库外）；key 值绝不打印、落盘或写进任何报告/日志。无 key 也能跑（每天 100 credits/IP，单实体 0 credits）。key 有效性只用 list 查询探测（单实体成功不能证明 key 有效）；显式 403/invalid-key → `BAD_KEY`（不是 `BLOCKED`）。
- **数据源范围**：在线腿仅实现 OpenAlex works API（arXiv 条目经 OpenAlex 的 `10.48550/arXiv.*` DOI 过滤核验）；§0 提到的 Crossref 仅是方法论参照，**未实现 Crossref 回退**。
- **命令**：
  - `python3 scripts/kb/lit_audit.py` —— 全量核验 + 雪球（D7+D8），报告落 `kb/generated/lit-audit-report.json`
  - `python3 scripts/kb/lit_audit.py --check` —— 只核验，并把 `verify_citations.py` standing gate 并入报告
  - `python3 scripts/kb/audit.py --online` —— 离线 D1–D6 + 在线腿并入 `audit-report.json`（退出码仍只看 HARD）
  - `--offline-replay fixture.json` —— 不联网的完整逻辑回放（测试专用；`audit.py --online` 下由环境变量 `LIT_AUDIT_REPLAY` 注入）
- 测试/CI 一律走 `LIT_AUDIT_REPLAY` fixture 回放，绝不联网；在线实跑只由 owner 人工触发。

## 8. D8 查询集与上限（冻结于 lit_audit.py `DISCOVERY_QUERIES`；D8 不自动改本文件）

查询集（每条对应 §4 一个主题）：

1. `proximal policy optimization`
2. `reproducibility reinforcement learning`
3. `massively parallel deep reinforcement learning`
4. `sim-to-real transfer reinforcement learning`
5. `domain randomization`
6. `time limits reinforcement learning`
7. `reward shaping`
8. `mujoco physics engine`

上限：forward 每种子前 50；查询每条前 10；候选前 20（按 `(-score, title)` 排序）；backward 元数据解析每种子前 10。候选只进 `lit-audit-report.json` 与 `audit-report.json` 的 D8 INFO，交 owner 裁决；**§4 的基线清单保持冻结，D8 从不自动改它**。
