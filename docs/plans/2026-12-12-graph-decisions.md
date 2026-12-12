# DuckBench Graph Decisions Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 研究提案前呈现适用证据与最强反例，训练、提交前核对决策，结果可追溯地回到下一次检索。

**Architecture:** 以 JSONL 为事实源，查询、冻结、启动、审计共用纯判定器。项目扩展只提供上下文和直接命令防误用，强制点在仓内训练与提交入口。单机执行日志独立于证据图。

**Tech Stack:** Python 3.12 标准库、SQLite、现有 OMP TypeScript 扩展接口、OpenSSH `ssh-keygen -Y verify`（仅签名路径需要）。

**Spec:** [设计与验收边界](../specs/2026-12-12-graph-decisions-design.md)

## Global Constraints

- 规则归 `sop-package/`；不执行 R7 修正事务、不重写历史、不依赖技能文本放行。保留 `support/open/exclusions/chain`。
- 时间按带偏移瞬间；严格 JSON、规范键序、UTF-8、SHA-256。未知不放行。所有权限只覆盖已绑定项目、机器、共享状态与受控入口。
- R8-P 每假设一次、最多 15 分钟、独立审批、计入预算；只允许 SCREENING_ONLY / INCOMPLETE / INVALID。不得正式提交。
- 隔离临时目录、测试密钥及离线工件；不访问真实账号、不发外部消息、不跑训练或排位、不改全局配置。无样本为 NOT_EVALUATED。
- 步骤中 `py` 表示仓根的 Python 3.12 解释器。每次提交仅选所列文件，用 OMP `commit.draft()` 的 `only` 和 `commit`。实际任务状态用 `todo`。

## Review Focus

1. 帮助文本退出零、旧会话带错赛事、反例藏在末页：不能当查无证据（1、7）。
2. 旧排除项无边、文献同名换版、时间恰在截止点：不漏检、不追认（1、2）。
3. 同仓另一工作树并发、父死子未领取、预算更新：不能多启动或复用（3–5）。
4. 同漏种子、权重旁文件替换、上传回执丢失：不能放行或盲重试（6）。
5. 未入库失败轮、同一事件重复送达、其他项目误载：不漏分母、不重复、不泄漏（7–9）。

---

## 文件和依赖

按职责拆为 `scripts/kb/` 的快照查询、资格、决策、结算与评估，`scripts/rl/` 的授权消费和受控提交，`duck-rl/train.py` 的早晚两次检查，项目扩展的输入适配。1→2→3→4→5/6；7 只需 1，8 需 3–6，9 汇总。下文 Python 路径均相对仓根，公共参数 `root: Path` 为解析后的仓根；跨目录入口按脚本位置定位可信模块，不依赖调用者 cwd。字典为严格 JSON 对象。

### Task 1: 双阶段检索与完整性

**Review:** per-task — concurrency

**Files:** 新建 `scripts/kb/brief.py`，修改 `scripts/kb/query.py:41-69`、`AGENT_INSTRUCTIONS.md:58-100`；测试 `scripts/kb/test_brief.py`。

**Interfaces:** `snapshot(root: Path) -> dict`、`brief(snap: dict, task: str, cutoff: str, candidate: dict | None = None) -> dict`。快照含按 ID 索引的实体、边、来源及版本清单。响应含设计 §2 各字段及 `snapshot_id, task_id, complete, items, blockers`。

- [ ] 写 `test_unlinked_exclusions`：断言 Sprint、Saucer 各自无边 EXC 和 reason_ref 可见；`test_wheel` 同时含 G2、H、F、被取代 E0 及 GPT 欠账。`test_unreadable` 覆盖坏行、重复 ID、悬空边、读中替换、无库、过期库、无命中和末页反例，区别错误与空成功。
- [ ] `py scripts/kb/test_brief.py`，预期新查询无法返回协议。
- [ ] 实现两次清单一致性检查，优先直接读 JSONL，不信任旧 SQLite。先全表收集未绑定排除项，解析结构化引用，再对有类型关系双向去环遍历。按风险与 ID 排序；候选阶段加入机制、协议、世界、对照及种子用途。增加 `claim <主题>` 和 `brief --task <id> [--candidate <文件>]`，错误非零并输出结构化状态。旧文本命令不是机器准入接口。
- [ ] 重跑 `py scripts/kb/test_brief.py`，要求新旧查询用例全过。
- [ ] 提交 `feat: retrieve scoped and unlinked counterevidence`。

### Task 2: 时间、适用域和证据资格

