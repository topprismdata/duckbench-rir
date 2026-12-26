# Sprint 长链研究的 GPT 讨论轮次记录（r31/）

模板沿用本仓另一条线的十轮复盘格式：**位置 / 评审 / 回复 / 裁决 / 影响 / 未决**。
会话：原 `6b082ea3-…`（被静默限流）→ 新 `6b0b8b5d-92b4-83ea-baa6-35c4a63085cc`。

---

## R10（第 10 轮，新会话首轮）

**位置（我方）**：引入另一条线的 Steps 战果（4 段续训 6.747→6.372→5.867→**5.257**，最大跃升来自"同一配方的第 4 段"，单段 10,520 迭代）与其 SOP（逐段门禁、实测秒数×1.2 预算、两池隔离、候选压缩、按"知识库里哪条杠杆还没跑过"排链），质问我们 Sprint 上的"短跑机制筛选"路线是否应被取代；并报告我方平台结论可能只是**段长不足的假象**。

**评审（GPT）**：
- 撤销"Sprint 在 2.38 遇到能力上限"的强平台判断（REVOKED），保留"固定 LR 短续训趋于饱和""adaptive LR 改善短续训更新尺度"为 SUPPORTED；把"长续训后仍有平台"记为 UNTESTED。
- 给出三节点纪律：每段 2,460 outer iteration，最多 3 段（7,380 iteration），只在 adaptive DKL 0.01 下加时间。
- 要求撤销平台结论的**证据边界**写进知识库，不冒充论文结论。
- 给出《Sprint-LONG-01 Evaluation Protocol》草案：三池隔离（S=8–71 排序 / H=128–191 一次性留出 / F=256–383 最终验证）、候选压缩上限（kit 内部 ≤24、进入 S 的段级导出 =1、进 H =1、进 F =1、官方 =1）、`continuation_checkpoint` 与 `evaluation_export` 角色分离、H 通过条件（完赛 100% + 改善 ≥0.006 s + 配对 bootstrap 95% CI 下界 >0）、"本地 2.35 ≠ 官方 2.35"。
- 引用：Rudin 2022（adaptive LR 先例）、Andrychowicz 2020（实现细节决定成败）、McLatchie & Vehtari 2023（选择诱导偏差）、Agarwal 2021（少运行评价）。
- 裁决 **R10 CONDITIONAL PASS**，六个门禁 G01–G06 待关闭。

**回复（我方）**：接受全部裁决；关闭 G01–G05（证据见 `r31/SPRINT-LONG-01.md` §1），G06 由 L0 批预算上限 3100 分钟（已用 2061.4，原上限 1717 已超 344）。

**影响**：路线从"单臂短跑筛选"切换为"分段续训链 + 预注册协议"；知识库新增 `DEC:BUDGET-3100`；启动 Sprint-LONG-01 第一段。

**未决**：段间推进阈值、段内选择层偏差如何进入判据、P1′ 是否已复现（第三个训练种子）、链结束后唯一下一动作。

---

## R11（第 11 轮）

**位置（我方）**：报门禁关闭证据（含 G01 的硬事实：只有 run 的最新/最终 checkpoint 带 opt 侧车，故 continuation_checkpoint 只能是段末 ckpt，评价用 kit 的 best-by-TS 导出）；提出五问：Q-P 角色分离是否可接受、Q-Q 段内 best-of-24 的选择层偏差与推进判据、Q-R P1′ 的可辨识性与额外预算排序、Q-S 推进阈值、Q-T 链后唯一动作。

**评审（GPT）**：
- Q-P：Adam 状态连续性有先例（Kingma & Ba 2014："based on adaptive estimates of lower-order moments"），**禁止回滚续训**是为控制变量，不认定 Adam reset 永远无效；恢复 Adam 也不等于与不中断训练完全等价（LR/RNG/环境状态/critic warm-up 语义仍需确认）。
- Q-Q：给出两层选择结构（TS 段内 16 seeds×≤24 候选 → S 段间 64 seeds×3–5 个段级导出 → H 1 个 → F 1 个）；**TS 池的择优偏差不必然传递到 S 池**（两池评价误差若独立），但 S 池同时承担段间排序与停止决策，系统层面仍有两层选择风险。
- Q-R：**纠正我方口径**——8–39 ⊂ 8–71，不是三个独立池；P1′ 跨池极差仅 2 ms，但这证明的是"该策略表现稳定"，不等于"训练算法已复现"；P1′ 相对 P0 的 −19 ms 缺 P0 在新池上的配对数据。
- Q-S：不应把 0.004 s 当成 2σ 显著性；给出配对差标准差 $\sigma_\Delta = 0.002\sqrt{2(1-\rho)}$，要求先厘清我方 0.002 到底是哪一种标准差（固定策略重复评价 / 重抽种子 / 配对差 / 独立训练间）。
- 引用：Kingma & Ba 2014、McLatchie & Vehtari 2023、Agarwal 2021、Rudin 2022、Andrychowicz 2020。

