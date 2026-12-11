# K72: Sprint DG-11R 官方回执 2.233 s + **本地↔官方换算实测**（同一策略字节锚点）

- **日期**: 2026-12-12
- **campaign_id**: `sprint-dg11r-official-2026-12-12` · **event**: Sprint v6
- **工件**: `duck-rl/submissions/dg11r_sc60/`（run `dg11r_sc60`，config `configs/sprint/dg11_smooth_cut.py`）
- **关联**: K64（r48 官方回执 `dk3btg8dotam`）、K69（预注册验收协议与面板基线）、K70（冠军实测对照）、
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
  官方 attempt 页上的 move 字段与本地分母 chunk 内记录的 pin **逐字相同**
  ⇒ 本地分母与官方那次提交**是同一策略**。

| 策略 | 本地面板（官方同形：16 panel × best-12/24 的均值） | 官方（24 隐藏种子 best-12/24） | 官方 − 本地 |
|---|---|---|---|
| r48 锚点 `mv_309871ec9f73` | **2.2701** | **2.270** | **−0.1 ms** |
| DG-11R `mv_1eb43cdeffba` | **2.2318** | **2.233** | **+1.2 ms** |

- **本地 384 种子面板对官方分数没有可测偏差**（两个点分别是 −0.1 ms 与 +1.2 ms）。
  一个 24 种子面板自身的抽样 sd ≈ **4.7 ms**（K69 基线 `panel_best12_sd`），
  所以这两个 offset 都在噪声内 —— 正确的说法是"**没有检出偏差**"，不是"偏移恰为零"。
- **用 r48 锚点外推**：2.2318 + (−0.0001) = **2.2317**（预测）→ 实测 **2.233**，误差 **1.3 ms**。
- 差值方向一致：本地 per-panel Δ = **−38.3 ms**，官方 Δ = **−37.0 ms**（差 1.3 ms）。

## 2.1 更正记录：本条最初写成"本地偏乐观 20–26 ms"，那是**统计量选错**

- 最初用的是战役比较器 `panelcmp.py` 打印的 "board"，它的 `board()` 是
  **384 个种子合并后取最快 12 个的均值**（pooled best-12-of-384）：r48 **2.2437**、DG-11R **2.2134**。
  这**不是官方指标**（官方 = 24 个种子里最快 12 个的均值），也不是它的无偏估计：
  它在 384 个种子里挑 12 个 ⇒ 读数偏快，且把整体平移压到 0.78×（pooled Δ = −30.3 ms，
  而官方同形的 per-panel Δ = −38.3 ms）。用它做换算 ⇒ 虚假的 "+26 ms / +20 ms 乐观"。
- **两条对照排除其它解释**（同策略、同世界 `sha256:7b6d847d…`、同 CLI）：
  1. **机器不是原因**：Mac 与 ghb-win 对 seeds 472–495 的 r48 **逐种子逐位一致**
     （两边 panel 分数都是 2.271；seed 472 = 2.292、473 = 2.274、474 = 2.327 …）。
  2. **种子池不是原因**：r48 在**另一个种子池**（K69 的 72–455，Mac 上用官方 CLI 跑的 16 个 panel）
     板分 = **2.2707**，与 472–855 的 **2.2701** 相差 0.6 ms。
  ⇒ 差异只来自统计量本身。
- 影响范围：per-panel 差、bootstrap CI、逐种子中位差、名次位移**都不受影响**（它们本来就在 per-chunk 上算）；
  受影响的只有**绝对板分数**与任何拿它做换算/基线的读数（包括战役附录 4 里写的 "best-12 mean 2.2437 s"）。
- 证据包 `tools/boardstats.py` 现在同时打印两种统计量并标明哪支能用于换算；
  `boardstats_output.txt` 是其实测输出。

## 3. 本地面板细读（确认带 472–855，同机 ghb-win，配对）

| 统计量 | 值 |
|---|---|
| shaped 板分（官方同形） | **2.2318**（分母 2.2701） |
| per-panel 差（均值 / 中位） | **−38.3 / −37.9 ms** |
| bootstrap 95% CI（16 panel） | **[−41.0, −35.6] ms，不跨 0** |
| 改善 panel | **16 / 16** |
| 配对逐种子中位差（均值 / IQR） | **−41.0 ms**（−40.2；IQR [−51.0, −28.7]），逐种子更快 **376/384** |
| 跌倒事件数 | **424**（分母 273） |
| 未完赛种子 | **0**（分母 0） |

两条口径必须并列写：

1. **速度口径**：16/16 panel 改善，逐种子中位差 −41.0 ms，CI 不跨 0 ⇒ 增益真实且是**整体平移**
   （平均名次位移 0.00，不是重排）。官方实测 Δ −37.0 ms 与本地面板 −38.3 ms 一致。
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
| 证据包 `tools/boardstats.py` | `4293139a9ef8f635…`（统计量明确的比较器，见 §2.1） |

