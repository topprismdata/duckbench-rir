# Sprint 冲冠军 · 现状总结与下一轮计划（R5 收口轮，2026-12-12）

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 Sprint 从官方 2.233 s 推到 ≤2.169 s（榜首），本轮先把「进线段能否靠多相位结构拿回来」这件事收口。

**Architecture:** 三条并行线 + 一个控制面。控制面是 Mac 上的 `duck-rl/tools/fleet.py`（注册表/status/panel/fetch + 追加式账本）；执行面是 ghb-win（黑盒 ES 搜索 + CUDA 训练）与 ghb-dell（官方 CLI 面板农场，与 ghb-win 同种子逐字一致）。知识面是 `kb/` 登记册（653 实体/552 关系，validate 0 errors / selfcheck 292/292 / sweep PASS），外部评审是 ChatGPT relay。

**Tech Stack:** Python 3.12（`duck-rl/.venv`）、MLX 训练（Mac）、官方 `duckbench@0.3.87` CLI（node + mujoco.wasm）、PowerShell-over-SSH（Windows 两台）、NotebookLM CLI 0.8.7、ChatGPT relay。

**Spec:** `kb/SOP-round-close-gpt-2026-12-12.md`（每轮收口必须做一轮 GPT 总结讨论并入册）、`docs/decisions/2026-12-11-sprint-post-A3-gates.md`（DG-1 预注册判据）、`kb/K74-sprint-finish-segment-structure-free-weights-irrelevant-2026-12-12.md`（本轮实测）。

## Global Constraints

- **未达 ≤2.1692 s 不得切换赛事**（用户 2026-12-11 指令）；本计划内不切赛事。
- **每轮有新读数的实验收口必须完成一轮 GPT 总结讨论**，裁决逐字落盘并登记 `ART:`（SOP 卡）。
- **训练侧指标不得作装配效果证据**（`ret`/`success`/`metric@end` 在装配退化 0.8 s 时仍完美，K70 §5）。
- **确认带 2002–2385 只打一枪**；dev/选带不得与别的战役选带重叠（8–39 与 DG-14 的 32–63 重叠、456–471 已被 A2/A3 用过）。
- **跨机器不得比 <10 ms**（node 大版本不同）；基线与候选必须同机同种子。
- **多相位装配必须写清 moves 是「一个实例跨节点」还是「多实例切换」**（后者 ≈38 ms，K74 §1b）。
- **GitHub 推送**：只推本分支 `g0-clone-equivalence`；不提交 `budget-ledger.jsonl`、`sn_launch_seg.py`、他人 `configs/programs/logs`、`.venv`、`.runtime/`。
- **资源互斥**：训练臂运行期间，**不得在训练机上跑任何 agent 侧评测**（K25 的教训：并发评测偷走 CPU，5.5 h 链只跑出 2960/3631 迭代）；训练机用 `scripts/rl/run_with_lock.sh` 起臂，评测全部派到 ghb-dell / ghb-win。
- **验收带纪律**：8–39 是**比较带**（官方 check 带），可反复用于臂间比较，但**不得据此宣称确认**；472–855 已因被读 22 次降级为描述性对照（K73）；**确认带 2002–2385 只对通过 dev 门的候选打一枪**。
- **只认装配、不认单节点**：DG-1 明文「never accept on a single-node drive gain」——只有装配后的读数能裁决一个臂。
- **每个数字都要有出处**：门槛 20 ms / CI −20 ms 出自 DG-1 预注册；面板分辨率 ≈7 ms（九权重扫描极差，2026-12-12 实测）；跨机确定性 32/32 逐字一致（同日实测）；38 ms 实例切换成本（同日实测，K74 §1b）。

## Review Focus

- **装配 vs 训练混淆**：若只报训练侧曲线而未跑装配面板，判 FAIL（最易发生）。
- **策略实例切换**：装配若把同一权重拆成两个 move 条目，读数会凭空多 38 ms。
- **选带污染**：新臂的 TS 选带必须与既有战役选带不重叠，否则其「最好 ckpt」不可信。
- **陈旧暂存/陈旧产物**：面板上传前必须清空暂存目录；臂日志被覆盖前先改名留档。
- **登录态轮换**：NotebookLM 会话与 SSH master 都会过期，重试须先重建再重试，不得把 AUTH 失败当成实验失败。
- **尾部假象**：只看 best-half 会把「只在快尾变快、逐 seed 中位数不动」的形状变化读成进展（K69 的 16 ms 截断增益就是这么藏住的）；判定必须同时看全 rank 配对与逐 seed delta 中位数。
- **分段不可加**：drive 变快会让 finish 继承更快的入场状态，因此 38 ms / 37 ms 两段缺口**不可相加**；只有装配后的读数算数。

