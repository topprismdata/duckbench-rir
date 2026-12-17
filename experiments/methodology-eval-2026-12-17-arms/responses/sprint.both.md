## 提案：Sprint v6 下一轮实验——`fwd_clip 2.5→4.0` 的配对 15+15 min A/B

### 0. 起点校准与选择理由
- 以证据快照为准：当前可提交最佳是 S-N1 官方 `2.29 s`、本地 `2.2862 s`（`CLM:sprint:sn1:official`、`CLM:sprint:sn1:performance`），最近落地 `2.30 s`（`OBS:sprint:final-result-updated`）。任务简报中的 `~2.40 s`是旧平台，不作为本轮锚点；记录 `2.17 s`的缺口约 `0.12 s`。
- 首米杠杆仍开放（`HYP:e09:launch-timing:first-meter-lever`），但 E09 单腿动作相位网格已以 `NO_SIGNAL_IN_GRID` 关闭（`DEC:e09:launch-timing:closeout`、`CLM:e09:launch-timing:no-signal`），且全部 64/64 schedule seeds 在 `0.18–0.86 s` 内跌倒（`CEX:e09:launch-timing:phase-shift-lethal`）。重开 E09 需要新 spec、新 episode budget 和不同相位/不同杠杆；本轮不重做。
- 已有直接测量显示 `fwd clip 2.5` 在 sprint 中绑定：`term_max.progress=7.50` 每 iteration 达到，`terms.progress 5.29–6.12`，`vx 1.73–2.01 m/s`，因此 `2.5→4.0` 是合法单变量探针而非 no-op（`CLM:sprint:fwd-clip-binds`）。本轮选它，因为它不是已否证的早期加速惩罚、不是容量、不是 batch/env/终止、不是 LR、不是多节点拼接。

---

## 1. 假设与唯一改动（单变量）
**H-FWD4**：在当前最佳策略 S-N1 上，把前向进度奖励 cap 从 `2.5` 提到 `4.0`（`w_prog=3.0` 不变）会增加高速段的有效进度梯度，使 8–71 best-half 相对同起点、同种子、同时长的 `clip=2.5` 对照改善 `≥0.04 s`，且不增加 DNF。

**唯一改动**：
- 实验臂：`fwd_clip=4.0`
- 对照臂：`fwd_clip=2.5`
- 其余全部冻结：`w_prog=3.0`、`init=submissions/S-N1/last.pt`、`capP1` 配置、`256 envs`、`batch=16,384`、同 lr/adaptive-KL/critic、同训练 seed `925`、同 15 min、同 checkpoint/eval 协议。
- 不加入任何新奖励项、不调 `w_prog`、不调 `lr`、不调 `envs`、不调 fall 终止、不换网络宽度、不做多节点拼接。

**对照与归因**：
- 配对对照臂用于排除“额外 15 min 继续训练”的解释。
- 同训练 seed 与逐 episode 配对 eval 用于排除种子噪声。
- 前置冻结 rollout 探针用于确认 `clip=2.5` 在 S-N1 上仍绑定；若探针不绑定，直接停止，不消耗训练预算。

---

## 2. 关键变量与测量协议

### 2.1 前置探针（不更新参数，约 1 min rollout）
在 S-N1 上冻结策略跑短 rollout，记录：
- `term_max.progress` 是否达到 `7.50`；
- raw forward progress 超过 `2.5` 的 transition 比例；
- `terms.progress`、`vx`。

**停止前提**：若 raw progress 超过 `2.5` 的比例为 `0` 或 `term_max.progress < 7.45`，则 S-N1 上 cap 不绑定，H-FWD4 前提不成立，记录 `PREMISE_INVALID`，不进入训练。

### 2.2 训练臂与预算
- 对照臂：`clip=2.5`，15 min，seed 925，init S-N1，约 `16k steps/s × 900 s ≈ 14.4M steps`，约 `880` 次 PPO update（batch 16,384）。
- 实验臂：`clip=4.0`，同 15 min、同 seed、同 init、同步数级。
- 总训练预算：`15+15=30 min`，硬上限。若前置探针失败，训练预算为 0。

### 2.3 评价指标
- **主指标**：8–71 开发池 64 seeds 的 best-half mean（与历史榜单口径一致）。
- **强制全分布**：mean、median、P90、P95、worst、DNF 数、跌倒数；不得只报 best-half。
- **机制诊断**：每个 checkpoint 记录 `term_max.progress`、raw-progress 超 `2.5`/`4.0` 的比例、`terms.progress`、`vx`、`clip_frac`、`kl`、entropy、训练内跌倒率。
- **原始数据**：每 update 写 `log.jsonl`；每 eval seed 写 JSON：`{seed, finished, time_s, dnf, falls}`。执行前用 fresh `jsonl` 复核 config，派生库只作索引，不作为最终权威。

### 2.4 种子池与判定门槛
- 训练 seed：`925`（若已被占用则预注册 `926`，不得事后换）。
- 筛查池：8–71，64 seeds；两臂逐 seed 配对，报告配对差 `Δ = control_time - treatment_time` 的 bootstrap 95% CI（10k resamples）。
- 确认池：72–103，32 seeds，仅在筛查通过后读一次；不得用 8–71 的结果冒充独立确认。
- **筛查通过门槛**：
  1. `Δ_best_half ≥ 0.04 s`；
  2. 配对 bootstrap 95% CI 下界 `> 0.01 s`；
  3. treatment DNF `≤ control DNF + 1/64`；
  4. treatment full mean 不劣于 control `>0.02 s`，P90 不劣于 control `>0.05 s`。
