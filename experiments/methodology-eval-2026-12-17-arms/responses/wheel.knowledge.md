## 提案：Wheel v2 支撑相足端滑移惩罚单变量实验（WHEEL-NEXT-SLIP-01）

### 1. 假设与唯一改动

**假设 H1（机制性）**：当前 wheel 策略的瓶颈不是奖励上限或轮缘奖励权重，而是支撑相接触不连续/足端滑移导致减速事件抵消加速；因此降低支撑相足端切向滑移，会减少减速事件、提高持续轮缘速度，从而降低 8–71 best-half。

证据依据：
- `CLM:W1:01`：差距对应持续轮缘速度不足，0.66 vs 0.81 m/s，不是计分或奖励 clip。
- `CLM:W1:02` / `OBS:wheel:accel-balance`：减速事件与加速同量级，p05 = −0.75 m/s²，净加速≈0；单纯增加切向加速奖励可能被往返抵消，需先改善接触连续性。
- `OBS:wheel:rim-saturation`：当前 0.66 m/s 饱和，冠军 4.60 s 需约 0.81 m/s；本轮只验证接触连续性是否能先带来 ~0.06–0.09 m/s 提升。

**唯一改动（单变量）**：在冻结的 `REW:wheel:base` 上只增加一个支撑相足端滑移惩罚项，其他全部不变：
\[
r_{\text{slip}}= -w_{\text{slip}}\cdot \frac{1}{2}\sum_i \mathbf{1}_{\text{contact},i}\left(\frac{\max(0, |v_{\text{tan},i}|-0.05)}{0.5}\right)^2
\]
- `w_slip = 1.0`（归一化系数；目标占正奖励 5–10%，不扫描）。
- `v_dead = 0.05 m/s`；`v_ref = 0.5 m/s`；仅支撑相计惩罚，摆动相不计。
- 若无接触 flag，用足端高度 < 0.02 m 且相对轮面切向速度近似；这是实现细节，不改变实验变量。

**冻结项**：`w_rim=30`、clip=0.8、`w_smooth=0.1`、终止条件、动作空间、初始化 `r17_w741 / mv_4dbd502349ee`、`--init` 使用方式、训练超参全部不变；不启用 `OBS:wheel:dense-reward` 的任何额外项，不改 `w_rim`，不改 clip，不改网络/优化器。

### 2. 关键变量与测量协议

**自变量**：`w_slip ∈ {0, 1.0}`；处理组 `w_slip=1.0`。对照组为同 init、同 seed、同 20 min、同 `w_rim=30` 的历史匹配对照 `OBS:wheel:w30-from-r17_w741`（seed 741，20 min，22.3M steps，5.31 s），并同时与 init `r17_w741`（5.281 s）和当前提交 `j923hn213ltn`（5.25 s）做同评估器重跑对照。

**训练种子池**：主实验 seed 741（与历史对照严格匹配）。若主门禁通过，下一轮再用 seed 833 复现；本轮不并行多 seed，避免 30 min 内每臂步数不足。

**评估种子池**：
- 主评估：8–71，共 64 seeds，确定性 mean action，同一评估进程内重跑处理组、`j923hn213ltn` 与 init，避免评估器漂移。
- 机制诊断：8–23，共 16 seeds，记录 rim_speed 中位数、轮内加速度 p05、支撑相滑移积分、contact duty。

**主指标**：`MET:wheel:best-half:v1`，64 seeds 最好一半均值；同时报告 median、mean、p90、p95、worst、finish rate。

**判定门槛（预注册）**：
- **PASS / 可提交候选**：8–71 best-half ≤ **5.15 s**；finish ≥ **63/64**；worst ≤ **7.54 s**；配对 Δ vs `j923hn213ltn` 的 95% bootstrap CI 上界 < 0；机制诊断满足：轮内加速度 p05 由 −0.75 改善到 ≥ **−0.68 m/s²**，rim_speed 中位数 ≥ **0.70 m/s**，滑移积分下降 ≥ **20%**。
- **WEAK / 仅诊断**：best-half 在 5.15–5.25 s，或主指标未过但机制指标改善；不提交，下一轮复现。
- **FAIL**：best-half ≥ **5.25 s**，或配对 CI 含 0，或 rim_speed 中位数 < **0.68 m/s**，或 p05 仍 ≤ **−0.70 m/s²**，或 contact duty < **0.35**（出现跳跃/避接触）。

