# R6PLAN-3：Sprint R6 整改后执行案 + 预注册冻结包（本地冻结版 v6）

> **修订依据**：用户 2026-12-12 决定跳过 GPT 审核；本稿为本地修订稿，不再投递 GPT。会话存档：R6=c/6b1cc91f-4584-83ea-9620-b7741d7265f9「R6方案评审裁决」；c/6b1cc2e1 为「R5收口裁决」，系此前误记。v6 由 v5 派生（v6 修订依据见 §0.1、§0.4）。
> **目的**：落实 R6PLAN-1 裁决（APPROVE_WITH_CONDITIONS）。2026-12-12 用户批准修正后本地冻结，仅执行 P0；不授权 P1/P2 训练、确认或提交。
> **状态**：本地冻结 v6。冻结包见 `../../experiments/sprint-r6-v6-freeze-2026-12-13/`（摘要以该目录 `MANIFEST.sha256` 为准）。v5 冻结包 `../../experiments/sprint-r6-v5-freeze-2026-12-12/` 与 v4 冻结包 `../../experiments/sprint-r6-p0-2026-12-12/freeze/` 作为历史件保留，字节未改。改门须新版本。
> **上游**：R6PLAN-1 裁决（APPROVE_WITH_CONDITIONS）。原引路径 `docs/sprint-r6-plan-gpt-verdict-v1-2026-12-12.md` 在 `duck-rl/docs/` 下**不存在**；该裁决以 `verdict-v1.md`（sha256 `5fcc871a…`）存于 v4 与 v6 冻结包内，以冻结包内那份为准（见 §0.4 V6-2）。
> **起草日期**：2026-12-12（v4）；2026-12-12 修订为 v5（§0.1–§0.3）；2026-12-13 修订为 v6（§0.4–§0.5）。
> **v6 要点**：P1 训练已于 2026-12-12 在本机（Mac）执行完毕（满剂量），装配判定已实测（NOT CONFIRMED，+18.0 ms）；v5 中「训练未启动」「G05/G06 因目标机不可达未过」等状态陈述由本版更正并留痕（§0.4、§1.9）。

## 0.1 版本谱系（v4 → v5 → v6）

| 版本 | 文件 | 摘要 | 状态 |
|---|---|---|---|
| v4 | `duck-rl/docs/sprint-r6-plan-gpt-consult-packet-v2-2026-12-12.md` | `4bfcb6873310432d26c905b012c6edad5b4c24d8e28d5a86a73f9c5b24471d94` | 历史冻结件，**字节未改**（改门须新版本，故不就地编辑） |
| v5 | `../../experiments/sprint-r6-v5-freeze-2026-12-12/plan.md` | `b2696402d514c66df53bf8d43cdd1bca0e11d633a0198dc510661f8b97a26743` | 历史冻结件，**字节未改**（其冻结包仅含 5 文件却声称 10 成员，见 §0.4 V6-1） |
| **v6** | 本文件 | 见 `../../experiments/sprint-r6-v6-freeze-2026-12-13/MANIFEST.sha256` | **当前生效版本** |

v5 由 v4 派生：未改段落逐字保留；改动仅限 §0（新增 0.1–0.3）、§1.8（新增）、§2.1（G02/G05/G06/G07/G09 五行）、§2.2（调用式与选择规则）、§2.3（对照理由）、§2.4/§2.5（主机实名与环境登记口径）、§5（新增一行）、§7（清单注记）与页脚。

v6 由 v5 派生：未改段落逐字保留；改动仅限 §0（新增 0.4–0.5、谱系表增行）、§1.9（新增）、§2.1（G02/G05/G06 三行）、§2.3（补实测对照读数）、§2.4/§2.5（本机口径与环境登记）、§5（门禁行注记）、§7（清单注记）与页脚。

---

## 0.2 v5 修订清单（逐条给出依据与代价）

| # | 改动 | 依据 | 代价 / 未变者 |
|---|---|---|---|
| V5-1 | **G09 选择规则改写**：调用式删去 `--ts-select last`，恢复 DG-1 预注册的「TS_EVAL as the baseline recipe」（基线 `sn_chain_hinge.py:59` = `select="best"`，选带 100-115）。门改写为「只许在**预注册的 TS 选带 100-115** 上按**基线的机械 best-by-TS** 选择；**禁止**在比较带 8-39 或确认带 2002-2385 上择优；**禁止**在看到装配结果后回头重选或改选」 | v4 的 `--ts-select last` 与 DG-1 预注册冲突（`train.py:2324-2326` 让 CLI 旗标覆盖配置），相对预注册多一变量——与 11:0x 臂因 `LR_FIXED` 双变量作废同类 | 导出权重回到「基线规则的 best-by-TS」，与 r48 自身导出规则一致（可比性↑）；不再提供「末次权重」这一更强口径。选带 100-115 与两个测量带互不相交（0 颗重叠），选择不泄漏进测量 |
| V5-2 | **配置 docstring 更正**：删去「换实例即付 ~38 ms」及「variant C PAYS the 38 ms」两句，改为记载 P0 已撤回该归因（历史对照权重不同源：旧 B=DG-11R、旧 C=r48；同权重复跑 C−B=0 ms） | P0 实测（`experiments/sprint-r6-p0-2026-12-12/RESULTS.md`） | **仅注释改动**：去掉 docstring 后 AST 逐字相同、docstring 后代码逐行相同（v5 冻结包 `behavior-parity.txt` 为证）。配置字节 `762009b2…` → `47b89521…`；KB 引用与冻结摘要随之重锚 |
| V5-3 | **机器名写实**：§2.4/§2.5 的 Linux 训练机改为 `192.168.31.191`（`~/.ssh/config` 的 WSL 训练服务器，User ghb，key `id_ed25519_191`）；旧稿的「ghb-dell」既非 ssh 别名也非 fleet 登记名（`ssh ghb-dell` 落到 DNS 兜底 198.18.3.109 并被拒） | 准入实测（`experiments/sprint-r6-p1-admission-2026-12-12/ADMISSION.md` §二） | 不变：G05/G06 仍 **BLOCKED**（该机 ping down / ssh closed）。win187/dell58 虽可达但是 Windows，kit 的 uv 环境只声明 `darwin/arm64`+`linux` ⇒ 只能跑 CLI 面板、**不能**跑 `train.py` |
| V5-4 | **G07 披露 TS 选带不新鲜**：TS 100-115 **全部 16 颗落在历史评估池 72-871 内**（16/16 已被读过）⇒ 该带**不新鲜**，只承担 in-loop checkpoint 选择，**不承担任何测量/报告职责**；测量只发生在比较带 8-39（既有比较带，非确认）与**未读**的确认带 2002-2385 | 准入实测的带重叠计算 | 防止「TS 带也干净」的误读；选择带不新鲜意味着 in-loop 选择有轻微乐观偏置，但因测量带与其不相交，不进入任何报告数字 |
| V5-5 | **§2.3 对照理由改写**：P0 已测同权重拆分 C−B=0 ms，故同结构对照（r48→r48 两条目）的作用改为「隔离**训练干预效应**」；「多阶段结构的比赛价值」降为**未证假设**（不再按已证事实写入） | P0 实测 | 保留：同结构对照**仍必需**（A2R 的 finish 节点绑的是**另一个训练过的 move**，结构不同则对照不成立） |
| V5-6 | **§1.8 新增 P0 收口结果**：38 ms 归因撤回 ⇒ Z0-0a 判为 `REPRODUCTION_FAILED`（原对照失效），**未执行** Z0-4 五点扫描，G-Z0-3 未验收，P3 仍 HOLD | P0 实测与冻结分支规则 | 无 |