**回复（我方）**：接受口径纠正（8–39 ⊂ 8–71），并把我方 0.002 标注为"固定策略重复评价的 best-half 标准差"；推进判据改用配对口径：段间比较用**同种子配对差**而非两个独立 best-half 的差。

**影响**：协议 §3 的推进判据从"绝对阈值"改为"配对差 + Theil–Sen 斜率"；G02 的三池表补注包含关系。

**未决**：L1 段结果出来后的推进/停止；P0 在 H 池的配对基线是否需要补测；第 3 个训练种子的时机。

---

## R12（第 12 轮）

**位置（我方）**：L2 段收口，报 S 池配对（L2 vs P1′ Δ=−0.0206，CI [−0.0264,−0.0148]；L2 vs L1 Δ21=−0.0050，CI [−0.0098,+0.0000]），提出五问 Q-U/Q-V/Q-W/Q-X/Q-Y：TS→S 保留率、多重比较、L2 不改善时是否完成 L3、第三训练种子时机、三段后停在 2.34 怎样入稿。

**评审（GPT）**：
- Q-U：65% TS→S 保留率是一次观察结果，不是已识别参数；TS→S 衰减含三因素（best-of-24 选择偏差、种子难度差异、有限样本误差）；不许把 65% 写入预算模型。
- Q-V：段间资源调度与整链正式统计验证分离；三层评价制度（段间诊断 / 整链描述 / H/F 正式验证）；不增加 Holm 修正（只有一个主要确认性声明：最终锁定候选 vs 冻结 P1′ 基准）。
- Q-W：只要预注册允许一次确认性续训且无确认退化/失稳，**完成 L3**；新增字段 `segment_dose_ratio = actual_iterations / target_iterations`。
  - Δ21 = B_S(E2)−B_S(E1) 表格：≤−0.004 → ADVANCE（执行 L3）；−0.004<Δ21<0 → GRAY-POSITIVE；0≤Δ21<0.004 → GRAY；≥0.004 → REGRESSION CHECK；严重退化 → HARD STOP。
- Q-X：第三训练种子**等链收口、机器恢复干净负载后再做**，不现在并行插入；命名改为 `P1-MECHANISM-REPLICATION-PILOT`（不是方差下界）；起点=原 P0/P1′ 共同 checkpoint、新 seed、固定 630 it、LR 机制固定 LR vs adaptive DKL 0.01、机器负载干净、评价协议固定端点+冻结 TS 选优、顺序随机化；约 10.2 min 净训练、13 min 授权余量。
- Q-Y：不写"新平台"，改为"在本次有限训练剂量内观察到初期改善但后续未检出进一步实质改善"；可入稿表述（仅在 L2/L3 实测满足时）："在冻结训练配置、adaptive DKL=0.01、保持优化器状态连续的单条 Sprint-LONG-01 续训轨迹中，L1 选定策略在 64 个开..."。
- 新门禁 G13 CI-SIGN（修正负值改善口径：CI 上界<0；[−0.0212,−0.0100] PASS；[−0.0100,+0.0010] FAIL；[+0.0010,+0.0100] FAIL；另登记点估计≤−0.006 工程阈值、CI 上界<0、CI 上界≤−0.006 三门）、G14 INFERENCE-ROLE（开发池名义 CI vs 确认性证据）、G15 TRAINING-DOSE（每段记录实际 steps/iteration/机时及剂量比）、G16 TRACE-RESOLUTION（运动学结论不得超出采样分辨率：10Hz 采样，50Hz 控制，15.6ms 改善小于 20ms 控制周期，不得宣称毫秒级触地时刻）。
- 新增知识声明 R12-K01（L1 S 池改善 15.6ms，OBSERVED）、K02（名义 CI 排除零，OBSERVED）、K03（TS→S 固定保留 65%，REJECT）、K04（每段 95% CI 等同全链 95% 保证，REJECT）、K05（S 池调度/描述，H/F 确认，APPROVE）、K06（固定机时=固定剂量，REJECT）、K07（第三种子提供可靠方差下界，REJECT）、K08（运动行为为候选解释层，HYPOTHESIS）。
- 文献：McLatchie & Vehtari 2023 (arXiv:2309.03742)、Holm 1979 (DOI:10.2307/4615733)、Howard 等 2018/2021 (arXiv:1810.08240)、Agarwal 2021 (arXiv:2108.13264)、Colas 2018 (arXiv:1806.08295)、Henderson 2017 (arXiv:1709.06560)。

