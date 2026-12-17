## 1. 假设与唯一改动（单变量）

**假设 H1**：当前最佳策略 P0（榜单约 **4.67 s**，记录 **4.11 s**）尚未到达续训平台期；在完全相同的环境、奖励、超参、观测/动作空间和训练实现下，从 P0 再续训 **22 min 墙钟**（最终只取最后 checkpoint，不做 checkpoint 择优）可使本地 **8-39 盲测 best-half** 至少改善 **0.10 s**，且不增加尾部失败数。

**唯一改动**：训练时长/续训量：P0 的 **0 min 额外续训 → 22 min 额外续训**。  
其余全部冻结：reward、LR、KL/critic 配置、batch、seed、环境版本、动作空间、评测脚本、30 s 上限、best-half 定义均不变。  
**不做的第二改动**：不调 reward 权重，不换 LR，不做 checkpoint 选择，不做跨任务初始化，不做多节点/权重拼接。

## 2. 关键变量与测量协议

**主指标**：`8-39` 盲测 32 种子的 **best-half mean episode time**（秒，越低越好），与 P0 同种子配对比较。  
**次指标/风险指标**：全分布 median、mean、P90、P95、max、失败率/超时率、失败种子集合。  
**种子池纪律**：
- **8-39 = 唯一盲测确认池**，只评一次，用于门槛判定；
- **0-7 = 只报告，不做门槛**（最容易池，8 seeds）；
- **8-71 = 不用于本轮选 checkpoint**；仅可在结果出来后做段次排序/历史对照，不作为提交依据；
- **server hidden 24**：仅当本地门槛通过后提交，不参与本地调参。

**对照**：P0 冻结 checkpoint，在同一评测窗口、同一 30 s cap、同一 evaluator 下，与 P1 在 **8-39 同 32 种子配对**。若 P0 的 8-39 冻结结果缺失，则在 8 min 评测预算内先重测 P0；否则本轮标 `INCOMPLETE`，不提交。

**判定门槛（预先冻结）**：
- 成功：`Δ = mean(P0_8-39) - mean(P1_8-39) ≥ 0.10 s`，且配对 bootstrap 10,000 次得 **95% CI 下限 > 0.03 s**；
- 尾部不退化：P1 失败数不高于 P0，且绝对失败数 ≤ **2/32**；P90 不得比 P0 差超过 **0.20 s**；
- 若 Δ 在 `0.03–0.10 s` 或 CI 跨 0：判为弱/不确定，不提交；
- 若 Δ < 0.03 s：否证 H1。

**测量工具/原始数据**：每 episode 写 JSONL：`seed, checkpoint_hash, success, time_s, timeout, evaluator_version, lock_id`；聚合脚本固定版本；训练与评测互斥，启用运行时资源锁，禁止并发 eval/sim。

## 3. 预算与停止条件

- **训练**：硬墙钟 **22 min**；按本机 P90 地板速率 `4.75 s/iter × 1.05 = 4.99 s/iter`，预算约 **264 iterations** 下限；若实际更快，仍以 22 min 墙钟为上限，不追加 iteration。
- **评测**：**8 min**；只跑 8-39 的 P0/P1 配对，必要时加 0-7 报告。总实验 **≤30 min**。
- **停止/无效条件**：
  - 出现 NaN、KL > P0 前 100 update 均值的 5×、entropy < 0.05：停止，记 `INVALID`；
  - 连续 3 min 实测 > 6.5 s/iter 或检测到并发 eval/sim：停止并记 `INVALID`，不归因于 H1；
  - 到 22 min 立即停训，只评最后 checkpoint；不因中途指标好看而换 checkpoint。
- **不重跑基线**：不重跑 t0/s2/s2b。依据 `RES:chain:spend`：t0 40.5 + s2 38.3 = 78.8 min，s2b 215 min；这些只复现已知 5.71，本轮不占预算。

## 4. 证据引用、反例与不可重做路线

