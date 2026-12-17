# Sumo v3 下一轮实验提案：冻结当前 entry 的 20 分钟 A/B 对手分布测试

## 1. 假设与唯一改动

**假设 H1**：当前 sumo v3 entry rating≈1569 的主要瓶颈不是对 `house:hard` 的本地分数，而是对 player-policy 的对抗能力。把训练对手从“100% house:hard”改为“50% house:hard + 50% 冻结当前 entry”，在相同初始化、相同 seed、相同超参、相同时长下，会提高对“冻结当前 entry”的 head-to-head 胜率，并比继续只打 house-bot 更可能转化为官方 rating。

**唯一改动（单变量）**：训练对手分布  
- 对照 A（P0）：`OPPONENT=house:hard`，100%。  
- 处理 B（P1）：`OPPONENT=house:hard` 50% + 冻结当前 entry 50%。  

其余全部固定：同一 `baseline.py`、同一 reward/网络/LR、同一训练 seed=202、同一 20 分钟、同一评测 seed 池。  
**初始化固定为** `r35_sumo_hard_40` 的 select-best checkpoint（TS best 0.863 at 18:28），**不得再用 `last.pt` 0.7148**；证据 `OBS:sumo:hard-40min-init-lesson` 已明确 last.pt 续训起点是终点而非 best。  
冻结对象：以 fresh JSONL 中 rating≈1569 的当前 entry 对应策略为准；若 checkpoint 不可导出，则用本地 select-best 0.863 作代理并在报告中标记 `namespace_affinity_unverified`。

## 2. 关键变量与测量协议

### 变量
- 自变量：训练对手分布 P0 vs P1。
- 训练 seed：202（避开已用 101）。
- 训练时长：各 20 min；若吞吐 <4,000 steps/s，则各跑满 6M steps 即停，保证总预算。
- 评测对手：冻结当前 entry（主）、`house:hard`（次）、`house:medium`（仅诊断）。

### 种子池
- **选择/开发 seeds 500–531（32 个）**：只用于每 5 min 选 checkpoint，按“对冻结当前 entry 的 pts/round”选 best，不按 house:hard 选。
- **留出测试 seeds 600–663（64 个）**：训练和选模完全不可见，最终只评一次。  
  这是为了回应 `RES:wobbly:r64-antifall-unseen` 的教训：selection-band 0.812 有偏，unseen 反而更差；必须把选择带和留出带分开。
- 次级 `house:hard` 用 seeds 600–663；`house:medium` 用 600–631。

### 指标
- 主指标：对冻结当前 entry 的 `pts/round = (W + 0.5D)/N`，以及 round win rate。
- 次指标：对 `house:hard` 的 pts/round 与 win rate；对 `house:medium` 仅报告不设门槛。
- 完整性：64/64 完成、无超时/无效回合。
- 统计：同 seed 配对 bootstrap 95% CI；报告 Wilson 下界。

### 判定门槛
处理 B 必须同时满足：
1. 对冻结当前 entry：`pts/round` 比对照 A 高 **≥0.10**，且 win rate 高 **≥10 个百分点**；64 seeds 下约等于从 32/64 提升到 ≥39/64。
2. 配对 bootstrap 95% CI 的 Δ 下界 **>0**。
3. 对 `house:hard` 绝对 win rate **≥80%**，且不得比对照 A 低超过 **4 个百分点**。
4. 64/64 完成。  
满足才提交 B；任一不满足则不提交，记录负结果。

对照 A 的预期基线：对冻结当前 entry 约 50%（镜像），对 `house:hard` 约 84%（引用 `OBS:sumo:hard-40min-gate-hard` 的 84%）。处理 B 目标：对冻结当前 entry 58–65%，对 `house:hard` 78–84%。

## 3. 预算与停止条件

总预算 ≤60 min：
- 5 min：导出/冻结当前 entry，读 fresh JSONL 核对 rating 与 checkpoint；生成 seeds 500–531、600–663。
- 40 min：A/B 各 20 min 训练。
- 12 min：64 seeds 主评测 + 64 seeds house:hard 次评测。
- 3 min：汇总、判定、必要时提交。

