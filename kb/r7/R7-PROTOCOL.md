# R7-PROTOCOL — KB-R7-CITATION-INTEGRITY 审计协议（冻结）

- **协议 ID**: `KB-R7-CITATION-INTEGRITY`
- **matching_policy_version**: `r7-v2`（r7-v1 → r7-v2：元数据级差异由 MISMATCH 降为 VARIANT；新增作者层/前缀层/回退先判；修订记录见 §4 末）
- **冻结日期**: 2026-12-09
- **依据**: GPT 第 7 轮评审判决 `kb/external/gpt-r7-citation-review-reply-2026-12-09.md`（APPROVE_WITH_CONDITIONS）
- **状态**: FROZEN — P0 冻结后，状态模型 / 身份规则 / registry / 证据缓存规范不得在校验中途更改；任何修订必须升 `matching_policy_version` 并重跑负对照。

> 本文是 P0「冻结审计协议」的产物。校验器 `scripts/kb/verify_papers_round7.py` 实现本协议；门禁与负对照见 §12–§13。

---

## 0. 核心命题分离（本轮第一原则）

**论文实体存在、引用身份正确、论文支持论断，是三个不同的命题。** 任何单一状态枚举都不足以表达；必须正交分解（§2）。

派生原则：**审计完成率 100% ≠ 论文 VERIFIED 率 100%**。真实存在的 BLOCKED / NOT_FOUND 是合法结局，但必须被正确隔离，不得进入正式决策证据（fail-closed，§12 R7-G04）。

---

## 1. 冻结输入：引用清单（R7-G00）

- 权威清单：`kb/r7/citation-inventory.jsonl`（由 `scripts/kb/paper_inventory_round7.json` 派生）。
- 每条引用记录含：`key`、`source_file`（位置）、`title_cited`、`authors_cited`、`year_cited`、`venue_cited`、标识符（`arxiv_id` / `doi` / `pmid` 至少其一或皆无）、`claim_cited`、`citation_revision_hash`。
- **R7-G00 要求**：46/46 原始引用建立清单、位置及哈希。当前清单为 **46 个唯一论文实体 / 47 条引用出现**（`agarwal2021` = arXiv `2108.13264` 在 K40 与 R13 各出现一次）。
- 清单冻结后，新增/删除引用必须显式记录并升版本；不得静默增删。

---

## 2. 四维状态模型（A2，正交分解）

每条引用核验产出四个正交维度 + 一个派生准入状态。**不得**合并成单层枚举。

### L1 · 实体存在性 `existence_status`
| 值 | 含义 |
|---|---|
| `VERIFIED` | 论文标识符或论文实体获得权威证据 |
| `NOT_FOUND` | 在规定检索范围与协议下未找到（≠ 证明不存在，见 §5） |
| `BLOCKED` | 关键查询被阻塞（限流/验证码/解析失败），无法判定 |

### L2 · 引用身份一致性 `identity_status`
| 值 | 含义 |
|---|---|
| `EXACT` | 标题、作者、版本、年份、venue 与原引用一致 |
| `VARIANT` | 大小写/标点/Unicode/作者缩写差异，或预印本↔正式版标题差异（有权威关联），或作者顺序随版本变化（有版本证据）；**或 ID+标题+作者已确认、仅年份/venue 字段差异（元数据级 `ID_MATCH_META_DIFF`）**；**或 ID 确认且引文标题为注册标题词边界前缀（缩写引用 `ID_MATCH_TITLE_PREFIX`）** |
| `MISMATCH` | ID 解析为标题与作者均不符的记录（**实体级**：ID 指向另一篇论文）。元数据级字段错误不再归 MISMATCH（r7-v2） |
| `AMBIGUOUS` | 仅标题相似，无法确认作者与标识符；**或 ID 确认 + 作者信号一致但标题字段为描述性标签/转述（`ID_CONFIRMED_TITLE_DIFFERS`，须 P3 语义审计）**；**或声称标识符未解析但标题+作者兜底找到同一作品（`WORK_FOUND_ID_UNVERIFIED`）** |

