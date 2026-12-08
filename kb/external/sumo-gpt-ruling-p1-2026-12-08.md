# GPT P1 五轮评审裁决归档（SUMO，2026-12-08）

- **raw 全文**: `kb/external/gpt-p1-ruling-2026-12-08.raw.md`（2157 行；MSG1 = 1–1173 行为准，MSG2 重复；原 /tmp/gpt-p1-ruling-raw.md 已转存）
- **落地文件**: `duck-rl/SUMO_P1_PLAN_v1.1.md`（v1 `SUMO_P1_PLAN.md` 字节不动；裁决 YAML 指定 `required_revision: SUMO_P1_PLAN_v1.1.md`）
- **评审会话**: "DuckBench冠军反思建议"（chatgpt.com relay）

## 总裁决：APPROVE_WITH_CONDITIONS

| 项 | 裁决 |
|---|---|
| 方向（零训练战术层搜索） | APPROVED |
| 原计划直接发射 | NOT_APPROVED（27 项整改前置） |
| P1.1 合同修订 | APPROVED |
| 训练 | NOT_AUTHORIZED |
| 正式提交 | NOT_AUTHORIZED（G7 另审） |
| M-D0 | 继续 BLOCKED |

## 冻结门表（G0a–G7，替代 v1 §4）

G0a DSL/schema/validator ｜ G0b M1 权重/节点/库 pins ｜ G0c 仅授权战术改动（structural diff）｜ G0d 关键分支可达（T3 落后分支须有触发证据）｜ G0e 完整比赛合法 ｜ G0f 统一入口/工件一致 ｜ G1 PoolB 等族权重配对改善 ≥0.05 ｜ G2 CI 下界 >0 ｜ G3 任一族点估计降幅 ≤0.10（同报 CI）｜ G4 house hard 降幅 ≤0.05 ｜ G5a 独立种子重过 G1–G4 ｜ G5b 留出族整体 >0 单族 ≤0.10 ｜ G6 工件一致 ｜ G7 提交治理门（另审）。G5a+G5b 双过 = PROVISIONAL_COMPETITIVE_PROXY_PASS。Screening 不是 G1/G2 正式验收。

## P0 级整改（发射前置）

1. **R1-01** T2 退出阈值 `min(0.25, ring−0.10)` 实际是提前撤（stock `min(0.3, ring−0.14)`=0.3@t<15）→ 首轮保留 stock 退出，只改接战资格；延迟退出另立 T2b。
2. **R1-02** T3 `t≥17` 分支与 stock `t<14` AND 连可能永假 → 用 `L=od−cd`（DSL 可表达已证）；领先守心/落后放宽接战；落后态 outward 恒假（outward 要求 od>cd+0.03），分支必须去 outward。
3. **R2-04** G5 拆 G5a（独立种子）/G5b（留出战术族），双过才 PROVISIONAL_COMPETITIVE_PROXY_PASS。
4. **R2-05** 对手缺失 → HOUSE_ONLY_DIAGNOSTIC / competitive_proxy BLOCKED / submission_eligible false；不得偷换 House seeds。
5. **R4-01** S0(--submission) vs 候选(--program+--policy) 入口混杂 → 统一完整 submission 工件 + --submission；或做 ID-A/ID-B 等价性实验。
6. **R4-02** G0 拆 G0a–f；T3 晚期分支须构造测试状态证明可触发，零覆盖不得称已验证。

## 池与对手（R2 系）

- PoolA 诊断：stand（降功能诊断）/house:easy/house:medium（+sumo-medium 参考）。
- PoolB 竞技代理主选拔（族等权 25%×4）：house:hard ｜ RL 族 M1–M3 ｜ 独立中心控制型 Z-B1 ｜ 独立主动进攻型 Z-B2。不建 League，复用原生 --opponent；候选不得作唯一对手。
- PoolC 留出战术族（仅 Final B/G5b）：2 个独立战术程序，Phase 0 冻结。

## 统计与结论语义（R3 系）

- 8 seeds screening 只粗筛（sd=0.15 检测 0.05 需 ~71 seeds）；禁从 screening 失败推断"战术层无价值"→ 全 FAIL = NO_SUPPORTED_CANDIDATE_FOUND。
- bootstrap：完整 seed block、10000 次、固定 RNG seed、存原始配对矩阵；D_{i,o,b} 双出生位平均→族内平均→族权重聚合。
- G3/G4 是经验风险上限非非劣效；CI 含大幅退化 → NONINFERIORITY_UNESTABLISHED。
- Final 未见种子重跑；失败不得回同池选第二。种子五查（RNG 真传入/无截断碰撞/未被用过/真换边/--opponent 真累计）。

## 执行与治理（R4/R5 系）

- Phase 0 合同修订 → 1 dry-run+入口等价 → 2 screening（400–407，S0/S1/S2/S3/S4/S6，≤2 晋级）→ 3 confirmation（410–441，选唯一 S* 或终止）→ 4 Final（500–563，A 重跑 G1–G4 / B PoolC G5b / G6）→ 5 提交前独立审议（关 F-1a..e）。
- 预算 3776 round ≈25 min 纯执行；发射前明确授权额度，为最终验证预留。
- 五态 PASS/FAIL/INCONCLUSIVE/INVALID/BLOCKED 不归并；INVALID 修复可重跑但保留原记录；FAIL 不得重标 INVALID。
- Anti-Loop yaml 冻结于 SUMO_P1_PLAN_v1.1.md §13.2（training FORBIDDEN / submission FORBIDDEN_UNTIL_SEPARATE_APPROVAL / screening 每候选 1 次+最多晋级 2 / confirmation ≤2 选 1 / final ≤1 禁复用禁回头 / blocked 记录一次关工作包 / 停止条件 5 / 禁止结论 3）。
- 提交：≤3 次条件式额度（K54）；提交 #1 后三分支（显著改善→联合优化 / 无清晰改善→重新诊断 / 显著退化→停止盲提交）；回执不明先查状态不自动重试。
- P0 表述修正（R5-01）：UNBOUND→"训练将跌倒定义为失败终止，正式比赛可能允许恢复继续"；w_draw=0 登记名 DRAW_TERMINAL_REWARD_ZERO（Gamma/奖励不变）。
- 机理诊断 12 指标（R5-04）：无原生接口标 UNAVAILABLE，不建大型 telemetry。

## 27 项台账

R1-01..R1-05 / R2-01..R2-05 / R3-01..R3-07 / R4-01..R4-05 / R5-01..R5-05，逐项映射见 `duck-rl/SUMO_P1_PLAN_v1.1.md` §12。