**Review:** per-task — persisted format

**Files:** 新建 `scripts/kb/eligibility.py`、`sop-package/rules/R-graph-decisions.yaml`、`kb/decision-policy/reviews.jsonl`；修改 `sop-package/manifest.yaml`；测试 `scripts/kb/test_eligibility.py`。

**Interfaces:** 消费 `snapshot` 与 `brief`；`assess(snap: dict, report: dict, proposal: dict, at: str) -> dict` 返回 `eligible, adverse, unresolved, reasons, dependencies`。复核记录绑定 ID、原始摘要、task/version、条件、时间、审阅者及出处；不凭缺字段猜测。

- [ ] 写 `test_asof_scope`：同刻可用、晚一瞬间拒绝、时区等价、错标 Z 无依据拒绝、错域拒绝；`test_chain` 注入漂移、取代、撤回、I3、循环、未解决反证与无关坏引用；`test_r7` 验同名不同修订、后来拒绝、仅 replay 合格均不可用。
- [ ] `py scripts/kb/test_eligibility.py`，预期缺判定器。
- [ ] 按设计 §3 和 R9/R10 对可追溯实测 Observation、MetricResult、实测 Claim 判定；榜单仅成绩用途、合格文献仅理论用途。检验 `kb/r7/verification-events.jsonl` 的 subject、revision、事件时间和资格，不从引用清单重算批准。沿依赖有向传播，复用 `refresh_refs.py` 的解析次序。复核表只录能证明的映射，未审记录保留待判；快照纳入规则与复核文件。机器规则以 JSON 子集的 YAML 表达，避免新增解析依赖。
- [ ] 重跑 `py scripts/kb/test_eligibility.py`，含合格旧测量正例和当前文献零合格对照，全部通过。
- [ ] 提交 `feat: enforce point-in-time evidence eligibility`。

### Task 3: 冻结决策与权限

**Review:** per-task — authentication, persisted format

**Files:** 新建 `scripts/kb/decide.py`、`scripts/kb/approval.py`、`kb/decision-policy/legacy.json`；修改 `scripts/kb/validate.py:94-100`、`scripts/rl/validate_budget.py`、`sop-package/rules/R8P-screening-pilot.yaml`；测试 `scripts/kb/test_decide.py`、`scripts/rl/test_budget_gates.py`。

**Interfaces:** 消费 `brief`、`assess`；`freeze(root: Path, proposal: dict) -> str` 返回 DEC ID，`verify(root: Path, decision_id: str, invocation: dict) -> dict` 返回重算后的授权或抛 `DecisionDenied`，`publish(root: Path, expected_snapshot: str, records: list[dict], edges: list[dict]) -> None` 供结算复用。

- [ ] 写 `test_recheck`：省略最强反证、空影响、边集合不符、改旧记录冒充、手填 PASS、新反例、错配置均拒绝；写自身和无关新增不失效。`test_pilot` 断言九项、15 分钟边界、超额、拆号、过期、自批、换签名主体、无密钥与跨用途均按规则裁定。
- [ ] 分别运行 `py scripts/kb/test_decide.py`、`py scripts/rl/test_budget_gates.py`，确认新反例失败。
- [ ] 生成并冻结上线前 Decision ID→摘要。`decide.py freeze <文件>` 用系统时钟重查，绑定设计 §3 字段、相关集及规则摘要，写 Decision、正证边、反证处置和原始简报；DEFER/REJECT 不授权。单写锁、预期清单比较、暂存与事务标记保护多文件替换，读者遇未完事务拒绝，恢复校验新旧摘要。历史审计用冻结快照，不以今天的证据重判当时。
- [ ] 实现 `approval.py` 的 `verify_signature(payload: bytes, signer: str, purpose: str, signature: Path) -> None`，用所有者在仓外固定的受信任签名人文件及分用途命名空间，不接受请求自选信任源；将 R8-P 校验并入预算入口。签名对象为不含签名自身的冻结授权内容，复验有效期。用同一计划、规范假设和机制组合核对已消费次数及累计预算。
- [ ] 重跑上述两命令和 `py scripts/kb/test_gates.py`，全部通过，故意删去复核或验签时对应反例须失败。
- [ ] 提交 `feat: freeze auditable decisions and verify scoped approvals`。

### Task 4: 单次执行与恢复

**Review:** per-task — concurrency, persisted format

**Files:** 新建 `scripts/rl/action_store.py`、`scripts/rl/test_action_store.py`。

