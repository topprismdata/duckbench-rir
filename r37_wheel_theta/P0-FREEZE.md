# r37 Wheel θ-curriculum — P0 预注册与基线冻结

**版本**: v0.2.5 (2026-12-08) — E1/E2 评审裁决 CONDITIONAL 收到；本版 = §6.5 稳健资格门修订书面化（Q5 AMEND_APPROVED）；P0 六项整改与 E0 发射契约不变
**裁决 (P0)**: APPROVE_WITH_CONDITIONS（GPT relay 5 轮递进评审，2026-12-08；归档 `gpt-p0-verdicts-2026-12-08.md` 53,871B；REVIEWED=v0.2.3-draft，TARGET=v0.2.4；E 路线 APPROVED；E0 AFTER_AMEND）→ GO E0（已执行）。
**裁决 (E1/E2)**: CONDITIONAL（GPT relay，2026-12-08；归档 `gpt-e1e2-verdict-raw.txt`；D′ ARCHITECTURE APPROVED；Q1 K=20 PASS / Q2 0.35% PASS / Q3 录制 AMEND / Q4 两层 dry-run AMEND / Q5 稳健资格门 AMEND_APPROVED → 本版本 §6.5 / Q6 笔误 PASS；dry-run PASS → GO 发射，无须重审架构）。
**状态**: E0 验收 ACCEPTED_AS_REPORTED。E1/E2 限定整改执行中（§6.5 v0.2.5 + DESIGN-E1E2.md）→ DR-A/DR-B → dry-run PASS = GO 发射。A/B NOT_AUTHORIZED。actor/PPO BLOCKED。榜单提交 BLOCKED（G2 前）。CAUSAL_STATUS OPEN。
**冻结规则**: E0 按 §6.3 契约发射；E1/E2 在设计冻结 + E0 验收前禁止发射任何 θ-curriculum 训练 fork；BLOCKED 清单（§7）无条件生效。

### 裁决锚点地图（gpt-p0-verdicts-2026-12-08.md）

| 事项 | 行号 |
|------|------|
| G0-G3 门禁 | L34-124 |
| λ 协议 | L321-456 |
| 种子/预算卡 | L459-541 |
| A/B 不授权 | L542-552 |
| ckpt 选择 | L554-575 |
| 保留意见 | L578-608 |
| 整改清单 | L610-643 |
| 正式裁决 + 授权矩阵 | L647-692 |

## 0. 战役背景

阶段一裁决（2026-12-07 三会话，归档 kb/external/wheel-balance-angle-stage1-gpt-verdicts-2026-12-08.md）：
APPROVE_WITH_CONDITIONS，主刀 **E = θ-curriculum**。本文档是 E 臂开训前的 P0 包：
实现正确性取证（G0）、λ 离线标定协议、高角/可观测性 probe 设计、门禁、种子治理、预算。
P0 评审裁决（2026-12-08）：**APPROVE_WITH_CONDITIONS**；本版 v0.2.4 为六项整改（P0-01…P0-06）的书面化，分布于 §2（λ/g/日程/解析测试）、§4（G0-G3）、§5（种子）、§6（预算/N 推导/E0 契约）、§7（BLOCKED/保留意见）、§8（措辞纪律）。

## 1. P0-01 实现正确性取证（G0 证据，全部 file:line 锚定）

| # | 事项 | 结论 | 证据锚 |
|---|------|------|--------|
| 1 | actor obs 维度 | **61 维，无争议**。brief 的 64≠61 矛盾消解：分量实为 3 gyro + 3 grav + 14 qpos−default + 14 qvel(lag1) + 14 prev_action + **3 twist** + 4 head + 6 body = 61；brief 把 twist 误计为 6 | `duckref/plant.py:230` build_obs 内 `assert obs.shape == (61,)`；`lab/fastenv.py:232` `np.empty((n, 61))`；`bam.py:202` 变量名 `obs64` 为遗留命名非维度 |
| 2 | 观测里有 rim-surface 状态吗？ | **没有**。61 维里没有 rim_angle_deg / rim_speed / hinge 角 / 接触力；θ 只经 grav[3:6]（躯干倾角）+ 本体感觉间接可感 → §8.2 可观测性 probe 必做（部分可观测 ≠ 盲区） | build_obs 分量清单（同上） |
| 3 | θ 定义 | `rim_angle_deg = degrees(asin(clamp((subtree_com[trunk].x − axle_x)/R, −1, 1)))`，R=0.475（info.props[0].geometry.radius），axle_x=轮 body x，从轮底起算，+ = ahead of axle。**与 census 同源**（census 验证 rim_speed=R·wheel_omega corr=1.000；每条从 ~1° spawn 单调爬升） | `duck_rl/challenges/wheel.py:33`；`papers/gpt_wheel_question.md` |
| 4 | 奖励注入点 | `terms = move.reward_terms(duck)` → `r += weights[name]·v` → `return r·DT`（DT=0.02）。θ 惩罚 = fork config reward() 新项（仿 configs/e4/wheel_*.py 体例） | `lab/learn.py:64-80` |
| 5 | 基线奖励结构 | 8 项 rim/angle/metric/finish/time/fall/smooth/lateral。**λ 分母分量**：r_rim = w_rim·clip(rim_speed,−0.2,0.8)（w_rim=20 基线）；r_angle = w_ang·v_eq(θ)，v_eq = clip(R(MGR·sinθ−FRIC)/DAMP, −0.2, 0.8)，w_ang=8 | `configs/wheel/baseline.py` reward() |
| 6 | 冻结基线 ckpt | r17_w741 **ckpt.pt**（select-best）sha256 `23a4c104…411c` ✅ 与 r35/P0-FREEZE.md 注册值一致（2026-12-08 复算全值 `23a4c10448064c954c5b6c793ee522dba49f0fd36e1aac9912d0abff16dc411c`）；last.pt = `52ee9475…9c5`（**禁用作 init**） | `submissions/r17_w741/`；r35/P0-FREEZE.md |
| 7 | 冻结判据 | local eval bg_212 确定性 seeds 8-39 best-16-of-32 = 5.281 s；paired per-seed Δ 95%CI excl 0 且 \|mean Δ\| ≥ 0.084 s；TS 噪声 ≥0.06 s 仅记录不判定；官方 best 5.248 s；census best 5.12 s（seed24）；挑战纪录 4.53 s | r35/P0-FREEZE.md |
| 8 | λ 标定数据源 | wheel run 目录无 .traj（steps 战役专用）→ 用 live rollout：lab/pool.py（W worker × K DuckEnv，step → obs[61]/priv[6]/state[D]）或 duckref/plant.py tick()（单 env 记录器，probe 用） | `lab/pool.py`；`duckref/plant.py:262+` |

