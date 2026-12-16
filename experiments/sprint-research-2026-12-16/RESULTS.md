# Sprint 零训练探针结算（P0 DG-4 / P1 DG-5 / P2 DG-8）— 2026-12-16

> **2026-12-17 收口**：所有者决策 c — 接受 2.217350 s（官方第 3），Sprint 收口，H3 剩余路径关闭；见 `CLOSEOUT-2026-12-17.md`。

执行授权：用户 2026-12-16「同意」（RESEARCH.md §5 的 P0–P2，零训练，不碰预算闸）。
全部为只读回放/冻结权重梯度检查，**零训练分钟、零提交、零 RUN decision**。
环境：duck-rl kit 1.31.2，Python env（MuJoCo 3.14.0，与 TS 同物理；Python≠TS 官方口径，诊断用）。

## 产物与哈希

| 文件 | 说明 |
|---|---|
| `dg4_late_impulse.py` / `dg4_late_impulse.json` | P0 探针 + 32-seed 结果 |
| `dg5_gradient_shape.py` / `dg5_gradient_shape.json` | P1/P2 探针（v2）+ 32-seed 结果 |
| `RESEARCH.md` | 研究文档（本轮更新 §4/§5 状态列） |

sha256（结算时点，`sha256sum` 实测，可复算；脚本同目录）：
- dg4_late_impulse.json `42673b3c279f15c1d57e7226f867725120804f4d6b825bdc96abe00f815d14f1`
  （2026-12-16 修订版：剔除 DNF seed 33、加 J_other/闭合失败 seed 列名、verdict 字段由被混淆判据
  产生的 `H1_BRAKING_SUPPORTED` 更正为 `H1_INCONCLUSIVE_RATIO_CONFOUNDED`——下游引用以此版为准）
- dg5_gradient_shape.json `4566e8c320bd4132f59943e48ffd0a6d650d88dc45d415dc81f6972663f6364c`
  （重跑逐字节一致=确定性验证；actor-vs-部署 move 一致性 1.43e-6；32/32 完赛）

---

## P0 — DG-4 LATE-IMPULSE（现役组装体逐脚接触冲量取证）

**装置**：`program_sprint-a2-deploy`（drive→finish@1.8）schedule 回放，drive=`base-0`（mv_1eb43cdeffba），
finish=`policy`（mv_ce82786c9824），seeds 8-39，nominal physics，substep 级 `duck_contact_forces` +
`mj_contactForce` 逐脚分解（先分脚后合并，DG-4 规范）。**动量闭合**（e09 门 |eps|≤max(0.02,0.1|dp|)）：完赛 31/32（seed 33 跌倒，schedule 模式无
recover 节点，已从全部机制统计剔除）；逐 zone 闭合通过率：0–3.5 m 全部 **1.00**，3.5–4 m **0.94**
（失败 seed 30、36），4–4.5 m **0.90**（失败 seed 12、18、28）——晚段失败源于末速差小时 0.02 N·s
绝对底主导，力统计的中位数只取闭合通过 seed。**J_other = J_all − (Jp+Jn) = 0.000**（逐 zone）：
全部接触冲量都归到脚掌 geom，无非脚漏归因。Python env finish 2.213–2.249。

### 读数（中位数，完赛且闭合通过的 seed，n=31；JSON 有全量）

| zone | Jp (N·s) | J− (N·s) | \|J−\|/J+ | J−前25%stance占比 | cone p95 / ≥0.98占比 | duty L/R | stance L/R ms | ω p95 | >6.8占比 | >20.2占比 | Σ\|τ\| |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0–1 | 1.547 | −0.040 | 0.026 | 0.31 | 1.000 / 18% | 0.22/0.32 | 58/64 | 10.98 | 0.37 | 0 | 3.79 |
| 1–2 | 0.282 | −0.064 | 0.216 | 0.31 | 1.000 / 6.8% | 0.20/0.10 | 45/45 | 11.57 | 0.52 | 0 | 4.15 |
| 2–3 | 0.221 | −0.134 | 0.608 | 0.39 | 0.997 / 6.2% | 0.10/0.21 | 40/42 | 12.19 | 0.57 | 0 | 3.99 |
| 3–3.5 | 0.065 | −0.053 | 0.789 | 0.42 | 0.890 / 5.0% | 0.20/0.00 | 40/20 | 12.28 | 0.47 | 0 | 4.22 |
| 3.5–4 | 0.086 | −0.061 | 0.602 | 0.41 | 0.909 / 5.6% | 0.00/0.20 | 18/40 | 12.80 | 0.54 | 0 | 4.26 |
| 4–4.5 | 0.093 | −0.073 | 0.682 | 0.68 | 1.000 / 9.5% | 0.17/0.17 | 35/35 | 12.99 | 0.56 | 0 | 3.98 |

