# RESULT · F5 P3 治理维护工时台账（2026-12-18）

标签：**`BOUNDED_PROXY_ESTIMATE`**（历史重建；不是人工工时）。
口径：治理相关可观测会话活跃时间代理值（Governance-attributed Session Activity Proxy）。

## 出数（`hours-ledger.json`，`p3-v1`，5 min gap，Asia/Shanghai，since 2026-11-27）

| 量 | 值 |
|---|---|
| 扫描文件 | 981（递归，含嵌套子代理会话；报告 722） |
| user/assistant 消息 | 176,689 |
| 解析失败 / 缺时间戳 / 非法时间戳 | 0 / 0 / 0 |
| 并集活跃总分钟 | **17,974.594 min = 299.58 h** |
| 3 / 5 / 10 min 敏感性 | 15,460.512 / 17,974.594 / 20,272.195 min |
| GOV_DEVELOPMENT | 8.363 min |
| GOV_MAINTENANCE | 487.550 min |
| GOV_FAULT_REPAIR | 36.293 min |
| **纯治理下界**（三类之和） | **532.206 min = 8.87 h** |
| MIXED | 1,916.871 min |
| 治理上界（下界 + MIXED） | 2,449.077 min = 40.82 h |
| BUSINESS_OR_UNKNOWN | 15,525.517 min |
| A′ `model_usage` 非后台交叉校验 | 701.206 min（该语料 `model_usage` 主要是 utility/background，不是完整活动界） |
| 诊断：assistant `message.duration` 总和 | 38,421.745 min（111,029 次调用，未并集，重叠加总；不可与并集值直接比较） |

## 分类修正记录（2026-12-18 评审后）

- 初版两处缺陷已修：① 源 glob 从 `*/*.jsonl`（456 文件）改为 `**/*.jsonl`（981 文件，补上嵌套子代理会话）；② 修复关键词从「整段序列化 args 子串匹配」改为「只扫意图/路径/命令字段 + 英文词边界正则」，content 正文不再参与分类。
- sanity check：12-01 主会话单独跑 `GOV_DEVELOPMENT=37.8 min`（239 次 dev write/edit），证明分类机制不再把开发误判成修复；全库纯治理下界（8.87 h）低于单文件值，是因为并发会话（子代理/其它长会话）的重叠时间按设计归入 MIXED，不硬拆。

## 断言

- 单日 ≤ 24 h：通过（所有日 `assertion_le_24h=true`，最高 2026-12-08 1282.9 min）。
- 分类加总 ≤ 总活跃：通过（未取整值断言，无舍入伪违规）；`violations: []`。
- NC 测试：`python3.12 scripts/kb/test_governance_hours.py` 10/10 通过（新增 2 个分类回归：content 含 bug/fix 的 dev write 不得判修复；修复意图的 dev path 编辑须判修复）（gap 断开与 3/10 敏感性、跨午夜本地时区、重叠并集、缺时间戳/坏行披露、GOV/MIXED/BUSINESS 划分、故障修复 vs 开发分类、大文件流式、model_usage 过滤）。

## 诚实边界

- 这是 agent 会话墙钟活跃代理，不是人工工时/成本；gap-cap 会让上限随阈值变化（3→10 min 差 +37%）。
- 治理归因按下界（纯治理）与上界（含 MIXED）并列；MIXED 不硬拆。
- 前向手工台账（`PROSPECTIVE_LEDGER_ACTIVE`）尚未开始，需另立台账文件。
- P2 单次决策开销 vs P3 体系维护开销不得重复计入。
