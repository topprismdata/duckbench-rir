# PREREG · F5 P3 治理维护工时台账（2026-12-18）

> 设计依据：`docs/specs/2026-12-18-f1b-f5-final-design.md` §2 F5 P3（GPT APPROVE DESIGN）。
> 口径：**治理相关可观测会话活跃时间代理值（Governance-attributed Session Activity Proxy）**，不是人工工时，不是精确成本。
> 零训练、只读；不动 owner 状态目录。

## 1. 数据源（只读）

- `~/.omp/agent/sessions/**/*.jsonl`（**递归**，981 文件，含嵌套子代理会话目录如 `f4b-replica.jsonl`、`__advisor.jsonl`）；`transcripts.db` 覆盖止于 2026-11-27，不用。
- 源清单与逐文件 sha256 记录在 `hours-ledger.json` 的 `files`（722 个在窗口内/有消息或 usage 的文件）。
- 窗口：`--since 2026-11-27`（含），时区 `Asia/Shanghai`，分日按本地日。

## 2. 冻结规则

1. 只计 `type=="message"` 且 `role in {user, assistant}`；时间戳取记录**顶层** `timestamp`（ISO-8601），缺失/非法计入 coverage 并排除。
2. 同一会话相邻消息间隔 > 5 分钟断开；活跃区间 = 会话内相邻间隔 ≤ 5 分钟的时间段。冻结 5 min，并报告 3/10 min 敏感性。
3. 跨午夜按本地日切分；全局区间取并集（扫描线），不重复计时。
4. 归因按 assistant 消息的 `toolCall` 参数文本触碰治理路径（不按 cwd）：`scripts/kb/`、`scripts/rl/`、`sop-package/`、`papers/methodology*`、`kb/data/`、`kb/K*`、`AGENT_INSTRUCTIONS.md`。
5. 分类：修复关键词只扫 toolCall 的 **意图/路径/命令字段**（`i`/`intent`/`command`/`path`/`input`/`file`/`files`），**不扫 content/code 正文**（正文里出现 bug/fix 不算修复活动）；英文词用词边界正则（`\b(fix|bug|debug|...)\b`）防 `prefix`/`suffix` 误命中。含修复关键词 → `GOV_FAULT_REPAIR`；write/edit `scripts/kb|rl` → `GOV_DEVELOPMENT`；其它治理触碰 → `GOV_MAINTENANCE`；同一消息既有治理又有非治理工具调用 → `MIXED`；区间叠加不同类 → `MIXED`；无治理触碰 → `BUSINESS_OR_UNKNOWN`。
   - sanity check（12-01 主会话）：439 次 edit + 196 次 write 触碰治理路径，其中 239 次分类 `GOV_DEVELOPMENT`、85 次 `GOV_FAULT_REPAIR`、65 次 `GOV_MAINTENANCE`、11 次 `MIXED`；该文件单独跑 `GOV_DEVELOPMENT=37.8 min`。全库纯治理下界被并发会话吸收进 MIXED（见 RESULT）。
6. 断言：单日 ≤ 24 h；分类加总 ≤ 总活跃。二者是必要条件，非充分；NC 测试覆盖跨日、重叠会话、大文件、时间戳缺失、混合类。
7. 交叉校验（A′）：`model_usage` 记录按 `purpose` 排除后台（title/memory/job-widget/job-caption/composer-prediction/recap/image-question/skill-description/web-search/auto-graph/auto-thinking/compaction:*/discarded-turn/find）后累加 `duration`；另报 assistant `message.duration` 总和诊断（未取并集，不可与并集值直接比）。
8. 历史重建标签 `BOUNDED_PROXY_ESTIMATE`；前向手工台账 `PROSPECTIVE_LEDGER_ACTIVE` 另存（本轮仅建历史重建）。

## 3. 复算

```
python3.12 scripts/kb/governance_hours.py --out experiments/f5-cost-accounting-2026-12-18/p3/hours-ledger.json
python3.12 scripts/kb/test_governance_hours.py
```
