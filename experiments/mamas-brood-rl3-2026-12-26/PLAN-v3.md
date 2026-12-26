# RLR3-PLAN-v3（= 复审建议的 v2.1 定点整改版；仅改 5 项残留 + 吸收 P2 四项，已通过条款零变动）

标记串：RLR3-PLAN-v3 ｜ 2026-12-27 ｜ 上游：RLR3-PLAN-v2 + GPT-REVIEW-5ROUNDS-v2（架构 APPROVED，5 项 P1-V2 残留，建议定点复审）

## 0. v2→v3 追溯表（本版改动边界声明）

| 残留项 | 落点 | 已通过条款是否变动 |
|---|---|---|
| P1-V2-01 D 层 checkpoint 分离+判定合同 | §1 | 否（D0–D4 编号保留，仅增子臂与判定类） |
| P1-V2-02 P0-CAL 三级一致性+授权分级 | §2 | 否（§3.5/§8 被本节替代） |
| P1-V2-03 种子闭包+候选生命周期 | §3 | 否（§7.1 被本节替代并强化） |
| P1-V2-04 分流量化+A3 roster 显式化 | §4 | 否（§3.4/§5.1 被本节替代并强化） |
| P1-V2-05 效应量门+唯一参照+完整统计合同 | §5 | 否（§2/§7.2 被本节替代；+15pp 恢复） |
| P2-V2-01..04 非阻断勘误 | §6 | 否 |

## 1. D 层：checkpoint 分离与控制合同判定（P1-V2-01）

### 1.1 诊断子臂（D0–D4 编号不变）
| 子臂 | 权重 | 用途 | 运行面 |
|---|---|---|---|
| D2-W | warm ckpt-0253952 导出 | 已有竞技结果（easy 0.234/hard 0.063）的身份复现 | CLI+离线 |
| D2-F | R2 终档 ckpt-24240128 | 终档运动/竞技退化诊断 | 若无法导出为官方可运行格式 ⇒ 仅训练环境/离线 runner，标 `CLI_UNAVAILABLE`，统计永远不与 D2-W 合并 |

### 1.2 控制合同四类判定
| 检测项 | 处置 |
|---|---|
| 权重 SHA、节点绑定、动作维度不一致 | **硬失败**，暂停后续实验 |
| 动态指令未到达 move 输入 | **硬失败** |
| 同输入下动作裁剪/缩放与声明合同不符 | **硬失败** |
| 合同正确但实际运动能力差 | 记录为**能力缺陷**，不冒充接口故障 |
硬失败与能力缺陷是两个不同诊断结论，禁止互相冒充。

### 1.3 响应测量协议
固定转向指令序列 + 固定初始状态 + 分负载状态（空载 / brood=1 / brood=3）下测指令响应曲线；禁止只用自然对局平均速度判断策略塌缩。

## 2. P0-CAL：独立校准阶段（P1-V2-02）

### 2.1 授权分级（初始状态）
| 权限字段 | 初始值 |
|---|---|
| offline_diagnostics_authorized | owner 决定 |
| cli_calibration_authorized | false（P0-CAL 启动需 owner 单独授权） |
| offline_screen_certified | false |
| bulk_external_reporting_authorized | false |
| official_submit_authorized | false |
循环依赖解除：P0-CAL 是独立阶段，不被 offline_screen_certified 门控；未获 CLI 校准授权时可做纯离线诊断，但结果不得登记为"已通过官方一致性验证的正式筛选证据"。

### 2.2 三级一致性合同
| 层级 | 判定 | 阈值 |
|---|---|---|
| L0 身份 | 引擎版本/对手/程序/权重/种子/边序/终局规则 | 100% |
| L1 结果 | 每配置×对手净胜率差 | ≤5pp |
| L1 逐场 | 同 seed/round/side 的 W-L-BL 分类一致率 | ≥95% |
| L2 机制 | 首次拾取/送达/摔倒/状态转移关键事件 | 无已知系统性偏差 |
| L2 覆盖 | 覆盖拟筛选的速度与转向边界 | 未覆盖域不授权替代 |
95% 为工程阈值（非样本估计）。因双侧理论上为同确定性物理引擎，**先要求逐场一致**；出现差异先解释来源，再决定是否接受容差；无法解释的差异不因数量少而放行。
独立种子簇纪律：64 rounds ≠ 64 独立 seed（每 seed 8 rounds ⇒ 仅 8 个独立簇）；一致性统计按簇计。