---

## 现状总结（截至 2026-12-12 11:20）

| 项 | 读数 | 出处 |
|---|---|---|
| 我方官方成绩 | **2.233 s**（attempt `hxzlzqhcks5n`，#4/12，24/24 完赛，worst 2.28） | K72 |
| 当前榜首 | **2.169 s** @quacker-yyc（10 个 raw move，16 节点） | K63/K70 |
| 缺口 | **64 ms** | 计算 |
| 我方结构 | 单节点 1 个 move（run + recover） | K72 |
| 冠军结构 | @quacker-yyc 10 个 raw move；@bonuck 3 个 walk-stand move（2.171） | K70 |

**本轮（2026-12-12）新增实测**

| 测量 | 读数 | 结论 |
|---|---|---|
| 零训练结构对照（.58，32–63） | 单节点 2.229 / 同权重跨节点 2.231 / **同权重拆两个 move 条目 2.269** | 交接免费，但**换策略实例 ≈38 ms** |
| finish 权重伪证器（8–39，9 权重） | 全部 2.270–2.277（极差 7 ms），32/32 完赛 | 进线段**不是节点指派问题**（负知识） |
| DG-14 黑盒 ES（ghb-win） | gen136/150，逐代最好 2.2379–2.2529，σ 0.09，evals 4385 | 预注册门（dev ≥10 ms）**目前为负** |
| DG-1 A2R（Mac MLX） | 起点 best-8-of-16 2.26 → 当前最好 2.25（100–115 选带） | 30 min 预算内未见 ≥20 ms 信号；臂仍在跑 |
| NotebookLM | GO_WITH_GATES 落地；六问产出三候选机制，与仓内既有队列（DG-5/DG-7/DG-11）重合 | 定位为发现层，不作证据源 |

**已建成的可复用资产**：`duck-rl/tools/fleet.py`（三机控制面，14 测试）、`duck-rl/tools/a2r_assembly_verdict.py`（装配判定器）、`kb/SOP-round-close-gpt-2026-12-12.md`（收口 SOP）、`duck-rl/docs/sprint-r5-closeout-gpt-consult-packet-v1-2026-12-12.md`（R5 咨询包已预写）。

---

## Task 0: R5 收口轮（本轮必做，SOP 首执行）

**Files:**
- Modify: `duck-rl/docs/sprint-r5-closeout-gpt-consult-packet-v1-2026-12-12.md`（填 §1.3/§1.4/§2 的实测格）
- Create: `duck-rl/docs/sprint-r5-closeout-gpt-verdict-v1-2026-12-12.md`（GPT 原文逐字）
- Create: `duck-rl/logs/r5-gpt-reply-2026-12-12.txt`（原始回复）
- Modify: `kb/data/knowledge.jsonl`、`kb/data/relations.jsonl`、`kb/README.md`（登记 `ART:` 与结算记录）

**Interfaces:**
- Consumes: A2R 臂最终日志与装配面板 JSON；DG-14 终局；`kb/K74-*.md` 的 §1/§1b/§2。
- Produces: `ART:SPRINT-R5-GPT-VERDICT-V1`（逐字+sha256）、`CLM:sprint:r5-verdict`（我方处置）。

