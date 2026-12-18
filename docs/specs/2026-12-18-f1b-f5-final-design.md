# F1b 与 F5 P1/P3 可行方案与最终设计（2026-12-18）

状态：设计定稿，待执行。外部评审：ChatGPT web（会话 `6b250ca2-6b74-83ea-be08-ca8a1662c486`；UI 先后显示 GPT-6.2 / GPT-6.3 Astra，实际模型版本未核验；原文见 `docs/specs/2026-12-18-f1b-f5-gpt-design-review.txt` 与 `-r2.txt`）。裁决 **F1b-C / F5-P1a / F5-P3 A+B 均 APPROVE DESIGN，F5-P1b 真训练配对 HOLD**。本轮不消耗训练预算、不提交、不改冻结字节。

## 1. 范围与硬约束

要补齐的三块：**F1b**（前瞻性行为影响审计，SOP §7 F1 的剩余半边）、**F5 P1**（有/无框架配对对照）、**F5 P3**（治理维护工时台账）。F5 P2 的写入器（`Decision.data.overhead_minutes`）已在 `ADDENDUM-overhead.md` 落地。

已核实且约束设计的 6 条事实：

1. **训练预算**：`papers/methodology-sop.md` §7 明文「五项都不消耗训练预算」；K78 写明不新增训练授权。owner 状态目录 `~/.local/state/duckbench-rir/graph-decisions/` 缺 `plan-budgets.json` 与 `trusted-signers.json`，且 `scripts/kb/approval.py` 规定二者是 owner 侧信任根（本模块永不创建）。⇒ 任何真训练配对需 owner 显式 provision + 签批，并需 SOP 版本化偏离声明。
2. **K82 已做过决策层四臂盲评**（none / methodology / knowledge / both，n=5，六维 rubric）。再做一次「纸面提案质量」对照属重复；F5-P1a 的主指标必须换成 gate 拦截、开销与误拦/漏拦，提案质量降为辅助。
3. **F1a 的两个已披露混淆**（K86 / ADDENDUM）：材料裁剪缺简报完整信封；`candidate_direction` 泄露锚定无 SOP 臂。F1b 协议必须修：给完整信封（`query_status` / `cutoff` / `snapshot_id` / `conflicts` / `evidence_gaps` / `pending_exclusions` / `reopen_conditions`），不给 `candidate_direction`，无 SOP 臂独立提出替代方案。
4. **未见任务**：`red-light` / `log-roll` / `maze-race` 在 `kb/data` 0 命中（仅 K65/K85 名字提及），但 `kb/data/domain.jsonl` 无对应 `Task` 实体，`query.py brief` 对未知任务返回 `ERROR(task_not_found)`（caller error）。且 `crossy-duck` 严禁复用：KB 已有 F4b 自身登记（3 条 knowledge 行 + K88/README），存在任务先验污染。
5. **双臂对照的安全壳**：无框架臂不能拆掉外层安全约束。两臂共享外部强制预算上限（`timeout` 强杀，不依赖 `decide.py` 门禁）、禁止官方提交、统一终止条件；框架业务门禁与公共安全壳分开计量。
6. **P3 数据源与估计器**：`~/.omp/agent/transcripts.db` 覆盖止于 2026-11-27，不用；用 `~/.omp/agent/sessions/*/*.jsonl` 原文。上一版估计器已实测的三处错：把 `custom`/`model_usage`/心跳算作活动、多会话重叠重复计时（单日虚高到 ~12.5 h）、12-09/12-13 大文件解析出 0.0 min。**旧估计器提取规则的具体缺陷未复核**；已实测验证的正确规则 = 取记录**顶层** `timestamp`（`message` 记录带顶层 `timestamp`，12-09 文件解析出 4088 条、12-13 文件 6207 条 user/assistant 消息，覆盖 12-04..09 / 12-11..13）。修正规则见 §2 F5 P3。

## 2. 候选方案比较与 GPT 裁决

### F1b

| 方案 | 做法 | 优点 | 缺陷 | 裁决 |
|---|---|---|---|---|
| A 仅真实触发 | 给 `decide.py` 加可选 `prospective` 记录块 + 预注册，挂到下一次真实 `DEC:graph:*`；决策时点由独立无 SOP 审查者在同一完整信封下重评 | 满足 F1b 原始定义（决策时点记录） | 无即时产出；真实触发可能拖延 | 并入 C |
| B 仅双盲合成 | 两臂隔离子代理，任务用未见任务，零训练 | 现在可跑，校准工具链 | 不是真实决策，不满足 F1b 原始定义 | 并入 C，仅标 lite |
| **C 并行（选用）** | 现在建 harness + 跑 B 作预演；下一次真实决策自动记录并对照 | 机制与预演就绪，真实触发不阻塞 | 需维护两套标签（lite vs 真实） | **APPROVE DESIGN** |