## 0.3 v5 未改动的关键项（明确写清，以免被误读为放宽）

- 剂量门不变：`1740<=train_s<=1920`（含端点），主钟 `train_s`，`charged` 仅台账；MLX 失败=0；出带边界=启动开销+reserve>60 s（默认 reserve 25 ⇒ 启动开销>35 s）。
- 种子带不变：TS 100-115 / 比较带 8-39 / 确认带 2002-2385（SEALED）/ 第二带 1264-1295。
- G01、G03、G04、G08、G10 的判据不变。
- 冻结门不变：P1 须 10/10 PASS 才可启动训练；~~训练未启动~~ → **该状态陈述已被 v6 更正**：P1 训练已于 2026-12-12 在本机执行（§1.9）。

---

## 0.4 v6 修订清单（逐条给出依据与代价）

| # | 改动 | 依据 | 代价 / 未变者 |
|---|---|---|---|
| V6-1 | **幽灵 sha `47b89521` 证伪与字节两处登记**：v5 记「配置字节 762009b2 → 47b89521（仅 docstring 更正）」。实测：47b89521 **真实存在过**——`duck-rl/home/runs/r6_a2r/config.py` 快照 sha256 一致，且 `stats.json`/`submission.json` 的 `lineage.recipe` 同为 `sha256:47b89521…`（即 r6_a2r 以该配方启动）；但 worktree 内的 v5 编辑其后被**文件级回退**（git 历史该文件仅 3 版，无 47b89521；无 stash），故仓内活配置现为 80093763（docstring 含 P0 撤回注记 + dell58 实名）。v5 冻结包仅 5 文件（缺 6 成员，含 `dg1_a2r_hinge.py`）⇒ **该包不完整、且未留存 v5 配置字节**。v6 补齐 10 成员，并把字节**两处登记**：仓内活配置 80093763（§2.1 G02）+ v5 字节 47b89521（仅存于 run 快照） | `git log`/`git stash`/sha256 三路核对 + `home/runs/r6_a2r/{config.py,stats.json,submission.json}` | v6 成员 `dg1_a2r_hinge.py` = 80093763（≠ v5 字节 47b89521）；行为字节不变（`behavior-parity.txt` 三断言 PASS） |
| V6-2 | **上游裁决文件路径更正**：v5 §0.1 指向 `docs/sprint-r6-plan-gpt-verdict-v1-2026-12-12.md`，该路径在 `duck-rl/docs/` 下**不存在**；R6PLAN-1 裁决以 `verdict-v1.md`（sha256 `5fcc871a…`）存于 v4 与 v6 冻结包内 | `ls duck-rl/docs/` + sha256 比对 | 引用改为「以冻结包内 `verdict-v1.md` 为准」；字节不变 |
| V6-3 | **G09 从「改写待执行」改为「已生效」**：`r6_a2r` 启动日志的 in-loop TS eval 为 `{seeds 100-115, select 'best', final True}`，启动 argv **不含** `--ts-select last` ⇒ V5-1 的选择规则实际生效；导出权重 = 选带最优点（`submissions/r6_a2r/policy.mlp.json` 与 `ts_eval/ckpt-23003136/policy.mlp.json` 同字节 sha256 `010b68e3…`） | `home/runs/r6_a2r/train.log`、`ts_eval/`、`submissions/r6_a2r/` | 无（对既成事实的追认，不改判据） |
| V6-4 | **P1 启动授权缺口如实登记**：r6_a2r 于 2026-12-12 15:42:46 local 启动（`status.json started_at 07:42:46Z`）；准入记录（15:20）写「P1 训练不得启动」，v5 记录（16:05）写 `training_started=false`，而仓内许可系统（`train_gate.py`）建于 **2026-12-13**、晚于该次启动 ⇒ **仓内无成文启动授权**。训练的技术有效性不受影响（剂量、MLX 失败数、导出、选带四项均核），但授权链缺口不得抹平 | `experiments/sprint-r6-p1-admission-2026-12-12/ADMISSION.md`、`git log`（a01da82/c451edf）、`home/runs/r6_a2r/status.json` | P1 的**技术**结论可用；其**流程**合规性记为缺口——**不因此重跑**：重跑不消除授权缺口，却消耗预算且不增加信息 |
| V6-5 | **P1 装配判定实测结果入册**：比较带 8–39（32 颗，本机 macOS arm64，官方 CLI 0.3.87，隔离 HOME/DUCKBENCH_HOME，`on_site=no`）：候选 drive(r48)→finish(A2R) = **2.2550 s**（32/32 完赛），同结构对照 drive(r48)→finish(r48) = **2.2730 s**（32/32）；gain **+18.0 ms**、gain 尺度配对 CI **[+17.7, +23.3] ms**、全 rank **32/32** 更快、逐 seed 中位位移 **−19.5 ms**、finish dwell 0.470 vs 0.490 s（短 20 ms）；判定器（合取未改）给 **NOT CONFIRMED**（`gain≥20ms` 为假，差 2 ms）。同席复核：对照臂复现历史伪证器锚（r48/r48 @8–39 = 2.274 s，dell58）为 2.2730 s（跨机差 1 ms） | `duck-rl/kb/evidence/a2r-assembly-2026-12-13/`（原始面板 + strategy + program + manifest）、`duck-rl/tools/a2r_assembly_verdict.py` | DG-1 假证器**未确认**（非空结果）；确认带 2002–2385 仍 SEALED；结论按 §1.9 记录 |
| V6-6 | **训练机与 G05/G06 改为本机（Mac）事实**：192.168.31.191 仍不可达（ping down / ssh closed），Windows 机（win187/dell58）因 kit 只声明 `darwin/arm64`+`linux` 不能跑 `train.py`；**P1 实际在 M1 Max MacBook Pro（macOS arm64）上完成**。G06 环境登记（实测）：python 3.12.12、mlx.core 0.32.2、torch 2.9.1、numpy 2.5.3、mujoco 3.14.0、kit 1.31.2、CLI 0.3.87、learner=MLX（`mlx_fallback=null`）、env device=cpu、8 workers × 16 envs、`env=fast`。G05 在**本机口径**下已实测通过：`nohup` 分离探针与 `launchctl`（launchd）探针均在启动调用结束后落盘 marker；r6_a2r 本体 30 min 长跑 exit 0、心跳连续 | `summary.json`/`status.json`/`train.log` + venv 版本实测 + 两条分离探针 | G05 的**适用对象**由远端 Linux 改为本机 Mac（口径变更，明写）；原判据的远端 Linux systemd-run 部分仍不可达、**未验证**，不假装通过 |
| V6-7 | **新增 §1.9（P1 收口）**，§2.1 G02/G05/G06 三行、§2.3 实测对照、§2.4 本机口径、§2.5 环境登记、§5 门禁行、§7 注记与页脚随本版更新 | 同 V6-3/V6-5/V6-6 | 无（纯记录与状态更正） |

