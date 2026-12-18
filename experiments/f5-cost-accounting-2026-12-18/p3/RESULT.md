# RESULT · F5 P3 治理维护工时台账（2026-12-18）

标签：**`BOUNDED_PROXY_ESTIMATE`**（历史重建；不是人工工时）。
口径：治理相关可观测会话活跃时间代理值（Governance-attributed Session Activity Proxy）。

## 出数（`hours-ledger.json`，`p3-v1`，5 min gap，Asia/Shanghai，since 2026-11-27）

| 量 | 值 |
|---|---|
| 扫描文件 | 456（报告 438） |
| user/assistant 消息 | 66,791 |
| 解析失败 / 缺时间戳 / 非法时间戳 | 0 / 0 / 0 |
| 并集活跃总分钟 | **17,295.248 min = 288.25 h** |
| 3 / 5 / 10 min 敏感性 | 14,452.552 / 17,295.248 / 19,804.392 min |
| GOV_DEVELOPMENT | 23.003 min |
| GOV_MAINTENANCE | 900.471 min |
| GOV_FAULT_REPAIR | 156.994 min |
| **纯治理下界**（三类之和） | **1,080.468 min = 18.01 h** |
| MIXED | 896.688 min |
| 治理上界（下界 + MIXED） | 1,977.156 min = 32.95 h |
| BUSINESS_OR_UNKNOWN | 15,318.091 min |
| A′ `model_usage` 非后台交叉校验 | 84.406 min（该语料 `model_usage` 主要是 utility/background，不是完整活动界） |
| 诊断：assistant `message.duration` 总和 | 26,034.47 min（未并集，重叠加总；不可与并集值直接比较） |

## 断言

- 单日 ≤ 24 h：通过（所有日 `assertion_le_24h=true`，最高 2026-12-08 1236.4 min）。
- 分类加总 = 总活跃（19.0 误差内为 0）：通过；`violations: []`。
- NC 测试：`python3.12 scripts/kb/test_governance_hours.py` 8/8 通过（gap 断开与 3/10 敏感性、跨午夜本地时区、重叠并集、缺时间戳/坏行披露、GOV/MIXED/BUSINESS 划分、故障修复 vs 开发分类、大文件流式、model_usage 过滤）。

## 诚实边界

- 这是 agent 会话墙钟活跃代理，不是人工工时/成本；gap-cap 会让上限随阈值变化（3→10 min 差 +37%）。
- 治理归因按下界（纯治理）与上界（含 MIXED）并列；MIXED 不硬拆。
- 前向手工台账（`PROSPECTIVE_LEDGER_ACTIVE`）尚未开始，需另立台账文件。
- P2 单次决策开销 vs P3 体系维护开销不得重复计入。
