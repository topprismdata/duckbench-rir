# DuckBench 轮询计划

目标：用不同赛事检验已有学习方法，记录可复验的跨域结论。榜位是结果，不是方法论证据。

## 现状

**Sprint R6（2026-12-12，取代下表启动时快照）**：官方 2.233 s，距目标 ≤2.1692 s 差 63.8 ms。DG-14 已结束；R5 A2R 因 SIGTERM 中断，不是阴性结果。[v4 冻结件（历史）](../experiments/sprint-r6-p0-2026-12-12/freeze/plan.md) 仅放行 P0；[P0 已收口](../experiments/sprint-r6-p0-2026-12-12/RESULTS.md)，撤回 38 ms 切换归因，P3 HOLD；**[当前生效方案 v5](../experiments/sprint-r6-v5-freeze-2026-12-12/plan.md)**（G09 恢复 DG-1 基线选择规则、配置 docstring 更正且行为字节未变、训练主机写实、TS 选带不新鲜已披露）；[P1 准入](../experiments/sprint-r6-p1-admission-2026-12-12/ADMISSION.md) 8 PASS / 2 BLOCKED / 0 CONFLICT（G05/G06，192.168.31.191 不可达）⇒ 训练未启动。其他赛事暂停。

**Sprint 收口（2026-12-17，所有者决策 c）**：接受 **2.217350 s**（attempt `4kbudvner71w`，官方第 3，达标线已过）；Sprint 不再开 R11，所有 Sprint 实验臂停止；H3 剩余路径（a 形态奖励 DG-13 零 ALIVE / b BC 装置门 DG-15 不可恢复 / c 新 donor 决策关闭）全部关闭，状态 `CLOSED_BY_OWNER_DECISION`（项目决策收口，非科学证伪）。记录：[`experiments/sprint-research-2026-12-16/CLOSEOUT-2026-12-17.md`](../experiments/sprint-research-2026-12-16/CLOSEOUT-2026-12-17.md)。零训练分钟、零提交、零 RUN decision；GPT 收口讨论（SPRINTCLOSE-1）已完成，裁决 CLOSE_WITH_OPEN_HYPOTHESIS，见 `CLOSEOUT-ARCHIVE-2026-12-17.md`。

旧 `NBPLAN-1` 仅留作历史，不再送审。更正：2.2287 s 是 DG-14 开发带 32–63 基线，不是确认值；2002–2385 未启用。本轮登记册 664 实体、563 关系。

