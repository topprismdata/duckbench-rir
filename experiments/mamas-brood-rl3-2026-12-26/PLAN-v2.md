# RLR3-PLAN-v2（按 GPT 五轮评审 P1-01..P1-12 整改；待复审，未冻结）

标记串：RLR3-PLAN-v2 ｜ 2026-12-27 ｜ 上游：RLR3-PLAN-v1 + GPT-REVIEW-5ROUNDS（conv 6b2fcf8d，判决 REVISE/NOT_APPROVED，12 项 P1）

## 0. v1→v2 差异对照（P1 追溯表）

| P1 项 | 整改落点 |
|---|---|
| P1-01 R2 否证收窄 | §1.1（含 KB 修订文案） |
| P1-02 D0–D4 对照 | §3.2 |
| P1-03 D 层控制合同 | §4 |
| P1-04 全链遥测合同 | §3.3 |
| P1-05 诊断分流规则 | §3.4 |
| P1-06 三池互斥种子 | §7.1 |
| P1-07 统计合同 | §7.2 |
| P1-08 2×2 归因矩阵 | §2.2 |
| P1-09 CLI 上报治理 | §8 |
| P1-10 C 层拆分 | §6.2 |
| P1-11 A1 重定义 | §5.2 |
| P1-12 B 层信息上界+冻结合同 | §6.1 |

## 1. 证据链与 R2 结论修订

### 1.1 R2 结论收窄（P1-01，KB FND:rl-r2-falsified-gate 同步修订文案）
> 在 formal1 初始化、既定观测和程序合同下，指定的 R2 奖励塑形配方（w_brood 1.2 / carrying-nest clip5 w1.5 / rival -1.0 / OPPONENT+hard）经过约 14.2M 步训练后未达到预注册竞技门槛。该配方停止投入，但不构成对整个奖励层的因果否证。

补充实测（勘误版 RESULTS，sha 56f28930）：TS-best 导出 = warm 相位 ckpt-0253952 权重（非训练终档）；终档自 11.75M 起 8 连评测 0 分；vx 0.113→0.006、yaw 0.859→0.085 塌缩；训练内 easy 0.260 vs CLI easy 0.234 大体一致。
**归因混杂承认**：R2 相对 formal1 多 14.2M 步、无等步数续训对照——4/64 vs 0/64 的正差无法归因（PBRS or 额外训练）。该对照 = §6.2 的 C0。

### 1.2 任务结构与已知常量（同 v1 §0.2）
seek/home vx=0.18 恒速、wz=clamp(k×bearing, -0.6, 0.6)、转移阈值 brood≥3 / stray_dist>4 / settle 条件——全部手写常量；RL move 仅替换节点运动。

## 2. 成功标准：竞技与 RL 归因分离

### 2.1 竞技门（全样本胜率，作用池见 §7）
| 门 | 条件 | 裁决 |
|---|---|---|
| Sanity 止损 | easy <45% | STOP |
| Sanity 灰区 | 45%≤easy<70% | HOLD |
| Hard 止损 | hard <15% | STOP 当前候选 |
| 确认续跑 | easy≥70% 且 hard≥45% | CONTINUE |
| 终验晋级 | easy≥70% 且 hard≥55% | 候选晋级 |
| 统计支持 | 配对提升 95% CI 下界>0（seed 簇配对 bootstrap，10000 重采样） | 稳定正增益 |
STOP 优先；初筛只筛不判层；灰区不自动获得追加训练。

### 2.2 双重归因（P1-08）：2×2 矩阵
P0=原始 train3，P1=优化后程序，W=原生 walk，R=冻结 RL move。
- 程序贡献 = S(P1,R)−S(P0,R)；RL 贡献 = S(P1,R)−S(P1,W)；总提升 = S(P1,R)−S(P0,W)；交互项 I=[S(P1,R)−S(P1,W)]−[S(P0,R)−S(P0,W)]。
- 允许声明表（照录 GPT R5）：P1-R>P0-R 但 <P1-W ⇒ 程序优化有效、RL 未证明增益；P1-R≈P1-W ⇒ RL 增量未证实；P1-R 显著>P1-W ⇒ RL 正向增量证据；两 move 均差 ⇒ 程序方案不足。
- 每条因果边只改一个因素（不违反单变量纪律）。

### 2.3 线上评级规则（修订）
≥1520 = COMPETITIVE_TARGET_MET｜1462–1520 = COMPETITive_INCONCLUSIVE｜<1462 = COMPETITIVE_TARGET_NOT_MET；未满足评级成熟条件（读取时点、最少对局、provisional、版本身份、对手覆盖五项预注册）时 = INSUFFICIENT_EVIDENCE。评级不作为 RL 因果证据。

