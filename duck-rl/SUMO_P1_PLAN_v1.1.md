# SUMO P1 计划 v1.1 — 战术搜索 + G-SUMO-PROXY 门（GPT 五轮评审整改版）

日期: 2026-12-08 ｜ 状态: Phase 2 已结案，`NO_SUPPORTED_CANDIDATE_FOUND`；Phase 3–5 未启动。
前置: SUMO_P0_CONTRACT.md 已交付；SUMO_P1_PLAN.md（v1）字节不动，本文件为裁决 YAML 要求的 `required_revision: SUMO_P1_PLAN_v1.1.md`。

## 0. 版本沿革与裁决定位

- GPT P1 五轮评审（raw 全文 `/tmp/gpt-p1-ruling-raw.md`，2157 行；MSG1 = 1–1173 行为准，MSG2 重复；归档 `kb/external/sumo-gpt-ruling-p1-2026-12-08.md`）。
- 总裁决 **APPROVE_WITH_CONDITIONS**：方向 APPROVED ｜ 原计划直接发射 NOT_APPROVED ｜ P1.1 合同修订 APPROVED ｜ 训练 NOT_AUTHORIZED ｜ 正式提交 NOT_AUTHORIZED ｜ M-D0 继续 BLOCKED。
- 27 项整改台账 R1-01..R5-05 全部落地于本文件，逐项映射见 §12。
- 三大优先（裁决 §十三）：① 修正评估尺子（禁纯 House 选拔）→ §3/§6；② 修正战术语义（T2 方向/T3 可达/T4 命名）→ §5；③ 保留独立最终验证 → §7/§9 Phase 4。
- 平台限额以 [DuckBench 官方指南 §2、§6、§12](https://duckbench.app/guide.md) 为准。P0、v1 和 GPT 归档中把三次上传当硬额度的表述不作为执行依据；历史原文保留。
- Phase 2 一次性筛选：576 回合、0 invalid；四族等权相对 S0 的 Δ̂：S1 −3/128、S2 −5/384、S3 0、S4 0；S6 负对照 −19/384，不参与晋级。按 §9.1 无候选晋级，不重跑、不启确认池、不训练、不上传。证据：`home/evals/sumo-p1-screening/{inputs.json,paired-matrix.csv,promotion.json}`。

## 1. 固定资产（不可变，与 v1 §1 相同）

| 资产 | 值 |
|---|---|
| Policy | M1: `submissions/r35_sumo_m1/policy.mlp.json`（sha256 `bdfed4e5…`，bin `2cf99b04f14e…` = pin `mv_2cf99b04f14e`） |
| 训练节点 | `[home, face, push, find]`（policy 绑定这 4 个节点名，**变体程序必须保留这 4 个节点名**） |
| 库 moves | `open`=base-run-forward@3 / `settle`=base-stand-still@2 / `spin_l`=base-turn-left@2 / `spin_r`=base-turn-right@2，pin 原样保留（P0 §C-8 已证训练=提交一致） |
| 基线工件 S0 | `submissions/r35_sumo_m1/` 完整 duck-strategy/1 目录（program.json sha256 `d844c1d2…` + policy + submission.json），**统一以 --submission 评估**（§6） |

零训练：全部候选共用 M1 同一权重，只改比赛决策逻辑（duckscript 层）。

## 2. P0 知识修正登记（R5-01）

| 原表述 | 修正后（登记名） | 说明 |
|---|---|---|
| "fall = UNBOUND 终止" | **"训练将跌倒定义为失败终止；正式比赛可能允许恢复继续"** | P1 不改机制；以后测 `P(win | recover entered)` 时再正式定界 |
| `w_draw=0` = "DRAW_TRAJECTORY_INVISIBLE" | **DRAW_TERMINAL_REWARD_ZERO** | 仅登记名修正；Gamma 与奖励函数完全不变 |

## 3. 对手池三分（R2-01/02/03/05）

不建 League 框架，复用原生 `--opponent` + `submissions/<label>`；**候选不得作唯一对手**（R2-03）。

### PoolA — 功能诊断（不入等权、不入 G1/G2）
| 对手 | 用途 |
|---|---|
| `stand` | 功能诊断（R2-01：降为诊断，验证"动都没动也能赢"的退化情形） |
| `house:easy` / `house:medium` | 弱基准诊断 |
| `programs/sumo-medium.json` | S5 转任：独立对手/战术参考（R4-03，见 §4） |

### PoolB — 竞技代理主选拔（G1–G4 用，族等权 25%×4）
| 族 | 成员工件 | 权重 |
|---|---|---|
| 官方强基准 | `house:hard` | 25% |
| 历史 RL 族 | `submissions/r35_sumo_m1` / `r35_sumo_m2` / `r35_sumo_m3`（各为完整 duck-strategy/1：program + policy.mlp 绑 home/face/push/find + 库 moves；族内先平均再计权重） | 25% |
| 独立中心控制型（Z-B1） | 手写 duckscript：早冲中心、长驻 home、仅极近距（cd<0.10，t<10）接战 | 25% |
| 独立主动进攻型（Z-B2） | 手写 duckscript：远距离即接战（cd<min(0.30, ring−0.10)，t<20）、最少 home 驻留 | 25% |

- Z-B1/Z-B2 与候选族的战术差异 = 接战几何/距离/时间窗，不是候选的参数变体。
- Phase 0 冻结：工件路径 + sha256 登记入 `home/evals/pool-manifest.json`。
- 可行性前提（Phase 1 验证）：eval 接受无 policy 绑定的纯库 move duckscript 对手文件；若不接受，包装为最小合法 submission 工件（program + 库 pin 绑定）再冻结。

### PoolC — 留出战术族（仅 Final B / G5b 用，screening/confirmation 全程不用）
| 对手 | 形态 |
|---|---|
| Z-C1 | 边缘周旋型：不守心不猛冲，绕对手侧向游走，消耗其 outward 窗口 |
| Z-C2 | 近身缠斗型：贴身持续接触，压制对手转身与 out 窗口 |

- Phase 0 冻结 2 个（R5-03 估计器口径），哈希登记；与 S* 族战术族属不同。

### 对手缺失处置（R2-05）
任一 PoolB 对手不可用 → 该轮结果标 `HOUSE_ONLY_DIAGNOSTIC`；`competitive_proxy` 状态 = BLOCKED；`submission_eligible = false`。**不得偷换 House seeds 或降池继续。**

## 4. 实验表 S0/S1/S2/S3/S4/S6（S5 取消候选资格）

| 实验 | Policy | Duckscript | 目的 |
|---|---|---|---|
| S0 | M1 | 冻结 M1 program（sumo-roles 原样） | 基线参照（配对差的分母） |
| S1 | M1 | T1 Tightened Engagement | 收紧接战距离 + 时间窗（§5 T1） |
| S2 | M1 | T2 Eligibility-Gated Push | 仅收紧接战资格，stock 退出不动（§5 T2） |
| S3 | M1 | T3 Lead-Aware Endgame | L=od−cd 领先守心/落后放宽接战（§5 T3） |
| S4 | M1 | T4 Alignment-Gated Push | 对齐门 + 早脱离（R1-04 改名，§5 T4） |
| S6 | M1 | T0 No-Push（负对照） | 禁主动 push，度量接战净价值（R1-05，§5 S6） |

**S5 处置（R4-03）**：候选资格取消——`sumo-medium.json` 节点集（seek/left/right/shove/back/find/home/…）与 M1 训练节点 `[home,face,push,find]` 仅部分重合且缺 face/push 对应；61 维 obs 相同只是必要条件，不是充分条件。Medium 保留为 PoolA 独立对手/战术参考；其工件合法性与可运行性在 Phase 1 dry-run 验证并记录。

核心问题（GPT 原话）：完全不改变 RL policy，仅修改比赛决策逻辑，能否显著提高竞技表现？——S6 负对照使该问题可证伪：若 S6 ≈ S0，接战本身无净价值，任何"接战变体"的改善都存疑。

## 5. T1–T4 / S6 变体设计（DSL 实测核验版）

通用规则：复制 `programs/sumo-roles.json` → `programs/sumo-t*.json`；**只改 until 分支与 let 常量，不动节点名、skill、库 move 绑定、既有 let 变量定义**（T3 新增 `L` 为唯一 let 增量）；常量构建时冻结（K53），screening 不再调参；每变体 1 次 screening 机会。

DSL 事实（已对 sumo-roles.json 实测）：
- let 块含 `od`（对手到中心距离）、`outward`、`ring = 0.5 − 0.04·max(t−15, 0)`；`L = od − cd` 可表达（T3 用）。
- stock push 进入（home 与 face 各一处，文本相同）：`t < 14.0 and fresh < 0.5 and abs(ob) < 0.5 and outward and cd < min(0.22, ring - 0.2)`。
- stock push 退出：`cd > min(0.3, ring - 0.14)` → home；`fresh > 1.0` → find；`abs(ob) > 1.0 or (not outward and cd > 0.1)` → home；`max_time 3.0s` → home。
- **关键结构事实**：`outward` 要求 `od > cd + 0.03`。落后态（od < cd）下 outward 恒假 → 任何保留 `outward` 的"落后接战"分支都是结构死分支。T3 落后分支必须去掉 outward（见下）。

### S1 / T1 Tightened Engagement（R1-03：删迟滞，只收紧距离+时间窗）
对 stock push 进入分支（home 与 face 两处同步）：
- `t < 14.0` → `t < 12.0`（时间窗收紧：中期以后守中心）
- `cd < min(0.22, ring - 0.2)` → `cd < min(0.15, ring - 0.30)`（接战距离收紧；t<12 时 ring=0.5 → 实际阈值 0.15）
- **face→home 退出 `cd > 0.07 + 0.05` 保持原样**（R1-03：v1 的迟滞 0.12→0.16 无证据，删除）
- 其余（fresh/ob/outward/全部退出规则）不动。

### S2 / T2 Eligibility-Gated Push（R1-01：首轮只改接战资格，stock 退出保留）
对 stock push 进入分支（home 与 face 两处同步）：
- `fresh < 0.5` → `fresh < 0.4`（更强"对手新近可见"确认）
- `cd < min(0.22, ring - 0.2)` → `cd < min(0.18, ring - 0.28)`（t<14 时实际阈值 0.18）
- `t < 14.0`、`abs(ob) < 0.5`、`outward` 保留。
- **全部 stock 退出规则原样保留**（含 `cd > min(0.3, ring - 0.14)` → home、`fresh > 1.0` → find、`max_time 3.0`）。
- 修正记录：v1 的"退出放宽 `min(0.25, ring−0.10)`"实际是**提前撤**（t<15 时 0.25 < stock 的 0.3），方向与假设相反，废弃。延迟退出另立 **T2b** 登记（本轮不执行，Phase 3 后如有需要再走独立合同）。

### S3 / T3 Lead-Aware Endgame（R1-02：L=od−cd，消灭恒假 AND）
let 块新增一行：`"L": "od - cd"`（正 = 我方更近心 = 领先）。
home 与 face 的 until 列表中，在原 stock push 进入分支**之后**各插入一个分支（first-match 语义下原分支优先，t<14 行为与 stock 完全一致）：

```
{ "if": "t >= 15 and L < -0.10 and fresh < 0.5 and abs(ob) < 0.5 and cd < min(0.25, ring - 0.15)", "go": "push" }
```

- 领先守心：t≥15 且 L>0.10 时，stock 分支（t<14）不触发、落后分支（L<−0.10）不触发 → 驻留 home，无新增动作。
- 落后放宽：t≥15 且 L<−0.10 时进入 push。**去掉 `outward` 是结构必需**（落后态 outward 恒假，保留即死分支）；机制假设 = Ring 收缩期的接触对抗，价值未知，由 screening 对 S6 的差值检验。
- 自限性：ring 收缩使 `min(0.25, ring−0.15)` 随 t 自动收紧（t=20 → 0.15；t=22.5 → 0.05），无需人工上界。
- t∈[14,15) 为无接战死区，与 stock 一致。
- **G0d 强制**：必须构造/回放测试状态证明落后分支可触发（如选取我方被挤出中心的 seed 做诊断 replay）；零触发覆盖则该项标 INCONCLUSIVE，不得称"已验证"。

### S4 / T4 Alignment-Gated Push（R1-04：改名，放弃趋势语义）
- 改名理由：DSL 无"对手接近趋势"观测（`fresh` 是可见新鲜度，非趋势），v1 的"针对对手接近切换进攻"不可表达；本变体假设重述为**对齐门 + 早脱离**。
- stock push 进入分支（home 与 face 两处）：`abs(ob) < 0.5` → `abs(ob) < 0.35`（对齐门收紧）。
- push 退出分支：`abs(ob) > 1.0` → `abs(ob) > 0.8`（对手转身脱离时更早撤出）。
- 其余不动。与 T1 的差异：T1 收紧距离+时间窗，T4 收紧对齐+脱离阈值——若 screening 显示两者不可区分，按"参数变体"归并处理（R1-04 口径），不重复计候选。

### S6 / T0 No-Push（R1-05：负对照，禁主动 push）
- 删除 home 与 face 中的 stock push 进入分支（两处 `go: "push"` 的 `{if…}` 对象整体移除）。
- 节点集保持 10 个不变（home/face/push/find/open/settle/recover/spin_l/spin_r + 无新增），policy 绑定完整；push/find 按设计不可达。
- G0b：绑定完整性检查照常（节点名存在即通过）；G0d 记录"push 不可达为预期行为"。
- 兜底：若 TS validator 拒绝"policy 绑定节点不可达"，改为保留分支但条件恒假（`cd < -1`），并在 dry-run 记录该适配。
- 用途：PoolB 上 S0 vs S6 配对差 = 主动接战的净价值；为 G3/G4 提供参照，为"接战变体是否真实起效"提供反证基线。

## 6. 统一评估入口（R4-01）

- **所有候选一律构建完整 duck-strategy/1 submission 工件**（program.json + policy.mlp.json/bin + submission.json，moves 绑定与 S0 工件同构），一律用 `--submission <dir>` 评估。
- S0 = `submissions/r35_sumo_m1` 原样（其本身即完整工件）。
- 禁止 `--program` + `--policy` 混用入口（v1 的 S0/候选入口不一致作废）。
- Phase 1 执行一次 ID-A/ID-B 等价性实验：同一工件分别经"完整 submission"与"program+policy 拆分"入口跑同一 small seed 池，得分逐场一致则记录等价；后续仍以 --submission 为唯一正式入口。
- 候选工件构建脚本统一放 `tools/build_sumo_submission.py`（输入 program.json + policy 目录，输出 submission 目录 + sha256 清单），Phase 0 交付。

## 7. 门体系 G0a–G7（预注册，替代 v1 §4）

| Gate | 冻结验收条件 | 适用阶段 |
|---|---|---|
| G0a | DSL/schema/validator 合法 | Dry-run |
| G0b | M1 权重、节点及库 pins 完整性 | Dry-run |
| G0c | 仅发生授权的战术改动（structural diff：只允许 until 分支/let 增量/阈值常量；节点名/skill/库绑定/既有 let 不变） | Dry-run |
| G0d | 关键分支可达、语义符合假设（T3 落后分支必须有触发证据；T2b 类未执行分支不得声称验证） | Dry-run |
| G0e | 完整比赛运行合法（无 invalid round） | Dry-run |
| G0f | 统一评估入口、完整工件一致（被评估工件 ≡ 待提交工件，哈希一致） | Dry-run |
| G1 | Pool B 等族权重配对改善 ≥0.05 | Confirmation / Final A |
| G2 | 配对改善 95% CI 下界 >0 | Confirmation / Final A |
| G3 | 任一对手族点估计降幅 ≤0.10（须同报 CI；点估计过但 CI 含大幅退化 → 标 NONINFERIORITY_UNESTABLISHED，R3-05） | Confirmation / Final A |
| G4 | House hard 点估计降幅 ≤0.05（同报 CI） | Confirmation / Final A |
| G5a | 独立种子（500–563）重新通过 G1–G4 | Final A |
| G5b | 留出战术族（PoolC）整体改善 >0，单族降幅 ≤0.10（同报 CI） | Final B |
| G6 | 评估工件与待提交完整工件一致 | Final |
| G7 | 平台规则（F-1a..e）、预算、有效版本核算、当日平台配额、回执合同及单独上传授权均关闭 | 提交前另审 |

特别说明（裁决 §六原文要点）：
- **Screening 不是 G1/G2 正式验收**，只是粗筛晋级（R3-01：8 seeds 功效不足——sd=0.15 时检测 0.05 需 ~71 seeds，8 seeds 只能粗筛，不作否定门）。
- G1≥0.05 + G2 CI 下界>0 只证明"改善达 0.05 且 >0 有证据"，不证明战术层普遍价值（R3-03）。
- G3/G4/G5b 是经验风险上限门，非非劣效证明（R3-05）。
- G5a 与 G5b **双过**才标 `PROVISIONAL_COMPETITIVE_PROXY_PASS`（R2-04）。
- G7 是提交治理门，不属于纯本地性能证明；原 M-D0 继续独立 BLOCKED。
- 上述阈值为实验前设计建议，非本轮数据标定；**看完结果不得改**（K53 + Anti-Loop）。

## 8. 统计协议（R3-04/07 冻结）

### 8.1 配对差与聚合
- 逐场记录：候选 c、基线 S0、对手 o、种子 i、出生位 b ∈ {A,B}（eval_ts.py 原生每种子双出生位换边）。
- 得分 Y ∈ [0,1]（胜=1，平=0.5，负=0；平局口径以 evaluator 原生输出为准，Phase 1 登记）。
- 聚合：`D_{i,o,b} = Y_cand − Y_S0` → 先对双出生位平均（消换边噪声）→ 族内对成员平均 → 按冻结族权重（25%×4）聚合 → `Δ̂_i`；`Δ̂ = mean_i(Δ̂_i)`。
- 原始配对矩阵（每场一行：seed, opponent, side, Y_cand, Y_S0, D）落盘 `home/evals/*/paired-matrix.csv`，永久保留。

### 8.2 Bootstrap（G2）
- 重抽单位 = **完整 seed block**（一个 seed 的全部对手×出生位观测为一块），10000 次，固定 RNG seed = 20261208，报告 2.5%/97.5% 分位。
- 禁止对单场独立重抽（破坏配对与换边结构）。

### 8.3 种子五查（R3-07，Phase 1 执行并留痕）
1. RNG 真传入：seed 参数确实到达仿真 RNG 路径（代码路径核验 + 同种子重放一致）。
2. 无截断碰撞：400–407 / 410–441 / 500–563 / dry-run 900–905 互斥；与训练期 seeds 8–39、100–131 不相交。
3. 未被用过：grep `home/evals/` 历史确认上述池无既往使用记录。
4. 双出生位真换边：同种子两场 side 确实交换（抽 2 seeds 核验场次序）。
5. `--opponent` 重复真累计：6 个 `--opponent` 标志 → 6 份独立对手评估汇总（非互相覆盖），以 dry-run 输出文件结构核验。

### 8.4 结论语义（R3-02/06）
- screening 失败**不得**推断"战术层无价值"；全 FAIL 时结论固定为 `NO_SUPPORTED_CANDIDATE_FOUND`。
- Final 在未见种子池重跑 G1–G4 + G5b + G6；**Final 失败不得回同池选第二名**（Anti-Loop `fallback_to_runner_up_on_same_pool: FORBIDDEN`）。

## 9. 执行顺序（裁决 §七，Phase 0–5）

| Phase | 内容 | 门槛/产出 |
|---|---|---|
| **0** | P1.1 合同修订（本文件）；登记 S6；S5 四查收尾（→PoolA 参考）；冻结 Pool A/B/C 工件哈希 + 族权重 + 统计方法 + 种子池 + 成本上限；`tools/build_sumo_submission.py` 交付 | 本文件 + pool-manifest.json + 构建脚本 |
| **1** | Dry-run（seeds 900–905，独立小池）：G0a–G0f 逐项；S0 双入口等价性；structural diff；T3 落后分支可达性测试；实测单场/批次成本；种子五查；纯库 duckscript 对手可行性 | G0 门表 + 成本实测 + 五查留痕 |
| **2** | Screening：seeds 400–407；S0/S1/S2/S3/S4/S6 × PoolB 6 对手；PoolB 跨族配对差；**最多晋级 2**；晋级决策冻结、不调参 | 晋级表（≤2）或 NO_SUPPORTED_CANDIDATE_FOUND |
| **3** | Confirmation：seeds 410–441；S0 + ≤2 候选配对；G1/G2/G3/G4；选定唯一 S* 或终止；冻结 S* 完整工件 | S* 工件冻结 或 终止记录 |
| **4** | Final：seeds 500–563；Final A 重跑 G1–G4（G5a）；Final B 对 PoolC 执行 G5b；G6 工件一致；保存原始对局矩阵 + 诊断证据 | PROVISIONAL_COMPETITIVE_PROXY_PASS / FAIL |
| **5** | 提交前独立审议：完整 P1 验收报告；关闭 F-1a..F-1e；核对 M-D0 BLOCKED 状态；G7 审议 | 提交决策备忘录（另审，NOT_AUTHORIZED until G7 通过） |

### 9.1 Screening 晋级判据（预注册冻结，2026-12-08，Phase 2 结果产生前用户批准）

§13.2 Anti-Loop 仅冻结 `max_promoted_candidates: 2` 与 `threshold_changes_after_results: FORBIDDEN`，未给数值晋级判据。按 K53（看完结果不得改），以下判据在 Phase 2 任何结果产生前预注册冻结：

- **晋级资格集**：S1/S2/S3/S4（战术变体）。S0 = M1 基线（分母），S6 = no-push 负对照——二者均不晋级。
- **资格判据**：Δ̂ > 0（PoolB 跨族配对差 vs S0，§8.1 聚合：双出生位平均 → 族内平均 → 族权重 25%×4 → mean over seeds）。
- **晋级选择**：在资格集内按 Δ̂ 降序排序，晋级前 ≤2（`max_promoted_candidates: 2`）。
- **并列与归并**：Δ̂ 精确并列按预先给定的候选编号升序排列；仅当 S1/S4 的全部逐场分数相同才按 §5 合并，保留编号在前者。同一均值不等于逐场不可区分。
- **停止条件**：若资格集内 Δ̂ > 0 者数为 0 → `NO_SUPPORTED_CANDIDATE_FOUND`（§13.2 stop_conditions）。
- **无灾难回退护栏**：screening 为粗筛，不加单族降幅门；真实退化由 Confirmation（Phase 3，32 seeds，G1–G4，含 G3 单族降幅 ≤0.10）裁决。
- 本判据为实验前设计，非本轮数据标定；**看完结果不得改**（K53 + Anti-Loop `threshold_changes_after_results: FORBIDDEN`）。

## 10. 预算核算（R5-03）

口径：PoolB 含 6 个真实对手（house:hard / M1 / M2 / M3 / Z-B1 / Z-B2），S0 + 5 候选；~0.4s CPU/round。

| 阶段 | 策略数 | 对手 | 每对场次 | 回合数 |
|---|---|---|---|---|
| Screening | 6（S0+5 候选） | 6 | 8 seeds × 2 位 = 16 | 576 |
| Confirmation | 3（S0 + top2） | 6 | 32 × 2 = 64 | 1152 |
| Final A | 2（S0 + S*） | 6 | 64 × 2 = 128 | 1536 |
| Final B | 2 | 2（PoolC） | 128 | 512 |
| **合计** | | | | **3776 ≈ 25.2 min 纯执行** |

- 原估算另计：PoolA 诊断（S0/S* × stand/easy/medium/sumo-medium，约 128 round）、dry-run（约 72 round）、等价性（约 16 round）。
- Phase 1 共 496 round（原 478 + G0d 原条件定向复核 18），保守全数计入授权。主计划 3776 + Phase 1 的 496 + PoolA 预留 128 = 4400 round；无额外余量，不挤占 Final。
- **发射前明确授权额度**：建议授权 4400 round（主预算 + ~15% 余量）；**为最终验证预留**——screening/confirmation 消耗不得挤占 Final A/B 执行。
- 预算不足 = 停止条件之一（`insufficient_authorized_budget`），此时按 Anti-Loop 记录并关闭受影响工作包，不降池偷跑。

## 11. 机理诊断（R5-04，12 指标）

| # | 指标 | 对应研究问题 | 可用性（Phase 1 实测填写） |
|---|---|---|---|
| 1 | 首次 push 时间 | 接战时机 | ☐ |
| 2 | push 进入次数 | 接战频率 | ☐ |
| 3 | push 驻留时间 | 接战深度 | ☐ |
| 4 | push 退出原因分布 | 撤退机制 | ☐ |
| 5 | home-face 切换次数 | 站位抖动 | ☐ |
| 6 | 首次跌倒时间 | 平衡失败 | ☐ |
| 7 | recover 后胜平负 | 恢复能力与训练终止语义 | ☐ |
| 8 | 自身出圈次数 | 风险控制 | ☐ |
| 9 | 对手出圈次数 | 进攻收益 | ☐ |
| 10 | 15s 时近心差 L | 残局初始优势 | ☐ |
| 11 | 终局近心差 L | 残局实际收益 | ☐ |
| 12 | T3/T4 特有分支覆盖率 | 战术是否真正执行 | ☐ |

- 无原生轨迹接口的指标标 `UNAVAILABLE` 并写明对结论的限制；**不建大型 telemetry**；优先复用 evaluator 输出 + 有限诊断 replay。

## 12. 27 项整改台账映射（R1-01..R5-05 → 本文件）

| 台账项 | 落地位置 |
|---|---|
| R1-01 T2 退出方向错误（P0） | §5 T2：stock 退出保留；延迟退出另立 T2b 不在本轮 |
| R1-02 T3 恒假 AND（P0） | §5 T3：L=od−cd 双分支；outward 结构性去除；G0d 触发证据 |
| R1-03 T1 迟滞无证据 | §5 T1：删迟滞，只收紧距离+时间窗 |
| R1-04 T4 改名 | §5 T4：Alignment-Gated Push；趋势语义废弃 |
| R1-05 No-Push 负对照 | §4 S6 + §5 S6 |
| R2-01 stand 降诊断 | §3 PoolA |
| R2-02 池三分 | §3 PoolA/B/C + 族权重 |
| R2-03 不建 League、候选非唯一对手 | §3 开头 |
| R2-04 G5 拆 G5a/G5b（P0） | §7 G5a/G5b；双过 = PROVISIONAL_COMPETITIVE_PROXY_PASS |
| R2-05 对手缺失处置（P0） | §3 对手缺失处置 |
| R3-01 screening 只粗筛 | §7 特别说明 + §8.4 |
| R3-02 禁"无价值"推断 | §8.4：NO_SUPPORTED_CANDIDATE_FOUND |
| R3-03 G1/G2 证明范围限定 | §7 特别说明 |
| R3-04 bootstrap 定义 | §8.1/8.2 |
| R3-05 G3/G4 非非劣效 | §7 G3/G4 + NONINFERIORITY_UNESTABLISHED |
| R3-06 Final 独立重跑、禁回头选二 | §8.4 + §9 Phase 4 |
| R3-07 种子五查 | §8.3 |
| R4-01 统一评估入口（P0） | §6 |
| R4-02 G0 拆 a–f（P0） | §7 G0a–G0f |
| R4-03 S5 取消资格 | §4 S5 处置 |
| R4-04 F-1a..e 平台规则 | §14 |
| R4-05 条件式版本路径（计数口径已更正） | §14 |
| R5-01 P0 表述修正 | §2 |
| R5-02 五态结果 | §13 |
| R5-03 预算核算 | §10 |
| R5-04 机理诊断 12 指标 | §11 |
| R5-05 Anti-Loop 合同 | §13 |

## 13. 五态结果与 Anti-Loop 合同（R5-02 / R5-05）

### 13.1 五态（每个"变体×门"单元格独立判定，不得归并）
`PASS` / `FAIL` / `INCONCLUSIVE` / `INVALID` / `BLOCKED`。
- `INVALID`：harness/工件/入口的确定性执行缺陷 → 修复后可申请重跑，**保留原始无效记录**。
- 禁止把正常 `FAIL` 重标 `INVALID` 换取第二次筛选机会。
- `BLOCKED`：外部依赖缺失（如对手工件不可用）→ 记录一次阻塞、关闭受影响工作包，不重复检查。

### 13.2 Anti-Loop 执行合同（裁决原文冻结，逐字）

```yaml
execution_contract:
  training: FORBIDDEN
  official_submission: FORBIDDEN_UNTIL_SEPARATE_APPROVAL

  screening:
    max_runs_per_candidate: 1
    max_promoted_candidates: 2
    threshold_changes_after_results: FORBIDDEN

  confirmation:
    max_candidates: 2
    max_finalists: 1

  final:
    max_candidates: 1
    reuse_for_tuning: FORBIDDEN
    fallback_to_runner_up_on_same_pool: FORBIDDEN

  blocked:
    duplicate_unchanged_checks: FORBIDDEN
    record_blocker_once: true
    close_affected_work_package: true

  stop_conditions:
    - insufficient_authorized_budget
    - required_opponent_pool_unavailable
    - invalid_artifact_or_evaluation_contract
    - no_supported_candidate_found
    - final_gate_failed

  prohibited_conclusions:
    - tactical_layer_has_no_value
    - house_only_equals_player_board
    - local_proxy_equals_md0
```

## 14. 提交治理（R4-04 / R4-05，K54）

### 14.1 平台规则 F-1（发射前有界查询一次，不阻塞本地研究；提交前必须全部关闭）
| # | 问题 |
|---|---|
| F-1a | 是否继承历史评级 |
| F-1b | [官方指南 §6](https://duckbench.app/guide.md)确认新 entry 替换旧 entry；历史最佳评级是否另保留仍待核实 |
| F-1c | 如何判断评级具有足够解释价值（平台无规定时不无限追问；可制定独立观察合同：固定最大等待窗口 + 最低对局证据要求） |
| F-1d | [官方指南 §6](https://duckbench.app/guide.md)确认新旧 entry 不同时参赛；重新送回旧工件是否恢复原评级仍待核实 |
| F-1e | 请求失败、超时或重复请求是否消耗提交额度 |

### 14.2 条件式提交路径；不设未经证实的三版本上限
1. **战术候选**：唯一 S* + M1 policy，须有 G0–G6 证据并过 G7 审议；不重复提交无显著变化的 M1。
2. 按战术候选证据决定下一步：显著改善才考虑联合优化（P3 定向训练，另审授权）；无清晰改善先重新诊断（P2）；显著退化停止盲试并评估回滚。
3. **最终候选**：综合证据、经独立验证的完整策略，另审；不以用满版本数为目标。
- [官方指南 §2、§6、§12](https://duckbench.app/guide.md)：对抗赛限制当日新 entry（指南列出当日 10 个；UTC 00:00 重置），新 entry 替换上一个，评级至少三场才显示。未见「最多三个有效版本」规则，当前账号剩余名额未核实。有效版本凭独立工件和验收证据登记；退化和未证有效的结果保留唯一回执，回执不明先查状态、不自动重试。
- 当前状态：正式提交 NOT_AUTHORIZED，G7 通过及单独授权前禁止上传。此更正不改变本地筛选、种子、评测门或候选工件。

## 15. 交付物清单（Phase 0）

- [x] SUMO_P1_PLAN_v1.1.md（本文件；v1 字节不动）
- [ ] `tools/build_sumo_submission.py`（候选工件统一构建 + sha256 清单）
- [ ] `programs/sumo-t1.json … sumo-t4.json` + `sumo-no-push.json`（DSL 核验 + 冻结哈希登记）
- [ ] PoolB/PoolC 对手工件（Z-B1/Z-B2/Z-C1/Z-C2 duckscript）+ `home/evals/pool-manifest.json`（路径 + sha256 + 族权重）
- [ ] 裁决归档 `kb/external/sumo-gpt-ruling-p1-2026-12-08.md`
- [ ] Phase 1：G0a–G0f 门表 + 双入口等价性记录 + 种子五查留痕 + 成本实测 + 12 指标可用性列填写

## 16. 纪律沿录

勿信 kit 自动 select ｜ 训练期不跑 sim/eval（P1 零训练）｜ 勿 `--publish-weights` ｜ 预注册阈值看完结果不得改（K53）｜ 每变体 1 次 screening 机会不得换池重跑 ｜ 无候选晋级 → NO_SUPPORTED_CANDIDATE_FOUND（非「无价值」）｜ 有效版本、官方回执与平台配额分开记（§14.2）。