**G0 判定（冻结，裁决 P0-02）**：
- ① λ=0 等价 + 解析测试：`penalty_analytic_test.py`（sha256 `3d68a4a135b88a2ea6c64198862191c91a548dc6e4d9dad7ed23f076eaaa32a9`）PASS——解析表 6 行 + λ=0 等价 + 饱和 + 单调性（2026-12-08 复跑 PASS）。
- ② θ 用 `s["rim_angle_deg"]` 原列（= census 定义，不另算）。
- ③ 惩罚项单侧有界：0 ≤ λ·g·sat ≤ λ（g≡1，sat=min[((θ*−θ)₊/5°)²,1]）。
- ④ E0/E1/E2 预算按环境步数对齐（§6）。
- **G0 不变性登记表**（裁决要求，显式登记）：

| 不变项 | 值/定义 | 证据 |
|--------|---------|------|
| actor 输入 | 61 维 obs（3 gyro + 3 grav + 14 qpos−default + 14 qvel(lag1) + 14 prev_action + 3 twist + 4 head + 6 body） | plant.py:230 assert |
| 架构 | 61→14 MLP（PPO，actor 512-256-128-14） | kit |
| 物理 | duckref plant（NumbaBam）；R=0.475、MGR=3.43、FRIC=0.12、DAMP=0.9 | configs/wheel/baseline.py ENV |
| 终止 | fall=tilt45；end_on_finish=True | ENV config |
| 计分 | challenge wheel 计分（TS/local bg_212 口径不变） | kit |

## 2. θ-curriculum 定义（冻结；裁决 P0-01/P0-02）

```
r_new = r_base − λ · g(t) · min[ ((θ* − θ)₊ / 5°)², 1 ]
```

- θ = `s["rim_angle_deg"]`（度）；(x)₊ = max(x, 0)；单侧短缺惩罚，θ > θ* 时零惩罚。
- **禁止**：双侧惩罚、无界线性 θ 奖励（裁决 REJECTED）。
- **g(t) ≡ 1 冻结**（无 ramp；v0.2.3 的 ramp 被裁决取代）。时间单位 = **环境步**（非墙钟）。
- **λ 协议（P0-01）**：各阶段固定 λ = 0.9913（E1-a 26° / E1-b 27.5° / E1-c 29° / E1-d 30.5° / E2 30.5°），**只在 washout 段衰减**。λ=0.9913 在裁决侧列为 REPORTED_MEASUREMENT（我方持有标定产物 + sha256，§3.1）。
- **θ* 连续链日程（预算卡语义，裁决 P0-03）**——一条连续链 0→N：

| 段 | θ* | 预算区间 | 备注 |
|----|-----|---------|------|
| E1-a | 26° | 0 – 0.2N | |
| E1-b | 27.5° | 0.2N – 0.4N | |
| E1-c | 29° | 0.4N – 0.6N | |
| E1-d | 30.5° | 0.6N – 0.8N | E1 在 0.8N 完成目标角 |
| E2 λ 衰减 | 30.5° | 0.8N – 0.9N | λ 线性衰减至零 |
| E2 washout | — | 0.9N – N | 完全原始 reward（区分真 washout vs 最后一步置零） |

- E2 在剩余 0.2N 完成 λ 衰减 + λ=0 保持。E1 与 E2 为**一条连续链**（总预算 2N = E0(N) + 链(N)）；E0/E2 最终累计步数 **1:1**（§6.2）。
- **27-28° = 最低目标，非上限**（裁决 P0-05）。
- **连续日程无中途停止/调整**：中途停止 = 未预注册干预；分流 = 诊断记录 + 诚实报告（v0.2.3「26° 门禁不过 → 停升阶」被取代）。
- **解析测试表（θ*=30.5°，g=1）**（penalty_analytic_test.py，PASS；实际惩罚 = sat × (−λ)）：

