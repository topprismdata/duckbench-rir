# RLR3-PLAN-v3.1（P1-V3-01 定点修复 + 评测口径度量合同；其余章节继承 v3 零改动）

标记串：RLR3-PLAN-v3.1 ｜ 2026-12-27 ｜ 上游：RLR3-PLAN-v3 + GPT-REVIEW-v3（P1-V2-01/02/04/05 APPROVED，P1-V3-01 REVISE，P2 四项 APPROVED，7/7 PRESERVED）

## 0. 改动边界声明
本版仅含三处：§1 替代 v3 §3.1（种子集合与闭包回执）；§2 新增 P0-CAL 度量合同（P1-V2-02 已批准框架内的首交付物细化）；§3 勘误声明。§1/§4/§5/§6/§7 及全部已通过条款零改动。基线绑定：v2 全文（00d48e05 时点 PLAN-v2.md）+ v3 全文（本系列 PLAN-v3.md）+ 本 delta。

## 1. §3.1 替代：种子集合终版 + 闭包回执

### 1.1 正式三池（修订）
| 集合 | 区段 | 数量 |
|---|---|---|
| SCREEN | 100–115 | 16 |
| CONFIRM | 116–179 | 64 |
| HOLDOUT | **216–343**（自 180–307 修订；原段与历史暴露 200–215 相交 16，弃用） | 128 |

### 1.2 非正式集合
| 集合 | 登记 |
|---|---|
| HISTORICAL | **{0..71, 200..215}**（0–39 sanity/promote、40–71 brood 战役段、200–215 ts_eval；40–71 是否同场景身份空间待 kit 侧核验，核验前按暴露保守处理） |
| DIAGNOSTIC / CALIBRATION | 独立显式登记，可互复用，不入正式三池 |

### 1.3 闭包回执（rlr3.seed_closure.v1）
```json
{
  "schema": "rlr3.seed_closure.v1",
  "candidate": "RLR3-PLAN-v3.1",
  "seed_semantics_verified": true,
  "scenario_expansion_verified": true,
  "historical_manifest_sha256": "PENDING_FREEZE_COMMIT",
  "seed_manifest_sha256": "PENDING_FREEZE_COMMIT",
  "screen": [100, 115],
  "confirm": [116, 179],
  "holdout": [216, 343],
  "historical": [[0, 71], [200, 215]],
  "intersection_counts": {
    "screen_confirm": 0,
    "screen_holdout": 0,
    "confirm_holdout": 0,
    "historical_formal": 0,
    "diagnostic_formal": 0,
    "calibration_formal": 0
  },
  "closure_passed": true
}
```
依据：①区间算术——{100..115}∩{116..179}={100..115}∩{216..343}={116..179}∩{216..343}={0..71,200..215}∩三者 均为空；②seed 语义核验——CLI 实测 4 起始 seed×2 rounds×双侧=8 rounds（8–11 seed 冒烟），round 展开不跨起始 seed，故按起始 seed 区间断言闭包即充分；③诊断/校准池尚未分配具体 seed，冻结时以显式清单登记并复跑同断言。
`historical_manifest_sha256`/`seed_manifest_sha256` 于冻结提交时以实际清单文件填充（本版先登记生成规则）。

## 2. P0-CAL 度量合同（新增首交付物，P1-V2-02 框架内）

背景勘误：TS 训练内评测的官方口径是 **pts/round**（submission.json choice 注记原文：ckpt-0253952 "mean 0.260 pts per round (25W 4D 67L of 96) [vs house:easy 0.656, vs house:medium 0.094, vs house:hard 0.031]"）；RLR3 门禁报告的是 **winrate**（15/64=0.234）。此前"TS 0.26 vs CLI 0.234 大体一致"的表述比较了不可通约的两个量（对手混合度也不同），撤回该结论。

P0-CAL 首交付物 = 单一度量表（同权重、同 seeds、双 harness 各跑一遍）：
| 指标 | 定义 | TS 侧 | CLI 侧 |
|---|---|---|---|
| winrate | W/(W+L+BL) | ✓ | ✓ |
| pts/round | 官方积分/局 | ✓（原生口径） | ✓（results 逐局提取） |
| finished_fraction | 完成局/总局 | ✓ | ✓ |
L1 一致性判定同时作用于三列；任何一列超阈 ⇒ 按回退路径处理。衍生结论规则：跨 harness 结论只允许在同一列内做出；列间差异本身登记为 harness-gap 证据，供 R3 解释历史数字（含 R2 的 TS 0.260 与 CLI 0.234/0.063）时引用。

## 3. 勘误声明
RLR3-PLAN-v2 §"评测口径一致性"（v3 继承自 RESULTS.md 勘误版）中"大体一致——未发现显著口径分歧"一句**撤回**，以本版 §2 度量合同替代：在单一度量表产出前，TS-internal 与 CLI 数字不可比，R3 全程以本表为唯一跨 harness 比较依据。