- [ ] **Step 1: 取 A2R 臂终局并判定装配**（依赖 Task 2 的读数；先按 Task 2 产出）
- [ ] **Step 2: 填 R5 咨询包 §1.3 / §1.4 / §2 三张表**（不得留「待填」；读数须带机器/种子带/口径）
- [ ] **Step 3: 投递 GPT**（relay 线程 `竞赛复核与文献评估`）：composer 探空 → 粘贴 → 去空白逐字比对 → 发送 → backend-api 复核含 `R5CLOSE-1`
- [ ] **Step 4: 取回裁决原文并落盘**（`duck-rl/logs/r5-gpt-reply-2026-12-12.txt` + verdict 文档逐字）
- [ ] **Step 5: 按裁决处置并入册**（`scripts/kb/register_k74.py` 同构新增 id；README 计数同步）
- [ ] **Step 6: 过闸并提交**：`python3 scripts/kb/validate.py`（errors=0）、`python3 duck-rl/tools/e09_closeout_selfcheck.py`（292/292）、`python3 scripts/kb/sweep.py`（PASS）
  ```bash
  git add kb/ duck-rl/docs/sprint-r5-closeout-gpt-* duck-rl/logs/r5-gpt-reply-2026-12-12.txt
  git commit -m "docs(sprint): R5 收口轮 — GPT 裁决入册 + 本轮结算"
  git push origin g0-clone-equivalence
  ```

## Task 1: DG-14 终局裁决（10 ms 门）

**Files:**
- Create: `duck-rl/kb/evidence/dg14-blackbox-es-2026-12-12/**`（`search2.jsonl` 拷贝 + `MANIFEST.sha256` + README）
- Modify: `kb/K73-sprint-dg14-black-box-search-and-arm-settlement-2026-12-12.md`（§7.1 结果段）

**Interfaces:**
- Consumes: `C:\Users\ghb\dg14\search2.jsonl`、`search2.log`（ghb-win）。
- Produces: `OBS:sprint:dg14-final-verdict`（三态之一：`CONFIRMED_GAIN` / `SEARCH_NEGATIVE_AT_BUDGET` / `INCONCLUSIVE`）。

- [ ] **Step 1: 等 gen150 结束**（`pidwait` 远端不可用时按 `search2.log` 末行 gen 号判定）
- [ ] **Step 2: 拉回 `search2.jsonl` + `search2.log`**（`fleet fetch --machine win187`）
- [ ] **Step 3: 逐代统计并与 dev 基线比**：逐代最好、中位、σ、feas 比例、evals；判定是否出现 ≥10 ms 的 dev 改善
- [ ] **Step 4: 按门裁决**（≥10 ms → 候选进确认带 2002–2385 打一枪；否则 `SEARCH_NEGATIVE_AT_BUDGET`，不得回退重跑）
- [ ] **Step 5: 写证据包 + MANIFEST + 更新 K73 §7.1**，跑 `scripts/kb/validate.py` 后提交

## Task 2: A2R 装配判定（≥20 ms 三条判据）

**Files:**
- Create: `duck-rl/kb/evidence/a2r-assembly-2026-12-12/**`（候选/对照面板 JSON + 判定输出）
- Modify: `duck-rl/configs/sprint/dg1_a2r_hinge.py`（仅在需要复跑时；改动须重跑全臂）

**Interfaces:**
- Consumes: `duck-rl/submissions/dg1_a2r_hinge/`（导出的 finish 权重）、`duck-rl/submissions/r48_sprint_hinge_long/`（drive 权重）、`programs/sprint-a2-deploy.json`。
- Produces: 判定输出三行（gain / CI / dwell）+ `VERDICT: PASS|NOT CONFIRMED`。

- [ ] **Step 1: 组装候选**：`program = sprint-a2-deploy.json`（drive→finish@1.8→recover BACK），`moves = [{nodes:["drive"],move:<r48 card>},{nodes:["finish"],move:<A2R card>}]`
- [ ] **Step 2: 组装对照（必须同结构）**：同一 program，`moves = [{nodes:["drive"],move:<r48 card>},{nodes:["finish"],move:<r48 card>}]`
  —— **两个实例、与候选同结构**（2026-12-12 实测该对照 = 2.274 s @8-39）。理由：候选必然是两个实例、
  必然承担 ~38 ms 的实例切换成本；若拿「一个实例跨节点」（2.231 s）当对照，会把切换成本错算到候选头上。
  一个实例的读数**只作旁注**（用来量化切换成本），不参与判定。
  DG-1 原文亦要求「the control must be re-run and persisted」——对照必须本次重跑并落盘。
