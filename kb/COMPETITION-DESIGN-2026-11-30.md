# COMPETITION DESIGN 2026-11-30（superpowers 方法论）

**日期**：2026-11-30
**性质**：比赛方案设计（不混入 Steps/Sprint/Saucer/Duels 以外的任务）
**标签**：【实测】= 自己跑的命令与输出；【推断】= 未实测，需实验验证

## 1. 范围

**全量比赛**（不排除 Duels）：
- Sprint（rank 5，2.30 s）
- Wheel（rank 5，5.25 s）
- Saucer（rank 3，58.48 rpm）
- Duels（6 个）：Cliff / Wobbly-raft / Sumo / Mamas-brood / Egg-run / Seesaw-race

**预算**：每个比赛 ≤24 h（用户指示 + goal 约束）；单赛事训练时长不设上限
**跨比赛迁移**：允许（K13 已证伪策略本身，但允许跨赛事迁移**证据**：PPO 训练曲线模式、best checkpoint 位置、MLX 回退行为、奖励设计原则）

## 2. 数据地基（实测榜）

### 2.1 Sprint（rank 5 of 11）
| 排名 | 玩家 | 结果 | 最差 |
|------|------|------|------|
| 1 | bonuck | 2.171 s | 2.318 s |
| 2 | quacker-yyc | 2.172 s | 30 s |
| 3 | astro-super-duck | 2.222 s | 2.343 s |
| 4 | motherducker | 2.297 s | 2.451 s |
| 5 | **topprism** | **2.313 s** | 2.362 s |

差距：2.313 → 2.171 = **0.142 s**（6.5%）

### 2.2 Wheel（rank 5 of 5）
| 排名 | 玩家 | 结果 | 最差 |
|------|------|------|------|
| 1 | quacker-yyc | 4.555 s | 8.64 s |
| 2 | shpq | 4.602 s | 5.12 s |
| 3 | emillio | 5.203 s | 6.88 s |
| 4 | scrooge | 5.238 s | 13.14 s |
| 5 | **topprism** | **5.248 s** | 7.54 s |

差距：5.248 → 4.555 = **0.693 s**（13.3%）

### 2.3 Saucer（rank 4 of 6）
| 排名 | 玩家 | 结果 | 最差 |
|------|------|------|------|
| 1 | quacker-yyc | 59.328 rpm | 56.737 rpm |
| 2 | emillio | 59.243 rpm | 17 rpm |
| 3 | shpq | 57.825 rpm | 24.806 rpm |
| 4 | **topprism** | **57.192 rpm** | 53.53 rpm |
| 5 | scrooge | 55.685 rpm | 12.955 rpm |

差距：57.192 → 59.328 = **2.136 rpm**（3.6%）

### 2.4 Duels（rating / margin / matches）
| 挑战 | topprism | margin | matches | record | 排名 | 榜首 | 差距 |
|------|----------|--------|---------|--------|------|------|------|
| Cliff | 1644 | ±120 | 10 | 4–5–1 | #3 | quacker-yyc 2028 | 384 |
| Wobbly-raft | 1594 | ±90 | 12 | 5–5–2 | #4 | quacker-yyc 1949 | 355 |
| Sumo | 1404 | ±120 | 6 | 3–2–1 | #8 | lenant 1701 | 297 |
| Mamas-brood | 1448 | ±100 | 9 | 2–6–1 | #4 | quacker-yyc 1597 | 149 |
| Egg-run | 1258 | ±110 | 9 | 1–7–1 | #4 | quacker-yyc 1581 | 323 |
| Seesaw-race | 1253 | ±120 | 7 | 1–6–0 | #3 | quacker-yyc 1503 | 250 |

**注意**：topprism 的 margin ±90-120（6-12 matches，低 matches 下 Bradley-Terry fit 不稳定）。榜首的 margin ±10-70（Sumo lenant ±10 / quacker-yyc ±40-70 / emillio ±20）。

**快照**：2026-12-01 03:xx 本地，rating 随 matches 漂移，§4 bars 基于本快照。

