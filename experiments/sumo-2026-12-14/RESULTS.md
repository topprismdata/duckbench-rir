# Sumo 零训练探索（2026-12-14 夜）— 结果与提交建议

## 家底
- 榜位：@topprism v6 **1433 第 8**（188–122–16，58% 胜率），前五 1522–1801，hard yardstick 1438
- 本地：无 sumo 训练臂副本；本 worktree runs=0 但知识库登记过 hard-40min(1404→rank8) 与 M1(1391→rank8/8) 两次训练（更正：非"从未训过"）
- kit 起点：`programs/sumo-roles.json`（dead-reckons 中心、感知对手、向外推；训练节点 home/face/push/find）

## 基线（逐档，选择/确认分离）
| 对手 | 8-31（选择） | 40-63（留出） | 8-63（合并 112 轮） |
|---|---|---|---|
| house:easy | 41W 3L 4D（43 pts） | — | 85W 11L 1D |
| house:medium | 34W 4L 1D（34.5） | — | 75W 14L 2D（76） |
| **house:hard** | **12W 23L 1D（12.5）** | **13W 22L 1D（13.5）** | **28W 54L 3D（29.5，26.3%）** |

## 关键教训：probe 的 medium 面板完全不能代理 hard
`home/log-roller@1` 在 medium 面板 probe 读 0.865（stock 0.813），打 hard 只有 **4/48**（stock 12/48）。sumo 的面板效应比 wobbly 更极端——一切候选必须在 hard 直接排序。

## 四节点 × 四 move 打 hard（8-31 选择面板，48 轮）
| 节点 | log-roller@1 | **steps-starter@1** | base-spin-fast@2 | base-crouch@2 |
|---|---|---|---|---|
| home | 4 | 8 | 5 | 3 |
| **face** | 12 | **22（26 pts）** | 16 | 14 |
| push | 11 | 11 | 14 | 10 |
| find | 12（=stock，节点极少进入） | 12 | 12 | 12 |
（stock 基线：12 pts）

## 赢家与确认
**`face ← steps-starter@1`**（其余节点保持 stock）：
| 面板 | stock | face-steps | 差 |
|---|---|---|---|
| 8-31（选择） | 12.5 | 26 | +13.5 |
| 40-63（**留出**） | 13.5 | 15.5 | +2（同向，幅度缩） |
| **8-63（合并 112）** | **29.5（26.3%）** | **41（36.6%）** | **+11.5 pts ≈ +10.3pp** |
- 确定性复核：8-31 重跑 22-18-8 完全一致
- 组合全部更差：face-steps+push-spin 25、face-steps+push-steps 35、四节点全 steps 30（p-all-steps 是 push/find 拖累）
- 代价：medium 76→69（−7）、easy 86→81（−5）——但榜面前五全部远强于 hard bot，hard 是真门槛

## 提交决策
- duel 提交是 **entry 替换制**（提交即替换 v6 1433 的进榜位）——不可逆、每日限次
- 证据等级：选择面板强(+) + 留出同向(小幅+) + 合并 +10.3pp + 确定性；**未在本地面向强榜敌验证**（无法下载他人鸭子作对手）
- 风险：v6 的 188–122–16 是长期积累的榜位；替换后以新 entry 起步，rating 从 provisional 重算（**已发生：v7 provisional**）
- 建议：**提交 face-steps 版本**。理由：(a) 对 hard 的 +10pp 是唯一可得的零训练增益；(b) 现 v6 虽有 1433，但其对 hard 水平只有约 26%——榜上评分啃的是"能赢比 hard 强的对手"，face-steps 在该方向上唯一显示正向；(c) 接受 medium/easy 微降，因为评分对手不在此档

## 产物
`experiments/sumo-2026-12-14/`：p-face-steps-starter@1.json（赢家）、16 个节点×move 变体、组合变体。
命令：`duckbench simulate sumo <prog> --opponent house:hard --seeds 8-63 --brief`

## 结果（追记 12:5xZ）— 提交已执行，推理前提错误
**执行**：p-face-steps-starter@1 已提交，v6（1433）→ v7（provisional）。见 CORRECTIONS C9。
**前提更正**：本节"评分对手远强于 hard"**错误**。v6 榜上 57.7% 胜率 vs 对 hard 仅 26.3% ⇒ 榜面实际对手**弱于** hard；medium/easy 的 −7/−5 侵蚀的正是维持 1433 的赢面。hard-only 代理不能论证榜面收益。
**纪律**：今日不再提交；监控 v7 provisional 收敛；恢复 v6 无路径。

