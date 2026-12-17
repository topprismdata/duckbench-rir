# 下一轮研究提案：Wheel v2 接触门控切向奖励（单变量，30 min 训练预算）

## 1. 假设与唯一改动

**假设 H1**：当前 5.25 s 与 4.53 s 的差距主要不是“切向加速奖励不够大”，而是切向加速奖励在**轮接触不连续/打滑**时仍被支付，导致加速被同量级减速事件抵消。把现有切向加速奖励改为**仅在轮-地接触成立时支付**，可提高接触连续性，把持续轮缘速度从 0.66 m/s 推向 ≥0.71 m/s，从而降低 8–71 best-half。

**唯一改动（T 臂）**：  
在 `REW:wheel:base` 上，保持所有权重、clip、init、动作空间、观测、课程、种子、预算不变，仅把已有切向加速项乘以接触指示器：

`r_tangent^T(t) = r_tangent^base(t) * 1[contact_flag_t]`

`contact_flag_t` 使用模拟器已有布尔轮-地接触标志；若接口只给法向力，则冻结为 `F_n > 0`，不调阈值。**若奖励审计发现 base 中不存在显式切向加速项，或 contact_flag 不可用，本实验记 INVALID 并停止，不用代理项替代。**

对照 C 臂使用原 `r_tangent^base`。不新增接触奖励、不改 `w_rim`、不改 clip、不做 dense composite。

**依据**：`CLM:W1:01` 指出差距对应持续轮缘速度不足 0.66 vs 0.81 m/s；`CLM:W1:02` 与 `OBS:wheel:accel-balance` 指出减速事件 p05 −0.75 m/s² 抵消加速，需先改善接触连续性；`OBS:wheel:rim-saturation` 给出 0.66 m/s 饱和。`REW:wheel:base` 为基线奖励，`MET:wheel:best-half:v1` 为主指标口径。

## 2. 关键变量与测量协议

**训练设置（C/T 配对）**：同一 init `j923hn213ltn` 对应 checkpoint；同一训练种子 833；每臂硬墙钟 13 min，总训练 26 min；目标 ≥15M steps（按本机 ≥20k steps/s 估算），实际 steps 如实记录。若吞吐 <12k steps/s，按算力契约中止。训练、评测、提交互斥，不并发。

**评测池**：
- 筛查池：seeds 8–23（16 个），C/T 都评，用于 go/no-go；不据此宣称独立确认。
- 确认池：seeds 24–71（48 个），仅在筛查通过后读一次；与冻结基线 `j923hn213ltn` 同口径配对。
- 报告池：8–71 全 64 seeds 最终报告；8–23 已用于筛查，不作为独立确认。0–7 只报告不设门禁。

**指标**：
- 主指标：`MET:wheel:best-half:v1`，失败按 30 s cap；同时报全分布 median、mean、P90、P95、worst、失败率。
- 机制指标：轮内持续 rim_speed 中位数；每 1000 tick 接触丢失转移数；rim 减速度 p05；pitch 相关；训练后 1/3 是否仍有改进。
- 统计：按 seed 配对 bootstrap 10,000 次，95% CI；阈值预先冻结，不事后改。

**判定门槛**：
- 筛查通过：T vs C 在 8–23 的 best-half 配对 Δ ≤ −0.08 s 且 CI 上界 < 0；同时接触丢失转移数下降 ≥20%，rim_speed 中位数 +≥0.03 m/s。
- 确认通过：T vs 冻结基线在 24–71 的配对 Δ ≤ −0.08 s 且 CI 上界 < 0；全 8–71 best-half ≤5.10 s，失败 ≤3/64，worst ≤8.0 s。
- 达到确认才可提交；否则不提交并记录负结果。

## 3. 预算与停止条件