| θ | sat | 实际惩罚（λ=0.9913） |
|---|-----|---------------------|
| 30.5 | 0 | 0 |
| 32 | 0 | 0 |
| 29 | 0.09 | −0.0892 |
| 27.5 | 0.36 | −0.3569 |
| 25.5 | 1.00 | −0.9913 |
| 24.9 | 1.00 | −0.9913 |

- 已证：λ=0 等价、解析表、饱和截断、单调性。**未证**：λ>0 的方向/门控/单位（解析测试范围声明）。

## 3. λ 离线标定协议（冻结；已执行 2026-12-08，结果见 §3.1）

| 项 | 冻结值 |
|----|--------|
| init 策略 | r17_w741 ckpt.pt（select-best，weights-only --init；sha256 见 §1.6，发射前复验） |
| 环境 | 训练 env（lab pool），config = configs/wheel/baseline.py（w_rim=20 基线口径） |
| seeds | 741（与基线训练 seed 同，保证标定分布 = E0/E1/E2 训练分布；与评估池 8-39/100-115/128-191/256-319 不交） |
| rollout 量 | ≥ 32 episodes 或 ≥ 2×10⁶ 环境步（先到为准），采集逐步 state |
| 比值定义 | E[\|r_new − r_base\|] / E[\|r_rim\| + \|r_angle\|]，逐 tick rate 口径（×DT 前后比值相同） |
| 标定点 | **最坏档 θ*=30.5°, g=1**（θ* 越高短缺越大、饱和越多 → 该点比值是各阶段上界；此处 =5% 则全程 ≤5%） |
| 求解 | 扫 λ 使比值 = 5.0%，线性内插一次即可（比值对 λ 线性） |
| 饱和诊断 | 报告 rollout 中 min[·,1] 饱和步占比（θ*−θ ≥ 5° 的步）；占比高 → 记录但不改设计 |
| 冻结 | λ 值 + 标定 JSON（rollout 统计、比值-λ 曲线、饱和占比）写入本文档 §3.1 并 sha256 登记 |

### 3.1 λ 标定结果（已执行，2026-12-08）

- **冻结 λ = 0.9913**（θ*=30.5°，g=1，目标比率 5.0%）。标定脚本 sha256 `a60166934dd8e977e93ac1a72d2aeb4880dec1659ef7f01f97cca9f6d48491cc`；产物 `calibration/lambda-calib-20261208-015932.json` sha256 `0092b7951a53a12b8ed48611dba7dba448fbd17cf7e5ecfb62444664809d1b65`（含 per-seed 明细与 ckpt/config/脚本 sha256，challenge v2）。
- Rollout：r17_w741 ckpt.pt（sha256 `23a4c104…411c` 复验一致，§1.6）确定性 mean 动作；pool seed **741**（§3 冻结值；train/eval seed 与 pool seed 同命名空间——train.py `--seed` → L.train(seed) → ChallengePool，故 741 = 基线训练 seed，分布匹配且与 S/TS/H/F 四池全不相交）。8×16 env，首 episode 口径 35,253 env-ticks、129 episodes（127 finished / 2 fell，均长 5.51 s）——满足 §3「≥32 episodes」先到为准条款。
- θ 分布：mean 23.24° / std 7.14° / p5-p50-p95 = 4.86 / 24.27 / 33.16°；E[|r_rim|+|r_angle|] = 15.8942（std 5.2109，零值占比 0.000）。

| θ* | E[sat] | 短缺占比 (sat>0) | 全饱和占比 (θ*−θ≥5°) | λ_stage |
|----|--------|------------------|------------------------|---------|
| 26.0° | 0.30422 | 0.758 | 0.173 | 2.6123 |
| 27.5° | 0.48304 | 0.822 | 0.253 | 1.6452 |
| 29.0° | 0.68014 | 0.857 | 0.453 | 1.1685 |
| 30.5° | 0.80171 | 0.888 | 0.706 | **0.9913** |

- 比值-λ 精确线性：ratio(λ) = λ·E[sat]/E[den]（r_new−r_base = −λ·g·sat 恒成立，惩罚项为唯一差异）。冻结 λ 使各档比率 ≤5%：30.5° 档 = 5.0%（标定点），26° 档 = 0.9913×0.30422/15.8942 = 1.9%。
- 饱和诊断（§3 冻结行）：30.5° 档全饱和占比 0.706——**记录，不改设计**。零梯度警示核验：E0 起点 θ≈25° 对 θ*=26° 短缺 1° → sat=(1/5)²=0.04 非零梯度，警示不成立（与 §3.1 预判一致）。
- G0 自检：G0-1 ckpt sha256 一致；G0-2 obs 61 维；G0-3 reward() rim/angle vs 手算公式 128 行逐位一致（|Δ|max=0.00e+00）PASS。
- 废弃 pilot（登记不引用）：pool seeds 100-102（λ=0.9973）——与 TS 开发池 100-115 同命名空间冲突，产物 `calibration/pilot-seeds100-102-discarded.json`。

