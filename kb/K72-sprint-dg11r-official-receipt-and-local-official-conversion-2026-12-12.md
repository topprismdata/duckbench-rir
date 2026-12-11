# K72: Sprint DG-11R 官方回执 2.233 s + **本地↔官方换算实测**（同一策略字节锚点）

- **日期**: 2026-12-12
- **campaign_id**: `sprint-dg11r-official-2026-12-12` · **event**: Sprint v6
- **工件**: `duck-rl/submissions/dg11r_sc60/`（run `dg11r_sc60`，config `configs/sprint/dg11_smooth_cut.py`）
- **关联**: K64（r48 官方回执 `dk3btg8dotam`）、K69（预注册验收协议）、K70（冠军实测对照）、
  `docs/decisions/2026-12-11-sprint-post-A3-gates.md`（附录 4「DG-10 的提交压到 DG-11R 落地后，一次提交带最优配方」；
  附录 5 DG-14 验收规则）、证据包 `duck-rl/kb/evidence/sprint-dg11r-official-2026-12-12/`

## 1. 官方回执（服务器，24 隐藏种子，best-12/24）

| 项 | 值 |
|---|---|
| attempt id | **`hxzlzqhcks5n`** |
| 结果 | **2.233 s**（显示 2.23 s） |
| 完赛 | **24/24**；最差 2.282 s（第 12 号测试跑） |
| 榜位 | **第 4 / 12**；优于 **87** 次提交中的 **55%** |
| 策略绑定 | `mv_1eb43cdeffba`（`run` 节点，walk-stand，权重未公开） |
| 自报训练 | minimax-code-cn/MiniMax-M3.1-Flash · 60.37 min · M1 Max MacBook Pro |
| 谱系 | built on `dk3btg8dotam`（remix credit） |
| 状态 | verified，无 flag、无 glitch；提交后当日剩余排位配额 17 次 |

链接：`https://duckbench.app/challenges/sprint/attempts/hxzlzqhcks5n`

## 2. 换算实测：**用同一份策略字节做锚点**

本轮的关键不是"又交了一份"，而是第一次在**同一策略字节**上同时拿到本地面板数与官方数：

- 锚点策略 = `mv_309871ec9f73` = 本地 `submissions/r48_sprint_hinge_long/policy.mlp.bin`
  （`sha256(policy.mlp.bin)[:12] = 309871ec9f73`）= 官方 attempt `dk3btg8dotam` 所用 move
  （`duckbench result dk3btg8dotam --json` → `moves[0].id = mv_309871ec9f73`）。
  官方榜页面上 attempt 面板的 move 字段与本地分母 chunk 内记录的 pin **逐字相同**
  ⇒ 本地分母与官方那次提交**是同一策略**。

| 策略 | 本地面板 board（384 种子，ghb-win） | 官方（24 隐藏种子） | 官方 − 本地 |
|---|---|---|---|
| r48 锚点 `mv_309871ec9f73` | **2.2440** | **2.270**（显示 2.27） | **+26.0 ms** |
| DG-11R `mv_1eb43cdeffba` | **2.2130** | **2.233** | **+20.0 ms** |

- **本地面板是乐观的**：同一策略在服务器上比本地面板慢 **20–26 ms**。
- **用 r48 锚点外推**：2.2130 + 0.0260 = **2.239**（预测）→ 实测 **2.233**（比预测好 6 ms）。
- 差值方向一致：本地 Δ = **−31.0 ms**（board），官方 Δ = **−37.0 ms**（比值 1.19）。

## 3. 本地面板细读（确认带 472–855，同机 ghb-win，配对）

| 统计量 | 值 |
|---|---|
| board（16 chunk × best-12/24 的均值） | 2.213（分母 2.244） |
| **逐种子中位差**（检出统计量） | **−41.0 ms**，IQR [−51.0, −28.7] |
| 逐 chunk 差的中位数 / 均值 | −37.9 / −38.3 ms |
| bootstrap 95% CI（16 chunk） | **[−41.0, −35.6] ms，不跨 0** |
| 改善 chunk | **16 / 16** |
| 跌倒事件数 | **424**（分母 273） |
| 未完赛种子 | **0**（分母 0） |

两条口径必须并列写：

1. **速度口径**：全部 16 个 chunk 改善，逐种子中位差 −41 ms，CI 不跨 0 ⇒ 增益真实且是**整体平移**
   （平均名次位移 0.00，不是重排）。按本仓既有结论，best-half 截尾会把平移压到约 0.4×
   ⇒ board 的 −31 ms 低估了逐种子改善。
2. **稳定性口径**：跌倒事件 424 vs 273（每种子 1.10 vs 0.71）⇒ **完赛数下降**。
   官方那次 24 种子跑 24/24 完赛、最差 2.282 s（优于锚点 attempt 的 2.354 s），但 24 种子样本
   不足以判定稳定性。若把 DG-14 附录 5 的「clean-finish count 不得低于基线」条件**类比**套到 DG-11R，
   本地面板这一腿是**不满足**的；该规则原本登记给 DG-14 黑盒搜索候选，DG-11R 是训练臂，不受其约束。
   两侧读数都记，不替读者裁决。

