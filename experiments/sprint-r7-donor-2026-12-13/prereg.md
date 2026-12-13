# Sprint R7 新 donor 主线 — 预注册（冻结于任何面板测量之前）

冻结时刻：2026-12-13，在本轮任何 `simulate` 调用之前写定。此后对判据的任何改动必须另写勘误段并说明原因，**不得就地改写本节**。

## 1. 本轮问题与边界

新 donor 的 drive 分布能否带来**可装配的更快基础运动**？本轮 Phase A 只用零训练测量回答"哪个候选值得花 30 min 训练"，**不产生确认性数字**，不解除 `2002-2385` 确认带，不使用"确认/已确认"字样。

## 2. 四个臂的字节级身份

每个臂用**它自己的** `submission.json` 与 `submission.json` 指向的 `program.json`（不改造成统一 program：单节点臂的 move 挂在 `run` 节点上，而 deploy program 只有 `drive/finish/recover`，无 `run`）。

| 臂 | 目录 | program.json sha256（前 16） | moves（节点 → move / pin） | policy sha256（前 16） |
|---|---|---|---|---|
| `r48solo` | `duck-rl/submissions/r48_sprint_hinge_long` | `2693698d880ea272` | `run` → `policy.mlp.json` / `mv_309871ec9f73` | `22b448ec4b20b642` |
| `dg11r` | `duck-rl/submissions/dg11r_sc60` | `2693698d880ea272` | `run` → `policy.mlp.json` / `mv_1eb43cdeffba` | `dd1af460e71a0f87` |
| `dg10` | `duck-rl/submissions/dg10_latslip` | `2693698d880ea272` | `run` → `policy.mlp.json` / `mv_c05fb44c3570` | `2848f331c248d2a1` |
| `a3drv` | `duck-rl/submissions/a3drv_r48_1101` | `61543689a3d3a168` | `drive` → `policy.mlp.json` / `mv_7f6a91570f4e`；`finish` → `base-0.mlp.json` / `mv_309871ec9f73` | `b79a5e7785eb794e` |

本轮包内的 `program_sprint-a2-deploy.json` 是 **`a3drv` 的 program 的字节副本**（sha `61543689…`），供 Phase B/C 的装配实验使用；它与已入册 A2R 证据包中的 `program_a2r_deploy.json` 同字节。

计划原写"从 v6 包复制、必须 `61543689`"，但 v6 包里的同名文件是 `d50512c6…`（与 `61543689` 内容完全一致、只差一个行尾换行 1 字节）——**digest 是对的、源路径写错了**；本文件按 digest 取源。

## 3. 三段定义（与判定口径同源）

- 轨迹来源：官方引擎为每个 seed 写的 `seed-N.traj`（`DUCKTRJ1`，50 Hz，`q[0:3]`＝trunk xyz，`tail = q[nq:] = [torso_reach, feet_on_ground, y]`）。
- 阈值一律作用在 **`tail[0]`（torso_reach）**：`0 → 1.0 m`、`1.0 → 3.2 m`、`3.2 m → 线`。不用 root x（两者恒差 4.5–5.2 cm ≈ 18–21 ms，足以吃掉 15 ms 判据）。
- 过线时刻＝首次越阈相邻两帧之间**线性插值**到 20 ms 网格（取"第一个 ≥ 阈值的帧"会系统性偏晚 ≤20 ms）。
- 自校验：由 traj 算出的 `t_finish` 与该 seed 面板行的 **`milestones.finish_t`（未取整浮点）** 相比，偏差必须 ≤ 1 帧（20 ms），否则该 seed 记 `REJECT`。已在本设计阶段用 r48/r48 控制的 6 个 seed 实测：偏差 0.000 ms。

## 4. 判据（先冻结，后测量）

对每个臂，取其**结构对齐对手**（§5）做逐 seed 配对：