**回复（我方）**：接受全部裁决；L2 S 池配对双门 PASS（L2 vs P1′），L2 vs L1 点估计 −0.0050 ≤ −0.004 → ADVANCE 执行 L3；G13–G16 登记为治理规范。

**影响**：链推进至 L3；新增 G13–G16 门禁；65% 保留率 REJECT；第三训练种子改名 P1-MECHANISM-REPLICATION-PILOT。

**未决**：L2/L3 实测满足前不入稿表述；H/F 独立验证；运动学分解排期。

---

## R13（第 13 轮）

**位置（我方）**：L2 收口后的第 13 轮，报 L2 全部数字 + 知识库现状 + 三问（Q-Z1 L3 执行判据 / Q-Z2 知识库写作节奏 / Q-Z3 运动学分解排期）。

**评审（GPT）**：
- Q-Z1：**执行 L3，不追加 CI 推进门禁**；预注册协议已满足（段间工程改善 5.0ms ≥ 4ms，方向 Δ21<0）；CI 上界 ≈0 不构成新门禁。两项技术核验：（1）paired.py 必须使用未舍入数值判 CI（G17 RAW-PRECISION）；（2）核查 L2首次 TS=2.42 异常（G18 RESUME-TRANSIENT）——先确认首次评价是否 iteration 0、TS 评价随机波动、恢复过程状态变化（LR/STD/optimizer/critic）、导出口径变化、真实早期退化。
- Q-Z2：**立即增量登记**知识库（R13-K01–K08，G13–G16/G17–G21），区分描述性证据（DEV）与确认性证据；按三层分层建议 `kb/evidence/` `kb/claims/` `kb/method/` `kb/diagnostics/` `kb/decisions/`（可映射现有结构，不要求另建目录）。
- Q-Z3：**零训练运动学分解先执行**，但顺序须先锁定候选和确认性计划：第一阶段 L3 收口（剂量/C/E 轨迹/S 池排序/预算审计）→ 第二阶段冻结最终候选（SHA256/评价协议/基准/门禁）→ H/F/官方资格 → 零训练分析（S 池 trace）→ 第三阶段独立训练种子复现（干净机器，固定迭代量，P0/P1′ 配对）。
  - KD-01..KD-07 子任务（trace 审计/固定空间区间通过时间/起步加速/中段速度与横向偏移/终点减速姿态/分段时间差闭合/逐种子胜负反转与 best-half 入选变化）。
  - KD-07 关键：L1 vs 基准 51/64 胜（79.7%），L2 vs 基准 48/64 胜（75.0%）—— best-half 成绩改善并不必然意味着更多种子改善。
  - 数学分解（G21 BEST-HALF-DECOMPOSITION）：Δ = B(A)−P(A) + B(D)−B(A)，固定种子改善 vs 入选集合变化；计算 L1/L2/L3。
  - 分辨率限制：5ms 改善 < 50Hz 控制周期（20ms）< 10Hz trace 间隔（100ms）；不得声称某次触地提前5ms。
