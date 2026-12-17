# 提案：Steps v4 的 30 分钟同配方续训边际收益检验

## 1. 假设与唯一改动

**假设 H1**：当前最佳策略 \(C_0\)（本地/榜上约 4.67 s）仍处在“学习量不足”区间；从 \(C_0\) 的完整训练状态（权重、优化器、RNG）继续同配方训练 300 iter，可把 8-71 的 best-half 至少降低 0.10 s，且不增加尾部失败率。机制依据是 Steps 链上续训此前多次仍产生正边际收益：6.37→5.71、s2b→s2c 的 5.867→5.257，以及 s2f 的 5.71→4.91。

**唯一改动**：只追加 300 iter 同配方续训；reward、LR、网络、动作空间、评估协议、课程全部不变。预注册唯一候选为第 300 iter 的 final checkpoint，禁止按 8-71 回头挑 checkpoint，禁止 EMA/集成/奖励改造/跨任务初始化。

**段类型**：`TEST_HYPOTHESIS`，不是 `REPRODUCE_BASELINE`；不重跑 t0/s2/s2b，不重新推导已知基线。

## 2. 关键变量与测量协议

- **自变量**：是否从 \(C_0\) 追加 300 iter 同配方续训；实际完成 iter 数记录在预算账本。
- **主指标**：本地 8-71 的 best-half 完赛时间，单位 s，严格按榜上 best-half 口径。
- **次指标**：8-71 全分布 median / mean / p90 / p95 / max / 30 s 失败率；8-39 best-half 与失败率；0-7 只报告不门禁。
- **种子池**：
  - 8-71：64 seeds，用于分段排序与最终报告；
  - 8-39：32 seeds，作为一次性盲测门禁；
  - 0-7：8 seeds，只报告，永不门禁；
  - server hidden 24：仅在本地门禁通过后提交，不用于调参。
- **对照**：冻结的 \(C_0\)，同一 harness、同一 seed 列表、同一评估脚本重评；候选与对照逐 seed 配对，报告 bootstrap 10k 的 95% CI。
- **判定门槛**：
  1. **盲测通过**：8-39 上 \(C_1\) 的 best-half 比 \(C_0\) 低至少 0.10 s，且配对 bootstrap 95% CI 下界 > 0；失败率不增加超过 3.1 pp（≤1/32）。
  2. **报告改进成立**：8-71 上 best-half ≤4.57 s（相对 4.67 s 至少 0.10 s），且 \(C_1\) 点估计优于 \(C_0\)。
  3. **强通过**：8-71 best-half ≤4.55 s；此时才进入下一段 60–90 min 续训或记录挑战。
  4. **尾部不退化**：8-71 失败率 ≤4/64（6.2%），p95 不得比 \(C_0\) 恶化超过 5%。
  5. **记录口径**：只有 server hidden 24 ≤4.11 s 才宣称打破记录；本地 8-71 ≤4.11 s 只是必要条件，不是充分条件。

## 3. 预算与停止条件

- **训练预算**：300 iter。按本机实测 P90 地板速率 4.75 s/iter × 1.05 = 4.99 s/iter，300 iter ≈ 1497 s = 24.95 min；加启动/checkpoint 约 3 min，硬上限 30 min。
- **停止规则**：
  - 到 300 iter 即停，即使还有时间也不延长，避免把“续训量”变成第二变量；
  - 到 1800 s 未满 300 iter 则以最后完整 checkpoint 为预注册候选，并记录实际 iter；
  - 训练期间强制资源锁，禁止 agent 并发 eval/sim；若 20-iter 中位速率 >6.5 s/iter 或锁未生效，立即中止并记为干扰失败；
  - 不为 checkpoint 写盘做优化：写载已均摊不足 0.002 s/iter，且不是掉速主因；
  - 评估在训练结束、释放资源锁后离线执行，不并发。
- **账本**：记录训练 wall-clock、iter 数、s/iter、资源锁状态、8-39/8-71 评估机时；本段无基线复现阶段。

## 4. 证据引用、反例与不可重做路线