- [ ] **Step 3: 两臂在 ghb-dell 同种子跑官方 CLI**（`fleet panel --machine dell58 --seeds 8-39`；种子带与 DG-14/A2/A3 都不重叠）
- [ ] **Step 4: 跑判定器**：`python3 duck-rl/tools/a2r_assembly_verdict.py <cand.json> <ctrl.json> A2R`
- [ ] **Step 5: 读全部五项结论**：① CLI result（best half）增益 ≥20 ms；② 配对逐 seed 差 bootstrap CI 下界 ≥ −20 ms；③ **全 rank 配对**（候选在多少个 rank 上更快）；④ **逐 seed delta 中位数 < 0**（分布位移估计；尾部增益不算进展）；⑤ finish dwell 变短。五项全满足才 CONFIRMED，并写明哪一条不满足
- [ ] **Step 6: 存证据包 + 入册 + 提交**（`git add` 只取本任务的路径）

## Task 3: 依 R5 裁决选下一条主线（条件分支）

**Files:**
- Modify: `kb/K74-*.md`（新一节）或新建 `kb/K75-*.md`（下一轮）
- Create: `duck-rl/docs/<branch>-consult-packet-v1-<date>.md`

**Interfaces:**
- Consumes: R5 裁决（Task 0 产出）。
- Produces: 一条被预注册的下一轮实验 + 其判据。

- [ ] **Step 0（Attack the Premise，零训练，先做）**：多相位路线的前提是「相位结构本身能带来收益」。今天的测量说：**换成第二个策略实例要付 ~38 ms**（同一权重逐位相同也一样）。因此在做任何多节点训练前，先用零训练回答：**(a) 单一实例 + 时间/状态条件的行为，能否在不换实例的前提下复现相位结构的收益？(b) 实例切换的 38 ms 能否被消除（例如让切换发生在无状态重建时刻、或让两节点共用同一实例）？** 这两条各一次官方 CLI 面板即可判定；两条都否定 ⇒ 多相位路线停止，改走 donor / 奖励侧。
- [ ] **Step 1: 按 R5 裁决选分支**，三选一：
  - **A 多节点程序主线**：launch/drive/finish 各训一个实例（接受 38 ms 罚，换结构自由度）。最小实验 = 零训练装配对照（每相位一个实例 vs 单实例），先测「最少需要几个实例才能追平 2.169」
  - **B 换 donor（新盆地）**：按 NB2 P06 第三条，用上游 HF 速度跟踪策略作运动学 donor（`DG-11`）；最小实验 = 零训练 probe 读其步态与髋膝运动学
  - **C 进线段奖励侧**：`DG-5` 稠密晚速奖励（先做零训练 GEG-04 梯度质量检查，不合格即零成本枪毙）、`DG-7` 平滑课程 + 剂量解耦对照臂（补 R3 Q6 欠账）
- [ ] **Step 2: 预注册该分支的成功/否证判据**（含预算分钟数与停机规则），写入 K 文档
- [ ] **Step 3: 写该分支的 GPT 咨询包**（按 SOP：下一轮的判据要在跑之前问一次）
- [ ] **Step 4: 提交**（K 文档 + 咨询包）

## Task 4: 每轮收口常态（每轮重复一次）

- [ ] **Step 0: 记决策账**：`duck-rl/logs/decisions-sprint-2026-12-12.tsv`（每行 id/假设/改动/前/后/差/测试/裁决，Hillclimb 第 3 步；先读再记）
- [ ] **Step 1: 汇总本轮实测**（训练日志 + 官方 CLI 面板 + 判据对照）
- [ ] **Step 2: 投 GPT 一轮总结讨论**（§0 的五要素齐全）
- [ ] **Step 3: 裁决逐字落盘 + 登记 `ART:`**
- [ ] **Step 4: 过三闸并提交推送**（validate / selfcheck / sweep）

---

## 执行方式与审批

- 方法：**Native**（本会话自己执行）——理由：任务高度依赖同一批在跑进程与同一批本地凭据，跨代理交接成本大于收益；且本计划无并发/鉴权/数据迁移类任务，不需要逐任务独立评审（只有最终一次整体复核）。
- 工作区：**在当前 checkout 直接执行**（分支 `g0-clone-equivalence`，已推 origin），不新建 worktree——本轮大量动作依赖 `.runtime/` 的 SSH master 与正在跑的两个臂。
- 我代你做的决定：① 对照臂用「一个实例跨节点」的装配（避免 38 ms 罚污染对照）；② R5 咨询包用英文问题、事实段落保留中文原文；③ DG-14 终局若 <10 ms 直接记 `SEARCH_NEGATIVE_AT_BUDGET` 不回退重跑。
