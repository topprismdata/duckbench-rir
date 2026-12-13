# Sprint R7 · 新 donor 主线 — 设计

日期：2026-12-13　状态：**待批准**（未执行任何训练、未触碰确认带）
上游依据：GPT R5 收口裁决（`duck-rl/docs/sprint-r5-closeout-gpt-verdict-v1-2026-12-13.md`，sha256 `05eda6f0…`）
战略排序（裁决 §最终）：**新 donor ＞ 两实例专业化装配 ＞ 条件性 A2R ＞ 原配方追加剂量 ＞ DG-14（已关闭）**

## 1. 意图与为什么

本轮要回答的是一个**单一问题**：

> 我们能不能拿到一个**比 r48 更快、且能被简单结构装配的基础运动能力**？

为什么是它。三条局部路线都已量到收益天花板：

| 路线 | 收益 | 支出 | 终局 |
|---|---|---|---|
| 既有权重替换 finish | +4 ms | 零 | 天花板 |
| DG-14 末层黑盒 ES | +4.25 ms | 4774 次评估 / 3 h | `SEARCH_NEGATIVE_AT_BUDGET`，0/4774 达 10 ms 门 |
| A2R 交接专门化训练 | +18.0 ms（8-39）／+17.0 ms（1264-1295） | 30 min 满剂量 | 未过 20 ms 门，跨带成立但量级封顶 |
| **冠军差距** | **约 100 ms**（我们 2.274 vs 榜 2.169；**跨带/跨统计量**，仅作量级参考） | — | 上述三条加起来解释不了 |

> 口径警告：上表中「2.274」是 8-39 两实例 headline，「2.169」是官方 best-12-of-24 榜首，两者**不在同一带、不同统计量**，因此 100 ms 只是量级参考，不是可判定的差。同理，DG-11R 的优势也是跨带数字：**官方对官方是 37 ms**（DG-11R 2.233 vs r48 attempt 2.270，已入册 `CLM:sprint:dg11r-official`）；把 2.233 减 8-39 的 2.274 得到的 41 ms 混了带与统计量，**不得使用**。DG-11R 在比较带上究竟快多少，**从未测过**——这正是 Phase A 要补的。


所以继续在 r48 附近加搜索次数不划算；下一手必须改变**初始运动学能力与可达轨迹集合**。

## 2. 目标 / 非目标 / 反目标

**目标**
1. 零训练筛出：三个 donor 里有没有一个在**官方引擎**上比 r48 快 ≥10 ms（EXPLOIT），或慢 ≤50 ms 但**分段证据**指向不同机制（EXPLORE）。
2. 对胜出的一个 donor 做**满剂量**训练（30 min，1740 ≤ train_s ≤ 1920），检验"新 donor 上再叠 finish 专业化"能否把 +18 ms 那种收益重新拿回来。
3. 若 Phase B 过门，做 **P3b**：新 donor(drive) + 已有 A2R finish 的两实例装配。

**非目标**
- 不证明「新盆地存在」（GPT 明确：仍 NOT_ESTABLISHED）。本轮只做 N2 候选筛选。
- 不动 reward、不动 LR 调度、不动 selection 规则（单一干预 = donor）。
- 不重跑 A2R，不开 P3a，不加剂量到原配方。
- 不写新判定器（复用 `a2r_assembly_verdict.py` 的五项合取，逐字不变）。

**反目标（技术上成立也算失败）**
- 数字来自与 selection 带重叠的带（100-115 或 32-63）。
- 收益只体现在 best-half，逐 seed 中位位移不改善（尾部伪影）。
- 训练没有事前授权记录（重演 GOV-1）。
- 把 r48 的 remix（DG-11R）称作"新机制/新盆地"。
- 触碰确认带 2002-2385。

## 3. 约束

