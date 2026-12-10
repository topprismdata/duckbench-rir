# K60 — H-R2 资产盘点：P0（既有真实跌倒轨迹）/ P1（可自然重放的跌倒策略）

日期：2026-12-10 · 性质：**只读盘点**（未训练、未提交、未消耗 episode、未改任何资产）
· 上游：K59 §6（咨询 R2 的 (c) 取证路径 / (d) 判据）· 证据包
`duck-rl/kb/evidence/e09-h-r2-asset-inventory-2026-12-10/`

## 0. 范围与方法

按 R2 的 (c) 路径优先序盘：**P0 既有历史真实跌倒轨迹**（可重新计分的原始数据优先于汇总日志）
→ **P1 历史 checkpoint 自然重放**。

盘点对象：本仓 git 跟踪件 + 主检出 `~/1-Projects/duckbench-rir/duck-rl` 的 gitignored 资产库
（`home/evals`、`home/runs`、`submissions/`）。

方法：逐库检索跌倒记录，键名用**真实键**（`fall` / `n_fall` / `falls` / `falls[]`，
**不是** `fell`——第一遍用错键会得到"零跌倒"的假象），并对每一类记录检查**是否含逐步
（per-transition）行**：这是"可被 `tools/e09_reward_probe.py` 重新计分"的唯一判据。

## 1. 结论先说

1. **P0 不存在可重新计分的 Sprint 跌倒轨迹**：全仓（含主检出）**没有任何 Sprint 逐步轨迹文件**
   ⇒ P0 侧无任何可重算奖励的记录。
2. **P0 只有 1 条被认证的真实跌倒**（A1 种子 30），但它是 **finish 区 DNF**
   （t=1.96 s / 3.589 m / `finished=false`；分区轴 start 0–1 m / accel 1–2 m / cruise 2–3.5 m /
   finish 3.5–4.5 m，cruise 的 `t_at`=1.92 s，而 `finish.t_at`=NaN（4.5 m 从未到达）⇒ 跌倒越过
   3.5 m 边界落在 **finish 区**）⇒ **按冻结 plan 的配对规则不得进入 H-R2 排序配对**
   （无有效完赛时间；且"不得用任意惩罚时间填补"）。
3. ⇒ **H-R2 打不开 P0 这扇门**，只能靠 **P1 自然重放**（消耗 episode ⇒ 需显式授权）。
4. **步态资产充足**：主检出的 `submissions/` 有 **229** 个导出目录，整条 sprint 链都带
   `policy.mlp.json` ⇒ 探针可直接重放，**无需导出步骤**。

## 2. P0 逐项清单

| 资产 | 位置 | 内容 | 逐步行 | 可重新计分 | 对 H-R2 的可用性 |
|---|---|---|---|---|---|
| 认证 eval 包（A1 / B1，seeds 8–39） | 主检出 `home/evals/t1-{a1,b1}/m0.json` | 每 seed：`splits`/`speeds`/`stall`/`falls[]`/`atlim`/`copper`/`mech`/`bob` | ❌ 每 episode 聚合 | ❌ | **A1 seed 30：1 次真实跌倒**（`{"t":1.96,"dist":3.589,"x":3.551}`，`finished=false`）⇒ **finish 区 DNF**，**不可入 H-R2 配对**；B1 **0 次**跌倒（另有 4 个种子 `t_not_upright_s ≤ 0.004 s` 的微趔趄，非跌倒） |
| 训练日志 | 主检出 `home/runs/<run>/dare_log.jsonl` | 每 iteration：`fall` 标志、`n_fall`、`n_finish`、`ep_return`、`reward_step`、`terms` | ❌ | ❌ | 提供**自然跌倒率先验**（§3）；不足以算奖励排序 |
| E09 screen 证据 | 仓内 `kb/evidence/e09-launch-timing-2026-12-10/` | 8 调度 × 8 seed = **64/64 跌倒**（0.18–0.86 s，**起步区**） | ❌ 每 seed 摘要 | ❌ | 真实跌倒，但由"先杀死步态"的干预产生 ⇒ 不可用于起步保守的奖励归因；且仅摘要级 |
| 逐步轨迹文件 | 仓内 `r22/` | 仅 `hfast50_rep{1,2}.json`（Hurdles）、`saucer_trace.jsonl`、`wheel_trace.jsonl` | — | — | **无任何 Sprint 逐步轨迹** |

## 3. P1 候选（可自然重放的跌倒策略）

主检出 `submissions/` 共 229 个导出目录，**整条 sprint 链都带导出的 `policy.mlp.json`**
（r19→r39）⇒ 探针可直接重放，**不需要**从 `ckpt.pt` 重新导出。

跌倒率先验（来自各自 `dare_log.jsonl` 的 `max_n_fall` / `fall_rows`）：

