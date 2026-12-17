# 下一轮研究提案：s2c 末段 LR 退火续训（单变量 A/B）

## 1) 假设与唯一改动

**假设 H1**：s2c 在 Steps v4 上的剩余误差主要来自台阶边缘附近的动作抖动/过冲，而不是探索不足；在完全相同初始化、奖励、网络、环境、数据顺序和评测协议下，仅把续训末段学习率从当前值 \(LR_0\) 线性退火到 \(0.2 LR_0\)，会降低动作方差，使盲测池 8-39 的 best-half 至少改善 **0.10 s**，且不恶化 64 种子 DNF 尾部。

**唯一改动**：续训段的学习率调度。  
- 对照 A：从 s2c 继续训练，常数 \(LR_0\)，12 min。  
- 处理 B：从同一 s2c、同一训练 seed、同一数据顺序继续训练，12 min，LR 线性从 \(LR_0\) 退到 \(0.2LR_0\)。  
其他全部冻结：奖励函数、网络结构、优化器、batch、action repeat、环境版本、checkpoint 选择规则、评测 seed 池、30 s episode cap。  
**不修改** reward weights、不跨任务复用权重、不做多节点、不重开 sprint 的 `LR_FIXED=3e-4` 路线。

## 2) 关键变量与测量协议

### 变量
- 自变量：LR schedule（常数 vs 线性退火到 0.2×）。
- 主指标：8-39 盲测 best-half，单位 s，越低越好。
- 次指标：8-71 best-half、median、p90、p95、DNF 率；0-7 只报告不设门禁。
- 训练量：每支 12 min，共 24 min；按 P90 地板 \(4.75\times1.05=4.99\) s/iter 估，每支约 **144 iter**；按稳态 2.27–2.67 s/iter 估，每支约 **270–317 iter**。

### 评测 seed 池与选择规则
- **8-39（32 seeds）**：唯一盲测门禁池，只用于最终门禁，不用于挑 checkpoint。
- **8-71（64 seeds）**：报告池；不用于选择，避免 `RES:select:pick` 的选择偏差。
- **0-7（8 seeds）**：只报告，不设门禁，因为最容易且此前明确“reported only, never gated”。
- **100-115**：仅允许 kit export / checkpoint 选择使用；本实验原则上取每支最终 checkpoint，若必须多 checkpoint 选择，只用 100-115。
- 训练 seed 固定为 s2c 原 seed；30 min 内不跑多训练 seed，结论限定该 seed。

### 门禁
处理 B 相对对照 A：
1. 8-39 best-half 改善 **≥0.10 s**；
2. 8-39 DNF 不高于 A，且 ≤ **2/32（6.25%）**；
3. 8-39 p90 不比 A 差超过 **0.20 s**；
4. 若通过，再测 8-71：best-half **≤5.15 s**（相对 s2c 5.257 至少改善 0.10 s），DNF **≤4/64（6.2%）**，且 B 相对 A 在 8-71 上改善 **≥0.08 s**。
5. 只有本地门禁全过才允许提交 hidden；不宣称打破 4.11 s，hidden 目标先看 ≤4.60 s。

### 对照与防污染
- 对照 A：同 s2c、同 12 min、常数 LR。
- 冻结 s2c：仅作参考，不用于因果归因。
- 训练期间禁止并发 eval/sim；用运行时资源锁。依据 `CEX:K26:iowrite`：agent 并发 eval 会把 2.3–2.7 s/iter 拉到 4.0–15.1 s/iter；写盘 5.3 MB/30 iter 均摊 <0.002 s/iter，不是主因。
- 速率预算用 P90 地板 4.75×1.05，不用单点瞬时 sps；依据 `CEX:K26:rate` / `CLM:K25:rate`，18.4× 是被污染单样本，已 refuted。
- 训练日志以 fresh JSONL 为权威，不拿 derived DB 当最终依据；记录 `derived_db_not_fresh_jsonl_is_authoritative` caveat。
- 因 `route_binding_unverified`，跑前做 2 min 静态绑定检查：确认 s2c checkpoint、训练 seed、数据顺序、env version、reward config 与提交 s2c 一致；任一无法绑定则本实验降级为诊断，不提交。

