# PREREG · F5 P3 治理维护工时台账（2026-12-18，p3-v2）

> 设计依据：`docs/specs/2026-12-18-f1b-f5-final-design.md` §2 F5 P3（外部评审 APPROVE DESIGN；评审 provenance 见该文件 header）。
> 口径：**治理相关可观测会话活跃时间代理值（Governance-attributed Session Activity Proxy）**，不是人工工时，不是精确成本。
> 零训练、只读；不动 owner 状态目录。规则先冻结、后出数；v1 出数后按评审意见修订为 v2，修订内容见 RESULT。

## 1. 数据源（只读）

- `~/.omp/agent/sessions/**/*.jsonl`（**递归枚举**，含第三层嵌套子代理会话，如 `f4b-replica.jsonl`、`__advisor.jsonl`）；不按文件名日期预筛（会话文件可跨多日），逐条按消息时间戳过滤窗口。`transcripts.db` 覆盖止于 2026-11-27，不用。
- 源清单与逐文件 sha256 记录在 `hours-ledger.json` 的 `files`。
- 窗口：`--since 2026-11-27`（本地日），时区 `Asia/Shanghai`。

## 2. 冻结规则

### A. 活跃代理
1. 只计 `type=="message"` 且 `role in {user, assistant}`；时间戳取记录**顶层** `timestamp`；缺失/非法计入 `coverage` 并排除。
2. 同一会话相邻消息间隔 > 5 分钟断开；每个连通对 `[t_i, t_{i+1}]` 是一个带标签区间，标签取消息 i（user 消息继承回答它的 assistant 消息的类）。冻结 5 min，并报告 3/10 min 敏感性。
3. 全部区间按端点切原子段后扫描线并集，跨本地午夜切分；重叠会话不重复计时。
4. 原子段归类：单类 → 该类；治理 + 业务证据重叠（或单回合同时触碰治理与业务目标）→ `MIXED`；`UNKNOWN` 无路径证据，**不推翻**有证据的类；治理子类重叠按 修复 > 开发 > 维护 取先。因此分类之和恰等于并集总活跃。

### B. 归因（按 toolCall **目标**，不按写入内容，不按 cwd）
1. 目标字段：`read/write/lsp → path`；`edit → path` / `input` 的 `[path#TAG]`、`@@:open`、`*** Update File:` 头 / JSON `edit.file`；无头的续写 edit 继承本会话上一次 edit 的文件；`grep/glob → path,paths`；`bash → command`；`eval → code`。
2. 内容类字段（`content`、`old_string`、`new_string`、`text`、`memory`、`context`、`html`）一律不参与：写到 `/tmp` 的报告里出现 `kb/K87` 链接不算治理触碰。
3. 会话簿记工具（`todo`、`context_notes`、`ask`、`wait`、`learn`、`retain` 等）**中性**：既不算治理也不算业务；「edit scripts/kb + todo」是一次治理动作，不是 MIXED。
4. 治理标记：`scripts/kb/`、`scripts/rl/`、`sop-package/`、`papers/methodology*`、`kb/data/`、`kb/K*`、`AGENT_INSTRUCTIONS.md`。
5. 分类：同回合既有治理又有业务目标 → `MIXED`；只有业务目标 → `BUSINESS`；无目标证据（纯文本/仅簿记）→ `UNKNOWN`；治理回合的**意图字段**（`i`/`intent`）命中修复词（英文词边界，`prefix`/`fixture` 不触发）→ `GOV_FAULT_REPAIR`；write/edit 治理代码或规则面（`scripts/kb|rl`、`sop-package`、`papers/methodology`、`AGENT_INSTRUCTIONS.md`）或 bash 重定向/tee/`sed -i` 落到其上 → `GOV_DEVELOPMENT`；其它治理触碰（含写知识记录 `kb/K*`、`kb/data/*`）→ `GOV_MAINTENANCE`。

### C. 交叉校验（均**不是** A 的下界，均不对 A 作断言）
1. `model_busy_union`：assistant 消息 `[timestamp − message.duration, timestamp]` 取并集——无 gap-cap 的模型墙钟；并发调用取并集不求和；长调用在会话首条消息之前，对 A 不可见、对此可见。
2. `model_usage` 按 `purpose` 分解并列出后台 purpose；主回合覆盖率随 omp runtime 版本变化（旧版本主回合时长只记在 `message.duration`）。
3. `session_attributed_minutes`：并集前的逐类区间分钟（并发会话各计一次），给出每类的上侧界；并集 `by_category` 给出下侧界。

## 3. 断言与 NC 测试
- 断言：单日 ≤ 24 h；分类加总 ≤ 总活跃（用未取整值断言）。二者是必要条件，非充分。
- NC 测试 `scripts/kb/test_governance_hours.py`（17 例）：gap 断开与 3/10 敏感性、跨午夜本地时区、重叠并集、**嵌套会话文件**、缺时间戳/坏行披露、只按目标字段归因、簿记工具中性、治理/混合/业务划分、修复 vs 开发分类、content 含 bug/fix 不判修复、`prefix`/`fixture` 子串陷阱、edit `input` 头解析与续写继承、bash 重定向写治理代码、大文件流式、UNKNOWN 重叠不推翻治理、model-busy 并集不求和、model_usage 过滤。

## 4. 复算
```
python3.12 scripts/kb/governance_hours.py --out experiments/f5-cost-accounting-2026-12-18/p3/hours-ledger.json
python3.12 scripts/kb/test_governance_hours.py
```
历史重建标签 `BOUNDED_PROXY_ESTIMATE`；前向手工台账 `PROSPECTIVE_LEDGER_ACTIVE` 另存（本轮仅历史重建）。
