# 下一轮 Sumo v3 研究提案：用“冻结当前 entry 的 head-to-head”重选已有 checkpoint（不训练）

## 1. 假设与唯一改动

**假设 H1**：当前 Sumo entry rating≈1569、top≈1794 的主要瓶颈不是再训练时长，而是 **checkpoint 选择指标与 player-board 不一致**。证据上，`OBS:sumo:hard-40min-rank-lesson` 显示本地 TS 0.816→0.863、gate 72%→84%，官方 1374→1404 仍落在 ±120 margin 内；`CLM:sumo:m1-local-vs-baseline` 也显示对 house:hard 本地 +25½ 分，但官方仅 1391 rank 8，house-bot 收益不能解释 player ratings。因此，继续用 house:hard TS 选 checkpoint 可能选错。

**唯一改动（单变量）**：  
把 checkpoint 选择/提交规则从  
`house:hard TS best`  
改为  
`对冻结当前 Sumo entry checkpoint（rating≈1569）的 head-to-head best`。  
**不重新训练、不改 reward、不改 action、不改 LR、不改 eval noise、不做 opponent mix、不改 launch timing、不做多节点。**

**对照/前置**：  
- C0：当前已提交 entry checkpoint（rating≈1569），作为 control。  
- C1：`r35_sumo_hard_40` 的 house-selected best（本地 TS 0.863，`ckpt-6004736`/best 附近），作为“旧选择规则”的对照。  
- 启动前 5 分钟必须从 fresh JSONL 绑定当前 entry 的 exact checkpoint hash；若 `route_binding_unverified` 仍无法消除，则**取消本轮**，不把未绑定 checkpoint 当对手，也不退回 M2/M3 混合对手路线。

## 2. 关键变量与测量协议

### 2.1 候选池
只使用已有 checkpoint，不训练，最多 6 个：
- `r35_sumo_hard_40` 保存的 checkpoint：house-selected best≈0.863、`ckpt-6004736`≈0.816、`last.pt`≈0.7148；
- 若可绑定：当前 entry checkpoint（≈1569）、`hzkoxs4137e5` 对应 checkpoint；
- 不新增、不混合、不 fine-tune。

### 2.2 选择对手
**唯一 player-like 对手**：冻结当前 entry checkpoint（≈1569）。  
**不做 mix**；若审计发现 M2/M3 已经就是“同一冻结 entry 单对手选择”的同一配方，则本轮取消，避免重做负结果。

### 2.3 指标
- **主指标**：对冻结 current-entry 的 mean points/round。  
  计分：胜=1，平=0.5，负=0；每 seed 交换出生侧打 2 局，取平均。
- **选择集 dev seeds**：`900–927`（28 seeds ×2 sides = 56 episodes/candidate；6 candidates ≈336 episodes）。按 mean pts/round 排序，平局时选 self-out 更低者。
- **确认集 test seeds**：`928–991`（64 seeds ×2 sides =128 episodes），只比较 dev 选出的 treatment 与 C0/C1，按 seed 配对。
- **副指标**：
  - 对 `house:hard` seeds `8–39`（与历史可比）mean pts/round；
  - 对 `house:medium` seeds `8–39` 不显著回退；
  - self-out rate、timeout rate、draw rate、平均回合时长。
- **统计**：paired bootstrap 10,000 次，报 Δ 的 95% lower bound。

### 2.4 判定门槛
只有全部满足才提交 treatment：
1. dev 上 best treatment 相对 C1 的 Δ ≥ **+0.04**；
2. test 上相对 C0：Δ ≥ **+0.06**，win rate ≥ **54%**，bootstrap 95% LB > **0**；
3. 对 `house:hard` mean ≥ **0.70**，相对 C1 回退 ≤ **0.03**；
4. self-out rate ≤ C0 + **2 percentage points**；
5. 无 loading/绑定/确定性异常。

否则不提交，保留当前 entry。官方 margin ±120，因此本地 Δ < +0.06 不浪费一次提交。

## 3. 预算与停止条件

