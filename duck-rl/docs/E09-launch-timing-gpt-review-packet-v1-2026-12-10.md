【E09 Sprint 起步时序干预 · 零训练诊断设计 — 请做 5 轮递进评审】

# 背景（自包含，无仓库访问）

DuckBench sprint：鸭子机器人短跑，比赛目标 2.160 s。当前最优 sn3：本地 M0 评估 best16 = 2.3088 s、首米均值 0.8200 s；TS 榜 2.28 s（rank 4/12）。E09 战役已 pivot 到「Launch Dynamics & Stable Operating Point」，你之前裁决 APPROVE_WITH_CONDITIONS / E09 GO。

已完成的取证（P2，零训练）：
1. vx 曲线 dmetric 单调升 0→~1.9 m/s 无制动凹陷 → propulsion-limited。
2. 电流限放宽 1.5–3× 不提速（+5 ms）→ bulk 非扭矩受限。
3. 扭矩旋钮刻画：span0 = P[1]·P[5]/P[6] = 0.665 < max_pwm = 1.0（scale1 电流限 binding）；×2/×3 → span0 1.33/2.0 > max_pwm → 峰值扭矩被 max_pwm 硬件封顶（0.84）。
4. 摩擦锥滑移探针：额外扭矩 → sole 滑移比例上升（13.3% vs 11.4%），锥比钉 1.000 → 额外扭矩转为滑移而非速度。**硬件扭矩 lever 已死。**

KL 消融（A1 KL0.01 / B1 KL0.03 vs sn3，固定 7,503,872 步，同池 m0.json 逐 seed 重算）：
- 首米均值：sn3 0.8200 / A1 0.8244 / B1 0.8319 s — KL 与种子改动都不动首米 → 首米杠杆是结构性的（步态家族/模型/奖励形状），不是 KL/seed 调优。
- A1 有 1 次跌倒（seed30，t=1.96 s，在首米 0.84 s 之后）；sn3/B1 均 0 跌倒。
- 31 对共同完赛配对：A1 相对 sn3 首米慢 3.87 ms、后程快 3.87 ms、总时均差 0 ms。

奖励结构审计：现行 reward 明确奖励速度（metric+progress+time 主导正项）→「reward 不奖励速度」假设不成立。悬案：fall 罚（前置附加项，乘 DT 后 ≈ −16/fell 转移）是否诱导保守起步——但 A1 的跌落在首米之后，不能直接回答；需要同种子「首米更快且干净完赛」轨迹对比。

# 待评审设计（零训练诊断；不改权重、不提交、不发布）

## 设计稿全文

# E09 Sprint 起步取证设计

状态：待批准。只设计零训练诊断；不替换 E09 合同，不启动 P3/P4，不提交或发布权重。

## 目标与证据

目标是在原始 spawn 和比赛物理下找到一个可复现的首米提速机制，后程与完赛稳定性不能为它买单。2.160 s 是比赛目标；本地 sn3 2.321875 s / 首米 0.8200 s，若后程不变，首米约 0.658 s 是算术目标，并非已找到的步态或榜单预测。

