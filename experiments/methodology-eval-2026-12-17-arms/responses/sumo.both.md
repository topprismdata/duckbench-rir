# 下一轮研究提案：Sumo v3 等步数双臂对照（self-play vs house:hard）

## 1. 假设与唯一改动（单变量）
**H1**：在固定初始化、固定 5.5M 环境步、固定 seed 与全部超参/奖励/算法不变的前提下，把训练对手从 `house:hard` 改为“冻结的当前 1569 entry 策略”做单对手 self-play，会使候选在**未见种子上对当前 entry 的 head-to-head 得分/回合**从 ≈0.50 提升到 ≥0.55，且不显著破坏 `house:hard` 守门。

- **唯一改动**：训练对手 `OPPONENT`：`house:hard`（A 对照臂）→ `frozen current-entry checkpoint`（B 实验臂）。  
- **固定不变**：`init` 统一为当前 1569 entry 的 select-best checkpoint（启动时记录路径与 hash）；5.5M env steps；seed 101；同一 `baseline.py`、同一奖励、同一优化器/LR、同一训练内 eval 频率；两臂均不使用 opponent mix。  
- **不是重做 M2/M3**：M2/M3 是固定对手混合诊断，本地 0.844 pts/round 负结果（`RES:sumo:m2:local`、`RES:sumo:m3:local`）；本轮是单一冻结对手 self-play，不扫混合权重。  
- **不是重做上轮 40min last.pt 续训**：上轮 `--init last.pt` 已证明 local .816→.863、gate 72%→84% 但榜上 1404 vs 1374 在 margin 内不可区分（`OBS:sumo:hard-40min-rank-lesson`）。

## 2. 关键变量、测量协议与对照
**双臂**：
- A：`init=当前 select-best` + `OPPONENT=house:hard` + 5.5M steps。
- B：`init=当前 select-best` + `OPPONENT=frozen current-entry`（self-play）+ 5.5M steps。
- C：冻结当前 entry，不训练，仅同种子评测（无训练对照）。

**种子池分离**：
- 训练 seed 固定 101，仅用于可比性。
- 筛查池 S1：seeds 700–731（32 场配对），只用于每臂选 `select-best` 与早停决策。
- 确认池 S2：seeds 900–931（32 场配对），只读一次，用于最终判定。  
- 不复用已出现的 `seeds 8–39`、`400–463`（上轮 gate / M1 H seeds 已消耗）。

**指标与判定门槛**：
- 主指标：S2 上候选 vs 冻结当前 entry 的 mean pts/round；配对 bootstrap 95% CI。  
- **支持 H1**：B 对 entry ≥0.55，且 95% CI 下限 >0.50；同时 B−A ≥ +0.05 pts/round；W−L ≥ +6/32。  
- 守门：S1/S2 对 `house:hard` ≥26/32（81.3%），且不得比 A 同种子差 >2 场；否则即使 head-to-head 提升也拒绝提交。  
- 正式评级只作结果观察：提交后若 point estimate ≤1569 或与 1569 的 margin 重叠，记为“本地 head-to-head 未转化为榜单收益”，不视为方法有效。报全分布：mean、median、P90 最坏、W-D-L、失败率、样本量。

## 3. 预算与停止条件（≤60 min）
- 0–3 min：binding gate。核对当前 1569 entry 的 select-best checkpoint 路径/hash；若不可绑定，则仅用已知 `r35_sumo_hard_40` select-best 做 **SCREENING_ONLY**，不提交，避免把未绑定证据当正式结果。  
- 3–26 min：A 臂 5.5M steps，墙钟上限 23 min；吞吐 <4,000 steps/s 或预计 >23 min 则记 INCOMPLETE，不降步数单侧放水。  
- 26–49 min：B 臂同上，等步数。  
- 49–55 min：S1 筛查每臂 32 场 vs entry；只对胜出臂做 `house:hard` 32 场守门。  
- 55–58 min：S2 确认 64 场（entry + house:hard），只读一次。  
- 58–60 min：若通过则提交一次；服务器不可达则记录 deferred，不重试绕过。  
- **停止**：B 在 S1 对 entry <0.50 或守门 <24/32，立即停止，不进 S2、不提交；S2 未达门槛不提交；正式评级无增益则关闭 self-play 路线，除非有新对手池/新机制。

## 4. 证据引用与不重做路线
- `CLM:sumo:m1-local-vs-baseline`：本地对 house:hard +25.5 points，但官方 1391、rank 8/8、11-23；说明 **house-bot 收益不能作主判据**，故本轮主指标改为对冻结当前 entry 的 head-to-head。  
- `OBS:sumo:hard-40min-rank-lesson`：local .816→.863、gate 72→84 未转化为榜上增益；**不再重做同 recipe 的 40min last.pt 续训**，除非改机制。本轮改的是训练对手，且两臂等步数。  
- `OBS:sumo:hard-40min-init-lesson`：上轮误用 `last.pt` 而非 select-best；本轮两臂统一用当前 select-best，避免 init 混杂。  
- `OBS:sumo:hard-20min-probe` / `hard-40min-gate-hard`：best 出现在 13–18 min，后 1/3 无变化；故每臂 5.5M steps + 23 min 硬上限。  
- `RES:sumo:m2:local`、`RES:sumo:m3:local`：固定对手混合 0.844 负结果，**不重做 opponent mix**。  
- `RES:wobbly:r64-antifall-unseen`：selection-band 0.812 有偏、未见 seeds 变差；故 S1/S2 分离，S2 只读一次。  
- 不触碰的 pending exclusion：`EXC:e09:launch-timing:timing-grid`、`EXC:multinode`、`EXC:saucer:reward-weights`、`EXC:sprint:eval-noise`、`EXC:sprint:lr3e-4`。它们 `binding_basis=unbound`，不作为本任务正式排除，但本实验也不改 timing grid、不做节点拼接、不改奖励权重、不改 eval noise/LR。

## 5. 预期结果与否证条件
**预期**：A 对 entry ≈0.50–0.53；B 在 S1 对 entry ≈0.55–0.60；S2 确认 B ≥0.55、B−A ≥+0.05、house:hard ≥26/32；若提交，正式评级 point estimate 约 1590–1650，而非一轮到 1794。

**否证 H1**：B 对 entry ≤0.52，或 B−A <+0.05，或 95% CI 下限 ≤0.50；或 house:hard 守门 <26/32 或比 A 差 >2 场。此时记录为负结果，停止 self-play 路线。  
**转化失败**：S2 通过但正式评级 ≤1569 或与 1569 margin 重叠；记录“head-to-head 未转化”，不重复同一 self-play 配方，除非引入新的真实玩家对手池或新机制。