- **确认门槛**：72–103 上 `Δ_best_half ≥ 0.03 s`、DNF `≤1/32`、worst `≤2.40 s`，才提交。
- 对照臂必须复现 S-N1 附近：若对照 8–71 best-half 落在 `2.29±0.03 s` 外，判 `CONTROL_DRIFT`，本轮不归因。

---

## 3. 预算与停止条件
- 总训练墙钟：`30 min`；两臂各 `15 min`；前置探针为冻结 rollout，不更新参数。
- Checkpoint：`5/10/15 min` 保存，但筛查只在 15 min 终点评分，避免多次看 8–71 后择优。
- 提前停止：
  - 前置探针不满足绑定条件 → 立即停止，`PREMISE_INVALID`。
  - 任一训练臂吞吐低于 `12k steps/s` 或 15 min 内 update 数 `<600` → 记录 `INCOMPLETE`，不比较。
  - 实验臂训练内跌倒率相对对照臂 `>2×` 且 `clip=4.0` 的 raw-progress 超 `4.0` 比例 `<1%` → 判 `OVERSPEED_WITHOUT_SIGNAL`，停止。
- 失败/中止样本必须保留 `log.jsonl` 与 eval JSON，不得删除历史。

---

## 4. 证据引用、反例与不可重做路线
- **采用依据**：
  - `CLM:sprint:fwd-clip-binds`：`clip 2.5` 绑定，`2.5→4.0` 是合法 S1 单变量，非 no-op。
  - `OBS:sprint:w30-init-r31_L4` / `OBS:sprint:w30-landed`：`w_prog=3.0 + init r31_L4` 20 min 在 `8:33` 达到 best `2.30 s`，说明 15 min 窗口足以观察该族杠杆的早期收益。
  - `CLM:sprint:sn1:official`、`CLM:sprint:sn1:performance`：当前最佳锚点 `2.29/2.2862`。
- **最强反证单列**：`CLM:PLATEAU:02` 指出从 sprintf80 出发，batch、envs、fall 终止、样本预算四个杠杆收敛到 `2.376–2.380` 平台。本轮不重做这四个杠杆；H-FWD4 是奖励 cap 绑定杠杆，且起点是 `2.29` 的 S-N1，不是 `2.38` 的 sprintf80 平台，因此不直接冲突。若实验只得到 `Δ<0.02`，则视为支持“该族也已平台”的反证。
- **不能重做及原因**：
  - E09 单腿相位网格：已 `NO_SIGNAL_IN_GRID`，64/64 schedule seeds 跌倒，`CEX:e09:launch-timing:phase-shift-lethal`；重开需新 spec/episode budget/不同杠杆。
  - 早期加速不足/加速惩罚：`HYP:S1` 已证伪，`CLM:K24:01`、`CEX:K24` 显示 2.42 且完赛下降；不能重做。
  - handoff finish：`CLM:K21:01` 仍 `2.41`，无增益；不能重做。
  - 容量/宽网络：`CLM:S3:04` 同奖励同起点 10 min 无增益；`OBS:S3:wide-probe` 从零宽网 5 min 0/16 完赛；不能重做从零宽网。
  - batch/envs/no-fall/sample 预算：`OBS:b64k-2.38`、`OBS:nofall-2.38`、`CLM:PLATEAU:02` 已覆盖，不能重做。
  - LR `3e-4`：`EXC:sprint:lr3e-4` 已排除；重开条件为换 KL/critic 配置，本轮不满足。
  - 跨任务权重：`CLM:K13:01` 失败；多节点/异权重拼接：`EXC:multinode` + `CLM:K21:01` 无状态分布训练支持；不能重做。
  - Arena 栈：`CLM:STACK:04/05` 等样本无优势且目标不对齐；不作为本轮路线。
  - E10 首米诊断：`DEC:e10:first-metre-campaign` 为零训练诊断，Stage B 在封闭清单下大概率不可执行；本轮不拿 E10 当训练杠杆。

---

## 5. 预期结果与否证条件
- **预期**：
  - 对照臂 8–71 best-half `2.29–2.31 s`，64/64 完赛；
  - 实验臂 `2.24–2.27 s`，`Δ=0.03–0.06 s`；
  - raw progress 超 `2.5` 的 transition 比例从基线非零降到更低，`terms.progress` 上升，`vx` 提高 `0.05–0.15 m/s`，DNF 不变。
- **支持假设**：满足第 2.4 节筛查门槛；随后在 72–103 确认通过，并提交；若官方 `<2.29 s`，记为相对当前最佳的有效改进。
- **否证条件**（任一即拒绝 `fwd_clip=4.0` 路线，不升级到 `6.0`）：
  1. `Δ_best_half < 0.02 s`；
  2. 配对 bootstrap 95% CI 下界 `≤0`；
  3. `clip=4.0` 未改变 `term_max.progress`/raw-progress 超 `2.5` 比例/`vx`，判 `NO_MECHANISM`；
  4. treatment DNF 比 control 多 `≥2/64`，或 worst `>2.40 s`；
  5. 仅 best-half 改善但 full mean 劣化 `>0.02 s` 或 P90 劣化 `>0.05 s`。
- **灰区**：`0.02 ≤ Δ < 0.04` 判 `INCONCLUSIVE`，不提交、不重跑同假设；除非新预算允许第二训练 seed，否则记录为未决并进入下一杠杆。

**证据治理注记**：快照有 `210` 个 evidence gaps，且 `brief_is_input_not_qualification`、`derived_db_not_fresh_jsonl_is_authoritative`、`negative_result_token_heuristic_used`；执行前须用 fresh `jsonl` 复核 `fwd_clip` 配置、S-N1 checkpoint 可达性与 8–71/72–103 池未被本轮前序消耗。