| 项 | 值 | 来源 |
|---|---|---|
| 引擎 | 官方 CLI 0.3.87 / kit 1.31.2 / sim `duck-arena-sim/0.5.0` | v6 包 `cli.sha256`、`duckbench-kit.json` |
| 席位 | macOS arm64 M1 Max，MLX learner（失败必须 0），env device=cpu | v6 G06 登记 |
| 剂量 | 30 min；门 `1740 ≤ train_s ≤ 1920`；不足即登记 `EXPLORATORY_PILOT`，**不得**称完整实验 | GPT §6.1、v6 plan §2.2 |
| 选择 | 只在 TS 选带 **100-115** 按基线 mechanical best-by-TS | v6 G09 |
| 测量 | 只在比较带 **8-39**；跨带稳健性 **1264-1295**（已披露 r48 probe@1264）；**2002-2385 SEALED** | `seed-bands.tsv` |
| 授权 | 训练前必须有 decision（kind `RUN`，purpose `TRAIN`，`budget_minutes=30`）+ `scripts/rl/train_gate.py` | GOV-1 整改 |
| 存储 | `duck-rl/home/` 被 gitignore ⇒ 所有面板/轨迹必须复制进 `kb/evidence/` 并登记摘要 | 上一轮的幽灵字节教训 |
| 预算 | Phase A ≤ 25 min（零训练）／Phase B 30 min（训练）／P3b ≤ 30 min | GPT §6.1 90 min 总槽 |

## 4. 方案（三条，选第三条）

### A. 只 EXPLOIT（DG-11R 当新 base）
最快拿到更好的数字：DG-11R 官方 2.233 s（**另一带、另一统计量**；与我们在 8-39 的 2.274 headline 不可直接相减）。
**代价**：DG-11R 是 r48 的 remix（`w_smooth` 0.05 微调 + r48 warm start），**回答不了新盆地问题**；且它现有导出是**单 move `run` 节点**，从没和 finish 装配过——装配后是否还快，未知。

**排除理由**：与用户选定的"新 donor 主线"意图不符，只买数字不买知识。

### B. 只 EXPLORE（A3 drive / DG-10 lateral slip）
真正回答机制问题：这两个候选的谱系与 r48 不同（`a3drv` 无 parent 记录、`dg10_latslip` 只训了 1.52M 步）。
**代价**：可能一个都不过门（DG-10 训练不足，A3 机制未证）→ 本轮空手；且若只有它过门，我们仍然不知道能不能赢。

### C. 双入口（**选定**）
零训练筛选用 3 秒/面板的官方评测，**把三个 donor 一次全筛**；训练只投**一个**臂，优先 EXPLOIT，无 EXPLOIT 则投最好的 EXPLORE 幸存者；P3b 只在 Phase B 过门后做。
**理由**：筛选几乎免费（32 seed 面板实测 3 s），而训练是唯一昂贵资源（30 min）。先用 3 s 买信息，再用 30 min 买证据，是唯一不浪费的顺序。用户已确认此范围与 P3b。

## 5. 六件必须先纠正的方法学事项（我的 call，已写进计划）

### 5.1 分段必须按**固定距离**，不能按固定时刻
GPT §5.1：更快的 donor 在 t=1.8 s 时已经更靠前，用固定时刻会把"上游提速"和"进线维持"混在一起。
本设计规定：**0 → 1.0 m（起步区）、1.0 → 3.2 m（主体推进）、3.2 m → 线（进线段）**，三段用时与总时间一起报告。

### 5.2 分段数据必须来自**官方引擎的全量轨迹**，不能来自 Python env
- CLI 面板 JSON 的 `trace` 只有 ~15 行、且只覆盖尾段（实测：x 从 3.82 到 5.56）——**不足以算 0-1 m**。
- 但 run 目录里每个 seed 有 `seed-N.traj`：`DUCKTRJ1`，50 Hz，frame i = t = 0.02·i，`q[0:3]` = trunk xyz（格式已在 `kb/K52` 解码验证）。**这是官方引擎自己写的**，所以分段可以在官方语义内精确到 20 ms 重建。
- `m0_replay.py` 的 Python env 会漂移，**只允许作诊断，永不进判定**。

### 5.3 bank 必须按 donor 重建
现有 `home/banks/a2-finish-handoff.json` 的 `policies` 写死 r48（`mv_309871ec9f73`），states 采在 **r48 的轨迹**上。
若直接拿它训新 donor 的 finish，就是"拿 r48 的交接分布训 donor 的 finish"——**唯一干预被污染**，同时违反 GPT 的"交接分布换成目标 donor 的经验分布"。
规定（三个参数各管一件事，不可混）：