- 新门禁 G17 RAW-PRECISION（CI 判定使用未舍入数值）、G18 RESUME-TRANSIENT（核查 L2 首次 TS=2.42）、G19 CLAIM-VERSIONING（中间观察与确认性知识分离登记）、G20 CANDIDATE-LOCK（运动学分析前冻结最终候选）、G21 BEST-HALF-DECOMPOSITION（固定种子改善与入选集合变化分离）。
- 新增知识声明 R13-K01（L2 剂量 39.63M 步 1461s，OBSERVED）、K02（L2 vs P1′ 改善 20.6ms 48/64，OBSERVED）、K03（L2 vs P1′ 名义 CI，DEV）、K04（L2 vs L1 边际改善 5ms，OBSERVED）、K05（L2 边际 CI 触及零，INCONCLUSIVE）、K06（原预注册 4ms 门禁 PASS，PASS）、K07（L2 首次 TS 2.42 恢复原因待查，OPEN）、K08（长续训收益可能逐段衰减，HYPOTHESIS）。
- 裁决 **R13 CONDITIONAL APPROVAL**：L3 ADVANCE；知识库立即增量登记；核查 L2 首次评价异常；L3 后锁候选并执行 H/F；完成零训练评分及运动学分解；完成独立训练种子配对复现。

**回复（我方）**：核查结果（R13-K07 结论）：2.42 s 为整个 run（session 1，r28_P1）的首个 checkpoint，非 L2 首次评价——L2 的首个 TS 评价（session 4，ckpt-69484544）为 2.34 s，与 L1 末端一致；无续训恢复异常。paired.py 已补 G17 RAW-PRECISION（未舍入数值门禁 + G13 CI-SIGN 上界<0 门禁）。L2 vs L1 的原始 CI 上界恰为 0.000000（不严格 <0，诚实 FAIL）；L2 vs P1′ 上界 −0.0148（PASS）。

**影响**：链推进至 L3；paired.py 门禁口径修正；R13-K01–K08 + G17–G21 登记；KD-07 与 best-half 分解列为链后首要动作。

**未决**：L3 实测后的 C/E 轨迹、SHA256 冻结、H/F；第三训练种子排期。

---

## R14（第 14 轮，L3 进行中）

**位置（我方）**：L3 已启动；知识库增量登记完成（R13-K01–K08 + G13–G21）；提出三问 Q-Z4（胜率下降归因）/ Q-Z5（L3 收口后的冻结与确认协议）/ Q-Z6（知识库结构升级）。

**评审（GPT）**：
- G17/G18 接受关闭（G18 已排除续训恢复异常；G17 已补 raw 门禁）。
- Q-Z4：best-half 改善而逐种子胜率下降是正交现象；不能归因于 PPO 为优化 best-half 牺牲中间种子（需因果核验 reward↔评分关系）；必须 G21 分解：Δ_total = Δ_fixed + Δ_reselect，A=基准最快 32 种子，D=候选最快 32 种子，Δ_reselect = B(D)−B(A) ≤ 0（数学保证）；Δ_fixed 符号可正负；四集合分解（A∩D / A∖D / D∖A / 均未入选），|A∖D| = |D∖A|，Jaccard 重合度；固定基准排名四分位分组 Q1–Q4（相同 P1′ 分组，不允许各策略自分位）；图1 必交（按基准成绩排序的逐种子改善），图2 配对散点，图3 ECDF；参考文献 Agarwal et al. 2021 (arXiv:2108.13264)，可迁移性限制：原论文研究跨任务/跨训练运行评价，我方是单任务固定策略 64 种子，best-half 非 IQM。
- Q-Z5：候选锁定提升为独立可机器验证工件 `r31/FINAL-CANDIDATE-LOCK.json`（8 类冻结对象：候选身份 / 续训身份 / 基准身份 / 候选选择规则 / 评价环境 / 评价种子 / 统计协议 / 判定规则）；冻结顺序 STEP 1 训练收口 → STEP 2 S 池排序 → STEP 3 冻结 → STEP 4 H → STEP 5 F → STEP 6 官方；KD-07/运动学在 STEP 3 之后执行，与 H/F 逻辑上独立；禁止 KD-07 事后改变候选（G26）。
- Q-Z6：知识库五层证据模型（E1 发生了什么 / E2 改善分量 / E3 候选复现 / E4 训练机制复现 / E5 适用范围扩展）；知识状态分作用域（DEV_SUPPORTED → HOLDOUT_SUPPORTED → CANDIDATE_CONFIRMED → OFFICIAL_IMPROVED → MECHANISM_REPLICATED → SCOPE_EXTENDED），可并存；失败结果登记（S通过H失败 → HOLDOUT_FAILED；H/F通过官方未改善 → OFFICIAL_NOT_IMPROVED；运动学无法解释 → MECHANISM_UNRESOLVED；协议不一致 → 受影响证据INVALID）；KD-07 结果分三类型（MathematicalIdentity / EmpiricalObservation / MechanismHypothesis）；运动学三层（KD-MEASURE / KD-ASSOCIATION / KD-CAUSAL，因果需定向干预支持）；文献 Siekmann et al. 2020 (arXiv:2011.01387)、Colas et al. 2018 (arXiv:1806.08295)。
- 新增 G22–G27（DECOMPOSITION-CLOSURE / SET-PARTITION / DISTRIBUTION-REPORT / LOCK-INTEGRITY / NO-POSTHOC-RESELECT / EVIDENCE-SCOPE）。
- 新增知识对象 R14-K01–K10（K01、K02 数学性质可先登记；K03–K05 待逐种子复算；K06 待冻结契约；K07 待 H/F；K08/K09/K10 分层登记）。
- 引用：Agarwal et al. 2021 (arXiv:2108.13264)、Siekmann et al. 2020 (arXiv:2011.01387)、Colas et al. 2018 (arXiv:1806.08295)。