**冠军力对照不可得（已验证）**：bonuck 的 mv_50fbc7d23959 / mv_007d13761b69 / mv_8e313db24037
不在本地 move index（CLI 索引共 102 个 move id，均无匹配；2026-12-16 实测）——权重私有，
H1 无法用冠军力数据判定。

### 判决（对预注册规则的诚实修正）

预注册规则「|J−|/J+ ≥ 0.35 ⇒ H1 成立」**被本轮数据证伪为不可判据**：巡航稳态下净冲量→0
（closure 的 dp_x≈0），牛顿力学**必然**给出 |J−|≈J+（比值→1）。比值 0.03→0.22→0.61→0.8 的趋势
只反映「何时停止加速」，不区分"制动过多"与"任何稳态步态"。**H1 维持 UNRESOLVED**（无冠军力数据，
无法分离"过度制动"与"正常稳态"）。本轮真正确立的是四条新事实：

1. **接触形态差（首次直接测量，已双仪器验证）**：每脚 duty 仅 0.16–0.32，单脚 stance 20–45 ms，
   摆动中位 **0.22 s**，巡航段约 **64% 的 tick 双脚同时腾空**。**验证**（advisory 要求的交叉校验，
   2026-12-16 补）：
   - **TS 官方回放独立证实**：/tmp/ours_s*.traj 的 `feet_on_ground` 列（23 个可读 seed，1 个截断跳过），
     竞速窗（帧 0→4.5 m）均值 **0.374 脚**（每脚 duty **0.187**），**81.3% 竞速帧双脚腾空**、18.7%
     双脚着地、**取值只有 {0,2}（从未单脚支撑）** —— 同步双足跳。全文件均值 1.815 是赛后站立帧
     主导（1390/1501 帧），不构成反证。
   - **探针 vs env state 列**：逐 tick 一致率 92–97%（113 tick 中仅 3 个过渡 tick 分歧）。
     附：先前的均值不一致（R 0.21 vs 0.005）是校验脚本自身的索引 bug
     （`LAYOUT["feet_contact"][0+1]` 取的是该字段的宽度 2 而非右脚列），非探针缺陷，如实记录。
   - 对照 K71 §11 的 bonuck 记录（**KB 来源，非本轮重测**：s13 末段 1.16 s 窗口内
     `feet_on_ground` 恒 1–2、每脚 duty≈0.65、无腾空相；K71:220-223 明言该列为 0/1/2 计数只
     见于 bonuck，`/tmp/champ_s*` 是 quacker 的 9–18 另一量，不可混用）。
     我们的步态是**同步双足跳**（{0,2}），胜者是**连续双支撑走**（{1,2}）—— 形态差是数量级的，
     且我方侧两台仪器（Python 接触力、TS 接触列）一致。
2. **摩擦锥骑线事件真实存在**：cruise 5–9% 的接触 substep 锥比 ≥0.98（p95 达 0.95–1.00），
   与 E09-P2 的"滑移被摩擦锥吸收"一致；但多为触地/离地低法向力瞬间。
3. **执行器区域确认**：腿部 |ω| p95 12.8–12.9 rad/s，54–57% 的腿-substep 在 6.8 rad/s PWM 拐点
   之上（该区可用扭矩只剩平台 25–54%），0% 触及 20.2 空载；Σ|τ|≈4.0–4.3 N·m ⇒ vin sag 至 ≈7.0 V。
4. **制动时序随速度前移**：J− 落在 stance 前 25% 的占比从 0.31（加速段）升到 0.68（末段）。