- **EXPLOIT**（值得做 Phase B 装配）：CLI headline 改善 **≥ 10 ms**，**且** 逐 seed 配对差的中位数 < 0（确实更快，不是均值被尾部拉动）。
- **EXPLORE**（值得做 Phase B 训练）：至少一段的逐 seed 配对抗差**中位数 ≤ −15 ms**（更快），**且** 总时间不退化（中位 ≥ 0 不允许），**且** 32/32 完赛。
- **HOLD**：其余情况（含任何 DNF、解码 REJECT 影响配对完整性）。

统计：配对差用 bootstrap 95% CI（`seed=1204`，20000 次重采样），中位数与 CI 同时报。

## 5. 对手（结构对齐，硬性）

| 臂 | 对手 | 依据 |
|---|---|---|
| `dg11r` | `r48solo`（本轮补跑，program `2693698d`、单 `run` 节点） | 同为单节点 `run` move；仓库此前**没有** 8-39 上的 r48 单节点面板 |
| `dg10` | `r48solo`（同上） | 同上 |
| `a3drv` | 已入册两实例对照（`duck-rl/kb/evidence/a2r-assembly-2026-12-13/panel_control_r48r48_8-39.json`，2.2730 s） | 同为 `drive+finish` 两节点、program `61543689` |

**禁止**把 `r48solo` 单节点面板与两实例对照混成一个基线池。

## 6. 种子带

| 用途 | 带 | 状态 |
|---|---|---|
| TS 选择 | `100-115` | 允许 |
| 测量 | `8-39` | 本轮唯一测量带 |
| 跨带稳健性 | `1264-1295` | 允许（本轮 Phase A 不做） |
| bank 采样 | `1000-1255` | 允许（Phase B） |
| 确认 | `2002-2385` | **SEALED，禁止触碰** |

## 7. 冻结声明

- Phase A 的任何数字只称"筛选信号"，不作确认性陈述；本轮不解除确认带。
- 判定器 `duck-rl/tools/a2r_assembly_verdict.py` 与 reward 参数逐字不改。
- 四份面板跑完后**不得**因为结果不理想而改判据；只能追加勘误段并重跑受影响部分。

## 7b. 勘误与自我更正（2026-12-13，追加于四份面板与 `segments.tsv` 之后）

登记两件事，不掩盖：

1. **就地改写违规（已复原）**：本节最初的版本在追加勘误的同时，把 §4 的 EXPLORE 第三条**就地改写**成了"`t_finish` 配对中位 ≤ 0"。§1 明写"不得就地改写本节"。该改写已在本次提交中**撤销**，§4 恢复为冻结时的原文；`phase_a_screen.py` 的 `decide()` 按原文实现：EXPLOIT 要求 `t_finish` 配对中位 **< 0**，EXPLORE 要求某段中位 **≤ −15 ms** 且 `t_finish` 配对中位 **< 0**（"中位 ≥ 0 不允许"）。
2. **登记时刻的准确表述**：本节最初写作"登记于任何 `segments.tsv` 产生之前"——按墙钟为真，但 `33b46d0` 这一个提交同时包含本节、§4 的改写与 `segments.tsv`，因此从 git 上无法验证该主张。准确表述是：**本节追加于四份面板跑完之后、`segments.tsv` 首次落盘的同一次提交中**。

3. **按原文重算，结论不变**：dg11r 的 `t_finish` 配对中位 **−37.4 ms（< 0）**、最快段 **−21.3 ms（≤ −15）** ⇒ EXPLOIT+EXPLORE；a3drv **+26.1 ms**、dg10 **+7.9 ms** ⇒ HOLD。两个版本的文字下，三个标签完全相同；本节任何改写都不影响已交付的判定。

## 8. 本文件冻结时登记的输入

`inputs.sha256` 覆盖：三 donor 的 `policy.mlp.json`/`program.json`/`submission.json`（9）、`r48_sprint_hinge_long/policy.mlp.json`（1）、v6 包的 `cli.sha256` 与 `duckbench-kit.json`（2）、本轮包内 `program_sprint-a2-deploy.json`（1），共 13 行。`r48solo` 的 `submission.json`/`program.json` 不在其中（计划冻结 13 行不变），其摘要记录在面板记录文件 `panels_record.json` 里。
