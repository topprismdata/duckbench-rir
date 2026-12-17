# Sprint v6-E11 提案：`fwd_clip` 2.5→4.0 的配对 12+12 min 续训

## 0. 基线校正与假设
证据库中可审计的当前最佳是 **S-N1 本地 2.2862 s / 官方 2.29 s**（`CLM:sprint:sn1:*`、`RES:sprint:sn1:official`）；r31_L4 为 2.31 s，最终提交为 2.30 s。2.40 s 是 sprintf80 平台旧口径（`CLM:PLATEAU:02`）。本提案以 S-N1 为 init，目标先破 **2.27 s**，2.17 s 作为长期锚点。

**H-E11（单变量）**：Sprint 的 `fwd_clip=2.5` 正在绑定高速段进度奖励（`CLM:sprint:fwd-clip-binds`：`term_max.progress=7.50`，`terms.progress=5.29–6.12` 约为 cap 的 75–80%，`vx=1.73–2.01 m/s`）。只把 `fwd_clip` 从 **2.5 提到 4.0**，不改变 `w_prog=3.0`、终止、网络、PPO 超参、init、seed，可让高速步态获得更大梯度，12 min 内使 8-71 best-half 相对配对对照改善 **≥0.02 s**。

**唯一改动**：`fwd_clip: 2.5 → 4.0`。其余全部固定。

## 1. 关键变量、测量协议、门槛与对照
- **训练臂**：  
  - C 臂：`capP1.py` + `w_prog=3.0` + `fwd_clip=2.5` + `--init submissions/sn1/last.pt` + seed 925 + 256 envs + batch 16,384 + 12 min。  
  - T 臂：同 C，唯一改 `fwd_clip=4.0`。  
  - 两臂同 init hash、同 seed、同机、同代码 hash；执行前校验 init hash，若 S-N1 ckpt 不可读则整轮取消，不用 r31_L4 替换以免改变 init 变量。
- **评价种子池**：  
  - 筛选：`8-39`，32 seeds，仅用于 6 min 早停，不用于挑 checkpoint。  
  - 主判定：`8-71`，64 seeds，`EPR:local-8-71` best-half 口径；`0-7` 只报告不 gate（`RES:omp_st_s2c:8_71` 已注明 0-7 是最易池且从不用作 gate）。  
  - 每臂只取 **12 min 最后一个 checkpoint** 做 8-71，禁止按 8-71 挑 checkpoint。
- **指标**：主指标 8-71 best-half；副指标 8-39 best-half、worst seed、DNF 数、median/p90 尾部；机制日志 `term_max.progress`（期望≈12.0）、`terms.progress` 均值（期望较 5.29–6.12 提升≥10%，即≥6.5）、`vx` 均值（期望≥1.90 或较基线 +0.05 m/s）、`clip_frac`、`kl`、entropy。
- **判定门槛**：  
  - G1：T 臂 8-71 **64/64 到达 torso_reach≥4.5 m**，DNF=0。  
  - G2：`C_besthalf - T_besthalf ≥ 0.020 s`，且 `T_besthalf ≤ 2.266 s`（对 S-N1 2.286 的绝对门槛）。  
  - G3：T 臂 worst seed ≤2.34 s。  
  - G4（机制有效性）：`term_max.progress ≥11.9`，且 `terms.progress` 均值≥6.5 或 `vx` 均值≥1.90；若 G4 不成立则视为实现 no-op/奖励未变，不作为负结果。  
  - 6 min 早停：T 的 8-39 best-half 若比 C 同 6 min 差 >0.01 s，或 T 出现 DNF>0，或机制项无上升，停止 T。
- **对照**：C 臂是同 init、同 seed、同 12 min 的配对对照；另用冻结 S-N1 8-71 评价作 sanity，不把历史 w30 当主对照。