**已知偏差**：schedule 模式按 t=1.8 切换 drive→finish，无 recover 节点，1/32 seed 跌倒终止
（TS 官方 32/32 完赛）；对 cruise 窗口冲量统计无实质影响。Python≠TS（跨 ~10–30 ms 级），
所有数字是机制诊断口径，不是榜面口径。

---

## P1 — DG-5 稠密晚速项梯度形状（v2 估计器）

**装置**：单节点 `run` 谱系环境（programs/sprint-fast，spawn，与 r9/r10 臂同），冻结
dg11r_sc60 权重（=现役 drive move，sha dd1af460），**生产采集分布**（策略自身高斯采样，
σ=ckpt log_std 0.077–0.091），32 episodes/3663 ticks；价值用同 ckpt 的 critic（生产 GAE
γ=0.99 λ=0.95，批归一化）；真 PPO batch 上取候选项 vs 基线的**精确梯度差**（无 step）。
actor-vs-SimdMlp 一致性 1.4e-6；**对照全过**：base+zero ≡ base（精确相等），poscontrol
原始奖励质量 100% 落在 metric>3.2（掩膜接线正确）。
v1 估计器缺陷（确定性轨迹+新鲜采样动作 ⇒ E[∇logπ·s]=0，测的是 score-norm 噪声）已在 v2 修正，
v1 冒烟的 H2/H4=true 作废。

### 读数

| 项 | w | 触发（gate 内占比） | late 梯度占比 | focus 比 | \|Δg\|/\|g_progress\| | cos(Δg, base) |
|---|---|---|---|---|---|---|
| late_dense `clip(fwd−2.6)·I[x>3.2]` | 1.0 | **8.2%**（863 个晚 tick 中 71） | 0.721 | 1.36× poscontrol | **0.0005** | −0.010 |
| 同上（权重敏感性） | 3.0 / 10.0 | — | 0.721 | — | 0.0015 / **0.0051** | — |
| zone_poscontrol `I[x>3.2]` | 1.0 | — | 0.528 | 1.0（基准） | 0.0396 | — |

### 判决：**DEAD**（分级：非 STRUCTURALLY_NULL，属 GRADIENT 饿死）

GEG 术语分级：gate 在 8.2% 的晚 tick 有激活（>0）⇒ **非 STRUCTURALLY_NULL**（R10 的零暴露
教训不适用）；但信号量级在该分布上被饿死——按 GEG-04 视界口径报：γ=0.99、λ=0.95、
(γλ)^41≈0.081、(γλ)^95≈0.0066、γ^64≈0.526；正对照（zone_poscontrol，同支持掩膜）focus=1.0 基准
可被仪器看见（GEG-01 sham/正对照齐备）。形状是对的（梯度确实集中在晚期，1.36× 于同支持掩膜），但**量级饿死**：在现役自身状态分布上，
晚区 fwd>2.6 只占 8.2%（晚区峰值仅 2.79 —— DG-6 的 2.608 盆地锁直接表现为梯度饥饿），
权重拉到 10 信号仍只有 progress 项的 0.5%；要到 0.10 需 w≈200（不可用，会淹没整个奖励面）。
cos(Δg, base)≈0 ⇒ 与现有梯度正交、纯噪声级。
另一条路「rate-limited v_ref ramp」数学上退化为已关闭的 clip 族（R9 HOLD：B−A=+9 ms；
R10 INCONCLUSIVE_AT_DOSE：formative 步态够不到暴露区）。**DG-5 稠密晚速族两种读法均关闭。**

---

## P2 — DG-8 air_time（速度门控摆动窗）梯度形状

**装置**：同 P1 batch；候选项 = Σ_feet I(tmin(v)<air_time<0.25s)，tmin 随 v 从 0.10→0.05
线性门控（K71 §10 的移植修正），w=3.0（上游 canonical）；相位对照 = I(任一脚触地)（同机制、
相位翻转）。

### 读数