### L3 · Claim 语义支持性 `semantic_status`
| 值 | 含义 |
|---|---|
| `DIRECT` | 论文直接、明确支持该 claim |
| `PARTIAL` | 有条件支持，限定条件完整保留 |
| `INDIRECT` | 仅机制类比或间接支持 |
| `UNSUPPORTED` | 主题相关但不支持具体 claim，或虚构实验收益 |
| `CONTRADICTED` | 明确矛盾 |
| `UNASSESSED` | 未评估（单独处理，不计为 0，不参与事实准入） |

> L3 评分细则见 §10（D3，0–4 离散等级，不用平均分掩盖关键错误）。身份核验阶段（P2）L3 默认 `UNASSESSED`；claim 语义审计（P3）才填。

### L4 · 证据时效性 `freshness_status`
| 值 | 含义 |
|---|---|
| `FRESH` | 验证仍适用于当前引用及 claim 的内容版本 |
| `STALE` | 内容版本已变而验证未更新（见 §8 内容哈希绑定） |

### 派生：决策证据准入 `decision_eligible` (bool) + `reason_code`
- `decision_eligible = true` 当且仅当：`existence_status=VERIFIED` **且** `identity_status ∈ {EXACT, VARIANT}` **且** `freshness_status=FRESH` **且**（若该引用用于研究决策）`semantic_status ∈ {DIRECT, PARTIAL}`。
- 任一不满足 → `decision_eligible=false`，并记录机器可读 `reason_code`（如 `IDENTIFIER_POINTS_TO_DIFFERENT_WORK`、`SEMANTIC_UNASSESSED`、`EVIDENCE_STALE`、`BLOCKED`）。
- **示例**（arXiv ID 指向量子物理论文而 KB 描述为机器人 RL）：
  `existence_status=VERIFIED, identity_status=MISMATCH, semantic_status=UNASSESSED, decision_eligible=false, reason_code=IDENTIFIER_POINTS_TO_DIFFERENT_WORK`。这不是 NOT_FOUND——它是比查无更明确的错误。

---

## 3. 查询级状态（A4，与论文级聚合分离）

每次 registry 查询产出查询级状态，**先于**论文级聚合：

| 查询结果 | 查询级状态 |
|---|---|
| 返回合法且匹配的论文记录 | `HIT` |
| 返回合法响应，但无匹配记录 | `MISS` |
| HTTP 429 / 403 / 503 / 超时 | `BLOCKED` |
| HTTP 200 但响应是验证码/错误页面 | `BLOCKED` |
| 返回数据解析失败 | `BLOCKED` |
| Registry 不覆盖该类论文 | `NOT_APPLICABLE` |
| 查询参数或标识符格式错误 | `INVALID_QUERY` |

- arXiv API 有错误类型与 Atom 响应格式要求，**不能只凭 HTTP 状态码判断查询成功**；必须解析 Atom 并检查 `<entry>`/错误节点。
- 一次失败查询可更新 `checked_at`，**绝不能**刷新上次成功核验的 `verified_at`（§8）。

---

## 4. 身份匹配规则（A3，冻结）

字符串预处理：Unicode **NFKC** → **casefold** → 空白规范化 → 标点处理（保留字母数字与必要分隔）。

| 情况 | 裁决 |
|---|---|
| ID、规范化标题、作者、版本及发表信息一致 | `EXACT` |
| 大小写、标点、Unicode、作者缩写差异 | `VARIANT` |
| 预印本与正式发表标题不同，有权威关联证据 | `VARIANT` |
| 作者顺序随论文版本改变，有版本证据 | `VARIANT` |
| ID+标题+作者确认，仅 venue 或年份字段不同 | `VARIANT`（元数据级 `ID_MATCH_META_DIFF`；P5 修字段，不否定身份） |
| ID 确认、引文标题为注册标题词边界前缀（≥3 词）且作者信号一致 | `VARIANT`（缩写引用 `ID_MATCH_TITLE_PREFIX`） |
| ID 解析为标题与作者均不符的记录 | `MISMATCH`（实体级） |
| ID 确认 + 作者一致但标题字段为描述性标签/转述 | `AMBIGUOUS`（`ID_CONFIRMED_TITLE_DIFFERS`，须 P3 语义审计） |
| 声称 ID 未解析，但标题+作者兜底找到同一作品 | `AMBIGUOUS`（`WORK_FOUND_ID_UNVERIFIED`，P3/P5 修复标识符） |
| 仅标题相似，无法确认作者与标识符 | `AMBIGUOUS` |