```bash
cd duck-rl && .venv/bin/python make_bank.py --challenge sprint \
  --program ../experiments/sprint-r7-donor-2026-12-13/program_sprint-a2-deploy.json \
  --nodes finish \
  --policy drive=<donor 的 policy.mlp.json> \
  --seeds 1000-1255 --out home/banks/r7-<donor>-finish-handoff.json
```

- `--nodes finish` = **采集触发**：在 `finish` 节点首次运行的那个 tick 取状态；
- `--policy drive=<donor>` = **前 1.8 s 由 donor 自己跑**。若这里挂错成 `finish=`（或干脆不挂），1.8 s 之前跑的是 program 里的 stock `walk`，采到的交接分布就不是该 donor 的——等于 §5.3 自己警告的"唯一干预被污染"；
- 断言（写进 `bank_manifest.txt`）：`policies[0].nodes == ["drive"]`、`policies[0].id == donor 的 pin`、`bank_nodes == ["finish"]`、`len(states) == 256`。

`make_bank.py` 跑的是 **TS 官方引擎**，几秒钟。

### 5.4 全体共用**同一个部署 program**（由此解决"donor 没有 finish 节点"）

三个 donor 里只有 A3 自带 `drive→finish` 两节点 program；DG-11R 与 DG-10 的 program 只有 `run`+`recover`。若"只许用 donor 自己的 program"，则 2/3 的候选在 Phase B 根本无法装配 finish——而 DG-11R 恰恰是 EXPLOIT 主力。这不是可以留给实施者猜的事，故在此定死：

- **所有臂统一使用 `experiments/sprint-r7-donor-2026-12-13/program_sprint-a2-deploy.json`**——钉住副本的 sha256 必须是 `61543689a3d3…`，由 `inputs.sha256` 覆盖。**勘误（实测）**：源文件是 `duck-rl/submissions/a3drv_r48_1101/program.json`（＝ A2R 证据包 `program_a2r_deploy.json`，两者字节相同）；v6 包的同名 `program_sprint-a2-deploy.json` 是 `d50512c6…`，与它差一个行尾换行（701 vs 702 字节），JSON 语义相同但**不是** pin 的字节。不跨包相对引用：v6 包一旦被移动或清理，bank 配方与训练配置就静默断链。
- 内容 = 已入册的 deploy program（`a3drv` 与 A2R 证据包同字节）：`drive → finish@t≥1.8 → recover(BACK)`。
- 依据（已核）：四个 program 的所有 `walk` 节点参数**完全相同**（`vx=0.19, head_pitch=0.6`），所以把一个 donor 的 `run` 权重绑到 `drive` 节点**不改变任何物理语义**——节点名只是标签。
- 结果：所有臂的"上游段"与"交接时刻"逐字节一致，唯一差异就是绑在 `drive`/`finish` 上的权重。这也顺带让 §6.2 的对照真正同结构。

### 5.5 "线"的坐标一律用 `torso_reach`，不用 root x

官方判定是 `torso_reach ≥ 4.5 m`（面板 `metric.kind == torso_reach`）。而 K70 实测 `torso_reach − root_x` 恒为 **+0.045…+0.052 m**，在 ~2.5 m/s 上等于 **18–21 ms**——正好是 EXPLOIT 门（10 ms）与分段门（15 ms）的量级。

规定：
- `.traj` 行宽 = `nq+3`；`tail = frame[nq:] = [torso_reach, feet_on_ground, y]`（K70 §解码器已核）。**分段阈值 1.0 m / 3.2 m / 4.5 m 全部作用在 `tail[0]`（torso_reach）上**，与判定口径同源。
- 自校验：由 `.traj` 算出的过线时刻必须与该 seed 的 **`milestones.finish_t`（未取整浮点）** 相差 **≤ 1 帧（20 ms）**；row 级 `finish_t`（10 ms 取整）只作次级核对。超过容差则该 seed 记 `REJECT` 并报数，**不许**用它（配对统计必须排除）。
- **已在本设计阶段实测**（只读，用既有 `decode.py` + 已入册的 r48/r48 控制面板与其 run 目录 `20261213-081201-d64add`，6 个 seed）：`nq=21`、1501 帧（=30 s @ 50 Hz）；`t(1.0)`≈0.80–0.83 s、`t(3.2)`≈1.74–1.80 s。对 row 级 `finish_t` 的最大偏差 4.6 ms（全部来自 10 ms 取整）；对 **`milestones.finish_t` 的偏差 0.000 ms**（6/6）。结论：**分段方案与 20 ms 对账门在真实数据上成立**，且由于参照未取整，门实际是浮点保险而不是 5 ms 的松弛。
- 复用既有解码器：`experiments/sprint-champion-compare/decode.py` 的 `load(p) -> (nq, frames, rows)`（已在真实冠军轨迹上验证过），**不重写**。它只校验 magic、按 `nq+3` 解行宽，**不会拒绝 `nq≠21`**——所以调用方必须自己加 `nq == 21` 守卫（见计划 Task 2）。