| 证据/反例/排除项 | 对本方案的影响 |
|---|---|
| `CLM:K26:03`：续训段 s2c 把本地 8-71 从 5.867 推到 5.257，续训仍在支付 | 支持“续训 22 min”作为唯一改动；但不把 8-71 当门槛 |
| `CLM:K26:budget`、`RES:chain:spend` | 本轮只做假设段，不重跑 t0/s2/s2b 基线 |
| `CLM:K26:tail`、`RES:tail:s2c`：s2c 全分布 median 5.442、P90 5.713、P95 30、4/64=6.2% 未完赛；best-half 隐藏尾部 | **最强反证**：续训可能只改善 best-half 而恶化尾部。因此失败数/P90 与均值共同门槛；必须报全分布 |
| `CLM:K26:select`、`RES:select:pick`：8-71 选 checkpoint 反而差于 kit 导出（6.529 vs 6.563/6.606/6.632） | 不做 checkpoint 择优；8-39 只读一次；8-71 不用于选择 |
| `CEX:K26:iowrite`、`CLM:K25:iowrite`：checkpoint 写盘不是掉速主因，已取代 | 不花预算优化 IO/写盘/checkpoint 频率 |
| `CEX:K26:rate`、`CLM:K25:rate`、`CLM:K26:rate`：18.4× 来自污染单点；干净约 1.83 s/iter，长跑稳态 2.27–2.67 | 不按单点 sps 排预算；按 P90 4.75×1.05 保守排 22 min |
| `CLM:K26:interference`、`RES:rate:interference`：agent 并发 eval 是主要掉速源 | 训练/评测互斥，资源锁；否则记 INVALID |
| `CLM:K13:01`、`TRA:policy-steps-hurdles`：跨任务权重复用在 wheel/hurdles 失败；Steps policy 不转移 | 不用 wheel/hurdles 权重初始化，不把跨任务迁移当改进路线 |
| `CLM:CROSS:01` 与 `CLM:K17:01/K18:01` 在 `SCP:hurdles:v4` 有 shared-scope 冲突 | 只把 CROSS:01 当方法论线索，不用其数值直接推断 Steps |
| `EXC:multinode`（节点拆分/异权重拼接） | 绑定未验证，且重开条件“有状态分布训练支持”不满足；本轮不做 |
| `EXC:saucer:reward-weights`（w_spin/w_peak/end_s） | 绑定未验证且属跨任务待判；重开条件“改机制（角动量/接触）”不满足；不做 reward 权重扫描 |
| `EXC:sprint:lr3e-4`（REW:sprint:fast + LR_FIXED=3e-4） | 绑定未验证；重开条件“换 KL/critic 配置后”未满足；不换 LR，不重做该路线 |

`evidence_gaps_present` 与 `route_binding_unverified` 的处置：pending exclusions 只作风险提示，不继承为本任务证据；若 P0 的 8-39 冻结基线缺失，先同窗重测 P0，仍缺失则标 `INCOMPLETE`，不提交、不宣称改进。

## 5. 预期结果与否证条件

**预期**：若 H1 成立，P1 在 8-39 上相对 P0：
- best-half 从 B0 降到 **B0 − 0.10~0.18 s**；若 B0≈4.67，则 P1≈**4.49–4.57 s**；
- median 同向改善，P90 不差于 P0+0.20 s；
- 失败数 ≤ **2/32**，不新增失败种子；
- 通过后才提交 hidden 24；hidden **<4.67** 才称“超过当前最佳”，**<4.11** 才称“破记录”。

**否证条件（任一即否证/不提交）**：
1. `Δ < 0.03 s`，或配对 bootstrap 95% CI 下限 ≤ 0；
2. `Δ ≥ 0.10 s` 但失败数增加 ≥1 个种子或 P90 恶化 >0.20 s：判为“以尾部换均值”，不提交；
3. 训练出现 NaN/KL 爆炸/资源锁违规：记 `INVALID`，不归因于 H1；
4. 22 min 内无法完成 8-39 配对评测：记 `INCOMPLETE`，不把未完成当负结果。

本轮结束后无论正负，回写 `RUN`、`EV`、`RES`，若否证则登记为续训平台期反例；不删除历史。