**硬规则**：
- 模糊匹配**只用于发现候选论文**，不得直接用于最终确认。
- 即便标题相似度达 99%，也**不得**自动忽略作者或标识符冲突。
- 版本变化测试夹具：PolygMap（arXiv `2510.12346`，官方页面存在两个版本，作者顺序需按版本核对）。

**修订记录（r7-v1 → r7-v2，2026-12-09）**：依据 GPT 第 7 轮评审回复（A3 三态 + 身份匹配维度、「API 查无/ID 可疑 ≠ 论文不存在」、「元数据错误 ≠ 虚构」），K40 四条 arXiv ID 经 arXiv API 实证为真实论文。三处变更：① 元数据级年份/venue 字段错误由 MISMATCH 降为 VARIANT（身份已确认，字段交 P5 整改）；② 新增作者信号层——ID 确认 + 作者一致 + 标题为描述性标签 → AMBIGUOUS（P3 语义审计），不再实体级 MISMATCH；③ 声称 ID 未解析但标题+作者兜底找到同一作品 → AMBIGUOUS `WORK_FOUND_ID_UNVERIFIED`（作品存在、标识符声称已断），不再 MISMATCH `CITED_ID_UNRESOLVED`。实体级 MISMATCH 只保留「ID 解析为另一篇作品」的明确错误。负对照 NC01–NC12 按 §13 重跑（结果见 negative-control-report.json）。

---

## 5. NOT_FOUND 判定协议（A4）

论文级 `NOT_FOUND` 必须**全部**满足：
1. 标识符格式检查通过（非 `INVALID_QUERY`）；
2. 适用的权威数据源正常返回（无未解决 `BLOCKED`）；
3. 已完成精确 ID、标题、作者组合检索；
4. 对高风险条目完成官方页面 + Web 补救检索；
5. 不存在尚未解决的关键查询阻塞；
6. 全部检索范围与否定证据均已留档（证据缓存）。

**语义**：`NOT_FOUND` = 「在规定的检索范围和核验协议下未找到该论文」，**不是**「已证明这篇论文不存在」。

**禁止**：`API 查无记录 → NOT_FOUND → 删除`（§9 C）。

---

## 6. Registry 选择与优先级（A1）

原有四 registry 覆盖范围不同，**不得简单多数投票**；**不要求每篇被所有 registry 收录**；**不得把共享上游数据的聚合平台视为独立证据**。

| 数据源 | 定位 | 优先级（通用） | DuckBench（RL+机器人）调整 |
|---|---|---|---|
| arXiv API | 预印本身份核验 | P0 | P0 |
| arXiv 官方 abs 页面 | API 异常时直接核验 | P0 | P0 |
| PMLR / NeurIPS / OpenReview / IEEE / ACM | 正式发表信息 | P0 | **P0（提升）** |
| DataCite | arXiv DOI 等标识符 | P0 | P0 |
| Crossref | 正式出版 DOI 与元数据 | P0 | P0 |
| DBLP | 计算机科学会议及作者交叉核验 | P1 | **P1（提升）** |
| Semantic Scholar | 候选发现、身份交叉核验 | P1 | P1 |
| OpenAlex | 补充发现、引用关系 | P2 | P2 |
| PubMed | 生物医学相关论文 | 按领域启用 | **降权**（仅生物医学条目启用，如 K40 Riener PMID） |
| Web Search | 疑难引用补救性检索 | Fallback | Fallback |

- arXiv DOI 由 **DataCite** 注册；Crossref 提供 DOI 注册机构查询接口，**不**意味着其元数据接口覆盖全部 DOI。
- 正证据以权威标识符源（arXiv/Crossref/DataCite/官方论文集）为准；聚合平台缺录**不影响**权威正证据（NC10）。

---

## 7. 实体数 vs 出现次数（A5）

| 统计口径 | 含义 |
|---|---|
| `work_count` | 去重后的论文实体数（当前 = 46） |
| `citation_occurrence_count` | 引用出现次数（当前 = 47） |
| `claim_link_count` | 论文与具体论断的关联次数 |
| `verification_event_count` | 实际发生的核验事件数 |