### 2.3 规模与回退
D0–D4 × 双对手 × 64 rounds = 640 rounds（含 D2-F 则 768）；rounds ≠ 上报条数（按 CLI 聚合行为另算）。
回退：L0/L1/L2 全达标 ⇒ 离线 SCREEN 授权（仅限已覆盖参数域）；不达标 ⇒ 暂停替代资格、定位差异、重新校准（无授权则 HOLD，仅保留诊断结果）。官方确认/终验始终另需授权。

## 3. 种子闭包与候选生命周期（P1-V2-03）

### 3.1 机器可核集合
historical_exposed_seeds（**登记 = {0..39 全段, 200..215}**；0–31 sanity、8–39 promote、200–215 ts_eval 已暴露）＋ phase0_diagnostic_seeds ＋ calibration_seeds ＋ screen/confirm/holdout_seeds。
闭包条件（冻结前脚本断言）：
```
SCREEN ∩ CONFIRM = ∅ ; SCREEN ∩ HOLDOUT = ∅ ; CONFIRM ∩ HOLDOUT = ∅
HISTORICAL ∩ (SCREEN ∪ CONFIRM ∪ HOLDOUT) = ∅
(DIAGNOSTIC ∪ CALIBRATION) ∩ (SCREEN ∪ CONFIRM ∪ HOLDOUT) = ∅
```
诊断池与校准池可互复用，不入正式三池。
seed 语义核查：若起始 seed 展开为多个 round seed，对**展开后的真实场景身份**查交集，不只比 CLI 入参。

### 3.2 候选生命周期状态机
候选冻结（program+move+sense SHA 三元组登记）→ SCREEN → CONFIRM（Top2+固定参照）→ **唯一候选身份锁定** → HOLDOUT（终验+2×2 归因）→ 裁决/关闭。
- 预注册 A3 同批候选共享 SCREEN/CONFIRM。
- 更换程序、权重、编码器、影响动作的配置 ⇒ **新候选，重新准入**（从 SCREEN 重走）。
- 依据已查看 CONFIRM 结果设计的新候选 ⇒ 必须用新的未暴露确认池。
- HOLDOUT 在所有候选身份锁定前不得开封。
- 2×2 四臂在 HOLDOUT 开封前登记，禁止终验后临时追加对照。

## 4. 分流量化与 A3 roster（P1-V2-04）

### 4.1 A3 第一批正式 roster（消除计数歧义）
**13 个正式配置；控制类 V/G/W/P 仅改 seek，home 固定。**
K:1,2｜R:2,6｜V:0.12,0.24,0.30｜G:1.5,4.5｜W:0.4,0.8｜P:对齐加速｜共用基准:1 ⇒ 2+2+3+2+2+1+1=13。
若 Phase 0 判定主要问题在 home ⇒ 改镜像 home-only 批次，**必须在第一场正式筛选前冻结**，不得边跑边换。

### 4.2 诊断判据表（可机器执行）
| 编号 | 触发条件 | 分流 |
|---|---|---|
| DX-01 | 权重/指令/运行时合同硬错误（§1.2 前三类） | D，暂停其他层 |
| DX-02 | 匹配指令下 RL 实际前进响应 < walk 的 50% | D/C 诊断 |
| DX-03 | 成功拾取 episode 比例 ≤10% | A/B 诊断 |
| DX-04 | 已拾取 episode 中成功送达比例 ≤20% | A/C 诊断 |
| DX-05 | 携带态归一化摔倒率 ≥ 空载 2 倍 | C 诊断 |
| DX-06 | 首次交付成功率 ≥70% 但 hard <45% | A/E 诊断 |
| DX-07 | 目标切换 ≥ 匹配正对照（D0 同程序 walk）的 2 倍，单位=次/有效追踪秒 | A/E 诊断 |
| DX-08 | 关键数据缺失或分母不足 | INCONCLUSIVE |