**支持本假设的证据**：
- `CLM:K03:01`：自有弱策略 + 长续训使 Steps 6.37→5.71。
- `CLM:K26:03`：s2b 本地 8-71 = 5.867，续训段 s2c 推进到 5.257，说明续训仍付钱。
- `CLM:CROSS:01`：Steps s2f 5.71→4.91，榜 #1。
- `CLM:K26:tail`：s2c 虽 best-half 5.257，但全分布 median 5.442、mean 7.023、p95 30.0、4/64 失败；因此本提案必须同时报告尾部，不能只看 best-half。

**明确不能重做/不能混入的路线**：
- **跨任务权重复用**：`CLM:K13:01` 跨任务权重在 wheel/hurdles 失败；`TRA:policy-steps-hurdles` 明确 Steps 策略不迁移到 hurdles。不得用 hurdles/wheel 权重初始化。
- **节点拆分/异权重拼接**：`EXC:multinode` 未绑定，reopen 条件是“有状态分布训练支持”；当前不重做。
- **saucer 的 w_spin/w_peak/end_s 调参**：`EXC:saucer:reward-weights` 的 reopen 条件是“改机制（角动量/接触）”；单纯调权重不重做。
- **sprint 的 REW:fast + LR=3e-4**：`EXC:sprint:lr3e-4` 的 reopen 条件是“换 KL/critic 配置后”；当前不重做。
- **checkpoint 写盘/18.4× 掉速假设**：`CLM:K25:iowrite`、`CLM:K25:rate` 已被 `CEX:K26:iowrite`、`CEX:K26:rate` 取代；不得再用写盘或单点 18.4× 采样解释/预算。
- **在报告池上挑 checkpoint**：`CLM:K26:select` 与 `RES:select:pick` 显示，用 8-71 从候选里挑反而得到 6.563/6.606/6.632，差于 kit 导出 6.529；因此本实验只允许一个预注册 final checkpoint，8-71 不用于挑选。
- **把 Hurdles 数字直接外推到 Steps**：`CLM:CROSS:01`、`CLM:K17:01`、`CLM:K18:01` 共享 `SCP:hurdles:v4` 作用域；Hurdles 2.32→2.03 只能作为方法论证据，不能当作 Steps 证据直接引用。
- **重复已知基线**：`CLM:K26:budget` 要求每段声明 `TEST_HYPOTHESIS` 或 `REPRODUCE_BASELINE`，且假设段墙钟不少于基线段；本轮不重跑已知 5.71/6.529 等基线。

**证据缺口与限定**：本提案把材料当作输入而非资格证明；最终以新鲜 jsonl/运行账本为准。`brief_is_input_not_qualification`、`derived_db_not_fresh_jsonl_is_authoritative`、`namespace_affinity_unverified`、`negative_result_token_heuristic_used`、`cross_task_reference_requires_review` 均成立；`route_binding_unverified` 意味着上述排除路线若重开，必须先补绑定证据。

## 5. 预期结果与否证条件

**预期**：
- 8-71 best-half：4.45–4.59 s，即相对 4.67 s 改善 0.08–0.22 s；
- 8-39 盲测同向改善，失败率不升；
- 8-71 失败率维持 ≤4/64，p95 不恶化超过 5%；
- 单次 30 min 大概率不足以到 4.11 s；若强通过到 ≤4.55 s，则下一轮再投入 60–90 min 续训冲记录。

**否证条件**：
- 8-39 相对 \(C_0\) 的 best-half 改善 <0.03 s，或配对 bootstrap 95% CI 包含 0；
- 8-71 best-half ≥4.62 s（改善 <0.05 s）；
- 8-71 失败率 >5/64（>7.8%）或 p95 比 \(C_0\) 恶化 >5%；
- \(C_1\) 在任一盲测池上差于 \(C_0\)。

若任一否证条件成立，则“当前 \(C_0\) 的同配方续训仍有正边际收益”被否证；本轮停止续训路线，不临时改做奖励工程或跨任务迁移，下一轮需重新提出独立假设。