**硬规则**：不得因为论文实体完成核验，就自动宣告所有引用该论文的实验笔记通过审计。每个引用出现位置 + 每个 claim 关联需独立核验记录。

---

## 8. 时效性与内容哈希绑定（B4）

`verified_at >= generated_at` 批准为第一层门禁，但**不得**作为唯一判据。采用内容哈希绑定实现**精准失效**而非全局失效：

```text
bibliographic_fresh =
    verified_citation_hash == current_citation_hash
    AND verified_at >= citation_revision_at
    AND evidence_integrity_pass
    AND freshness_policy_pass

semantic_fresh =
    reviewed_claim_hash == current_claim_hash
    AND reviewed_paper_version == cited_paper_version
    AND reviewed_evidence_hash == current_evidence_hash
    AND freshness_policy_pass
```

| 变更行为 | 论文身份核验 | Claim 核验 |
|---|---|---|
| 修改笔记排版 | 保留 | 保留 |
| 修改论文标题或作者 | 失效 | 暂停准入 |
| 修改 claim 内容 | 保留 | 失效 |
| 修改论文引用版本 | 重验相关字段 | 重验 |
| 论文撤回 | 保留历史身份 | 暂停准入、复审 |
| 证据文件哈希变化 | 失效 | 失效 |

**时间戳纪律**：
- `checked_at`：每次查询都更新（含失败）。
- `verified_at`：**仅在成功核验时**更新；失败查询绝不刷新。
- 所有时间戳由**执行程序**记录（RFC3339 UTC），**不得由 LLM 编造**。

---

## 9. 错误引用修复流程（C）

**不批准** `API 查无 → NOT_FOUND → 删除`。正确工作流：

```
冻结原始引用与上下文
  → 权威标识符精确查询
  → 是否匹配？
      是        → 身份核验 VERIFIED
      否/不明   → 官方网页 + Web 搜索补救检索
                 → 保留准确错误类型（MISMATCH / NOT_FOUND / BLOCKED / 找回原文）
  → 制定修复计划 / Claim 重新核验
  → 事务化提交 + Strict Lint
  （原引用、否定证据、修订链全程保留）
```

**四类修订关系**（`citation_revisions.relation_type`）：
| 关系 | 适用场景 |
|---|---|
| `corrected_to` | 同一论文的错误元数据修复 |
| `same_work_as` | 已确认的同一论文不同标识符 |
| `superseded_by` | 有明确替代关系的旧引用/旧记录 |
| `alternative_evidence_for` | 为同一研究问题找到新的候选证据 |

**硬规则**：
- `alternative_evidence_for` **不得**自动继承旧 claim 的验证状态（NC12）。
- 若找不到任何论文支撑原论断 → **撤销该论断的外部证据资格**，而非强行找一篇相关论文保留论断。
- 原始 KB 历史记录**不删除**；但不合格引用必须从 Agent 的有效研究证据检索路径中**隔离**（fail-closed）。

---

## 10. Claim 级语义审计（D，本轮最重要新增）

真实论文被错误解读，可能比虚构引用更难发现——因为它能通过常规身份核验。

### D1 五层论文证据审查
| 门禁 | 核验对象 | 问题 | 推进方式 |
|---|---|---|---|
| G1 EXISTENCE | 论文 | 论文是否存在？ | 文献审计 |
| G2 IDENTITY | 引用 | 引用的是不是这篇论文？ | 文献审计 |
| G3 ENTAILMENT | Claim | 论文是否支持这个论断？ | 文献审计 |
| G4 APPLICABILITY | 实验假设 | 结论能否迁移到 DuckBench？ | 文献审计 |
| G5 LOCAL_EVIDENCE | 本地实验 | 迁移后是否得实验证据支持？ | **必须本地实验，不得用论文替代** |

### D3 Claim 语义评分（0–4 离散，不用平均分掩盖关键错误）
| 分值 | 含义 | 准入范围 |
|---|---|---|
| 4 | 论文直接、明确支持该 claim | 文献事实 |
| 3 | 有条件支持，限定条件完整保留 | 限定事实 |
| 2 | 仅机制类比或间接支持 | 研究假设 |
| 1 | 主题相关，但不支持具体 claim | 背景资料 |
| 0 | 无关或明确矛盾 | 禁止作为证据 |