- 暴露充分：93.4% 的腾空 tick 在窗内（摆动中位 0.22 s，52% 的摆动落在 (0.05,0.25)）。
- 信号不小：|Δg| = 14,885 = progress 梯度的 **19.4%**（w=3.0，足以扰动训练）。
- **相位判别失败**：air 项梯度落在摆动相 tick 的占比 **0.6127**，相位翻转对照 **0.6143**
  —— 两者几乎相同，且都 ≈ 摆动 tick 的自然占比 0.640。GAE（γλ=0.9405，有效视界 ~17 tick
  ≈0.34 s）把任何稠密项的梯度在相位上抹平：**该项没有摆动相特异性**，只会作为全局广播
  加项起作用。GEG-04 预测「梯度质量落在摆动 tick」被证伪。

### 判决：**DEAD**

与 K71 §11/§12 的既有证据（胜者无腾空相、步频三方同为 3.33 Hz、DG-8 已退役）一致并补上
梯度侧证据：air_time 不是"把梯度压到摆动动作"的杠杆，是又一项稠密广播项。

---

## 综合结论与下一步（交所有者决策）

三条零训练探针同向：

1. **盆内奖励杠杆已三重关闭**（且 H3 的形态靶子已由 TS 官方回放接触列独立证实，非单一仪器结论）：
   DG-5 梯度饿死（本次）、DG-8 无相位特异性（本次）、
   clip 族 R9/R10 已关（此前）。加上 DG-6 的 212 行为存档无一 ≥2.7 m/s ——
   **在现役盆地内用奖励形状买 48 ms 的路走完了**。
2. **唯一还活着的机制假说是 H3（换盆地/换形态）**，且 P0 给了它一个可观测的形态靶子：
   duty 0.2 vs 0.65、stance 20–45 ms vs 连续双支撑、摆动 0.22 s vs 0。
   可选形态（全部需要预算 + 新 prereg + GPT relay，R10 治理）：
   a. ~~**接触形态目标**（duty/双支撑占比作为塑造项或课程）~~ —— **已测，未过梯度门（2026-12-17，
     DG-13，见下 P3）**：8 候选零 ALIVE；零训练堵死这条奖励塑形路；
   b. **BC 模仿**胜者 24 条公开轨迹的相位/足端序列后退火（K71 DG-11 路线）；
   c. 接受 2.217 现状（官方 #3，达标线早已过）。
3. P0 的接触形态测量本身已成为新_arm 的 prereg 基线数据（JSON 在档）。

不跑任何训练/提交；所有训练路径按 §7 治理前置等待所有者。

---

## P3 — DG-13 接触形态塑造臂梯度门（H3 option (a)，2026-12-17，零训练）

**授权**：所有者 2026-12-17「选 a，接触形态塑造臂，先过梯度门再谈训练」——只跑零训练梯度门，不占预算闸。

**装置**：复用 DG-5 v2 仪器（`dg13_contact_shape_gate.py` 直接 import `dg5_gradient_shape.py`）：
冻结 dg11r_sc60 actor+critic、单节点 sprint-fast 谱系 env、生产采集分布（策略自身高斯 σ=ckpt
log_std）、32 episodes 种子 8-39（另两独立批次 40-71、72-103 做跨批复现）、生产 GAE γ=0.99
λ=0.95、批归一化优势、epoch-0 PPO surrogate 精确梯度差、GEG-04 四量。对照组全过：
actor-vs-SimdMlp 1.4e-6、zero_negcontrol 梯度差 0.0、zone_poscontrol 原质量 100% 落在晚区。

**候选**（每 tick 速率，feet_contact 列派生）：flight_pen、stance_bonus、double_bonus、
stance_moving_bonus、stance_late_bonus、stance_early_bonus、double_moving_bonus、
flight_centered（零均值诊断变体）+ 对照 zone_poscontrol / zero_negcontrol。

**判据（冻结，经两条诚实修正）**：
- 原始冻结判据有 `half_cos ≥ 0.5`（半批方向稳定性）。**标定失败**：基线梯度自身的半分 cos =
  −0.007、progress 项 +0.035、zone_poscontrol 的 Δ 梯度 −0.163 ⇒ 16 seed/半的 PPO batch 梯度
  方向就是噪声主导，该判据不能区分任何候选（错误地驳回正对照）⇒ 删除，改报为诊断项并用
  独立种子批次（40-71、72-103）的标量指标复现替代。
