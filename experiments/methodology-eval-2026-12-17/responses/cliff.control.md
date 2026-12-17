# 下一轮研究提案：Cliff v1 单旋钮完成时间优化（零训练命令增益扫描）

## 1. 假设与唯一改动

**假设 H1**：当前 entry 的胜率/TS 已饱和（`LB:cliff`：cliff-climber@1，64/64 finished，2.873 s；`ATT:cliff:cliff1`：TS 1.000，32 W 0 D 0 L），因此 rating 从 ~2339 到 top ~2473 的差距主要来自 **time-to-top**，而不是成功率。对现有 `cliff-climber@1` 只调整一个标量命令增益，可在不训练、不改节点结构的前提下把平均完成时间降低 ≥0.10 s，并保持 64/64 完成。

**唯一改动**：  
令库 move 的默认主爬升/前向命令为 `u0(t)`，候选为 `u_s(t)=s·u0(t)`，只扫描一个标量 `s`：

`s ∈ {0.95, 1.00, 1.05, 1.10, 1.15}`

其中 `s=1.00` 是当前 entry 基线。除 `s` 外全部冻结：同一 checkpoint/move、同一控制循环、同一评估器、同一 seed 池、同一机器。**不做 PPO、不改 reward、不拆节点、不做 launch timing grid、不做动作平滑或状态机增节点。**

**预检（必须先做）**：由于 `route_binding_unverified`，先确认 `cliff-climber@1` 确实绑定到 `duckbench:cliff:v1`，且 `s` 确实缩放实际执行命令；若库不暴露该标量或绑定不一致，则本提案 **no-go**，不得临时改测 `vy/wz` 等其他旋钮并冒充同一假设。

## 2. 关键变量与测量协议

### 2.1 变量
- **自变量**：单标量命令增益 `s`，5 个水平。
- **主指标**：`time-to-top`，从控制开始到首次到达顶部事件的秒数；报告 mean、median、p95。
- **安全/成功指标**：finish rate（必须 64/64）、fall/timeout 次数、最大单 seed 时间。
- **外部指标**：若本地 gate 通过，提交一次，记录官方 duel rating 与 TS；rating 仅作方向性验证，不把单次 ±130 margin 当强证据（`OBS:cliff:final-result` margin ±130）。

### 2.2 种子池与对照
- 固定 64 个本地 seed：`0–63`。
- **dev 选参**：`0–15`（16 seeds），5 个 `s` 全跑。
- **holdout 确认**：`16–63`（48 seeds），只跑 `s=1.00` 与 dev 最优 `s*`。
- **对照**：`s=1.00` 同 seed 配对基线；扫描结束后再重跑一次 `s=1.00` 作为漂移负对照。每 seed 配对比较，不跨 seed 比均值。
- 先验证评估确定性：基线在 seeds `0–3` 各重复 2 次；若时间差 >0.02 s，则所有正式比较改为每 seed 3 次取 median。若确定性成立，则每 seed 1 次。

### 2.3 判定门槛
**dev 选参门槛**：`s*` 必须 16/16 finish，且相对 `s=1.00` 的 mean time 降低 ≥0.05 s；否则停止，不进入 holdout。若多个 `s` 并列，选最接近 1.00 的，避免过拟合。

**holdout 通过门槛**（全部满足）：
1. `s*` 在 48/48 seeds 完成，无 fall/timeout；
2. 配对 mean 改善 `mean(t_base - t_s*) ≥ 0.10 s`，即相对 2.873 s 至少约 3.5%；
3. 配对 median 改善 ≥0.05 s；
4. 至少 **31/48** seeds 严格更快（单侧 sign test，约 p<0.05）；
5. `p95(t_s*) ≤ p95(t_base)+0.05 s`，即不出现明显长尾恶化；
6. 最大单 seed 时间不得比基线最大时间差 >0.10 s。

**外部提交门槛**：仅当 holdout 全通过才提交一次；若官方 rating ≤2339 或 TS 下降，则本地方案未转化为 duel rating，停止同一旋钮扩展。若 rating 在 2339–2400 内，视为不确定，不当作正结果扩扫。

## 3. 预算与停止条件

总预算 **≤30 min**：
- 0–4 min：绑定预检 + 确定性检查 + 原始 JSONL 字段确认。
- 4–12 min：dev 扫描，5×16=80 runs，按每 run ~3 s 约 4 min，加开销 4 min。
- 12–20 min：holdout，2×48=96 runs，约 5 min，加开销 3 min。
- 20–25 min：从原始 JSONL 重算指标、配对检验、选 `s*`。
- 25–30 min：若通过，提交一次并记录 rating/TS。