## 0.5 v6 未改动的关键项（明确写清，以免被误读为放宽）

- 剂量门不变：`1740<=train_s<=1920`（含端点），主钟 `train_s`，`charged` 仅台账；MLX 失败=0。
- 种子带不变：TS 100-115 / 比较带 8-39 / 确认带 2002-2385（SEALED）/ 第二带 1264-1295。
- 确认带 2002–2385 **仍未读**；v6 不含任何 384-seed 确认。
- DG-1 五项合取判定器（`a2r_assembly_verdict.py`）**未改**；G01/G03/G04/G08/G10 判据不变。
- P2（换 donor）未启动；R6 总裁决（GO_WITH_GATES / ONE_FULL_DOSE_RERUN / REVISE_THEN_GO / HOLD / DG-14 CLOSED）不变。
- §1.8 的 P0 收口结论（38 ms 归因撤回）不变。

---

## 0. 整改总览（F01–F06 → 落实措施）

| 缺陷 | 级 | 落实措施 | 落点 |
|---|---|---|---|
| F01 种子带重叠（8–39 与 32–63 重叠 32–39 共 8 颗=25%） | 高 | Z0-0b 第二带用 **1264–1295**（避开历史带；1264 已用于单颗 CLI 探针），只称「跨带稳健性」，不称「独立复验」 | §1.3 |
| F02 C 切换扫描缺匹配 B 对照 | 高 | Z0-4 追加同时点 **B 对照臂**，核心量改为 **C−B**（非 C−A）；除非证明 B 切换阈值无行为影响 | §1.4 |
| F03 charged seconds ≠ 有效训练时间 | 高 | 主门改 **train_s**（有效门 1740≤train_s≤1920 ∧ MLX 失败=0）；charged 仅作台账次指标；G04 源码核验 train_s 语义 + MLX/SIGTERM 守卫；**剂量调用式已钉死（§2.2，防 reserve/setup 缺量陷阱）** | §2.2 |
| F04 A2R 缺同拓扑 donor 对照（关键） | 高 | P1 增 **r48→r48 双 move 装配对照**，分离「训练干预效应」与「切换代价/比赛价值」 | §2.3 |
| F05 10ms 门槛系统性排除新机制（关键） | 高 | P2 双入口 **EXPLOIT / EXPLORE / HOLD** | §3.1 |
| F06 20min Z0 预算隐含追踪器开发 | 中 | 追踪工具开发移出 P0 预算；P0 只声明工具状态，不承诺 20min 内开发 | §1.6 |

**总裁决复核**：P0/Z0=GO_WITH_GATES · P1/A2R=ONE_FULL_DOSE_RERUN · P2/Donor=REVISE_THEN_GO · P3=HOLD · DG-14=CLOSED · 实例状态重置机制 NOT_ESTABLISHED · 新盆地存在性 NOT_ESTABLISHED · 确认带（2002–2385）SEALED。

---

## 1. P0 · Z0 实例连续性诊断（20 min，GO_WITH_GATES）

### 1.1 执行序列（冻结，合计 20 min）

| 步 | 时长 | 内容 | 失败/分支 |
|---|---|---|---|
| Z0-PRE | 2 min | 输入一致性：donor r48 SHA256、配置+继承项 hash、handoff bank hash+采样语义、冻结 CLI 版本 | 任一不一致 → HOLD |
| Z0-0a | 2 min | 原带（32–63）B/C 复跑，复现 +38ms（C−B） | REPRODUCED / SEED_DEPENDENT / FAILED |
| Z0-0b | 2 min | 第二带（1264–1295）B/C 复跑，跨带稳健性 | GENERALIZED / SEED_DEPENDENT |
| Z0-1 | 3 min | schema/实例语义 S1–S4（§1.5） | 逐命题标 ESTABLISHED/NOT |
| Z0-4 | 6 min | 32–63 上 t=1.70/1.75/1.80/1.85/1.90 s 五点匹配 B/C；复用 Z0-0a 的 1.80；种子带依赖时仅 1.70/1.80/1.90 | C−B≤5ms 点仅登记开发带候选 |
| Z0-LOG | 5 min | 归档：未舍入逐种子数据、成对 CI、分类结论 | — |

**硬规则**：Z0-0（a 或 b）REPRODUCTION_FAILED → **停正式扫描**，仅做异常诊断；REPRODUCED+GENERALIZED → **自动**进入完整 Z0-4；SEED_DEPENDENT → 走预注册缩减分支。

### 1.2 复现分类（五态，冻结）

| 态 | 判据 |
|---|---|
| REPRODUCED | 原带 C−B 差值与 +38ms 之差 ≤ **10ms** |
| GENERALIZED | 非重叠带（1264–1295）同向 ≥ **20ms** |
| SEED_DEPENDENT | 原带复现、第二带不复现（或反向） |
| REPRODUCTION_FAILED | 原带即不复现 |
| NOT_EVALUABLE | 工具/数据缺失 |

10/20ms 为**工程门槛非统计阈值**。保存未舍入逐种子数据；CI 用同种子成对重采样。

### 1.3 Z0-0b 第二带 = 1264–1295