| 候选 | 训练期跌倒 | 备注 |
|---|---|---|
| `r25_scratch165` | max **2651** | 跌倒率最高；from-scratch，训练奖励与现奖励不同 |
| `r28_run2_60` / `r21_sprintlr2` | 582 / 562 | 同上 |
| `r21_fin18` / `r20_sprintf20` | 169 / 140 | 早期 sprint 奖励配置（无稠密 progress / `w_smooth=0.2`） |
| `r20_sprintf80` / `r25_scratch105` | 90 / 89 | |
| `r20_sprintf50` / `r19_sprint30` / `r21_sprintacc` | 41 / 28 / 12 | |
| `r38_sprint_sn3`（现役）/ `r35_sprint_sn1` / `r35_sprint_sn2a` | **1 / 128 episode** | 强链偶发跌倒 |
| `r31_L1`/`L2`/`L3`（1–2 / 256）、`r31_L4`、`r35_sprint_w30`、`r39_sprint_clip4` | ≤ 4 | 偶发 |
| `r25_noFall` | — | **去掉跌倒项的消融** ⇒ 属 **H-R2-ABLATION** 语料，**不是** H-R2-OBJECTIVE 的配对对象 |

**口径提醒**：老策略是在**别的奖励**下训出来的 ⇒ 其行为是"被别的奖励塑形"的；而
H-R2-OBJECTIVE 问的正是"**当前**奖励会不会把它们排错" ⇒ 用**当前**奖励（`sn_chain`）给它们
打分是对的，但配对双方必须用**同一**奖励配置打分（D2）。

## 4. 一个更省 episode 但受限的备选臂（改了物理 ⇒ 只能单臂用）

E09-P2 记录：sn3 在 `--scale-cur 1.5`（收紧电流限）下 32 seed 中 **5 次跌倒**
（`configs/sprint/sn_kl03.py` docstring："at x1.5 current limit the same policy is 0.085 s
SLOWER (paired, 27/32 seeds, every zone), 5/32 fall"）。
⇒ **真实跌倒 + 同一策略**；但**物理被改**（电流限）⇒ 违反 D2 的"物理环境一致"
⇒ **不可用于同物理配对**，只能作**单臂**材料（测跌倒分层上当前奖励的行为），且必须标注为
modified-physics 臂。

## 5. 结论与建议

1. **H-R2 用 P0 打不开**：唯一认证跌倒是 finish 区 DNF；全仓无逐步轨迹。
2. 打开 H-R2 只有两条路：
   - **(a) P1 自然重放**：选 1–2 个跌倒率最高的策略（`r25_scratch165` / `r20_sprintf20`）在
     **预先冻结**的种子集上重放（用既有探针，产出**带逐步行**的真实跌倒轨迹）⇒ 可算
     H-R2-OBJECTIVE（前提是存在**跌倒后仍完赛**的 `fall_finished` 分层）与 H-R2-ABLATION。
     **代价**：episode（每臂每 seed 1 次），须显式授权；**禁止**为凑跌倒而结果导向地搜种子。
   - **(b) modified-physics 单臂**（`scale-cur 1.5`）：最省 episode（约 32 seed 中 5 次跌倒），
     但只能回答"跌倒分层上当前奖励的行为"，**回答不了**同物理下的排序反转。
3. **D2 的 40 对目标与预算直接冲突**：8 种子 × 3 臂最多给出 **8 对**；要到 40 对需 40+ 个种子
   上的多臂重放 ⇒ 与"E09 复核池 16–39 未消费"直接冲突 ⇒ 须先决定：H-R2 是否值得动用复核池，
   还是接受"证据不足 ⇒ 明确记 `UNRESOLVED`"。
4. **建议（最小可判定步）**：先做 (a) 的**最小版**——**1 个策略 × 8 个预先冻结的种子**
   （8 episode），只为回答两个前置问题：
   (i) 真实跌倒轨迹**是否带有效完赛时间**（`fall_finished` 存在吗）？
   (ii) 跌倒落在**起步区 / 加速区 / cruise 区**还是 **finish 区**？
   这两问决定 H-R2 到底能不能用 OBJECTIVE 口径做。**若答案为否**，H-R2 就按冻结 plan 记为
   `UNRESOLVED`，并作为**已知缺口**写进首米物理干预的前置条件——**而不是继续找样本**。

### 5.1 追记（2026-12-10，标签错误的根因）：本仓 docstring 的分区轴曾是过期的

本文最初把该跌倒标为 **cruise 区**。**根因不是读错，而是本仓自己的文档过期**：
`duck-rl/tools/m0_replay.py` 的模块 docstring 原写 "0-1 m start, 1-2 m accel, **2-4.5 m cruise,
4.5-bar m finish**"，而**代码**里的 `ZONES = [(0,1),(1,2),(2,3.5),(3.5,None)]`（与
`zone_splits` 的 bounds `[1.0, 2.0, 3.5, bar]` 一致）把 **3.5 m** 定为 cruise/finish 的分界
⇒ 3.589 m 落在 **finish** 区。按 docstring 的旧轴读，会把同一条记录读成 cruise。

已更正该 docstring（与代码对齐），并在同处写明"**代码为准**"；分区标签统一由
`m0_replay.zone_at()` 按 `ZONES` 判定，越界返回 `unknown`。

**可复用教训**：**不要按邻近推断分区，也不要照抄文档里的轴——以代码里的轴为准**；
文档与代码冲突时，先怀疑文档（本仓这次就是文档过期）。