### 4.3 判据冻结细则
- 摔倒率按有效运动/携带**暴露时间**归一化，不比次数。
- 分母为零 ⇒ `UNAVAILABLE`，禁止以 0 替代。
- 条件事件 <20 ⇒ 不作确定性归因（登记最低有效样本量）。
- 空载基准为零 ⇒ 不算倍数，用预注册绝对差或标证据不足。
- 多故障优先级：合同错误 > 运动 > 导航 > 交付 > 对抗效率。
- 诊断命中 = 取得对应分支**研究资格**，≠ 训练授权。

## 5. 统计与晋级合同终版（P1-V2-05）

### 5.1 唯一参照冻结
| 角色 | 固定对象 |
|---|---|
| 主程序基线（晋级配对参照） | **D1：P0 + formal1 导出** |
| R2 历史比较 | D2-W：P0 + warm |
| R2 塌缩诊断 | D2-F：P0 + 终档 |
| 原生能力基线 | D0：P0 + walk |
| RL 增量参照 | P1 + walk |
| 历史竞技参照 | D3（兼容时） |
前提：首批 A3 冻结 move = formal1 导出（预注册默认；owner 改选 warm 则筛选前同步更换主基线与矩阵 R 臂）。

### 5.2 晋级门（恢复 +15pp）
**G-COMP · 竞技晋级**（全满足）：easy 全样本 ≥70%；hard 全样本 ≥55%；相对固定 P0-R（D1）配对提升 ≥15pp；程序提升 95% CI 下界 >0。
**G-RL · RL 正向增量**（独立判决）：P1-R vs P1-W 同程序；全池同 seed/边序/对手配对；增量点估计 >0；增量 95% CI 下界 >0。
双门独立输出：G-COMP 过 + G-RL 过 ⇒ RL 增量与程序优化双证；G-COMP 过 + G-RL 不过 ⇒ 程序优化有效、RL 未证明；其余组合按 §2.2 允许声明表（v2 §2.2 原文沿用，未改动）。
灰区补齐：easy≥70% 且 15%≤hard<45% ⇒ HOLD；easy≥70% 且 45%≤hard<55% ⇒ CONFIRM 可续跑、HOLDOUT 不晋级。

### 5.3 统计细则最小补丁
bootstrap_unit=seed cluster｜samples=10000｜rng_seed=20261227｜CI=percentile 0.025/0.975｜pairing=同 seed 全部 rounds+边序+对手｜hard_primary=true｜easy_role=sanity/non-regression｜best_half 并列=seed_id 升序、奇数=floor(n/2)｜missing_pair=INVALID 不静默删｜score 分母=W+L+BL（其余终局按官方规则预注册）。
best_half/bottom_half 保持研究指标身份，不替代完整池因果统计。

## 6. P2 勘误吸收（非阻断）
- P2-V2-01：评级中间区间 = 1462≤rating<1520（v2 笔误修正）。
- P2-V2-02：评级成熟条件（读取时点/最少对局/provisional/版本身份/对手覆盖的数值）在正式提交前单独冻结。
- P2-V2-03：C0 定义 = **formal1 原 reward 等步数续训**（非 R2 PBRS 重跑）；须匹配初始化/步数/对手分布/ckpt 选择规则；单次补跑不能完全恢复 R2 历史因果。
- P2-V2-04：A1 循环时间 = 60s/4=15s，为四鸭目标的**诊断红线**，非必败判据。

## 7. 执行序列（修订）
PHASE_0_DIAGNOSTICS(D0–D4+全链遥测) → P0_CAL(需 owner 授权) → D_CONTROL_CONTRACT → A3_SCREEN(13 roster) → CONFIRM(Top2+D1) → 候选身份锁定 → HOLDOUT(2×2 预注册) → 双门裁决。
分流按 §4.2；候选变更按 §3.2 重准入。
权限现值：training_authorized=false｜cli_calibration_authorized=false（待 owner）｜bulk_external_reporting=false｜official_submit=false。

## 8. 冻结自查与复审请求
- [x] P1-V2-01 §1　[x] P1-V2-02 §2　[x] P1-V2-03 §3　[x] P1-V2-04 §4　[x] P1-V2-05 §5　[x] P2 四项 §6
- 已通过 7 项 P1 与架构章节零改动（除 §0 表所列被替代章节）。
- 请按 v2.1 定点复审协议：仅裁决 5 项闭合 + 已通过条款不变性；终裁 APPROVED（冻结）/ REVISE+残留。