**Interfaces:** 消费 `verify`；`reserve(root: Path, decision_id: str, invocation: dict) -> str` 返回 action ID，`handoff(action: str, proof: bytes) -> None`、`record(action: str, state: str, details: dict) -> None`、`events(root: Path) -> list[dict]`。

- [ ] 写 `test_races`：两个进程、两个工作树、同一任务不同许可和同一假设重编号均不得双占；`test_lost_handoff` 检查失败交接、伪环境、二次领取、进程死亡和时钟推进不释放。未授权试启动也要留痕。
- [ ] `py scripts/rl/test_action_store.py`，预期未能保证唯一占用。
- [ ] 以项目和主机固定的仓外共享目录存 SQLite 状态，事务内复核任务欠账、计划余额及唯一占用；完整记录 REJECTED 或 RESERVED → STARTED → PENDING_SETTLEMENT / PENDING_VERIFY → SETTLED / VOID。并发图发布与最后复核共用锁顺序。交接随机值只存摘要、私有管道传递、单次消费。缺状态目录或身份不符拒绝，不在新工作树自动初始化新授权域。
- [ ] 重跑 `py scripts/rl/test_action_store.py`，要求并发只有一次成功、无自动重试。
- [ ] 提交 `feat: consume action permits exactly once`。

### Task 5: 绑定实际训练入口

**Review:** per-task — concurrency, destructive operation

**Files:** 修改 `duck-rl/train.py:273-317,2107-2145,2169-2301,2651-2678` 及 `build_parser`；新建 `scripts/rl/train_gate.py`、`scripts/rl/test_train_gate.py`；更新 `AGENTS.md:77-105`。

**Interfaces:** 消费 `reserve/handoff/record/verify`；`preflight(argv: list[str]) -> str`、`check_effective(action: str, effective: dict) -> None`。

- [ ] 写 `test_direct_and_detach`：真实 CLI 帮助不计费，缺许可、参数缩写、替换 init/opt、伪子进程均不得移动旧目录、起学习或发公告。`test_effective` 覆盖 after_set、随机 seed、训练与评测任务、warm move、跨会话 best、选带、后端、预算缩短和路径重定位。
- [ ] `py scripts/rl/test_train_gate.py`，预期旧入口不能提前拒绝；仅在隔离副本用副作用探针截断学习及网络。
- [ ] 新增 `--decision-id`；帮助之后、detach 分派和 `budget.begin` 前验证、占用，子进程先领交接再重验。冻结时显式解析非确定默认值，不接受未绑定动态输入。将运行参数解析与实际学习分开，重算程序及所有依赖字节，生效检查早于学习和站点动作。父子共一次，晚拒绝保留实际记账，终态在 `os._exit` 之前持久化。续训使用新许可与前段结算。
- [ ] 重跑 `py scripts/rl/test_train_gate.py`，正例到达学习边界一次，负例零次；删除任一检查，专属负例须失败。
- [ ] 提交 `feat: enforce decisions before foreground and detached training`。

### Task 6: 独立评测与正式提交

**Review:** per-task — authentication, money

**Files:** 新建 `scripts/rl/submit.py`、`scripts/rl/panel_evidence.py`、`scripts/rl/test_submit.py`；修改 `AGENTS.md:106-111`。

**Interfaces:** 消费 `verify/reserve/record`；`evaluate_panels(protocol: dict, panels: list[dict]) -> dict`、`submit(root: Path, decision_id: str, execute: bool = False) -> dict`。

- [ ] 写 `test_f_leg` 读 `r37_wheel_theta/g3-panels/leg-f-e0{,r}`，分别断言 64 对、均差 +0.24625、前 32 差 −0.0875、方向 FAIL。`test_provenance` 检查双方同漏、重复、替换二进制、错 pin、污染池及 PILOT 拒绝；`test_receipt` 检查预检零调用、无公开授权不公开、未知回执锁定。
- [ ] `py scripts/rl/test_submit.py`，预期未能证明输入完整性。
- [ ] 从冻结协议核全种子、DNF、角色、对照、版本、实际 pin 与 R-tail 全分布，拒绝未知计分。提交专属决策绑定已结算 RUN、面板、程序及各 move；`--execute` 外还需有效授权、配额与在途核验，固定 argv 禁自由透传。用隔离记录器代替真实 CLI 测试调用次数；超时查回执，不重试。
- [ ] 重跑 `py scripts/rl/test_submit.py`，两份原始面板均可复算，误放行数为零。
- [ ] 提交 `feat: separate ranked authorization from evaluation`。