### 3.2 饱和诊断（裁决冻结）

- 保留公式，**不改阈值**。
- 诊断量（仅诊断非门槛）：f_sat = P(θ ≤ θ*−5° | g>0)，f_active = P(θ*−5° < θ < θ* | g>0)；预注册采样窗口 = 整阶段全步 g>0。
- **无可测工作点迁移 → 禁事后加 λ / 延长阶段**。
- 现状登记：θ*=30.5° 时现工作点 24.9° 已饱和（penalty=1，零梯度）——这正是链式逐档推进的理由（工作点应随训练上移）；若 30.5° 档仍无可测工作点迁移，走诊断，不加 λ。

## 4. 门禁（裁决 P0-04/P0-05 冻结）

### 4.1 θ 臂（E）：G0-G3
- **G0 实现正确性**：§1 四条 + 不变性登记表 + 解析测试 PASS。
- **G1 机制**（训练开始同步采集 §8.3 观测清单）：
  - 配对 = **预注册共同完成种子集** + 全种子 DNF 披露 + **禁重筛 FAST**。
  - 稳态角度提升 ≥3°（相对对照）；rim_speed ≥ +0.070 m/s；工作区进入 27-28°（**最低目标，非上限**）。
  - ρ_θ = (θ̄_E2 − θ̄_E0,N2) / (θ̄_E1 − θ̄_E0,N1)，对**匹配步数 E0 ckpt**；分母 ≥ +3° 才有 70% 正式判定资格。
  - washout 后角度提升保留率 **≥70%**（θ 版）。
- **G2 冻结比赛门**：seeds 8-39 全 32 配对，DNF=15 s 计，Δ̄ ≤ −0.084 s 且 95% CI upper < 0（Δ 必须为负）；best-16 单报。
  - **双参照并报**：E2 vs E0 匹配步数 + E2 vs 历史 baseline r17_w741 local bg_212 best-16 = 5.281 s。
  - **禁见 S 结果后选参照**；select-best 禁 last.pt。
  - G2 = 进 S 前冻结唯一候选。
- **G3 泛化（冻结）**：G2 通过后按 H(128-191) → F(256-319) → TS 末测固定顺序；禁 checkpoint cherry-pick。
  - H：方向门 Δ̄ < 0（配对 vs E0 匹配步数参照）+ DNF 全披露。
  - **H FAIL → 停，不访问 F**。
  - F：仅 H 过后，同方向门。
  - **F 结果禁用于调整后重称独立确认**。
  - TS 末测 = 回归检查（非独立泛化）。

### 4.2 B 臂（条件备份，仅当 E 停滞/washout 保持不住时激活）：M1-M7
M1 角 +3.0° / M2 速 +0.075 m/s / M3 达 28.5° seed 占比 ≥75% / M4 DNF 不多于对照 / M5 发射段无抵消退化 / M6 撤奖后续训保留 **≥80%**（必须真续训，eval 关 reward 无效）/ M7 无新异常接触穿透。M1-M3 须披露有效样本数 + DNF 分布。
- **B 命名（裁决）**：13° floor = REJECTED；27-30° hold = **UNTESTED**（改）。
- **A/B 臂 NOT_AUTHORIZED**（裁决 L542-552）：仅 E 路线获批；激活任何备份臂须另审。

### 4.3 差异预注册裁决（M6 70% vs 80%；速 0.070 vs 0.075）
两处差异源于两评审对**不同臂**的门禁：θ-G1 是 E 臂机制门，M1-M7 是 B 臂机制门。**冻结为臂内各自生效**：E 臂过 G1（0.070 / 70%）；若激活 B 臂，另过 M1-M7（0.075 / 80%）。不跨臂混用、不取交集替代。

## 5. 种子治理（裁决 P0-06 冻结）

| 池 | seeds | 用途 | 纪律 |
|----|-------|------|------|
| 训练/标定 | 741 | 训练 + 离线标定 | --seed 741 显式（§6.6） |
| TS | 100-115 | 开发/候选选择 | 训练内嵌评估；**末测 = 回归检查，非独立泛化** |
| S | 8-39 | 最终冻结门（G2） | 禁反复看 S 选 ckpt 再同 S 报 CI |
| H | 128-191 | 泛化确认 | 若已用于选择则不再是未见池 |
| F | 256-319 | 最终保留 | 同上 |

- **本轮不要求第二训练 seed**；单 seed 只支持「seed741 训练路径」结论（局限声明）。
- **训练 --seed 741 ≠ 环境 episode seed**：派生链已取证（train.py:2462 → learn.py:418 → pool.py:51；741 → 74,100,000–74,107,015），与 S/TS/H/F 四池全不相交。

## 6. 预算与对齐（裁决 P0-03 冻结）

### 6.1 N 推导（2026-12-08 取证）

**N = 60 分钟等效训练环境交互步数**（从历史步率推整数）。

| run | steps | train_s | 内部率 | sps | init | seed |
|-----|-------|---------|--------|-----|------|------|
| r35_wheel_w30 | 25,313,280 | 1200.8 | **21,080/s** | 22,786 | None（warm r17 policy.mlp.json） | 741 |
| r35_wheel_dense | 11,239,424 | 600.7 | 18,710/s | 20,216 | r31_wheel_fast20/last.pt | 833 |
| r35_wheel_w50 | 15,876,096 | 1201.5 | **13,213/s** | 12,009 | **r17_w741/ckpt.pt（= E0 同款）** | 741 |

