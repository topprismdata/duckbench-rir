# E09 起步时序干预 · P7 CLOSEOUT（证据收口及机制裁决）

- **campaign_id**: `e09-launch-timing-2026-12-10`
- **experiment_id**: `e09-launch-timing-screen-v1`
- **收口日期**: 2026-12-10
- **冻结依据**: `duck-rl/docs/specs/2026-12-10-e09-sprint-launch-design.md`（P0–P7 执行顺序见其 line 90；DNF 口径见其 line 18；零方差处理见其 line 78）
- **外部评审**: `duck-rl/docs/E09-launch-timing-gpt-review-verdict-v1-2026-12-10.md`（89/100，REVISE → CONDITIONAL GO）；其中 5 条 advisory 已逐条核，见 §6

## 1. 终态

**`NO_SIGNAL_IN_GRID`** —— 冻结网格的 8 个调度**无一**满足 screen 判据。该终态是 spec line 66–78
明列的合法终态，**不是错误**。

战役止于 **P4 SCREEN**：P5 FREEZE（冻结候选）未到达 ⇒ 无冻结记录 ⇒ **复核池 16–39 未消费**，
P6 CONFIRM 未运行（P4 规定「无合格候选直接结束」），**无权重提交**。

## 2. 机制裁决（分三层：实测 / 解释 / 未被检验）

### 2.1 实测（全部来自归档证据包，可零 episode 复算）

| 事实 | 值 |
|---|---|
| 调度数 / 合格调度数 | 8 / **0** |
| 8 个调度中「每个 seed 都跌倒」的调度数 | **8 / 8** |
| 调度 seed 总数 / 其中跌倒数 | 64 / **64** |
| 有任一 seed 完赛的调度数 | **0 / 8** |
| 跌倒发生时刻区间 | **0.18 – 0.86 s** |
| 干预有效性 L1+L2 对每个 seed 成立 | **是** |
| 失败的门 | 8/8 调度均为 `first_meter` + `tail` + `total`（三项全败） |
| 零方差门（`degenerate_gates`） | 8/8 调度均为**空**（无退化区间被宣称高置信） |
| 历史三臂逐 seed 对账（vs 认证 M0） | **24 / 24 bit-exact** |

跌倒时刻 = 该 seed 的 episode 记录总时（跌倒使 episode 提前结束）。首米与尾段门的读数为
**NaN**：64 个调度 seed 无一越过 1 m 边界，首米本就未定义，两道门因此 **fail-closed**。

### 2.2 解释（不是实测，标注为推断）

**冲刺步态对「单腿 20–40 ms 动作相位偏移」零容差**：干预在 0.18–0.86 s 内即把鸭子打倒，
**在任何可测的速度差出现之前**就已致命。故本次网格产生的是**无信号**（干预先杀死实验），
**不是**「首米杠杆被否证」的负结果。

该解释的**混淆项**（本网格无法分离）：左右腿身份、延迟档 {1,2} tick、作用窗 {10,20} tick
三者的效应被绑在同一次 screen 里，未做正交分解。

### 2.3 未被检验（明确留口，不得当作已否证）

**首米杠杆本身仍然开放**：sn3 分区账里 86% 的时间赤字集中在第一个 1 米（K55 §1）。本次 screen
只检验了「时序偏移」这一个干预族，且它先被机制杀死 ⇒ **本次结果不构成对首米杠杆的否证**。
要检验它需要**新的 spec 版本 + 新的 episode 预算 + 重新评审**（见 §8 重开条件）。

## 3. 判据口径修正对本次结果的影响（已修，结论未变）

外部评审 advisory 指出：跌倒使 episode 提前结束 → 记录总时**偏小（快）** → total 门会把一次
跌倒读成「大幅改善」。核为**真缺陷**（`fbdd161` 已修）。在本包数据上：

| 口径 | 8 个调度的 total 门读数 | 门结论 |
|---|---|---|
| 修正前（未惩罚） | −1700.0 … −2132.5 ms | 8/8 **PASS**（假信号：读作「快 1.7–2.1 s」） |
| 修正后（DNF 记 30 s，spec line 18） | **+27675.0 ms**（8/8 相同） | 8/8 **FAIL**（实为大亏） |

**影响范围界定**：screen 路径另有两道硬判据（`all_finish`、`zero_pre_finish_falls`）挡在门之前，
故**本次 screen 的终态未被该缺陷改变**；但 confirm 路径的 total 门**确实暴露**（对照侧若在
16–39 上出现跌倒/未完赛，其总时偏小会直接放大差值）。修正后两侧同罚。

**本包的口径**：`screen_evidence_v2_scored.json` 为 spec line 18 口径下的权威门值；
`screen_evidence.json` 保留原始（未惩罚）门值，仅作对照。

## 4. 证据登记

**证据包**：`duck-rl/kb/evidence/e09-launch-timing-2026-12-10/`（本仓内该次 screen 的唯一权威字节来源；
`duck-rl/home/evals/e09-launch-timing/` 是当时的运行工作目录，**不是**证据来源）。