## 3. 边界非目标

- **不改官方提交**（Steps 0qx4nyxf22sg/fpmygcyzptnd、旧 attempt v1bp96ckz5uw 5.70 s、po1f7ho7z8i4 5.23 s 保留原记录）
- **不编辑 FINAL-CANDIDATE-LOCK.json**
- **不将 KD/运动学结果用于重选候选**
- **不跨任务迁移策略本身**（K13 已证伪）——但允许跨赛事迁移**证据**

## 4. 可验证验收项（按挑战/赛事独立设置）

| 项 | 判据 | 证据 |
|----|------|------|
| Sprint | 2.31 → ≤2.25 s（未达标，当前 2.30 s） | 门禁 8–71 + 0–7 |
| Wheel | 5.25 → ≤5.10 s | 门禁 8–71 |
| Saucer | 57.19 → ≥58.00 rpm（已达标：58.48 rpm） | 门禁 8–71 + 0–7 |
| Cliff | **不做**（warm_start 已 100%，无新方案） | — |
| Wobbly-raft | 评级 >1684（超出 topprism margin 上界 1594+90=1684），≥20 matches | 门禁后 leaderboard 复测 |
| Sumo | 评级 >1524（超出 topprism margin 上界 1404+120=1524），≥20 matches | 门禁后 leaderboard 复测 |
| Mamas-brood | 评级 ≥1560（clear of 第 2 名 emil-lio 1525−30=1495），≥20 matches | 门禁后 leaderboard 复测 |
| Egg-run | 评级 >1368（超出 topprism margin 上界 1258+110=1368），≥20 matches | 门禁后 leaderboard 复测 |
| Seesaw-race | 评级 >1373（超出 topprism margin 上界 1253+120=1373），≥20 matches | 门禁后 leaderboard 复测 |
| 图谱 | validate.py 0 error + build 成功 | 每轮结束 |

## 5. 单变量探针（先于完整设计）

每个赛事先做**一个单变量探针**，再决定是否展开。每个探针有**≥2 个替代方案**，先比较再决定。

**续训 init 规则**：init = 最近一轮 select-best ckpt（非 last.pt）。实测：Sumo 40min 续训 init 用 last.pt（最终 ckpt 0.7148），首个 eval 0.688 vs 20min 探针 best ckpt-6004736（0.8164，frac 0.663）——从最弱起跑。Sprint/Wheel 同理。

### 5.1 Sprint（差距 0.142 s，rank 5）
- **方案 A：现网络 + warm start，改奖励** — 1024-512-256 从零 5 min 失败（OBS:S3:wide-probe）；但现网络 512-256-128 warm start 有效（K32）——用现网络 + warm start，改奖励（w_prog 2.0→3.0，单变量）
- **方案 B：改奖励** — fwd clip 2.5→4.0 **已确认合法**（K34）：term_max.progress = 7.50 every iteration（w_prog 3.0 × up 1.0 × clip 2.5），terms.progress 5.29–6.12，mean up·clip(fwd) ≈ 1.8–2.0 m/s（~75–80% of cap）。cap 绑定。S1 单变量 = fwd clip 2.5→4.0（单变量，权重保持原值 w_prog=3.0）。
- **方案 C：同 config 续训** — **已证伪**（K32：r31_L4 2.33→2.31，链平，失效条件"不建议继续同配置续训"）
- **结论**：方案 A 已完成（r35_sprint_w30，20 min，2.30 s gate，已交 53q6qlk5qbrr r5）；方案 B  hold（binding 检查后再定）；方案 C 不做

