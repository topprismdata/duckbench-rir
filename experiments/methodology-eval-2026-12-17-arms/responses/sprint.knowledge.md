# Sprint v6 下一轮研究提案：S-FC4（`fwd_clip 2.5→4.0` 的配对 15 min 续训）

## 1. 假设与唯一改动

**基线校正**：按证据库，当前可复核最佳资产是 **S-N1：本地 best 2.2862 s，官方 2.29 s，16/16 完赛**；不是 brief 中的 2.40 s。记录锚点为 **~2.17 s**，缺口约 **0.116 s**。若组织方只认 2.40 资产，则 init 改为 `r31_L4`（2.31 s），门槛按该 init 重算；本提案优先用 S-N1。

**假设 H-FC4**：当前 Sprint 策略的 `fwd_clip=2.5` 已绑定，抬到 **4.0** 会减少前向进度奖励饱和，使高速段获得更大有效梯度，从而缩短首米和全程时间；该收益不来自动作相位改动。

**证据**：`CLM:sprint:fwd-clip-binds` 显示 `term_max.progress=7.50` 每 iteration 达到，`terms.progress 5.29–6.12`（约 75–80% cap），`vx 1.73–2.01 m/s`；因此 `2.5→4.0` 是合法单变量，不是 no-op。

**唯一改动**：
- A 对照：`fwd_clip=2.5`
- B 处理：`fwd_clip=4.0`
- 其余全部冻结：init=S-N1 best ckpt；`w_prog=3.0`；256 envs；`n_steps=64`；batch=16,384；奖励项、fall 终止、PPO clip、Adam、adaptive KL、resume append 全部同 S-N1；A/B 同训练种子（S-N1 记录种子，若为 924 则 924）。

## 2. 关键变量与测量协议

**训练变量**：
- 自变量：`fwd_clip ∈ {2.5, 4.0}`
- 训练臂：A/B 各 **15 min**，同 init、同 seed、同超参、同评价代码。
- 记录每 iteration：`term_max.progress`、`terms.progress` 均值、`fwd_cap_hit_fraction`（达到 `w_prog×clip` 的 env 比例）、PPO `clip_frac`、`vx`、fall 数、episode 长度。

**评价协议**：
- 主指标：本地 8–71（64 seeds）**best-half mean time to `torso_reach >= 4.5 m`**；DNF 记 30.0 s。
- 中间筛：8–39（32 seeds），t=0、7.5、15 min 各一次；最终只用 8–71 做权威判定。
- 不 gate 0–7（最易池，只报告）。
- 次级指标：full median/p90、finish 率、fall 数、**首米 0→1 m 时间**、首米 vx、`fwd_cap_hit_fraction` 变化。
- 基线：开跑前用同一评价代码重评 S-N1，得到 `T0_8-71`；A/B 均相对该 T0 报 Δ。

**判定门槛**：
- **通过/继续**：B 的 8–71 best-half **≤2.266 s**（相对 S-N1 2.286 至少 −0.020 s），且 **B 比 A 再快 ≥0.020 s**，64/64 完赛，fall 数 ≤ baseline+1，首米不慢于 baseline。
- **强信号**：B **≤2.24 s** 且首米 ≤ baseline−0.03 s；才可宣称开始接近 2.17 缺口。
- **失败/关闭**：B−A 改善 **<0.015 s**，或 8–71 完赛 <64/64，或 fall 数 > baseline+2，或 `fwd_cap_hit_fraction` 相对 A 未下降 ≥30%，则 `fwd_clip` 路线关闭。
- 训练 n=1/臂；证据库 run 间 sd≈0.001–0.01，0.020 s 门限 >2sd；若 |Δ| 在 0.015–0.020 之间判“不定”，不宣称。

## 3. 预算与停止条件