- Host = walk-stand M1 Max，无 DUCK_RL_DEADLINE env。dense 旧疑团已解：minutes_inherited=7.97 使墙钟率虚低至 10,310/s，内部率正常。
- w50 慢因未明（session 2026-12-01 11:56，与 w30/dense 无时间重叠；或与其他战役臂并发）。w50 与 E0 同 init → **保守率下界 13.2k/s**。
- **N = 75,000,000 冻结**：w30 干净率 21.1k/s × 3600s = 75.9M → 取整 75M（= 250k ckpt 网格倍数）。
- 边界网格：0.2N=15M / 0.4N=30M / 0.6N=45M / 0.8N=60M / 0.9N=67.5M / N=75M 全在 250k 网格。
- **慢率下界校验**：75M @ 13.2k/s = 94.7 min → E0 --minutes 必须 ≥95（冻结 100）。若率 <12.5k/s（低于全部历史观测）→ run 撞 100min cap 于 <75M → 诚实报告。
- ckpt 文件名语义（learn.py:432 `ckpt-{run_steps:07d}.pt`，run_steps = step_offset + trained）：保存时实际步数，超网格边界 < 一个 batch（~8,192 步；r35 实证 ckpt-0253952 等）→ 分析取「首个 ≥ 边界的 ckpt」（§6.5）。

### 6.2 预算卡语义（裁决 L459-541 冻结）

- E0：原始 reward × N，ckpt @ 0.2/0.4/0.6/0.8/N。
- E1+E2：**一条连续链 0→N**（四阶段 26°/27.5°/29°/30.5° + λ 衰减段 + 原始 reward 段，§2 日程表）。
- 总预算 2N；**E0/E2 最终累计步数 1:1**。
- 若坚持 E1 60min + E2 额外 60min → E0 也必须累计 120min 并登记为预算变更（评审不推荐）。

### 6.3 E0 发射契约（冻结）

| 项 | 值 |
|----|-----|
| label | r37_wheel_e0 |
| config | configs/wheel/baseline.py（原始 reward，**无 fork**；w_rim=20 基线口径） |
| init | duck-rl/submissions/r17_w741/ckpt.pt（select-best；sha256 §6.7） |
| seed | --seed 741 显式 |
| 预算 | N = 75,000,000 环境步（watcher-kill 停止，§6.4） |
| 墙钟 cap | --minutes 100（覆盖 13.2k/s 慢率 94.7min） |
| 其他 | --detach；--ckpt-every 默认 250k；TS eval 按 baseline.py（seeds 100-115，every_s=50，select=best，final=True） |

- **E0 期间禁并发训练/eval**。
- 命令（duck-rl 根目录）：`.venv/bin/python train.py --config configs/wheel/baseline.py --label r37_wheel_e0 --init submissions/r17_w741/ckpt.pt --seed 741 --minutes 100 --detach`

### 6.4 watcher-kill 停止契约（冻结）

- **目的**：honoring E0/E2 累计步数 1:1 + 避免快率下 overshoot 浪费（21.1k/s 下 75M ≈ 59min 到达；不干预则 run  overshoot 到 100min cap ≈ 126M 步）。
- **机制**：后台 watcher 监控 home/runs/r37_wheel_e0/；首个步数 ≥ 75,000,000 的 ckpt-*.pt 出现且 .pt+.onnx 大小稳定（2 次采样间隔 ~5s）→ `kill $(cat train.pid)` → kit 从已有 ckpt 写 export（train.py:307 kit 认可停止路径：「training stops and the export is written from the checkpoints so far」）。
- run 自行结束（status.json state ≠ running，如 100min cap / crashed）→ watcher 退出不 kill，诚实报告路径。
- watcher 脚本：`r37_wheel_theta/e0_watcher.sh`；日志 `/tmp/r37_e0_watcher.log`。

### 6.5 分析 ckpt 选择（裁决 P0-04 冻结；v0.2.5 修订 — E1/E2 裁决 Q5 AMEND_APPROVED，2026-12-08）

- **主机制分析 + E2 保持率** = 固定累计步数 ckpt：首个 ≥ 0.2N/0.4N/0.6N/0.8N/N 的 ckpt（overshoot ≤ ~0.011%，登记）。G1 固定步数分析不受 select-best 修订影响。
- **稳健资格门**（规范性伪代码，非 kit 实现补丁；v0.2.5 冻结）：
  ```python
  eligible = [c for c in candidates if c.finished == 16 and c.valid_eval and c.valid_checkpoint]
  selected = min(eligible, key=lambda c: (c.result, c.mean, c.worst, c.trained_steps)) if eligible else None
  ```
  - 无 16/16 合格候选 → 返回 `NO_ELIGIBLE_CANDIDATE`，不得临时放宽。
  - 全链 TS best 仅作为开发诊断。
  - 正式 G2 候选须完成预注册 washout 预算；主候选 = 75M 终点 checkpoint。
  - E0 历史选中记录不追溯改判；新规则回顾性结果并列登记（E0 实证：原规则 ckpt-51257344 result 5.2525s 15/16 vs 稳健回顾 ckpt-66256896 5.26s 16/16 mean 5.4525 worst 5.92 — 7.5ms result 代价换尾部稳定性，裁决认可）。
  - G2 原有判据（84ms、95% CI、全 32 配对种子）完全不变。
  - 「仅 result 平票时比较 mean/worst」方案不批准（无法解决 7.5ms 非平票问题）。