- `UNASSESSED` 单独处理：不计为 0，不参与事实准入。
- 凡涉及**定量收益、因果机制、算法优势、泛化能力、超参数选择**的 claim，必须绑定原文中的**章节、公式、图表或实验结果**（`locator`）。
- 对只能获得摘要的论文：可验证摘要明确表达的事实，**不得**据此确认正文中的具体数值、消融实验与理论条件。

### D2 适用性边界（以 K40 四篇 + 另两篇为例，仅初步、非裁决）
| 论文 | 可以启发 | 不得直接推导 |
|---|---|---|
| FastStair | 分阶段训练、速度专精、稳定性约束 | DuckBench 启动奖励必然提速 |
| Stair Geometry Conditioning | 几何条件化、航向感知 | 无几何观测策略一定能复现收益 |
| PolygMap | 感知地图、落脚点规划 | 纯本体感知 PPO 可直接获相同效果 |
| ReLoco | 行为条件化、运动与恢复统一建模 | DuckBench 特定跌倒惩罚权重最优 |
| To the Max | 非累加奖励目标的理论与学习 | PPO 奖励逐步取最大值即可提升竞速 |
| Agarwal 2021 | 小样本 RL 评估的不确定性、稳健统计 | best-12 指标天然无偏或具泛化保证 |

---

## 11. 证据缓存规范（verification_event）

每次核验事件写入 `kb/r7/verification-events.jsonl`，字段：

```yaml
verification_event:
  event_id: "<unique-id>"
  subject_id: "<citation-id>"          # = inventory key
  registry: <arxiv|crossref|datacite|dblp|s2|openalex|pubmed|official|web>
  endpoint: "<requested-url>"
  query_mode: <exact_identifier|title_author|fallback>
  checked_at: "<RFC3339 UTC>"          # 每次查询都写
  verified_at: null                    # 仅成功核验时填
  http_status: <int|null>
  query_status: <HIT|MISS|BLOCKED|NOT_APPLICABLE|INVALID_QUERY>
  existence_status: <VERIFIED|NOT_FOUND|BLOCKED>
  identity_status: <EXACT|VARIANT|MISMATCH|AMBIGUOUS>
  semantic_status: <UNASSESSED|...>    # P2 阶段默认 UNASSESSED
  evidence:
    raw_response_path: "<content-addressed-path under kb/r7/evidence/>"
    sha256: "<computed-sha256>"
    content_type: "<response-content-type>"
  verifier_version: "<git-commit>"
  matching_policy_version: "r7-v2"
  citation_revision_hash: "<sha256>"
  reason_code: "<machine-readable-reason>"
```

- 证据原始响应**内容寻址**存入 `kb/r7/evidence/<sha256>`；HTTP 响应、请求参数、返回正文、校验器版本必须可互相关联。
- 版权受限全文：不强行复制整篇；保存合法取得的文件、版本哈希、来源定位与必要证据片段。
- SQLite 最小增量（如落库）：`works` / `citation_occurrences` / `verification_events` / `claim_evidence` / `citation_revisions` 五类逻辑实体；已有对应表则扩展不新建。

---

## 12. 正式门禁（R7-G00 … R7-G09）

| Gate | 验收条件 | 失败处置 |
|---|---|---|
| R7-G00 范围冻结 | 46/46 原始引用建立清单、位置及哈希 | FAIL |
| R7-G01 核验覆盖 | 全部引用有明确状态，无静默跳过 | FAIL |
| R7-G02 证据完整 | 所有核验事件绑定可核查证据或错误日志 | FAIL |
| R7-G03 身份一致 | 所有有效引用不存在未处置 MISMATCH | FAIL |
| R7-G04 Fail-closed | BLOCKED、STALE 不进入有效证据检索 | FAIL |
| R7-G05 语义核验 | 所有涉及研究决策的有效 claims 完成审查 | FAIL |
| R7-G06 修订完整 | 错误引用保留原记录、修订理由及替代关系 | FAIL |
| R7-G07 依赖传播 | 错误证据关联的笔记、结论和决策已标记 | FAIL |
| R7-G08 幂等与完整性 | 固定缓存离线重放结果一致，无孤立记录 | FAIL |
| R7-G09 负对照 | 全部预注册的错误夹具被正确拦截 | FAIL |