**最终设计 F1b-C**

- **harness**：`scripts/kb/decide.py` 在 `freeze()` 增加可选 `prospective` 提案字段，落 `data.prospective`（字段：任务环境 / 检索知识（`brief` 完整信封，含 `query_status`、`cutoff`、`snapshot_id`、`conflicts`、`evidence_gaps`、`pending_exclusions`、`reopen_conditions`）/ SOP 版本 / 决策与备选 / 预期 / 不确定性 / 预算 / 事前停止条件）。语义同 `overhead_minutes`：asserted 自报、进 `provenance.asserted_fields`、不进指纹前像、畸形/矛盾输入 fail-closed 拒绝。新单元测试覆盖接受/拒绝两种路径。
- **真实触发（A）**：冻结 PREREG，写明触发条件与**连续纳入规则**——下一次真实决策出现即纳入，不允许事后挑选；两臂决策独立生成并冻结哈希后才揭盲；四维评价：决策类别 / preflight 字段 / 量测设计 / 实验选择；独立评价不把「符合 SOP」当质量。观察期限 / 退出 / 缺失处理写入 PREREG。
- **合成预演（B）**：任务用 `red-light`（或 `log-roll`/`maze-race`）；两种满足 `query.py brief` 的方式（PREREG 二选一并写明）：
  1. F4b 式任务卡 + `baseline.py`（不碰 KB，**推荐**，信封为空的平凡完备）；
  2. 仅在隔离副本登记裸 `TASK:duckbench:red-light:v1`（无成绩记录，登记前后快照哈希均记录）——注意这只保 **Evidence-unseen**，不再满足 **Entity-unseen**，且正式 KB 不被污染。
- 两臂：框架臂（SOP 包 + 完整信封 + 隔离的 `decide.py` gate）vs 无框架臂（同事实、无 SOP、无 `candidate_direction`、可独立提方向）。固定模型版本/推理配置/工具权限/预算。真实审计者不得接触预演结果（B 不污染 A）。
- **标签**：合成预演 = `EXPLORATORY / HARNESS_VALIDATED`；真实触发等待 = `PREREGISTERED_PENDING_TRIGGER`；单次真实审计 = `PROSPECTIVE_CASE_OBSERVED`（单案例不得推广）；总体 = `EFFECT_NOT_ESTABLISHED`。**F1b-lite 可交付，但不关闭 F1b。**

### F5 P1

| 方案 | 做法 | 缺陷/前置 | 裁决 |
|---|---|---|---|
| **A 零训练执行层对照（选用）** | 隔离子代理两臂同任务/题面/预算/成功标准，在**隔离 gate harness**（不碰生产 owner 状态）真实调用 `validate_budget.py` / `decide.py` gate；测决策开销分钟、gate 拦截数、拦截计划质量（盲评或独立规则）、计划预留分钟（仅记录，不算实际节省）、误拦截、漏拦截 | 只能验证治理过程影响，不能测训练资源节省 | **APPROVE DESIGN（F5-P1a）** |
| B owner 授权真训练配对 | 2×20 min 配对臂（未用任务，固定种子带/成功标准/同起点），A=框架流程，B=直接开训；测总墙钟/无效运行/浪费分钟/结果 | 需 owner provision 两个状态文件 + 签批 + SOP §7 版本化偏离；2×20 min 仅初步探针；**另有设计死锁（见下）** | **HOLD**（独立立项 P1b，不作为本轮收口条件） |
| C 历史准配对 | 历史运行反事实对照 | 全部在框架内产生、混淆 | 不采用 |

**最终设计 F5-P1a**

- 主指标：**决策开销**（实测活动时间代理，写入 `overhead_minutes` 真实样例）、**gate 拦截数**、**拦截计划质量**、**计划预留分钟（仅计划值）**、**误拦截**（有效计划被拒数）、**漏拦截**（无效计划被放行数）。提案质量降为辅助，避免重复 K82。
- 两臂共享外部安全壳（同预算、时间上限强杀、禁止提交、同终止条件）；反馈回路和门禁调用经隔离 harness，不动生产 `decide.jsonl` / owner 状态目录。
- **P1a 通过不替代 P1b，不宣称训练资源净节约**（`TRAINING_SAVINGS_NOT_ESTABLISHED`）。
- 标签：P1a 测得过程差异 = `PROCESS_EFFECT_MEASURED`；P1b 未授权 = `BLOCKED_BY_AUTHORIZATION`；训练节省未验证 = `TRAINING_SAVINGS_NOT_ESTABLISHED`。

**F5-P1b（HOLD，需 owner 决策）**