- **开发选择** = 预冻结 TS 规则（baseline.py TS_EVAL select=best）。
- **G2** = 进 S 前冻结唯一候选；双参照并报（§4.1 G2）。
- **select-best 禁 last.pt**。

### 6.6 发射纪律

- --init weights-only；--detach；发射前验 init ckpt sha256；训练退出前不并发 eval；select-best 禁 last.pt；**E0/E1/E2 必须显式 `--seed 741`**（train.py 默认 seed 为随机/1，不显式传则「标定分布=训练分布」前提静默失效）。

### 6.7 E0 preflight（已执行 2026-12-08，全 PASS）

| 检查 | 结果 |
|------|------|
| init ckpt sha256 复验 | `23a4c10448064c954c5b6c793ee522dba49f0fd36e1aac9912d0abff16dc411c` ✅ 与注册值一致 |
| penalty_analytic_test.py 复跑 | sha256 `3d68a4a135b88a2ea6c64198862191c91a548dc6e4d9dad7ed23f076eaaa32a9`；RESULT: PASS（解析表 6 行 + λ=0 + 饱和 + 单调性） |
| 无正在跑的 training | 无 train.py 进程 / 无 live train.pid ✅ |
| venv | .venv/bin/python，Python 3.12.12 ✅ |

→ **GO E0**（v0.2.4 书面化完成，裁决 AFTER_AMEND 条件满足）。

## 7. BLOCKED / REJECTED / 保留意见（无条件生效；裁决 §5/§8 更新）

- **BLOCKED**：actor 输入改动（加 obs 分量）；PPO 超参调参；无条件长训；榜单提交（G2 前）。**A/B 臂 NOT_AUTHORIZED**（§4.2）。
- **REJECTED**：13° θ-floor（针对不存在的下跌，census 证伪）；双侧/无界 θ 奖励。
- **UNTESTED**（裁决改命名）：27-30° hold（双侧/保持式）。
- **保留意见**（不得当结论引用，裁决 L578-608）：
  - R1 平衡角唯一根因：NOT_PROVEN。
  - R2 拆分：主动到达 NOT_PROVEN / 保持高角 EMPIRICALLY_FAILED / 25° 返回 EMPIRICALLY_SUPPORTED / PPO 局部最优 PLAUSIBLE。
  - R3 OVERCLAIM（E 本身也是 shaping）。
  - R4 UNVERIFIED → 部分否定。
- **措辞纪律（裁决 §8.1）**：「控制缺失证实」→「当前冻结策略的高角保持能力缺失已得到实验证据」；「吸引子证实」→「已测试扰动条件下存在返回约 25° 工作区的吸引行为」。bit-exact 只证状态一致，不证无异常接触穿透。
- **§2.3**：禁升级「已排除全部感知瓶颈」。

## 8. 探针（§8.1/§8.2 已实现并跑通 2026-12-08；§8.3 待 E0 训练期采集）

### 8.1 高角状态 probe（B §6，开训前因果诊断）
- 冻结 policy（r17_w741 ckpt.pt），正常 rollout 截稳定状态，构造物理一致高角初态四组：
  P0-C 原角度 replay 对照 / P0-A 27° / P0-B 29°（跨奖励饱和点）/ P0-D 30.5°。
- **初态构造禁只改 wheel_hinge qpos**（轮铰角 ≠ 轮缘位置）：须机体位置、足端接触、轮子状态/速度物理一致；优先真实轨迹找状态；构不成 → NOT_FEASIBLE，非法状态失败不归因 policy。
- 干预后恢复正常物理再观测，无持续外力。
- 决策树：维持高角 + 速升 → 瓶颈在进入路径；回落 25° 无跌倒 → 25° 稳定吸引域证实；迅速失稳 → 查初态有效性，有效则高角控制能力不足。回落 ≠ 动作空间无其他高角稳定解。

#### 8.1.1 实现与保真修复（已完成，2026-12-08）
- **实现**：`r37_wheel_theta/probe_high_angle.py`。真实轨迹 capture（seed 741·10⁵+i，与决策种子 8-39 不相交）→ 按 band 选准稳态候选（rim_speed 最接近重力-摩擦平衡 v_eq）→ 保真门（bank_state 恢复+原动作 replay，容差 1e-6）→ 干预 arm（自由 policy 跑 ARM_TICKS）。
- **保真门修复（关键，已实证 bit-exact）**：kit 的 bank_state 恢复有两条独立发散根因，最小充分修复后 `max|Δqpos|=max|Δqvel|=0.0`：
  1. bank restore 调 `ctrl.reset()` → ctrl=0 → `qfrc_actuator`≈0 → NumbaBam 算出错误 `friction_budget` → tick-1 发散。修复：覆写 `data.ctrl`+`model.dof_frictionloss`。
  2. kit bank restore 把 `bam.ring/head/prev_torque/targets` 设成 uniform 默认（非捕获值）→ 错误 duty/torque。修复：恢复 bam 四元组。
  恢复顺序：`env.reset(bank_state=…)` → 覆写 bam 四元组+`qacc_warmstart`+`ctrl`+`dof_frictionloss` → `mujoco.mj_forward` 重建派生量。`qacc_warmstart` 可选（买到 0.0 vs 4.9e-11）。取证：`r37_wheel_theta/fidelity_experiment.py` 子集实验。