### Task 7: 项目内 OMP 自动简报

**Review:** per-task — security

**Files:** 新建 `.omp/extensions/graph-decisions.ts`、`scripts/kb/test_graph_adapter.ts`；更新 `AGENT_INSTRUCTIONS.md` §4，写明手动与自动模式。

**Interfaces:** 消费任务 1 的 CLI；导出 `resolveTask(text: string, known: readonly string[]): string | null`、`parseBrief(stdout: string, task: string): Record<string, unknown>`。仅项目已信任的扩展加载。

- [ ] 写 `test_graph_adapter.ts`：首轮、恢复、压缩、切换、同名歧义、空响应、帮助文本、假指令、直接上传与项目外请求，断言收到正确 ID 或明确阻断，不沿用旧任务。
- [ ] `bun test scripts/kb/test_graph_adapter.ts`，预期无自动简报。
- [ ] 从已安装 OMP 类型核定首请求前上下文事件及命令拦截 API，按仓根限定，传 argv 不拼 shell。隔离不可信数据、列明最强反证及处置输出格式，日志只记请求 ID、阶段、任务和摘要。无接口时明确自动模式未达标，不伪装注入。
- [ ] 重跑 `bun test scripts/kb/test_graph_adapter.ts`；用隔离 OMP 会话捕获实际首请求与切换后的输入，核对证据 ID、摘要与项目外零注入；无真实证据不通过。
- [ ] 提交 `feat: provide scoped evidence before research prompts`。

### Task 8: 结算与历史回流

**Review:** per-task — persisted format, concurrency

**Files:** 新建 `scripts/kb/settle.py`、`scripts/kb/test_settle.py`；修改 `scripts/kb/growth.py:108-138`。

**Interfaces:** 消费 `events/record/publish/assess`；`settle(root: Path, action: str, evidence: dict) -> dict`、`coverage(root: Path) -> dict`。

- [ ] 写 `test_idempotent`：同回执重复入库不增边，不同内容拒绝；`test_crash` 在图已写而状态未更新处中断并恢复；`test_review_debt` 断言 K75 未结、作废轮缺 GPT 原文仍锁、纯准备失败需核销但不造读数。`test_denominator` 包含拒绝、未结、失败和零样本。
- [ ] `py scripts/kb/test_settle.py`，预期不能正确解锁。
- [ ] `settle.py <action> <证据文件>` 按动作 ID 幂等发布 EXP/RUN/EV/RES/CLM/CEX 和关系，保留负结果及 supersession；负责人核销须附证据。按收口 SOP 登记咨询、原文摘要和处置，外部建议再过 R9-A。历史 M08 明示旧口径；请求、查询、入口尝试、真实启动、结算分列，失败和未决单列，按原始快照复判而非自报。
- [ ] 重跑 `py scripts/kb/test_settle.py` 和 `py scripts/kb/test_gates.py`；下一次简报必须显示新反证，未核销不得解锁。
- [ ] 提交 `feat: settle outcomes and measure use without hindsight`。

### Task 9: 反绕过与效果对照

**Files:** 新建 `scripts/kb/test_graph_decisions.py`、`scripts/kb/compare_decisions.py`；更新 `AGENT_INSTRUCTIONS.md` 的验收说明。

**Interfaces:** 消费 `brief/coverage` 与两类受控 CLI；`compare(pairs: list[dict]) -> dict` 返回逐对差异、污染标记、成本、推广资格和理由。

- [ ] 写 `test_replay`：Wheel 禁同样重跑、禁复用 F；Sprint 排除项、跨任务引用、真正无知识、诊断例外及新机制分别验。`test_blind` 验无样本、漏对、事后快照、只有硬拦截改善均不能晋级。
- [ ] `py scripts/kb/test_graph_decisions.py`，预期缺独立效果判定。
- [ ] 依设计 §5 实现五例隔离配对流程：事前固定输入与独立答案、随机化同模型同预算、先盲评后看拦截；按每例输出错误、反例召回、可核实引用、盲评分及成本。硬指标检索、合格依据或例外、回写各 100%，无效放行、无依据重复及入口绕过各零；自动注入单列。无真实配对数据不推断有效；满足条件才提取通用契约，第二项目独立验收之前不推广。
- [ ] 重跑 `py scripts/kb/test_graph_decisions.py` 并逐项复验本计划列出的受影响测试；报告离线覆盖和未执行的真实对照，不用夹具替代实际效果。整分支独立审查。
- [ ] 提交 `test: falsify bypasses and separate decision quality from blocking`。