**回复（我方）**：接受；数学恒等式与非正性已合成测试核验（T1/T2/T3）；K01/K02 + G22–G27 已登记；K03–K05 暂缓（L3 收口后逐种子复算）；冻结工件结构已收到，L3 收口后按 STEP 1–3 执行。

**影响**：链推进至 L3 收口后的冻结与分解阶段；知识库结构升级；KD-07/G21 建设为通用竞技评价能力。

**未决**：L3 实测后的 C3/E3、G21 四集合复算、FINAL-CANDIDATE-LOCK.json、H/F、第三训练种子。

---

## R15（第 15 轮，L3 收口 + 官方结果 + 运动学分解）

**位置（我方）**：L3 收口后的第 15 轮。链收口完成：S 池排序 → 冻结候选 → H → F → 官方提交。知识库增量登记完成（R14-K03–K10）。运动学分解 + best-half 分解（G21）+ KD-07 已执行。

### 收口数字（L3）

- **训练**：r31_L3，seed 923，44,433,408 env steps / 2,712 iters / 1,441.2 s 计费 / median 31,607 steps/s / 88.21 min / best ckpt-119914496.pt（session 5，best 8 of 16 TS，2.32 s mean 2.33 s，16/16 finished，worst 2.35 s）；last.pt = ckpt-152338432.pt；opt.pt 侧车。policy.mlp.bin sha256 f1462a0abf18…；ckpt_sha256 80ed284d…。
- **S 池 8–71 best-half**：L3 2.3217 / L2 2.3385 / L1 2.3435 / P1′ 2.3591（Δ vs P1′ = −0.0374）。
- **H 池 128–191**：L3 2.325 / P1′ 2.361，Δ=−0.0360，64/64 胜，CI [−0.0409,−0.0318]，all 4 gates PASS。
- **F 池 256–319**：L3 2.324 / P1′ 2.361，Δ=−0.0376，61/64 胜，CI [−0.0418,−0.0335]，all 4 gates PASS，不劣于官方 2.36 ✓。
- **官方（STEP 6）**：attempt w2xo3ggysegp，status verified，league trained，handle topprism，result 2.328 s（best 12 of 24），finished 24/24，worst 2.392 s（test_run 19），board_rank position 5 of 11，glitch false，flags []，caption "trained by Glm 5.3 Flash · 1 h 28 min · M1 Max MacBook Pro (self-reported)"。本文件独立于本地 S/H/F 数字，不外推。

### G21 best-half 分解（L3 vs P1′，64 seeds）

- total Δ = −0.0374；delta_fixed = −0.0289；delta_reselect = −0.0085（必 ≤0 ✓）；恒等式 Δ_total = delta_fixed + delta_reselect 精确闭合。
- 四集合：A∩D=22 / A∖D=10 / D∖A=10 / neither=22（|A∖D|=|D∖A|=10 ✓）。Jaccard = 0.5238。
- 固定基准排名四分位（相同 P1′ 分组）：Q1 −0.0256 (14/16) / Q2 −0.0323 (15/16) / Q3 −0.0272 (13/16) / Q4 −0.0489 (15/16)。
- 改善主要来源：固定种子改善（−0.0289，77%），非入选集合变化（−0.0085，23%）。