## 基线口径核对（12:5xZ，评审指出后重算）
kit 记录（README + get-challenge）：untrained sumo-roles **0.84 vs medium、0.42 vs hard**（8-39×2，pts/round）。
本地复现（同一 0.3.87 / kit 1.31.2 dev 树）：
| 装配 | medium | hard |
|---|---|---|
| kit 官方起点 `duckbench start sumo --move base-crouch@2`（4 节点全绑） | **42W 7L 1D = 0.850 ✓** | 4W 37L 2D = **0.078 ✗**（kit 记 0.42） |
| 库 move 未绑的纯 stock 程序 | 42W 7L 1D (0.850) hard 15W 32L 1D (0.323) | — |
- **medium 精确复现** → 绑定/程序/单位都正确，排除"库 move 没绑"假说
- **hard 面本地读数系统性低于 kit 记录（0.078–0.323 vs 0.42）**，同一 CLI 版本 ⇒ hard bot 的实现或种子统计口径与文档不一致
- **纪律**：sumo 的 hard 面板**只能作相对比较**（同一次本地环境内 A vs B），绝对数不可与 kit 文档对齐；跨环境迁移性存疑（这与 v7 的 1–5 实测一致：本地 hard 增益未迁移）

## 基线口径核对 —— 更正（12:5xZ 二版，评审指错后）
上节配对错误：拿 base-crouch 本地(0.116) 对 stock kit(0.42)。正确同装配配对：
| 装配 | 本地 hard 8-39 | kit hard | 比值 |
|---|---|---|---|
| **stock**（4 节点 stock walk） | **0.323** (15W 32L 1D) | **0.42** | **0.77×** |
| base-crouch@2（4 节点全绑） | 0.116 (4W 37L 2D) | 0.32 | 0.36× |
| medium（两装配） | 0.850 | 0.84 | 1.01× ✓ |
- stock 配对只差 23%，medium 精确吻合 ⇒ “hard bot 版本不同”的强结论**撤回**；更可能是本地 hard bot 对特定策略（尤其非 stock move）更严苛，或 kit 文档值在别的子版本/种子上取
- **保留的可靠结论**：base-crouch 本地远差于 kit 记录 ⇒ 库 move 在 hard 面前**不可跨环境相信**；本地 hard 只做同环境相对比较

## 关于 face-steps 的 +10.3pp —— 更正过度贬损
上节说它“是失真相对信号”**是过度更正**：face-steps vs stock 是在**同一本地 hard bot、同一种子集**上测的，**相对增益本身是内部有效的**。
真正的错误定位在**迁移假设**：把“本地 hard 面板 +10.3pp”当成“榜面 rating 会涨”。v7 实测（1–5, 1–5）证明迁移不成立——榜面面对的对手弱于 hard，而该改动在 medium/easy 上是负向（−7/−5）。
即：**相对测量有效，跨分布迁移失败**。这是与 wobbly 稍不同的失败模式（wobbly 是面板内 winner's curse；sumo 是跨分布迁移）。

## 已证伪方向：下载榜面对手作训练目标（12:6xZ）
评审提出 `result <entry_id> --duckscript` 可取"public"鸭子脚本、用真实弱对手（scrooge 1130 / superdimka 1031 / romashio 1218）训练。
**实测证伪**（三条 entry，含我方自己的）：
```
duckbench: mnwkkjfyq80p is a sumo entry: its duckscript is never shown, not even to you (it is on your machine)
```
- `--duckscript` 的 "a public one" **只适用于竞速挑战**；**duel 挑战（sumo/wobbly/egg-run/seesaw/cliff/mama's brood）的鸭子脚本永不公开**
- 因此"训练 vs 真实榜面对手"在此挑战**结构上不可行**；house bots 是唯一可用的本地对手
- 这也解释了为何历史两次 house-bot 训练都未迁移：**榜面分布无法在本地复现**
- 结论强化：sumo 任何 entry 替换只能靠用户签署 + 榜面实测反馈迭代，不能靠本地验证

## 另：本地 runs=0 ≠ 从未训练
知识库 `OBS:sumo:hard-40min-*` / `CLM:sumo:m1-local-vs-baseline` 证明 sumo 在先前会话训过（v6 大概率来自 hard-40min 臂）。
我先前"这线基本没训过"的说法错误，已更正。C9 的"第二层错误"（house-bot 增益不迁移）**是已登记的历史教训**，非新发现。

## v7 观察（2026-12-15，又看了 12 场已出结果的对局）
- rating **1361 → 1326**（entry 15 rated matches，margin ±80，非 provisional）
- 记录 **6–9–0**；`result` 明细只列 12/15 场（3 胜未列出，对手未知）：
  - 已列 9 败全部对榜面 rank 3–7（emillio 0–6/2–4/1–5、deepsolution 0–6/1–5/1½–4½、lenant 0–6、shpq 1–5、motherducker 1–5）；
    **未见对 rank 1–2（rosclaw、quacker-yyc）的对局**
  - 已列 3 胜全部对最弱两位（romashio 6–0×2、superdimka 3½–2½）；另 3 胜对手未在明细中，不能推定为"只赢最弱两位"
- 败因高度一致：**"further from the centre at the time-out"**（已列 9 败里 8 败；另 1 败为 red zone 被擒）→
  **假设（未验证）**：v7 的 `face←steps` 改动牺牲了 20s 终局控心位置
- 结论：**C9 的代价是 ~107 分**（1433 → 1326），且与 v6 的差距不是波动（margin ±80）；v7 版型仍在榜（entry 替换制无回滚路径）