总预算 **≤60 min**：
- 0–5 min：fresh JSONL 解析、绑定 current entry hash、checkpoint 可加载性、固定 seeds；
- 5–15 min：dev 选择，6 candidates ×56 episodes（若候选少则缩短）；
- 15–45 min：test 128 episodes + house:hard 64 episodes + medium sanity；
- 45–55 min：bootstrap、判定、若 pass 则提交；
- 55–60 min：记录结果与失败原因。

**停止条件**：
- 绑定失败或 `<3` 个可加载 checkpoint：立即停止，不提交；
- dev 最佳 Δ < **+0.02**：停止，不进入 test；
- 任一候选 self-out > **20%** 或明显异常：剔除；
- test 明显回退（`house:hard` <0.66 或 self-out +2pp）：停止，不提交；
- 不启动 20/40 min 再训练；不重跑 house:hard continuation。

## 4. 证据、反例与不能重做的路线

- **`CLM:sumo:m1-local-vs-baseline`**：M1 对 house:hard 本地 111½ vs 86、round 胜率 84% vs 60%，但官方 1391 rank 8；说明 house-bot 收益不能解释 player-board ratings。因此本轮改用冻结 current-entry 做选择对手。
- **`OBS:sumo:hard-40min-rank-lesson`**：本地 TS 0.816→0.863、gate 72%→84%，官方 1374→1404 仍在 ±120 内；**不能重做 40 min house:hard continuation**，除非有新证据。本轮正是产生“选择指标是否错位”的新证据。
- **`RES:sumo:m2:local` / `RES:sumo:m3:local`**：M2/M3 本地 mean 0.844（negative）；**不重做 opponent mix 配方**。本轮不是 mix，只是用单个冻结 current-entry 做 checkpoint 选择；若审计发现同一配方则取消。
- **`OBS:sumo:hard-20min-probe`**：20 min best 0.816 在 66% 出现，20 min 不够；本轮不训练，避免重蹈。
- **`OBS:sumo:hard-40min-init-lesson`**：未来若训练，必须 init 最近 select-best ckpt（0.863），不是 `last.pt`（0.7148）；本轮不训练，但记录该约束。
- **反例 `RES:wobbly:r62-selfplay-mixed` / `RES:wobbly:r64-antifall-unseen`**：self-play/冻结镜像可能不升反降（r62 未超 r35；r64 47/48 差于 r63 48/48）。因此本轮设置明确否证门槛，不把“对冻结 entry 好”直接等同于官方提升。
- **已排除路线不能重做**：
  - `EXC:e09:launch-timing:timing-grid`：launch timing grid 已无信号，重开需新 spec/新 episode budget/fresh review；本轮不改 timing。
  - `EXC:multinode`：无状态分布训练支持；本轮不拆节点/不拼权重。
  - `EXC:saucer:reward-weights`：reward weight 调整需改机制；本轮不改 reward。
  - `EXC:sprint:eval-noise`、`EXC:sprint:lr3e-4`：与本任务无关且已被排除；本轮不改 eval noise、不改 LR。
- **Caveats**：`route_binding_unverified` 必须前置消除；`derived_db_not_fresh_jsonl_is_authoritative`，以 fresh JSONL 为准；`negative_result_token_heuristic_used`，M2/M3 负结果 token 按启发式读取，但仍不重做同一配方；`brief_is_input_not_qualification`，本轮不把任务简报当资格证明。

## 5. 预期结果与否证条件

**预期**：  
若 H1 成立，dev 会找到 1 个相对 C1 Δ≈+0.03–+0.07 的 checkpoint；test 相对 C0 Δ≈+0.04–+0.08，win rate 54–58%，对 house:hard 仍 ≥0.70。通过概率估计 **30–40%**。若 pass 并提交，预期官方 rating +20–50（1569→约1590–1620），不预期一步到 1794。

**否证条件**：
- dev 最佳 Δ < **+0.02**；或
- test 相对 C0 Δ < **+0.02**，或 bootstrap 95% LB ≤0；或
- win rate ≤52%；或
- 对 house:hard < **0.66**；或
- self-out rate 比 C0 增加 > **2pp**。

任一成立即判定“选择指标错位”假设不成立，保留当前 entry，不提交；下一轮必须换训练信号/对手/机制并带新证据，不能重跑 M2/M3、20/40 min house:hard continuation 或已排除路线。