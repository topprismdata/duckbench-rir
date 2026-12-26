# SUMO P1 计划：S0–S5 战术搜索 + G-SUMO-PROXY 门

日期: 2026-12-08 ｜ 前置: SUMO_P0_CONTRACT.md 已交付 ｜ 状态: 待 GPT 5 轮评审

对应 GPT 第 1 轮裁决 P1 节（#7 四战术族 / #9 G-SUMO-PROXY / P1-01..P1-04）。零训练，全部用 M1 同一权重。

---

## 1. 固定资产（不可变）

| 资产 | 值 |
|---|---|
| Policy | M1: submissions/r35_sumo_m1/policy.mlp.json（sha256 `bdfed4e5…`，bin `2cf99b04f14e…` = pin mv_2cf99b04f14e） |
| 训练节点 | [home, face, push, find]（policy 绑定这 4 个节点名，**变体程序必须保留这 4 个节点名**） |
| 库 moves | open/settle/spin_l/spin_r 4 个 pin 原样保留（P0 合同 §C-8 已证训练=提交一致） |
| 基线程序 | S0 = 冻结的 M1 program（submissions/r35_sumo_m1/program.json, sha256 `d844c1d2…`） |
| 对手池 | house:easy, house:medium, house:hard, stand（官方库 4 对手；P1-01 原生收益矩阵，**不造新 league 框架**） |

## 2. S0–S5 实验表

| 实验 | Policy | Duckscript | 训练 | 目的 |
|---|---|---|---|---|
| S0 | M1 | 冻结 M1 program（sumo-roles 原样） | 0 | 基线参照 |
| S1 | M1 | T1 Center Defender | 0 | 中心防守：减少无意义追击，让进攻方承担径向风险 |
| S2 | M1 | T2 Opportunistic Push | 0 | 机会进攻：仅在安全余量充足+对手外侧+姿态有利时接战 |
| S3 | M1 | T3 Endgame Controller | 0 | 残局控制：按剩余时间/红圈收缩/近心优势动态切换 |
| S4 | M1 | T4 Counterattack | 0 | 反击：保持有利站位，针对对手接近切换进攻 |
| S5 | M1 | sumo-medium.json | 0 | 条件实验：**先过兼容性四查**（见 §5），不通过则取消 |

核心问题（GPT 原话）：完全不改变 RL policy，仅修改比赛决策逻辑，能否显著提高竞技表现？

## 3. T1–T4 变体设计（对 sumo-roles.json 的具体编辑）

所有变体：复制 programs/sumo-roles.json → programs/sumo-t1.json … t4.json；**只改 until/feed/阈值常量，不动节点名、不动 skill、不动库 move 绑定、不动 let 块变量定义**。常量在构建时冻结（K53）， screening 不再调参。

### S1 / T1 Center Defender（中心防守）
意图：提高 home 驻留优先级，收紧 push 接战门槛，让主动方承担出圈风险。
- push 进入条件收紧：`cd < min(0.22, ring−0.2)` → `cd < min(0.15, ring−0.30)`（home 与 face 两处同步）
- 增加时间窗：仅 `t < 12` 才允许进入 push（前期安全时进攻，中期以后守中心）
- face→home 退出加迟滞：`cd > 0.12` → `cd > 0.16`（减少 face/home 抖动，联动 H05）

### S2 / T2 Opportunistic Push（机会进攻）
意图：只在自身安全余量充足、对手外侧、姿态有利时接战。
- push 进入要求更强 outward 确认 + 更大圈余量：`cd < min(0.18, ring−0.28)` 且 `outward` 且 `fresh < 0.4`（对手新近可见=对齐良好）
- push 退出放宽：`cd > min(0.3, ring−0.14)` → `cd > min(0.25, ring−0.10)`（接战后多停留 1 拍再撤，提高单次接战收益）
- find 触发收紧：`fresh > 1.0` → `fresh > 1.5`（减少盲目找目标）

### S3 / T3 Endgame Controller（残局控制）
意图：15s 后红圈收缩（0.5→0.3），按 t 动态切换守/攻。
- 新增 t≥15 分支：`t ≥ 15 且 cd < 0.12` → 留在 home（不进入 push，守近心优势）
- 新增落后分支：`t ≥ 17 且 cd > 0.15` → 放宽 push 进入（`cd < min(0.25, ring−0.15)`，追赶失分）
- ring 感知：所有 push/home 阈值已用 `ring−k` 形式，确认 t≥15 时 min() 自动收紧生效（P0 已证公式一致）

### S4 / T4 Counterattack（反击）
意图：远距守中心，对手接近且对齐时反击。
- 远距离（`cd > 0.20`）：home 节点保持，不主动 push（收紧进入：`cd < min(0.12, ring−0.25)`）
- 接近反应：`fresh < 0.5 且 |ob| < 0.4 且 outward` 时允许 push（对手新近可见+方位对齐+在外侧）
- push 中对手脱离（`|ob| > 0.8`）立即退出回 home（已存在 `|ob|>1.0` → 收紧到 0.8）

**注意**：以上常量为设计草案，构建时逐条对照 sumo-roles.json 实际 DSL 语法核验（until 表达式合法性由 TS validator 在 G0 检查），冻结后写入 programs/sumo-t*.json 并记录哈希。若 DSL 不支持某表达式（如 t≥17 分支写法），降级为最近似的合法表达并在评审轮记录。

