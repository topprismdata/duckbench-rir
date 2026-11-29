# R13 Sprint-LONG-01 增量登记（L2 收口，2026-11-29）

状态前缀：OBSERVED（实测）/ DEV（开发池名义）/ INCONCLUSIVE / HYPOTHESIS / REJECT / PASS

## 实测证据（S 池 8–71，64 seeds，best-half）

| 项 | L1 | L2 |
|---|---|---|
| S 池 best-half | 2.3435 | 2.3385 |
| vs P1′ 基准（2.3591） | Δ=−0.0156，51/64 胜，CI [−0.0212,−0.0100] | Δ=−0.0206，48/64 胜，CI [−0.0264,−0.0148] |
| vs L1 段级 | — | Δ21=−0.0050，34/64 胜，CI [−0.0098,+0.0000]（原始上界恰为 0.000000，G13 严格 FAIL） |
| 实际剂量 | 39.4M steps / 1461 s 计费（中位 35k steps/s） | 39.63M steps / 1461 s 计费（中位 29.8k steps/s，剂量比 ≈1.007） |
| TS 曲线 | first 2.42 → best 2.34（56%） | first（session 4）2.34 → best 2.33（74%） |
| 完赛率 | 16/16 | 16/16 |

- L2 vs P1′：工程阈值（Δ≤−0.006）PASS；G13 CI 上界<0 PASS；CI 上界≤−0.006 PASS。
- L2 vs L1：工程阈值 ≥0.004 改善（−0.0050）PASS；G13 严格上界<0 FAIL（边界 0.000000）。

## 新增知识声明

| ID | 类型 | 内容 | 状态 |
|---|---|---|---|
| R13-K01 | ExperimentOutcome | L2 实际剂量 39.63M steps，1461 s | OBSERVED |
| R13-K02 | ExperimentOutcome | L2 vs P1′ 改善 20.6 ms，48/64 胜 | OBSERVED |
| R13-K03 | StatisticalEvidence | L2 vs P1′ 名义 CI [−26.4,−14.8] ms | DEV |
| R13-K04 | ExperimentOutcome | L2 vs L1 边际改善 5.0 ms | OBSERVED |
| R13-K05 | StatisticalEvidence | L2 边际名义 CI 触及零 | INCONCLUSIVE |
| R13-K06 | GateDecision | 原预注册 4 ms 推进门禁 PASS，允许 L3 | PASS |
| R13-K07 | DiagnosticObservation | L2 首次 TS=2.42 恢复原因待查 → 核查：2.42 为整个 run（session 1，r28_P1）的首个 checkpoint，非 L2 首次评价；L2 首次 TS 评价（ckpt-69484544）为 2.34 s，与 L1 末端一致。**无续训恢复异常** | RESOLVED |
| R13-K08 | MechanismHypothesis | 长续训收益可能逐段衰减（15.6→5.0 ms，68%） | HYPOTHESIS |

## 门禁

| ID | 门禁 | 验收 | 状态 |
|---|---|---|---|
| G13 | CI-SIGN | 修正负值改善口径：CI 上界<0（未舍入） | 已登记，L2 vs L1 边界 FAIL |
| G14 | INFERENCE-ROLE | 开发池名义 CI vs H/F 确认性证据分离 | 已登记 |
| G15 | TRAINING-DOSE | 每段记录实际 steps/iteration/机时及剂量比 | 已登记，L2 比 ≈1.007 |
| G16 | TRACE-RESOLUTION | 运动学结论不得超出采样分辨率（10Hz 采样 vs 50Hz 控制 vs 20ms 周期） | 已登记 |
| G17 | RAW-PRECISION | CI 判定使用未舍入数值；paired.py 已补 raw 门禁（G13 CI-SIGN + 工程阈值 + legacy） | 已实现 |
| G18 | RESUME-TRANSIENT | 核查 L2 首次 TS=2.42 | 已核查，无异常 |
| G19 | CLAIM-VERSIONING | 中间观察与确认性知识分离登记 | 已登记（本文件为分层登记） |
| G20 | CANDIDATE-LOCK | 运动学分析前冻结最终竞技候选（SHA256+评价协议+基准+门禁） | 待 L3 收口 |
| G21 | BEST-HALF-DECOMPOSITION | 固定种子改善 vs 入选集合变化分离 | 待 L3 收口（KD-07） |

## 裁决

R13 CONDITIONAL APPROVAL：L3 ADVANCE（工程门禁通过；保留原预注册 4 ms 阈值）。

- 不追加 CI 上界<0 作为 L3 必要条件（R13 Z1）。
- 知识库立即增量登记（本文件），区分描述性证据（DEV）与确认性证据。
- L2 首次 TS=2.42 核查完成，无异常。
- L3 收口后：锁候选 → H/F → 零训练评分及运动学分解 → 独立训练种子复现（干净机器，固定迭代量，P0/P1′ 配对）。
- 第三训练种子：`P1-MECHANISM-REPLICATION-PILOT`，非方差下界。
- 关键新现象：best-half 改善同时逐种子胜率下降（51/64→48/64）；KD-07 + G21 分解为链后首要动作。

