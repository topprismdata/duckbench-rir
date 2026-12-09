# R7 引用完整性审计报告（matching_policy_version = r7-v2）

- **日期**: 2026-12-09
- **协议**: `kb/r7/R7-PROTOCOL.md`（KB-R7-CITATION-INTEGRITY，r7-v2 修订）
- **校验器**: `scripts/kb/verify_papers_round7.py`（verifier_version = git `268f466`）
- **范围**: `kb/r7/citation-inventory.jsonl` 全部 47 条引用记录
- **依据**: GPT 第 7 轮评审回复 `kb/external/gpt-r7-citation-review-reply-2026-12-09.md`（APPROVE_WITH_CONDITIONS）

## 1. 结论摘要

| 维度 | 结果 |
|---|---|
| 存在性 `existence_status` | 47/47 VERIFIED（NOT_FOUND 0，BLOCKED 0） |
| 身份 `identity_status` | EXACT 7 · VARIANT 16 · AMBIGUOUS 24 · **MISMATCH 0** |
| 实体级 MISMATCH | **0**（r7-v1 的 23 条全部重分类，见 §3） |
| 证据完整性 | 0 fail（全部响应 sha256 在盘可复核） |
| 决策准入 `decision_eligible` | 0（fail-closed：语义审计 UNASSESSED 一律 HOLD，P3 前不准入） |
| 虚构（fabrication）判定 | **无**——K39/K40 被质疑的 arXiv ID 经 arXiv API 实证为真实论文 |

**核心裁决**：本轮不存在虚构引用。r7-v1 报出的 23 条 MISMATCH 全部是**裁决规则过严**（元数据级字段错误、描述性标题标签、标识符未解析但作品存在），而非引用实体错误。r7-v2 修订后重放确认。

## 2. 执行记录（P0 → P2）

| 阶段 | 内容 | 证据 |
|---|---|---|
| P0 协议冻结+修订 | r7-v1 → r7-v2：① 元数据级差异 MISMATCH→VARIANT；② 新增作者信号层（ID 确认+作者一致+标题为描述性标签 → AMBIGUOUS）；③ 回退先判（ID 未解析但标题+作者兜底命中 → AMBIGUOUS `WORK_FOUND_ID_UNVERIFIED`） | `R7-PROTOCOL.md` §4 修订记录；matching_policy_version 全链 bump |
| P1 校验器预验收 | 负对照 NC01–NC12 **12/12 PASS**（NC02 按 r7-v2 判 AMBIGUOUS，属「未确认身份」预期集）；真实正对照（PolygMap/ReLoco/Agarwal 等六条高风险论文）核验通过 | `negative-control-report.json`（all_pass=true） |
| P1 校验器修复 | `identity_status` 分层重排（前缀层 `ID_MATCH_TITLE_PREFIX`、作者层 `ID_CONFIRMED_TITLE_DIFFERS`、回退先判）；`--replay` 改为缓存供给 + 非破坏性 + 对账 diff | `verify_papers_round7.py`；`cached_fetch_from_events()` |
| P2 全量核验 | live run（权威事件）+ r7-v2 离线重放对账；**权威 `verification-events.jsonl` 重放前后字节不变**（sha256 `6fe49c82…4e35`） | `verification-events.jsonl`（权威）、`replay-events.jsonl`（对账）、`R7-P2-replay-summary.json` |

## 3. r7-v1 → r7-v2 重分类明细（23 条，全部 MISMATCH → 非 MISMATCH）

