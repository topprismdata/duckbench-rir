# K137 — 治理修复四项 backlog 执行（两账合并 / 跨分支 cap 统一 / K57 追记 / kb 分叉评估，2026-12-26）

**触发**：K135 §4 的 owner 批准 backlog（合并两账、统一 cap 语义、K57 追记、kb 分叉合并评估）。
**本件取代**：K135 §4 的「登记未执行」状态、K135 §1/§5 的 union 数字（快照后新增 P1 运行 + reap）。

## 1. B1 — 两账合并为单一权威台账

- 合并键 `(start, kind, label, seconds, run)`；262 个共享键逐行字节一致（0 冲突）。
- `|A| = 329`（main 合并前）+ `|B| = 515`（worktree，含 reap 后的第 3 次 P1 运行）− `|A∩B| = 262`
  = **582 唯一行**（main-only 67、worktree-only 253）。
- 产物：`duck-rl/budget-ledger.jsonl`，按 `start` 升序，**两侧字节相同**，sha256
  `e1709a908e91e78f50ac6aa35a8c47a13fa2509ca12f8cacbe60dbdd4f50e01a`。
- 合并后口径：raw 求和 **8,416.00 min**；同标签区间并集 **8,409.37 min**（官方口径）。
- 相对 K135 快照 8,260.45 的增量 **148.92 min** 来自 5 行：
  `p1-smoke` 139.0 s、`wheel-p1-push` 3,624.0 s、`wheel-p1-gate` 30.0 s、
  `wheel-p1-push` 3,621.7 s、`wheel-p1-push` 1,520.2 s（`last heartbeat`）。

### 1.1 重复发射事件（如实披露）

- P1 已于 14:49 双门 FAIL（K136），但 worktree 遗留 `launchctl` 任务 `wheel-p1-train`
  （`launchctl submit` + KeepAlive）在 15:47 启动第 3 次同一训练。已 `launchctl bootout`
  （确认列表无此服务、进程 13178 退出），并用 kit 自身语义 `duck_rl.budget.reap()`
  将 `run=13178-1798271223736` 按 last heartbeat 记入台账（1,520.2 s）。
- 合并后 **8,409.37 > 8,400 cap，超 9.37 min**。未擅自提额（R12）；R11 现拒绝任何新训练段
  （headroom 负，new_minutes > 0 即报错）。下一次提额必须 owner 决策 + DEC 记录。

## 2. B2 — 跨分支统一 cap 语义

- `duck-rl/budget.json` 在 main 与 worktree **字节相同**（sha256 `9cea48fe4d320a0fc60444835f84940bde723cbbea52b8fe62888f7fa1df6926`），
  `limit_minutes: 8400.0`，`authority` 指向 `DEC:P1-budget-raise-8400`，带合并快照。
- 两份 KB 各登记 owner 决策 `DEC:P1-budget-raise-8400`（`decided_by: user`，`limit_minutes: 8400`；
  worktree 侧带 `scheme: graph-decisions/v1` 以通过该分支 validate 的决策方案门禁）。
- **补回 worktree 丢失的 R11/R12**：worktree 的 `scripts/rl/validate_budget.py` 在分支改写时
  丢失了 main（`540038e4`，11-29）的 `ledger_spend / authorized_cap_minutes / check_cumulative_budget`
  与 `--status`。本次将其合回 worktree（保留该分支 R8-P 与 pilot gate），并补上
  `sop-package/rules/R11-cumulative-budget.yaml`、`R12-cap-authority.yaml`。
  `test_budget_gates.py` 在 worktree 增加 R11/R12 变异体（共 10 个：8 原 + 2 新），并新增
  fixture `fixtures/budget_cap_9000.json`（3100 已低于现 owner 上限 8400，旧 fixture 失去变异效力）。
- 规则：**cap 变更只走 owner 决策 + DEC 登记**（R12 读取最高 owner `limit_minutes`；json 仅是副本）。
  分支不得再持有各自 cap 副本（本次后两侧同字节）。

## 3. B3 — K57 追记

- 写在 **main** 分支的新文件 `kb/K57-ADDENDUM-1-2026-12-26.md`（K57 原文件字节不动，
  其 3 个 sha 锚 `9802017e…` 保持可复算）：记录 2050→6000→**8400** 谱系与 `DEC:P1-budget-raise-8400`；
  记录 `df0bf802`（2026-12-04）把 worktree `budget.json` 悄悄改为 `limit_minutes: null`
  的 null-cap 事件（前身 `6682f16a` 的 3100 无 owner 背书，owner 11-29 实批 2050）。

## 4. B4 — kb/ 分叉合并评估（仅评估，不执行合并）

### 4.1 数据层（实体/关系计数，2026-12-26 实测）