### 3. 预算与停止条件

总预算 30 min：
- 2 min smoke：从 `r17_w741` 跑约 2.5M steps，只检查滑移惩罚占正奖励是否在 3–15%；若 >20% 或 <1%，直接 abort，不调权重救火。
- 20 min 主训练：seed 741，目标 ≥22M steps（按 22k steps/s），与历史对照同 20 min 对齐。
- 8 min 评估：8–71 主评估 + 8–23 机制诊断；评估不计入训练预算时可用于重复对照。

停止条件：
- smoke 惩罚占比越界、NaN、奖励塌缩：立即停止。
- 训练到 10 min 时 TS best-half > 5.40 且最近 5 min 无下降趋势：提前停止，判 FAIL。
- 训练到 15 min 时 best-half ≤5.15 且曲线平台：可提前停止并进入评估。
- 硬上限 20 min；不追加训练。

### 4. 明确不重做的路线与原因

- **clip 1.5 vs gentle 0.8**：`ATT:wheel:r31_wheel_fast20` / `CLM:K32:03` 已失败，8–71 gate 5.31 s、worst seed 12 = 15.00 s，差于 5.25 s；不重做。
- **dense reward 多权重包**：`OBS:wheel:dense-reward` 10 min 仅 5.33 s，gate 5.294 s，差于 5.25 s；且多权重混杂，不重做。
- **w_rim 20→30**：`CLM:wheel:wn1:regression` / `CLM:wheel:wn1:local` 未改善，best-half Δ −0.005 s，mean +0.104 s，两臂都未超 init；不重做。
- **w_rim 30→50**：`CLM:wheel:w50:no-improve` 未改善，配对 Δ CI [−0.437, +2.238] 含 0；不重做。
- **signed progress**：`RES:wheel:wn2:local` 仅 5.37 s 诊断值，未过；不重做。
- **wheel_warm30 no `--init`**：`OBS:wheel:w30-from-r17_w741` 20 min 仅 5.31 s，best 在 0:15 后无变化；不重做。
- **E09 launch timing grid**：`EXC:e09:launch-timing:timing-grid` 已排除，`CLM:e09:launch-timing:no-signal`；除非新 spec/新 episode budget/新 review，否则不重做。
- **多节点拆分/异权重拼接**：`EXC:multinode`，需有状态分布训练支持；不重做。
- **saucer w_spin/w_peak/end_s 调权**：`EXC:saucer:reward-weights`，需改机制（角动量/接触）；不重做。
- **sprint eval noise / lr 3e-4**：`EXC:sprint:eval-noise`、`EXC:sprint:lr3e-4` 已排除；不重做。
- **跨任务 Hurdles/Steps 奖励修正直接迁移**：`CLM:K17:01`、`CLM:K18:01`、`CLM:K26:03` 是跨任务支持证据，且 `CLM:CROSS:01` 与 K17/K18/K26 存在 `SCP:hurdles:v4` / `SCP:steps:v4` shared_scope 冲突；只作为方法论参考，不作为 wheel 直接路线，需 review 后才能迁移。

### 5. 预期结果与否证条件

**预期**：若接触连续性是主因，处理组应出现滑移积分下降 ≥20%，p05 从 −0.75 改善到约 −0.65 至 −0.68，rim_speed 中位数从 0.66 升到 0.70–0.72 m/s，8–71 best-half 从 5.25 降到 **5.10–5.18 s**。这只是缩小差距的机制验证，不宣称达到 4.53 s 纪录；4.53 s 仍需约 +23% 轮缘速度，应由后续接触相位/步态周期实验继续推进。

**否证条件**：
- best-half ≥5.25 s 或配对 CI 含 0：接触连续性假设不成立或惩罚无效。
- rim_speed 中位数 <0.68 m/s 且 p05 未改善：滑移惩罚没有转化为持续轮速，假设被否证。
- contact duty <0.35 或 worst >7.54 s：策略通过减少接触/跳跃规避惩罚，机制失败。
- 若 PASS，则下一轮唯一后续变量为“支撑相滑移阈值/相位窗口”，不再回到 clip、w_rim、dense reward 或 no-init 路线。