- 训练总预算：**2 臂 × 15 min = 30 min**，硬上限；评价不计入训练预算但复用固定 8–39/8–71 协议。
- 5 min 检查：若 B 的 `fwd_cap_hit_fraction` 未比 A 低 ≥30% 相对值，判机制 no-op，停止 B。
- 7.5 min 检查：若 B 的 8–39 best-half >2.34 s 或 <32/32 完赛，停止 B。
- 任一臂前 7.5 min 出现 >2 个新 fall（8–39），停止该臂并记失败。
- 15 min 到点即停；不追加 run。若 A 相对 T0 自身改善 >0.03 s，视为 base drift，需用 A 作同轮对照，不能拿历史 S-N1 直接比。
- 不进行额外超参搜索、不换 seed 重跑、不在本轮合并第二个改动。

## 4. 已提供证据/反例/排除路线：不能重做及原因

- **H-S1 / CEX:K24 加速惩罚**：实测 2.42 且完赛下降；早期加速不足假设已证伪，不能重做加速惩罚。
- **E09 单腿 launch timing 网格**：8 schedules × 8 seeds 全部在 0.18–0.86 s 内跌倒，64/64 schedule seeds 无完赛；`DEC:e09` 已关闭为 `NO_SIGNAL_IN_GRID`，相位移动在首米差异出现前就破坏步态；不能重开该网格。
- **batch/envs/rollout 类杠杆**：`CLM:PLATEAU:01/02` 显示从 2.41 平台起 10 min 的 kit/arena 臂均无改善；`OBS:batch16k` 与 `OBS:b64k-2.38` 显示 16k batch 已饱和；`OBS:ctl128-2.41` 等墙钟等样本对照已排除预算混杂。不能再用 batch/envs/rollout 重测平台。
- **容量/宽网络**：`HYP:S3`、`CLM:S3:01–04`、`OBS:S3:*` 显示宽网络从零 5 min 不能走、net2wider 是函数保持的 null test、同奖励同起点宽网络 10 min 无增益；不能重做容量臂。
- **跨任务权重**：`CLM:K13:01` wheel/hurdles 失败；不能复用跨任务权重。
- **handoff finish / 节点拆分拼接**：`CLM:K21:01` handoff finish 仍 2.41；`EXC:multinode` 节点拆分/异权重拼接在无状态分布训练支持下不能重做。
- **奖励权重微调**：`EXC:saucer:reward-weights` 的 `w_spin/w_peak/end_s` 调整已排除；本轮只动 `fwd_clip`，不碰这些权重。
- **Arena 栈**：`CLM:STACK:01–05` 显示 Arena 等样本 5M → 2.45，目标与 DuckBench TS 不对齐；不能再用 Arena 栈替代 kit。
- **从零长训**：`CLM:SCRATCH:01` 165 min 仅 2.50，斜率衰减 45×，今日被 10 min 微调臂支配；不能重做从零路线。
- **LR 3e-4**：`EXC:sprint:lr3e-4` 已排除；除非换 KL/critic 配置，不能重做。
- **E10 首米诊断**：不在本轮新造动作相位/力度干预；E10 的 `initial_posture` 可行性未验证，且 E09 已封。本轮只测奖励 cap，不重开 E09。

## 5. 预期结果与否证条件

**预期机制**：B 的 `fwd_cap_hit_fraction` 应从接近 1.0 降到 <0.5；`terms.progress` 均值上升 0.5–1.0；`vx` 上升 0.03–0.08 m/s；首米时间下降 0.01–0.03 s；8–71 best-half 下降 0.01–0.04 s。**预计本轮大概率只关闭缺口的 10–35%，不直接到 2.17**；它是“是否值得把下一个 30 min 投到 fwd-clip 扩展”的因果筛选。

**成功**：B ≤2.266 且优于 A ≥0.020，64/64，fall 不增；强成功 B ≤2.24。  
**否证**：若 B 的 cap-hit 未下降，或 B−A <0.015，或完赛/fall 变差，则 `fwd_clip` 饱和不是 2.17 缺口的主因；关闭该路线，下一轮转向 E10 首米损失项诊断或 `initial_posture` 可行性，而不是继续调 `fwd_clip/w_prog`。  
**证据纪律**：`evidence_gaps_present=210`，开跑前以 fresh jsonl 核对 S-N1 checkpoint、当前 `fwd_clip`、`w_prog`、seed 与评价协议；derived DB 不作为权威，brief 是输入不是资格认定；负结果 token 启发式已使用，不能把“未检索到”当作“已证伪”。