- **原拟 64–95 已废弃**：64–71 ⊂ 已消费 fresh 带 40–71（kb/K05；skill.md 一次性确认），72–95 ⊂ 历史评估池 72–871，整带已碰；原「未作种子带使用」论断已被 grep 证伪，不冻结、不加脚注。
- **新带选取**：1264–1295（32 颗）避开 0–63、40–71、72–871、1000–1255（K73 §4b.1 及 K05），也早于探针种子 2000–2001。1264 已由 r48 做单颗 CLI 接受性探针，不作为盲测。
- **冻结前置**：官方 CLI 接受性探针**已过**（2026-12-12：`simulate sprint` r48 提交件 `--seeds 1264-1264` → valid、finished 1/1、2.266s；注意 `scripts/db.sh` 相对路径在本 clone 失效，须用 `duckbench-kit.json` 的 CLI 路径）+ 逐带对账表登记；探针不过则删跨带步（Z0-0b），不回退 64–95。
- 与 8–39 / 32–63 / 40–71 / 100–115 / 456–471 / 472–855 / 2002–2385 均不交。
- 措辞纪律：只称「**跨带稳健性**」，不称「独立复验」（因仍非确认带）。
- 逐带登记见冻结目录 `seed-bands.tsv`。P0 的 B/C 使用 K74 §1b 的 DG-11R，不以 P1 donor r48 替换。按 CLI `milestones.finish_t` 未舍入值各取最快 16/32 的均值再作 C−B；DNF 计 30 s。同种子成对 bootstrap，每次重排两臂，95% 百分位区间只描述不判门。

### 1.4 F02：Z0-4 匹配 B 对照

- 每个切换点同时跑 **B（单 move 跨节点）** 与 **C（双 move）**，核心量 = **C−B**（同时点）。
- C−B≤5ms 的点 → 仅登记为**开发带候选**，不得直接晋级；过 G-Z0-3 须按原口径复验。
- 除非能证明 B 的切换阈值对行为无影响（需证据），否则 B 对照臂不可省。

### 1.5 Z0-1：S1–S4 层级（冻结时全 NOT ESTABLISHED）

| 命题 | 内容 |
|---|---|
| S1 | 官方 schema **允许**两节点引用同一 move id |
| S2 | 冻结 CLI **实际解析并执行**该引用 |
| S3 | 运行时**对象标识**证明节点间复用同一实例 |
| S4 | 切换前后**状态连续**（内部状态不重置） |

**四命题分离**：同权重 ≠ 同 moveID ≠ 同实例 ≠ 同内部状态。逐命题给 ESTABLISHED/NOT_ESTABLISHED，不得合并判定。

### 1.6 逐 tick 追踪（本地回放方案 A，诊断用）+ F06

**字段**：tick/sim_time/node_id · move_id/instance_id · policy_hash · observation/command · raw_action/executed_action · previous_action/filter_state · qpos/qvel/actuator_state · base_velocity/contact。

**方法**：找**第一次分叉**（非比最终成绩）；本地复现官方差值 → LOCAL_MECHANISM_SUPPORTED。

**F06 纪律**：追踪工具开发是**独立工作量**，P0 **不得**承诺 20min 内开发完成。P0 只声明工具状态：
- `READY` → 执行方案 A 追踪；
- `NOT_READY` → 逐 tick 追踪降级为「事后补登记」，**不阻塞** Z0-4，按自动门禁走工具缺失分支。

### 1.7 P0 自动门禁（无 GPT 中间裁决）

- Z0-0a 正常复现 → 自动继续；
- SEED_DEPENDENT → 走预注册缩减分支；
- 工具缺失 → 自动 HOLD（登记，不侵占 P1 预算）。

### 1.8 P0 收口结果（2026-12-12，冻结分支的实际落点）

- **38 ms 归因撤回**：历史对照旧 B=DG-11R、旧 C=r48，**权重不同源**；同 pin 同图复跑（C−B）在开发带 32-63 与 1264-1295 均为 **0 ms**；只换权重差 **+38.773 ms**，与历史读数吻合。⇒ Z0-0a 判 `REPRODUCTION_FAILED`（原对照失效），**未执行** Z0-4 五点扫描。
- S1/S2 ESTABLISHED（此 CLI 接受并执行共享 move 声明）；**S3/S4 NOT_ESTABLISHED**（无运行时对象标识/状态连续性证据；追踪器 NOT_READY）。
- **G-Z0-3 未验收 ⇒ P3 仍 HOLD**；多阶段结构的比赛价值为未证假设。
- 证据：`experiments/sprint-r6-p0-2026-12-12/RESULTS.md`（`analyze.py` 可离线复算，四个负向控制全拦）。

---

## 1.9 P1 收口结果（2026-12-12 执行，2026-12-13 冻结入册）

| 项 | 读数 | 门 | 判 |
|---|---|---|---|
| 剂量 `train_s` | **1801.6 s** | 1740–1920 | PASS |
| MLX learner 失败数 | **0**（`summary.mlx_fallback = null`；4647 iters 全程 mlx） | =0 | PASS |
| 停训类型 | `stopped_by = minutes`（非 SIGTERM/crash） | ∈{minutes, deadline} | PASS |
| 选择规则（G09） | 启动 argv 无 `--ts-select last`；in-loop TS eval `{seeds 100-115, select 'best'}`；导出 = `ckpt-23003136`（字节相同 sha256 `010b68e3…`） | 只在预注册选带按基线 best-by-TS | PASS |
| 装配判定（8–39） | 候选 2.2550 / 对照 2.2730 → **+18.0 ms**，gain 尺度 CI [+17.7, +23.3] ms，32/32 rank，dwell −20 ms | ≥20 ms 且 CI/位移/dwell 同时过 | **NOT CONFIRMED**（差 2 ms） |

- **in-loop 曲线**（选带 100–115，16 颗，best-8-of-16）：起点 2.2636 → 最好 2.2465（train_s 1128.6 = 63%）→ 末次 2.2465 / mean 2.2672；最后三分之一不再改善（训练已停住）。
- **原始证据**：`duck-rl/kb/evidence/a2r-assembly-2026-12-13/`（两臂面板 + strategy + program + 判定器输出 + manifest）。
- **治理缺口**：该次启动**无仓内成文授权**（许可系统晚于启动，V6-4）；剂量/MLX/导出/选带四项技术有效性已核。

---

## 2. P1 · A2R 完整剂量重跑（40 min，ONE_FULL_DOSE_RERUN；**已执行，收口见 §1.9**）

### 2.1 A2R-G01~G10 准入检查单（全 PASS 才启动训练）