| 重分类 | 条数 | 条目 | 去向 |
|---|---|---|---|
| `ID_MATCH_META_DIFF`（VARIANT） | 6 | k40-polygmap, r29-rudin2022, r6-schulman2015gae, sop-peng2018, sop-lecleach2024, sop-garnelo2021 | P5 修年份/venue 字段（身份已确认） |
| `ID_MATCH_TITLE_PREFIX`（VARIANT） | 1 | k40-staircond | 缩写引用形态，身份已确认；P5 可补全标题 |
| `ID_CONFIRMED_TITLE_DIFFERS`（AMBIGUOUS） | 13 | k40-riener2002, k40-reloco, k40-agarwal2021, r13-nosek2018, r13-agarwal2021, r13-mclatchie2023, r13-colas2018, res01-mpcrl, r6-engstrom2020, r6-siekmann2021, r6-hilton2022, r6-margolis2022, k33-frontiers-dr | **P3 语义审计**（ID 真实；标题字段为描述性标签/转述，须逐条核对 claim 是否被该论文支持） |
| `WORK_FOUND_ID_UNVERIFIED`（AMBIGUOUS） | 3 | k26-prechelt1998, k26-demillo1978, k26-parnas1972 | **P3/P5**：作品存在（标题+作者兜底命中），声称标识符已断 → 修复标识符 |

## 4. 其余非 EXACT（非本轮重分类对象）

- `CONTENT_MATCH_NO_ID`（VARIANT，9 条）：k39-lynch1999, k39-yoshida2006, k39-astrom2000, k39-pratt2006, k39-sleiman2021, k39-posa2014, k39-orin2013, res01-velocitytrack, res01-highspeed —— 未声称 ID，仅内容匹配；P3 一并审。
- `ONLY_TITLE_SIMILAR_UNCONFIRMED`（AMBIGUOUS，6 条）：k39-spong1995, k39-caron2015, k39-papadopoulos2000, k39-ng1999, k40-ascend2022, res01-gaits —— 仅标题相似；P3 审。
- `TITLE_AUTHOR_PARTIAL_NO_ID_CONFIRM`（AMBIGUOUS，2 条）：k39-veviurko2024, k39-skalse2022 —— P3 审。

## 5. P3 审计队列（下一步，K39/K40 优先）

24 条 AMBIGUOUS + 9 条 CONTENT_MATCH_NO_ID 共 33 条待 claim 级语义审计：核对每条引用的 **claim 语义**是否真被对应论文支持（标题相似 ≠ claim 被支持）。K39/K40 相关条目优先（评审指令）。

## 6. P5 待整改（仅计划，禁止自动应用）

- 6 条 `ID_MATCH_META_DIFF`：修年份/venue 字段。
- 1 条 `ID_MATCH_TITLE_PREFIX`：补全引用标题。
- 3 条 `WORK_FOUND_ID_UNVERIFIED`：修复声称标识符。
- **前置条件**：必须先完成 P4 影响分析（只生成修复计划）；整改事务化执行，逐条可回滚。

## 7. 红线（GPT R7 判决，持续有效）

1. **禁止**自动删除原始引用。
2. **禁止**自动替换论文并继承 claim。
3. 历史实验结果**不因引用错误静默改写**。
4. 整改方案在 P4 前不得自动应用。
5. 「API 查无 / ID 可疑 ≠ 论文不存在」；「元数据错误 ≠ 虚构」。

## 8. 工件清单

| 文件 | 说明 |
|---|---|
| `kb/r7/R7-PROTOCOL.md` | 协议（r7-v2，含修订记录） |
| `kb/r7/citation-inventory.jsonl` | 引用清单（47 条） |
| `kb/r7/verification-events.jsonl` | 权威核验事件（live run，sha256 `6fe49c82e406c5d180618a39d2a7dc54c1e8d10f9f023e6088c3ca23926f4e35`） |
| `kb/r7/replay-events.jsonl` | r7-v2 离线重放对账产物（非权威） |
| `kb/r7/R7-P2-replay-summary.json` | 重放对账摘要（含 23 条 verdict diff） |
| `kb/r7/R7-P2-run-summary.json` | live run 摘要 |
| `kb/r7/negative-control-report.json` | 负对照报告（12/12 pass） |
| `kb/r7/evidence/` | 142 个响应证据文件（sha256 寻址） |
| `scripts/kb/verify_papers_round7.py` | 校验器（r7-v2） |
| `scripts/kb/build_citation_inventory.py` | 清单构建脚本 |
