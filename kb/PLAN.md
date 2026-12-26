# DuckBench 轮询计划

目标：用不同赛事检验已有学习方法，记录可复验的跨域结论。榜位是结果，不是方法论证据。

## 现状

| 赛事 | 已核实的官方结果 | 目前的决定 |
|---|---|---|
| Steps | [4.0831 s，第 1](https://duckbench.app/challenges/steps/attempts/rptnzds81vr8)，17/24 完赛，权重公开（2026-12-26 核对 live 口径：优于 34 个 attempts 中 97%，#1 of 6；提交时 12-06） | 停止提交，暂不继续 R1b。[K54](../duck-rl/kb/K54-steps-triple-submission-chain-topk-variance-and-antistall-dose.md) 对上了 12-04 榜单观察至 D3 的 6 个已知回执，另核实 4 个更早回执 |
| Sprint | [2.1651 s，第 1](https://duckbench.app/challenges/sprint/attempts/h777dr76ypoo)（worst 2.2148，24/24，12-19 验证；2026-12-26 核对：优于 103 个 attempts 中 99%，#1 of 12；此前在榜回执 `wr8xtnd9wruj` 2.2938 提交时第 4 of 11，现 36%） | K55 E09：起步区是结构性速度瓶颈，launch 动力学 + reward 对齐为主 lever。**回执债**：h777dr76ypoo 的官方回执未入 KB（审计 R2 发现） |
| Saucer | [65.8626 rpm，第 1](https://duckbench.app/challenges/saucer/attempts/d3d1t889953h)（worst 16.92，12-08 提交；2026-12-26 核对：优于 25 个 attempts 中 92%，#1 of 6；此前在榜回执 `ibsyzm3swq0w` 65.3576 12-03 登顶，现 84%） | 本轮不提交；保留角动量和接触证据。**口径 caveat**：best-12-of-24 截尾指标，record 含 worst 16.92 rpm — 不是均值意义上的最优；近期回执数不代表有效版本数 |
| Wheel | 当前记录 [4.5317 s @quacker-yyc](https://duckbench.app/challenges/wheel/attempts/8ut9f0b6pifw)（12-03，24/24，worst 6.16，2026-12-26 核对 #1 of 5，优于 13 个 attempts 中 92%）。我们的已核实回执 `j923hn213ltn` 5.2483 s（11-27，24/24，现 15% of 13 — 已被后续回执超越）；12-25 榜面观察 5.08 #3 的权威回执 id **UNKNOWN**（未入 KB，审计 R2） | 训练线六轴关闭（L3 4cecc8ff / WANG abf30960 / MIN acf0d3c1：吸引子 ~23.5–25° 结构性）；不复跑已否证的加权方案；提交需单独授权 |
| Sumo、Wobbly Raft、Cliff、Egg Run、Seesaw Race、Mama's Brood | 知识库记有历史参赛；本次公开榜未取到账号评级（2026-12-26 核对：API 无 record 字段；attempt/玩家数 Sumo 90/11、Raft 21/7、Cliff 22/4、Egg 12/4、Seesaw 7/3、Mama's 13/4） | 按顺序核对历史 entry、版本、赛果口径及权重公开限制；不把已评分对局当新 entry |
| Hurdles | [2.0289 s，第 1](https://duckbench.app/challenges/hurdles/attempts/h8fglh80dclq)（topprism，11-27 验证，24/24；2026-12-26 核对：优于 5 个 attempts 中 80%，#1 of 3） | 在赛事列表内（此前误记为不在）；按 archive 保留，不排进轮询 |
| Turntable | 在赛事列表内；记录 [12.7805 rpm @emillio](https://duckbench.app/challenges/turntable/attempts/oogbt5igx16s)（10-31）；我们非记录持有者（2026-12-26 核对） | 在赛事列表内（此前误记为不在）；保留历史证据（K14），不排进轮询 |

**平台规则，以 [DuckBench 官方指南 §2、§6、§12](https://duckbench.app/guide.md) 为准。** 同时只能有一个排位尝试在途；赛事和 Google 账号均有每日限额，UTC 00:00 重置。指南列出的当日配额为普通排位 20 次、对抗赛 10 个新 entry；crowd 一次按 3 计。当前账号剩余额度未核实，不从历史回执推算，也不试投探测。Sumo 等对抗赛提交新 entry 会替换先前 entry；指南中的另一处「3」是评级显示前所需的比赛数。官方文档未规定每赛事只能提交三次或保留三个有效版本。项目可单独设版本预算，但未确认的数字不作为门槛。

## 已排除的做法（勿重复）

- 名义命令扫描（K04）；库内强策略短微调（K02）；`--init` 改 INIT_STD（K01）；多节点同/异权重拼接（K06）；跨任务起点迁移（K10）。
- **Sprint 链**（K25 §7）：终点打平、预算装不下 → 不做。
- **用 8-71 从候选里挑策略**（CLM:K26:select）：实测比 kit 自己的导出更差 → 候选只取 kit 的导出，8-71 只排段次、8-39 才是盲测。
- **checkpoint 写盘当掉速主因**（CLM:K25:iowrite 被 CEX:K26:iowrite 推翻）：0.06 MB/s，均摊 <0.002 s/iter。
- **单点瞬时 sps 当步速倍数**（CLM:K25:rate 被 CEX:K26:rate 推翻）：干净校准 1.83 s/iter；长跑 9.4 h 稳态 2.27–2.67 无衰减 → 掉速主导项是 **agent 自己的并发 eval**。

## 训练、评测、提交与入库

1. **轮询与实验设计。** 先查官方回执和知识库的支持证据、反例。开跑前在 `decisions.tsv` 记录假设、唯一改动、对照、起点 checkpoint、训练种子与步数、选择池与确认池、反证条件及预算。争议方案保留 GPT 评审原文及逐轮裁决；外部意见不是独立实证。
2. **训练与导出。** 用 `scripts/rl/validate_budget.py` 核对长训的预算和适用宿主。用 `duck-rl/.venv/bin/python` 调用 `train.py`；训练期间不另起仿真。`ts_eval.jsonl` 用于选择 checkpoint，`submissions/<label>/submission.json` 及 `.mlp.bin` 是冻结的候选，不是提交回执。
3. **同口径复验。** 对照和候选使用相同任务版本、程序参数口径、种子及计分方式。用 `duckbench simulate` 同池配对；选择池不能充当未见确认池。分别记录排位指标、完赛数、尾部统计及新增和救回的失败。相近结果按噪声处理。研究 Gate 与官方榜分开判定，不把诊断 Gate 恢复成用户未要求的统一提交条件。
4. **排位前对账。** 分别按唯一 attempt/entry ID 记回执、按策略工件与验收证据记有效版本。同一工件重导出或重复上传不增加版本数；未证有效记 `UNKNOWN`。另核对平台日配额、权重公开条件及单独上传授权。超时先查回执，不盲重试；不能公开权重时如实标记，不自行取消公开要求。成绩好坏都记录并轮换。
5. **收尾。** 记录官方回执、本地评测与决策，复用原有 `EXP → RUN / EV / RES → CLM 或 CEX` 证据链。区分观察、解释与待验证的跨域假设。走仓库规定的 KB 写入路径并跑 `scripts/kb/validate.py`，不手改生成图。即使未提交、失败或发现重复候选，也写回知识库。

## pstack 遵循性审计

依据是本机 `poteto-mode` 的 Hillclimb playbook、项目已采纳的[泛化版 Hillclimb 七条](../duck-rl/home/runs/steps_fall07_b0r1/pstack/gpt-campaign-consult-answer-2026-12-05.md)和实际决策产物。裁决：**部分遵循，不能认定端到端合规。**

| 检查 | 证据与裁决 |
|---|---|
| 固定口径、验证工具敏感性、保留反例 | 有 [K53](../duck-rl/kb/K53-steps-generalization-gate-v2-frozen-stratification.md) 的冻结分层、同策略正控、B0r1 反例和 Gate v2.1。主台账记录 A6-2 在 Gate 构建前启动、在评测前才冻结。属于启动顺序偏差 |
| 单变量、同起点、可归因 | A6/E1 有对照设计及台账。R1a 使用 fall07 起点；D3 从 E2a 继续且训练种子不同。两者成绩可比较，不能当作同起点的单变量复验，不能归因 “D3 组件” 或 “anti-stall” |
| 每轮证据与处置 | A7 保留 Q1–Q5 原文、Q1 重开和台账。两份 `decisions.tsv` 未找到 R1a、D3 决策行，不能认定已做独立挑战与事前登记。两份 Gate 都是 FAIL；D3 Gate 在上传前已有，R1a Gate 是事后诊断 |
| 资源互斥、委派与模型席位 | 有训练和评测产物，但未逐段核对锁日志、Worker 派单与实际席位。不把“技能已安装”或“GPT 回复已落盘”当作这些环节已执行 |
| 版本与回执对账 | Steps 补记 B0r1 回执，撤回按回执数判定超限；不据此认定有效版本数。K54 分列榜位和鲁棒性；结构化账本未改 |

## 下一轮

| 顺序 | 工作 | 完成判据 |
|---|---|---|
| P0 对账 | 按账号与赛事分别核对唯一回执、独立工件、有效性证据及上传授权；有缺口标 `UNKNOWN` | Steps 本轮仍不上传；不重新提交相同工件 S-N1 或 S-N2a |
| P1 Sprint | 用 S-N1 作在榜对照，先复用已有轨迹核对失时区段。先查冲线前速度瓶颈及前向 clip 的实际绑定，再从剩余因素挑一个做配对对照 | 能说清楚一条可反证机制及保留种子；无新信号或提交前置条件未满足则不上传并轮到 Wheel |
| P2 Wheel 与对抗赛 | Wheel 先诊断减速事件与接触连续性。对抗赛先用固定多对手、换边和同种子对局，核对结果是否只对 house bot 成立 | 每一站交付一条有对照的发现或负结果，把迁移条件和反例写进 KB，随后无论成绩如何继续轮询 |

本轮继续已授权的本地评测，不启动训练、不上传、不改 Gate 阈值或模型配置。

## 机制（别再靠记）

| 机制 | 位置 | 拦什么 |
|---|---|---|
| 运行时资源锁 hook | `~/.omp/agent/extensions/resource-guard.ts` | 训练存活时的并发计算 |
| 算力契约门禁（R1–R8 + **R11 台账累计 / R12 上限授权**） | `scripts/rl/validate_budget.py` | 用坏速率定时 / 欠分配 / 饿死假设 / **单段全过但台账装不下** / **agent 自己抬高上限** |
| 台账现算 | `python scripts/rl/validate_budget.py --status` | 余量为负时任何新段都过不了 R11（2026-11-29 实测：**−6.99 min**）|
| 诚实性 TTSR 规则 | `~/.omp/agent/rules/enforce-budget-contract.md` | 未验证的耗时估算与并发评测意图 |
| 流程与脚手架 | `~/.omp/agent/skills/long-horizon-resource-gate/` | 触发条件 + 六步流程 + 验收 |
| **外部建议必须有出处与原文**（政策 DEC:KB-POLICY-01） | 校验器 R9 + `~/.omp/agent/rules/external-advice-sourcing.md` + `kb/external/` | 没有原文引用/入库的外部建议 |
| **出处反幻觉闸** | `scripts/kb/verify_citations.py` | 出处不存在、标识符解析不了、只查标题不查作者 |
| **产物引用真伪审计** | `scripts/kb/refresh_refs.py` | KB 里的文件路径指不到东西、哈希没记、"说文件没了"却其实在 |