- **joint noise 裁决**：apply_episode 的 joint noise 只扰动 `qpos`（`q[qadr]+=uniform(-jn,jn,14)`）；bank restore 虽传 noise=0.0，但 bank 携带捕获的 post-noise qpos → train-mode capture 保真安全（实证 bit-exact）。obs 无 accelerometer（只读 gyro=角速度，kinematic），两发散根因均为仿真状态非 obs。
- **全量结果（--episodes 8，`calibration/probe-full.json`）**：fidelity gate 25.5/27.0/29.0/30.5° 全 PASS（bit-exact 0.0）；候选 457/139/64/65（无 NOT_FEASIBLE）；**arm 全 FELL_BACK 不翻倒**（control 25.5° minθ 24.63°/0.44 s；27.0° minθ 26.17°/0.14 s；29.0° minθ 28.21°/0.04 s；30.5° minθ 29.71°/0.04 s）。
- **裁决（措辞按裁决 §8.1 纪律）**：冻结 policy 无法保持 27/29/30.5° 高角，全回落自然 basin（capture θ p50=24.64°）且不翻倒 → **当前冻结策略的高角保持能力缺失已得到实验证据**；**已测试扰动条件下存在返回约 25° 工作区的吸引行为**（probe 判读 ~26° attractor；bit-exact 只证状态一致，不证无异常接触穿透）。支持 θ-curriculum（需训练推高稳态角）；回落 ≠ 动作空间无其他高角稳定解。

### 8.2 可观测性 probe（θ §7.2）
- 离线回归 θ̂ = f(o_t)：P1 单帧 / P2 近 5 帧 / P3 近 20 帧 / P4 时间基线。
- 按 seed + ckpt 分组留出（禁随机拆帧），控制 θ 与 episode 时间相关性。
- 判读：MAE ≤1.5° → 观测含足量角度信息；MAE ≥3° 且目标区残差重叠 → 观测混叠候选根因；仅历史有效 → actor 利用不了历史，非传感器缺失。阈值是诊断建议非冻结门；probe 成功 ≠ actor 学会用，失败 ≠ 不可观测。

#### 8.2.1 实现与结果（已完成，2026-12-08；裁决 PASS_WITH_LIMITATIONS）
- **实现**：`r37_wheel_theta/observability_probe.py`。冻结 policy（r17_w741 ckpt.pt，sha256 发射前验证）capture rollouts，seed 命名空间 741·10⁵+i（与决策种子 8-39 不相交），`--episodes 32` → 8930 ticks、61 维 obs、θ 范围 [-3.32, 38.84]、目标区 27-30.5° 共 684 ticks。每 tick 记 (post-step obs, post-step θ) 一致对（同一次 env.step 返回，无跨步错位）。
- **回归**：torch MLP（D→256→128→1，ReLU，Adam，val 早停），**按 seed 分组留出**（32 seeds → train/val/test，禁随机拆帧）。P1 单帧 / P2 近 5 / P3 近 20 / P4 时间基线（归一化 tick 线性）。
- **结果**（test seed 留出，目标区 n=128）：

| probe | 总体 MAE | 目标区 MAE |
|-------|---------|-----------|
| P1 单帧 | 1.277° | 1.692° |
| P2 近 5 | 1.119° | 1.383° |
| P3 近 20 | 1.026° | 1.215° |
| P4 时间基线 | 4.840° | 7.050° |

- **补报（裁决要求，obs_supplement.py，产物 `calibration/obs-supplement-20261208.json`）**：目标区 32/32 seeds 有 ticks、test seeds 6/6；P90 总体 2.998° / 目标区 3.295°；signed bias +0.199° / −1.123°；θ 区间 [-3.32, 38.84]°、目标区 684 ticks。P1 复现 1.277/1.692 一致。
- **裁决（PASS_WITH_LIMITATIONS）**：1.692° 非阻断（1.5° = 诊断参考非冻结门）。假说分级：
  - obs 完全无 θ = **CONTRADICTED**
  - obs 可预测 θ = **EMPIRICALLY_SUPPORTED**
  - 目标区无混叠 = **NOT_PROVEN**
  - actor 已用 θ = **UNVERIFIED**
  - 必须加 θ 输入 = **NOT_SUPPORTED**
  - 无特征消融 → **禁归因 grav+proprio**。
- **结合 §8.1**：冻结 policy 从高角回落（控制缺失）+ θ 可观测（感知前提满足）→ 瓶颈在控制/优化，非可观测性 → 支持 θ-curriculum 奖励。probe 成功 ≠ actor 学会用（61→14 MLP + PPO 未必提取 θ），但感知前提不构成阻塞。禁升级「已排除全部感知瓶颈」（§7）。