**为什么不用别的来源**（逐一排除，免得实施者再试一遍；`milestones` 一条已实测核对）：
- `signals.json`：`every_s = 0.5`，对 15–20 ms 的判据太粗，淘汰。
- 面板行的 `milestones`：实测只有 `peak_height`、`score_reached_t`、`finish_t` 三个键，**没有距离检查点**，拿不到 1.0 m / 3.2 m 的过点时刻。
- 面板 `trace`：稀疏（约 15 行、且只覆盖尾段，实测 x 从 3.82 起），算不出 0–1 m。
- `m0_replay` 的 Python env：会漂移，只可诊断、不可判定。

### 5.6 基准必须**结构对齐**（本设计的硬性口径）

三个候选的结构并不相同，所以"比 r48 快多少"必须先说清比的是哪个 r48：

| donor | 自身的 move 结构 | 训练的是哪个节点 | **正确的比较对象** |
|---|---|---|---|
| DG-11R | 单节点 `run`（`mv_1eb43cdeffba`） | `run` | **r48 单节点**（`r48_sprint_hinge_long`，同为单 `run`，`mv_309871ec9f73`） |
| DG-10 lateral slip | 单节点 `run`（`mv_c05fb44c3570`） | `run` | **r48 单节点** |
| A3 drive | **两节点**：drive=`mv_7f6a91570f4e` + finish=r48 `mv_309871ec9f73` | `drive` | **r48/r48 两实例对照**（已入册 2.2730） |

仓库现状：8-39 上**没有** r48 单节点面板（现有 8-39 面板全是 A2R 的两节点装配）。所以 Phase A 必须**补跑一个 r48 单节点 @8-39**（3 s），否则 DG-11R / DG-10 只能对两节点对照比——虽然 P0 已测"同权重两实例拆分 C−B = 0 ms"，但那是**同一权重**的拆分成本，不是"单节点策略 vs 两节点装配"的等价证明。口径混用会被外部评审一击命中。

> Phase A 的口径（§7）：DG-11R / DG-10 以**原生单节点**跑，对 **r48 单节点**；A3 以**原生两节点**跑，对**已入册的 r48/r48 两实例对照**（2.2730）。Phase B 与 P3b 才统一到 §5.4 的 deploy program。

A3 不能当单节点 base 评：它训练的是 `drive` 节点，天生需要 finish 配合；因此它的对手是 r48/r48 两实例对照，且它的结论只能写成"drive 节点的改进"，不能写成"新的单节点基础能力"。

## 6. 判据（逐字沿用，不加新自由度）

### 6.1 双入口（GPT §6.1，零训练）
统计量定义（此前含糊，现定死）：
- **headline** = CLI 自己的 `result`（32 seed 的 best 16 均值，DNF 计 30 s）；
- **中位位移** = 逐 seed 配对差 `arm − 对手` 的**中位数**（负 = 更快）。

| 入口 | 判据（相对**结构对齐的对手**，同带 8-39，同席） | 处置 |
|---|---|---|
| EXPLOIT | headline 快 **≥10 ms** **且** 逐 seed 中位位移 **< 0** | 晋级，Priority-1 训练对象 |
| EXPLORE | headline 慢 **≤50 ms** ∧ **至少一段**的逐 seed 配对抗差中位数 **≤ −15 ms**（即更快）∧ 32/32 完赛 | 登记为新机制候选 |
| HOLD | 皆不满足 | 该 donor 本轮结束 |