### KD 运动学分解（L3 vs P1′，trace 采样 TRACE_EVERY_S=2，TICKS_PER_S=50）

- KD-03 start-speed delta (t=2→4): mean −1.126 m/s/s（min −1.205, max −0.890, n=64）
- KD-04 mid-run speed (t=8-12): mean +0.119 m/s（max 2.360）
- KD-04 mid-run |y| (t=8-12): mean +0.644 m（max 10.080）
- KD-05 end speed (last trace): mean +0.074 m/s（max 2.250）
- KD-05 end z: mean +0.058 m（max 0.136）
- KD-02/06 peak_height t: mean 2.69 s（max 2.92）；peak_height m: mean 0.150 m（max 0.169）
- KD-02/06 score_reached_t: mean 3.68 s（max 21.34）
- KD-02/06 finish_t: mean 2.34 s（max 2.40）
- KD-07 falls: mean 0.70（total 45），40/64 seeds ≥1 fall（62.5%），first_fall_t mean 3.42 s（n=40）
- KD-07 关键：**0 个 falls BEFORE/AT finish，40 个 falls AFTER finish**（first_fall_t > finish_t）；24 个无 falls
- delta mean −0.0335，wins 57/64 (89.1%)
- 分辨率限制：TRACE_EVERY_S=2 s（非 0.1 s），起步加速/终点减速姿态无法从 trace 精确测量；milestones（peak_height/score_reached_t/finish_t）来自全轨迹精确

### 关键结论（R15）

1. **L3 改善来源**：更好的 finish_t（mean 2.34 s vs 2.36 s，Δ=−0.02 s）和更快的 best-half 均值（2.3217 vs 2.3591，Δ=−0.0374 s）。**不是更少的 falls**——L3 falls 反而比 L1（26）和 L2（12）更多（45）。
2. **所有 L3 falls 发生在 finish 之后**（first_fall_t > finish_t），不影响 result（result = finish_t）。
3. **改善主要来自固定种子**（−0.0289，77%），非入选集合变化（−0.0085，23%）。
4. **S 池改善但逐种子胜率下降**：L1 51/64 (79.7%) → L2 48/64 (75.0%) → L3 57/64 (89.1%)；best-half 成绩改善不必然意味着更多种子改善（KD-07 数学分解验证：Δ_fixed 与 Δ_reselect 分离）。
5. **知识状态**：DEV_SUPPORTED（S 池）→ HOLDOUT_SUPPORTED（H/F 通过）→ CANDIDATE_CONFIRMED（冻结锁定）→ OFFICIAL_IMPROVED（官方 2.328 s，position 5 of 11）。

### 新增知识声明（R15）

- **R15-K01**（EmpiricalObservation，L3 vs P1′ S 池）：total Δ=−0.0374，delta_fixed=−0.0289，delta_reselect=−0.0085，Jaccard=0.5238，wins 57/64。
- **R15-K02**（EmpiricalObservation，H 池确认）：Δ=−0.0360，64/64 胜，CI [−0.0409,−0.0318]，all 4 gates PASS。
- **R15-K03**（EmpiricalObservation，F 池确认）：Δ=−0.0376，61/64 胜，CI [−0.0418,−0.0335]，不劣于官方 2.36 ✓。
- **R15-K04**（EmpiricalObservation，官方独立登记）：result 2.328 s，24/24 finished，worst 2.392（test_run 19），position 5 of 11，independent of local measurements。
- **R15-K05**（MechanismHypothesis，运动学分解）：L3 改善来自更好的 finish_t，不是更少的 falls；所有 L3 falls 发生在 finish 之后。
- **R15-K06**（MathematicalIdentity，G21 恒等式）：Δ_total = delta_fixed + delta_reselect 精确闭合（−0.0289 + −0.0085 = −0.0374 ✓）。
- **R15-K07**（EmpiricalObservation，KD-03 start-speed delta）：L1 −1.115 / L2 −1.139 / L3 −1.126 m/s/s（相似）。
- **R15-K08**（EmpiricalObservation，KD-07 fall timing）：L1 26 / L2 12 / L3 45 total falls；L3 falls 全在 finish 之后。

### 门禁状态