- `cost ≤ 8%` 按 per-episode 积分定义，被 **zero-mean 抵消漏洞**（advisory 2026-12-17 指出）：
  flight_centered 每 episode 内正负抵消（stance≈0.36 vs flight≈0.64）使积分 cost≈0.1% 而每-tick
  摆幅是基线速率的 ~54%（隐匿的 7× 时间罚） ⇒ 追加 **amp 条款**：处理后的 mean_ticks |w·term_rate|
  / mean_ticks |base_rate| ≤ 8%。修后 flight_centered 在 w=1 的 sig=0.0137 ⇒ 饿死，漏洞关闭。
- **特异性条款（advisory 2026-12-17 第 2 条，补 DG-5 的 focus_ratio 思路）**：非对照候选在 w_max 上
  与 `zone_poscontrol`（同支持空间掩膜 I(metric>3.2)）的梯度 cos ≥ 0.90 → **POSCONTROL_CLONE**
  （GAE 把接触子集抹平成空间掩膜，DG-8 教训重现；不是独立形态机制）。
- 最终判定：exposure<5% → SIGNAL_UNOBSERVABLE；无 cost≤8% 且 amp≤8% 的权重 → COST_EXCEEDED；
  w_max 上 signal<0.10 → GRADIENT_EXTINGUISHED；shape（正交于长度梯度）<0.10 →
  CONFOUNDED_WITH_LENGTH_GRADIENT；cos_with_pos ≥ 0.90 → POSCONTROL_CLONE；全过 → ALIVE。

**读数（批次 A，种 8-39；B/C 为独立复现，标量一致）**：

| 候选 | expo | w_max | cost | amp | signal | shape | cos_len | 判词 |
|---|---|---|---|---|---|---|---|---|
| flight_pen | 0.640 | 1.0 | 5.4% | 5.2% | 0.030 | 0.013 | +0.893 | **GRADIENT_EXTINGUISHED**（9 成是长度梯度伪装：长 epis 少罚） |
| stance_bonus | 0.360 | 1.0 | 3.1% | 2.9% | 0.020 | 0.014 | −0.720 | GRADIENT_EXTINGUISHED |
| stance_moving_bonus | 0.308 | 3.0 | 7.8% | 7.5% | 0.051 | 0.030 | −0.804 | GRADIENT_EXTINGUISHED |
| stance_early_bonus | 0.168 | 3.0 | 4.3% | 4.1% | 0.082 | 0.080 | −0.218 | GRADIENT_EXTINGUISHED |
| double_bonus | 0.047 | 10.0 | 4.0% | 3.8% | 0.095 | 0.095 | −0.066 | SIGNAL_UNOBSERVABLE（竞速窗双支撑 0%） |
| double_moving_bonus | 0.018 | 10.0 | 1.5% | 1.5% | 0.045 | 0.045 | −0.059 | SIGNAL_UNOBSERVABLE |
| flight_centered | 1.000 | 1.0 | 0.1% | 3.7% | 0.014 | 0.014 | +0.052 | GRADIENT_EXTINGUISHED（amp 条款后） |
| stance_late_bonus | 0.068 | 10.0 | 5.8% | 5.5% | 0.110 | 0.104 | +0.321 | **POSCONTROL_CLONE**（与 zone_poscontrol 梯度 cos 0.949/0.916/0.962 三批，norm 比 0.96–1.01） |
| zone_poscontrol（对照） | 0.236 | 3.0 | 6.0% | 5.7% | 0.114 | 0.107 | +0.352 | 同支持正对照（仪器可看见） |
| zero_negcontrol | 0 | 10.0 | 0 | 0 | 0 | 0 | 0 | 接线对照精确 |

**跨批复现**（B=40-71，C=72-103）：全部标量在 ±0.02 内一致；三批 `ALIVE` 均只剩正对照本身
（zone_poscontrol，仪器可见性证明）；三批 stance_late_bonus vs poscontrol cos = 0.949 / 0.916 /
0.962，均被判 POSCONTROL_CLONE。C 批出现 1 个跌倒 seed（terr-fall n=1，GEG-04 终值记录正常）。

