# RLR3-PLAN-v3.2（P1-V3.1-01/02 定点修复；其余章节继承 v3.1 零改动）

标记串：RLR3-PLAN-v3.2 ｜ 2026-12-27 ｜ 上游：RLR3-PLAN-v3.1 + GPT-REVIEW-v3.1（2 项开放 P1：回执诚实性、度量合同定义）

## 0. 改动边界声明
本版仅两处：§1 采用复审推荐的**方式 B**（PLAN_FREEZE / EXECUTION_ADMISSION 分离）替换 v3.1 §1.3 回执；§2 以复审提供的 **P0-CAL-METRIC-CONTRACT v1.1 原文**整体替换 v3.1 §2（含 harness_gap/metric_gap 正式定义修正）。全部已通过条款（11 项 P1 + 架构）零改动。

## 1. §1.3 替换：闭包回执（方式 B：设计冻结与执行闭包分离）

状态定义：**PLAN_FREEZE** = 本版可冻结的设计合同状态；**EXECUTION_ADMISSION** = 实际清单/哈希/语义全量核验通过后才进入的执行准入状态。冻结审批只针对 PLAN_FREEZE。

```json
{
  "schema": "rlr3.seed_closure.v1.1",
  "candidate": "RLR3-PLAN-v3.2",
  "formal_interval_check_passed": true,
  "historical_interval_check_passed": true,
  "seed_semantics_evidence": "REPORTED_SMOKE_TEST",
  "scenario_expansion_full_scope_verified": false,
  "historical_manifest_sha256": null,
  "seed_manifest_sha256": null,
  "diagnostic_seeds_status": "UNASSIGNED",
  "calibration_seeds_status": "UNASSIGNED",
  "intersection_counts": {
    "screen_confirm": 0,
    "screen_holdout": 0,
    "confirm_holdout": 0,
    "historical_formal": 0,
    "diagnostic_formal": null,
    "calibration_formal": null
  },
  "complete_closure": "PENDING",
  "plan_freeze_requested": true
}
```

字段语义（按复审 1.2 表）：正式三池区间=VERIFIED；已登记历史交集=VERIFIED；DIAGNOSTIC/CALIBRATION=UNASSIGNED；两 manifest=PENDING；完整闭包=PENDING。空集交集 ≠ 未分配集合已验证；EXECUTION_ADMISSION 在 manifest 生成、诊断/校准池显式登记并复跑断言后才申请。

**seed 语义表述修正**：CLI --opponent 帮助明示"每个 seed 打两局、第二局换边"——正式记法 = `4 seeds × 2 side-swapped rounds = 8 total rounds`（冒烟实测一致）。该证据支持本次运行配置的 seed 语义，尚不排除其他正式配置的跨 seed 场景复用 ⇒ `scenario_expansion_full_scope_verified=false`，全量核验列 EXECUTION_ADMISSION 前置项。

## 2. §2 替换：P0-CAL 度量合同（采用复审条款原文 v1.1）

P0-CAL-METRIC-CONTRACT v1.1

1. 首先核验并冻结官方逐局计分规则、W/D/L/BL 终局映射、timeout 语义、finished 字段语义及有效局分母。未核实前 status=METRIC_CONTRACT_PENDING，禁止登记跨 harness 一致性 PASS。
2. 固定 program、move、sense、opponent、seeds、rounds、side order 及终局规则；按配置×对手分别输出 TS 与 CLI 的：winrate、pts_per_round、finished_fraction。
3. winrate 使用保留全部有效终局的分母。官方 D/BL 映射必须有来源依据，禁止遗漏或重复计入有效终局。
4. winrate 与 finished_fraction 的绝对容差各为 0.05；若确认官方积分区间为 [0,1]，pts_per_round 绝对容差为 0.05 pts/round。如非 [0,1]，须在查看评测结果前另行冻结积分容差。
5. 逐场终局一致率 ≥95%，继承原 L0/L1/L2 一致性及未解释差异不得放行纪律。
6. 同一指标跨 harness 差异登记为 harness_gap；同一 harness 跨指标差异登记为 metric_gap，不单独作为运行时偏差证据。
7. 缺失逐局结果、计分映射未知、分母不完整或配对不完整，均不得判定一致性通过。
8. 若证实 winrate 与 pts_per_round 在官方规则下数学等价，可同时披露但不得作为两项独立证据。

勘误衔接：v3.1 §3 撤回声明维持有效；本合同即其指定的统一度量交付物。

## 3. 继承与自查
- v3 全部章节（§1 D 层、§2 P0-CAL 框架、§3 生命周期、§4 分流/roster、§5 统计、§6 P2、§7 序列）继承不变，除 §0 所列两处替换。
- 自查：P1-V3.1-01 闭合（方式 B）✓；P1-V3.1-02 闭合（v1.1 条款原文采纳 + gap 定义修正）✓；已通过 11 项 P1 未触碰 ✓。
- 请按定点协议终裁：PLAN_FREEZE APPROVED / REVISE+残留。