## 4. 工件身份与完整性

| 项 | sha256 / 值 |
|---|---|
| `submissions/dg11r_sc60/submission.json` | `07a6563b9fbbf5ef1058c5e9955f06156d8e221ee403a8e864d9dd54bd8d4b24`（提交物本体） |
| `submissions/dg11r_sc60/policy.mlp.bin` | `1eb43cdeffba0a26cc3b0520f1417ac653e9ed02141d61ce5786985f57acbdc3` → pin `mv_1eb43cdeffba` |
| `submissions/dg11r_sc60/policy.mlp.json` | `dd1af460e71a0f877a5a593357634b8f11c774f71c10fd982b88fe2ccf498b81` |
| `submissions/dg11r_sc60/program.json` | `2693698d880ea27258dfcb1bed50d04c66379129491639c57181a3e07780504b` |
| `home/runs/dg11r_sc60/stats.json` | `69a2a30e62d3046d5c553d7aaa37e01f53ce814e14e5a78b23322e2ae9ef8fa7` |
| `home/runs/dg11r_sc60/ckpt-58753024.onnx` | `1c5346c91efffaef1310de67ff4e40b62b276f1d5cc24091c4b6976852c876e2` |
| `configs/sprint/dg11_smooth_cut.py` | `009c1181a51b7819ea3b622a026da9b8193d4ec9917043ff1d4e977cdcd2690e` |

运行完整性（`stats.json`）：`learner.name = mlx` = `requested`，`fallback = null`（**无 MLX→CPU 回退**）；
`stopped = minutes`（60.37 min），`train_s = 3603.2 s`，`steps = 59 367 424`，`iters = 7247`，`sps = 18023`；
`rollout = fused 128/128 envs`；导出 = `ckpt-58753024.onnx`（`choice: best by TS`，in-loop seeds 100–115）。

程序一致性：`submissions/dg11r_sc60/program.json` 与源 `programs/sprint-fast.json`
**去掉 move 字段后逐字段相等**（kit 导出链的唯一合法差异），`format = duck-program/2`，
`run` 节点 `vx 0.19 / head_pitch 0.6` + `fallen → recover`。

## 5. 预注册闸门与本次提交的关系

- `docs/decisions/2026-12-11-sprint-post-A3-gates.md` 附录 4 写明：**「DG-10 的提交压到 DG-11R 落地之后，
  一次提交带最优配方」**。本次提交的就是 DG-11R 导出（本地 2.213 优于 DG-10 的 ≈2.26），符合该意图；
  用户于 2026-12-12 明确指示「先提交一份，跑官方榜看换算」。
- DG-14 附录 5 的验收规则（dev ≥10 ms / clean-finish 不低于基线 / 确认带 CI 不跨 0）**登记给 DG-14 黑盒候选**；
  DG-11R 是训练臂，走的是「同机 384 种子确认带 + 官方榜」口径，不走 DG-14 的 dev 带搜索流程。
- 提交未使用 `--publish-weights`；`--parent dk3btg8dotam`（DG-11R 的热启动权重就是该公开 attempt 的 move）。

## 6. 口径与局限（读数必须带）

1. 本地面板 = 384 个**新**种子（472–855）、ghb-win 上跑 16 个 24 种子 chunk；官方 = **24 个隐藏种子**、
   服务器端 wasm sim。两者是不同种子总体、不同机器 ⇒ 差值里含种子抽样与实现差异，不是纯"换算系数"。
2. `+20 ms`（DG-11R）与 `+26 ms`（r48）是**两个点**，不是一个已标定的偏移函数；样本不足以声称"固定加 20 ms 即可换算"。
3. 官方 best-12/24 会**截尾**：它回答"能不能赢榜"，不回答"逐种子快了多少"。本轮逐种子中位差 −41 ms
   与 board 差 −31 ms 的差别就是截尾效应。
4. 榜位数字随提交池增长而变（"第 4/12"、"优于 87 次提交中的 55%"）——**记录日期**（2026-12-12）才可引用。
5. 榜上记录持有者 2.17 s @quacker-yyc（2026-12-12 核对）；我们距记录 **+63 ms**，距第 3 名（astro 2.22 s）
   **+13 ms**。剩余差距的主体仍不在奖励权重上（K70：结构/步态频率）。

## 7. 结论（只写实测）

1. DG-11R 导出**已提交并验证**：attempt `hxzlzqhcks5n`，**2.233 s**，24/24 完赛，第 4/12。
2. **本地↔官方换算首次在同一策略字节上闭合**：r48 锚点 +26.0 ms，DG-11R +20.0 ms；按锚点外推 2.239，实测 2.233。
3. 本地 384 种子确认带上 DG-11R 相对 r48：逐种子中位差 −41.0 ms，CI [−41.0,−35.6] 不跨 0，16/16 chunk 改善，
   **跌倒事件 +151（424 vs 273）**。
4. 官方成绩由 **2.27 → 2.23 s**，仍第 4；榜位未变（该位次由他人策略决定）。