## 文献

- Nosek et al. 2018, PNAS (DOI:10.1073/pnas.1708274114) — 预注册与事后解释区分
- Agarwal et al. 2021, arXiv:2108.13264 — 少运行不确定性
- McLatchie & Vehtari 2023, arXiv:2309.03742 — 选择诱导偏差
- Colas et al. 2018, arXiv:1806.08295 — 种子功效分析

## R14 增量（2026-11-29，L3 进行中）

### R14-K01 / R14-K02（数学性质，已验证）

- **R14-K01 G21 分解恒等式**：Δ_total = B(D)−P(A) = B(A)−P(A) + B(D)−B(A)，其中 A=baseline 最快 32 种子集，D=候选最快 32 种子集，B(X)=候选在集合 X 上的均值，P(X)=基准在 X 上的均值。已用 3 个合成测试核验（恒等、统一改善、最快集合退化）：恒等式 Δ_total=Δ_fixed+Δ_reselect 在 T1/T2/T3 下精确闭合。
- **R14-K02 重选项非正性**：Δ_reselect = B(D)−B(A) ≤ 0（D 是候选成绩最快的 32 种子，其均值不大于任意其他 32 种子的均值）。数学保证，非经验预测。

### G22 / G23（数学门禁，可先登记）

- **G22 DECOMPOSITION-CLOSURE**：Δ_total 的两项分解之和应等于实际 best-half 差值（浮点容差）。合成测试 T1/T2/T3 闭合。
- **G23 SET-PARTITION**：四集合（A∩D / A∖D / D∖A / 均未入选）互斥且完整，n_i 合计 = 64，|A∖D| = |D∖A|。
- **G24 DISTRIBUTION-REPORT**：固定基准排名、逐种子改善 W/T/L、四分位及配对分布（图1 必交：按基准成绩排序的逐种子改善；图2 配对散点；图3 ECDF）。
- **G25 LOCK-INTEGRITY**：H/F 评价工件与 FINAL-CANDIDATE-LOCK 的 SHA256 完全一致。
- **G26 NO-POSTHOC-RESELECT**：KD-07 / 运动学结果不得改变本轮候选（冻结先于分析）。
- **G27 EVIDENCE-SCOPE**：候选确认、行为解释、训练机制复现分开登记，不混合。

### R14 裁决要点（不予重复全文）

- Q-Z4：best-half 改善而胜率下降是正交现象；只能归因于测量分解，不能直接归因于"牺牲中间种子"。必须计算 Δ_fixed、Δ_reselect、四集合、Jaccard、四分位固定基准分组（Q1–Q4）。
- Q-Z5：候选锁定必须成为独立、可机器验证工件 `r31/FINAL-CANDIDATE-LOCK.json`（SHA256、8 类冻结对象），顺序 STEP 1 训练收口 → STEP 2 S 池排序 → STEP 3 冻结 → STEP 4 H → STEP 5 F → STEP 6 官方；KD-07/运动学在 STEP 3 之后执行。
- Q-Z6：知识库结构升级，五层证据模型（E1 发生了什么 / E2 改善分量 / E3 候选复现 / E4 训练机制复现 / E5 适用范围扩展）；知识状态分作用域（DEV_SUPPORTED → HOLDOUT_SUPPORTED → CANDIDATE_CONFIRMED → OFFICIAL_IMPROVED → MECHANISM_REPLICATED → SCOPE_EXTENDED）；失败结果登记（S通过H失败 → HOLDOUT_FAILED；H/F通过但官方未改善 → OFFICIAL_NOT_IMPROVED；运动学无法解释 → MECHANISM_UNRESOLVED；协议不一致 → 受影响证据INVALID）。
- 运动学分解三层：MEASURE / ASSOCIATION / CAUSAL（因果需定向干预支持）。
- G22–G27 已登记；K01、K02 已登记（数学）；K03–K05 待逐种子复算结果（L3 收口后）；K06 待冻结契约；K07 待 H/F；K08/K09/K10 分层登记。

## R15 增量（2026-11-29，L3 收口 + H/F + 官方 + 运动学分解）

### 状态前缀

OBSERVED（实测）/ DEV（开发池名义）/ INCONCLUSIVE / HYPOTHESIS / REJECT / PASS

### 实测证据（L3 收口，2026-11-29）

| 项 | L1 | L2 | L3 |
|---|---|---|---|
| S 池 best-half | 2.3435 | 2.3385 | **2.3217** |
| vs P1′ 基准（2.3591） | Δ=−0.0156，51/64 胜 | Δ=−0.0206，48/64 胜 | **Δ=−0.0374，57/64 胜** |
| H 池（128–191） | — | — | 2.325 / P1′ 2.361，Δ=−0.0360，64/64 胜，CI [−0.0409,−0.0318] |
| F 池（256–319） | — | — | 2.324 / P1′ 2.361，Δ=−0.0376，61/64 胜，CI [−0.0418,−0.0335] |
| 官方（隐藏 24 seeds） | — | — | **2.328 s，24/24 finished，worst 2.392（test_run 19），position 5 of 11** |
| TS 曲线 | first 2.42 → best 2.34（56%） | first 2.34 → best 2.33（74%） | first 2.42 → best 2.32（80%） |
| 完赛率 | 16/16 | 16/16 | 16/16 |
| 实际剂量 | 39.4M steps / 1461 s | 39.63M steps / 1461 s | 44.43M steps / 1441.2 s（median 31,607 steps/s） |

