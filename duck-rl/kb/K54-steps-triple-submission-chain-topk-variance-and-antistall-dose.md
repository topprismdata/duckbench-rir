# K54: Steps 官方榜首、完赛代价与提交账目

- **日期**: 2026-12-07
- **背景**：D3 以 4.0831 s 登顶。复核补回了被漏计的 B0r1 回执；排位、鲁棒性和有效版本分别对账。
- **关联**: K51（官方度量错配/隐藏种子）、K52（轨迹分析/E1 门）、K53（泛化门禁 v2 分层冻结）

## 1. 近期正式回执

| 顺序 | 候选 | 官方 best-12 | 官方完赛 | 回执 |
|---|---|---:|---:|---|
| 1 | fall07 | 4.33 s | 23/24 | [`75ydqxz7nmtq`](https://duckbench.app/challenges/steps/attempts/75ydqxz7nmtq)，K49，权重已公开 |
| 2 | B0r1 | 4.42 s | 20/24 | [`edx99w25kcud`](https://duckbench.app/challenges/steps/attempts/edx99w25kcud)，K51，退化结果仍记回执 |
| 3 | R1a anti-stall | 4.27 s | 23/24 | [`qbt40h1tnbnn`](https://duckbench.app/challenges/steps/attempts/qbt40h1tnbnn)，权重已公开 |
| 4 | D3 approach | 4.0831 s | 17/24 | [`rptnzds81vr8`](https://duckbench.app/challenges/steps/attempts/rptnzds81vr8)，第 1，[官方榜](https://duckbench.app/api/challenges/steps/board)确认权重公开 |

上表只覆盖 fall07 至 D3，不是账号历史全集。撤回先前的「3/3」及「超额」判断：漏计 B0r1 影响回执统计，四张回执也不能证明有四个有效版本。Steps 本轮不上传，不是平台拒绝提交。

12-04 榜单观察与正式回执还确认了上表之前的两次：[`ol06t7z6rsw3`](https://duckbench.app/challenges/steps/attempts/ol06t7z6rsw3) 4.895 s、[`x7e9ktpbcgk2`](https://duckbench.app/challenges/steps/attempts/x7e9ktpbcgk2) 4.667 s，两次均 21/24 完赛。与上表合计 **6 个已知回执**。更早另有 [`v1bp96ckz5uw`](https://duckbench.app/challenges/steps/attempts/v1bp96ckz5uw)、[`0qx4nyxf22sg`](https://duckbench.app/challenges/steps/attempts/0qx4nyxf22sg)、[`fpmygcyzptnd`](https://duckbench.app/challenges/steps/attempts/fpmygcyzptnd)、[`po1f7ho7z8i4`](https://duckbench.app/challenges/steps/attempts/po1f7ho7z8i4)，均用 `duckbench result --json` 核实账号。**共核实 10 个不同回执**，不据此声称官方历史已穷尽。

## 2. 排位提升与鲁棒性可以背离

Steps 对 24 个官方隐藏种子计时，未完赛记 30 s，再取最快 12 项的平均。D3 的 17 个完赛足以填满最快 12 项；其余 7 个未完赛在**这次**没有进入计分。R1a 完赛 23/24，D3 完赛 17/24，但 D3 的排位时间快约 0.19 s。

同一 124 个可见种子的 Gate v2.1 结果如下。基线是 fall07。TS 训练选点的 best-8-of-16 不属于表中的任一栏，不能混用。

| 策略 | 本地 best-12 | 本地完赛 | 本地 Gate |
|---|---:|---:|---|
| fall07 | 4.3417 s | 118/124 | 基线 |
| R1a | 4.2883 s | 116/124 | FAIL：G2a、G4 |
| D3 | 4.0250 s | 101/124 | FAIL：G2a、G4 |

证据是 `duck-rl/home/runs/r1a_antistall/eval/gate_report.json` 和 `duck-rl/home/runs/steps_r5_d3_approach/eval/gate_report.json`。D3 的 Gate 报告先于榜单回执。D3 从 E2a 起点训练，R1a 从 fall07 起点训练，训练种子也不同。不能用这组成绩把速度或失败差异归因给某一奖励项。

**迁移假设：** Sprint 等同类 best-half 竞赛应分别记录排位指标和完赛风险。用固定池比较 best-half、完赛数及失败迁移，再看独立留出池能否复现。该观察不意味着增加方差会提高成绩、DNF 没有代价，或本地分数可以预测官方。

## 3. 报告奖励整形的失败迁移

R1a 相对 fall07 新增 7 个 DNF、救回 5 个。种子 5、27 属于新增失败中的 `early_stall`，不是全部新增失败。共同完赛的 111 对种子上，平均差为 −0.033 s，95% 区间为 [−0.086, +0.021] s。该区间包含零，轨迹分类也没有证明奖励项造成停滞。

**迁移做法：** 奖励整形的汇报同时给出新增和救回的失败，按终止类型和阶段分组。要归因给奖励项，使用同 checkpoint、同训练预算和配对训练种子的单变量对照；不要用净 DNF 差或榜位代替归因。

## 4. 轮询协议

独立工件须有验收证据；退化或未证有效的尝试仍保留结果和唯一回执，但不能据回执认定有效版本数。[DuckBench 官方指南 §2](https://duckbench.app/guide.md)按日限额，未规定三个有效版本。上传前分别核对工件、平台当日配额和授权；状态不明不盲重试。执行口径见[轮询计划](../../kb/PLAN.md)。