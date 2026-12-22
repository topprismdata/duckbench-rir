# BROOD-PSTACK-R1 conditions compliance（2026-12-22）

会话：https://chatgpt.com/c/6b29e83a-b184-83e8-8cfb-656ab16f44a5
裁决：APPROVE_WITH_CONDITIONS（R1-reply.md）

## R1 条件与落实

| R1 条件 | 落实 |
|---|---|
| 三带并列披露，不追认探索性达标 | 见下三带表：8-39 探索性 64.06%；40-71 校验 46.88%（相对独立，非盲测）；8-71 合并描述性 55.47% |
| 补列 both-lose、统一全轮次分母 | 已核 record：losses 含 both-lose（a/b/bothlose 分解见下）；分母=64/64/128 |
| 冻结候选/对手/CLI/逐 seed 记录 | sha256 见下；run.json 存档在 `.duckbench-home/runs/<rid>/run.json` + 每 seed episode 记录 |
| 保持 G1 PASS / G2 FAIL / G3 FAIL / G4 FAIL，不称验收通过 | ACCEPTANCE.md 已按此写 |
| 保留 104-135 未消费 | 未动；mamas-brood 最大种子 71；全局 104-135 零使用 |
| 完成其余四轮 | R2 待投（机制诊断） |

## 冻结哈希（2026-12-22）

- 候选 x15_seekraid_08.json sha256 = `f07e4b94767fa2aabf6aed5b76d6c54ed81eed5b46d7443e43d3b579c27a60a8`
- 对手 house-hard.json sha256 = `3a3b8edc7e7717f6d048516159cf398d9a59cf3a467113111a32d629717a1913`
- CLI: duckbench 0.3.87（kit 1.31.2），dist/main.js sha256 = `9558b9dcb708f71f7bb2804525401bfcdc1c3fd428b52a76dcaa034168e9d997`
- sim_version: duck-arena-sim/0.5.0（run.json）

## 三带与胜率分解（record 口径）

| 带 | W-L-record | a胜 | b胜 | both-lose | 胜率 |
|---|---|---|---|---|---|
| 8-39 选臂带（探索性） | 41-23-0 | 41 | 21 | 2 | 64.06% |
| 40-71 校验带 | 30-34-0 | 30 | 33 | 1 | 46.88% |
| 8-71 合并 | 71-57-0 | — | — | — | 55.47% |

（record 41-23 = a胜41 + b胜21 + bothlose2；40-71 record 30-34 = a胜30 + b胜33 + bothlose1。三带分母均为全部轮次 64/64/128。）