| 文件 | sha256 | 生成器 | 复算 |
|---|---|---|---|
| `screen_evidence.json` | `de2db7ca…dc40c41c` | `tools/e09_launch_timing.py --mode screen` | **不可重跑**（会再消费 88 episode，超 136 上限） |
| `screen_evidence_v2_scored.json` | `fda6791b…36206f96` | `tools/e09_rescore_evidence.py --emit` | `--check`，**0 episode** |
| `reproof.json` | `e27f6feb…c815b036` | `tools/e09_rescore_evidence.py --check` | `byte_identical = true` |
| `baseline_reconciliation.json` | `6b768b93…67f5da0b` | `tools/e09_baseline_reconciliation.py` | `--check`，**0 episode** |
| `closeout.json` | `b74730f7…c9646624` | `tools/e09_closeout_pack.py` | `--check`，**0 episode** |
| `screen_verdict.json` | `3e6757a6…9e42bfaa` | screen CLI | 随 closeout 引用 |
| `golden/{sn3,a1,b1}_m0.json` | 见 `MANIFEST.sha256` | 认证 M0 产物 | 对账基准，其 sha256 写在 `baseline_reconciliation.json` 内 |
| `MANIFEST.sha256` | `9bac8633…a343a874` | 本包重建 | `sha256sum -c MANIFEST.sha256` |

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

## 7. 本轮改动三组（逐组可核；对照 = 本分支 `HEAD`）

**新建组**（本轮新增，已入库）

- `duck-rl/tools/e09_rescore_evidence.py`、`duck-rl/tools/test_e09_rescore_evidence.py`
- `duck-rl/tools/e09_baseline_reconciliation.py`、`duck-rl/tools/e09_closeout_pack.py`
- `duck-rl/tools/e09_closeout_selfcheck.py`、`duck-rl/tools/test_e09_closeout_selfcheck.py`
- `duck-rl/kb/evidence/e09-launch-timing-2026-12-10/`（证据包 11 个文件 + `MANIFEST.sha256`）
- `duck-rl/docs/E09-launch-timing-closeout-v1-2026-12-10.md`（本文件）
- `duck-rl/kb/K56-sprint-e09-launch-timing-screen-no-signal-2026-12-10.md`

**修改组**（本轮改动既有字节）

- `duck-rl/tools/e09_launch_timing.py`：抽出单一 DNF 判据 `is_dnf()`（消除打分与记录标志各写一份的漂移风险）
- `kb/data/knowledge.jsonl`、`kb/data/experiments.jsonl`、`kb/data/evaluations.jsonl`、
  `kb/data/relations.jsonl`：本次收口的 KG 记录（EXP→EV/RES→CLM/CEX/EXC + 关系）
- `kb/README.md`：K 索引表补 K56 一行

**完全未触碰组**（字节未动，仍与 `HEAD` 逐字节相同）

- `duck-rl/docs/specs/2026-12-10-e09-sprint-launch-design.md`（冻结 spec）
- `duck-rl/docs/plans/2026-12-10-e09-sprint-launch.md`
- `duck-rl/docs/E09-launch-timing-gpt-review-verdict-v1-2026-12-10.md`、`…-review-packet-…md`
- `duck-rl/docs/E09-launch-dynamics-stable-operating-point-v1-2026-12-10.md`
- `duck-rl/kb/K49…K55`（既有 KB 条目）
- 三臂政策文件 `sn3` / `a1` / `b1`（sha256 见 §4）
- 认证 M0 记录（主仓 `home/evals/`），本包内为只读副本

## 8. 边界与失效条件

**本收口不成立/需要重开的情形**

1. 网格被重开：需**新的 spec 版本 + 新的 episode 预算 + 重新评审**；重开条件 = 一个
   *不会先杀死步态* 的干预（小幅度、更早、不同相位窗口，或换 lever）。
2. DNF 口径变化：若 spec line 18 的「DNF 记 30 s」被改写，门值必须重算 —— 本包的
   `tools/e09_rescore_evidence.py` 可从原始记录零 episode 重算，无需重跑 screen。
3. 跌倒几何/直立遥测被归档：若将来某次 screen 把 per-seed 跌倒事件（x/距离/直立计数）
   写入证据，§2.2 的「零容差」解释可被重新检验；在此之前它只是解释。
4. 本包任何字节被改动 ⇒ `MANIFEST.sha256` 失效；重建后须重跑
   `tools/e09_closeout_selfcheck.py`。

**已知溯源缺口（不得当作已归档实测引用）**

- 64 个调度 seed 的**跌倒几何**（x 坐标、距离）与**直立计数**在运行时控制台可见，但未进入
  证据包（per-seed 记录只存跌倒**次数**与 episode 总时）⇒ 收口文书一律不引用它们。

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
| stage_reached | P4 SCREEN (P5 FREEZE not reached: no qualifying schedule) | closeout.json:stage_reached |