两处硬性说明：EXPLOIT 的第二个条件不是装饰——§2 反目标已把"只有 best-half、中位不改善"判为技术失败，只看 headline 会把它放过去。EXPLORE 要求**逐 seed 配对中位数**而不是均值，且**方向必须是更快**（负差），避免把"某段更慢"误读成机制差异。

### 6.2 满剂量（Phase B）
复用 `duck-rl/tools/a2r_assembly_verdict.py`，**判据逐字不变**：`gain ≥ 20 ms` ∧ `gain 尺度 CI 下界 ≥ −20 ms` ∧ `dwell 更短` ∧ `逐 seed 中位位移 < 0`（工具里是**四个布尔量**的合取；R6 文档口语称"五项"，实施时以工具输出为准，不得增删）。
比较对象是**同结构对照**：`donor(drive) → donor(finish 原始权重)`，与候选只差 finish 权重。

**单一干预的定义（供授权门使用）**：新配置只暴露**一个**键 `DONOR_ARM`（指向 donor 的 submission 目录），由它派生 `PROGRAM`（统一 deploy program，§5.4）、`BASE_STRATEGY`、`WARM_MLP`、`ENV.bank`。这样"换 donor"在授权记录里就是**一个键、两个标量**，满足 `round_plan.change` 的单因子约束，也不存在"漏换某一项"的空间。

**warm start 用 donor 自己**（不是 r48）。理由：若从 r48 热启，等于把 r48 的步态从后门灌进来，对照臂与候选臂的起点也就不同了；从 donor 自身热启时，候选 = 在对照臂的 finish 初值上继续训练，比较最干净。

### 6.3 P3b（两实例装配）
较简单结构（新 donor 单实例）比，`≥10 ms` 且**不新增 DNF**。
结构本身不收费：P0 已在 matched weights 上实测两实例拆分 C−B = 0 ms（32-63 与 1264-1295 都是 0），所以"两实例"不是成本项，bias 只来自权重。

## 7. 分阶段

### Phase A — 零训练（≤25 min，不需要训练授权）
1. **证据治理**：三 donor 的 policy/program/submission 三件套 pin sha256；座位与 CLI 版本登记。
2. **两个基准各就位**（口径见 §5.6）：
   - **r48 单节点 @8-39** —— 仓库里没有，本轮补跑（3 s）。DG-11R / DG-10 对这一个。
   - **r48/r48 两实例 @8-39** —— **已入册**（`panel_control_r48r48_8-39.json` = 2.2730；本次会话内复现为 2.273、逐 seed 差 0.0 ms）⇒ 直接复用，不重跑。A3 对这一个。
3. **筛选面板** @8-39（32 seed，~3 s/个）：DG-11R、DG-10 各按**自身单节点结构**跑；A3 按**自身两节点结构**跑。三份都量"它实际能被部署成什么"，不量它没有被训练成的东西。
4. **分段**：解 `.traj` → 三段用时（0-1 m / 1-3.2 m / 3.2 m→线），逐 seed 配对差分。
5. **双入口判定**，登记结果。

### Phase B 前置 · 授权路径（GOV-1 整改）

`scripts/rl/train_gate.py` → `decide.verify` → `approval.plan_budget` 读的是**所有者批准的预算表** `~/.local/state/duckbench-rir/graph-decisions/plan-budgets.json`。本机当前**不存在**该目录，因此：

- **在所有者写入该预算表之前，Phase B 不可启动**。这不是工程障碍，是治理设计（`sop-package/competition.md:21`：计划上限取自所有者批准的表，不存在就停止）。
- 因此本设计的默认交付是 **Phase A 全部 + Phase B 的预注册材料（可 dry-run 校验，不启动）**；训练要等你在预算表上批一笔（例如 `plan_id=r7-donor`，上限 30 min）。
- 本轮不预支 P3b 的 30 min：P3b 只在 Phase B 过门后再单独申请。

### Phase B — 满剂量（30 min，**需事前授权**）
6. 预注册 decision（`RUN`/`TRAIN`/`budget_minutes=30`，含 config/program/warm/seed/ts_select 的内容摘要）→ `train_gate.py` 放行。
7. **重建 donor 专用 bank**（`make_bank.py`，TS 引擎，几秒）。
8. 训练一个臂：`configs/sprint/r7_<donor>_finish.py` = A2R 配方**只换 donor**（`PROGRAM`/`BASE_STRATEGY`/`ENV.bank`），reward 逐字不变，`TS_EVAL seeds="100-115", select="best"`。
9. 装配判定：复用 `a2r_assembly_verdict.py`。