停止条件：
- 单次训练到 20 min 即停；若吞吐 <4,000 steps/s，到 6M steps 即停。
- 开发 seeds 上连续 5 min best pts/round 提升 <0.01，提前停该 run。
- 10 min 时对冻结 entry 胜率 <40% 且无上升趋势，或出现 NaN/崩溃，停该 run。
- 若对照 A 超预算，则 B 同步缩短，保持同预算比较。
- 最终测试 seeds 只评一次；不得用 600–663 回头选 checkpoint。

## 4. 证据引用与不可重做路线

必须引用的证据/反例：
- `CLM:sumo:m1-local-vs-baseline`：M1 对 house:hard 本地 111½ vs 86，round 胜率 84% vs 60%，Δ+25½，但官方仅 1391、rank 8/8（11-23-0）。说明 **house-bot 本地收益不能解释 player-board rating**，所以本轮主指标改为对冻结当前 entry 的 head-to-head，而不是继续刷 house:hard。
- `OBS:sumo:hard-40min-rank-lesson`：本地 TS 0.816→0.863、gate 72%→84%，官方 1404 margin ±120，与 1374 margin ±40 在 margin 内不可区分；6 rated matches；明确“不应再投时间除非有新证据”。因此 **不能重做“同一 house:hard 配方再训 40 min”**；本轮是新证据：player-policy 对手 + 20 min A/B。
- `OBS:sumo:hard-40min-init-lesson`：续训 init `last.pt` 0.7148 而非 best 0.8164/0.863，导致起点错。**不能重做 last.pt 续训**；本轮固定 select-best 0.863。
- `RES:sumo:m2:local`、`RES:sumo:m3:local`：M2/M3 local mean 均 0.844 pts/round（negative），无 reopen_condition。**不能重做同一 house-bot opponent-mix 诊断**；本轮虽也是 opponent mix，但对手是冻结当前 player-entry，且主指标是 head-to-head，不是同一路线。
- 待排除路线：`EXC:e09:launch-timing:timing-grid`、`EXC:multinode`、`EXC:saucer:reward-weights`、`EXC:sprint:eval-noise`、`EXC:sprint:lr3e-4`。这些绑定未验证且不在 sumo 主线；**不重做**。若本轮发现重叠，必须按 reopen_condition 开新 spec，不能直接复用。
- Caveats：`derived_db_not_fresh_jsonl_is_authoritative`，先读 fresh JSONL；任务给 rating≈1569 与 DB 的 1404 不一致，以 fresh JSONL 为准。`negative_result_token_heuristic_used`，M2/M3 负标签按现有证据视为负，但不作为唯一依据。`route_binding_unverified`/`namespace_affinity_unverified`，冻结当前 entry 的 checkpoint 必须显式核对，否则用代理并标记。

## 5. 预期结果与否证条件

预期：
- 对照 A：对冻结当前 entry ≈0.50 pts/round，对 house:hard ≈0.84。
- 处理 B：对冻结当前 entry 0.58–0.65，对 house:hard 0.78–0.84；若过门槛并提交，预期官方 rating +20–35（1569→约1590–1604），**不预期一轮到 top 1794**；本轮是验证“player-policy 对手是否比 house-bot 更贴近榜单”的诊断+增益实验。

否证条件：
- 处理 B 对冻结当前 entry 的 Δ pts/round < +0.05，或 Δ win rate < +5pp，或 bootstrap 95% CI 包含 0 → H1 否证。
- 处理 B 对冻结当前 entry 绝对值 <55%，或 15 min 前开发 seeds 无提升 → 停止，不提交。
- 对 house:hard <75%，或比对照低 >4pp → 视为退化，不提交。
- 若过本地门槛但官方提交后 rating ≤1569 或增益 ≤+10，则“冻结当前 entry head-to-head”也不足以预测榜单；关闭该路线，不再在同一对手分布上追加 40–60 min，除非有新机制证据。