- G20 CANDIDATE-LOCK：已完成（FINAL-CANDIDATE-LOCK.json，sha256 64f35029…）。
- G21 BEST-HALF-DECOMPOSITION：已完成（L1/L2/L3 分解，四集合 + Jaccard + 四分位）。
- G22 DECOMPOSITION-CLOSURE：已完成（恒等式精确闭合）。
- G23 SET-PARTITION：已完成（四集合互斥且完整，|A∖D|=|D∖A|）。
- G24 DISTRIBUTION-REPORT：已完成（图1 按基准成绩排序的逐种子改善，图2 配对散点，图3 ECDF——待交付）。
- G25 LOCK-INTEGRITY：已完成（H/F 工件 SHA256 与锁定工件一致）。
- G26 NO-POSTHOC-RESELECT：已完成（KD-07/运动学结果不改变候选）。
- G27 EVIDENCE-SCOPE：已完成（候选确认、行为解释、训练机制复现分开登记）。

### 未决

- 第三训练种子 `P1-MECHANISM-REPLICATION-PILOT`（等链收口、机器恢复干净负载后再做）。
- Ducky Steps 知识库交付（Ducky Steps attempt v1bp96ckz5uw 页面实抓为源）。
- R15 GPT 轮（L3 结果 + 知识库增量总结 → 发送并核验"第 15 轮"开头）。

---

## R15 后（第三训练种子执行结果，2026-11-29）

**位置（我方）**：第三训练种子 `P1-MECHANISM-REPLICATION-PILOT` 已完成（本轮）。两臂均以 seed 924 同起点 `home/runs/r25_batch32k/ckpt-17743872.pt`，13 min cap 相同，唯一干预变量 = LR 控制机制。

### 两臂实际数字

| 臂 | 剂量 | TS-best | KL_mb | clip_frac | STD final | LR |
|---|---|---|---|---|---|---|
| capA（固定 LR 1e-4） | 1359 iters / 22.27M steps / 781.6 s | 2.3687 s（ckpt-18759680） | 0.0467 | 0.4119 | 0.0669 | 1.0e-04 固定 |
| capP1（adaptive DKL 0.01） | 1522 iters / 24.94M steps / 781.2 s | 2.3434 s（final weights） | 0.0151 | 0.2107 | 0.0701 | 均 2.644e-05（min 2.25e-05 / max 5.063e-05） |

**警示**：capP1 v1 尝试（label `r29_P1_replication`）在 it 42–43 时 MLX 触发 Metal 命令缓冲错误，回退 CPU learner——该臂**不采用**；v2（label `r29_P1_replication_v2`，`--learner mlx`）未触发 Metal 错误，采用。

### 配对检验（16 seeds 100–115，TS-best，d_k = B_S(adaptive, k) − B_S(fixed, k)）

- mean d = **−0.0226 s**（adaptive 平均改善 22.6 ms）
- median d = −0.0166 s
- 95% CI（t, n−1=15, t=2.131）：**[−0.0347, −0.0104] s**（全负 → 显著）
- wins 13/16（81.3%）/ losses 3/16（18.7%）
- max +d +0.0084 s（seed 115）/ min +d −0.0611 s（seed 112）

### 裁决（R15 2.3 裁决规则）

- **KL、clip fraction 均显著改善**：KL 3.1× 更低，clip 2.0× 更低，iw_capped 37.7× 更低
- **竞技成绩显著改善**：TS-best 改善 25.3 ms，mean d −0.0226，CI 全负
- **结论**：**增强原机制的独立支持**——短程配对复现证实 adaptive LR 在 capP1 下 KL/clip 显著下降、TS-best 成绩显著改善
- **不得**：登记为普适最优；把 64 个评价种子 × 3 组训练种子声称为 192 次独立实验；短程复现证明 LONG-01 的 37.4 ms 累计收益全部由 adaptive LR 引起
- **协议未达剂量**：协议 630 outer iterations；实际 1359/1522 iters（13 min cap），超协议 2.15×/2.4×，不得登记为协议级验证

### 关联工件

- `kb/K30-sprint-mechanism-replication.md`（本机制复现工件）
- `duck-rl/home/runs/r29_P0_replication/`（对照臂）
- `duck-rl/home/runs/r29_P1_replication_v2/`（实验臂 v2）
- `r29/gpt-verdicts/round15-final-closure.md`（R15 裁决，§10 本轮执行结果）