- K55 / E09 提出首米假设；数值以同池 home/evals/*/m0.json 逐 seed 重算为准。A1/B1 同为固定 7,503,872 步：本地 best16 为 sn3 2.308750、A1 2.301250、B1 2.315000 s；首米均值分别 0.820000 / 0.824375 / 0.831875 s；A1 在首米之后有 1 次跌倒（seed30），sn3/B1 均为 0。31 对共同完赛中，A1 相对 sn3 首米慢 3.87 ms、后程快 3.87 ms、总时均差 0 ms。旧 E09 表的 A1 2.279 不能用作同池 M0 best16；固定步数的 TS 100–115 best8 另为 A1 2.283360、B1 2.298654 s。只有一组训练种子配对，不外推 KL 的普遍效果。
- P2 取证：sn3 在 8–15，放宽电流 1.5–3 倍未缩短首米；峰值达到摩擦限制。锥边饱和不单独证明有相对切向运动；dmetric 单调是计分进度，不等于没有负向接触冲量。此次只补世界系有符号冲量，不复跑电流消融。
- K24 的早期跟踪惩罚退化（2.40→2.42 s），K36 的全程平滑惩罚减半仅在当时开发池边际改善，K21 冲线节点无组合增益。它们挡住原样重跑；不证明所有奖励或阶段化方法无效。K49/K53 只迁移故障家族和门禁冻结纪律，不移植 Steps 参数。
- E07 §1.1：Python 训练环境的终止跌倒和 TS 可恢复跌倒计数不同。Python 做机制和本地硬门，TS 用于合法候选的竞赛验证，两个口径不混报。

## 论文怎样改变设计

| 原始来源 | 取其方法 | 不迁移的结论 |
|---|---|---|
| Crowley 等，Cassie 100m | 用左右足地反力辨认首次支撑与转换相位；分开测量起步和巡航 | 论文明确未单训加速策略；Cassie 的相位时钟、摆动比、长步幅和赛时不能直接移植 |
| Li 等，Cassie | 站立→快跑可在同一策略内完成；先检验单策略，不假定必须拼接 | 三次 100m 实机试验不是 DuckBench 首米消融；不搬双历史网络 |
| Howell 等，Predictive Sampling | 在有接触的动力学中，先以少量有界时序参数做正向仿真搜索 | 不移植在线 MPC，不提交仿真动作注入，不把局部空搜索当作物理不可行 |
| Margolis 等，Mini Cheetah | 有证据的可行邻域才值得逐步扩张，作为后续课程备选 | 四足速度命令课程不是本赛道起步证据；不再扫已经封顶的速度命令 |
| Ng 等，策略不变性 · Agarwal 等，RL 评估 | 任意重加权没有策略不变保证；评估种子不能替代独立训练运行 | 不拿逐步相关性证明奖励对齐，不把多评估种子当成多次训练复验 |

## 路线选择

1. 推荐：历史配对 + 单腿起步时序干预。sn3/A1/B1 先按同 seed 对齐；再对 sn3 短前缀做同一参数跨 seed 的单腿延迟，随后继续原闭环策略直到完赛。前半段识别机制，后半段才主动制造新轨迹。只搜支持时序，不提高电流、不改摩擦、姿态初值或动作全局增益。
2. 备选：奖励单变量。同一批轨迹按现行奖励和仅去掉前置跌倒附加项重排。若证据指向此项，再另立同初始化、同剂量、配对训练的合同。近起点跌倒项约 −850 为积分前数值；乘 DT 后接近 −17 每个 fell=1 转移，不是 −850 的训练 return。没有更快完赛或可比较的跌倒样本就写 UNRESOLVED，不改权重。
3. 备选：起步专用策略。仅在起步干预能加快首米、但恢复原闭环时后程反复退化，且已能导出符合规则的策略与交接时再提案。不先做四阶段、多节点训练，也不重开 KL 扫描。

## 成功与止损

- 本地候选要有可验证的已执行时序差异；不是 no-op 或恰好更快的历史 checkpoint。筛选只用 8–15；冻结一个全局候选后只评一次 16–39，后者是本轮复核池，曾用于历史评估，不称盲集。
- 候选相对 sn3：配对首米均值至少快 20 ms 且 95% CI 上界 <0；后程（finish_t−首米）配对差的 95% CI 上界 ≤+20 ms；总完赛时间均值须改善且配对 95% CI 上界 <0；本地 0 次前终点跌倒、全部完赛。20 ms 是此诊断提案的工程门槛，非历史 G1 显著性替代或 K53 修改。
- 「第一有效支撑步」用累积正向足底冲量对应的速度达 0.30 m/s（首米均速 1.22 m/s 的约 25%）定位；不用 0.020 m/s——从静止起步 2–4 ms 内任何前推策略都会越过它，只能回答"是否前推过"，不能定位有效支撑步。
- 达门仅为 LOCAL_SIGNAL，不是可提交策略。无有效候选为 NO_SIGNAL_IN_GRID；缺证据或回放不等价为 UNRESOLVED。保留反例和每 seed 差值；不换候选重刷复核池。只有后续得到合法策略，才提报独立训练种子、合规 TS 新留出和官方提交，另行审批。

## 执行计划（3 个任务，TDD）

### Task 1: 复用 M0 回放并验证接触遥测
文件：tools/m0_replay.py（扩展 replay_one，加 on_transition/on_substep/action_filter 钩子，不改现有字段/默认值）、tools/test_e09_launch_replay.py。
- RED：test_force_on_duck_in_world_frame（接触系单位阵与 90° 旋转、两种 geom 顺序、body–body 对忽略、sole–floor 对计入）；test_substep_observer_preserves_golden（seeds 8–9 对照现有首米/总时/跌倒结果，并计数实际 substep 调用）。
- Implement：读鸭子世界系有符号 F_x，按足底拆分正/负冲量，过 1 m 与固定 0.40 s 对比窗。用 model.opt.timestep；单独求和外接触并与整鸭动量变化对比（整鸭质量与 CoM 速度，非 trunk 质量）。用已知前推进量控制标定符号；记录动量残差，残差超限（max(0.02 N·s, 0.10×|Δp_x|) over 0.40 s）则不推断摩擦机制。报告累积正向足底冲量/质量达 0.30 m/s 的第一个 20-ms 区间（≈首米均速 1.22 m/s 的 25%；0.020 m/s 任何前推策略 2–4 ms 内即越过，无法定位第一有效支撑步）；无则报 null。静态支撑与零动作检查与策略发现分开。不单独用力比宣称滑移。
- GREEN：unittest 通过；goldens 时间/跌倒一致；符号检查通过。扭矩/滑移探针不动。

### Task 2: 不改训练奖励地对历史与改动轨迹打分
文件：tools/e09_reward_probe.py（复用草稿）、tools/test_e09_reward_probe.py。
- 接口：score_reward(state_rows, unpack, reward_terms, weights, *, dt, gamma, early_fall_component=None) → 逐项积分与折扣总量 + 现行与备选轨迹回报。reward_terms 是 train.reward_fn；weights 来自登记的 trainer 设置。备选分量只改指定的 sn_chain 项，不复制整个奖励函数。
- RED：test_terminal_reward_is_scaled_and_discounted（rate 250 单 tick 积分 +5；tick 2 折扣 5×γ²；t=0 早跌积分 −17；去掉剩余时间分量得 −2 而独立 time 项不变）；test_zero_variance_and_no_falls_not_identified（无对比时输出 UNRESOLVED，不输出对齐判决）；test_dnf_not_fast_finisher（快前缀跌倒不进配对干净完赛分析）。
- Implement：匹配 lab/learn.py:61–84 与 train.py:489–496：weights × terms × DT per transition；区分未折扣 log return 与 Σ γ^k r_k（γ 从匹配训练配方或核实的 kit 默认读取，继承则 0.99）。报告奖励折扣回报，非 PPO advantage 或 timeout-bootstrap 目标。离线备选只在 fall 加回 w_time × max(0,RACE_S−t) × fell / DT。报告同 seed 排序反转：首米更早且总完赛更早的轨迹；both-finish 与 fall/DNF 分层分开报。逐步 vx 分箱只作描述，不作因果对齐判决。离线反转是采样轨迹上的客观偏好，不证明 PPO 为何学到该步态。
- GREEN：unittest 通过；干净/跌倒 fixture 求和一致；Task 3 可调用。

### Task 3: 跑一个有界时序实验并记录判决
文件：tools/e09_launch_timing.py、tools/test_e09_launch_timing.py，只写新实验目录。
- 接口：坐标网格 (leg, delay_ticks, active_ticks) = {left,right} × {1,2} × {10,20}，加零延迟对照。左输出索引 [0:5]、右 [9:14]（duck_rl/env.py:98）。tick >= delay_ticks 或 tick >= active_ticks 时返回原动作；否则仅把选中腿替换为同 episode 中 tick−delay_ticks 的原策略输出。当前观测仍驱动另一条腿与窗口后所有动作。CLI 暴露 --mode screen|confirm --out DIR；confirm 读冻结的 screen 选择，不能重选，拒绝覆盖。
- RED：test_delay_is_causal_clears_and_releases（首/末 active tick、对侧腿与头部身份、episode 边界重置、无改动动作累积）；test_zero_delay_matches_m0（seeds 8–9 不变）；test_dnf_missing_duplicate_and_reroll_fail_closed（注入 DNF/seed 不匹配与第二次 confirm）；test_gate_tail_and_total_are_separate（早领先后程慢的样本，各自失败原因独立）。
- Implement：用 Task 1/2 对 sn3/A1/B1 跑 8–15。认证过的缓存 split 数据可复用；只重放缺失完整状态/接触行的历史 episode。对 sn3 用相同 seeds 跑 8 个改动调度。要求 8 个全部完赛、0 前终点跌倒、首米均值相对对照 ≤−20 ms、后程均值 ≤+20 ms、总时均值 <0。选最低全程均值，tiebreak 首米均值，再按 (leg, delay_ticks, active_ticks) 字典序。confirm 前冻结 tuple、输入哈希与 screen 证据；无合格者不取结果。confirm 只重放 sn3 与冻结变体 16–39 一次。持久化逐 seed split、终止、applied-action 改动摘要、冲量与奖励项算术。
- GREEN：unittest test_e09*.py 全过；screen 上限 88 episodes（3 历史臂 × 8 + 8 改动 × 8），confirm 48。负结果有效。工具/测试选择性提交，生成证据与登记分离。

## 全局约束
- 全部命令从 duck-rl/。批准后开始。configs/sprint/sn_chain.py、programs/sprint-fast.json、spawn、物理、模型权重、E06/E07/K53、已发布工件不变。无训练、无官方提交、无权重发布、训练任务活跃时不评估。保留既有 reward probe 工作，不引入第二条回放路径。
- 输入：submissions/r38_sprint_sn3、home/evals/t1-a1/pack、home/evals/t1-b1/pack、home/evals/t1-sn3-m0.json。核对每个 policy.mlp.json 身份（SHA-256）、challenge/kit 与 config/program 哈希、每个 export 对应登记的 M0 run。身份缺失 = UNRESOLVED，不自动替换。实验输出只写新 home/evals/e09-launch-timing/。
- 评估单元：seed 配对。短前缀跑过调度释放与整个剩余合法比赛。开发 8–15；复核 16–39（历史曾暴露，不称盲集）。A1 seed30 仅历史诊断，不能用它选/调脉冲。DNF 对晋升不合格，总分摘要按 30 s 报，不伪装成快速早停。
- 固定判据：匹配完整 seed 集、本地 0 前终点跌倒且全部完赛；首米均值 Δ ≤ −0.020 s 且配对 95% CI 上界 <0；后程配对 CI 上界 ≤ +0.020 s；总时均值 <0 且 CI 上界 <0。Δ = 候选 − 参照。配对差 Student t CI，双侧 95%（16–39 用 df=23）；不对 pooled ticks 或训练种子变异做 CI。存在合规策略并获准后才对比官方 TS。
- 遥测在物理 substep 运行或显式失败；不做静默 50-Hz 冲量代理。力符号属鸭子世界系；动量交叉检查包含非足部外接触。
- 延迟缓冲是本 episode 的原策略输出，非被覆盖输出、非其它 seed、非未来动作。每 episode 重置；头部、未选中腿、释放后动作在当前观测状态下不修改。
- finished、finish_t、fell 保持分离；早 DNF 不能以短 elapsed 获胜。首米边界来自计分 metric，非世界 x。
- PPO 折扣与 log return 是不同量；改一个 fall 项不能意外改每步时间罚。诊断理由必须在零方差与无配对对比下存活。
- 任何 16–39 重放前持久化一个冻结候选。缺失/重复 seed 行、控制漂移、事后替换不得产生通过。

# 评审请求 — 5 轮递进

R1【证据链与假设可证伪性】首米不变性（KL/种子都不动 0.82）是否足以支撑「结构性杠杆」结论？P2 取证（扭矩封顶、摩擦锥滑移）的推理有无漏洞？历史配对口径（31 对、0 ms 均差）是否支持「A1 无起步优势」？

R2【干预方法学】单腿延迟干预（leg × delay{1,2} ticks × active{10,20}）是否因果地隔离了起步机制？「替换为 tick−delay 的原输出」是否引入隐藏混杂（如观测仍当前、另一腿仍闭环）？screen 8–15 → 冻结 → confirm 16–39 的两段设计有无选择偏差？

R3【统计门禁】20 ms 工程门槛、配对 95% CI、8 开发 + 24 复核样本量是否足够？后程 CI 上界 ≤+20 ms 与总时改善的合取是否过严/过松？多比较（8 个调度）下冻结单一候选是否足够控制家族错误率？

R4【对抗视角】这个设计最容易被怎样 game 或失败？no-op 干预、恰好更快的历史 checkpoint、复核池污染、A1 seed30 调参诱惑、16–39 事后替换——哪些防线真的可执行？零方差/无对比时 UNRESOLVED 会不会变成逃逸舱口？

R5【执行就绪】计划可否照此执行？Task 1/2/3 的接口、TDD 顺序、提交纪律有无缺口？缺什么才该开工？

每轮给判决：APPROVE / REVISE / REJECT + 具体修改要求。最后给总体执行 GO / NO-GO。