### 5.2 Wheel（差距 0.693 s，rank 5）
- **方案 A：现网络 + warm start，改奖励** — 1024-512-256 从零 5 min 失败（OBS:S3:wide-probe）；但现网络 512-256-128 warm start 有效（K32）——用现网络 + warm start，改奖励（w_rim 30.0→50.0，单变量）
- **方案 B：改奖励** — rim clip 0.8→1.5（单变量：改 clip，权重保持原值 w_rim=20.0）
- **方案 C：同 config 续训** — **已证伪**（K09/K32：5.3 平台，r31_wheel_fast20 5.31 s worse，r35_wheel_dense 5.33 s worse）
- **结论**：方案 A 已试（r35_wheel_w30，w_rim 20→30，无 init，best 5.31 在 1% 处 = 起始策略噪声，之后退化到 5.47–5.52，未交）；30→50 未试；方案 B 做 5 min 探针（改 clip，单变量，权重保持原值）；方案 C 不做

### 5.3 Saucer（差距 2.136 rpm，rank 4）
- **方案 A：同 config 续训** — **已验证有效**（K32：r31_saucer30 55.70→57.19，+1.49 rpm，链未平）——已完成（r35_saucer30b，30 min，58.38 rpm TS eval，gate 58.49 rpm，已交 sne4go30bkyy r3）
- **方案 B：改奖励** — 改 w_peak 0.3→0.5（单变量，提升 peak 权重）
- **方案 C：tail-risk 处理** — **不做**（advisory 指出榜按 best half 计算，坏尾被丢）
- **结论**：方案 A 已完成（r35_saucer30b，30 min，已交 sne4go30bkyy r3）；方案 B 不做；方案 C 不做

### 5.4 Duels（Cliff/Wobbly-raft）
- **方案 A：同 config 续训** — Wobbly-raft wobbly-raft1 已验证有效（0.891→1.000，12% 时达到）；Cliff cliff1 已证伪（warm_start 已 100%）；r35_wobbly_raft_hard 已跑（1.000 顶格，未交）
- **方案 B：多 matches 积累** — Duels 评级由 Bradley-Terry fit 决定；topprism 的 margin ±120 / ±90-130（§2.4 实测）——多 matches 积累会让评级更稳
- **结论**：Wobbly-raft 续训已跑（1.000 顶格，未交）；Cliff 不做（warm_start 已 100%，续训已证伪，无新方案）；多 matches 积累通过自动 match 积累

### 5.5 Duels（Sumo/Mamas-brood/Egg-run/Seesaw-race）
- **方案 A：house-hard baseline** — 已提交（Sumo 1404 #8，Mamas-brood 1448 #4，Egg-run 1258 #4，Seesaw-race 1253 #3）
- **方案 B：write configs/e4/<duel>.py + 20 min probe** — 从 cliff/wobbly-raft template 写 duckscript（无 PPO config 但可写）
- **方案 C：多 matches 积累** — Duels 评级由 Bradley-Terry fit 决定；topprism 的 margin ±90-130（§2.4 实测）——多 matches 积累会让评级更稳
- **结论**：Sumo 做方案 B（write config + 20 min probe，已完成 r35_sumo_hard_40，提交 hzkoxs4137e5）；Mamas-brood/Egg-run/Seesaw-race 不做（kit 无 adapter，需移植）；多 matches 积累通过自动 match 积累

## 6. 风险与预案

| 风险 | 预案 |
|------|------|
| 加宽网络从零训练失败（E3 实测） | 用现网络 + warm start（同 config） |
| MLX 失败 fallback CPU learner | 继续训练（CPU serial），不中断 |
| 续训无提升 | 停分支，不提交（与 K32 一致） |
| Duels 评级不稳定（少 matches） | 门禁前不提交，至少 20 matches 后再评 |
| 图谱校验失败 | 修正 relations.jsonl 后重跑 validate.py |

## 7. 执行纪律

1. **单变量**：每轮只改一个变量（训练时长 / warm start / seed / 单个奖励权重）
2. **门禁**：每个赛事门禁后再提交
3. **图谱同步**：每轮结果写入 KG（OBS:* + relations）
4. **验证**：validate.py 0 error + build 成功
5. **诚实**：未验证的结果不声称
6. **≥2 替代方案**：每个赛事先比较 ≥2 个方案，再决定
7. **per-duel bars**：每个 Duels 挑战独立设置评级下界 + matches 数
