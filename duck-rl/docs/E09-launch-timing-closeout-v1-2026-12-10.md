# E09 起步时序干预 · P7 CLOSEOUT（证据收口及机制裁决）

- **campaign_id**: `e09-launch-timing-2026-12-10`
- **experiment_id**: `e09-launch-timing-screen-v1`
- **收口日期**: 2026-12-10
- **冻结依据**: `duck-rl/docs/specs/2026-12-10-e09-sprint-launch-design.md`
  （P0–P7 执行顺序见其 line 90；DNF 口径见其 line 18；零方差处理见其 line 78；
  **判决原因码表见其 line 66–78**；复核冻结状态机见其 line 82）
- **外部评审**: `duck-rl/docs/E09-launch-timing-gpt-review-verdict-v1-2026-12-10.md`（89/100，REVISE → CONDITIONAL GO）；其中 5 条 advisory 已逐条核，见 §6

## 1. 终态

**screen 阶段裁决 `NO_SIGNAL_IN_GRID`**（spec line 71 的判决原因码：*8 个开发调度有效完成，但无一满足筛选条件*）。

流程停在 **`SCREEN_COMPLETED`**：P5 FREEZE（冻结候选）未到达 ⇒ 无冻结记录 ⇒ **复核池 16–39 未消费**，
P6 CONFIRM 未运行 ⇒ **spec line 82 的三个复核阶段终态（`LOCAL_SIGNAL` / `CONFIRM_FAIL` / `UNRESOLVED`）
一个都没有产生**。本次不是"复核未通过"，而是"根本没有进入复核"。**无权重提交**。

关于"有效完成"的读法：8 个调制的**执行**是有效的（干预生效、无回放漂移、遥测完整——
L1+L2 取证对每个 seed 成立），其**结果**是 DNF；而筛选条件本身包含"全部完赛、0 次前终点跌倒"，
故 8 个调度**无一满足筛选条件** ⇒ 落到 `NO_SIGNAL_IN_GRID`，而非任何 `UNRESOLVED_*`
（后者对应身份不完整 / 回放漂移 / 遥测失效，本次均不成立）。

## 2. 机制裁决（分三层：实测 / 解释 / 未被检验）

### 2.1 实测（全部来自归档证据包，可零 episode 复算）

| 事实 | 值 |
|---|---|
| 调度数 / 合格调度数 | 8 / **0** |
| 8 个调度中"每个 seed 都跌倒"的调度数 | **8 / 8** |
| 调度 seed 总数 / 其中跌倒数 | 64 / **64** |
| 有任一 seed 完赛的调度数 | **0 / 8** |
| 跌倒发生时刻区间 | **0.18 – 0.86 s** |
| 干预有效性 L1+L2 对每个 seed 成立 | **是** |
| 失败的门 | 8/8 调度均为 `first_meter` + `tail` + `total`（三项全败） |
| 零方差门（`degenerate_gates`） | 8/8 调度均为**空**（无退化区间被宣称高置信） |
| 历史三臂逐 seed 对账（vs 认证 M0） | **24 / 24 bit-exact** |

跌倒时刻 = 该 seed 的 episode 记录总时（跌倒使 episode 提前结束）。首米与尾段门的读数为
**未定义**（该 seed 从未越过 1 m 边界；归档 JSON 中写作 `null`），两道门因此 **fail-closed**。

### 2.2 解释（不是实测，标注为推断）

**冲刺步态对"单腿 20–40 ms 动作相位偏移"零容差**：干预在 0.18–0.86 s 内即把鸭子打倒，
**在任何可测的速度差出现之前**就已致命。故本次网格产生的是**无信号**（干预先杀死实验），
**不是**"首米杠杆被否证"的负结果。

该解释的**混淆项**（本网格无法分离）：左右腿身份、延迟档 {1,2} tick、作用窗 {10,20} tick
三者的效应被绑在同一次 screen 里，未做正交分解。

### 2.3 未被检验（明确留口，不得当作已否证）

**首米杠杆本身仍然开放**：sn3 分区账里 86% 的时间赤字集中在第一个 1 米（K55 §1）。本次 screen
只检验了"时序偏移"这一个干预族，且它先被机制杀死 ⇒ **本次结果不构成对首米杠杆的否证**。
要检验它需要**新的 spec 版本 + 新的 episode 预算 + 重新评审**（见 §8 重开条件）。

## 3. 判据口径修正对本次结果的影响（已修，结论未变）

外部评审 advisory 指出：跌倒使 episode 提前结束 → 记录总时**偏小（快）** → total 门会把一次
跌倒读成"大幅改善"。核为**真缺陷**（`fbdd161` 已修）。在本包数据上：

| 口径 | 8 个调度的 total 门读数 | 门结论 |
|---|---|---|
| 修正前（未惩罚） | −1700.0 … −2132.5 ms | 8/8 **PASS**（假信号：读作"快 1.7–2.1 s"） |
| 修正后（DNF 记 30 s，spec line 18） | **+27675.0 ms**（8/8 相同） | 8/8 **FAIL**（实为大亏） |

**影响范围界定**：screen 路径另有两道硬判据（`all_finish`、`zero_pre_finish_falls`）挡在门之前，
故**本次 screen 的终态未被该缺陷改变**；但 confirm 路径的 total 门**确实暴露**（对照侧若在
16–39 上出现跌倒/未完赛，其总时偏小会直接放大差值）。修正后两侧同罚。

**本包的口径**：`screen_evidence_v2_scored.json` 为 spec line 18 口径下的权威门值；
`screen_evidence.json` 保留原始（未惩罚）门值，仅作对照。

## 4. 证据登记

**证据包**：`duck-rl/kb/evidence/e09-launch-timing-2026-12-10/`（本仓内该次 screen 的唯一权威字节来源；
`duck-rl/home/evals/e09-launch-timing/` 是当时的运行工作目录，**不是**证据来源）。
包内共 **11 个文件**，其中 `MANIFEST.sha256` 覆盖其余 **10 个**（清单不列自身）。

| 文件 | sha256 | 生成器 | 复算 |
|---|---|---|---|
| `README.md` | `9246dda8…8bfebeb5` | 本包说明 | 手工文档 |
| `screen_evidence.json` | `de2db7ca…dc40c41c` | `tools/e09_launch_timing.py --mode screen` | **不可重跑**（会再消费 88 episode，超 136 上限） |
| `screen_evidence_v2_scored.json` | `f19b757c…5b17811f` | `tools/e09_rescore_evidence.py --emit` | `--check`，**0 episode** |
| `reproof.json` | `7915011a…966fe9be` | `tools/e09_rescore_evidence.py --check` | `byte_identical = true` |
| `baseline_reconciliation.json` | `6b768b93…67f5da0b` | `tools/e09_baseline_reconciliation.py` | `--check`，**0 episode** |
| `closeout.json` | `ec6e0ac0…fd8cd3a5` | `tools/e09_closeout_pack.py` | `--check`，**0 episode** |
| `screen_verdict.json` | `3e6757a6…9e42bfaa` | screen CLI | 随 closeout 引用 |
| `golden/sn3_m0.json` | `248b3515…2eb02eda` | 认证 M0 产物 | 对账基准，其 sha256 亦写在 `baseline_reconciliation.json` 的 `arms[*].golden_sha256` |
| `golden/a1_m0.json` | `a62fe1b7…d081e1fa` | 认证 M0 产物 | 同上 |
| `golden/b1_m0.json` | `13aafb5a…ace16ea9` | 认证 M0 产物 | 同上 |
| `MANIFEST.sha256` | `6632aa13…ab64f0df` | 本包重建 | `sha256sum -c MANIFEST.sha256` |

**三臂政策身份**（sha256）：`sn3` `509b269f…72a414a` · `a1` `cb1255c4…98436c6` · `b1` `5ad8cd6d…bd8366e`

**复算命令**（逐字可跑，全部 0 episode）：

```bash
cd duck-rl
PKG=kb/evidence/e09-launch-timing-2026-12-10
.venv/bin/python tools/e09_rescore_evidence.py --package $PKG --check
.venv/bin/python tools/e09_baseline_reconciliation.py --package $PKG --check
.venv/bin/python tools/e09_closeout_pack.py --package $PKG --check
(cd $PKG && sha256sum -c MANIFEST.sha256)
```

## 5. 预算账（spec 硬上限 136）

| 项 | 数量 |
|---|---|
| 历史三臂重放（3 臂 × 8 seed） | 24 |
| 时序网格（8 调度 × 8 seed） | 64 |
| **screen 合计** | **88 / 136** |
| 复核池 16–39（基线 + 候选各 24） | **0（未消费）** |
| 新增训练步数 | **0** |

本轮所有再计算（重算、对账、收口打包、收口自检）**消费 0 episode**。

## 6. 外部评审 5 条 advisory 的裁决

| # | advisory | 裁决 | 处置 |
|---|---|---|---|
| 1 | confirm 的 DNF/fall 被 total 门误读 | **成立 · 真缺陷** | 已修 `fbdd161`；本包记录修正前后门值 |
| 2 | tail = total − first_meter；全完赛 + 0 跌倒门槛 | 本已满足 | 核过代码，未改 |
| 3 | CI 系数随 n 变 | 门函数本已正确，但静默兜底是真隐患 | 改为未授权 n 直接拒（n=8→0.8362，n=24→0.4223） |
| 4 | 过程提醒（上一轮空转） | 过时 | CLI 已写/测/提交/跑通，两条硬约束均守 |
| 5 | A1/B1 身份与路径 | 与本仓结论一致；路径已处理 | 补三臂政策 sha256 身份绑定 + 24/24 对账归档 |

### 6.1 追记 2026-12-10（收尾自查发现的 repo-wide 文档过期验收式）

`papers/methodology-sop.md` §12 的复现清单写着「`refresh_refs.py --dry` ⇒ missing 应为 0」。
该式**已不可达**：12 条 `.work/` 临时产物被清理后确实不在仓库里，其记录早已是 UNVERIFIED +
显式备注（这是诚实状态，不是缺陷）。把过期验收式留在权威文档里，等于宣称一条永远为假的门。

可达的不变式必须**在任何检出里都成立**，包括 §12 面向的**新克隆**：那里 29 条 gitignored
产物同样不存在（公开克隆里没有），而它们在 KB 里仍是 VERIFIED ⇒「没有 VERIFIED 引用指向缺失
文件」在新克隆里为假 ⇒ 照它写门会让**每个读者**的复现配方非零退出。本轮实测：新克隆里 41 条
引用无处可寻，其中 29 条 VERIFIED、**0 条是 git 跟踪的文件**（全部是 gitignored 产物）。

因此不变式取**跟踪文件**这一侧：**没有 VERIFIED 引用指向一个缺失的 git 跟踪文件**（跟踪文件
在每个克隆里都在，缺失即检出损坏）。`scripts/kb/refresh_refs.py` 的门据此只对 git 跟踪路径
计数：dry 模式违例**非零退出**（写模式把该记录降级为 UNVERIFIED + 备注）；gitignored 产物
仍被逐条列出，其核对方式是**登记的 sha256**（需先取到产物），而不是「文件在不在」。
配 2 个新用例 + 1 个重写的用例，变异检验共 4 个（移除门、去掉跟踪豁免，均被杀）。
文档那一行随本次改动更新；**文档正文语义未动**，只改这一行验收式。