### R14-K03–K10（分层登记，L3 收口后）

| ID | 类型 | 内容 | 状态 |
|---|---|---|---|
| R14-K03 | EmpiricalObservation | L3 vs P1′ 逐种子 delta mean −0.0335（min −0.0820, max +0.0210），wins 57/64 (89.1%) | OBSERVED |
| R14-K04 | EmpiricalObservation | L3 改善分量：delta_fixed=−0.0289（77%），delta_reselect=−0.0085（23%） | OBSERVED |
| R14-K05 | EmpiricalObservation | L3 best-half 分解：A∩D=22 / A∖D=10 / D∖A=10 / neither=22，Jaccard=0.5238，Q1 −0.0256 (14/16) / Q2 −0.0323 (15/16) / Q3 −0.0272 (13/16) / Q4 −0.0489 (15/16) | OBSERVED |
| R14-K06 | GateDecision | FINAL-CANDIDATE-LOCK.json 冻结完成（sha256 64f35029…，8 类冻结对象） | PASS |
| R14-K07 | GateDecision | H/F 门禁通过：H Δ=−0.0360 64/64 all 4 gates PASS；F Δ=−0.0376 61/64 all 4 gates PASS + 不劣于官方 2.36 ✓ | PASS |
| R14-K08 | ExperimentOutcome | 官方结果独立登记：attempt w2xo3ggysegp，2.328 s，24/24，worst 2.392，position 5 of 11 | OBSERVED |
| R14-K09 | MechanismHypothesis | L3 改善来自更好的 finish_t（mean 2.34 s vs 2.36 s），不是更少的 falls；所有 L3 falls 发生在 finish 之后（first_fall_t > finish_t），不影响 result | HYPOTHESIS |
| R14-K10 | EvidenceScope | 知识状态分作用域：DEV_SUPPORTED（S 池）→ HOLDOUT_SUPPORTED（H/F 通过）→ CANDIDATE_CONFIRMED（冻结锁定）→ OFFICIAL_IMPROVED（官方 2.328 s） | OBSERVED |

### G21 best-half 分解（L3 vs P1′，实测）

- total Δ = −0.0374；delta_fixed = −0.0289；delta_reselect = −0.0085（必 ≤0 ✓）；恒等式 Δ_total = delta_fixed + delta_reselect 精确闭合（−0.0289 + −0.0085 = −0.0374）。
- 四集合：A∩D=22 / A∖D=10 / D∖A=10 / neither=22（|A∖D|=|D∖A|=10 ✓）。Jaccard = 0.5238。
- 固定基准排名四分位（相同 P1′ 分组）：Q1 −0.0256 (14/16) / Q2 −0.0323 (15/16) / Q3 −0.0272 (13/16) / Q4 −0.0489 (15/16)。
- 改善主要来源：固定种子改善（−0.0289，77%），非入选集合变化（−0.0085，23%）。

### KD 运动学分解（L3 vs P1′，trace TRACE_EVERY_S=2，TICKS_PER_S=50）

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
- 分辨率限制：TRACE_EVERY_S=2 s（非 0.1 s），起步加速/终点减速姿态无法从 trace 精确测量；milestones（peak_height/score_reached_t/finish_t）来自全轨迹精确

### 关键结论（R15）

1. **L3 改善来源**：更好的 finish_t（mean 2.34 s vs 2.36 s，Δ=−0.02 s）和更快的 best-half 均值（2.3217 vs 2.3591，Δ=−0.0374 s）。**不是更少的 falls**——L3 falls 反而比 L1（26）和 L2（12）更多（45）。
2. **所有 L3 falls 发生在 finish 之后**（first_fall_t > finish_t），不影响 result（result = finish_t）。
3. **改善主要来自固定种子**（−0.0289，77%），非入选集合变化（−0.0085，23%）。
4. **S 池改善但逐种子胜率下降**：L1 51/64 (79.7%) → L2 48/64 (75.0%) → L3 57/64 (89.1%)；best-half 成绩改善不必然意味着更多种子改善（KD-07 数学分解验证：Δ_fixed 与 Δ_reselect 分离）。
5. **知识状态**：DEV_SUPPORTED → HOLDOUT_SUPPORTED → CANDIDATE_CONFIRMED → OFFICIAL_IMPROVED。

### R15 裁决要点

- L3 收口完成：H/F 门禁通过 + 官方提交执行 + 运动学分解 + best-half 分解 + KD-07 已完成。
- 官方结果独立登记（不外推本地数字）；本地 S/H/F 数字是开发池/留出池测量，官方 2.328 s 是隐藏 24 种子测量。
- 第三训练种子 `P1-MECHANISM-REPLICATION-PILOT` 等链收口、机器恢复干净负载后再做。
- 知识库增量登记完成（R14-K03–K10 + R15）。