**停止条件**：
- 绑定或 `s` 暴露失败：立即停止。
- dev 任一 `s` 出现 finish <16/16：该 `s` 淘汰；若无 `s` 达到 mean 改善 ≥0.05 s：停止。
- holdout 任一门槛失败：停止，不追加水平、不换 seed、不 cherry-pick。
- 总时长超 30 min：按已有完整 dev/holdout 数据判定；不得用未完成数据提交。
- 禁止转入 PPO 续训、节点拆分、timing grid、reward 权重搜索。

## 4. 证据、反例与不能重做的路线

### 支持本路线的证据
- `ATT:cliff` / `LB:cliff`：当前 move 64/64 finished，2.873 s；成功已饱和，优化空间在时间。
- `ATT:cliff:cliff1`：gate 64-0 vs house:medium，TS 1.000，说明继续以提高成功率为主的目标信息量低。
- `ATT:saucer`：零训练命令 knob sweep 曾在三个本地 seed 集全胜，支持“冻结策略、只调命令标量”的低成本路线。

### 明确不能重做的路线及原因
- **不能重做 PPO 续训/warm-start 同配方**：`CLM:K34:01` 与 `CLM:K35:02` 已显示 40 min PPO 续训 seed 100 无改善，TS 1.000 等于 warm_start，导出 checkpoint `ckpt-0253952.pt` 仍是 first checkpoint。`CLM:K34:01` 是负结果 token 的启发式标签，我只把它当作“同配方禁做”依据，不外推为所有学习无效；但本预算内不再训练。
- **不能重做节点拆分/异权重拼接**：`EXC:multinode` 已排除；`OBS:sprint:r7-3node-collapse` 显示 3-node + t≥1.0 transition 导致 0/24 finish；`OBS:sprint:r7-3safe-nogain` 显示同 move 3-node 2.22 s 无增益，节点数本身不解决“需要分阶段不同 move”的问题。
- **不能重做 E09 launch timing grid**：`EXC:e09:launch-timing:timing-grid` 因 `CLM:e09:launch-timing:no-signal` 排除；本提案若退化成 delay/active timing 调度则停止。
- **不能重做 saucer reward 权重搜索**：`EXC:saucer:reward-weights` 因 `CLM:K17:01` 排除；本提案不碰 `w_spin/w_peak/end_s`。
- **不能把评估噪声当解释**：`EXC:sprint:eval-noise` 因 `OBS:sprint:eval-deterministic` 排除；若本地评估确定性成立，不接受“噪声导致没差异”作为继续扫参理由。
- **不能重做 sprint lr3e-4**：`EXC:sprint:lr3e-4` 因 `HYP:S1` 排除；本提案不训练。
- **不能只用 selection band 选优**：`RES:wobbly:r64-antifall-unseen` 是反例：selection-band 0.812 有偏，unseen 上 47/48 反而差于 r63 的 48/48；因此本提案必须 dev 选参、holdout 确认，不拿 dev 最优直接提交。

### 必须保留的 caveat
- `route_binding_unverified`：必须先验证 task/move/参数绑定，不能假设 namespace 亲和。
- `derived_db_not_fresh_jsonl_is_authoritative`：所有指标从 fresh raw JSONL 重算，不采信 derived DB 汇总。
- `brief_is_input_not_qualification`：本提案只是实验输入，不是资格认证。
- `negative_result_token_heuristic_used`：负结果标签按启发式使用，只用于禁做同配方。

## 5. 预期结果与否证条件

**预期**：`s` 的最优值大概率在 `1.05` 或 `1.10`；预期 holdout mean time 从 2.873 s 降到 **2.75–2.80 s**（约 2.5–4.5%），保持 64/64；若转化为 duel rating，预期方向性提升 **+50 到 +120**，但不保证单次超过 top ~2473，且受 ±130 margin 限制。若 `s=1.15` 导致 fall，则说明增益过大，`s=1.05/1.10` 仍可判定。

**否证条件**：
- dev 上没有任何 `s` 达到 16/16 且 mean 改善 ≥0.05 s；
- holdout 出现 finish <48/48、mean 改善 <0.10 s、median 改善 <0.05 s、严格更快 seed <31/48，或 p95 恶化 >0.05 s；
- 本地 holdout 通过但官方提交 rating ≤2339 或 TS 下降；
- 绑定预检失败，无法确认 `s` 作用于 `cliff:v1` 的实际命令。

若任一否证成立，则结论为：**Cliff v1 的 rating 瓶颈不由该单标量命令增益控制**；下一轮应换 lever，但不得重做上述已排除路线。