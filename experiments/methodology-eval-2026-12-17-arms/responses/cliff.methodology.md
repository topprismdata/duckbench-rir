# Cliff v1 duel 下一轮 30 分钟预注册实验：动作采样温度减半（SCREENING_ONLY）

## 1. 假设与唯一改动（单变量）

**当前事实**：Cliff v1 duel 当前 entry rating ≈2339，top ≈2473，差距 134。榜单只说明当前成绩，不说明失败机制。

**假设 H1**：当前 entry 在 Cliff v1 的主要损失来自崖边/攀爬阶段的动作随机抖动导致跌落或反复横跳；将推理时动作采样温度减半，可降低方差、减少 catastrophic fall，从而提高先到顶概率和相对 entry 的 duel 胜率。  
**竞争假设 H0**：当前瓶颈是探索不足而非方差；降温会导致停滞，top-reach 下降。

**唯一改动**：  
- 基线：冻结当前 entry 的完整配置，`temp_multiplier = 1.0`。  
- 变体：仅将 `temp_multiplier` 从 `1.0` 改为 `0.5`，即 `T_variant = 0.5 × T_base`。  
- 其余全部冻结：模型权重、prompt/策略、动作解析器、最大步数、duel 对手生成逻辑、episode cap、硬件、并发度、评测脚本、随机种子注册表。  
- **若基线配置不可读、`T_base=0` 或温度参数不存在，本实验判 INVALID，不换替代变量。**  
- 不训练、不微调、不改 reward、不改动作空间、不改 episode cap。

## 2. 关键变量与测量协议

**任务/版本**：Cliff v1 duel，冻结同一环境快照与同一评测 harness；记录 snapshot hash 与 config hash。基线 config hash 与变体 config hash 必须只差 `temp_multiplier`。

**对照**：同一 seed 下，冻结 entry（`temp_multiplier=1.0`）vs 变体（`0.5`）做配对 duel。每个 seed 做两局 side-swap：  
- 局 1：entry 为 side A，变体为 side B；  
- 局 2：变体为 side A，entry 为 side B。  
局顺序按 seed 奇偶交替，控制 side/order 偏差。单进程运行，不并发训练/评测。

**duel 判定**：先到顶者胜；若 40 s 内无人到顶，按最大垂直高度高者胜；高度差 ≤0.5 单位判平。若同一帧到顶判平。

**种子池**：执行前生成并冻结 32 个未使用 seed 的 registry；本次只用前 15 个作为 screening，后 17 个保留为 holdout confirmation，本轮不读。若与历史已看 seed 重叠，顺延到下一个未用 seed 并记录；不得用已看 seed 调参后宣称确认。

**样本量**：15 seeds × 2 side-swapped duels = 30 场 duel；每个 arm 共 30 个 episode。

**主指标**：配对 duel 胜率 `W`。每个 seed 两局中，变体得分 `p_seed = 胜局数 + 0.5×平局数`，范围 0–2；seed 结果：`p_seed>1` 为胜，`=1` 为平，`<1` 为负。  
`W = (#seed胜 + 0.5×#seed平) / 15`。

**判定门槛（预注册，不事后改）**：  
- PASS 进入 holdout 确认：`#seed胜 ≥ 12/15` 且 `W ≥ 0.75`；对非平局 seed 做单侧 exact sign test，12 胜/15 的 `p≈0.0176 < 0.05`。  
- 同时要求：变体 top-reach rate ≥ 基线 +5 percentage points；若基线 top-reach ≥90%，则允许不低于基线 −2 pp。  
- 安全性：fall rate 相对基线下降 ≥15%，或至少不增加 >5 pp；timeout rate 不增加 >5 pp；median time-to-top 不劣化 >5%；P90 decision latency ≤1.25×基线。  
- 任一安全门槛失败，PASS 无效。

**次指标**：top-reach rate、median/P90/P95/worst time-to-top、max vertical height、fall/reset rate、timeout rate、invalid-action rate、step count、decision latency P50/P90。报告全分布与失败率，不只报 best-half。

**原始数据格式**：每场 duel 写 JSONL：`snapshot_hash, config_hash, seed, duel_id, side_order, arm, temp_multiplier, outcome, top_reached, t_top, max_height, fall_count, timeout, steps, latency_p50, latency_p90, invalid_action_count`。summary 另存 CSV。