门的边界要说清，否则会被当成比它更强的检查：它只管**检出损坏**（工作树里缺了 git 跟踪的文件）。
若某文件被**提交删除**（删除进了 HEAD），该路径就不再是 git 跟踪文件，门**故意不报** —— 那时
问题变成「KB 引用了一个仓库里已不存在的路径」，信号是 refresh 的 missing 清单与备注（写模式把
它降级为 UNVERIFIED），不是门的退出码。

## 7. 本轮改动三组（逐组可核；对照 = 本分支 `HEAD`）

### 7.1 新建组（本轮新增，已入库）

| 路径 | 说明 |
|---|---|
| `duck-rl/tools/e09_rescore_evidence.py` | DNF 重算生成器（产物 + 复现证明） |
| `duck-rl/tools/test_e09_rescore_evidence.py` | 生成器测试（含变异敏感性） |
| `duck-rl/tools/e09_baseline_reconciliation.py` | 基线对账生成器（24/24 vs 认证 M0） |
| `duck-rl/tools/e09_closeout_pack.py` | 收口事实生成器 |
| `duck-rl/tools/e09_closeout_selfcheck.py` | 自述—实际对账闸门 |
| `duck-rl/tools/test_e09_closeout_selfcheck.py` | 对账闸门的变异测试 |
| `duck-rl/kb/evidence/e09-launch-timing-2026-12-10/**` | 证据包（11 个文件，含 `MANIFEST.sha256`） |
| `duck-rl/docs/E09-launch-timing-closeout-v1-2026-12-10.md` | 本文件 |
| `duck-rl/kb/K56-sprint-e09-launch-timing-screen-no-signal-2026-12-10.md` | KB 条目 |
| `scripts/kb/test_refresh_refs.py` | 追记 2026-12-10：KB 引用刷新器的测试（worktree 感知解析、哈希漂移不静默愈合、既有 note 不被 churn；含 2 个变异检验）——repo-wide KB 工具，非 E09 战役产物；追记 2026-12-10（第二轮）：+2 用例（缺失的 **git 跟踪** 文件而记录仍 VERIFIED ⇒ dry 非零退出；gitignored 产物缺失 ⇒ **不**失败但仍被逐条列出），变异检验共 4 个（移除门、去掉跟踪豁免，均被杀） |
| `kb/K57-saucer-a6-official-record-2026-12-09.md` | 追记 2026-12-10：**补登记** Saucer a6 官方提交（**65.86 rpm，#1 of 6**，attempt `d3d1t889953h`，2026-12-09，better than 92% of 25）——此前该回执只存在于 `r29/decisions.tsv` 与 `r29/saucer-gate-a6/`，KB 与 KG 均未登记，导致 `kb/PLAN.md` 的 Saucer 行一度写成 a5 的旧口径；随附 KG 三条记录（ATT/LB/CLM）与两条关系。**Saucer 战役产物，非 E09 战役产物** |
| `kb/K58-event-lever-map-retrospective-2026-12-10.md` | 追记 2026-12-10：**逐赛事杠杆映射复盘**（commit 5966b5ae01）——正典（`01-synthesis.md` / `02-literature.md` / `gpt-methodology-review.md`）已覆盖文献+方法论循环，本复盘只补「某赛事测过哪些杠杆、哪些未测」这一个缺口；已赢赛事（Steps/Saucer）杠杆表为空，已结案赛事（Sumo/Duels）单列，唯一未决为 Sprint（首米赤字 86%，**奖励反事实审计先行**）与 Wheel（平衡角课程卡 P0）。**综合既有 K 记录，不新增实测，非 E09 战役产物** |
| `duck-rl/docs/lever-map-gpt-consult-packet-v1-2026-12-10.md` | 追记 2026-12-10：**杠杆映射增量咨询包 v1**——只问 GPT「确认/否证第一个未测干预」，不问开放战略（同账号 GPT 非独立证据源，方法论评审第 4/8 轮）；Sprint 第一问为 K55 §4 奖励反事实审计（离线、零训练、目标对齐门），首米物理干预排在其后。**咨询包，非 E09 战役产物** |
| `r29/gpt-verdicts/lever-map-consult-r1.md` | 追记 2026-12-10：**GPT 杠杆映射增量咨询裁决 R1 原文**（`ART:GPT-LEVERMAP-R1`，sha256 `d9083295f3c0529f1e0d6855ecfcb72c073711ddc35d2cc0a8b0b17cecfca3de`，会话 `chatgpt.com/c/6b1aa453-840c-83e9-851a-b210ee19f7a3`，3 条 assistant 消息全 `finished_successfully`，25302 字符）——裁决 CONFIRM 3 / REVISE 4 / FALSIFY 0；证据等级 `CROSS_MODEL_CHALLENGED`。**咨询裁决产物，非 E09 战役产物** |
| `r29/literature/lever-map-r1-verified-citations.md` | 追记 2026-12-10：**L01/L02 引文我方核验记录**——GPT 转述不直接进 L3；我方抓取 arXiv HTML（Pan 2201.03544v2，sha256 `d867e46a…`）与 TeX 源码包（Skalse 2209.13085，sha256 `8da13519…`）做逐字子串匹配并定位章节（L01 §4.2、L02 §4.3，两条引文均逐字一致；L02 的 Pearson + 30 rollouts 方法细节亦一致）；Ng 1999 的 `UNVERIFIED` 登记不变。**文献核验产物，非 E09 战役产物** |
| `duck-rl/docs/specs/2026-12-10-sprint-reward-counterfactual-audit-v1.md` | 追记 2026-12-10：**Sprint 奖励反事实审计 spec v1（修正版，冻结待审）**——采纳裁决 REVISE，修正我方协议三处实质错误（Spearman 符号、绝对→相对优势、二态→三态门禁）与三处口径（seed 集冻结 8–23、48 episode→预算判定树、冲量诊断四项限定）；**未批准执行、不授权训练或提交**。**追记 2026-12-10（第二轮）：本 spec 已撤回（WITHDRAWN）——仓库里早已存在该审计（plan Task 2 / BLK-04 + 已提交的 `tools/e09_reward_probe.py`，7 个单测通过，从未执行），本文件重复实现且测量轴更弱（episode 级跨轨迹 Spearman 对 sn3 注定空结果，探针 docstring 已写明）⇒ 撤回理由与首跑结果见 K59；本 spec 从未批准执行 ⇒ 无预算消耗、无实验作废**。**审计 spec，非 E09 战役产物** |
| `duck-rl/tools/e09_reward_audit_three_arm.py` | 追记 2026-12-10：**三臂奖励审计合并层**（新增）——复用既有 Task 2 探针的 `score_reward`/`analyze_contrast`/`per_step_speed_alignment`，补它缺的一层：同 seed 配对只存在于**跨臂**（一个策略 ⇒ 每 seed 一条轨迹 ⇒ 单臂 H-R1 配对数恒为 0）；另按 plan 措辞直接计算 `hr1_objective_inversions` 并与工具自身 H-R1 **并列**报告（未改冻结 plan 的实现）；跨臂打分的 `REWARD_PARAMS` 一致性**不一致即 fail-closed**。追记 2026-12-10（第二轮）：**逐轨迹跌倒定位**（fell_at_s / fell_at_m / fell_zone，分区标签由 `m0_replay.ZONES` 轴判定）+ **scale_cur 透传**（默认 1.0＝未改物理）；**审计工具，非 E09 战役产物** |
| `duck-rl/tools/e09_hr2_fall_stratum.py` | 追记 2026-12-10：**H-R2 跌倒分层探针**（新增）——回答预注册的两问：(i) 真实跌倒轨迹**是否带有效完赛时间**（`fall_finished` 分层），(ii) 跌倒落在**哪个分区**（由 `m0_replay.ZONES` 轴判定，不靠邻近推断）；支持 `--scale-cur`（固件电流限缩放，≠1.0 即**改了物理**的臂，只能单臂用、不满足 D2 同物理配对）；单臂 ⇒ **不报** H-R2 反转数（需同 scale 的伙伴臂，另行授权）。**审计工具，非 E09 战役产物** |
| `duck-rl/tools/test_e09_hr2_fall_stratum.py` | 追记 2026-12-10：跌倒分层探针单测（11 例）——分区轴边界（3.499→cruise、**3.5→finish**、3.589→finish、越界→unknown）、Q1 的 fall_finished/fall_dnf 划分（`finished=True` 但无 finish_s ⇒ 仍算 DNF）、Q2 分区直方图与 missing→unknown、scale_cur 默认值＝未改物理、跌倒惩罚按剩余时间项计算（t=1.96 s ⇒ −801/步）。**审计工具测试，非 E09 战役产物** |
| `duck-rl/tools/test_e09_reward_audit_three_arm.py` | 追记 2026-12-10：合并层单测（8 例）——三臂共享一份 `REWARD_PARAMS`（跨臂不变式）、不一致即失败、单臂 0 配对而合并后 C(3,2) 配对、DNF 不进 H-R1、H-R1-OBJECTIVE 能计到反转、**工具自身 H-R1 在 clean 分层结构恒为 0**（与冻结 plan 措辞不一致 ⇒ 并列报告）、抽出的逐步对齐函数与原内联计算逐位相同、零方差返回 `None` 而非假相关。**审计工具测试，非 E09 战役产物** |
| `duck-rl/kb/evidence/e09-reward-audit-2026-12-10/**` | 追记 2026-12-10：**奖励反事实审计证据包**（README + three-arm.json + provenance.json + MANIFEST.sha256）——E09 Task 2（BLK-04）**首跑**：3 臂 × 种子 8–15 = 24 次重放、0 训练步、未动权重、未提交、非官方计分口径；逐步 reward-vs-vx 三臂一致为正（sn3 +0.197 / A1 +0.193 / B1 +0.197）；跨臂 H-R1-OBJECTIVE **0 反转 / 8 配对**；H-R2 **0 配对**（三臂不跌倒 ⇒ 不可判定）。**审计证据包，非 E09 战役产物** |
| `kb/K59-sprint-reward-counterfactual-audit-first-run-2026-12-10.md` | 追记 2026-12-10：**奖励反事实审计首跑记录**——含「正典里早有该审计（plan Task 2 + 已提交探针，从未执行）」的事件登记、我方 spec v1 的**撤回**（重复实现 + 测量轴更弱）、探针 H-R1 在 clean 分层结构恒为 0 的工具层缺陷、结论边界（能说/不能说）与下一步。追记 2026-12-10（第二轮）：§6 记咨询 R2 裁决（CONFIRM 1/REVISE 3）与**有条件放行**、H-R2 待冻结判据（D1–D3）。追记 2026-12-10（第三轮）：§3 补逐步奖励**分位箱**（launch→mid 强为正、cruise 饱和/回弯；plan 明写分位箱只作描述性，承重证据仍是 0/8 H-R1-OBJECTIVE）。**KB 条目，非 E09 战役产物** |
| `kb/K60-h-r2-asset-inventory-p0-p1-2026-12-10.md` | 追记 2026-12-10：**H-R2 资产盘点**（只读，未训练/未提交/未消耗 episode）——**P0 打不开**：全仓无任何 Sprint 逐步轨迹（唯一认证跌倒 = A1 种子 30，**finish 区 DNF**——越过 cruise 边界 3.5 m，无有效完赛时间 ⇒ 不可入配对）；**P1 充足**：主检出 `submissions/` 229 个导出目录含整条 sprint 链的 `policy.mlp.json`，附各候选的训练期跌倒先验；另记 modified-physics 备选臂（sn3 `--scale-cur 1.5` 5/32 跌倒，违反 D2 同物理要求）。追记 2026-12-10（第二轮）：§5.1 记**标签错误的根因**——本仓 `m0_replay.py` 模块 docstring 的分区轴曾过期（写 cruise 2–4.5 m，与代码的 3.5 m 分界矛盾），按文档读会把 3.589 m 的跌倒读成 cruise；docstring 已更正。**KB 条目，非 E09 战役产物** |
| `kb/K61-h-r2-fall-stratum-first-run-2026-12-10.md` | 追记 2026-12-10：**H-R2 跌倒分层首跑**（8 episode，种子 8–15，授权 `DEC:e09:h-r2-p1-minimal`）——两问答案：**Q1 有效完赛时间 0/2**（两次 reward 相关跌倒都是终止性 DNF）；**Q2 分区 accel 1 + cruise 1、起步区 0**。臂改为 `sn3 @ --scale-cur 1.5`（DEC 候选的训练环境跌倒率实测仅 0.75–0.95% ⇒ 8 episode 期望 0.07 次；E09-P2 记载 5/32=15.6% ⇒ 期望 ~1.25 次），**代价与种子不变**，局限＝改了物理 ⇒ 单臂用。**结构性结论：H-R2 的阻塞是环境/语义差异，不是样本量**（训练环境的 reward 相关跌倒终止；计分环境同一策略的跌倒非终止 19/19 完赛，而那里算不出奖励）。**KB 条目，非 E09 战役产物** |
| `duck-rl/docs/specs/2026-12-10-e10-sprint-first-metre-launch-term-design.md` | 追记 2026-12-10：**E10 首米起步损失项 spec（DRAFT 冻结待审，未批准执行）**——Stage A-I（分区**边际奖励/米**）与 Stage A-II（起步区**前向冲量分解** J+/J− + 逐接触点对账），冻结门 G-A1..G-A5 与原因码；Stage B 由**冻结裁决规则**决定是否立项，且**不在 spec 内新造干预族**（封闭清单只剩 `initial_posture`，可行性未验证 ⇒ Stage B 大概率不可执行——这是要如实交付的判断）。campaign cap ≤ 58 episode、**新训练 0 步、不提交**；前提里同时携带 **H-R2 结构性未决**与**起步保守未被检验**。**spec，非 E09 战役产物** |
| `duck-rl/kb/evidence/e09-h-r2-fall-stratum-2026-12-10/**` | 追记 2026-12-10：**H-R2 跌倒分层证据包**（README + stratum-sn3-scale15.json + provenance.json + MANIFEST.sha256）——本仓**第一次**在可算奖励的环境里跑出真实跌倒（seed 9 cruise / seed 13 accel，均 DNF），含逐轨迹首米/完赛/跌倒时刻/距离/分区/折扣回报、生成器与策略摘要、episode 账、scale-1.0 对照臂与计分环境跌倒记录摘要。**跌倒分层证据包，非 E09 战役产物** |
| `duck-rl/kb/evidence/e09-h-r2-asset-inventory-2026-12-10/**` | 追记 2026-12-10：**H-R2 资产盘点证据包**（README + `p0_a1_seed30_fall.json` + MANIFEST.sha256）——把唯一的认证真实跌倒从 gitignored 资产库抽取到**可从克隆核验**的字节上（源 `home/evals/t1-a1/m0.json`，sha256 `a62fe1b7…`），并随记两条口径：**不可重新计分**（只有每 episode 聚合、无逐步行）、**不可入 H-R2 排序配对**（finish 区 DNF）。**盘点证据包，非 E09 战役产物** |
| `r29/lever-map-consult-r2-brief.md` | 追记 2026-12-10：**增量咨询 R2 简报**（4 问 + §0 边界）——问的是**实测结果**而非协议：(a) 工具 H-R1 语义缺陷是否成立、plan 措辞的正确问题是什么；(b) 这批实测是否足以放行首米物理干预；(c) H-R2 不造数据的取证路径；(d) H-R2 可预注册统计判据；附件为实测原始输出 `three-arm.json`。**咨询简报，非 E09 战役产物** |
| `r29/gpt-verdicts/lever-map-consult-r2.md` | 追记 2026-12-10：**GPT 增量咨询 R2 裁决原文**（`ART:GPT-LEVERMAP-R2`，sha256 `e1634f9f1b6827ae6395d3db6ea1c3007d3b0991b862f6f7d37199b82c9f6f93`，会话 `chatgpt.com/c/6b1aa990-811c-83e9-8469-5141df9696ca`，1 条 assistant 消息 `finished_successfully`，15040 字符）——**CONFIRM 1 / REVISE 3 / FALSIFY 0**；(a) 工具缺陷**结构性成立**（"检测器对目标缺陷结构性失明，增加种子不能修复"）；(b) **有条件放行**限定性首米诊断，但**不足以关闭奖励机制审计**（8 配对 + 零跌倒覆盖）；(c) H-R2 取证**优先复用既有历史跌倒资产**，**禁止结果导向采样**；(d) 待冻结工程判据（40 有效独立配对、95% Clopper–Pearson 精确 CI、10% 实质性反转阈值）。等级 `CROSS_MODEL_CHALLENGED`。**咨询裁决产物，非 E09 战役产物** |
| `kb/K62-sprint-lr-unlock-negative-and-direction-2026-12-11.md` | 追记 2026-12-11：**Sprint 预算/MLX 回退陷阱与方向修正**——对照臂是坏跑（MLX learner 被 SIGTERM(-15) 后回退 CPU learner）⇒ 首版结论作废降为 INCONCLUSIVE；有效参照 `t1-a1`（满 20 min、MLX 活、19.3M steps、本地 best-8/16 2.2699、官方 2.27 s）⇒ **lr 地板不是瓶颈**；附全 run 同口径重算表、三份外部评审原文入库、`DEC:sprint:supervise`（长跑须受监管并核对 `train_s≈预算`）。**KB 条目，非 E09 战役产物** |
| `kb/K63-sprint-leaderboard-architecture-and-web-knowledge-gap-2026-12-11.md` | 追记 2026-12-11：**Sprint 榜单结构读取 + 网络侧知识缺口 + 本日臂的噪声地板修正**——领先者（#1 2.17 s 用 10 个独立训练的 move、#2 2.17 s 用 3 个且 meta 写明「克隆后分别训练」）是**多相位策略**，本仓只有单节点一条策略 ⇒ 差距是结构性的（2.27→2.17），非奖励项 7 ms 可补；本仓策略 0.197M MACs vs kit 上限 1M（5× 余量）；KB 的 40 条外部引用**全是学术论文、零条 DuckBench 网络侧知识**（缺口交 GPT R3 Q1）；同日记 r45 的单点差 0.58σ（平局级）、三处纠错（r44 非合法对照／eval 37% 为乘法非测量／冠军吞吐不稳）、以及 `skill.md` 的四条规范事实（8–39 选 + 40–71 确认、提交须本人授权、model 戳、每日 20 次）。**KB 条目，非 E09 战役产物** |
| `kb/external/gpt-ppo-ruling-2026-12-11.raw.md` | 追记 2026-12-11：**外部评审原文（PPO 裁决）**——外部模型对 PPO 配置的原始意见，逐字留档供复算，不作结论源。**外部评审原文，非 E09 战役产物** |
| `kb/external/gemini-ppo-ruling-2026-12-11.raw.md` | 追记 2026-12-11：**外部评审原文（PPO 裁决，Gemini）**——同上，逐字留档。**外部评审原文，非 E09 战役产物** |
| `kb/external/gemini-pipeline-review-2026-12-11.raw.md` | 追记 2026-12-11：**外部评审原文（管线评审，Gemini）**——同上，逐字留档。**外部评审原文，非 E09 战役产物** |
| `duck-rl/docs/gpt-consult-r3-sprint-web-and-phase-arm-2026-12-11.md` | 追记 2026-12-11：**增量咨询 R3 包**（Q1 网络侧知识检索 / Q2 多相位干预的确认-否证 / Q3 head_pitch / Q4 网络尺寸 / Q5 选型与确认协议）——按 K58 §6 的纪律只问增量、附**完整已测杠杆矩阵**（R1 缺项已补）、含本日实测与读榜事实与官网规范事实。**咨询包，非 E09 战役产物** |
| `duck-rl/programs/sprint-phase3.json` | 追记 2026-12-11：**Sprint 三相位 duckscript**（launch 0–0.3 s / drive 0.3–1.8 s / finish 1.8 s+，drive 与 finish 节点绑定当前最好策略的 move，训练节点由 config 的 WARM_MLP 覆盖）——K21 复测（其失效条件「换更强 base 策略后再组合」已满足）与 K06 失效条件（「handoff-bank 训练打通」）下的**程序内**多相位训练载体。**kit 侧程序资产，非 E09 战役产物** |

