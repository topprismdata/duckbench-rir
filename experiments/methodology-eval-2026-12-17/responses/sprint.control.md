提案：Sprint v6 下一轮实验——首米势能奖励窗口（\(w_s=2.0\)）单变量 20 min 续训

## 1. 假设与唯一改动

**假设 H-S6-FM1**：当前 Sprint 的剩余瓶颈不是动作相位、容量、训练栈或 batch，而是**首米前向推进的信用分配密度不足**；在不改变步态相位、网络、环境数、batch、终止条件和其余奖励项的前提下，仅对前 0.5 m 增加势能型前向进度奖励，会降低 0→0.5 m 分段时间 ≥5%，并转化为 8-71 best-half ≤2.27 s。

**唯一改动**：在 `capP1.py` 奖励中增加一项势能型奖励塑形：

\[
\Phi(x)=w_s\cdot \frac{\min(\max(x,0),L)}{L},\quad L=0.5\text{ m},\quad w_s=2.0
\]

\[
r_{\text{shape}}=\gamma\Phi(x_{t+1})-\Phi(x_t)
\]

其中 \(x\) 与基础 progress 使用同一前向位移量，不新增观测；\(\gamma\) 保持训练配置原值。该项在 0.5 m 后为常数，不再给额外奖励。首 0.5 m 内最大额外回报为 +2.0，约为基础 progress 奖励 \(w_{\text{prog}}\times 0.5=1.5\) 的 1.33 倍，但只作用于首米窗口。

**固定不变**：`init=submissions/r31_L4/last.pt`，`seed=924`，`capP1.py`，`w_prog=3.0`，`fwd clip=2.5`，fall termination 不变，256 envs，batch 16,384，20 min，约 19.3M steps（按 OBS:sprint:w30-init-r31_L4 的 15,983 steps/s 估算）。**不调 lr、不调 batch、不调 envs、不改动作相位、不改网络宽度。**

对照组 C0 使用同一 init、同一 seed、同一 20 min、同一配置但 \(w_s=0\) 的已认证 checkpoint：OBS:sprint:w30-init-r31_L4，20 min 后 best 2.30 s、gate 2.304 s、worst 2.379 s、19.3M steps。C0 需用同一评价代码重新跑 fresh jsonl，避免 derived DB 口径漂移。

## 2. 关键变量与测量协议

**自变量**：仅 \(w_s\in\{0,2.0\}\)。主实验 \(w_s=2.0\)；C0 \(w_s=0\)。本轮不扫 \(w_s=1.0/4.0\)，避免多重比较。

**主指标**：DuckBench TS 8-71 best-half（64 seeds，30 s cap，DNF 记 30 s，按 MET:sprint:best-half:v1）。这是唯一门禁指标。  
**次指标**：8-39 board 口径；8-71 全分布 finish rate、worst、p90；首米 ledger：\(t(0\to0.5\text{ m})\)、\(t(0\to1.0\text{ m})\)、达到 \(v_x=1.5\) m/s 的时间、峰值 \(v_x\)、0.5 m 处 torso pitch、逐 seed 跌倒翻转；与 C0 做逐 seed 配对差和配对 95% CI。

**种子池**：评价门禁用 8-71（64 seeds）；8-39 用于 board 可比性和 checkpoint 选择；0-7 仅报告、不作门禁（依据 RES:omp_st_s2c:8_71 注：0-7 只有 8 seeds 且最容易）。训练主 seed 924；仅当主实验通过时，用剩余 10 min 跑 seed 925 同配置复现方向。

**checkpoint 选择规则**：只用 8-39 best-half 选 checkpoint，并列取较早；8-71 只做最终门禁，不用 8-71 选 checkpoint，防止 cherry-pick。  
**判定门槛**：  
- **成功**：8-71 best-half ≤2.27 s（比 C0 的 2.304 s 低 ≥0.034 s），64/64 完赛，worst ≤2.36 s，首米 \(t(0\to0.5\text{ m})\) 配对改善 ≥5%，跌倒 seed 数 ≤ C0。  
- **强成功**：≤2.25 s，且 \(t(0\to1.0\text{ m})\) 改善 ≥8%，全分布无 tail 退化。  
- **否证/拒绝**：≥2.29 s，或任意 DNF，或首米改善 <2%，或跌倒 seed 数比 C0 多 ≥3。  
- **不确定**：2.27–2.29 s 且首米改善 2–5%；不自动晋级，需新 spec，不在本轮加预算。

## 3. 预算与停止条件

**总训练预算 ≤30 min**：  
1. 20 min 主实验 \(w_s=2.0\)，seed 924。  
2. 在 8:33 checkpoint 做一次 8-39 临时评价；若 8-39 best-half >2.33 s 或跌倒 seed 数 > C0+3，立即停止，不再训满 20 min。  
3. 20 min 结束做 8-71 门禁评价。若主指标 ≥2.29 s，停止，不跑 seed 925；剩余时间只做 C0 fresh 重评和首米 ledger，不用于调参。  
4. 若主实验 ≤2.27 s 且 64/64，或首米改善 ≥8% 且时间 ≤2.29 s，用剩余 10 min 跑 seed 925 同配置复现；要求 seed 925 ≤2.29 s 且首米改善 ≥3%，否则标记 seed-sensitive，不晋级。  
5. 总训练不超过 30 min；不延长、不扫 \(w_s\)、不混入 batch/envs 变量。