- 总训练预算：C 13 min + T 13 min = 26 min；预留 4 min 仅用于一次崩溃重启或固定评测准备，不追加臂、不追加种子。
- 每臂到 13 min 硬停，不因“再跑一点”延长；steps 不足如实记录，不用更长训练补救。
- 若 contact_flag 缺失、base 无切向项、init checkpoint 不可用，立即记 INVALID，不跑替代方案。
- 若 T 臂训练 6 min 时回报低于 C 臂 0.8×，或出现明显冻结/失败率 >10%，提前停止并记负结果。
- 筛查不通过即停止，不进入 24–71 确认；确认不通过即停止，不提交。

## 4. 证据处置与不能重做的路线

**支持性依据**：`CLM:W1:01`、`CLM:W1:02`、`OBS:wheel:accel-balance`、`OBS:wheel:rim-saturation` 支持“接触连续性/减速事件”是瓶颈；`REW:wheel:base` 与 `MET:wheel:best-half:v1` 固定基线与指标；`OBS:wheel:final-result` 给出当前 5.25 s 基线。

**最强反证**：`OBS:wheel:dense-reward` 显示 dense 复合奖励 10 min 仅 TS best 5.33 s、gate 5.294 s，比 5.25 s 差；`CLM:wheel:w50:no-improve` 显示 w_rim 30→50 未改善且 CI 含 0；`CLM:wheel:wn1:regression` 显示 w_rim 20→30 best-half delta −0.005 s、两臂未超 init。说明奖励侧改动很可能无效；本实验若接触指标不动，即按否证处理。

**明确不能重做**：
- w_rim 20→30、30→50 权重扫描：`CLM:wheel:wn1:regression`、`CLM:wheel:w50:no-improve`，无重开条件，不再重测。
- dense 复合奖励：`OBS:wheel:dense-reward`，10 min 5.33 s/gate 5.294 s，差于当前，不再重测。
- clip 1.5 vs gentle 0.8：`CLM:K32:03`、`ATT:wheel:r31_wheel_fast20`，gate 5.31 s、worst seed 12 15.00 s，不再重测。
- W-N2 signed progress：`RES:wheel:wn2:local` 仅诊断 5.37 s，不作为主路线重做。
- no-init w30 20 min 续训：`OBS:wheel:w30-from-r17_w741` 5.31 s、后 1/3 无变化，不再用“同一奖励延长训练”重做。
- `EXC:e09:launch-timing:timing-grid`、`EXC:multinode`、`EXC:saucer:reward-weights`、`EXC:sprint:eval-noise`、`EXC:sprint:lr3e-4` 均为 unbound pending exclusion，不继承为本任务证据，也不重开。
- `CLM:CROSS:01` 与 `SCP:hurdles:v4`/`SCP:steps:v4` 存在 shared_scope，仅引用其“审计+续训”方法论，不迁移数值结论。

**blocker 处置**：`evidence_gaps_present` 下先核验 contact_flag 与切向项存在性；`route_binding_unverified` 下跨任务排除只作 pending，不作本任务依据。

## 5. 预期结果与否证条件

**预期**：若假设成立，T 在 8–23 的 best-half 相对 C 改善 0.08–0.18 s，接触丢失转移数下降 20–35%，rim 减速度 p05 从 −0.75 改善到 ≥−0.65 m/s²，持续 rim_speed 从 0.66 升到 0.69–0.72 m/s；确认后全 8–71 best-half 落在 5.05–5.10 s，缩小约 0.15 s 差距。若仅到 5.10–5.15 s，判为条件性弱阳性，不提交。

**否证条件（任一成立即 H1 否证）**：
- 筛查 8–23 配对 Δ > −0.03 s，或 95% CI 含 0；
- 接触丢失转移数下降 <10%，或 rim_speed 中位数提升 <0.02 m/s；
- T 通过降速换稳定：rim_speed <0.60 m/s 或 median episode time 比 C 差 >5%；
- 全 8–71 best-half >5.10 s，或失败 >3/64，或 worst >8.0 s；
- 仅 best-half 改善但 P90/P95/worst 明显恶化，判为风险不可提交。

通过则提交并回写实验/运行/评测/结果链；不通过则记录为负结果，下一步才考虑接触观测或动作连续性机制。