| `kb/K64-sprint-hinge-2x2-adjudication-and-official-receipt-2026-12-11.md` | 追记 2026-12-11：**E12 2×2 裁决与官方回执**——r48 hinge 30min 官方 2.27 s / #4 of 12（`dk3btg8dotam`，24/24 完赛）、同 seed 配对 bootstrap Δ=−0.0057 s CI [−0.0146,+0.0036] ⇒ `DIRECTIONAL_POSITIVE / INCONCLUSIVE`、GPT R3 五问裁决落地、workbuddy 模型探活清单。**赛事文档，非 E09 战役产物** |
| `r29/gpt-verdicts/lever-map-consult-r3.md` | 追记 2026-12-11：**GPT R3 增量咨询全文**（backend-api 取回去重后 35,043 B）——Q1 REVISE / Q2 CONFIRM / Q3 CONFIRM / Q4 REVISE / Q5 CONFIRM，证据等级 CROSS_MODEL_CHALLENGED。**外部评审原文，非 E09 战役产物** |
| `duck-rl/configs/sprint/sn_chain_hinge.py` | 追记 2026-12-11：**hinge 奖励配置**（r45/r48 使用；q=2.35、w_fast=40 工作点）——2×2 实验臂配置。**kit 侧配置，非 E09 战役产物** |
| `duck-rl/configs/sprint/sn_chain_r20.py` | 追记 2026-12-11：**r20 warm 卡对照配置**（r47 使用）。**kit 侧配置，非 E09 战役产物** |
| `duck-rl/docs/plans/2026-12-11-e12-pipeline-contract.md` | 追记 2026-12-11：**E12 管线契约**（配对 bootstrap 口径、提交闸）。**赛事文档，非 E09 战役产物** |
| `duck-rl/docs/specs/2026-12-11-e11-sprint-launch-bonus-training.md` | 追记 2026-12-11：**E11 起步奖励训练 spec**。**赛事文档，非 E09 战役产物** |
| `duck-rl/docs/specs/2026-12-11-e12-pipeline-contract-design.md` | 追记 2026-12-11：**E12 契约设计**。**赛事文档，非 E09 战役产物** |
| `duck-rl/tools/e12_noise_floor.py` | 追记 2026-12-11：**噪声地板探针**。**赛事工具，非 E09 战役产物** |
| `duck-rl/tools/e12_paired_bootstrap.py` | 追记 2026-12-11：**同 seed 配对 bootstrap**（GPT R3 Q5.3 口径，20k 次重采样）可复算工具。**赛事工具，非 E09 战役产物** |
| `duck-rl/tools/e12_perturbation_probe.py` | 追记 2026-12-11：**扰动探针**。**赛事工具，非 E09 战役产物** |
| `kb/generated/GRAPH.md` | 追记 2026-12-11：**KG 重建产物**（566 实体/479 关系）。**repo-wide 生成物，非 E09 战役产物** |
| `r29/gpt-verdicts/gpt-r3-execution-ruling-2026-12-11.md` | 追记 2026-12-11：**GPT R3 对执行结果的复核裁决**（CONFIRM / K64 ACCEPT_WITH_ERRATA / hinge HOLD / 战役 CLOSED_INCONCLUSIVE / 四项 ERRATA 与 bootstrap 校验缺口）。**外部评审原文，非 E09 战役产物** |

