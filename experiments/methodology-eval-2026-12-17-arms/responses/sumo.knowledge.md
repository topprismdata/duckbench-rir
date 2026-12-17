# 下一轮研究提案：Sumo v3 冻结当前 entry 的短程 self-play 微调

## 1. 假设与唯一改动

**假设 H1**：当前 entry 约 1569 的瓶颈不是 `house:hard` 适配不足，而是对“玩家式推挤 / 当前入榜策略”的对抗鲁棒性不足。  
证据：M1 在 H seeds 对 `house:hard` 从 86 提升到 111.5 点、round 胜率 84% vs 60%，但官方仅 1391、rank 8/8；40 min 续训本地 TS 0.816→0.863、gate 72%→84%，官方 1404 vs 1374 仍在 margin 内不可区分。说明继续堆 `house:hard` 本地指标不能解释 player-board rating。

**唯一改动（单变量）**：训练对手分布。  
- A 对照组：`OPPONENT=house:hard`，`EVAL_OPPONENTS=[house:medium,house:hard]`，20 min，seed=101。  
- B 实验组：同 A，但对手池改为 **50% 冻结当前 entry + 50% `house:hard`**，冻结当前 entry 不反传梯度、不更新参数。  
其余全部固定：同一初始化（当前 entry 的 select-best checkpoint，不用旧 `last.pt`）、同一 `baseline.py`、同一 reward、同一动作集、同一 20 min 墙钟、同一机器负载档、无 reward weight 调整、无 LR 调整、无 EVAL_NOISE、无 curriculum。

**预检**：若当前 entry 的冻结策略不可加载，或找不到其 select-best checkpoint，则本轮不训练，先补 checkpoint；若当前 entry 只有 `last.pt`，记录并仍作为两臂共同初始化，避免把“换初始化”混入变量。

## 2. 关键变量与测量协议

### 变量
- 自变量：训练对手池 A vs B。
- 控制变量：初始化、seed=101、20 min、算法/超参、reward、动作集、评估种子、提交路径。
- 因变量：对冻结当前 entry 的 head-to-head 胜率；对 `house:hard` / `house:medium` 的 gate；官方 6 场 rating。

### 种子池
- dev：seeds `1000–1031`，32 个，未在历史 sumo 选择中使用。
- holdout：seeds `1100–1131`，32 个，仅在 dev 通过后打开。
- 每个 seed 按奇偶交替先后手/出生侧，避免侧偏。
- 官方：只提交通过本地门槛的 B；官方 6 场 rated matches 为准。

### 指标与判定门槛
1. **主指标**：对冻结当前 entry 的 episode 胜率，W=1、D=0.5、L=0。
2. **dev 筛选**：B 对当前 entry ≥ **19/32（59.4%）**，且比 A 至少多 **4** 个胜场；否则不进入 holdout、不提交。
3. **holdout 确认**：dev+holdout 合并 ≥ **37/64（57.8%）**，且 B−A ≥ **4/64**；强通过 ≥ **39/64（60.9%）**。
4. **遗忘 gate**：B 在 holdout 对 `house:hard` ≥ **19/32（59.4%）**，对 `house:medium` ≥ **26/32（81.25%）**；低于则拒绝，防止只学会打当前 entry 而丢失基础推挤。
5. **官方收口**：官方 rating 点估计 ≥ **1620** 且不低于 1569 记为成功；≥ **1689** 记为强证据；< **1599** 或低于当前 entry 记为否定；1599–1688 记为不确定，停止该路线，不加时。

## 3. 预算与停止条件

总预算 **60 min**：
- 0–5 min：预检当前 entry checkpoint、冻结对手、seed 确定性、吞吐。
- 5–25 min：A 对照训练 20 min。
- 25–45 min：B 实验训练 20 min。
- 45–55 min：dev 32 seeds × A/B 对当前 entry；若 B 通过，holdout 32 seeds 对当前 entry。
- 55–58 min：holdout gate 对 `house:hard`、`house:medium`。
- 58–60 min：仅 B 通过全部门槛时提交。