评价本身不计训练预算，但总墙钟控制在 30 min 训练 + ≤10 min 评价。所有最终数字用 fresh jsonl，不引用 derived DB。

## 4. 已提供证据、反例与不能重做的路线

- **不能重做 E09 单腿动作相位 timing grid**：CLM:e09:launch-timing:no-signal、CEX:e09:launch-timing:phase-shift-lethal、DEC:e09:launch-timing:closeout、EXC:e09:launch-timing:timing-grid。8 个 schedule、64/64 schedule seeds 均在 0.18–0.86 s 内跌倒，未产生首米信号；更小、更早或不同相位的 timing shift 也须新 spec 和新 episode budget，本轮不做。E09 confirm pool 16-39 未消耗，本轮也不碰。
- **不能重做早期速度不足惩罚/accel penalty**：CEX:K24、CLM:K24:01、HYP:S1。惩罚早期速度实测 2.42 且完赛下降；本实验是**正向前向位移势能奖励**，不是速度惩罚，但若失败，首米奖励/惩罚类路线在本 spec 下关闭。
- **不能重做容量/栈路线**：HYP:S3 已否证 capacity/stack 主因；CLM:S3:04 宽网络同奖励同起点 10 min 无增益；OBS:S3:wide-probe 从零 5 min 0/16；OBS:S3:null-test 无噪声复制是对称 null test；CLM:STACK:04/05 Arena 等样本不优于 kit 且目标不对齐。本轮不扩宽、不 net2wider、不换 Arena。
- **不能从 2.41 平台起点做 batch/envs/rollout 平扫**：CLM:PLATEAU:01 明确 flat-start arms 按构造读 null；CLM:PLATEAU:02 batch、envs、fall 终止、样本预算四杠杆收敛到 2.376–2.380；OBS:b64k-2.38、OBS:ctl128-2.41 也支持 batch 16k 饱和。本轮用有斜率的 r31_L4 起点，不扫 batch。
- **不能重做 handoff finish**：CLM:K21:01、RES:fin18:local；finish 组合仍 2.41，无增益。
- **不能重做跨任务权重**：CLM:K13:01、TRA:policy-steps-hurdles；wheel/hurdles 不迁移。
- **不能重做节点拆分/多节点拼接**：EXC:multinode、CLM:K21:01；无状态分布训练支持，不复做。
- **不能只把 LR 调到 3e-4**：EXC:sprint:lr3e-4 明确排除，除非先改 KL/critic 配置；本轮 lr 固定。
- **不能走 scratch 长训**：CLM:SCRATCH:01 从零 165 min 才 2.50，外推到 2.17 需 8 h+，超出 30 min 预算，本轮不做。
- **口径约束**：`brief_is_input_not_qualification`、`derived_db_not_fresh_jsonl_is_authoritative`；最终 gate 必须 fresh jsonl，不能拿历史派生库当门禁。

## 5. 预期结果与否证条件

**预期若 H-S6-FM1 为真**：首米 \(t(0\to0.5\text{ m})\) 配对下降 5–10%，\(t(0\to1.0\text{ m})\) 下降 4–8%，8-71 best-half 落在 2.26–2.28 s，64/64 完赛，worst ≤2.36 s，8-39 约 2.26–2.28 s，全分布 p90 不恶化。若到 2.25 s，则相对 2.30 s 基线回收约 0.05 s，占 2.30→2.17 缺口的约 38%；若到 2.27 s，回收约 23%。这将是 HYP:e09:launch-timing:first-meter-lever 的首个训练侧正证据，可进入下一轮 30 min 组合实验。

**否证条件**：  
1. 8-71 best-half ≥2.29 s，且首米 \(t(0\to0.5\text{ m})\) 改善 <2%：首米奖励信用分配假设被否证，不能在本 spec 下继续调 \(w_s\)。  
2. 首米 split 改善 ≥5% 但总时间 ≥2.29 s：说明首米 ledger 与总时间不因果或存在后程补偿，first-metre reward 路线降级。  
3. 出现任意 DNF，或 worst >2.36 s，或跌倒 seed 数比 C0 多 ≥3：奖励塑形破坏步态，立即拒绝，不做 \(w_s\) 救援扫。  
4. seed 925 复现失败（>2.29 s 或首米改善 <3%）：标记 seed-sensitive，不晋级。  
5. 若主实验 2.27–2.29 s 且首米改善仅 2–5%：判为不确定，本轮不加预算；下一轮只能走新 spec 的 `initial_posture` 或 KL/critic 配置，不重开 E09 timing grid。