| `kb/K65-g0-clone-equivalence-gate-2026-12-11.md` | 追记 2026-12-11：**G0 门禁结案**——工具建成、18 项单测、裁决 NOT_EVALUABLE（sprint 缺 info.runtime）。**赛事文档，非 E09 战役产物** |
| `duck-rl/docs/specs/2026-12-11-g0-clone-equivalence-gate-design.md` | 追记 2026-12-11：**G0 spec v2**（two-clones；A1–A7 可判定口径）。**赛事文档，非 E09 战役产物** |
| `duck-rl/docs/plans/2026-12-11-g0-clone-equivalence-gate.md` | 追记 2026-12-11：**G0 实施计划**（5 tasks）。**赛事文档，非 E09 战役产物** |
| `duck-rl/programs/sprint-g0-c-strict.json` | 追记 2026-12-11：**C-strict 克隆程序**（launch/drive/finish 同绑 r45 policy）。**kit 侧程序资产，非 E09 战役产物** |
| `duck-rl/configs/sprint/g0_replay.py` | 追记 2026-12-11：**G0 门禁专用 env 配置**（RUN_PROGRAM=True）。**kit 侧配置，非 E09 战役产物** |
| `duck-rl/tools/g0_record.py` | 追记 2026-12-11：**逐 tick 动作/节点事件记录器**。**赛事工具，非 E09 战役产物** |
| `duck-rl/tools/g0_assert.py` | 追记 2026-12-11：**A1–A7 fail-closed 断言器**。**赛事工具，非 E09 战役产物** |
| `duck-rl/tools/g0_run.py` | 追记 2026-12-11：**一条命令 runner**（NOT_EVALUABLE→exit 3）。**赛事工具，非 E09 战役产物** |
| `duck-rl/tools/test_g0_assets.py` | 追记 2026-12-11：**G0 资产测试**。**赛事测试，非 E09 战役产物** |
| `duck-rl/tools/test_g0_record.py` | 追记 2026-12-11：**G0 记录器测试**。**赛事测试，非 E09 战役产物** |
| `duck-rl/tools/test_g0_assert.py` | 追记 2026-12-11：**G0 断言测试**。**赛事测试，非 E09 战役产物** |
| `duck-rl/tools/test_g0_run.py` | 追记 2026-12-11：**G0 runner 测试**。**赛事测试，非 E09 战役产物** |
| `duck-rl/tools/test_g0_register.py` | 追记 2026-12-11：**G0 登记完整性测试**。**赛事测试，非 E09 战役产物** |
| `duck-rl/tools/test_g0_fixes.py` | 追记 2026-12-11：**终审修复回归测试**（C1/C2/I4/I5/I6/M11）。**赛事测试，非 E09 战役产物** |
| `r29/gpt-verdicts/gpt-g0-gate-ruling-2026-12-11.md` | 追记 2026-12-11：**GPT 对 G0 结果的裁决**（SPRINT-G0-CLOSEOUT：CONFIRM / NOT_EVALUABLE 唯一正确 / 假绿反证 ACCEPT / E01–E02 两项文档整改）。**外部评审原文，非 E09 战役产物** |
| `kb/K66-sprint-speed-continuity-diagnosis-2026-12-11.md` | 追记 2026-12-11：**Sprint 挤时间诊断**——速度持续性算术（2.63 m/s ⇒ 1.711 s）、6 组零训练变体否证、speed 奖励 +12% 而 TS 不变、切段惩罚（+0.066 s/跌 12 seed）、段训练两条操作规则（窗口饱和 / TS eval 盲训）。**赛事文档，非 E09 战役产物** |
| `duck-rl/tools/sprint_ledger.py` | 追记 2026-12-11：**假设账本工具**（GPT 方法论落地：refuse-without-hypothesis/control/falsification、双层裁决、MDE 自动判定）。**赛事工具，非 E09 战役产物** |
| `duck-rl/configs/sprint/sn_launch_full.py` | 追记 2026-12-11：**launch 段整场窗口训练配置**。**kit 侧配置，非 E09 战役产物** |
| `kb/K67-embodied-optimization-framework-system-level-2026-12-11.md` | 追记 2026-12-11：**体系层定位**——证据驱动的具身智能体优化框架（L1/L2/L3 三层、四组件通用性判定、六缺口、双证据链、核心命题）。**体系文档，非 E09 战役产物** |
| `r29/gpt-verdicts/gpt-system-level-consultation-2026-12-11.md` | 追记 2026-12-11：**GPT 体系层咨询全文**（91,581 字符，SPRINT-SYSTEM-LEVEL-REVIEW）。**外部评审原文，非 E09 战役产物** |
| `docs/decisions/2026-12-11-sprint-post-A3-gates.md` | 追记 2026-12-12：**Sprint DG 闸门登记**（A3/A2R/DG-1…DG-14 + 附录 4「DG-10 的提交压到 DG-11R 落地后」+ 附录 5 DG-14 黑盒协议）。**赛事决策文件，非 E09 战役产物** |
| `duck-rl/configs/sprint/a3_drive_speed.py` | 追记 2026-12-12：**Sprint 臂训练配置**（DG-10 lateral/slip、DG-11 smooth 0.05、DG-12 smooth 0.0、A3 drive、tw 对照等）。**kit 侧配置，非 E09 战役产物** |
| `duck-rl/configs/sprint/dg10_lateral_slip.py` | 追记 2026-12-12：**Sprint 臂训练配置**（DG-10 lateral/slip、DG-11 smooth 0.05、DG-12 smooth 0.0、A3 drive、tw 对照等）。**kit 侧配置，非 E09 战役产物** |
| `duck-rl/configs/sprint/dg11_smooth_cut.py` | 追记 2026-12-12：**Sprint 臂训练配置**（DG-10 lateral/slip、DG-11 smooth 0.05、DG-12 smooth 0.0、A3 drive、tw 对照等）。**kit 侧配置，非 E09 战役产物** |
| `duck-rl/configs/sprint/dg12_smooth_zero.py` | 追记 2026-12-12：**Sprint 臂训练配置**（DG-10 lateral/slip、DG-11 smooth 0.05、DG-12 smooth 0.0、A3 drive、tw 对照等）。**kit 侧配置，非 E09 战役产物** |
| `duck-rl/configs/sprint/sn_chain_hinge_lb.py` | 追记 2026-12-12：**Sprint 臂训练配置**（DG-10 lateral/slip、DG-11 smooth 0.05、DG-12 smooth 0.0、A3 drive、tw 对照等）。**kit 侧配置，非 E09 战役产物** |
| `duck-rl/configs/sprint/sn_chain_hinge_q24.py` | 追记 2026-12-12：**Sprint 臂训练配置**（DG-10 lateral/slip、DG-11 smooth 0.05、DG-12 smooth 0.0、A3 drive、tw 对照等）。**kit 侧配置，非 E09 战役产物** |
| `duck-rl/configs/sprint/sn_launch_seg.py` | 追记 2026-12-12：**Sprint 臂训练配置**（DG-10 lateral/slip、DG-11 smooth 0.05、DG-12 smooth 0.0、A3 drive、tw 对照等）。**kit 侧配置，非 E09 战役产物** |
| `duck-rl/configs/sprint/tw_control_r48.py` | 追记 2026-12-12：**Sprint 臂训练配置**（DG-10 lateral/slip、DG-11 smooth 0.05、DG-12 smooth 0.0、A3 drive、tw 对照等）。**kit 侧配置，非 E09 战役产物** |
| `duck-rl/programs/sprint-phase3-r48.json` | 追记 2026-12-12：**Sprint 三阶段程序**（K66/K70 用的 r48 三相程序）。**赛事程序文件，非 E09 战役产物** |
| `duck-rl/tools/archive_late_speed_screen.py` | 追记 2026-12-12：**Sprint 零训练筛工具**（archive late-speed 筛 / r52 launch 屏）。**赛事工具，非 E09 战役产物** |
| `duck-rl/tools/r52_launch_screen.sh` | 追记 2026-12-12：**Sprint 零训练筛工具**（archive late-speed 筛 / r52 launch 屏）。**赛事工具，非 E09 战役产物** |
| `experiments/sprint-a2-phasestructure/RESULTS.md` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-phasestructure/sprint-a2-c2-strat.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-phasestructure/sprint-a2-c2.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-phasestructure/sprint-a2-c2r-strat.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-phasestructure/sprint-a2-c2r.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-phasestructure/sprint-a2-c3-strat.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-phasestructure/sprint-a2-c3.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-phasestructure/sprint-a2-clone-strat.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-phasestructure/sprint-a2-clone.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-phasestructure/sprint-a2-cloneB-strat.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-phasestructure/sprint-a2-cloneB.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-phasestructure/sprint-a2-cloneC-strat.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-phasestructure/sprint-a2-cloneC.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-zerotrain-transplants/RESULTS.md` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-zerotrain-transplants/sprint-a2-deploy-strat.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-zerotrain-transplants/sprint-a2-deploy.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-zerotrain-transplants/sprint-a2-feedplain-strat.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-zerotrain-transplants/sprint-a2-feedplain.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-zerotrain-transplants/sprint-a2-feedyaw-strat.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-zerotrain-transplants/sprint-a2-feedyaw.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-zerotrain-transplants/sprint-a2-phase4-strat.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-a2-zerotrain-transplants/sprint-a2-phase4.json` | 追记 2026-12-12：**Sprint A2 零训练移植/相位结构筛查产物**（K69/K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-champion-compare/champ_bonuck.json` | 追记 2026-12-12：**冠军公开 attempt 解码与逐帧对照产物**（K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-champion-compare/champ_quacker.json` | 追记 2026-12-12：**冠军公开 attempt 解码与逐帧对照产物**（K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-champion-compare/dec3.py` | 追记 2026-12-12：**冠军公开 attempt 解码与逐帧对照产物**（K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-champion-compare/dec4.py` | 追记 2026-12-12：**冠军公开 attempt 解码与逐帧对照产物**（K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-champion-compare/dec5.py` | 追记 2026-12-12：**冠军公开 attempt 解码与逐帧对照产物**（K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-champion-compare/decode.py` | 追记 2026-12-12：**冠军公开 attempt 解码与逐帧对照产物**（K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-champion-compare/fallcheck.py` | 追记 2026-12-12：**冠军公开 attempt 解码与逐帧对照产物**（K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-champion-compare/mt.js` | 追记 2026-12-12：**冠军公开 attempt 解码与逐帧对照产物**（K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-champion-compare/ours_dk3.json` | 追记 2026-12-12：**冠军公开 attempt 解码与逐帧对照产物**（K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-champion-compare/sprint_board.json` | 追记 2026-12-12：**冠军公开 attempt 解码与逐帧对照产物**（K70）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-dg-screens/RESULTS.md` | 追记 2026-12-12：**DG 族零训练/剂量对照结果汇总**（DG-10 判定、库内 donor 池负结果）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-panel-baseline/README.md` | 追记 2026-12-12：**Sprint 面板基线分母**（K69 预注册面板基线）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-panel-baseline/panel_baseline.json` | 追记 2026-12-12：**Sprint 面板基线分母**（K69 预注册面板基线）。**赛事实验产物，非 E09 战役产物** |
| `experiments/sprint-panel-baseline/strat_single.json` | 追记 2026-12-12：**Sprint 面板基线分母**（K69 预注册面板基线）。**赛事实验产物，非 E09 战役产物** |
| `kb/K68-causal-mechanism-identification-sprint-local-basin-2026-12-11.md` | 追记 2026-12-12：**Sprint 战役 K 文档**（因果机制识别 / 精华与预注册验收 / 冠军实测对照 / Microduck 上游与执行器预算）。**赛事文档，非 E09 战役产物** |
| `kb/K69-sprint-essence-objective-mismatch-and-acceptance-protocol-2026-12-11.md` | 追记 2026-12-12：**Sprint 战役 K 文档**（因果机制识别 / 精华与预注册验收 / 冠军实测对照 / Microduck 上游与执行器预算）。**赛事文档，非 E09 战役产物** |
| `kb/K70-sprint-champion-compare-measured-2026-12-11.md` | 追记 2026-12-12：**Sprint 战役 K 文档**（因果机制识别 / 精华与预注册验收 / 冠军实测对照 / Microduck 上游与执行器预算）。**赛事文档，非 E09 战役产物** |
| `kb/K71-microduck-upstream-and-actuator-budget-2026-12-11.md` | 追记 2026-12-12：**Sprint 战役 K 文档**（因果机制识别 / 精华与预注册验收 / 冠军实测对照 / Microduck 上游与执行器预算）。**赛事文档，非 E09 战役产物** |
| `kb/external/bam-README.raw.md` | 追记 2026-12-12：**外部材料只读快照**（官方指南、Microduck 上游、GPT 咨询原文、BAM 说明）。**外部引用快照，非 E09 战役产物** |
| `kb/external/duckbench-guide.raw.md` | 追记 2026-12-12：**外部材料只读快照**（官方指南、Microduck 上游、GPT 咨询原文、BAM 说明）。**外部引用快照，非 E09 战役产物** |
| `kb/external/gemini-neon-sprint-consult-a1.raw.md` | 追记 2026-12-12：**外部材料只读快照**（官方指南、Microduck 上游、GPT 咨询原文、BAM 说明）。**外部引用快照，非 E09 战役产物** |
| `kb/external/gemini-neon-sprint-consult-a2.raw.md` | 追记 2026-12-12：**外部材料只读快照**（官方指南、Microduck 上游、GPT 咨询原文、BAM 说明）。**外部引用快照，非 E09 战役产物** |
| `kb/external/microduck-57-bam-source-and-microduck.raw.md` | 追记 2026-12-12：**外部材料只读快照**（官方指南、Microduck 上游、GPT 咨询原文、BAM 说明）。**外部引用快照，非 E09 战役产物** |
| `kb/external/microduck-AGENTS.raw.md` | 追记 2026-12-12：**外部材料只读快照**（官方指南、Microduck 上游、GPT 咨询原文、BAM 说明）。**外部引用快照，非 E09 战役产物** |
| `kb/external/microduck-rl-README.raw.md` | 追记 2026-12-12：**外部材料只读快照**（官方指南、Microduck 上游、GPT 咨询原文、BAM 说明）。**外部引用快照，非 E09 战役产物** |
| `kb/external/microduck-velocity-env-cfg.raw.py` | 追记 2026-12-12：**外部材料只读快照**（官方指南、Microduck 上游、GPT 咨询原文、BAM 说明）。**外部引用快照，非 E09 战役产物** |
| `kb/generated/graph.sqlite` | 追记 2026-12-12：**KG 生成物**（由 `scripts/kb/build.py` 重建，只读生成图）。**repo-wide 生成物，非 E09 战役产物** |
| `r29/gpt-verdicts/gpt-data-gap-audit-2026-12-11.md` | 追记 2026-12-12：**GPT 咨询裁决原文**（Sprint 方法论/数据缺口审计）。**外部评审原文，非 E09 战役产物** |
| `r29/gpt-verdicts/gpt-method-consultation-2026-12-11.md` | 追记 2026-12-12：**GPT 咨询裁决原文**（Sprint 方法论/数据缺口审计）。**外部评审原文，非 E09 战役产物** |
| `kb/K72-sprint-dg11r-official-receipt-and-local-official-conversion-2026-12-12.md` | 追记 2026-12-12：**DG-11R 官方回执 `hxzlzqhcks5n`（2.233 s，24/24，第 4/12）+ 本地↔官方换算实测**（同策略字节锚点 r48：本地 2.2701 / 官方 2.270 ⇒ **−0.1 ms**；DG-11R 本地 2.2318 / 官方 2.233 ⇒ **+1.2 ms**；按锚点外推 2.2317 实测 2.233 ⇒ **无检出偏差**）。**追记 2026-12-12（更正）**：本行原写「2.2440 / +26.0 ms、2.2130 / +20.0 ms」用的是 **pooled 统计**（384 种子合并取最快 12 个），已被 K72 §2.1 与 commit `c8d740048a` 更正为官方同形统计（16 panel × best-12/24 的均值）——**旧数作废**。**赛事文档，非 E09 战役产物** |
| `duck-rl/kb/evidence/sprint-dg11r-official-2026-12-12/**` | 追记 2026-12-12：**DG-11R 回执与换算证据包**（r48 384 种子分母 + DG-11R 导出面板 + 比较器 + 复算命令 + MANIFEST）。**赛事证据包，非 E09 战役产物** |
| `duck-rl/tools/tick.sh` | 追记 2026-12-12：**臂状态 ticker**（从战役 `/tmp/ssh187/rep/tick.sh` 复制入仓；行为不变，迭代数与间隔改为可覆盖，默认为原轮的 18 × 600 s）。**赛事工具，非 E09 战役产物** |
| `duck-rl/tools/snap.py` | 追记 2026-12-12：**臂状态快照**（从战役 `/tmp/ssh187/rep/snap.py` 复制入仓；解析逻辑不变，ssh 主机/控制通道/known_hosts/臂列表改为环境变量，并修掉原版「ssh 断线时静默打印 (no log)」的假阴性：断线现在报错退出，必要时用口令重建复用通道）。**赛事工具，非 E09 战役产物** |
| `duck-rl/tools/dg14_es.py` | 追记 2026-12-12：**DG-14 黑盒 ES 搜索器**（只扰动导出 move 的最后一层：128×14 权重 + 14 偏置 = 1806 / 197896 个参数；`--mode calibrate / search / selftest`，DEV 带 `--seeds 32-63` 供搜索、CONFIRM 带 472–855 一次性确认、`--fitness best16`、`--workers 1` 串行、每次评估 `--cli-timeout 120` 上界）。**赛事工具，非 E09 战役产物** |
| `duck-rl/tools/test_dg14_es.py` | 追记 2026-12-12：**DG-14 搜索器单测（18 例，含变异检验）**——钉住七个在花掉任何预算之前修掉的缺陷：零中心抹掉训练读出、`centre+sample()` 双倍读出、`best16` 实取 24、更新取整族均值（= 中心，零位移）、1/5 规则对比冻结基线、CLI 静默返回种子子集、wasm 自旋无墙钟上界。**赛事测试，非 E09 战役产物** |
| `duck-rl/tools/panel_map.py` | 追记 2026-12-12：**面板 map 生成器**（把 panel out-dir 的逐 chunk json 折成 `{seed: {t, fin, falls}}`，并打印有效种子数）——比较器与 KG 记录读的中间格式。**赛事工具，非 E09 战役产物** |
| `duck-rl/tools/panel_compare.py` | 追记 2026-12-12：**配对板分比较器**（384 种子 = 16 chunk × 24）——打印 per-chunk 中位差 + 16 chunk bootstrap CI + 逐种子中位差/IQR + `chunks better n/16` + 跌倒/未完赛；另打印的 pooled board（`board()` = 384 种子合并取最快 12）**不是**官方统计量，换算不得用它（K72 §2.1）。**赛事工具，非 E09 战役产物** |
| `duck-rl/scripts/remote/**` | 追记 2026-12-12：**箱子侧执行脚本目录**（7 个文件：`open.sh` 复用通道、`r.sh` 远端执行、`panel.sh` 面板跑、`accept.py` 面板接受、`watch_dg14.sh` 搜索看守、`launch_dg14.ps1` Windows 侧启动、`known_hosts` 箱子的权威主机键）。**赛事脚本，非 E09 战役产物** |
| `duck-rl/kb/evidence/sprint-arms-472-855-2026-12-12/**` | 追记 2026-12-12：**箱上臂结算证据包**（22 个逐种子 map + r48 基线分母 `base_472_855.json` + README 结算表 + `MANIFEST.sha256`）——384 配对种子、官方同形 per-panel best-12-of-24。**赛事证据包，非 E09 战役产物** |
| `duck-rl/kb/evidence/sprint-dg14-search-2026-12-12/**` | 追记 2026-12-12：**DG-14 搜索的输入与 σ 标定证据包**（基础策略 JSON/program/strategy + blob sha256 + 4 份标定 jsonl + README 阶梯表 + `MANIFEST.sha256`）——**不含搜索结果**（搜索仍在跑，其 log/jsonl 收口后并入）。**赛事证据包，非 E09 战役产物** |
| `kb/K73-sprint-dg14-black-box-search-and-arm-settlement-2026-12-12.md` | 追记 2026-12-12：**本轮记录**——箱上臂结算（22 份逐种子 map 中 21 份显著差于 r48 基线，唯一胜者是 Mac 训练的 DG-11R 导出 −37.9 ms）、DG-14 协议（搜前登记 + GPT R1 修订）、测量安全七修与 σ 标定阶梯、live 搜索状态。**赛事文档，非 E09 战役产物** |
| `kb/external/gpt-dg14-review-r1.raw.md` | 追记 2026-12-12：**外部评审原文（DG-14 协议 R1）**——判决 APPROVE WITH CONDITIONS，G04–G10 逐条 AMEND / BLOCKER / NOT VERIFIED，并给出可变字节区间 `[784360, 791584)` 的零变异往返不变式；16.7 k 字符逐字留档，不作结论源。**外部评审原文，非 E09 战役产物** |
| `kb/external/gpt-dg14-review-r1.dispatch.json` | 追记 2026-12-12：**R1 投递记录**（omp relay → chatgpt.com 临时会话 `6b1c85f3-…`；brief 7848 B、sha256 `cc762f61…`；附件按字节数登记；`sent_at` 2026-12-12T07:26Z；后台读回确认一轮我方文本 + 附件）——让评审原文可溯源到「发了什么」。**外部评审投递记录，非 E09 战役产物** |
| `kb/external/gpt-dg14-review-r2.dispatch.json` | 追记 2026-12-12：**R2 投递记录**（同形：会话 `6b1c8caf-…`、packet 7167 B、附件同字节登记、`sent_at` 08:12Z）；**状态 = 回复待取**（`verdict_path` 指向尚不存在的 `gpt-dg14-review-r2.raw.md`）——记的是投递，不是裁决。**外部评审投递记录，非 E09 战役产物** |
| `duck-rl/docs/dg14-gpt-consult-packet-v1-2026-12-12.md` | 追记 2026-12-12：**DG-14 协议咨询包 R1**（7848 B）——搜前登记的协议 + 已测杠杆矩阵 + 问题书；GPT 的 APPROVE WITH CONDITIONS 裁决（`kb/external/gpt-dg14-review-r1.raw.md`）即对本包作答，二者字节数互证。**咨询包，非 E09 战役产物** |
| `duck-rl/docs/dg14-gpt-consult-packet-r2-2026-12-12.md` | 追记 2026-12-12：**DG-14 协议咨询包 R2**（7167 B）——只带**实测输出**（σ 标定阶梯、dev 带基线稳定性、臂结算、串并行 G09 失败）与数据回答不了的五问，不复述已裁决项。**咨询包，非 E09 战役产物** |
| `duck-rl/tools/dg14_confirm.py` | 追记 2026-12-12：**DG-14 确认工具**（唯一预承诺决赛者、冻结契约、新鲜未触碰种子带 880–1263 的 16×24 配对面板；主端点 = 面板配对 best-12/24 均值差，bootstrap CI 上界 < 0；跌倒/干净完赛/DNF 为硬闸；一次性锁）。**赛事工具，非 E09 战役产物** |
| `duck-rl/tools/test_dg14_confirm.py` | 追记 2026-12-12：**确认工具单测**（榜形统计、384 种子 16 面带、面板级配对 bootstrap、判决分类、一次性锁）。**赛事工具，非 E09 战役产物** |
| `kb/external/gpt-dg14-review-r2.raw.md` | 追记 2026-12-12：**GPT 协议评审第 2 轮原文**（Q1 可行性门保留冻结基线；Q2 完成有界实验但不预设增益；**Q3 确认带必须换新**——472–855 已被读 22 次，降级为描述性对照，确认带改用未触碰的 880–1263；Q4 负结果登记为 SEARCH_NEGATIVE_AT_BUDGET 而非杠杆否证；Q5 臂结算结论限定在已执行的臂与步数预算内）。**外部评审原文，非 E09 战役产物** |
| `kb/external/gpt-dg14-review-r2.dispatch.json` | 追记 2026-12-12：**GPT 第 2 轮派发记录**（会话、附件字节数、sha256、发送时间）。**外部评审记录，非 E09 战役产物** |
| `duck-rl/docs/dg14-gpt-consult-packet-v1-2026-12-12.md` | 追记 2026-12-12：**DG-14 协议评审第 1 轮投递包**（7848 B）。**赛事文档，非 E09 战役产物** |
| `duck-rl/docs/dg14-gpt-consult-packet-r2-2026-12-12.md` | 追记 2026-12-12：**DG-14 协议评审第 2 轮投递包**（7167 B，实测输出 + 五个待定问题）。**赛事文档，非 E09 战役产物** |
| `duck-rl/docs/dg14-gpt-consult-packet-r4-attribution-framework-2026-12-12.md` | 追记 2026-12-12：**DG-14 归因框架咨询第 4 轮投递包**（要求带可解析标识符的引用、查不到须标 `UNVERIFIED (from memory)`，并声明会过 `scripts/kb/verify_citations.py` 核验）。**赛事文档，非 E09 战役产物** |
| `duck-rl/docs/dg14-gpt-consult-packet-r3-2026-12-12.md` | 追记 2026-12-12：**DG-14 协议评审第 3 轮投递包**（三条更正：Q5 重问带步数预算、确认带作废与订正、归因不是单变量；实时状态快照）。**赛事文档，非 E09 战役产物** |
| `kb/external/gpt-dg14-review-r3.raw.md` | 追记 2026-12-12：**GPT 协议评审第 3 轮原文**（Q5 PASS_SCOPED；Q3 APPROVE_WITH_CONDITIONS——并集漏 dev 带 40–63、选择规则不可复现、探针种子 2000–2001 已仿真；Q6 ASSOCIATION_ESTABLISHED；Q7 CONTINUE_WITH_DIAGNOSTICS）。**外部评审原文，非 E09 战役产物** |
| `kb/external/gpt-dg14-review-r3.dispatch.json` | 追记 2026-12-12：**GPT 第 3 轮派发记录**（会话、附件字节数、发送时间）。**外部评审记录，非 E09 战役产物** |
| `kb/external/gpt-dg14-review-r4.dispatch.json` | 追记 2026-12-12：**归因框架咨询（第 4 轮）派发记录**（会话、附件 9682 B、sha256、发送时间；引用须带可解析标识符，查不到须标 `UNVERIFIED (from memory)`）。**外部评审记录，非 E09 战役产物** |
| `kb/external/gpt-dg14-review-r4.raw.md` | 追记 2026-12-12：**GPT 归因框架咨询第 4 轮原文**（RETAIN THE FRAMEWORK, REBUILD THE ATTRIBUTION LAYER；A0–A4 分级把 −38 ms 刹车因果判为 A2 NOT IDENTIFIED、cadence 判为 A3 HYPOTHESIS、reward-basin 判为 A3 NOT ESTABLISHED；AT01–AT12 合同 v2 与 U-statistic 面板估计量建议）。**外部评审原文，非 E09 战役产物** |
| `kb/external/gpt-dg14-review-r4.citation-check.json` | 追记 2026-12-12：**R4 引用核验结果**（23 篇出版物 + 7 个 GitHub pin 共 30 个标识符，30/30 解析成功：arXiv 走 abs 页标题核对、DOI 走 crossref、GitHub 走 `git ls-remote`/commit 页）。**外部评审记录，非 E09 战役产物** |
| `scripts/kb/sweep.py` | 追记 2026-12-12：**repo-wide 完整性 sweep**（SSOT 式 canonical/copy 事实漂移检测：K73→PLAN 确认带与已用种子并集计数；dispatch `sent_at` 机器源核验——带偏移、`sent_at_source` 必填、不晚于回复捕获 mtime；ledger `recorded_at` 可解析性）。框架选型评估（SHACL / Registered Reports / context-drift SSOT / evidence-tracing）见脚本 docstring。**KB 基础设施，非 E09 战役产物** |
| `duck-rl/tools/fleet.py` | 追记 2026-12-12：**三机控制面**（registry/status/panel/fetch + 追加式账本；键入 Windows 坑位编进实现：PS5.1 无 &&、node stdout 禁经 PS 解析、scp 方向、Windows GBK 解码、sshd 重认证限流自愈）——**NotebookLM/多机战役产物，非 E09 战役产物** |
| `duck-rl/tools/test_fleet.py` | 追记 2026-12-12：控制面行为测试（14 例，含 scp 方向断言与 PS 编码解码）——**非 E09 战役产物** |
| `duck-rl/fleet/machines.json` | 追记 2026-12-12：机器名册（mac / ghb-win 192.168.31.187 / ghb-dell 192.168.31.58；密钥走 password_env 不入库）——**非 E09 战役产物** |
| `duck-rl/fleet/fleet-ledger.jsonl` | 追记 2026-12-12：远端动作追加式账本（时间/机器/任务/产物 sha256）——**非 E09 战役产物** |
| `duck-rl/docs/notebooklm-plan-gpt-consult-packet-v1-2026-12-12.md` | 追记 2026-12-12：NotebookLM 接入 GPT 咨询包 v1（三方分工/上传三档/P01-P06/12 探针门槛/停机规则）——**非 E09 战役产物** |
| `duck-rl/docs/notebooklm-plan-gpt-verdict-v1-2026-12-12.md` | 追记 2026-12-12：GPT 裁决原文（GO_WITH_GATES：定位为跨源发现引擎、选 (b) 精选包、四条 DEAD_END）——**非 E09 战役产物** |
| `duck-rl/docs/notebooklm-source-manifest-2026-12-12.md` | 追记 2026-12-12：精选包来源清单（哈希/等级/状态/supersession）——**非 E09 战役产物** |
| `duck-rl/docs/notebooklm-nb1-probes-frozen-2026-12-12.md` | 追记 2026-12-12：NB1 十二项冻结探针（问题+预期答案+来源锚点，先于上传冻结）——**非 E09 战役产物** |
| `duck-rl/docs/notebooklm-nb1-scorecard-2026-12-12.md` | 追记 2026-12-12：NB1 grounding 验收记分卡（11/12 + V3b 整改 = PASS_WITH_REMEDIATION）——**非 E09 战役产物** |
| `duck-rl/docs/notebooklm-nb1-addendum-2026-12-12.md` | 追记 2026-12-12：NB1 更正（深度研究源身份、冻结环境中途变更披露）——**非 E09 战役产物** |
| `duck-rl/docs/notebooklm-nb1-addendum2-2026-12-12.md` | 追记 2026-12-12：NB1 更正之二（用户文档是 note 非缺失，已转 source）——**非 E09 战役产物** |
| `duck-rl/docs/notebooklm-nb2-questions-frozen-2026-12-12.md` | 追记 2026-12-12：NB2 六问冻结件（源集白名单 = 22 源，排除金融源）——**非 E09 战役产物** |
| `duck-rl/logs/nb0-probe-ask-2026-12-12.json` | 追记 2026-12-12：NotebookLM 连通性探针原始答复（含引用）——**非 E09 战役产物** |
| `duck-rl/logs/nb1-probes/**` | 追记 2026-12-12：NB1 十二项探针原始答复 JSON（F/C/V/N/X 各题 + V3b 整改题）——**非 E09 战役产物** |
| `duck-rl/logs/nb2-probes/**` | 追记 2026-12-12：NB2 主批六问与加源批三问原始答复 JSON——**非 E09 战役产物** |
| `duck-rl/logs/nb1-sourcelist-2026-12-12.json` | 追记 2026-12-12：NB1 上传后 22 源清单快照——**非 E09 战役产物** |
| `duck-rl/logs/nb-sourcelist-check-2026-12-12.json` | 追记 2026-12-12：笔记本 32 源清单快照（用于源集差异核对）——**非 E09 战役产物** |
| `duck-rl/logs/nb1-upload-2026-12-12.log` | 追记 2026-12-12：精选包上传日志——**非 E09 战役产物** |
| `duck-rl/logs/nb-deepref-fulltext-2026-12-12.md` | 追记 2026-12-12：深度研究源全文落盘（二手综述，14,011 字）——**非 E09 战役产物** |
| `duck-rl/logs/nb-usernote-2026-12-12.txt` | 追记 2026-12-12：用户 note 原文落盘（22,860 字）——**非 E09 战役产物** |
| `duck-rl/logs/nb-usernote-source-2026-12-12.md` | 追记 2026-12-12：用户 note 转存为 source 的正文（供问答源集使用）——**非 E09 战役产物** |
| `duck-rl/logs/nbplan1-gpt-reply-2026-12-12.txt` | 追记 2026-12-12：GPT 裁决回复原文备份——**非 E09 战役产物** |
| `kb/K74-sprint-finish-segment-structure-free-weights-irrelevant-2026-12-12.md` | 追记 2026-12-12：**K74 进线段测量**——零训练对照（结构免费）+ finish 权重伪证器（取负分支）+ A2R 臂登记——**非 E09 战役产物** |
| `scripts/kb/register_k74.py` | 追记 2026-12-12：K74 登记脚本（幂等 upsert）——**非 E09 战役产物** |
| `duck-rl/configs/sprint/dg1_a2r_hinge.py` | 追记 2026-12-12：**DG-1 A2R 配置**（单变量=被训练节点 finish，交接分布 bank，奖励=r48 自己的 hinge 配方，TS 选带 8-39）——**非 E09 战役产物** |
| `experiments/sprint-a2-phasestructure/falsifier-2026-12-12/**` | 追记 2026-12-12：进线段零训练对照与九权重伪证器的官方 CLI 原始 JSON——**非 E09 战役产物** |

| `kb/SOP-round-close-gpt-2026-12-12.md` | 追记 2026-12-12：**SOP 卡**——每轮实验收口必须以一轮 GPT 总结讨论收尾（触发判据/五要素/入册位置/限流降级/自检口径）——**Sprint 战役产物，非 E09 战役产物** |
| `duck-rl/docs/plans/2026-12-12-sprint-champion-push-r5.md` | 追记 2026-12-12：**冲冠军计划 R5**（现状总结 + Task 0–4 逐步可检查计划，含 Global Constraints 与 Review Focus）——**Sprint 战役产物，非 E09 战役产物** |
| `duck-rl/docs/sprint-r5-closeout-gpt-consult-packet-v1-2026-12-12.md` | 追记 2026-12-12：**R5 收口轮 GPT 咨询包 v1**（标记 R5CLOSE-1；四问：38 ms 实例切换是否改变路线、A2R 读数怎么判、可证伪差距分解表、下一轮押哪条）——**Sprint 战役产物，非 E09 战役产物** |
| `duck-rl/tools/a2r_assembly_verdict.py` | 追记 2026-12-12：**A2R 装配判定器**（headline 用 CLI 自己的 result；配对逐 seed 差 + bootstrap CI；dwell；三条判据合取）——**Sprint 战役工具，非 E09 战役产物** |

| `duck-rl/logs/decisions-sprint-2026-12-12.tsv` | 追记 2026-12-12：**Sprint 当日决策账**（14 次尝试：假设/改动/前/后/差/测试/裁决/证据；范式沿用 r29/decisions.tsv）——**Sprint 战役产物，非 E09 战役产物** |
| `duck-rl/docs/sprint-r6-plan-gpt-consult-packet-v2-2026-12-12.md` | 追记 2026-12-12：**R6 整改后执行案 v4（本地冻结版）**——剂量区间 1740≤train_s≤1920、出带边界、钉死调用式、种子带登记、P0/P1/P2 分段与自动门禁——**Sprint 战役产物，非 E09 战役产物** |
| `experiments/sprint-r6-p0-2026-12-12/**` | 追记 2026-12-12：**Sprint R6 P0 零训练诊断证据包**（freeze/ 冻结件 27 项 + raw/ 4 个正式面板 + diagnostic/ 6 次诊断与 2 次申报输入重放 + results.json + analyze.py 可离线复算与四个负向控制 + MANIFEST.sha256）——**Sprint 战役产物，非 E09 战役产物** |
| `experiments/sprint-r6-p1-admission-2026-12-12/**` | 追记 2026-12-12：**Sprint R6 P1 准入检查证据包**（G01–G10 逐项核对 = 7 PASS / 2 BLOCKED / 1 CONFLICT：G05 断连存活与 G06 Mac→Linux 等价登记因无可达 Linux 训练机 BLOCKED；G09 因冻结 v4 的 `--ts-select last` 与 DG-1 预注册的基线 `TS_EVAL select="best"` 冲突记 CONFLICT；含 build_admission.py 可复算脚本 + admission.json 机器可读门禁状态 + MANIFEST.sha256）——**Sprint 战役产物，非 E09 战役产物** |
| `duck-rl/tools/test_a2r_assembly_verdict.py` | 追记 2026-12-12：**A2R 装配判定器的单测**（7 例：五项合取、增益尺度 CI、tail-only 形状假象警告、异种子/残缺面板 fail-closed）——**Sprint 战役工具，非 E09 战役产物** |
| `scripts/kb/register_r6_p1_admission.py` | 追记 2026-12-12：**R6 P1 准入入册脚本**（ART/DEC/OBS 三条 + 两条关系边，按 id 幂等 upsert 且只追加自己的记录）——**Sprint 战役工具，非 E09 战役产物** |

### 7.2 修改组（本轮改动既有字节）

| 路径 | 说明 |
|---|---|
| `duck-rl/tools/e09_launch_timing.py` | 抽出单一 DNF 判据 `is_dnf()`（消除打分与记录标志各写一份的漂移风险） |
| `kb/data/knowledge.jsonl` | 本次收口的 KG 记录（Scope/Protocol/Hypothesis/Claim/Counterexample/Exclusion/Decision/Artifact）；追记 2026-12-10（第四轮）：+4 条（`ART:e09:h-r2-fall-stratum`、`OBS:e09:h-r2:fall-stratum-first-run`、`CLM:e09:fall-semantics:env-mismatch`、`DEC:e09:h-r2-unresolved-structural`）；追记 2026-12-10（第三轮）：+3 条（`ART:e09:h-r2-asset-inventory`、`OBS:e09:h-r2:p0-empty-p1-available`、`DEC:e09:h-r2-p1-minimal`）；追记 2026-12-10（第二轮）：+2 条（`ART:GPT-LEVERMAP-R2`、`DEC:lever-map:audit-r2-disposition`）；追记 2026-12-10：+3 条 Saucer a6 补登记（`ATT:saucer:r37_saucer_a6`、`LB:saucer:2026-12-10`、`CLM:saucer:a6-official-record`） |
| `kb/data/experiments.jsonl` | `EXP:e09:launch-timing` |
| `kb/data/evaluations.jsonl` | `EV:e09:launch-timing:screen` 与两个 `RES:` |
| `kb/data/relations.jsonl` | 本次收口的关系边；追记 2026-12-10（第四轮）：+5 条（跌倒分层 ART ⇒ OBS/CLM；最小版决策 EVALUATED_ON 跌倒分层 ART；结构未决决策 EVALUATED_ON 首跑 OBS 且 REVISES 最小版决策）；追记 2026-12-10（第三轮）：+3 条（盘点 ART ⇒ OBS；R2 处置 DEPENDS_ON 盘点 OBS；最小版决策 EVALUATED_ON 盘点 ART）；追记 2026-12-10（第二轮）：+2 条（R2 裁决 EVALUATED_ON；R2 处置 REVISES 首跑处置）；追记 2026-12-10：+2 条（a6 的 ATT/LB ⇒ CLM） |
| `kb/README.md` | K 索引（补 K55-sprint 与 K56 两行）+ 真实实体/关系计数；追记 2026-12-10：+K57 索引行、计数随补登记更新、29 条告警的类别措辞更正（**未被 git 跟踪** ≠ 路径缺失）；追记 2026-12-10（第二轮）：+K58 索引行（含咨询 R1 与 spec v1 撤回说明）、**+K59 索引行**（奖励反事实审计首跑 + 工具语义缺陷 + spec v1 撤回）、计数随补登记更新至 505 实体 / 427 关系 |
| `duck-rl/tools/e09_reward_probe.py` | 追记 2026-12-10：Task 2 探针**仅抽取一个纯函数** `per_step_speed_alignment()`（原内联计算，主流程**输出不变**、既有 7 个单测仍绿）——供三臂合并层复用同一份逐步统计实现，避免出现第二份口径。追记 2026-12-10（第二轮）：`rollout()` 增 `scale_cur` 透传（默认 1.0＝未改物理，探针主流程输出不变、既有 7 个单测仍绿）。**既有工具的最小改动，非 E09 战役产物** |
| `duck-rl/tools/m0_replay.py` | 追记 2026-12-10：**分区轴自证**——新增 `zone_at(metric)`，分区标签一律由本文件自己的 `ZONES` 边界判定（0–1 start / 1–2 accel / 2–3.5 cruise / 3.5–finish），并对越界距离返回 `unknown`；依据是 K60 的教训（3.589 m 越过了 3.5 m 边界却是 finish 区）。追记 2026-12-10（第二轮）：**更正模块 docstring 里过期的分区轴**（原写 "2-4.5 m cruise, 4.5-bar m finish"，与代码 `ZONES`/`zone_splits` 的 3.5 m 分界矛盾 ⇒ 按旧轴会把 3.589 m 的跌倒读成 cruise），并写明**代码为准**——这正是 K60 标签错误的根因。**既有工具的最小改动，非 E09 战役产物** |
| `kb/PLAN.md` | Sprint 决定行（E09 screen 终态）；追记 2026-12-10：四行**live 榜位**按 2026-12-10 核对更正（Saucer a6 65.86 rpm 榜 #1 取代 a5 的「曾第 1 现第 2」；Sprint/Wheel 的名次改为**提交时**口径 + live 百分位，并写明当前记录持有者） |
| `scripts/kb/refresh_refs.py` | 追记 2026-12-10：引用解析改为 **worktree 感知**（此前只查当前工作树，把主检出里存在的 29 条 gitignored 引用误判为缺失）；哈希漂移改为记 UNVERIFIED 并保留原摘要，**不再静默覆盖**——repo-wide KB 工具，非 E09 战役产物；追记 2026-12-10（第二轮）：新增 `missing_verified` 计数与门——可达不变式取**跟踪文件**一侧：「无 VERIFIED 引用指向一个缺失的 **git 跟踪** 文件」由 dry 模式**非零退出**强制（写模式降级为 UNVERIFIED + 备注）；gitignored 产物在新克隆里合法缺席（核对方式是登记的 sha256），不进计数 |
| `scripts/kb/validate.py` | 追记 2026-12-10：同上——"source_ref path missing" 告警改为 worktree 感知（29 条误报清零）；无其它行为改动；追记 2026-12-10（第二轮）：新增第二类告警「not tracked by git … verify it against the recorded sha256」——**告警数仍是 29，不是 0**（信号没被"改检测器"消掉），措辞给出核对方式 |
| `scripts/kb/test_gates.py` | 追记 2026-12-12：新增 sweep 的 5 例变异测试（干净树正控 + PLAN 确认带漂移 + dispatch 时间晚于回复捕获 + 缺 `sent_at_source` + 伪造但更早的时间戳回归例），与 validate 11 例同跑全绿。**KB 基础设施，非 E09 战役产物** |
| `papers/methodology-sop.md` | 追记 2026-12-10（第二轮）：§12 复现清单里「`refresh_refs.py --dry` ⇒ missing 应为 0」是**过期验收式**（12 条 `.work/` 临时产物已清理，其记录早已 UNVERIFIED + 备注）⇒ 改为**新克隆的期望结果 + 任何检出都成立的不变式**「无 VERIFIED 引用指向缺失的 git 跟踪文件」（违例非零退出），并写明 gitignored 产物按登记的 sha256 核对；**正文语义未动**，只改这一行验收式——repo-wide 文档，非 E09 战役产物 |
| `kb/data/knowledge.jsonl` | 追记 2026-12-11：Sprint 链的本日记录（`RUN:sprint:seed1203`、`RUN:sprint:hinge20`、`OBS:sprint:hinge-working-point`（含**训练态工作点**反推修正）、`OBS:sprint:r44-not-a-control`、`OBS:sprint:eval-contention-not-serialized`（取代已撤回的「eval 占 37% 预算」）、`OBS:kb:web-knowledge-gap-duckbench`、`OBS:sprint:leaderboard-multiphase-architecture`、`HYP:sprint:multiphase-strategy`、`EXP:sprint:hinge-x-duration-2x2`（含**预注册**主判据＝平台期均值、min 只作出货指标））；追记 2026-12-12：DG-14 轮的 KG 记录 +7 条（`EXP:sprint:dg14-blackbox-es`（协议实体，含 G04–G10 条件与原语）、`CLM:sprint:dg14-arm-settlement`（21 行显著更慢，只有 `dg11r_58753024` 更快）、`CLM:sprint:dg14-measurement-safety`（7 个 harness 缺陷 + 串并行对照失败）、`ART:sprint:arms-472-855-2026-12-12`、`ART:sprint:dg14-search-2026-12-12`、`ART:GPT-DG14-REVIEW-R1`、`OBS:sprint:dg14-live-search-status`）；`kb/data/knowledge.jsonl` 里 6 条记录的 `source_refs` 指向 `kb/K73-…md`，其摘要按**冻结后的最终字节**人工重锚（保留 `VERIFIED`，未走 refresh 的降级路径） |
| `kb/data/relations.jsonl` | 追记 2026-12-11：Sprint 本日链的关系边（含「撤回记录 ⇒ 新记录」的 REFUTES 边，与指向新实体的 SUPPORTS 边）；追记 2026-12-12：DG-14 轮的 5 条边（`ART:sprint:arms-472-855-2026-12-12` --SUPPORTS--> `CLM:sprint:dg14-arm-settlement`；`ART:sprint:dg14-search-2026-12-12` --SUPPORTS--> `CLM:sprint:dg14-measurement-safety`；`EXP:sprint:dg14-blackbox-es` --EVALUATED_ON--> `ART:sprint:dg14-search-2026-12-12`；`EXP:sprint:dg14-blackbox-es` --DEPENDS_ON--> `ART:GPT-DG14-REVIEW-R1`；`CLM:sprint:dg14-arm-settlement` --SUPPORTS--> `CLM:sprint:local-official-conversion`） |
| `kb/README.md` | 追记 2026-12-11（E12 二次追记）：+K64 索引行 + 逐类型计数同步至 566/479（Claim 86/Observation 80/Decision 23）；此前 +K63 索引行与计数复原（127/127）。**repo-wide 索引，非 E09 战役产物**。原记：**索引行恢复 checker 要求的格式与真实逐类型计数**（`N 实体 / M 关系；Claim …、Observation …`）——此前一次编辑把它压成只有总数，导致 closeout 门禁的 14 项 KB 索引检查变红（已复原，127/127）；追记 2026-12-12：+K73 索引行、K72 索引行改按官方同形统计（pooled 数已作废，见 K72 §2.1）、实体/关系计数按六个 `data/*.jsonl` + `relations.jsonl` 的并集重算 |
| `.gitignore` | 追记 2026-12-12：新增 `.runtime/` 一条（ticker 的控制 socket 与临时面板工作区；**不是证据**，故不入库）——文件只长这三行，其它条目未动 |

### 7.3 完全未触碰组（字节未动，与 `HEAD` 逐字节相同）

| 路径 | 说明 |
|---|---|
| `duck-rl/docs/specs/2026-12-10-e09-sprint-launch-design.md` | 冻结 spec |
| `duck-rl/docs/plans/2026-12-10-e09-sprint-launch.md` | 冻结 plan |
| `duck-rl/docs/E09-launch-timing-gpt-review-verdict-v1-2026-12-10.md` | 评审裁决原文 |
| `duck-rl/docs/E09-launch-timing-gpt-review-packet-v1-2026-12-10.md` | 评审包 |
| `duck-rl/docs/E09-launch-dynamics-stable-operating-point-v1-2026-12-10.md` | E09 拟议合同 |
| `duck-rl/kb/K49-steps-fall07-retrain-won-and-open-weights-submission.md` | 既有 KB 条目 |
| `duck-rl/kb/K50-steps-course-geometry-climb-profile-head-pitch-coupling.md` | 既有 KB 条目 |
| `duck-rl/kb/K51-steps-official-metric-mismatch-hidden-seeds-b0r1-overfit.md` | 既有 KB 条目 |
| `duck-rl/kb/K52-steps-trajectory-analysis-b0r1-generalization-regression-e1-gate.md` | 既有 KB 条目 |
| `duck-rl/kb/K53-steps-generalization-gate-v2-frozen-stratification.md` | 既有 KB 条目 |
| `duck-rl/kb/K54-steps-triple-submission-chain-topk-variance-and-antistall-dose.md` | 既有 KB 条目 |
| `duck-rl/kb/K55-sprint-e09-launch-dynamics-pivot-start-zone-bottleneck.md` | 既有 KB 条目 |

三臂政策文件 `sn3` / `a1` / `b1`（sha256 见 §4）与认证 M0 记录（主仓 `home/evals/`，
本包内为只读副本）同样未被改动。

## 8. 边界与失效条件

**本收口不成立/需要重开的情形**

1. 网格被重开：需**新的 spec 版本 + 新的 episode 预算 + 重新评审**；重开条件 = 一个
   *不会先杀死步态* 的干预（小幅度、更早、不同相位窗口，或换 lever）。
2. DNF 口径变化：若 spec line 18 的"DNF 记 30 s"被改写，门值必须重算 —— 本包的
   `tools/e09_rescore_evidence.py` 可从原始记录零 episode 重算，无需重跑 screen。
3. 跌倒几何/直立遥测被归档：若将来某次 screen 把 per-seed 跌倒事件（x/距离/直立计数）
   写入证据，§2.2 的"零容差"解释可被重新检验；在此之前它只是解释。
4. 本包任何字节被改动 ⇒ `MANIFEST.sha256` 失效；重建后须重跑
   `tools/e09_closeout_selfcheck.py`。

**已知溯源缺口（不得当作已归档实测引用）**

- 64 个调度 seed 的**跌倒几何**（x 坐标、距离）与**直立计数**在运行时控制台可见，但未进入
  证据包（per-seed 记录只存跌倒**次数**与 episode 总时）⇒ 收口文书一律不引用它们。
- **JSON 非有限值的两套表示**：本包的**派生件**（`screen_evidence_v2_scored.json`、
  `closeout.json`、`baseline_reconciliation.json`、`reproof.json`、`screen_verdict.json`）把
  非有限浮点写成 `null`，因此可被严格 JSON 解析器（`JSON.parse` 等）读取；
  **生产者的原始产物**（`screen_evidence.json` 与 `golden/*_m0.json`）保留 Python json 的裸
  `NaN`（**逐字节未改**），因为它们在 136 episode 上限内**无法重新生成**，改写就等于销毁
  唯一的原样副本。`jq` 与 Python 的 json 仍可读裸 `NaN`。

## 9. 机器可核声明

下表每一行由 `duck-rl/tools/e09_closeout_selfcheck.py` 逐条对账 `closeout.json`（及归档文件、
`git HEAD` 字节）；**判定失败即改文书，不改断言**。计数口径：episode 数 = 一次 episode 计 1；
调度 = 冻结网格中的一个 (leg, delay_ticks, active_ticks) 三元组。

| claim_id | 值 | 来源路径 |
|---|---|---|
| terminal_verdict | NO_SIGNAL_IN_GRID | closeout.json:terminal_verdict |
| reason_code | NO_SIGNAL_IN_GRID | closeout.json:reason_code |
| qualifying_schedules | 0 | closeout.json:qualifying_schedules |
| schedules | 8 | closeout.json:mechanism_facts.schedules |
| schedules_where_every_seed_fell | 8 | closeout.json:mechanism_facts.schedules_where_every_seed_fell |
| schedules_where_some_seed_finished | 0 | closeout.json:mechanism_facts.schedules_where_some_seed_finished |
| schedule_seeds | 64 | closeout.json:mechanism_facts.schedule_seeds |
| schedule_seeds_with_a_fall | 64 | closeout.json:mechanism_facts.schedule_seeds_with_a_fall |
| fall_latency_min_s | 0.18 | closeout.json:mechanism_facts.fall_latency_s.min |
| fall_latency_max_s | 0.86 | closeout.json:mechanism_facts.fall_latency_s.max |
| intervention_efficacy_every_seed | True | closeout.json:mechanism_facts.intervention_efficacy_every_seed |
| episodes_screen | 88 | closeout.json:episodes_used.screen |
| episodes_cap | 136 | closeout.json:episodes_used.cap |
| episodes_confirm | 0 | closeout.json:episodes_used.confirm |
| new_training_steps | 0 | closeout.json:episodes_used.new_training_steps |
| confirm_pool_consumed | False | closeout.json:episodes_used.confirm_pool_consumed |
| freeze_record_written | False | closeout.json:freeze_record_written |
| weight_submitted | False | closeout.json:weight_submitted |
| baseline_exact_matches | 24 | closeout.json:baseline_reconciliation.exact_matches |
| baseline_all_exact | True | closeout.json:baseline_reconciliation.all_exact |
| reproof_byte_identical | True | closeout.json:evidence_package.reproduction.byte_identical |
| rescore_episodes_consumed | 0 | closeout.json:evidence_package.reproduction.episodes_consumed_by_the_rescore |
| package_file_count | 11 | closeout.json:evidence_package.package_file_count |
| files_under_manifest | 10 | closeout.json:evidence_package.files_under_manifest |
| stage_reached | P4 SCREEN (P5 FREEZE not reached: no qualifying schedule) | closeout.json:stage_reached |