## 3. Phase 0：诊断基线（先于一切层）

### 3.1 阶段目标
建立全部强制基线 + 全链遥测 + 离线/官方一致性曲线，产出分流裁决。

### 3.2 强制对照 D0–D4（P1-02）
| 编号 | Program | Move | 用途 |
|---|---|---|---|
| D0 | train3 | 原生 walk | 原程序能力（P0-W） |
| D1 | train3 | formal1 导出 | RL 基线（P0-R之一） |
| D2 | train3 | RL-R2 导出（warm ckpt-0253952） | 现状（=已测 0.234/0.063，复测校准） |
| D3 | 已验证历史程序（x15_seekraid_08 谱系，先核 KB 在案） | 原生 walk | 竞技参照（接口兼容才跑，否则记不可比） |
| D4 | 同 D3 程序 | formal1 导出 | 运动能力迁移检查 |
基线注册：R2 门禁参照 = P0-R（D1/D2 复测），不得事后换参照。

### 3.3 全链遥测合同（P1-04）
| 类别 | 必须采集 | 可得性 |
|---|---|---|
| 导航 | target_id / target_switch_count / bearing_error / distance_progress | CLI trace（去 --brief）+ 训练环境 |
| 运动 | cmd_vx / actual_vx / cmd_wz / actual_wz / 执行延迟 | 同上 |
| 状态机 | node_dwell / transition_reason / 重复切换 | 程序日志 |
| 捕获 | 进入捕获范围次数 / 成功拾取 / 接近未拾取 | 训练环境；CLI 若缺记 UNAVAILABLE |
| 携带 | brood 增减事件 / drop 原因 / 携带态摔倒率 | 同上 |
| 交付 | 首次送达时间 / 每次送达数 / 循环耗时 | 双侧 |
| 对抗 | 对手首次拾取 / 对手送达 / 争夺 / 终局原因 | trace 侧 |
| 分布 | 空载/单鸭/多鸭分层 | 双侧 |
规则：官方 CLI 无法暴露的项标 `UNAVAILABLE`，禁止推测值；训练环境特权信息只用于诊断，不得默认成为比赛输入。

### 3.4 分流规则（P1-05）
| 诊断现象 | 进入 |
|---|---|
| 指令正确、实际运动偏离 | D 层 |
| 目标频繁切换/转向振荡 | A 层 |
| 能接近但拾不到 | A/D，先核捕获机制 |
| 目标信息不足或错误 | B 层 |
| 空载正常、携带退化 | C 层 |
| 稳定交付但输对手 | A/E 层 |
| 训练侧正常、CLI 退化 | D 层，暂停其他层 |
| 证据不足 | INCONCLUSIVE，扩遥测再判 |

### 3.5 离线/官方一致性（P1-09 前置）
D0–D4 在离线 runner 与官方 CLI 各跑一遍，产出逐配置差值曲线；一致性达标（|Δwinrate|≤5pp @64 rounds）才允许离线筛选替代批量 CLI。

## 4. D 层：控制合同标定（P1-03，零训练，强制前置）
1. vx=0.18 的物理意义跨 move 一致性：同一指令剖面下，测原生 walk / formal1 / rl2 的 actual_vx、actual_wz 响应曲线（空载 + brood=1 + brood=3 分层）。
2. 指令路径审计：wz 是否被 move 侧裁剪/归一化/重缩放（审 configs/base/move.py + 程序 spec + move 导出 meta）；move 是否真接收动态指令。
3. 运行时一致性：同一 strategy 在训练环境 vs CLI 的轨迹分叉度（状态/动作序列 diff）。
4. 权重身份：seek/home 绑定的导出权重 sha256 记录在案。
产出：控制合同偏差表。任一重大偏差先修标定，再谈换层。

## 5. A 层：程序筛选（零训练）

### 5.1 A3 第一批（13 配置含基线；seek/home 参数分开注册；单因子）
| 族 | 候选 | 基准 |
|---|---|---|
| A3-K 返巢阈值 | 1 / 2 / 3 | 3 |
| A3-R 提前折返距离 | 2 / 4 / 6 | 4 |
| A3-V 恒速 | 0.12 / 0.18 / 0.24 / 0.30 | 0.18 |
| A3-G 转向增益 | 1.5 / 3 / 4.5 | 3 |
| A3-W 转向限幅 | 0.4 / 0.6 / 0.8 | 0.6 |
| A3-P 速度剖面 | 恒速 / 对齐加速 | 恒速 |
所有数值先过 kit 合法性 + D 层实际响应检查；A3-P 注册为整策略因子（不单独归因 vx/转弯分量）。