**环境口径注**：本门禁回放的是**单节点训练 env**（program sprint-fast，与 r9/r10 臂同分布）。
其竞速窗（metric>0.5）接触分布为 {0: 70.6%, 1: 29.4%, 2: 0.0%}，而 P0 的 TS 装配回放是
{0: 81.3%, 2: 18.7%}（同步双足跳，无单支撑）——**同权重、不同 env 给出不同步态拓扑**
（训练 env 有单支撑、装配无；装配有双支撑、训练 env 无）。因此本门禁里 double 项天然零暴露
是 env 口径所决定（也是 H3 的一个材料性发现）；另本回放 ticks=3663 与 dg5 同量（同 rng 种子
20261216 逐字节可复现），两仪器共用同一 batch 口径。

**判决**：**接触形态塑造臂（H3 option (a)）未过梯度门 —— 零候选 ALIVE，不进入训练。**
机制解释：
1. **现役分布上飞行/支撑项本身信号饿死**——最直接的 flight_pen（w=1，cost 5.4% 合法）signal
   只有 0.030（<0.10 门），且 89% 与长度梯度（"短 episode 更好"）同向，真正正交的形态成分只剩
   progress 梯度的 1.3%；把权重拉到 10 要到 54% 成本（>8% 门）且 90% 仍是长度梯度。
2. **双支撑/晚段接触项暴露≈0（竞速窗 0% 双支撑、6.8% 晚段单支撑）**——不是梯度问题而是分布
   问题：现役策略在目标区根本不产生该形态，稠密项无暴露（与 dg5 的 8.2% 暴露同型但更极端）。
3. 唯一数值过线的 stance_late_bonus 是 **zone_poscontrol（晚区位置项）的近克隆**（cos 0.95，
   三批 0.92–0.96）——它奖励的是"在 3.2 m 之后"，与接触形态无关；训练它等于重训一个 DG-5 已
   证伪的晚区位置项 ⇒ 特异性条款判 POSCONTROL_CLONE。**本门禁的 ALIVE 集合（三批）只剩正对照本身。**
4. 结论与 DG-5/DG-8 同向：**在现役分布上用奖励稠密项塑形不可行**；改变接触形态需要先改变
   分布（新 donor / BC 模仿胜者轨迹），即 H3 的 b/c 路径，而非奖励项。

**产物 sha256**（2026-12-17 修订版，含 specificity 条款；下游引用以此版为准）：
- `dg13_contact_shape_gate.py` `548b6d6a655596065393dae8be7cbbf600c2c8fd03747aff196430ea394255db`
- `dg13_contact_shape_gate.json`（A，8-39）`011fc82ca1a89a12291b5c935544669a6cc7cbb28dd5c59673c9f90bbe6acda7`
- `dg13_contact_shape_gate_batchB_40-71.json` `e265481dd9ba10bc2d7579e587aa0a2790c397dccd77ae9f474a128ded3906d5`
- `dg13_contact_shape_gate_batchC_72-103.json` `8bfa881ca4c7253e941386d4657ace6513fae47dec03bd3bf6c6114a4d994dd4`
  （前一版 sha 的 JSON 已被本轮 specificity 条款重跑取代）

**治理状态**：零训练分钟、零提交、零 RUN decision；预算闸（plan-budgets.json 缺失，GOV-1）未触碰。
所有数字为 Python env 机制诊断口径（与 DG-4/DG-5 同装置、同口径）。

---

---

## P4 — DG-15 BC 动作标签可模仿性门（H3 option (b)，2026-12-17，零训练）

**授权**：所有者 2026-12-17 选择「A」——先跑 BC 可模仿性零训练门（判据：能否从公开轨迹恢复 14 维动作标签）。

**前提核验（本轮新增）**：quacker 的 10 个 raw move id（`mv_004f428eb1d9` 等）在本地 CLI move 索引
`moves.json`（110961 B）与 `moves-board.json`（379677 B）**均无命中** ⇒ 权重不可得；`/tmp/champ_s*.traj`
共 25 个文件，除 `s30`（89 B 残桩）外还有 `s10` 无过线（max x=3.30 < 4.5）⇒ **23 条可用竞速窗轨迹**
（此前 RESULTS 口径「24 条」是把未过线的 s10 也算入）。DUCKTRJ1 = qpos(21)+3 tail，**无 action 列、无 obs 列**。