| 赛事 | 已核实的官方结果 | 目前的决定 |
|---|---|---|
| Steps | [4.0831 s，第 1](https://duckbench.app/challenges/steps/attempts/rptnzds81vr8)，17/24 完赛，权重公开；2026-12-17 核对 live：记录持有者仍为 @topprism 4.08 s（#2 quacker 4.11） | 停止提交，暂不继续 R1b。[K54](../duck-rl/kb/K54-steps-triple-submission-chain-topk-variance-and-antistall-dose.md) 对上了 12-04 榜单观察至 D3 的 6 个已知回执，另核实 4 个更早回执 |
| Sprint | [**2.17 s，#1 of 12（2026-12-20 live；p15 `h777dr76ypoo`，2.1650885 s，24/24 完赛、worst 2.215，优于 99% of 103）**](https://duckbench.app/challenges/sprint/attempts/h777dr76ypoo)（K103；#2 quacker 2.169、#3 bonuck 2.171）；旧：2.22 s，#3（2026-12-17 核对 live）（收口接受 2.217350 s，24/24 完赛、worst 2.27）；当前记录 **2.17 s @quacker-yyc**；旧提交 hxzlzqhcks5n 2.233 s #4（DG-11R，2026-12-12）；前一份回执 2.27 s `dk3btg8dotam`（**同一 r48 权重字节**，换算锚点） | 本地 384 种子确认带（ghb-win，seeds 472–855，**官方同形板分** = 16 panel × best-12/24 的均值）**2.2318** vs r48 分母 **2.2701**：per-panel 差 **−38.3 ms**、bootstrap CI [−41.0,−35.6] 不跨 0、**16/16 panel 改善**、配对逐种子中位差 **−41.0 ms**（376/384 更快）、**跌倒事件 424 vs 273**（两侧 0 DNF）；**换算首次在同一策略字节上闭合**：r48 本地 2.2701 / 官方 2.270（−0.1 ms），DG-11R 本地 2.2318 / 官方 2.233（+1.2 ms）⇒ **本地面板对官方无检出偏差**（官方自身 24 种子抽样 sd ≈ 4.7 ms，两个 offset 都在噪声内），按锚点外推 2.2317 实测 2.233；⚠️ **勿用 pooled 统计**（384 种子合并取最快 12 个：2.2437 / 2.2134）做换算——它不是官方指标，K72 §2.1 有更正记录。距记录 +63 ms、距第 3 名（astro 2.22）+13 ms。回执与换算见 [K72](K72-sprint-dg11r-official-receipt-and-local-official-conversion-2026-12-12.md)；E12 2×2 裁决见 [K64](K64-sprint-hinge-2x2-adjudication-and-official-receipt-2026-12-11.md)；多相位零训练克隆等价门禁 **G0 = NOT_EVALUABLE**（见 [K65](K65-g0-clone-equivalence-gate-2026-12-11.md)），**LAUNCH_ONLY 训练仍 BLOCKED**；网络加宽 DEFERRED。**2026-12-12 追记（本轮现状）**：① 上一轮 8 条箱上臂（tw_/cu_ 各 2–3 个 checkpoint）在 472–855 的注册口径结算里**无一优于 r48 基线**（CI 全在 0 以上，最好 +2.6 ms，最差 +78.6 ms）；唯一胜出的是 Mac 训的 DG-11R 导出 **−37.9 ms [−41.0,−35.6]，16/16 面板**；**步数预算混淆**须随数字走（箱上 60 min 只训 10.3–32.0 M 步 vs Mac MLX 59.4 M ⇒ 等墙钟少 1.9–5.8×；即便步数可比的 cu_zero 仍差 +2.6 ms），**host / learner / 配方不可分**，不写成"箱不可行"。② **DG-14**（导出 move 末层 1806/197896 参数的黑盒 ES，dev 带 32–63，population 32×150 代 = 4800 次 dev 评估）已按 GPT 两轮协议评审修订后开跑（**串行**：串并行等价对照 6 次挂 3 次；σ∈[0.005,0.09]；best-16-of-32；硬可行性闸；单次评估 120 s 上限——突变策略曾让仿真器空转 362 s）；**确认带改为未触碰的 2002–2385**（472–855 已被读 22 次且用它挑过 checkpoint ⇒ 降级为描述性对照；已用种子并集 0–63/72–871/1000–1255 = 1119 颗，另有探针种子 2000–2001 已仿真，故确认带取紧贴其上的连续 384 颗，规则与并集见 K73 §4b.1）。③ **DG-11R 归因不是单变量**：r48 29.2 M 步/30.3 min vs DG-11R 59.4 M/60.4 min，无纯 60 min `w_smooth 0.1` 对照 ⇒ 38 ms 不能拆成"配方"与"预算"。④ 本轮记录与工件入仓：commit `976a96c12e` + `0fcccc0166`，[K73](K73-sprint-dg14-black-box-search-and-arm-settlement-2026-12-12.md)、证据包 `duck-rl/kb/evidence/sprint-{arms-472-855,dg14-search}-2026-12-12/`、GPT 评审原文 `kb/external/gpt-dg14-review-r{1,2,3}.raw.md`；`validate.py` 0 errors、closeout selfcheck **256/256**；**2026-12-17 收口：现役 2.217350 s（attempt `4kbudvner71w`，官方 #3），接受并停机，见 [`CLOSEOUT-ARCHIVE-2026-12-17.md`](../experiments/sprint-research-2026-12-16/CLOSEOUT-ARCHIVE-2026-12-17.md)** |
| Saucer | [**65.86 rpm，榜 #1（live 记录持有者 = @topprism）**](https://duckbench.app/challenges/saucer/attempts/d3d1t889953h)（a6 工件，2026-12-09 提交，better than 92% of 25 attempts）；轨迹：a5 65.3576 rpm 12-04 登顶 → quacker-yyc 65.45 rpm 12-08 夺回 #1（本账号当日落到 #2）→ a6 65.86 rpm 12-09 夺回 #1；2026-12-10 核对 live；2026-12-17 核对 live 不变（#2 quacker-yyc 65.45） | 本轮不提交；保留角动量和接触证据。近期回执数不代表有效版本数 |
| Wheel | [**5.08 s，#3 of 5（2026-12-17 核对 live）**](https://duckbench.app/challenges/wheel/attempts/lko98p6zbtvt)，23/24 完赛、worst 15.00；记录 **4.53 s @quacker-yyc**；#2 shpq 4.60；r37c `h6yclfb3kvkv` 5.15 s 未上板；旧记录 `j923hn213ltn` 5.2483 s（2026-12-10） | 夜臂 wheel-c2-signed5（12-21 夜，冠军暖启 + signed_progress COEF=5 + 80min）**FAIL 关闭**：冻结门 8-39 best-16-of-32 = 5.191 vs champ 同种子 5.15875（劣于暖启自身，亦劣于官方 5.085）；导出 pin mv_f71080788280 为阴性结果件，不提交。再攻须换方向（更长预算/新初始化/别的项族），本臂不重复（NIGHT-STATUS 12-22 晨检） |
| Cliff | **2473，#1 of 4（2026-12-17 live）**，entry `2l2va58de560` v8（28–0–0）；#2 @quacker-yyc 2073 | final5 冻结（2539 提交时 → 2473 已收敛）；final6 未提交（模板边界） |
| Wobbly Raft | **1943，#1 of 7（2026-12-17 live）**，entry `bfro33g9ckxd` v8（24–0–4，非 provisional）；#2 @quacker-yyc 1901 | sp4 冻结（2090 provisional → 1943）；停训观测 |
| Sumo | **1544，@topprism v13（entry `daf6gtwlixh1`，12-20 22:20Z 提交 CTRL.final，首赛 1–2–0）**；#1 @rosclaw 1806±20（13 raw moves + 4 senses）；R5 收口见 K104 | **R6（12-21，owner「全力 sumo」指令，K107-K113）**：rawfix/eg1/league1/bc1/push-release（P=0.938 差线）/sense 绑定（ba60sense，12-22 屏 camper Δ−0.070 P=0.107、hard Δ−0.031 → FAIL，[K117](K117-2026-12-22-sumo-r6-ba60sense-screen-fail-route-closed.md)）全关；fresh 池推进至 **1148+**；再攻需全新机制假设+预注册+池；K108-K113 实体注册债未清 |
| Egg Run | **1170，#4 of 4（2026-12-17 live）**，@topprism v3（3–388–11）；#1 @quacker-yyc 1665 | 历史 entry；无新训练授权；未开发 config |
| Mama's Brood | **1452，@topprism v4（2026-12-22 15:18 CST 实测）**，entry `u8872m104rom`（1–3–1，约 1 场/小时）；v3 `x6wq7yg2msam`（1408）提交前已归档；#1 @quacker-yyc 1661 | **A′ 已执行**（12-22 11:28，7c20289）：x15_seekraid_08 合并 55.47%，门表如实 G1 PASS / G2 FAIL / G3 FAIL / G4 FAIL；pstack 五轮全 AWC，R5 两阻断由 owner 批准解除；max_submit_calls=1 已消费。B′ 两轮用尽无臂晋级（r19 全 ≤52%；r20 50/48/64-tie/22%）→ 线 CLOSED（[K115](K115-2026-12-22-brood-r1-closeout-and-bprime-exhausted.md)） |
| Seesaw Race | **1558，#1 of 3（2026-12-20 live）**，@topprism v4 RL 移植（13–12–5）；#2 @quacker-yyc 1542、#3 @scrooge 1523；旧：v2 1218 #3（12-17，见 K92） | RL 移植 p0 守擂（K92）；续训三形态未改善，继续训练线已关闭；守擂由 ladder 自行发生 |
| gpu-rush | **不在官方赛事列表**：`duckbench challenges` 10 项无 gpu-rush，`/challenges/gpu-rush` HTTP 404（2026-12-17）；官方 skill.md `version: 0.3.87` 与本地 CLI 0.3.87/kit 1.31.2 一致（无版本变化） | K78 重开前提不成立且赛事不可达；保持 CLOSE，不计训练失败次数；见 [K80](K80-2026-12-17-live-reconciliation-and-gpu-rush-offline.md) |
| Hurdles、Turntable | 不在当前赛事列表 | 保留历史证据，不排进轮询 |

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

## 轮次台账（每轮收口 = 一轮 GPT 总结讨论；见 `kb/SOP-round-close-gpt-v2-2026-12-17.md`（v1 `kb/SOP-round-close-gpt-2026-12-12.md` 保留为不可变历史））

| 轮次 | 日期 | 主题 | 预注册判据 | 裁决 | 入册位置 |
|---|---|---|---|---|---|
| R1–R3 | 2026-12-10/11 | 杠杆映射、Sprint 网络侧知识、多相位干预确认 | 各自包内登记 | CONFIRM/REVISE/FALSIFY 混合 | `kb/K58`、`kb/K63`、`kb/external/gpt-*-r3*.raw.md` |
| R4 | 2026-12-12 | DG-14 归因框架（刹车/节奏/盆地） | 因果识别分级 | 刹车 A2 NOT IDENTIFIED；节奏 A3 HYPOTHESIS；盆地 A3 NOT ESTABLISHED | `kb/K73 §4c`、`kb/external/gpt-dg14-review-r1.raw.md` |
| NBPLAN-1 | 2026-12-12 | NotebookLM 接入定位与门禁 | GO_WITH_GATES 四问 | GO_WITH_GATES（发现层定位；选 (b) 精选包；12 探针门槛；四条 DEAD_END） | `duck-rl/docs/notebooklm-plan-gpt-verdict-v1-2026-12-12.md` |
| **R5（GPT 裁决已取得，2026-12-13；取代「待讨论」）** | 2026-12-12 | A2R 中断、DG-14 终局、同权重拆实例对照 | DG-1 五项装配判据不变；DG-14 dev ≥10 ms | DG-14：`SEARCH_NEGATIVE_AT_BUDGET`（150 代，0/4774 达门）；DG-1：`INVALID`（train_s 472.1，未完成 30 min），假设未决。**GPT R5CLOSE-1 裁决（2026-12-13）：CLOSE_WITH_OPEN_HYPOTHESIS**（进线段可学习性保留，下一轮重心转向新 donor） | [R5 咨询包](../duck-rl/docs/sprint-r5-closeout-gpt-consult-packet-v1-2026-12-12.md)；[裁决原文](../duck-rl/docs/sprint-r5-closeout-gpt-verdict-v1-2026-12-13.md)（sha 05eda6f0…，同字节 .raw.txt） |
| **W1 Wheel r37（2026-12-17 GPT 收口 WHEELR37-1 / K79）** | 2026-12-12 | E1/E2 θ-链 + 冻结门 G2 + 双参照第二腿 + G3 H/F 池 + 代码代次审计 | G2：S 8-39 配对 Δ̄ ≤ −0.084 s 且 paired-t 95% CI upper < 0（参照 bg_212）；G3：H 128-191 → F 256-319 方向门 Δ̄ < 0（参照 E0 匹配步数），全 DNF 披露 | **G2 PASS**（Δ̄ −0.1169，CI [−0.2010, −0.0327]，27/32 更快）；**G3-H PASS**（Δ̄ −0.3594，t-CI 含 0 / bootstrap 不含 0 并列披露）；**G3-F FAIL**（Δ̄ **+0.2463**，链在 F 池更慢，剔除参照 DNF 后 +0.3813）；第二腿并报（Δ̄ −0.0688 < 0.084 s 实质门槛）；E0 参照经审计与重建判为行为等价匹配对照（非字节一致）→ **GPT WHEELR37-1：CLOSE_WITH_OPEN_HYPOTHESIS**（G2 CONFIRM、G3-F FAIL、机制 OPEN、r37 链 STOP、不晋级不新训；F 池分解 +81.25/+294.06/−129.06 ms 见 K79） | [K75](K75-wheel-r37-chain-frozen-gate-pass-and-dual-reference-2026-12-12.md) · [K79](K79-2026-12-17-wheel-r37-gpt-closeout-errata-and-fpool-decomposition.md) · [裁決原文](../duck-rl/docs/wheel-r37-closeout-gpt-verdict-v1-2026-12-17.md)（sha 9280e377…，欠账 `DEC:wheel:r37:gpt-round-debt` 由 `CLM:wheel:r37:gpt-verdict` SUPERSEDES） |
| **Sprint 收口轮（R9※ / R10※ / P0–P4）** | 2026-12-16/17 | 零训练探针 P0 DG-4 / P1 DG-5 / P2 DG-8 → P3 DG-13 / P4 DG-15；所有者收口决策 c；GPT 总结讨论 SPRINTCLOSE-1 | 各探针 prereg 判据（梯度门/装置阳性对照门）+ SOP §2 五项 | **CLOSE_WITH_OPEN_HYPOTHESIS**（GPT SPRINTCLOSE-1）：R9 CONFIRM（HOLD，已测范围关闭）/ R10 INCONCLUSIVE（INCONCLUSIVE_AT_DOSE、BUDGET_CLOSE、假设 OPEN_UNTESTED；R7 DENY→OWNER_OVERRIDE 已披露）/ P0–P4 CONFIRM（H1 UNRESOLVED、H2·H4 DEAD_TESTED_SCOPE、H3(a) NO_ALIVE_IN_TESTED_CANDIDATES、(b) NOT_EVALUABLE_INSTRUMENT_CANNOT_RECOVER、(c) 及全路径 `CLOSED_BY_OWNER_DECISION`；H3_GLOBAL_FALSIFICATION: NOT_ESTABLISHED） | [CLOSEOUT-ARCHIVE-2026-12-17.md](../experiments/sprint-research-2026-12-16/CLOSEOUT-ARCHIVE-2026-12-17.md)、[CLOSEOUT-2026-12-17.md](../experiments/sprint-research-2026-12-16/CLOSEOUT-2026-12-17.md)、`RESULTS.md` P0–P4；**GPT 裁决原文** `duck-rl/docs/sprint-closeout-gpt-verdict-v1-2026-12-17.md`（sha 4ed991de…）/ `kb/external/sprint-closeout-gpt-verdict-v1-2026-12-17.raw.md`（sha 325cd650…），咨询包 `duck-rl/docs/sprint-closeout-gpt-consult-packet-v1-2026-12-17.md`（sha ff74f3d1…） |
| R7 新 donor + finish 装配（dg11r_sc60 → r7_dg11r_finish） | 2026-12-13/14 | 新 donor 筛选（Phase A）+ finish handoff 30 min（Phase B） | 装配增益 ≥20 ms 且 CI 下界 ≥ −20 ms 且 dwell 缩短（EXPLOIT）；否则否证 | **FALSIFY / NOT CONFIRMED**（+17.0 ms < 20 ms 门，31/32 更快，dwell 缩短；disconfirming condition 触发）→ HOLD；GPT 裁决 FALSIFY（marker R7-FINISH-1，ACT-7d330477 SETTLED） | `experiments/sprint-r7-donor-2026-12-13/`、`duck-rl/kb/evidence/r7-dg11r-finish-2026-12-13/{verdict_r7-dg11r-assembly.txt,reviews/gpt-verdict-r7-finish-1.md,panels}`、`experiments/NIGHT-REPORT-2026-12-14.md §7` |
| R65 nightly smooth005（w_smooth 0.1→0.05） | 2026-12-14 | 单 move 续训（40 min → 被弃后跑满，含两次 VOID 崩溃/放弃） | confirm 面板 400-423 配对 delta ≥ 0 ⇒ FALSIFY | **FALSIFY**（更正后 panel：warm-start 2.2775 vs trained 2.2810，配对 **+3.5 ms**；in-loop +16 ms）；GPT 更正裁决 FALSIFY（`gpt-verdict-r65-settle-CORRECTED.raw.md`；S8 撤回自比较无效读数） | `experiments/sprint-r65-night-2026-12-14/{CORRECTIONS-2026-12-14.md,gpt-verdict-r65-settle-CORRECTED.raw.md,r65best_confirm_400-423.json}` |
| R8-dg12（w_smooth 0.05→0.0，剂量梯第三点） | 2026-12-14 | 单 move 续训 30 min（CPU，seed 1208）；面板 8-39 vs dg11r | EXPLOIT：≥10 ms；EXPLORE：某段中位 ≤ −15 ms 且无回归；否则 HOLD | **FALSIFY**（+44 ms 配对中位，31/32 更差，32/32 完赛，27 falls；TS 100-115：2.26 → 2.28）；GPT 裁决 FALSIFY（ACT-820060b9 SETTLED，`RES:sprint:r8-dg12-hold`） | `experiments/sprint-r8-dg12-2026-12-14/{prereg.md,gpt-verdict-r8-settle.raw.md}`、`experiments/r8-dg12-proposal.json`、`duck-rl/configs/sprint/dg12_smooth_zero.py` |
| R9 clip 双臂（forward clip 2.5→2.8） | 2026-12-14/15 | 收敛端续训对照 A vs B，面板 8-39 | B−A<0 且 B 胜现任（EXPLOIT）；A 胜现任（DOSE） | **HOLD**（B−A 配对中位 +9.0 ms 单节点 / +10.5 ms 装配；A 零改动续训也退化）；GPT 裁决 CONFIRM（CLOSED_TESTED_SCOPE） | `experiments/sprint-r9-clip-2026-12-14/{prereg.md,RESULT.md,panels/}`；口径见 CLOSEOUT-ARCHIVE §2 |
| **2026-12-15/16 cliff/wobbly/wheel/sumo 赛果入册（K77）→ GPT 收口 CAMPAIGN1216-1（K78）** | 2026-12-15/16 | cliff 自博弈 final2..final6（榜一 2539）；wobbly sp1..sp4（榜一 2090）；wheel-r37c（G2 PASS，hidden 5.15 未上板）；sumo fc1/ba120（双 REJECT）；gpu-rush 探针（资产阻断） | 各轮预注册门禁 | cliff 双门模板成立（final5 2539）；wobbly sp4 过门 #1；wheel 本地改善未转化（hidden 5.15 vs 5.08 现役）；sumo camper 腿 FAIL 转保守；gpu-rush 无法运行。**GPT 收口（2026-12-17，CAMPAIGN1216-1）**：`CLOSE_WITH_OPEN_HYPOTHESIS`——cliff CONFIRM（final6 改记 TEMPLATE_BOUNDARY_OBSERVED）、wobbly REVISE（hard 门 47→46 阈值漂移，原门 FAIL）、wheel CONFIRM（仅历史基线 G2，现役晋级未过）、sumo FALSIFY（同意转保守）、gpu-rush CLOSE_WITH_OPEN_HYPOTHESIS（资产阻断）；欠账已由 `CLM:campaign:2026-12-16-rounds-gpt-verdict` SUPERSEDES | `kb/K77-2026-12-16-campaign-results-cliff-wobbly-wheel-sumo.md`、`kb/K78-2026-12-17-rounds-gpt-closeout-and-errata.md`、各 `experiments/*/RESULTS.md` |
| R10 formative clip bounded probe | 2026-12-15 | 双臂 formative clip 2.5/2.8，暴露门四判据 | 暴露门（≥10⁴ transitions / ≥25% updates / ≥20% episodes / E_B≥0.01） | **INCONCLUSIVE_AT_DOSE**（基础+追加均近零暴露）；GPT 裁决 INCONCLUSIVE / BUDGET_CLOSE / OPEN_UNTESTED；R7 DENY→OWNER_OVERRIDE | `experiments/sprint-r10-facechange-2026-12-15/{PREREG.md,RESULT.md,OVERRIDE-2026-12-15.md,gpt-review-*.md}`；剂量见 CLOSEOUT-ARCHIVE §3 |
| **Sprint p15 收口（K103，2026-12-20）** | 2026-12-20 | p15-finish-cont 45 min `--resume p14 last.pt`（单变量=更多步数） | 结果前冻结：8-39/40-71 两面板 best-half bootstrap CI 不跨零（方向快）+ DNF 如实；全过才提交 | **PASS + 提交 #1**（8-39 −5.10 ms CI [−8.31,−4.28]；40-71 −5.49 ms CI [−7.18,−4.83]；attempt `h777dr76ypoo` 2.1650885 s，24/24，rank 1 of 12）；GPT 收口（SPRINT-P15-CLOSE-1）：**CONFIRM**，竞争目标 ACHIEVED，训练链 CLOSED_AT_P15，p16 HOLD；REQUIRED：20 条历史引用漂移独立修复（OPEN_INTEGRITY_DEBT，禁止批量换哈希） | `kb/K103-2026-12-20-sprint-p15-official-1.md`、`experiments/seesaw-rl-2026-12-19/`（回执 JSON、榜快照、RESULTS.md） |
| **Sumo HE R5 收口（K104，2026-12-20）** | 2026-12-20 | CTRL vs R1 各 60 min 串行（seed 1201，MLX）+ SELECTION 132–167 判据（FINAL 232–263 未开） | G1 camper ≥113/144 且 ≥ba60；G2 hard ≥121/144 且 ≥ba60；G_research：anomalies ⇒ NOT_EVALUABLE | **无合格臂/无提交/FINAL UNOPENED**（CTRL 109/117，R1 77/94；CTRL hard 3 anomalies、R1 hard 1）；研究裁决 **NOT_EVALUABLE**（非 raw-host 退化）；GPT 收口（SUMO-R5-CLOSE-1）：**CLOSE_WITH_OPEN_HYPOTHESIS**；修订：raw host 已实际检验并见明显不利描述性结果（R1 camper −32 hp 但少摔 7 次），正式判据仍 NOT_EVALUABLE；仅允许存量工件离线诊断（裁决 §5.2） | `kb/K104-2026-12-20-sumo-r5-closeout.md`、`experiments/sumo-2026-12-20/RESULTS.md` |
| **Brood R1 收口（K115，2026-12-22）** | 2026-12-21/22 | A′ 诚实账面提交（x15_seekraid_08，门表如实）走 pstack 五轮栈；B′ 两轮上限（r19 acquire 簇 / r20 组合+治理回装） | G4 ≥60% 且 strictly > 基线 64%；提交须五轮 AWC + owner 解除 R5 两阻断 | 提交 entry `u8872m104rom`（1452，12-22）；B′ 无臂晋级（r19 全 ≤52%、r20 最高 64% tie）→ 线 CLOSED；b4_noraid 22% 量化 raid 净贡献 | `kb/K115-2026-12-22-brood-r1-closeout-and-bprime-exhausted.md`、`brood-r1/`（全套已入库 6507784/85a20b4） |
| **Sumo R6 sense 屏（K116/K117，2026-12-22）** | 2026-12-22 | ba60-sense（opp_vel05 外推 push 门）fresh 1116-1147 双面板 paired，预注册冻结先于跑池 | camper Δ>0 且 P≥0.95 且 hard Δ≥−0.03（单次检验） | **FAIL 关闭**（camper Δ−0.070 P=0.107 / hard Δ−0.031 P=0.274）；QC：holdout lift 仅 +6~13%，外推噪声 ≈ 2× 门余量；fresh 池推进至 1148+ | `kb/K116-2026-12-22-sumo-r6-oppvel-sense-artifacts-and-qc.md`、`kb/K117-2026-12-22-sumo-r6-ba60sense-screen-fail-route-closed.md`、`experiments/sumo-2026-12-21-r6/screens/{prereg_ba60sense.md,results_ba60sense_1116_1147.json}` |

## 下一轮

| 顺序 | 工作 | 完成判据 |
|---|---|---|
| P0 对账 | **2026-12-17 live 对账已完成（K80）**：10 赛事 leaderboard/result 复核（Cliff 2473 #1、Wobbly 1943 #1、Sumo 1530 #5、Wheel 5.08 #3、Sprint 2.22 #3、Saucer/Steps #1、Egg/Mama's/Seesaw #4/#4/#3）；gpu-rush 不在官方列表（404，保持 CLOSE）；原始捕获 `experiments/live-reconciliation-2026-12-17/`。**剩余缺口标 `UNKNOWN`**：当前账号日配额/上传授权未核实；轮换提交后的「独立工件 ↔ 有效版本」逐条绑定未逐项重做 | Steps 本轮仍不上传；不重新提交相同工件 S-N1 或 S-N2a |
| P1 Sprint | **2026-12-17 已随收口关闭（不再授权；重开需新证据 + 新 prereg）**。原记录：未授权。准入已核：**8 PASS / 2 BLOCKED / 0 CONFLICT**——G05 断连存活与 G06 Mac→Linux 等价登记 BLOCKED（唯一登记的 Linux 训练机 `192.168.31.191` 当前 ping down / ssh closed；win187/dell58 虽可达但是 Windows，kit 的 uv 环境只声明 darwin/arm64+linux ⇒ 不能跑 train.py）；G09 的 v4 冲突已由 **v5** 解决（删 `--ts-select last`，恢复 DG-1 预注册的基线 `TS_EVAL select="best"`/选带 100-115，并把「禁择优」改写为可判定版：只许在预注册选带上按基线机械 best-by-TS 选择，禁止在 8-39/2002-2385 上择优、禁止事后重选）。[准入记录](../experiments/sprint-r6-p1-admission-2026-12-12/ADMISSION.md) · [v5 方案](../experiments/sprint-r6-v5-freeze-2026-12-12/plan.md) | 冻结门要求 10/10 PASS 才启动训练 ⇒ **训练未启动**。解锁须：`192.168.31.191` 可达后实测 systemd-run 断连存活并审计 SIGTERM 发送者 + 登记 learner 后端/版本/精度/并行数/步数速率。TS 选带 100-115 **不新鲜**（16/16 在历史池 72-871 内），只作 in-loop 选择、不承担测量职责；8–39 只作比较；2002–2385 仍封存。未达 ≤2.1692 s 不切赛事 |
| P1b Sprint·结构对照 | 旧 B 是 DG-11R、旧 C 是 r48，38 ms 归因撤回。t≥1.8 同权重拆分在两个开发带的 DG-11R 上均为 0 ms。[P0 结果](../experiments/sprint-r6-p0-2026-12-12/RESULTS.md) | 按冻结分支停止扫描；机制未证，不解锁 P3 |
| P0b 引用漂移治理（SPRINT-P15-CLOSE-1 REQUIRED） | **已完成（K105，2026-12-20）**：A 类 20 条 K92 实体（21 字段）旧 sha `964da850…` 绑定到按内容锚点重建的历史快照 `experiments/seesaw-rl-2026-12-19/RESULTS.pre-p15-append.sha964da850.md`（sha 逐字节等于旧记录值；git 历史无 964 blob）；B 类 9 条 K103/K104 实体（11 字段）旧 sha 逐 commit 绑定 git blob（6ac2a18→6087cd0→8cf65e0→94ccf6b）。台账 `K92-version-binding-2026-12-20.json`；**未批量替换哈希**（20 条 964 引用仍保留原值，refresh_refs 仍报 drift）。Sumo §5.2 离线诊断见 K106（OPEN-02/03 更正 + 转移矩阵/分桶/轨迹/曲线/bootstrap）。 | 每条 drift 有版本绑定记录、validate 14 ERROR 不变 ✓（1002 实体/981 关系） |
| P2 Wheel 与对抗赛（暂停） | Wheel 保留减速与接触诊断；对抗赛保留固定多对手、换边和同种子对局设计 | Sprint 达标前不启动 |

R5 的本地训练授权不沿用至 R6。R6 P0 仅执行零训练模拟，未提交排位。

## 机制（别再靠记）

| 机制 | 位置 | 拦什么 |
|---|---|---|
| 运行时资源锁 hook | `~/.omp/agent/extensions/resource-guard.ts` | 训练存活时的并发计算 |
| 算力契约门禁（R1–R8） | `scripts/rl/validate_budget.py` | 用坏速率定时 / 欠分配 / 饿死假设 |
| 诚实性 TTSR 规则 | `~/.omp/agent/rules/enforce-budget-contract.md` | 未验证的耗时估算与并发评测意图 |
| 流程与脚手架 | `~/.omp/agent/skills/long-horizon-resource-gate/` | 触发条件 + 六步流程 + 验收 |
| **外部建议必须有出处与原文**（政策 DEC:KB-POLICY-01） | 校验器 R9 + `~/.omp/agent/rules/external-advice-sourcing.md` + `kb/external/` | 没有原文引用/入库的外部建议 |
| **出处反幻觉闸** | `scripts/kb/verify_citations.py` | 出处不存在、标识符解析不了、只查标题不查作者 |
| **产物引用真伪审计** | `scripts/kb/refresh_refs.py` | KB 里的文件路径指不到东西、哈希没记、"说文件没了"却其实在 |