### 8.3 G 诊断观测清单（E0 开训同步采集，θ §6）
θ(t)/wheel_omega(t)、dθ/dt、dω/dt、COM 相对轮轴位置、躯干 pitch/roll、足轮接触相位+占空比、接触切向力+轮铰实际力矩、action RMS/rate、各 reward 分量+advantage。最看重：有效重力力矩 × 足轮接触相位 × θ 联合变化。机制链每箭头可独立证伪：塑形 → 步态/接触相位/COM 工作点迁移 → 稳态角 25→30° → 有效驱动力矩 ↑ → 轮速 0.698→0.826 → 第一圈时间 ↓。

## 9. 待办（开放项）

1. **E1/E2 实现机制**（DEFERRED pending E0 acceptance）：单 run 动态 reward（reward_fn 闭包按步数日程）vs `--resume` 链式 6 段 [4 θ 阶段 + λ 衰减段 + 原始 reward 段]；L.train 的 steps= 参数未暴露 CLI（train.py:2462 `L.train(minutes=...)`；learn.py:374 有 steps 参数但 CLI 未传）；动态 θ*/λ 调度无现成 hook（train.py:2294 `ChallengeMove(..., reward_terms=reward_fn(cfg_mod, params, names))`；config reward(s,p) 静态）。
2. §8.3 观测清单实现（E0 训练期同步采集）。
3. kb/GPT 沟通（按裁决无须再完整评审轮）。

## 10. 变更记录

| 版本 | 日期 | 变更 |
|------|------|------|
| v0.1-draft | 2026-12-08 | 初稿：P0-01 取证（§1，8 条带锚）、θ-curriculum 定义（§2）、λ 协议冻结（§3）、门禁（§4）、种子治理（§5）、预算（§6）、BLOCKED/REJECTED（§7）、probe 设计（§8） |
| v0.2-draft | 2026-12-08 | §3.1 λ 标定结果填入（λ=0.9913 @θ*=30.5°，seed 741 命名空间取证，废弃 pilot 100-102 登记）；状态行更新 |
| v0.2.1-draft | 2026-12-08 | 交叉引用笔误修正（§1.2：§9.2→§8.2；§4.1 G1：§9.1→§8.3）；§3 标题「数值待执行填入」→ 已执行；§6 发射纪律补显式 --seed 741（train.py:2128 默认随机/1） |
| v0.2.2-draft | 2026-12-08 | §8.1 高角 probe 实现并跑通：保真门最小充分修复（bam 四元组+ctrl+dof_frictionloss+qacc_warmstart+mj_forward）实证 bit-exact（max\|Δqpos\|=max\|Δqvel\|=0.0）；joint noise 裁决非问题；全量 --episodes 8（fidelity gate 全 PASS、候选 457/139/64/65、arm 全 FELL_BACK 不翻倒、吸引域证实）填入 §8.1.1；§8 标题更新 |
| v0.2.3-draft | 2026-12-08 | §8.2 可观测性 probe 实现并跑通：observability_probe.py（冻结 policy capture 32 episodes→8930 ticks、torch MLP 按 seed 分组留出回归 P1-P4）；裁决 θ 可观测（P1 单帧总体 MAE 1.277°≤1.5°、目标区 1.692° 非混叠、P4 时间基线 4.84°），混叠假设被否；瓶颈定位控制/优化非可观测性，支持 θ-curriculum；填入 §8.2.1；§8 标题更新 |
| v0.2.4 | 2026-12-08 | P0 评审六项整改书面化：g(t)≡1 冻结 + λ 各阶段固定 + 连续链日程 + washout 两段 + 解析测试表（§2）；G0 不变性登记表 + G1 配对/ρ_θ/最低目标 + G2 双参照 + G3 H→F 方向门与停规则（§4）；种子表更新 + 单 seed 局限 + 派生链取证（§5）；N 推导 75M + 预算卡语义 + E0 发射契约 + watcher-kill 契约 + 分析 ckpt 选择 + preflight 记录（§6）；A/B NOT_AUTHORIZED + 27-30° UNTESTED + R1-R4 保留意见 + 措辞纪律（§7）；§8.1/§8.2 裁决措辞 + obs_supplement 补报 + 假说分级（§8）；新增裁决锚点地图（§头部）与待办清单（§9） |
| v0.2.5 | 2026-12-08 | E1/E2 评审裁决 CONDITIONAL 书面化：§6.5 修订为稳健资格门（Q5 AMEND_APPROVED：16/16 资格门 + (result, mean, worst, trained_steps) 排序 + NO_ELIGIBLE_CANDIDATE + 全链 TS best 仅开发诊断 + G2 主候选 75M 终点 ckpt + E0 不追溯改判 + G1 固定步数分析不受影响 + G2 原判据不变）；头部状态行更新（E0 ACCEPTED_AS_REPORTED；E1/E2 整改 → DR-A/DR-B → dry-run PASS = GO）。其余修订见 DESIGN-E1E2.md（tag 2026-12-08）与 gpt-e1e2-verdict-raw.txt |