| 文件 | main | wt | 同 id 同字节 | 同 id 不同 | 仅 main | 仅 wt |
|---|---:|---:|---:|---:|---:|---:|
| knowledge.jsonl | 341 | 849 | 220 | 81 | 40 | 548 |
| evaluations.jsonl | 95 | 133 | 74 | 12 | 9 | 47 |
| experiments.jsonl | 20 | 35 | 13 | 7 | 0 | 15 |
| assets.jsonl | 8 | 8 | 6 | 2 | 0 | 0 |
| domain.jsonl | 30 | 30 | 29 | 1 | 0 | 0 |
| learning.jsonl | 21 | 21 | 21 | 0 | 0 | 0 |
| relations.jsonl | 449 | 1,065 | 107 | — | 342 | 958 |

（差异总数用集合口径：knowledge 共 301 个同 id，220 同字节 / 81 不同字节。）

### 4.2 文档与脚本

- K 文档：main 60 个 `.md`、wt 134 个；共同 56 个（53 同字节，3 不同：`K33-robot-simulation-knowledge-system.md`、`PLAN.md`、`README.md`）。
  main 独有 4 个：`K09-gentle-30min-no-gain.md`、`K56-official-receipts-2026-12-26.md`、`K57-budget-cap-6000-2026-12-26.md`、`K58-audit-protocol.md`（本轮另加 `K57-ADDENDUM-1`）；
  wt 独有 78 个（K101–K136 新战役文档等）。**K 编号碰撞 45 个**（如 main K57 预算 vs wt K57 saucer；main K58 审计协议 vs wt K58 lever map；main K09 gentle vs wt K09 wheel gentle）——
  合并前必须消歧编号（main 的 4 个文档需重编号或挂别名）。
- `scripts/kb`：main 独有 6 个（`audit.py`、`belief.py`、`freshness_check.py`、`lit_audit.py`、`fragmentation_prefilter.py`、`test_audit_gates.py`）；wt 独有约 70 个（`decide.py`、`approval.py`、`eligibility.py`、`factlayer.py`、`reasoning_rules.py`、`brief.py`、`settle.py` 及历史 register_* 脚本）。
  共同脚本 7 个字节不同：`build.py`、`growth.py`、`query.py`、`refresh_refs.py`、`test_gates.py`、`validate.py`、`verify_citations.py`（wt 版有 worktree-aware path、legacy decision registry、streaming factlayer；main 版有 R5-beta rank-1 attempt 检查等）。
- ontology：wt 多 `Settlement` 类型 + `SETTLES/PRODUCED/RECORDED_NEGATIVE` 关系（main 无）。
- `kb/decision-policy/`（wt 独有，legacy.json 冻结 bip 决策 + registry.jsonl）。
- main 独有 `kb/used/generated` 线：`audit-report.json`、`lit-audit-report.json`、`belief.json`、`fragmentation_candidates.json`、`audit-history.jsonl`；wt `generated/` 只有 GRAPH.md/GROWTH.md/graph.sqlite。
- 同 id 81 条 knowledge 记录字节不同的原因未逐条归因（多为两分支各自 append 后 main 重写/新增 ref 的差异；需按 id 对账）。

### 4.3 结论与建议

- **不适合直接 git merge 这两个文件**：JSONL 按行合并在同 id 改写的 81+12+7+2+1 条上会冲突，且 K 编号 45 组碰撞会让读者误引。
- 建议路径（未执行，待 owner 决定顺序）：
  1. 先做**编号消歧**（main 的 K56/K57/K58/K09 与 K57-ADDENDUM 重命名或加前缀 `MAIN-`），保住两边全部 K 文档；
  2. 以 **wt 的 data 层为一侧、main 的 audit/belief 工具为另一侧**做一次性对账合并脚本：
     同 id 记录保留两边各自 `source_refs` 并集 + `data` 以时间较新（recorded_at/refresh_note）为准并记录 diff 清单；
     main-only 的 40 条（audit D7/D8 新 LIT 等）与 wt-only 的 548 条（graph-decisions 战役）都保留；
     relations 集合并 + 去重；补上 main 的 `belief.py` 需要的字段与 `audit.py` 的 README 计数；
  3. 合并后重跑双侧门禁：main `validate.py` / `audit.py` / `freshness_check.py` / `test_audit_gates.py`，
     wt `validate.py` / `test_gates.py` / `test_decide.py` / `test_budget_gates.py`，
     并重生成 `GRAPH.md`/`graph.sqlite`/`belief.json`/`audit-report.json`；
  4. 达成一致前，**两分支各自保持门禁绿**（main validate 0 errors；wt 基线 20 errors 已知债务），
     禁止再做自动化的跨分支 kb 合并。

## 5. 复算命令

```bash
# 合并后台账核对（两侧同 sha）
sha256sum /Users/guohongbin/1-Projects/duckbench-rir/duck-rl/budget-ledger.jsonl \
          /Users/guohongbin/.omp/wt/graph-decisions-duckbench-rir-e09-launch/duck-rl/budget-ledger.jsonl
wc -l /Users/guohongbin/1-Projects/duckbench-rir/duck-rl/budget-ledger.jsonl   # 582
python3 scripts/rl/validate_budget.py --status  # 主分支：ledger 8409.37 min, cap 8400, headroom -9.37
python3 scripts/rl/test_budget_gates.py        # 10/10 变异体 + R8-P 正控
```
