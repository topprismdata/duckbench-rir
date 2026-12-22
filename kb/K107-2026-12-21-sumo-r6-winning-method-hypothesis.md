# K107 · Sumo R6 获胜方法假设：机制钉死 + 可行域收敛（2026-12-21）

> 来源：`kb/K76-sumo-opponent-blind-camper-archetype-2026-12-16.md`（机制主证据，MEASURED）、
> `kb/K106-2026-12-20-sumo-r5-offline-diagnostics.md`（轨迹统计 §5）、
> `duck-rl/submissions/sumo-ba60/program.json`（基线程序，push 入边 = 2）、
> `duck-rl/candidates/cand-t3/program.json`（晚段 push 候选，push 入边 = 4）、
> `experiments/sumo-2026-12-20/panel_runs/selection/runs/camper/*`（DUCKTRJ2 轨迹，零模拟可复核）。
> 边界：零训练、零模拟、零提交；不改冻结裁决；本假设是**新预注册的输入**，不是结论。

## 0. 结论（三句话）

1. **获胜方法确实未找到**：ba60 对中心 camper 的败因链已在 K76 §2 代码级钉死——`outward` 门在 camper
   锚定相恒假 ⇒ push 无入边 ⇒ 只剩 home 以 vx 0.19 挤压、touching 7–13 s 无节点切换 ⇒ 僵持到超时按
   距离判负。这是「**锚定相不触发**」，不是「推而不转化」。
2. **程序层微调已穷尽**：K76 §3 的 prog1–prog5 + pu1 六条程序/奖励臂**全部证伪**（camper 面板 0.596–0.736，
   无一实质超过 ba60 0.732）。R6 不得再以「改 outward 门 / 加 push 边 / 调 home.vx」作为主假设。
3. **可行域收敛到两层**（K76 §1 从 obs 架构事实推出）：① **接触分布层**——训练场放入 camper，改变接触
   物理分布（静锚 vs 移动靶）；② **奖励层**——用 priv 距离整形，策略经自机位置间接学。程序层（路由/feed）
   对 camper 已无未证伪杠杆。

## 1. 机制钉死（代码级证据，非推断）

### 1.1 `outward` 门化简

```
outward = od > cd + 0.03 and (cd < 0.08 or abs(wrap(ob - cb - 3.1416)) < 3.2)
```

第二括号**恒真**：`wrap` 值域 ±π，`abs(wrap(·)) ≤ π ≈ 3.1416 < 3.2`，故 `(cd<0.08 or …) ≡ true`。
本意「对手在本机远侧才推」的子句是**死代码**。⇒ `outward ≡ od > cd + 0.03`。
其中 `cd = hypot(cx-wx, cy-wy)`、`od = hypot(ox-cx, oy-cy)`，`(cx,cy)` 是由初始 heading 航位推算的
参考点（`0.25·[cos h0, sin h0]`），**不是环心**；`od/cd` 都是「到该参考点」的距离。

### 1.2 push 入边计数（本次实测对比）

| 程序 | push 入边数 | 入边条件 |
|---|---:|---|
| **ba60**（基线，K76 主体） | **2** | home、face 各一条，**都要求 outward** |
| **cand-t3**（晚段候选） | **4** | 新增 `t≥15 and lag<-0.10 and …`（home/face 各一条），`lag = od-cd`，**绕过 outward** |

ba60 的 `program.json` 无 `lag` 变量、无 `t>=15` 边（grep 零命中）。**晚段 push 是 T3 的增量**，从未 screen。

### 1.3 锚定相败因链（K76 §2 原文要点）

- 前 ~8 s camper 尚在走位，`outward` 瞬时为真 → push 会进（seed 8 轨迹 0.9/2.2/4.8/7.8 s 四次，多为
  touching=True），但**靶是移动中的 camper，不转化**。
- camper 锚定中心（t≳8，hold 有 max_time 会短暂离开再回）后 `od≈0.02–0.04 < cd` ⇒ **outward 恒假** ⇒
  **锚定相无 push 入边**。只剩 home 挤压，僵持到超时判负。
- ba60 26 败局分解（run.json 逐局 end 理由，权威口径）= 17 超时（末节点 home 12 / face 2 / spin_l 2 /
  spin_r 1）+ 6 掉台 + 2 red_zone + 1 down。**超时占 65%**，与「僵持到超时」一致。

### 1.4 与 K106 §5 轨迹统计的衔接（R1 臂）