**重要**：审计完成率 100% 不要求 VERIFIED 率 100%；真实 BLOCKED / NOT_FOUND 允许存在，但必须正确隔离。

---

## 13. 负对照测试（NC01 … NC12，P1 预验收必跑）

| ID | 人工注入情形 | 预期结果 |
|---|---|---|
| NC01 | 真实 ID + 错误标题 | `MISMATCH` |
| NC02 | 真实标题 + 错误 ID | `MISMATCH` 或未确认身份 |
| NC03 | API 返回 HTTP 429 | `BLOCKED` |
| NC04 | HTTP 200 + HTML 验证码 | `BLOCKED` |
| NC05 | 全部适用检索正常但无结果 | `NOT_FOUND` |
| NC06 | 真实论文 + 虚构实验收益 | `UNSUPPORTED` |
| NC07 | 修改 claim，不修改时间戳 | `STALE` |
| NC08 | 修改已缓存证据一个字节 | Integrity FAIL |
| NC09 | 论文撤回后仍存在于 Registry | 身份存在，决策准入禁止 |
| NC10 | PubMed 未收录真实 RL 论文 | 不影响权威正证据 |
| NC11 | 弃用关系形成循环 | Strict Lint FAIL |
| NC12 | 以真实相关论文替换错误引用，但未复核原 claim | 决策准入禁止 |

- r7-v2 注：NC02 的「标识符 MISS + 标题兜底 HIT」路径判 `AMBIGUOUS WORK_FOUND_ID_UNVERIFIED`（作品已找到、标识符未确认），仍属「未确认身份」；NC01（ID 解析成功 + 标题/作者均不符）仍为实体级 `MISMATCH`。
- 真实正对照：本轮查到的六条高风险论文（PolygMap 特殊编号、ReLoco DOI 待注册、Agarwal venue 错误）。
- 校验器接入真实 KB **之前**必须先通过全部负对照（确认错误不会被误判为 VERIFIED）。

---

## 14. 执行顺序（P0 … P6）与交付文件

| 阶段 | 内容 |
|---|---|
| **P0 冻结审计协议** | 固定引用清单、状态模型、身份规则、registry、证据缓存规范（本文 + citation-inventory.jsonl） |
| **P1 校验器预验收** | 运行正负对照，确认错误不被误判 VERIFIED，再接真实 KB |
| **P2 论文身份全量核对** | 精确标识符优先 → 官方网页补救 → 标题+作者兜底；全程保留原始响应 |
| **P3 Claim 语义审计** | 优先 K39、K40 及被训练计划/奖励设计/冻结裁决引用的论断 |
| **P4 影响分析与修复计划** | 建立错误引用→实验笔记/研究假设/历史决策依赖；**只生成修复计划，暂不改写权威记录** |
| **P5 事务化整改** | 审核修复计划后提交引用修订、状态更新、claim 重验，重生成受影响消费内容 |
| **P6 最终收口** | 严格 lint、固定缓存离线重放、哈希核验、全量对账、独立复审 |

交付文件：
```text
kb/r7/
├── R7-PROTOCOL.md            (本文)
├── citation-inventory.jsonl
├── verification-events.jsonl
├── claim-evidence-review.jsonl
├── dependency-impact-report.json
├── correction-plan.json
├── negative-control-report.json
├── R7-ACCEPTANCE.json
├── evidence/
└── SHA256SUMS
```

---

## 15. 红线（PROHIBITED）

1. **禁止**自动删除原始引用（PROHIBITED）；原引用、否定证据、修订链全程保留。
2. **禁止**自动替换论文并继承 claim 验证状态（PROHIBITED）；`alternative_evidence_for` 不继承。
3. **禁止**在 P4 之前自动应用整改方案。
4. **禁止**因引用出错而静默改写已运行实验的历史结果。
5. **禁止**用模糊匹配直接做最终身份确认。
6. **禁止**由 LLM 编造时间戳/证据哈希；一律执行程序记录。
7. 论文引用错误可改变实验的**理论依据**，但不自动改变已发生的**物理实验事实**；反之，实验结果真实存在也不能替错误的论文论断背书。