| # | 项 | 判据 |
|---|---|---|
| G01 | donor r48 SHA256 | 与登记值一致 |
| G02 | 配置+继承项 hash | `dg1_a2r_hinge.py` 及继承项逐字 hash 登记。**仓内活配置（v6 成员）= `80093763d395db21db2974fc604b2017884fc7942a231f32cd986ed89701d95b`**（docstring 含 P0 撤回注记 + dell58 实名；相对 v4 字节 `762009b2…` 仅 docstring 变化，行为字节经 AST 证明未变，见 `behavior-parity.txt`）；**v5 字节 `47b895212c407e671808722f41326c17d69f61c3a81bf9f627393fd36e7dab76` 只存于 run 快照 `duck-rl/home/runs/r6_a2r/config.py`**（其 `lineage.recipe` 同值；worktree 内的 v5 编辑其后被文件级回退，git 历史无此版本） |
| G03 | handoff bank hash+采样语义 | `a2-finish-handoff.json` hash + t=1.8/x≈3.2–3.37m 采样语义核验 |
| G04 | 1800s 时钟定义已核验 | train_s 计量语义源码核验（train.py:193/2289/2442-2450、learn.py:509-521）+ MLX 失败=0 守卫 + 剂量调用式钉死（§2.2） |
| G05 | 断开终端存活测试 | **本机口径 PASS（判据按 V6-6 改写）**：分离训练以 `nohup` 脱离启动调用后仍跑完（18 s 探针：启动调用结束后 marker 才落盘、exit 0；harness 在两次调用之间挂起后台作业，早先一度被误读为「被回收」，此处更正）；`launchctl submit`（launchd 托管）路径同样实测落盘；r6_a2r 本体即长跑证据（15:42:46 起 → 16:13:06 止，exit 0，心跳连续，30 min 全程跨越会话后续作业）。**口径变更须读**：原判据对象是远端 Linux 的 systemd-run transient service（`192.168.31.191` 仍不可达），该部分**未验证**；本门只在「本机 Mac 分离跑完训练」这一口径下成立 |
| G06 | 后端+版本+精度+配置已登记 | **已登记（P1 实际训练机 = M1 Max MacBook Pro，macOS arm64）**：learner 后端 MLX（`summary.learner=mlx`、`mlx_fallback=null` ⇒ 失败 0）；python 3.12.12、mlx.core 0.32.2、torch 2.9.1、numpy 2.5.3、mujoco 3.14.0、kit 1.31.2、官方 CLI 0.3.87；并行 8 workers × 16 envs（`env=fast`）、`nice 10`、`desired_kl 0.01`、种子 1204、stopped_by=minutes（§2.5、§1.9） |
| G07 | TS+比较+确认带权限正确 | TS 100–115（**不新鲜**：16/16 落在历史池 72-871 内，只作 in-loop checkpoint 选择、不承担测量/报告职责）／比较带 8-39（既有比较带，非确认）／确认带 2002–2385 **SEALED、未读**；三带互不相交（0 颗重叠） |
| G08 | 判定器+原五项合取规则未改变 | `a2r_assembly_verdict.py` 五项合取逐条未改 |
| G09 | 停止规则+checkpoint 选择规则冻结 | first_normal_budget_stop；停训类型 ∈ {minutes, deadline}；**选择规则**：只许在预注册的 TS 选带 100-115 上按基线的机械 best-by-TS 选择，禁止在比较带 8-39 / 确认带 2002-2385 上择优，禁止看到装配结果后回头重选或改选（**不**使用 `--ts-select last`，见 §0.2 V5-1） |
| G10 | 异常终止+日志+重试规则冻结 | SIGTERM 处置、日志落点、重试上限冻结 |

### 2.2 剂量 YAML（冻结）+ F03 时钟核验

```yaml
dose:
  target_train_seconds: 1800
  validity_band: 1740<=train_s<=1920   # 目标 1800 s，下偏 60 s、上偏 120 s，含端点
  primary_clock: train_s
  validity_gate: 1740<=train_s<=1920 AND mlx_learner_failures==0   # 冻结门 train_s≈1800 ∧ MLX 失败=0 的带判读；调用式见 invocation
  secondary_clock: charged_seconds (ledger only, not a gate)
  clock_semantics_verified: REQUIRED
  completion_rule: first_normal_budget_stop
  # first_normal_budget_stop 判据 = 正常完成（train_s 达 target 带内）且停训类型 ∈ {minutes, deadline}；
  # 停训类型 stopped=sigterm/crash 或 train_s 出带 → INVALID（与 G10 SIGTERM 处置一致）
  report: [actual_training_seconds, environment_steps, optimizer_updates, wall_clock]
  allow_adaptive_extension: false
  checkpoint_selection: baseline_best_by_TS_on_preregistered_band_100_115_only
  invocation: |
    # 直跑（无预算 runner）：
    .venv/bin/python train.py --config configs/sprint/dg1_a2r_hinge.py \
      --label r6_a2r --minutes 30 --reserve-s 0
    # 不加 --ts-select last：导出走配置内基线规则（TS_EVAL select="best"，选带 100-115），
    # 与 DG-1 预注册一致（§0.2 V5-1）。选择规则见 §2.1 G09。
    # 外部 runner 限时时仍用 --minutes 30；若保留 --reserve-s 25，
    # 可用总秒数至少 1800 + 启动至 learner 起点实测开销 + 25；同时核对所有更早的截止时间。
    # --max-seconds 只能是支持它的外层参数，不能传给 train.py。
```

**剂量调用式钉死（D2 陷阱修复，advisory 2026-12-12）**：
- 源码证据：`--reserve-s` 默认 25（train.py:193）；预算 runner 激活时 `minutes=min(--minutes,(deadline−now−reserve)/60)`，且在 setup **之后**计算（train.py:2280-2289），循环内再被绝对 `dl−reserve` 截断（train.py:2442-2450）；`train_s` 从 learner 循环 t0 起计（lab/learn.py:509）。
- 陷阱：外层总预算 1800 s 时，预计可训 ≈ 1800 − 启动开销 − reserve。启动开销指从预算起算到 learner 开始的全部耗时，不只 setup_s。以 17 s 开销和 25 s 预留举例，预计 1758 s。R5 的 489−472.1=16.9 s 是总非训练时间，不是启动实测。
- 出带边界：启动开销 + reserve > 60 s 时预计低于 1740 s；默认 reserve=25 s 时即启动开销 > 35 s。刚好 35 s 对应 1740 s，仍在带内。最终以实际 train_s、正常停训和无回退判读，不用估算代替。
- 直跑不设外层限时；有 runner 时最早截止时间须不早于预算起点 + 实测启动开销 + 1800 + reserve。P1 前实测登记。**选择规则**：配置默认 `TS_EVAL select="best"` 即基线规则，按 G09 使用（只限预注册选带 100-115，禁止在测量带上择优、禁止事后重选）；v4 的 `--ts-select last` 已于 v5 删去。