- 前置：(a) owner 自行 provision `plan-budgets.json`、`trusted-signers.json` 并签批（agent 不代写、不绕过）；(b) SOP §7 新增版本化「受控例外」声明（见 §6）；(c) 训练预算与总执行墙钟上限分开声明。
- **设计死锁与 GPT Round-2 裁决（仍 HOLD，阻断理由 1 个增为 2 个）**：在未见任务上证据注册表为空 → R8 阻住框架臂的正式 `RUN` → 框架臂按 SOP 只能 `DEFER`，不会训练，配对对照不成立；若框架臂改用 R8-P 筛查先导（5 min），与 B 臂 20 min 直接开训产生预算/起点不对称，且 R8-P 需 owner 签批。GPT 复核结论：仍 HOLD（授权阻断 + 设计阻断）；框架臂 DEFER 是有效治理过程结果，不得把未消耗的 20 分钟认定为资源节省；不得通过放宽 R8 人为制造配对。推荐解法：选**已有合格证据的任务**（接受不再满足未见任务前提），两臂共享同一份符合 R8 的合格证据快照；PREREG 冻结任务/初始检查点/种子带/训练预算/成功标准一致、唯一干预变量=是否采用治理框架、公共安全壳一致、分别核算决策开销/实际训练时间/无效运行/最终结果、区分训练效率与含治理开销的端到端效率、任一臂 DEFER 时标 `PROCESS_OUTCOME_ONLY` 且不入训练效率配对估计。未见任务的 DEFER 行为由 F1b 与 P1a 研究，不塞入 P1b。P1b 不阻断其余模块收口。（原文见 `docs/specs/2026-12-18-f1b-f5-gpt-design-review-r2.txt`）
- 若执行：独立立项 P1b Pilot，不追溯改写原 F5 验收合同，不构成后续训练授权，不允许官方提交。

### F5 P3

| 方案 | 做法 | 缺陷 | 裁决 |
|---|---|---|---|
| **A 会话原文精确估计器（选用）** | 流式读 `~/.omp/agent/sessions/*/*.jsonl` 原文；只计 `message` 记录 `role=user/assistant` 的 `timestamp`；相邻间隔 >5 min 断开；按真实时间戳分日；全部会话活跃区间取并集；单日 ≤24 h 断言 | 是 agent 墙钟代理，非人工工时 | **APPROVE DESIGN** |
| A′ `model_usage` 实测时长（交叉校验，不单独做主值） | 会话 JSONL 的 `model_usage` 记录带 `duration`/`ttft`/`purpose`（可排除 title 等后台调用）；对 `purpose` 过滤后的调用求和作为直接测得的模型活动时间；工具执行时间另界 | 只量模型调用时长、不含工具执行与人工等待；不是完整会话活动代理 | 作为 A 的**交叉校验**并入 A+B |
| **B 前进式手工台账（选用，叠加）** | 此后每次治理会话由人/agent 登记分钟 | 仅对未来有效 | **APPROVE DESIGN** |
| C commit 时间窗重建 | 粗代理 | 不能分一次性/故障修复 | 不单独用 |

**最终设计 F5-P3 A+B**

- 估计器 `scripts/kb/governance_hours.py`：记录源文件清单与 sha256；报告时间戳解析覆盖率与失败数；统一时区，跨午夜区间准确切分；5 min 断开阈值冻结并报告 3/10 min 敏感性；全局活跃区间并集（多会话不重复计时）；分类时间之和 ≤ 总活跃时间（含 `MIXED`/`UNKNOWN` 类别，混合治理/业务不硬分）；单日 ≤24 h 为必要条件而非充分，另建 NC 测试覆盖跨日、重叠会话、大文件、时间戳缺失。
- **交叉校验（A′）**：从同一批 `sessions/*/*.jsonl` 的 `model_usage` 记录按 `purpose` 过滤后累加 `duration`，作为一个独立的、无 gap-cap 启发式的模型活动时间下界，与 A 的会话活跃代理值并列报告；二者口径不同，不互相替代，不把任一称为人工工时。GPT Round-2 同意增加 A′，但注明：两者一致性只证明核算一致性，不证明人工工时估计准确。
- 归因：按 `toolCall` **触碰路径**（`scripts/kb/`、`sop-package/`、`papers/methodology*`、`kb/data/`、`kb/K*`、`AGENT_INSTRUCTIONS.md`）对其它，不按 cwd（治理会话 cwd 多为 `/tmp`）。分类：开发 / 持续维护 / 故障修复；区分一次性投入与持续维护。按**逐条消息 timestamp** 分日，不按会话文件名日期。
- 历史重建（`BOUNDED_PROXY_ESTIMATE`）与前向手工台账（`PROSPECTIVE_LEDGER_ACTIVE`）分开存储；P2 单次决策开销 vs P3 治理体系维护开销不得重复计入。
- C-4 改称：**治理相关可观测会话活跃时间代理值（Governance-attributed Session Activity Proxy）**，不称人工成本或工时。

