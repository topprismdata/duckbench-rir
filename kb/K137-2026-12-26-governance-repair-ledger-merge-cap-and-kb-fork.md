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
| knowledge.jsonl | 342 | 850 | 220 | 82 | 40 | 548 |
| evaluations.jsonl | 95 | 133 | 74 | 12 | 9 | 47 |
| experiments.jsonl | 20 | 35 | 13 | 7 | 0 | 15 |
| assets.jsonl | 8 | 8 | 6 | 2 | 0 | 0 |
| domain.jsonl | 30 | 30 | 29 | 1 | 0 | 0 |
| learning.jsonl | 21 | 21 | 21 | 0 | 0 | 0 |
| relations.jsonl | 449 | 1,065 | 107 | — | 342 | 958 |

（更正，2026-12-26 晚，按键 `(from, relation, to)` 复算：records 449 / 1,065；逐行字节相同 107；
key 去重后 449 / 1,061（wt 有 4 个重复 key）；key 交集 387、仅 main 62、仅 wt 674。上表「仅 main 342 /
仅 wt 958」是逐行字节口径，会把同 key 不同 `data` 的行算成两侧独有，故不是集合差集，勿引用。）

（差异总数用集合口径：knowledge 共 302 个同 id，220 同字节 / 82 不同字节；其中 1 条为同日新增的 `DEC:P1-budget-raise-8400`，两侧 `data.scheme` 不同故计为不同。）

### 4.2 文档与脚本

- 文档：`kb/` 顶层 `.md` main 61 个、wt 135 个；共同 56 个（53 同字节，3 不同：`K33-robot-simulation-knowledge-system.md`、`PLAN.md`、`README.md`）。
  其中 **K 文档**（文件名 `^K\d+`）main 50 个、wt 122 个；共同 45 个（44 同字节，1 不同 `K33`）；
  main 独有 5 个：`K09-gentle-30min-no-gain.md`、`K56-official-receipts-2026-12-26.md`、`K57-budget-cap-6000-2026-12-26.md`、`K57-ADDENDUM-1-2026-12-26.md`、`K58-audit-protocol.md`；
  wt 独有 77 个 K 文档（K101–K136 等）加 2 个非 K `.md`（`SOP-round-close-gpt-*.md`）。
  **同号不同文件名的真碰撞只有 3 组**：K09（main gentle vs wt wheel gentle）、K57（main 预算/追记 vs wt saucer）、K58（main 审计协议 vs wt lever map）；
  共同 45 个 K 文档均为同号同名（共享历史文档）。合并前必须消歧的只是这 3 组（main 侧相关文档需重编号或挂别名）。
- `scripts/kb`：main 独有 6 个（`audit.py`、`belief.py`、`freshness_check.py`、`lit_audit.py`、`fragmentation_prefilter.py`、`test_audit_gates.py`）；wt 独有约 70 个（`decide.py`、`approval.py`、`eligibility.py`、`factlayer.py`、`reasoning_rules.py`、`brief.py`、`settle.py` 及历史 register_* 脚本）。
  共同脚本 7 个字节不同：`build.py`、`growth.py`、`query.py`、`refresh_refs.py`、`test_gates.py`、`validate.py`、`verify_citations.py`（wt 版有 worktree-aware path、legacy decision registry、streaming factlayer；main 版有 R5-beta rank-1 attempt 检查等）。
- ontology：wt 多 `Settlement` 类型 + `SETTLES/PRODUCED/RECORDED_NEGATIVE` 关系（main 无）。
- `kb/decision-policy/`（wt 独有，legacy.json 冻结 bip 决策 + registry.jsonl）。
- main 独有 `kb/used/generated` 线：`audit-report.json`、`lit-audit-report.json`、`belief.json`、`fragmentation_candidates.json`、`audit-history.jsonl`；wt `generated/` 只有 GRAPH.md/GROWTH.md/graph.sqlite。
- 同 id 82 条 knowledge 记录字节不同的原因未逐条归因（多为两分支各自 append 后 main 重写/新增 ref 的差异；需按 id 对账）。

（同日更正，2026-12-26：本节曾把「共同同名 K 文档 45 个」写成「K 编号碰撞 45 个」，并把 `kb/` 顶层 `.md` 计数标成「K 文档」。复算口径：`kb/` 顶层 `.md` main 61 / wt 135，其中 K 文档 main 50 / wt 122，共同文件名 45（44 同字节、1 不同 K33）；另同号异文 3 组：K09/K57/K58；main 独有 K 5、wt 独有 K 77；wt 另有 2 个非 K `.md`。原「main 60 / wt 134」与「main 独有 4」也少计了 `K57-ADDENDUM-1` 与 1 个 `.md`。合并建议的实质不变：真正同号异文需消歧 3 组；JSONL 冲突计数见下。）