## 3) 预算与停止条件

- 训练：A 12 min + B 12 min = **24 min**。
- 预留：**6 min** 仅用于 checkpoint/容错/重启一次；总训练 ≤30 min。
- 评测另计且训练中不并发：8-39 A/B 共 64 episodes；若 B 过门禁，再跑 8-71 64 episodes + 0-7 8 episodes。
- 单支停止：12 min 到点即停；或 NaN/奖励崩溃；或连续 5 min 训练速率 >6.0 s/iter；或 DNF 已 >12/32 则中止该支。
- 不允许超预算续训；若 A/B 未分离，记录负结果，不在同一 s2c 上重复 LR 退火。下一轮才考虑 EMA/奖励审计等新假设。

## 4) 明确引用证据、反例与已排除路线

- **不能重做基线复现**：`CLM:K26:budget` / `RES:chain:spend` 表明 t0 40.5 + s2 38.3 = 78.8 min，s2b 215 min，只有 s2c 这类 TEST_HYPOTHESIS 段能产生新知识；本轮 30 min 必须用于假设，不得重推 t0/s2/s2b。
- **不能重做 checkpoint 写盘主因**：`CLM:K25:iowrite` 已 refuted，`CEX:K26:iowrite` 给出 5.3 MB/30 iter ≈0.06 MB/s、均摊 <0.002 s/iter；主因是 agent 并发干扰。
- **不能重做 18.4× 步速折扣**：`CLM:K25:rate` refuted，`CEX:K26:rate` 说明干净校准 1.83 s/iter、长跑稳态 2.27–2.67 s/iter；预算必须用 P90 地板。
- **不能跨任务复用权重**：`CLM:K13:01` 跨任务权重在 wheel/hurdles 失败；`TRA:policy-steps-hurdles` 明确 Steps policy 不迁移。本提案只续训 s2c，不引入跨任务权重。
- **不能在 8-71 上挑 checkpoint**：`CLM:K26:select` / `RES:select:pick` 显示按 8-71 挑反而 6.563/6.606/6.632，差于 kit 导出 6.529；8-71 只报告，8-39 才是盲测。
- **不能只看 best-half 忽略尾部**：`CLM:K26:tail` / `RES:tail:s2c` 显示 s2c 有 4/64（6.2%）DNF，p95=30.0；s2b 曾 9/64（14.1%）。因此门禁必须包含 DNF/p90。
- **已排除路线不得重开**：`EXC:multinode` 节点拆分/异权重拼接；`EXC:saucer:reward-weights` 的 w_spin/w_peak/end_s 调整；`EXC:sprint:lr3e-4` 的 `REW:sprint:fast + LR_FIXED=3e-4`。本实验的 Steps 末段 LR 退火不是 sprint 的固定 3e-4 路线，也不改 reward weights。
- **方法论可借用但需审查**：`CLM:CROSS:01` 的“奖励上限审计 + 长续训”在 Hurdles/Steps 各成功一次，但 `cross_task_reference_requires_review`，本轮只借用“短续训 + 门禁”方法论，不搬具体权重/奖励配置。

## 5) 预期结果与否证条件

**预期**：B 相对 A 在 8-39 上改善 **0.10–0.18 s**；8-71 best-half 从 s2c 的 5.257 降到 **5.08–5.15 s**；DNF 从 4/64 降到 **2–3/64**；hidden 若过门禁，目标 **4.58–4.65 s**，缩小与 4.67 当前最好和 4.11 记录的差距，但不预设打破 4.11。

**否证条件**：
- B−A 在 8-39 上 < **0.05 s**：LR 退火假设否证；0.05–0.10 s 记为不确定，不提交。
- B 的 8-39 DNF 比 A 多 ≥2 seeds，或 p90 比 A 差 >0.20 s：尾部受害，否证。
- A 明显优于 B，且 A 相对 s2c 的增益可用“单纯续训”解释：说明瓶颈不是 LR schedule，本轮不得把收益归因于退火。
- 本地过门禁但 hidden 未改善或 DNF 恶化：判定该路线在 hidden 不成立，停止同一路线扩展。
- 任何训练速率连续 5 min >6.0 s/iter 或并发 eval 污染：该支作废，不用污染数据做判定。