## 2. 预算与停止条件
- 训练预算：C 12 min + T 12 min = **24 min**；smoke 1 min；总训练 ≤25 min，硬上限 30 min。  
- 评价预算：先 8-39 两臂；仅当 T 通过 8-39 筛选才跑 8-71 两臂；64 episodes×2 约 5 min 墙钟，不计入训练预算。  
- 停止：6 min 早停条件触发即停；12 min 后按 G1–G3 判定；**不 seed shopping、不按 8-71 重选 checkpoint、不追加第 3 臂**。  
- 若 G1–G3 通过：提交官方；若仅 Δ∈[0.01,0.02) 或 DNF=1–2：记为 inconclusive，不提交、不宣称；若 Δ<0.01 或 DNF>2：关闭 `fwd_clip` 路线。

## 3. 证据、反例与不能重做的路线
- **本提案依据**：`CLM:sprint:fwd-clip-binds` 明确 `fwd_clip=2.5` 绑定，`term_max.progress=7.50`，`terms.progress=5.29–6.12`，`vx=1.73–2.01`，并判定 `2.5→4.0` 是合法 S1 单变量、非 no-op。  
- **不能重做**：  
  - 加速惩罚：`CEX:K24`、`CLM:K24:01`、`HYP:S1` 已证伪，实测 2.42 且完赛下降。  
  - 单腿 launch timing 相位网格：`CEX:e09:launch-timing:phase-shift-lethal` 全 64 schedule seeds 在 0.18–0.86 s 跌倒，`CLM:e09:launch-timing:no-signal`、`DEC:e09:launch-timing:closeout` 关闭为 NO_SIGNAL_IN_GRID；`EXC:e09:launch-timing:timing-grid` 的 reopen 需要新 spec、新 episode budget、fresh review，不能重跑同一网格。  
  - 节点拆分/异权重拼接：`CLM:K21:01` handoff finish 仍 2.41；`EXC:multinode` 需“有状态分布训练支持”才可重开。  
  - saucer 的 `w_spin/w_peak/end_s`：`EXC:saucer:reward-weights` 需改角动量/接触机制，不能只调权重。  
  - LR 3e-4：`EXC:sprint:lr3e-4` 仅在换 KL/critic 配置后才可重开。  
  - 容量/宽网络：`HYP:S3` 已证伪；`CLM:S3:04` 同奖励同起点 512 vs 1024 为 2.410 vs 2.416；`OBS:S3:null-test` net2wider 无噪声复制是 null test；`OBS:S3:scratch-wide` 宽网从零 5 min 不能走。  
  - batch/envs：`CLM:PLATEAU:02` 四个杠杆收敛到 2.376–2.380；`CLM:PLATEAU:01` 从 2.41 平台起跑 10 min 的 batch/envs/rollout 臂按构造读 null，不能重做。  
  - 从零训练：`CLM:SCRATCH:01` 165 min 仅 2.50，被 10 min 微调臂支配。  
  - Arena 栈：`CLM:STACK:04/05` 等样本 5M 为 2.45 差于 kit 2.42，且目标不对齐。  
  - 跨任务权重、handoff finish、accel penalty 均已有负结果，不重做。  

**证据口径 caveat**：brief 是输入不是资格；以 fresh jsonl 为权威，derived DB 仅索引；负结果 token heuristic 可能漏项，故本提案不把“未列出的负结果”当作未排除路线。

## 4. 预期结果与否证条件
- **预期**：T 臂 8-71 best-half **2.25–2.28 s**，C 臂 2.28–2.30 s；Δ=0.02–0.04 s；`term_max.progress` 从 7.50 升到约 12.0，`vx` 均值升到 ≥1.90。成功概率按现有绑定证据估 35–45%。  
- **支持 H-E11**：G1–G3 全过，且 G4 方向一致；则 `fwd_clip` 绑定是限制之一，进入 2-seed 复核并提交。  
- **否证 H-E11**：`C_besthalf - T_besthalf <0.01 s`，或 T 的 8-71 DNF>0，或 6 min 内 `term_max.progress` 未升到 11.9/`vx` 无上升。则“提高 fwd clip 可释放高速段奖励并加速”为假；关闭 `fwd_clip` 路线，不再在 sprint 上重试该族。  
- **边界结果**：Δ∈[0.01,0.02) 或 T 通过速度但 worst seed >2.34：判 inconclusive，不提交；下一轮转 `DEC:e10:first-metre-campaign` 的零训练首米诊断（Stage A-I/A-II），不新造训练干预族。