K106 §5：R1 push 节点秒数 6.07 s（CTRL 3.30 s，Δ+2.76）、末帧离中心 0.096 m（CTRL 0.218 m）、末帧
Δd 从 −0.14 变为 +0.007。**读法**：R1 更多时间泡在 push、更靠中心，但胜轮反而 50→26。这与「push 在
走位相触发但不转化、锚定相不触发」相容——R1 把时间花在无效的 push/home 循环里，没有产生把 camper
顶出去的净位移。**K106 明示这不构成因果证明**，OPEN-01（push 有效前进条件）仍需新预注册。

## 2. 程序层证伪清单（R6 不再投入的方向）

| 变体 | 机制 | camper pts | 判定 |
|---|---|---:|---|
| prog1 | 去掉 outward 门（随时 push） | 0.596 | 否决（乱推致摔） |
| prog2 | 晚段 push（t<19 + outward or cd<ring−0.15） | 0.679 | 否决 |
| prog3 | face→home 死区 0.12→0.09 | 0.705 | 否决 |
| prog4 | 抢中心冲刺 | 0.630 | 否决（camper 恶化） |
| prog5 | 相持节奏破拆（home 后撤） | 0.732 | null（逐项同 ba60） |
| pu1 | w_up 0.2 + w_push 4.0（20min --init） | 0.736 | 否决（三腿全挂） |

教训（K76 §3）：**20 分钟 --init 臂在此任务不产生增益**；程序微调在 0.70–0.73 pts 上波动，达不到实质改善。

## 3. R6 候选机制（按 K76 §1 可行域排序）

> obs 不含对手（61 维 = 48 自机 lab + 13 command 槽）是架构事实 ⇒「训练策略直接反 camper」不可行。
> 可行域只有下面三层；程序层已证伪，故 R6 主赌注在 ①②。

| # | 层 | 机制 | 与已证伪臂的区别 | 风险 |
|---|---|---|---|---|
| ① | **接触分布层** | 训练场注入 camper 型对手（静锚 + 移动靶混合），改变接触物理分布，让策略在「顶不动静锚」的接触中学出有效前进 | prog1–5 都是**推理期**改程序；这是**训练期**改接触分布，正交 | 需要 duel_env 支持对手注入；camper 行为需参数化 |
| ② | **奖励层** | 用 priv（双方离中心距离）做距离整形奖励，策略经自机位置间接学「把对手顶远 / 自己守中」 | pu1 是加 w_push 权重（动作层）；这是改**奖励信号**（目标层），正交 | 奖励整形易被 hack；需防「守中不推」的退化解 |
| ③ | 程序层（仅存一条） | screen **T3 晚段 push 边**（`t≥15 and lag<-0.10`，绕过 outward）是否真能破锚定相 | T3 从未 screen；是唯一未证伪的程序增量 | K76 已证伪 6 条程序臂，先验低；但 T3 绕 outward 的机制与 prog1/2 不同 |

**R6 主假设**：① 接触分布层训练（camper 注入）为主，② 奖励层距离整形为辅；③ T3 晚段 push 边作为
低成本先行 screen（一次 20 min 臂即可判死活），但不作为主赌注。

## 4. 预注册前置（评审硬要求，未做不得开预注册）

1. **DUCKTRJ2 轨迹零模拟统计**（`r5_offline_diagnostics.py` 的 `load_traj`/`traj_stats` 已可复用）：
   对 camper 面板逐轮统计 push 节点**进入次数 / 时长 / 进入时 outward 取值**，把机制从「代码级推断」
   升级为「轨迹级实测」，钉死「锚定相不触发」vs「走位相不转化」的占比。
2. **新机制假设 + 新预注册 + 新授权**（K106 §8）：不得以 4 hp 差距重开；FINAL 保持 UNOPENED；训练 HOLD。

## 5. 对既有结论的影响

- K76/K104/K106 裁决全部不变（NOT_EVALUABLE、无入选、无提交、FINAL UNOPENED、训练 HOLD）。
- 新增信息：ba60 push 入边 = 2、T3 = 4 的实测对比；R6 可行域收敛到接触分布层 + 奖励层。
- 本假设是**待评审输入**，不是已验证结论；①②③ 的相对优先级需经新预注册实验裁决。

## 6. 勘误记录（2026-12-21，validate.py 捕获）

- 首次注册 `HYP:sumo:r6-contact-distribution-2026-12-21 → ART:K76-…-2026-12-16` 时漏了实体 ID 的
  `.md` 后缀（库内 K76 实体 ID 为 `ART:K76-sumo-opponent-blind-camper-archetype-2026-12-16.md`），
  validate.py 报 `relation to unknown`（errors 14→15）。已改为带后缀 ID，errors 回到基线 14。
- 教训：向 knowledge.jsonl 追加关系前，必须从库内 grep 目标实体的**逐字节 ID**，不得凭文档名推断。