## 3. 交付物与 PREREG 验收合同

- `experiments/f1b-prospective-2026-12-18/`：`PREREG.md`、harness 测试证据、合成预演两臂响应、盲评、`RESULT.md`、真实触发记录（待触发）。
- `experiments/f5-cost-accounting-2026-12-18/` 增：P1a 的 `PREREG`、双臂响应、gate 拦截/误拦/漏拦/开销明细；P3 的 `hours-ledger.json` + 口径声明 + 复算脚本 + NC 测试。
- `papers/methodology-sop.md` §7 F1/F5 行状态更新为「已执行部分 / 未关闭项」的诚实表述；**不改已冻结的 PREREG/K87/K88 字节**，新增内容走追记/登记。
- 结论状态拆为三个字段：**执行状态** / **证据等级** / **研究结论**，不压成单一 PASS/FAIL。

`PREREG` 必含（按 GPT 评审补充）：F1b 触发条件与连续纳入、信息可见性矩阵、SOP 版本与模型配置/预算/事前停止条件、盲后揭盲、四维评价标准；P1a 六主指标定义与误拦/漏拦判据、两臂共享安全壳；P3 源清单与哈希、解析覆盖率、时区、断开阈值及敏感性、并集聚合、`MIXED/UNKNOWN` 规则、单日断言、NC 测试。

## 4. 诚实结论标签（四张表合并）

| 交付 | 允许标签 |
|---|---|
| F1b 合成预演 | `EXPLORATORY` / `HARNESS_VALIDATED` |
| F1b 等待真实触发 | `PREREGISTERED_PENDING_TRIGGER` |
| F1b 单次真实审计 | `PROSPECTIVE_CASE_OBSERVED` |
| F1b 总体效果 | `EFFECT_NOT_ESTABLISHED` |
| F5 P1a 零训练对照 | `PROCESS_EFFECT_MEASURED`（测得差异时） |
| F5 P1b 未授权 | `BLOCKED_BY_AUTHORIZATION` |
| 训练资源节省 | `TRAINING_SAVINGS_NOT_ESTABLISHED` |
| F5 P3 历史重建 | `BOUNDED_PROXY_ESTIMATE` |
| F5 P3 前瞻台账 | `PROSPECTIVE_LEDGER_ACTIVE` |

## 5. 不做 / 不会被声称

- 不新增训练预算、不提交官方、不动 owner 状态目录；不把 F1b-lite 当 F1b 关闭，不把 P1a 当 P1b 或训练节省，不把 P3 代理值称人工工时。
- 不做真训练配对（HOLD，等 owner）；不把历史反事实称对照；不用 `transcripts.db` 当 12 月数据源。
- 不宣称 F1a 的 `SOP_CHANGED_BEHAVIOR` 是决策质量提升；不宣称方法论有效性。

## 6. SOP §7 受控例外草案（仅 P1b 需要；当前不生效）

> §7 — Controlled Exception: F5-P1b
> 原 F1–F5 零新增训练预算约束继续有效。经 Owner 独立签批，允许针对 F5-P1b 新增一次受控配对训练探针，两臂训练预算各不超过 20 分钟，总新增训练预算不超过 40 分钟。
> 本例外仅对指定任务、候选版本、预注册协议及预算授权记录有效，不追溯修改既有研究判据，不构成后续训练授权，不允许官方提交。双方受同一外部强制安全约束。
> 授权缺失、签名无效、预算超限或预注册不一致时，必须拒绝执行。
> 训练预算与总执行墙钟上限是两个独立约束。Owner 信任根由 Owner 自行 provision，Agent 不得代写或绕过。

## 7. 建议执行顺序（零训练，今天即可）

1. F5 P3 台账脚本 + NC 测试 + ledger 出数（用记录的顶层 `timestamp` 修 12-09/12-13 解析，再并集聚合与断言，并报 `model_usage` 交叉校验）。
2. F1b harness（`decide.py` `prospective` 字段 + 单测）+ PREREG（含连续纳入规则与两种未见任务方式的选择）。
3. F1b 合成预演（`red-light` 任务卡，隔离子代理双臂 + 盲评）。
4. F5 P1a（复用或并行隔离子代理双臂 + 隔离 gate harness 调用 `validate_budget.py`/`decide.py`）。
5. 登记 KB、同步计数、`validate.py`、投影 blob 提交（不 `git add` live `knowledge.jsonl`）。
6. 下一次真实决策触发 F1b Leg A；F5-P1b 待 owner 决策。