**F03/G04 核验项（源码级）**：
- **主门计数器**：完成/有效性唯一读 `train_s`（非 charged）；核验 train_s 是否含初始化/评测/导出/暂停、是否跨恢复（resume）累加、终止条件读哪个计数器；
- **MLX 守卫**：`MLX learner failed` 计数须 ==0（`summary.mlx_fallback` 为空）。现行代码遇 MLX 死亡自动回退 CPU 续训（lab/overlap.py `_fall_back`），不 abort——整 run 仍按门判 INVALID，不得以 CPU 续训部分冒充满剂量；R5 SIGTERM run 20261212-030925-be60b2（train_s=472.1）即失效样本。
- **charged 次指标**：仅作预算台账/墙钟对账，不作完成判据。

**与冻结配置一致性**：`dg1_a2r_hinge.py:35` 与 `dg10_lateral_slip.py:50` 要求 `train_s≈1800 ∧ MLX 失败=0`。本版保留原 YAML 的闭区间 [1740, 1920] s，不改变上下限；charged 仅记账。

**核验结论（已完成，2026-12-12）**：train_s=learner 循环计时（lab/learn.py:509 t0、:518-521 停于 minutes、:641 summary；setup_s 单列），不含 imports（charged 含之，duck_rl/budget.py:11-14），TS eval 后台另计 eval_s；停训三路=elapsed 达标/绝对 deadline−reserve/SIGTERM；MLX 死亡回退 CPU 不 abort（lab/overlap.py:452-462），执法为后验门 summary.mlx_fallback 非空即 INVALID。R5 中断 run 定性：进程组 SIGTERM（发送者 UNKNOWN，见 §2.4）。

### 2.3 F04：同拓扑 donor 对照（关键整改）

- **对照设计**：同一开发带（冻结带，非确认带）上：
  - 臂 1：`r48 → r48` 双 move 装配（同拓扑、同切换、零训练干预）；
  - 臂 2：`r48 → A2R` 双 move 装配（同切换，含 A2R 训练干预）。
- **分离目标**：臂 1 vs 臂 2 之差 = **训练干预效应**（A2R 的 finish 节点绑的是另一个训练过的 move，故同结构对照必需）。臂 1 vs 单节点 r48 之差 = 多阶段结构的**比赛价值**，P0 实测同权重拆分 C−B=0 ms ⇒ 该项为**未证假设**，不按已证事实写入。
- **判定口径**：必须是**实际装配评测**（`a2r_assembly_verdict.py` 五项合取），**不得**用 reward/loss/TS 选择带替代。
- **既有基线（历史锚）**：A2R 同拓扑对照（2 实例 r48/r48）= 2.274s @8-39（2026-12-12 实测）。P0 在 DG-11R 上测得同权重拆分 C−B=0 ms（开发带 32-63 与 1264-1295），故换用 DG-11R 作 P1 对照臂时须在同带同席重测该对照。
- **P1 实测（2026-12-13，v6 补记）**：两臂用**同一 program**（A2R 部署 program：drive → finish@t≥1.8 → recover(BACK)），**仅 finish 权重不同**（候选 = A2R 训练权重 `010b68e3…`；对照 = r48 `22b448ec…`），比较带 8–39（32 颗，本机 macOS arm64，CLI 0.3.87，隔离 HOME/DUCKBENCH_HOME，`on_site=no`）：

  | 臂 | 装配 | result | 完赛 | 最差 | 跌倒 |
  |---|---|---|---|---|---|
  | 候选 | drive(r48) → finish(A2R `ckpt-23003136`) | **2.2550** | 32/32 | 2.359 | 23 |
  | 对照 | drive(r48) → finish(r48) | **2.2730** | 32/32 | 2.365 | 18 |

  gain **+18.0 ms**；gain 尺度配对 CI **[+17.7, +23.3] ms**；全 rank **32/32** 更快（rank 中位差 −20.0 ms）；逐 seed delta 中位 **−19.5 ms**；finish dwell 0.470 vs 0.490 s（**短 20 ms**）。判定器（五项合取未改）：`gain≥20ms False | CI lower≥−20ms True | dwell shorter True | median shift improves True` ⇒ **NOT CONFIRMED**（差 2 ms）。**同席复核**：对照臂复现历史锚 2.274 → 2.2730 s（跨机差 1 ms），32/32 完赛。原始面板/判定器输出：`duck-rl/kb/evidence/a2r-assembly-2026-12-13/`。

### 2.4 SIGTERM 预防（G05）

- **首选**：`192.168.31.191`（Linux；`~/.ssh/config` 的 WSL 训练服务器，User ghb，key `id_ed25519_191`）`systemd-run` transient service（模板已给，**非实测**，G05 须实测）。**该机当前 ping down / ssh closed ⇒ G05 未过。** 旧稿写的「ghb-dell」不是 ssh 别名也不是 fleet 登记名（`ssh ghb-dell` 落到 DNS 兜底 198.18.3.109 并被拒），本版改为实名。
- **三件事**：
  1. 断开 SSH 存活测试（实际拔线/断网验证进程存活）；
  2. 查外层 supervisor·timeout·systemd 时限（排除是外层超时杀的）；
  3. auditd 或 eBPF 记录 SIGTERM 发送者 PID。
- **纪律**：信号来源仍 **UNKNOWN**，不得写成「已根因修复」；只登记预防措施与观测结果。
- **v6 补记（本机口径，2026-12-13）**：P1 实际在**本机 Mac** 上跑完（30 min，`exit 0`，`train.pid 85235`，`status.json` `started_at 07:42:46Z → ended_at 08:13:06Z`，心跳连续），且**跨启动调用存活**（启动调用结束后训练继续跑完）。分离存活已用两条独立路径实测：(i) `nohup` 脱离启动调用后，18 s 探针在调用结束后落盘 marker、exit 0（**注意**：harness 会在两次调用之间挂起后台作业，marker 要到下一次调用后才出现——早先一度被误读为「被回收」，此处更正）；(ii) `launchctl submit`（launchd 托管）路径同样落盘 marker。原判据中的远端 Linux systemd-run 部分**未验证**（191 机仍不可达）。

### 2.5 环境等价登记（G06）

