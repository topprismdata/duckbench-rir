## 研究提案：Wheel v2 接触连续性门控（Contact-Continuity Gating）

### 1. 假设与唯一改动

**假设**：当前 5.25 s 与记录 4.53 s 的差距，主要来自持续轮缘速度不足（0.66 vs 0.81 m/s，+23%）和轮内减速事件抵消加速（p05 −0.75 m/s²；均值 +0.11，净加速≈0），而不是轮缘奖励权重不够。改善足-轮接触连续性应提高持续轮速并降低减速事件，从而把 8–71 best-half 推到 ≤5.15 s。

**唯一改动**：只在 baseline reward（`REW:wheel:base`）的轮缘正向加速度项上乘接触连续性门控 `c_t`，不新增奖励项、不改任何权重：

`r_rim,t = w_rim * max(0, a_rim,t) * c_t`

`c_t=1` 当且仅当 t 时刻足-轮接触为真，且过去 3 个控制 tick 内无 contact-loss；否则 `c_t=0`。若环境不直接暴露 contact 标志，用冻结阈值 `|v_foot − v_rim| < 0.05 m/s` 作为接触代理，阈值不调。

**控制臂**：同一代码路径把 `c_t ≡ 1`，即完全 baseline reward。  
**固定项**：同一 init、同一训练种子 833、同一 12 min 步数、同一 `w_rim` 数值、同一 clip=0.8、同一终止/观测/动作/评估器。不重调 `w_rim`，不改 clip，不加 dense reward，不做 signed progress，不用 no-init warm30。

### 2. 关键变量与测量协议

- **自变量**：`c_t` 门控开/关（唯一变量）。
- **训练**：两臂各 12 min，seed 833；init 优先用当前最佳 `j923hn213ltn` checkpoint，若不可取则两臂同用 `r17_w741/last.pt`，不得跨 init 比较。按 22.3k steps/s 约 16M steps/臂。
- **评估主池**：8–71 共 64 seeds，确定性策略，30 s cap；主指标 `MET:wheel:best-half:v1`。0–7 只报告，不用于门禁。
- **对照**：同 init、同 seed、同 12 min 的 gate-off 臂；`j923hn213ltn=5.25 s` 与 `w30-from-r17=5.31 s` 只作外部参照，不作同预算主对照。
- **诊断**：seeds 8–13 共 6 episodes，逐 tick 记录 rim speed、rim acceleration 分布、contact-loss 事件率、deceleration 事件率（`a_rim < −0.25 m/s²` 连续≥2 tick）。
- **判定门槛**：
  - **PASS**：实验臂 8–71 best-half ≤5.20 s；配对 Δ=exp−control ≤−0.08 s 且 95% bootstrap CI 上限 <0；完成 ≥63/64；worst ≤7.54 s。
  - **STRONG**：≤5.10 s，且 rim speed ≥0.72 m/s、p05 acceleration ≥−0.60 m/s²、contact-loss 率比 control 降 ≥20%。
  - **FAIL**：实验臂 ≥5.25 s，或 Δ≥0，或 CI 含 0，或完成 <61/64，或 worst >10 s。
  - **INCONCLUSIVE**：5.20–5.25 s；不提交，只保留诊断，若机制指标方向正确再排确认跑。

### 3. 预算与停止条件

- 训练：2 臂 × 12 min = **24 min**，≤30 min 预算；约 32M steps 总量。
- 评估/诊断：≤6 min；若 64-seed 评估超时，先报 32-seed interim，但正式判定必须 64 seeds。
- 停止：12 min 到点即停；若 contact 标志不可用、checkpoint hash 不匹配、训练崩溃或 64-seed 评估不可完成，立即停止且不退回“调奖励权重”路线。

### 4. 引用证据、反例与不可重做路线

**支持本假设**：`CLM:W1:01` 轮缘 0.66 vs 0.81 m/s，差距是持续轮速而非计分/clip；`CLM:W1:02` 加速被同量级减速抵消，p05 −0.75，单纯增加切向加速奖励可能被往返抵消，需先改善接触连续性；`OBS:wheel:accel-balance` 均值 +0.11、p95 +0.84、p05 −0.75，净加速≈0；`OBS:wheel:rim-saturation` 当前 5.66 s 需 0.81 m/s；`OBS:wheel:final-result` 当前 5.25 s、worst 7.54 s。

**不能重做**：
- `CLM:wheel:wn1:regression` / `CLM:wheel:wn1:local`：`w_rim 20→30` 未改善（best-half Δ −0.0050 s，mean +0.1037，两臂均未超 init；本地 5.31 s），不再调该权重。
- `CLM:wheel:w50:no-improve`：`w_rim 30→50` 未改善（5.305 vs 5.318 vs init 5.281；CI [−0.437,+2.238] 含 0），不再调 `w_rim`。
- `RES:wheel:wn2:local` / `EXP:wheel:wn2`：signed progress 诊断 5.37 s，不重做。
- `OBS:wheel:dense-reward`：dense reward bundle 10 min gate 5.294 s，差于 5.25，不再加多奖励项/`fall_pen`/`w_smooth` 组合。
- `ATT:wheel:r31_wheel_fast20` / `CLM:K32:03`：clip 1.5 vs gentle 0.8 的 8–71 gate 5.31 s、worst 15.00 s，分支已停，不再改 clip。
- `OBS:wheel:w30-from-r17_w741` / `OBS:wheel:w30-not-submitted`：warm30 + no `--init` 20 min 5.31 s、后 1/3 无变化，不重做 no-init。
- 跨任务路线：`CLM:CROSS:01` 与 `SCP:hurdles:v4`、`SCP:steps:v4` 存在 shared_scope 冲突，且 `cross_task_reference_requires_review`，不直接移植 Hurdles/Steps 奖励权重。
- 已排除路线：`EXC:e09:launch-timing:timing-grid`（无信号）、`EXC:multinode`（无状态分布训练支持）、`EXC:saucer:reward-weights`（需改机制）、`EXC:sprint:eval-noise`、`EXC:sprint:lr3e-4`，本轮均不触碰。

**证据缺口处理**：`evidence_gaps_present`、`route_binding_unverified` 未清；开工前 2 min 用原始 jsonl 核对 contact 观测与 checkpoint hash，`brief_is_input_not_qualification`，不把派生库当最终权威。

### 5. 预期结果与否证条件

**预期**：实验臂 8–71 best-half 5.10–5.18 s，control 5.28–5.34 s，配对 Δ −0.10 至 −0.20 s；rim speed 0.70–0.75 m/s；p05 改善到 −0.65 至 −0.55；contact-loss 率降 20–30%；完成率不降。本轮目标是验证机制并把 5.25 推到 ≤5.15，不要求直接达到 4.53；若 ≤5.05 则进入下一轮冲记录。

**否证**：若实验臂 best-half ≥5.25 s、配对 Δ 的 95% CI 含 0、rim speed 仍 ≤0.68 m/s、p05 未好于 −0.70、contact-loss 率未降 ≥10%，或完成率/worst 明显退化，则拒绝“接触连续性是当前瓶颈”的假设；不提交、不调权重补救、不重开上述已停路线。