# RESULT · F5 P3 治理维护工时台账（2026-12-18，p3-v2）

标签：**`BOUNDED_PROXY_ESTIMATE`**（历史重建；不是人工工时）。
口径：治理相关可观测会话活跃时间代理值（Governance-attributed Session Activity Proxy）。规则见 `PREREG.md`。

## 出数（`hours-ledger.json`；5 min gap，Asia/Shanghai，since 2026-11-27，22 个本地日）

| 量 | 值 |
|---|---|
| 扫描文件 | 983（递归，含嵌套子代理会话；报告 969） |
| user/assistant 消息 | 176,860 |
| 解析失败 / 缺时间戳 / 非法时间戳 | 0 / 0 / 0 |
| 并集活跃总分钟 | **18,004.499 min = 300.07 h** |
| 3 / 5 / 10 min 敏感性 | 15,490.417 / 18,004.499 / 20,302.100 min |
| GOV_DEVELOPMENT | 42.014 min |
| GOV_MAINTENANCE | 965.907 min |
| GOV_FAULT_REPAIR | 36.827 min |
| **纯治理下界**（三类之和） | **1,044.748 min = 17.41 h** |
| MIXED（治理 + 业务证据共享墙钟） | 1,173.434 min |
| **治理上界**（下界 + MIXED） | **2,218.182 min = 36.97 h** |
| BUSINESS | 13,421.391 min |
| UNKNOWN（无路径证据） | 2,364.925 min |

逐类区间带（下侧 = 并集；上侧 = 并集前逐会话归因，并发各计一次）：

| 类 | 并集（下侧） | 逐会话归因（上侧） |
|---|---|---|
| GOV_DEVELOPMENT | 42.014 | 84.748 |
| GOV_MAINTENANCE | 965.907 | 2,116.478 |
| GOV_FAULT_REPAIR | 36.827 | 69.699 |
| MIXED | 1,173.434 | 503.724 |

交叉校验（均不是 A 的下界，不对 A 作断言）：`model_busy_union` = 23,908.084 min（144,797 次带 duration 的 assistant 调用取并集）；`model_usage` 非后台 = 84.406 min（仅 `completion`；主回合覆盖率随 runtime 版本变化）。

## 断言与测试

- 单日 ≤ 24 h：通过（最高 2026-12-08 1,282.867 min）。
- 分类加总 ≤ 总活跃（未取整值断言）：通过；`violations: []`。
- NC 测试：`python3.12 scripts/kb/test_governance_hours.py` 17/17 通过。

## v1 → v2 修订记录（评审后）

1. 源枚举从 `*/*.jsonl`（456 文件）改为 `**/*.jsonl`（983 文件），补上第三层嵌套子代理会话。
2. 修复词不再对整段序列化参数做子串匹配：只扫意图字段并加英文词边界，`content`/`old_string`/`new_string` 正文一律不参与；v1 中 `prefix`/`fixture`/正文里的 bug 会把开发误判成修复。
3. 治理触碰只看 toolCall 的**目标字段**；v1 对整段参数匹配，把「写一份提到 `kb/K87` 的 `/tmp` 报告」记成了治理。
4. 簿记工具（todo/context_notes/ask/wait…）改为中性；v1 把它们算作非治理，使「治理编辑 + todo」整回合落成 MIXED，吞掉开发时间。
5. 扫描线并集补了嵌套会话 NC 用例，暴露并修复了一个事件符号错误（会留下空类原子段）；17 例测试覆盖。
6. 归类语义定稿：`MIXED` 只表示治理 + **业务**证据重叠；`UNKNOWN` 无证据，不推翻治理。
7. 交叉校验不再称「下界」：`model_usage` 在旧 runtime 下不含主回合；assistant `duration` 求和会重复叠加并发调用，改为取区间并集 `model_busy_union`。

## sanity check（12-01 主会话单独跑）

该会话 635 次 write/edit 触碰治理路径，分类为 236 次 `GOV_DEVELOPMENT`、144 次 `GOV_FAULT_REPAIR`、其余维护/混合；单文件 `GOV_DEVELOPMENT = 42.2 min`，与全库并集值 42.014 min 一致——开发时间不再被并集或 MIXED 吸收。

## 诚实边界

- agent 会话墙钟活跃代理，不是人工工时/成本；阈值从 3 到 10 min 总量变化约 +31%。
- 纯治理下界与上界并列报告，MIXED 不硬拆；逐类区间带的上侧含并发重复计数。
- 归因依赖工具参数形态；bash heredoc 内写治理代码、无路径且无前序 edit 的续写无法识别，会低估开发类。
- 前向手工台账（`PROSPECTIVE_LEDGER_ACTIVE`）尚未开始；P2 单次决策开销与 P3 体系维护开销不得重复计入。