运行完整性（`stats.json`）：`learner.name = mlx` = `requested`，`fallback = null`（**无 MLX→CPU 回退**）；
`stopped = minutes`（60.37 min），`train_s = 3603.2 s`，`steps = 59 367 424`，`iters = 7247`，`sps = 18023`；
`rollout = fused 128/128 envs`；导出 = `ckpt-58753024.onnx`（`choice: best by TS`，in-loop seeds 100–115）。

程序一致性：`submissions/dg11r_sc60/program.json` 与源 `programs/sprint-fast.json`
**去掉 move 字段后逐字段相等**（kit 导出链的唯一合法差异），`format = duck-program/2`，
`run` 节点 `vx 0.19 / head_pitch 0.6` + `fallen → recover`。

## 5. 预注册闸门与本次提交的关系

- `docs/decisions/2026-12-11-sprint-post-A3-gates.md` 附录 4 写明：**「DG-10 的提交压到 DG-11R 落地之后，
  一次提交带最优配方」**。本次提交的就是 DG-11R 导出（本地 shaped 2.2318 优于 DG-10 的 ≈2.26），符合该意图；
  用户于 2026-12-12 明确指示「先提交一份，跑官方榜看换算」。
- DG-14 附录 5 的验收规则（dev ≥10 ms / clean-finish 不低于基线 / 确认带 CI 不跨 0）**登记给 DG-14 黑盒候选**；
  DG-11R 是训练臂，走的是「同机 384 种子确认带 + 官方榜」口径，不走 DG-14 的 dev 带搜索流程。
- 提交未使用 `--publish-weights`；`--parent dk3btg8dotam`（DG-11R 的热启动权重就是该公开 attempt 的 move）。

## 6. 口径与局限（读数必须带）

1. 本地面板 = 384 个**新**种子（472–855）、ghb-win 上跑 16 个 24 种子 panel；官方 = **24 个隐藏种子**、
   服务器端 wasm sim。两者是不同种子总体、不同机器 ⇒ 差值里含种子抽样与实现差异。
2. 本轮换算只有**两个点**（−0.1 ms 与 +1.2 ms），且官方分数本身是一个 24 种子 panel（抽样 sd ≈ 4.7 ms）
   ⇒ 结论是"**没有检出偏差**"，**不是**"已标定的换算系数"。下一个工件仍须同机同带重测。
3. 官方 best-12/24 会**截尾**：它回答"能不能赢榜"，不回答"逐种子快了多少"。本轮逐种子中位差 −41.0 ms
   与 per-panel 差 −38.3 ms 的差别即截尾效应；**部分平移会被压得更狠**
   （注入 +30 ms 到每 panel 的 12/24 个种子 ⇒ shaped 板分只 +10.0 ms ≈ 0.33×；24/24 全体注入则 +30.0 ms 不压缩）。
4. 榜位数字随提交池增长而变（"第 4/12"、"优于 87 次提交中的 55%"）——**记录日期**（2026-12-12）才可引用。
5. 榜上记录持有者 2.17 s @quacker-yyc（2026-12-12 核对）；我们距记录 **+63 ms**，距第 3 名（astro 2.22 s）
   **+13 ms**。剩余差距的主体仍不在奖励权重上（K70：结构/步态频率）。
6. **未决**：K69 附录里以 pooled 统计登记的验收口径（MDE、"best-12 截尾增益 16.2 ms"、
   "best-12-of-24 把部分平移压到 0.4×"）需要按 shaped 统计复核后另行追记；本条不替 K69 改写。

## 7. 结论（只写实测）

1. DG-11R 导出**已提交并验证**：attempt `hxzlzqhcks5n`，**2.233 s**，24/24 完赛，第 4/12。
2. **本地↔官方换算首次在同一策略字节上闭合**：r48 锚点 −0.1 ms，DG-11R +1.2 ms；
   按锚点外推 2.2317，实测 2.233（误差 1.3 ms）⇒ **本地面板没有可测的系统偏差**。
3. 本地 384 种子确认带上 DG-11R 相对 r48：逐种子中位差 −41.0 ms，CI [−41.0,−35.6] 不跨 0，16/16 panel 改善，
   **跌倒事件 +151（424 vs 273）**。
4. 官方成绩由 **2.27 → 2.23 s**，仍第 4；榜位未变（该位次由他人策略决定）。
5. **更正**：本条初稿写的"本地偏乐观 20–26 ms"作废，原因是比较器取了 pooled 统计（§2.1）；
   受影响的只有绝对板分数与基于它的换算读数，per-panel 差/CI/逐种子统计不受影响。