### 5.2 A1 重定义（P1-11）
A3-K1 已实现单鸭返巢——A1 不再重复；A1 = 在 A3-K1 基础上仅改 settle→re-seek 机制 + 送达确认（消除无效停留），并附 60s×4 循环时间余量核算（≥15s/循环为红线，超线申报失败模式）。

## 6. 诊断驱动的分支层（不并行授权）

### 6.1 B 层（感知）——先信息价值上界（P1-12）
| 对照 | 输入 | 目的 |
|---|---|---|
| B0 | 现有合法标量 | 信息基线 |
| B1 | 诊断环境真实目标方位/距离 | 新增信息潜在价值上界 |
| B2 | 真实信息+延迟+误差 | 可接受误差带 |
| B3 | 实际 sense 输出 | 编码器净收益 |
B1 无明显改善 ⇒ 停止编码器训练。若 stray_dist/bearing 已完整表达目标，B 转向多目标选择/遮挡/身份连续性。
sense-oppvel 依赖冻结合同：source_commit / picture_schema / frame_timing / dataset_manifest / split_manifest / encoder_sha256 / runtime_contract / fallback 行为——上游演进不改变本轮冻结输入，变版即重新登记。

### 6.2 C 层（动作训练）——拆四（P1-10）
C0 等步数原配方续训对照（补 R2 缺失对照）→ C1 仅携带态初始化（须验证携带为合法物理态：附着关系/物体姿态/动力学，非只改 brood 计数）→ C2 在 C1 上仅改奖励合同（送达事件；警惕稀疏奖励——送达率低时无学习信号）→ C3 在选定前驱上仅改对手课程。

### 6.3 E 层（战术/目标选择）——CONDITIONAL
诊断显示"稳定交付但输对手"或"目标频繁切换"时立项：近端鸭苗争夺价值、领先降险、落后换策略——与 vx/k 参数不同层。

## 7. 种子池与统计合同

### 7.1 三池互斥（P1-06）
| 池 | seeds | 用途 |
|---|---|---|
| SCREEN | 100–115（16） | 筛选淘汰 |
| CONFIRM | 116–179（64） | Top2 与基线配对 |
| HOLDOUT | 180–307（128） | 唯一候选独立终验 |
三池互斥；排除历史调参已用种子（0–39 全段只作 R2 对照引用，不入池）；同池内候选/基线同种子同边序同对手版本。终验失败 ⇒ 本轮结束，另开新版与新保留池；不得据 HOLDOUT 挑第二名。

### 7.2 统计合同（P1-07）
- research_primary = best_half（注册：聚合单位=seed、排序方向=降、偶数取前半、并列取先）
- competitive_primary = all_seed_winrate（晋级强制）
- causal_primary = paired RL−matched walk（全配对，禁止各取最佳半池相减）
- bottom_half 强制披露；W-L-BL 三元组完整披露（双负不出分母）
- 不确定度 = seed 簇配对 bootstrap 95% CI（10000 重采样；同 seed rounds 不视为独立）

## 8. CLI 上报治理（P1-09）
- budget=null 限于算力，不等于无限外部调用/提交授权。
- 批量官方 CLI 上报 = HOLD：Phase 0/初筛走离线 runner（§3.5 一致性达标为前提）；官方 CLI 只做确认/终验/归因矩阵关键边。
- 需 owner 明确认可：预期上报数量、可见范围、平台规则风险。已发生上报（今晚 56 局）登记在案。
- 不变量：任何正式 submit 仍需 promote 门通过。

## 9. 执行序列（机器可读）
PHASE_0_DIAGNOSTICS → D_CONTROL_CONTRACT → A3_SCREEN(13) → CONFIRM(top2+基线) → [A1_IF_JUSTIFIED] → B/C/E_BY_DIAGNOSIS → HOLDOUT(唯一候选) → ATTRIBUTION_MATRIX。
training_authorized=false（C0–C3 未过诊断准入）；bulk_external_reporting_authorized=false；official_submit_authorized=false。

## 10. 请复审
1. 12 项 P1 是否全部闭环（对照 §0 追溯表逐项裁决 APPROVED/REVISE）。
2. §3.5 一致性阈值 5pp 是否合理；不一致时回退路径。
3. 种子池具体区段（100–307）与历史池隔离是否充分。
4. 遗留分歧点裁决：A3-V 候选是否需要 0.06 慢速档；B0–B3 是否允许进 Phase 0 并行（不训练、只离线评估）。
5. 终裁：RLR3-PLAN-v2 可否冻结为 PREREG（APPROVED / REVISE+残留清单）。