## 3. 预算与停止条件

**总预算 ≤30 min**：  
- 证据查询与 config/seed 冻结：3 min；  
- 预热与 P90 latency 标定：2 min；  
- 正式运行：15 seeds × 2 duels × 40 s cap ≈ 20 min，另计 ≤30 s 开销；  
- 分析/报告：3 min；  
- 缓冲：≤1.5 min。  

**预检**：先按任务版本与截止时点查询权威快照，按 adverse → unknown → positive 顺序记录。查询 ERROR 不得当 EMPTY；ERROR 则停止。若查到 `temp scaling / 温度减半` 在 Cliff v1 已有 excluded/refuted 且未满足重开条件，则取消本实验；若 EMPTY，则作为 screening 执行并标注证据不足。

**停止条件**：  
- 预计墙钟 >30 min 或 P90 duel 时长导致超预算：停止并记 INCOMPLETE。  
- config hash 不一致、seed 重叠未处理、harness invalid episode >2：停止并记 INVALID。  
- 第 8 个 seed 后若变体 seed 胜 ≤3 且无 top-reach 优势：futility stop，记 FAIL。  
- 第 8 个 seed 后若 fall rate 增加 >10 pp 或 timeout 增加 >10 pp：安全停止，记 FAIL。  
- 本轮最多一次 screening；不提交榜单，不冒充正式验证。

## 4. 证据、反例与不能重做的路线

**已提供材料处置**：  
- `TASK-CONTEXT`：entry≈2339，top≈2473，差 134。Observation，仅定义基线与目标差距，不证明温度是瓶颈。  
- 规范 §2：必须先查排除项/反例；榜单只证成绩，不证方法有效；无依据不得重复已失败路线。用于预检、禁止复制 top 方法、禁止把榜单当机制证据。  
- 规范 §3：单变量、冻结判据、种子池分离、确认集只读一次。用于本设计。  
- 规范 §4：小试最多一次、硬墙钟、不得提交。用于 SCREENING_ONLY 定位。  
- 规范 §5：报全分布，不得只报 best-half。用于测量协议。  

**最强反证（单列）**：材料未提供任何 Cliff v1 任务级反例或具体排除项 ID；只给了榜单数字。§2 明确“榜单只证成绩，不证方法有效”。因此不能用 top 2473 证明降温有效，也不能用 2339 证明温度是瓶颈；本实验只能作为可否证筛查。  

**不能重做的路线及原因**：  
1. 任何权威快照中标记为 excluded/refuted 且未满足重开条件的 Cliff v1 路线：§2 禁止无依据重复已失败路线。材料未给具体 ID，故不点名编造；预检命中则取消。  
2. 仅凭 top 2473 或文本相似复制某方法：§2 榜单只证成绩；别名/相似度只能召回，不能裁定适用。  
3. 用已看过的 seed 调参后再宣称独立确认：§3 确认集只读一次。  
4. 把本轮 30 min 小试当正式验证或直接提交：§4 screening 不得冒充正式验证。  
5. 跨任务排除项不能直接继承为本任务证据：§2 只能作 pending 参考。

## 5. 预期结果与否证条件

**支持 H1 的预期**：`W` 约 0.70–0.80，seed 胜 ≥12/15；top-reach 相对基线 +5–10 pp；fall rate 相对下降 15–30%；median time-to-top 改善 3–8%；P90 latency 增加 ≤20%。达到全部门槛才进入 holdout 确认，不直接宣称 rating 提升。

**否证/停止**：  
- `W ≤ 0.50`（≤7/15）或 top-reach 相对基线下降 ≥5 pp：拒绝 H1。  
- fall rate 相对增加 ≥10% 或 timeout 增加 ≥5 pp：拒绝“降方差减少跌落”的机制解释。  
- P90 latency >1.5×基线且 timeout 增加：判无效/不可部署。  
- `0.50 < W < 0.75` 且次指标混合：判 INCONCLUSIVE，不提交；不得事后改阈值或换 seed 重跑。  
- 若 H1 被否证，记录负结果；同一温度减半变体不得在无新机制/新规格/新证据下重做。