## 4. G-SUMO-PROXY 门实现（G0–G6，预注册）

| Gate | 验收 | 实现 |
|---|---|---|
| G0 | 合法性、绑定、导出、可运行性 | 每个变体：TS validator 编译通过（eval_ts.py 启动即验证）+ 4 节点名保留 + 库 pin 不变 + 导出为 duck-strategy/1 + eval 完整跑完无 invalid |
| G1 | 跨对手族配对得分改善 ≥0.05 pts/round | vs S0，同种子同换边配对，4 对手族等权得分率（主选拔指标） |
| G2 | 配对增益 95% CI 下界 > 0 | 逐种子配对差（每种子=2 换边均值），bootstrap 95% CI |
| G3 | 最弱对手族回归 ≤0.10 | 逐对手族得分率 vs S0，最大降幅 ≤0.10 |
| G4 | house hard 无实质性退化 | vs S0 的 house hard 得分率，降幅 ≤0.05（预注册） |
| G5 | 独立留出评估增益方向一致 | final 种子池（与 screening/confirmation 不相交）+ 对手构成不变，增益方向与 confirmation 一致 |
| G6 | 完整比赛与导出一致性 | cmp/哈希：被评估程序 ≡ 导出 submission 的 program.json（P0 §C-8 验收程序） |

### 评估协议（规模按 GPT 预注册）
- **screening**: seeds 400–407（8 seeds × 2 换边 = 每对手 16 场）× 4 对手 × S0–S4(+S5) → 领先 2 个进 confirmation
- **confirmation**: seeds 410–441（32 seeds × 2 = 每对手 64 场）× 4 对手，top-2 vs S0
- **final（G5/G6）**: seeds 500–563（64 seeds，与训练期 seeds 8–39 / 100–131 完全不相交）× 4 对手
- 统计基础：种子、换边配对、对手分层（eval_ts.py 原生每种子双出生位）
- 成本：~0.4s CPU/round → screening 每变体 64 round ≈ 26s；confirmation 每变体 256 round ≈ 100s。预算充裕。
- 命令模板：
  ```
  budget.py run --label ev-s1 -- .venv/bin/python tools/eval_ts.py \
    --challenge sumo --program programs/sumo-t1.json \
    --policy home=submissions/r35_sumo_m1/policy.mlp.json \
    --policy face=submissions/r35_sumo_m1/policy.mlp.json \
    --policy push=submissions/r35_sumo_m1/policy.mlp.json \
    --policy find=submissions/r35_sumo_m1/policy.mlp.json \
    --opponent house:easy --opponent house:medium --opponent house:hard --opponent stand \
    --seeds 400-407 --out home/evals/s1-screen
  ```
  （S0 用 --submission submissions/r35_sumo_m1 等价替代 --program+--policy）
- 本地指标只称 `PROVISIONAL_COMPETITIVE_PROXY`，不称 player-board 预测器（GPT 约束）。

## 5. S5 兼容性四查（GPT 条件，先查后跑）

1. observation：medium 程序节点是否只用 61 维 stock obs（无额外 sense 依赖）
2. 动作节点：medium 的节点名与 M1 policy 绑定是否冲突（medium 用 seek/left/right/shove/back/find/home/home_left/home_right/recover — **无 home/face/push/find 中的 face/push**，policy 无处绑定 → 预计 S5 需重映射或取消）
3. policy 绑定：M1 trained move pin 能否挂到 medium 的 walk 节点
4. 模型输入：61 维兼容性（同源 stock obs 应兼容）

**预判**：medium 程序节点集与 M1 训练节点不重合，S5 大概率取消或需 T*→medium 节点映射实验（超出 P1 范围）。四查结果写入评审轮记录。

## 6. 提交合同映射（3 次额度，不平均分配）

1. **战术突破**：最佳 S*（过 G0–G6）+ M1 policy → 提交。验证战术层迁移。不重新提交无显著变化的 M1。
2. **联合优化**：首轮评级有解释价值后，P3 R0–R4 定向训练（每轮单一改变）+ 新 program。
3. **最终候选**：综合证据 + 新一轮独立验证的最强完整策略。

提交前关闭 P0 合同 §F-1（平台三规则：评级继承/最佳 vs 最新/稳定对局数）。

## 7. 停止条件与预算（Anti-Loop）

- screening 全部变体 G1 不达标 → 战术层无独立价值，转 P2/P3（训练路线），记录一次阻塞，不反复检查。
- 每变体只有 1 次 screening 机会（种子池冻结），不得换池重跑。
- 资源分配（GPT）：评估与源码审计 20% / 战术搜索 45% / 定向训练 25% / 最终验证 10%。
- 纪律沿录：预注册阈值看完结果不得改（K53）；训练期不跑 sim/eval；≤3 次提交唯一回执对账（K54）。

## 8. 交付物清单

- [ ] programs/sumo-t1.json … t4.json（+ 哈希登记）
- [ ] home/evals/s*-screen|confirm|final/summary.json（逐变体）
- [ ] G0–G6 门裁决表（每变体一行，PASS/FAIL + 数值）
- [ ] S5 四查记录
- [ ] 提交决策备忘录（第 1 次提交前）