停止条件：
- 任一臂 20 min 内 < **4.0M steps**（吞吐 <3.3k steps/s）或 NaN/崩溃：判 underpowered，不比较、不提交。
- dev 未达 19/32 或 B≤A+4：立即停止，不跑 holdout、不提交。
- holdout 合并 <37/64 或 B−A<4：停止。
- gate 对 hard <59.4% 或 medium <81.25%：停止。
- 官方 <1599 或低于当前：否定；1599–1688 不确定即停，不追加 40 min 续训。

## 4. 证据引用与不能重做的路线

- **不能重做纯 `house:hard` 续训**：`OBS:sumo:hard-40min-rank-lesson` 明确本地 TS 0.816→0.863、gate 72%→84% 未转化为榜上增益，6 场 3W-2L-1D，且“不应再投时间除非有新的证据”。`CLM:sumo:m1-local-vs-baseline` 也显示 house-bot 收益不能解释 player-board ratings。
- **不能重做 M2/M3 的 house 对手混合诊断**：`RES:sumo:m2:local`、`RES:sumo:m3:local` 均为 0.844 pts/round 负结果；本轮 B 不是继续扫 `house:medium/hard` 比例，而是加入冻结当前 entry 的自我对抗，且以对当前 entry 的 head-to-head 为主指标。
- **不能重做从 `last.pt` 续训**：`OBS:sumo:hard-40min-init-lesson` 指出应 init 最近一轮 select-best ckpt，而非 `last.pt`；本轮两臂统一使用当前 entry 的 select-best。
- **不能重做 gate 高但 rating 不动的路线**：`ATT:sumo:sumo-hard` 有 91% vs `house:medium` gate 但仅 2-4-0、1425；`OBS:sumo:final-result-updated` 1404 也说明 gate 不是充分指标。
- **跨任务先验**：`RES:wobbly:r63-selfplay-mixed` 显示从强 init 出发的 self-play 可提升对原策略的 head-to-head（vs r35 0.609，house:hard 0.969）；但 `RES:wobbly:r62-selfplay-mixed` 显示弱 init 的 self-play 不会超过原策略，`RES:wobbly:r64-antifall-unseen` 显示 selection-band 有偏，必须用未见 seeds。因此本轮用 dev/holdout 分离，且 init 必须是当前 entry。
- **明确不重开的排除路线**：`EXC:e09:launch-timing:timing-grid`（launch timing 无信号，重开需新 spec/新 episode budget/fresh review）、`EXC:multinode`（需有状态分布训练）、`EXC:saucer:reward-weights`（需改角动量/接触机制）、`EXC:sprint:eval-noise`（官方评估器未暴露噪声参数）、`EXC:sprint:lr3e-4`（需先换 KL/critic 配置）。这些均为 unbound，`route_binding_unverified` 下本轮不采用，也不作为变更理由。

## 5. 预期结果与否证条件

**预期**：A 对当前 entry 约 45–52%，B 约 57–62%；B 对 `house:hard` 60–70%，对 `house:medium` 82–90%；官方 rating 点估计 1600–1680，rank 不下降。若 B 只提升对当前 entry 而 gate 跌破 59.4%/81.25%，判为“过拟合当前 entry”，不提交。

**否证条件**：
- B 对当前 entry < 19/32 或合并 <37/64，或 B 不优于 A：H1 否定，说明 20 min 冻结 self-play 不足以补玩家式鲁棒性。
- B 通过 head-to-head 但 gate 跌破：否定“可安全替换”，不提交。
- 官方 <1599 或低于 1569：否定“local head-to-head 可转化为 rating”；下一轮不得再加时做同类 opponent-mix/self-play，必须换机制（观测、动作频率、接触/角动量 reward 或课程），否则重蹈 40 min rank lesson。
- 官方 1599–1688：判不确定，停止该路线；只有出现新的、绑定到 sumo 的 player-board 证据才重开。

**证据口径**：本提案把 brief 当输入而非资格；以最新 JSONL/官方评估为准，`derived_db` 不作为权威；存在 `evidence_gaps_present`、`route_binding_unverified`、66 个 evidence gaps，以上历史数值仅作弱先验，不当作已复现事实。