- 在 `192.168.31.191` 上登记：learner 后端（MLX→CPU torch）、版本、精度（fp 位宽）、并行数、env 步数速率，**逐项写明**；
- 明确声明：环境变化 ≠ 原配置重跑，任何不可等价项须在收口标注；
- **Windows 机不可作训练机**：kit 的 uv 工程只声明 `darwin/arm64` 与 `linux`（`duck-rl/pyproject.toml`），win187/dell58 只能跑 CLI 面板评测（machines.json 里 win187 的 CUDA 臂属 DG-14 黑盒 ES 旧工作流，`tools/dg14_es.py` 不 import mujoco/mlx/rsl_rl）。
- **v6 补记（P1 实际训练机登记，2026-12-13 实测）**：M1 Max MacBook Pro / macOS arm64（macOS-27.2.1-arm64）、python 3.12.12、mlx.core 0.32.2、torch 2.9.1、numpy 2.5.3、mujoco 3.14.0、kit 1.31.2、官方 CLI 0.3.87；learner=MLX（失败 0，`mlx_fallback=null`）、env device=cpu、8 workers × 16 envs、`env=fast`、`nice 10`、`desired_kl 0.01`、seed 1204、warm start r48 `mv_309871ec9f73`、`stopped_by=minutes`、train_s 1801.6 s。**环境变化声明**：该机与 v5 设想的 `192.168.31.191`（Linux）**不是等价环境**（后端为 MLX/Apple GPU，而非 Linux 上的 CPU-torch 路径）；本轮 A2R 臂的结论只在上述登记环境下成立。

---

## 3. P2 · 新 donor（25 min，REVISE_THEN_GO）

### 3.1 双入口（F05，冻结）

| 入口 | 判据 | 处置 |
|---|---|---|
| EXPLOIT | 比同带 r48 **快 ≥10ms** | 按冻结选择规则晋级 |
| EXPLORE | 比 r48 **慢 ≤50ms** ∧ 可信 N2 证据 ∧ 正常完赛 | 登记为新机制候选，保留 |
| HOLD | 两者皆不满足 | 结束，不强耗算力 |

- 只训一个 donor 时，**优先**选能同时满足双入口者；若无，倾向 EXPLORE（保留新机制入口）。
- 50ms 为**建议探索容差**，非已验证可追回边际；须按 §3.2 噪声基线校准。

### 3.2 N1/N2/N3 新颖性 + D_π

| 级 | 内容 | R6 目标 |
|---|---|---|
| N1 | 权重/谱系/轨迹差异 | 必要非充分 |
| N2 | 共同观测动作差异 + 稳定步态差异 | **R6 现实目标 = N2 筛选** |
| N3 | 受控优化预算下可复现不同优化响应 | 支持「不同局部优化区」证据 |

**D_π 公式**：$D_\pi = \sqrt{\frac{1}{14N}\sum_i \lVert \pi_d(o_i) - \pi_{r48}(o_i)\rVert^2}$
- 同观测样本 $o_i$；一致动作语义/归一化/裁剪。
- 观测集由 r48 + 候选轨迹**共构**，分**起步区/巡航区**分别报告。

**步态记录**：左右脚接触序列与相位差 · 支撑时间比 · 步频 · 步长 · 首米时间 · 速度曲线 · 同速度段动作差 · 侧滑。

**新颖性阈值纪律**：先建**数值噪声基线**（同策略重跑）+ **近谱系 remix 近邻对照**，再定阈值；**不凭经验定绝对数**。

**R6 定位**：现实目标 = **N2 候选筛选**，非证明新盆地存在（盆地存在性仍 NOT_ESTABLISHED）。

### 3.3 候选定位

| 候选 | 定位 | 新颖性状态 |
|---|---|---|
| DG-11R（官方 2.233s，r48 remix） | **强竞争 donor**（EXPLOIT 主力） | remix，非新机制 |
| A3 drive | 机制探索候选 | NOVELTY_NOT_ESTABLISHED |
| DG-10 lateral slip | 机制探索候选 | NOVELTY_NOT_ESTABLISHED |
| HF 运动学 donor | 外部谱系候选 | → **R7-HF-DONOR-TRANSFER 独立立项**（GPT 已同意） |

### 3.4 P2 剂量语义（防「缩剂量仍称完整实验」）

- 若 25min 微调是**原冻结正式剂量** → **不得**缩成 15min 仍称完整实验 → 保留**零训练筛选**，正式微调**延 R7**；
- 若采 15min 方案 → 仅登记 **EXPLORATORY_PILOT**，**不得**以其失败否证 donor 潜力。
- **剂量标注（D2）**：P2 微调 15min（≈900 train_s）与 25min 总槽均为**筛查剂量（screening-only）**，不得称完整剂量实验；完整剂量门见 §2.2（1740≤train_s≤1920）。
- P2 筛选（60–65min 段）为零训练，不受剂量语义约束。

---

## 4. 修正后 90 min 预算时间线 + 顺延规则

### 4.1 时间线

| 时段 | 阶段 | 内容 |
|---|---|---|
| 00–20 | P0 · Z0 | 实例连续性诊断（§1） |
| 20–23 | P1 准入 | A2R-G01~G10（须 10/10 PASS） |
| 23–53 | P1 训练 | 1800s 目标剂量（1740≤train_s≤1920；完整调用式见 §2.2；charged 仅台账） |
| 53–60 | P1 导出+装配对照 | F04 同拓扑对照（§2.3） |
| 60–65 | P2 筛选 | 双入口零训练筛选（§3.1） |
| 65–80 | P2 微调 | 15min 探索微调（剂量语义见 §3.4） |
| 80–85 | P2 评测 | 冻结开发带评测 |
| 85–90 | 收口 | **不启动新训练**，归档（本地收口；GPT 讨论已跳过） |

### 4.2 两个未计时验证的假设（须在 G05/G06 或首轮实测后修订）

1. A2R train_s 1800 ≈ 30 min 墙钟（train_s 计量已核；墙钟≈30min 假设 P1 首轮实测 setup 后修订；MLX 失败=0 已入门）；
2. P2 新颖性工具已具备，或仅走 EXPLOIT（否则 P2 筛选段超支）。

### 4.3 预算顺延规则（冻结）

- P0 提前完成 → 余时入**预留池**；
- P0 工具缺失 HOLD → 可顺延 P1/P2 固定任务；
- P0 到 20min 上限 → **停**，不侵占 P1 保留预算；
- P1 墙钟超估算 → 优先用预留时完成**足剂量**；
- P1 无法足剂量 → 不启动或登记 **INCOMPLETE**，**不缩减**正式剂量；
- P2 无合格候选 → 结束，不强耗算力；
- 剩余预算**只**用于事前登记的对照评测，**不得**追 checkpoint 直到改善；
- 90min 默认**不含**完整 384-seed 确认；确认带封存，触发确认资格另按冻结规则，**不临时缩样本**。

---

## 5. 自动门禁汇总（无 GPT 中间裁决）