**来源（provenance）已核**：用 tail[0] = `torso_reach` 列对账 attempt `4k2cu6fd2ukn` 的 `per_seed`
（2026-12-17 补核）：**23/23 条过线时间与 official `finish_t` 完全相等（误差 0.0）**，文件名序号 =
official ordinal（`s10` 对应 ordinal 10 的 DNF，`s30` 无对应 ordinal）。此前「0/24 匹配」的旧读数是拿
root x（qpos[0]）当 finish 线且拿 `traj_sha256` 去比造成的——official finish_t 来自 `torso_reach` 列，
而 server 的 `traj_sha256` 与本地下载字节哈希口径不同；两项均不构成来源存疑。次要遗留：帧 0 的
dx/dy/yaw 在 python `prng.episode_label('sprint',6,N)` + DR 常数下未能逐位复现（可能是当时 TS 版本
DR 或标签流差异）；身份锚定以 23/23 精确 finish_t 为准。

**装置**（`dg15_bc_imitability_gate.py`，复用 DG-5/DG-13 同款单节点 sprint-fast env，nominal draws）：
- 真值映射校准（合成轨迹验证）：BAM delay ring 4 substep + 每 tick latch 一次 ⇒ `a_k` 作用于
  **帧 k+1 → 帧 k+2**；tick 0 用 reset 默认目标（帧0→1 与动作无关，误差 0.0）。
- 逐 tick 逆解：base = 观测帧 k+1 的 qpos + 中心差分估 qvel（BAM/ctrl/lag 清零、ring=default），
  target = 观测帧 k+2；14 维 LM（15 iters，h=1e-3，lam0=1e-2）。
- 开环回放：帧0 → 中性 tick（默认目标）→ 帧1 → 依次施加恢复的 a_0..；与观测比根 x / 关节角。

**对照**：
| 对照 | 结果 |
|---|---|
| WIRING（用真值动作序列回放合成轨迹） | max\|Δqpos\| = **0.0**（< 1e-5 过） |
| POSITIVE（合成已知动作，同装置逆解+回放） | action rms **0.889** / max 14.8；open-loop 根 x max 误差 **4.07 m**；joints max 1.94 rad；**pos_pass=False** |
| NEGATIVE（零动作开环） | quacker 平均 x max 4.38 m，与恢复动作的 4.46 m **无正向 margin**（负 margin −0.07） |

**判决**：**`NOT_EVALUABLE_INSTRUMENT_CANNOT_RECOVER`**（冻结规则命中：阳性对照本身未过
«x_max ≤ 0.10 m 且 |finish_frame_err| ≤ 2» ⇒ 装置在真值已知时都不能恢复标签，对 quacker 不作任何
可恢复性断言）。23 条 quacker 轨迹逆解逐 tick 残差中位 1.8e-3–2.6e-2、开环 x max 4.34–4.55 m、
finish_frame_err=None，全部 n_pass=0。

**机制解释**：仅凭 qpos 无法观测隐藏状态（qvel、BAM ring/friction/prev_torque、lag_joint_vel），
逐 tick 重置隐藏状态后单步逆解存在 nullspace（例如头/踝若干维不动点差 0.1–0.6 仍满足单步残差），
误差在开环里指数累积。**改进方向**（若要救 BC）：把隐藏状态作为可优化变量做多步联合（shooting）
逆解，或只从我们自己的可观测（带 action 列）数据做 BC——但后者不是模仿 quacker。

**产物 sha256**：
- `dg15_bc_imitability_gate.py` `128ee6a0477143ad82489de44893dea0a52db68d774c29be0c482ce864e6b674`（docstring 措辞修正版；行为与产出 JSON 未变）
- `dg15_bc_imitability_gate.json` `aea37618d2a84705da50ca46b48f7dbd41a647c67575249f410849c93cf106f4`

**治理状态**：零训练分钟、零提交、零 RUN decision；预算闸未触碰。