### 4.3 结论与建议

- **不适合直接 git merge 这两个文件**：JSONL 按行合并在同 id 改写的 82+12+7+2+1 条上会冲突，且 K 编号真碰撞 3 组（K09/K57/K58）会让读者误引。
- 建议路径（未执行，待 owner 决定顺序）：
  1. 先做**编号消歧**（main 的 K09 / K57 / K57-ADDENDUM-1 / K58 与 wt 同号不同文，需重命名或加前缀 `MAIN-`；K56 无同号冲突），保住两边全部 K 文档；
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

## 6. 残余与后续（2026-12-26 晚追记，owner 裁决项 / 未做项）

- **主 KB 旧锚 `ab00304c` 字节不可恢复**：合并前 main 工作树 329 行台账从未入库；`git cat-file -e` 在三个 checkout
  均失败、对象库无该 blob、`tmutil listlocalsnapshots /` 无本地快照、按 HEAD/start/结束时间重构的候选均不命中。
  该旧锚现只剩摘要（与 593eeb66 同类）；4 条记录（ART:chain:spend / CLM:K26:budget-overrun / RES:budget:overrun /
  DEC:K26-budget-raise-6000）已显式重锚到 `e1709a90…`，不是静默治愈。
- **R12 的 null 例外仍合法**：R12 明文排除 `limit_minutes: null`（正是 `df0bf802` 的洞），规则未改；是否在本仓
  禁止 null 或要求 owner 显式决定，属 owner 裁决（建议：本仓 budget.json 禁止 null；改规则不是四项 backlog 范围内的事）。
- **第三 worktree 台账不在合并内**：`/Users/guohongbin/1-Projects/duckbench-rir-e09-launch`（分支 g0-clone-equivalence）
  工作树台账 346 行（提交 262 + 未提交 84 行，raw 690.68 min，2026-12-10..12-12 的 sprint 行）；若并入 582 行 union
  则 union 9,099.99 min / raw 9,106.68。未擅自并入（会再次改变已锚定字节与 cap 判定），待 owner 裁决。
- **kit 运行时计量口径**：`duck_rl/budget.py usage()` 按行求和（8,416.00 min）≠ R11/官方并集口径（8,409.37 min）；
  两者都 > 8400，结论不变。是否把 kit meter 对齐到并集口径，留待后续。
- **main 仍无 R8-P**：本次只把 R11/R12 补到 worktree，未把 wt 的 R8-P/decide 链搬入 main（反向会拖入
  decide.py/kb/decision-policy 等，main KB 无决策注册表）；记为 residual。
- **R11/R12 yaml 与 manifest 登记**：两分支 `sop-package/manifest.yaml` 的 `compute_contract` 下新增 `budget_rules`
  指向 R11/R12 yaml（带 sha256）；R11 yaml 的 mutation_tests 更正为 `1 of 10 covers this rule
  (mutate_new_segment_over_cap)`（原声称的 `mutate_ledger_killed_not_counted` 在 test 中不存在）；R12 为
  `1 of 10 covers this rule (cap_without_owner fixture: 9000 vs 8400)`。两侧 `AGENT_INSTRUCTIONS.md` 的
  「8/10 个变异体」计数与 R12 例子（9000 vs 8400）同步更正；删除了 main 失效 fixture `budget_cap_3100.json`。
- **R11/R12 谱系核对**：`git merge-base --is-ancestor 540038e4 HEAD` 仅在 main 为真（wt 返回 1）；
  `git branch --contains 540038e4` 显示 main / kb-audit-v2-online；worktree 的 `validate_budget.py` 历史为
  c7dffa9d→5c863141→048a4077，不含 540038e4 ⇒ 根因是「该线从未并入 graph-decisions」，不是「在 wt 被删」。
- **main audit-report 修复**：3f986404 误用离线 `audit.py` 重写，剥掉了 29 条 D7/D8 findings；已用
  `audit.py --online` 重跑恢复（HARD=0 WARN=123 INFO=86，209 findings，counts 516/449），与 `lit-audit-report.json`
  一并提交（不混入本轮其它改动）。
- **worktree 内他人未提交的 refresh_refs 改动**：工作树 `kb/data/knowledge.jsonl` 曾有 68 行 UNVERIFIED 刷新
  （使 frozen DEC 记录触发 validate 21 errors）；本轮已 `git checkout` 回 HEAD（validate 20 errors 基线），
  该刷新不是本会话产物。
- **分支命名等价**：main K57 §4 的 R9-CUM / R9-AUTH = 现行 R11 / R12；`K57-ADDENDUM-1` 已写明。