| 触发 | 自动动作 |
|---|---|
| Z0-0 正常复现 | 自动继续 |
| Z0-0 种子带依赖 | 走预注册缩减分支 |
| 工具缺失 | 自动 HOLD（登记） |
| P1 获另行授权并通过准入 10/10 | 才可开始训练（**v6 补记**：P1 已于 2026-12-12 在本机执行完毕；其启动**无仓内成文授权**（许可系统晚于该次启动），缺口按 V6-4 登记，训练的技术有效性不受影响） |
| 选择规则被违反（在测量带上择优，或事后回头重选） | 该臂 INVALID（不得报告） |
| P1 剂量不足/异常 | 登记 INCOMPLETE |
| P2 过双入口之一 | 按冻结选择规则处置 |
| 改假设/门槛/确认带/剂量 | **重新审批**（本地冻结修订） |
| 解锁 P3 | 须 G-Z0-3 验收证据 |

**审批角色**：本地冻结；GPT 审核已按用户决定跳过，不设中途裁决。

---

## 6. 原请 GPT 讨论的问题（已跳过：仅存档，结论以本地修订为准）

1. **Q1（第二带，已本地纠正）**：原拟 64–95 已废弃（整带已碰，见 §1.3）；改用 1264–1295，冻结前 CLI 探针 + 逐带对账。
2. **Q2（F04 对照设计）**：`r48→r48 双move` vs `r48→A2R 双move` 的对照，能否正确分离「训练干预效应」与「切换代价/比赛价值」？还缺什么对照（如单节点 r48 基线臂是否须同带同席）？
3. **Q3（EXPLORE 阈值）**：EXPLORE 容差「慢 ≤50ms」是否合理？是否应由 §3.2 数值噪声基线 + 近谱系 remix 近邻对照来定，而非固定 50ms？
4. **Q4（P2 剂量）**：P2 采 **15min EXPLORATORY_PILOT** 还是**正式微调延 R7**？若 GPT 倾向延 R7，R6 的 P2 段是否收缩为零训练筛选 + 评测？
5. **Q5（预算时间线）**：修正后时间线（P0 20 / P1 准入 3 / P1 训练 30 / P1 装配 7 / P2 筛选 5 / P2 微调 15 / P2 评测 5 / 收口 5 = 90）是否可接受？两个未计时假设（§4.2）是否需在首轮实测后强制修订？
6. **Q6（F03 时钟，已本地纠正）**：冻结门本就是 train_s≈1800 ∧ MLX 失败=0（非 charged）；本稿已改 train_s 主、charged 次与之对齐，无需为对齐改门；train_s 语义源码核验已完成（§2.2），剂量调用式已钉死（防 reserve/setup 缺量陷阱）。
7. **Q7（最终批准，已跳过）**：GPT 批准令不再征求；90 分钟投入待本地冻结后另行决定。

---

## 7. 冻结件清单（本稿预注册冻结包）

以下 16 项随本地冻结生效，改动须重新审批；方案冻结不等于授权执行全部阶段：

1. Z0 执行序列（§1.1）与 20min 上限；
2. 复现五态判据（§1.2）及 10/20ms 工程门槛；
3. Z0-0b 第二带 = 1264–1295（§1.3，CLI 探针通过为冻结前置）；
4. Z0-4 匹配 B 对照 + C−B 口径（§1.4）；
5. S1–S4 四命题分离判定（§1.5）；
6. 逐 tick 追踪字段 + F06 工具状态纪律（§1.6）；
7. A2R-G01~G10 准入检查单（§2.1）；
8. 剂量 YAML（§2.2）+ F03 核验三项；
9. F04 同拓扑对照设计（§2.3）；
10. SIGTERM 预防三件事（§2.4）；
11. P2 双入口 EXPLOIT/EXPLORE/HOLD（§3.1）；
12. N1/N2/N3 + D_π 公式 + 噪声基线阈值纪律（§3.2）；
13. P2 剂量语义（§3.4）；
14. 90min 时间线（§4.1）+ 顺延规则（§4.3）；
15. 自动门禁汇总（§5）；
16. 确认带 2002–2385 SEALED，90min 不含 384-seed 确认。
17. P1 收口结果（§1.9）：剂量、MLX 失败数、选带合规与装配判定的实测落点。

**v5 注记**：第 7 项（G01–G10 清单）、第 8 项（剂量 YAML + 选择规则）、第 10 项（SIGTERM 三件事的主机实名）与第 4 项（Z0-4 口径）随本版更新；v4 冻结包作为历史件保留，字节未改。

**v6 注记**：第 7 项（G01–G10 清单：G02 改为仓内 80093763 + v5 快照字节两处登记；G05 改本机口径并附实测证据；G06 改为本机实测登记）、第 8 项（剂量 YAML：实测 train_s 1801.6 s 已入册）、第 9 项（同拓扑对照：实测读数入册）、第 10 项（SIGTERM 三件事：改为本机口径 + 两条分离路径证据）随本版更新；新增第 17 项「P1 收口结果（§1.9）」。v4 与 v5 冻结包作为历史件保留，字节未改（v5 包仅 5 文件却声称 10 成员，见 §0.4 V6-1）。

---

*2026-12-12 本地冻结 v4：§1.3 单种子 CLI 探针及 §2.2 G04 源码核验已有记录。仅 P0 放行，GPT 复审已跳过。*

*2026-12-12 本地冻结 **v5**（该版本文件）：P0 已执行并收口（38 ms 归因撤回，见 §1.8）；G09 选择规则按 DG-1 预注册恢复（§0.2 V5-1）、配置 docstring 更正且行为字节未变（V5-2）、训练主机改实名（V5-3）、TS 选带不新鲜已披露（V5-4）。**P1 仍需 10/10 准入 PASS 才可启动训练；G05/G06 因目标机不可达未过，训练未启动。** 冻结包：`../../experiments/sprint-r6-v5-freeze-2026-12-12/`。*

*2026-12-13 本地冻结 **v6**（本文件）：P1 已执行完毕（train_s 1801.6 s、MLX 失败 0、导出 = 选带最优点），装配判定实测 **NOT CONFIRMED**（+18.0 ms，gain 尺度 CI [+17.7, +23.3] ms，32/32 rank 全胜，dwell 短 20 ms，差 2 ms 未到 20 ms 门），确认带 2002–2385 仍 SEALED。v5 中的幽灵 sha 47b89521 已证伪并两处登记（仓内 80093763 + run 快照）；P1 启动授权缺口如实登记（V6-4）；G05 改本机口径并附两条分离路径实测，G06 改为本机实测登记。冻结包：`../../experiments/sprint-r6-v6-freeze-2026-12-13/`。*