### Phase C — P3b（≤30 min，仅当 Phase B 过门）
10. `donor(drive) → finish(A2R 权重 010b68e3)` 两实例 vs `donor` 单实例；`≥10 ms` 且无新增 DNF。

## 8. 交付物

- `experiments/sprint-r7-donor-2026-12-13/`：冻结包（`plan.md`、`decision.json`、`prereg.md`、`seed-bands.tsv` 引用、`inputs.sha256`、`MANIFEST.sha256`）
- `duck-rl/kb/evidence/sprint-r7-donor-2026-12-13/`：全部面板 + `.traj` 摘要 + 分段表 + 判定原文 + `MANIFEST.sha256`
- `duck-rl/tools/segment_times.py`：`.traj` → 三段用时（唯一新工具，纯读）
- KB 新增：1 EvidenceArtifact + 1~3 Observation + 1 Hypothesis（新 donor 可迁移性）+ 1 Decision（若训练）
- `scripts/kb/register_r7_donor.py`：幂等登记，摘要运行时计算

## 8b. A3 与 P3b 的结论范围（避免口径混用）

- **A3** 训练的是 `drive` 节点，天生需要 finish 配合，仓库里它的提交也已是两节点（`mv_7f6a91570f4e` + r48 `mv_309871ec9f73`）。所以 A3 的结论只能写成「**drive 节点的改进**」，不能写成「新的单节点基础能力」。
- **P3b 问的是另一件事**：把**在 r48 交接分布上训练出来的 finish**（A2R，`010b68e3…`）接到**新 donor** 的 drive 上，是否仍有增益。预期可能为负，这正是它值得测的原因——它检验 finish 专业化的**可迁移性**，而不是再拿一次 +18 ms。若 Phase B 已过门，P3b 的对照就是 Phase B 的装配结果。

> **两个"分布不匹配"不是一回事，不要把 P3b 当成被污染的实验**：
> - **Phase B** 的规则是"训练新 finish 时，bank 必须来自该 donor 自己的交接分布"——目的是让**训练**这一干预保持单变量（donor）。
> - **P3b** 是**故意**把 r48 分布上训出的 finish 接到新 donor 上——这不是污染，**这就是实验本身**。GPT R5 裁决（§决策附近，行 ~237）正是把"接上更快 donor 后收益可能归零"列为本轮要检验的风险。
> - 因此：违反前者（Phase B 用了 r48 的 bank）会毁掉 Phase B 的结论；而 P3b 使用 r48 的 finish 是**设计意图**，二者不冲突。

## 9. 诚实边界（写进每个结论）

- 本轮**不**产生确认性数字：2002-2385 保持 SEALED。
- 分段判据是**诊断**，其门（≥15 ms）用于决定"值不值得训练"，不用于宣称机制成立。
- N2 的完整定义要求 $D_\pi$（同观测上的动作差）；本仓**没有**该工具，本轮以「分段用时 + trace 级步态标记」作 N2-lite，并明确登记 `D_pi: NOT RUN`。
- DG-11R 若胜出，结论只能是「更强的 r48 remix」，不是「新盆地」。

## 10. 留给实施者的判断

- `.traj` 解码的边界情形（文件截断、帧数不足、`nq≠21` 的变体）如何处理：默认拒绝该 seed 并记录，不猜（`decode.load` 的 `assert` 保留，不要改成容错）。
- 三段分界的取法：按 `tail[0]`（torso_reach）首次越过阈值，**线性插值到 20 ms 网格**（直接取"第一个越过的帧"最多偏 20 ms，足以吃掉 15 ms 门）。
- 证据包里 `.traj` 的形态：二进制整包（32 seed × 4 臂 ≈ 18 MB）还是 gzip（估计 5–8 MB）+ 逐文件摘要；倾向 gzip + 摘要，并在 `MANIFEST` 里覆盖。这是体积与可复算性的权衡，实施者按实测大小选一次并在收口写明。
- 「donor 没有 finish 节点」**已由 §5.4 解决**（统一 deploy program），实施者不得再把它当作 HOLD 理由。
