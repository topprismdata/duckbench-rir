# K71 · 上游身份确认：DuckBench 的鸭子 = Pollen Microduck（**双足**），执行器预算按 plant 原文重算（2026-12-11）

> 触发：用户要求"再查一轮论文"。检索结果不是论文优先，而是**官方上游仓库**——本 plant 是
> Rhoban BAM + Pollen Robotics `microduck_rl` 的产物，作者自己的配方与教训直接可用。
> 证据等级 **MEASURED**（plant.xml / manifest 原文）+ **EXTERNAL_ADVICE**（上游文档，原文已入库）。

## 0. 出处（R9-A：原文入库，非转述）

| 文件 | sha256 前缀 | 来源 |
|---|---|---|
| `kb/external/microduck-AGENTS.raw.md` | `d400fcbdc223070a` | `pollen-robotics/microduck_rl@develop/AGENTS.md` |
| `kb/external/microduck-rl-README.raw.md` | 重抓后见下表 | 同上 `README.md`（16291 B） |
| `kb/external/bam-README.raw.md` | 见下表 | `Rhoban/bam@main/README.md` |
| `kb/external/microduck-57-bam-source-and-microduck.raw.md` | `8aad6745e8ea5d8b` | `Trainnr-AI/trainnr` 对 BAM+microduck 的第三方代码取证 |
| `kb/external/microduck-README.bam.raw.md` | `b76cae55ef1a1fbe` | `Rhoban/bam` README（BAM 参考论文 ICRA 2025, arXiv 2410.08650） |

## 1. 身份与结构（推翻本轮此前的"四足"框架）

- **Microduck 是 ~800 g、~25 cm 高的双足机器人，14 个 Dynamixel XL330**；policy 50 Hz、
  `decimation=4`、`timestep=0.005` ⇒ sim 200 Hz（与 runbook 的 50 Hz policy / 10 Hz program tick 一致）。
- `manifest.joint_names` 实证：左右各 **hip_yaw / hip_roll / hip_pitch / knee / ankle** +
  neck_pitch / head_pitch / head_yaw / head_roll = 14。**腿只有两只脚。**
- 因此 **K70/DG-4 里"前脚刹车 vs 后脚推进""四足占空比"的说法作废**：正确参考系是**双足跑/跳**
  （SLIP / 刚性腿、单支撑交替、站立相占比≈0.5 已是极限）。四足文献不引入。
- 关节行程：hip_pitch / knee / ankle = **±1.5708 rad（±90°）**，hip_yaw ≈ ±0.48，hip_roll ≈ ±0.384；
  几何 `trunk_base z=0.12`、hip 偏置 0.0165、ankle 偏置 (0.042, −0.026) ⇒ **腿长量级 0.13 m**。
  由此 $Fr=v^2/gL$：2.49 m/s→**4.7**，2.87 m/s→**6.3**（人类冲刺 Fr≈10）⇒ Fr 既不能证明目标不可达，
  也不构成上限，只能用来定标"每步应给多少冲量"。

## 2. 执行器预算（逐关节生效值；修正 `9c54c9d` 的错误读数）

生效类只有 **`chosen_actuator`**（14 个 `<motor class="chosen_actuator">` 实证）：
`damping=0.005359668`、`armature=0.0018077`、`frictionloss=0`、`gear=1`、`forcerange=±1.06755`。
`chosen_actuator_old/_new/_antoine`（damping 0.041–0.048、`<position kp=0.386/0.43/0.52`）**没有被任何关节引用**——
我先前"粘性阻尼吃掉平台扭矩 78–90%"就是读了这些遗留类，**结论撤回**。

方程（`duck-rl/lab/duck.py:85-101`，逐 substep）：`tau = kt(vin·duty − kt·ω)/R`，
`duty ∈ [ktω/vin ± R·max_cur/vin] ∩ [−1,1]`，`vin = max(7.4 − 0.1·Σ|τ_prev|, 6.0)`。
参数（plant `manifest`）：`kt=0.366013`、`R=2.811392`、`max_current=1.75`、`max_pwm=1`、`vin=7.4`。

| 量 | 值 | 含义 |
|---|---|---|
| 电流受限平台 $k_tI_{max}$ | **0.641 N·m** | 与 `vin` 无关（`vin·span = R·max_cur` 恒等）；`forcerange` 1.0676 **从不绑定** |
| PWM 开始封顶 | **ω ≈ 6.8 rad/s**（塌陷时 8.1） | 拐点之前扭矩平坦 |
| 空载转速 | **20.2 rad/s**（塌陷时 16.4） | 反电动势项 `kt²ω/R` 归零处 |
| 粘性阻尼 @ ω=12 | 0.064 N·m ≈ 平台的 **10%** | 次要项，**不是**瓶颈 |
| **BAM M6 随载摩擦** | **≈26.7% × \|指令扭矩\|** + 至多 8.1% × \|外力矩\| + 0.0095 N·m 库仑/Stribeck | `fl = P10 + s·P11 + \|P12τ_e − P13τ_m\| + s·\|P14τ_e − P15τ_m\| + s·quad`，`load_friction_motor=0.26679` |
| **净可用关节扭矩** | **≈0.47 N·m**（ω→0），到 ω≈20 线性归零 | 平台 ×0.733 − 常数项 |
| 舵机模型 | **`xl330`（塑料齿），14 关节同一套参数** | 上游金属齿 `xl330m288t-MG` 及其 **1 A 供电限流不适用**于本 plant |
| 供电塌陷 | 全 14 关节经 Σ\|τ\| 耦合（gain 0.1，下限 6.0 V） | 同时大力输出会互相削弱；只影响 PWM 区 |

**三条可检验推论（这才是"引入力学"的净收益）：**
1. **加力是自税的**：指令扭矩每多给 1 N·m，只有 ~0.73 落到关节，且随外力矩继续流失——这给 E12-D7
   "余量在方向不在幅值"一个机制解释（不只是语义澄清），也与 E09-P2"放宽电流无效"一致。
2. **摆动阶段是反电动势区**：若髋/膝在 40–80 ms 内摆过 ~0.5–1 rad，峰值关节速率 ~12–25 rad/s，
   **越过 6.8 拐点、逼近 20.2 空载点**，那里可用扭矩趋零 ⇒ 步频上限由执行器而非地面力决定。
   DG-4 必须实测逐关节 \|ω\| 剖面来判定这条是否成立（**预测**：成立 ⇒ 杠杆是"降低所需关节速率"
   ——更小摆动幅度 / 更长站立相换更大单步冲量，而**不是**更大指令）。
3. **净扭矩 ~0.47 N·m、腿长 0.13 m**：以力臂 0.02–0.04 m 估计，单关节可用地面力约 12–24 N，
   对 ~7.85 N 体重即 1.5–3 BW [INFERENCE：力臂未从 plant 实测，须由 DG-4 的接触力积分替换]。
   双足跑在 8–12 Hz 步频下需要的平均站立力正是这个量级 ⇒ **预算紧但不为零**，与"差距是 15% 速度"
   同量级，说明这是**步态效率/时序**问题而非"电机不行"。

## 3. 上游配方对本案的直接可用项（原文，非推演）

- **canonical task 是"速度跟踪"**（`Mjlab-Velocity-*`：twist 命令进 obs，跟踪 vx），
  而不是"到达终点给一次奖励"。我们的奖励是 `metric(Δd)` + 一步性 `finish=5.0` + hinge 在终点 tick 付钱。
- **"No jackpots"**（AGENTS.md，逐字）：*"any 'reach X' reward must be rate-limited or slewed.
  Arriving early at a goal state that then pays per-step is a jackpot that buys arbitrary violence."*
  ⇒ 我们那笔**终点单 tick 大额支付**正是被点名的形状；E12-D8 已量到它要跨 ≥1 个 bootstrap 边界
  （γ⁶⁴=0.53）才可能影响早段动作。**DG-5 因此改为"跟踪一条参考速度斜坡"**（rate-limited、逐步付 Δ进展），
  与上游范式同构，且信用落在同一 rollout 窗口内。
- **"Never gate a positive reward on being in a bad state"** ⇒ 复核我们的 `progress × up32` 门控：
  它把正奖励挂在"直立"上，K69 §2-C 已列为结构性错配（官方对姿态零惩罚）。
- **RL 优化奖励的字面**：上游用硬状态门（支撑接触、朝向轴检查、latch）而非小惩罚来定义合法行为；
  我们 R24 graft"一次默认更新即 0/32"、roulade 探针的误时扑倒 −2.7 s 都是同一现象。
- **政策不过滤**（训练里不加动作低通）；**obs 归一化必须烘进导出**（我们 `to_mlp.py` 写 sub/div，一致）；
  **命令延迟 3–6 物理步（15–30 ms）** 是训练配方的一部分（本 kit 的 bank 里带 `lag_joint_vel`，一致）。
- 上游还有 **±1° 齿隙变体**；本 plant 的 `joint_names` 无 `passive_*_backlash` ⇒ **官方评测环境不含齿隙**，
  即我们的 sim 比真机更干净，不能拿真机结论往这里套。

## 4. 与本仓既有结论的冲突（显式列出，不静默择一）

| 议题 | 一边 | 另一边 | 处置 |
|---|---|---|---|
| 奖励再平衡是否有用 | K68 §3："对当前策略无效" | S-N1 实测 `w_smooth 0.2→0.1`：8-39 **2.2955 vs 2.304**，配对 CI **[−0.0199, −0.0036]**，24/32 种子改善 | K68 测的是**动作残差可达性**，不是奖励权重；两者不矛盾但**必须承认 S-N1 是显著正效应**。而当前 A3 / 计划中的 A2R 仍沿用 `w_smooth=0.2` ⇒ 记录不一致，收工后决定是否为该项单开一臂 |
| 阻尼是不是瓶颈 | 本文 §2 修正值（10%） | 我在 `9c54c9d` 里的 78–90% | **撤回**，已就地修正文档；教训同 K62（读错默认类=测量对象错） |
| 金属齿 1 A 限流 | 上游生产机 5 关节用金属齿 | 本 plant `motor=xl330` 单套参数 | 不适用，不得引用 |

## 5. 复算

```bash
# 关节/执行器绑定与参数（只读）
python3 - <<'PY'
import re,json
P='/Users/guohongbin/1-Projects/duckbench-rir/sources/dbcli/node_modules/duckbench/plant/microduck-legs-bam-v1/'
s=open(P+'plant.xml').read(); m=json.load(open(P+'manifest.json'))
print(len(re.findall(r'class="chosen_actuator"',s)),'motors on chosen_actuator;  motor=',m['actuator']['motor'])
print({k:m['actuator']['params'][k] for k in ('kt','R','max_current') if k in m['actuator'].get('params',{})} or m['actuator'])
PY
```
净扭矩/拐点的算式在 §2 表内，全部输入来自 `manifest` + `plant.xml`，无外部假设（力臂项除外，已标 [INFERENCE]）。

## 6. 文献（一手，已核到摘要/正文）+ 功率包络

| 来源 | 可用结论 | 对本案的用法 |
|---|---|---|
| Duclusaud et al., **Extended Friction Models for the Physics Simulation of Servo Actuators**, ICRA 2025, arXiv **2410.08650**(v4 2025-11) | BAM 就是本 plant 的执行器模型；扩展摩擦（Stribeck + 随载）**显著优于**标准 Coulomb-Viscous；摩擦以"对停止扭矩取夹"的方式施加，不是附加力 | 解释 §2 那 26.7%：它是**模型内建的物理**，不是可优化掉的数值；也是 E09-P2 放宽电流无效的原因 |
| Margolis et al., **Rapid Locomotion via Reinforcement Learning**, arXiv **2205.02824**（IJRR 2024） | RL + **速度跟踪型奖励 + 课程**得到高速步态（我先前把 ID 记成 2210.04873，那是 NLP 的 CORE，已更正） | 支持 DG-5 的"跟踪参考速度斜坡"路线，而非终点单 tick 大奖 |
| Oke et al., **Allometric Scaling Laws for Bipedal Robots**, arXiv **2603.22560**(v5) | 双足 $v\propto L^{1/2}$、**需求扭矩 $\tau\propto mL$**（不是 $\propto mL^2$）；且明确告警："more highly actuated bipeds, **running gaits**, compliant legs, active stabilization may follow different coefficients"；机器人实测质量标度 $m\propto L^2$ | 只可用于**定标**（我们 L≈0.13 m、m≈0.8 kg ⇒ $\tau_{mgL}\approx1.0$ N·m 量级 > 净可用 0.47），**不可**当"2.87 m/s 不可达"的证据——它自己声明适用范围是 pendular walking |
| Planar Elliptical Runner / Fast self-stable planar bipedal running | 实测平面双足无摔速度带 **v = 1.2–2.0 √(gL)** | 我们 2.49 m/s 已是 $2.2\sqrt{gL}$、冠军 2.87 是 $2.5\sqrt{gL}$ ⇒ **双方都在这条经验带之上**，再次说明"理论上限"既不能否证目标也不能解释差距（K70 §10 的 15% 是带内效率差） |
| Burden et al., **Why animals can outrun robots**, Science Robotics 2024（上文的被引文献，未取全文） | 主题正是"同等尺寸下生物更快"的机制差 | 待读：若引入，只作为 DG-4 结果的解释框架，不作为判据 |

### 6.1 功率包络（由 §2 的扭矩-转速线直接导出，零测量）

线性 $\tau(\omega)$ 的峰值机械功率在中点：$P_{max}=\tau_{stall}\omega_{nl}/4=0.641\times20.2/4\approx\textbf{3.2 W/关节}$；
扣除 M6 随载摩擦后 $\approx2.4\text{W/关节}$。腿有 10 个关节 ⇒ **量级 24–32 W** 的上界（且需所有关节同时工作在中点，实际达不到）。

**这是一条从未被测的关键量。** `duck_rl/env.py` 已经记录 `mech`（腿部正机械功率 W）与 `atlim`
**分区间**（`tools/m0_replay.py:299-336` 会打印 `atlim/copper/mech by zone`），但**本仓没有任何存盘的
分区间遥测工件**（`home/evals/t1-*/m0.json` 不存在；`home/e12*/perturbation*.json` 是扰动探针的
schema，不含 zone 列）。所以技能文档里那句"cruise/finish 的 atlim 低 ⇒ 极速不受扭矩限制"
**没有工件支撑**，本文不采信，列为 DG-4 的首要测量项：

> DG-4 必须先回答：**3.5–4.5 m 区间的 atlim、mech、mech/copper 分别是多少，mech 是否接近
> 每关节 2.4–3.2 W 的包络**。低 ⇒ 预算没花完，问题在控制/信用分配（DG-5、A2R 有意义）；
> 高 ⇒ 末段已到执行器边界，任何同预算的训练臂都注定平，必须换步态族（改 donor/课程）。
> 一次 32-seed 回放 ≈ 4 s，是本案性价比最高的一个数字。

## 7. 两条会改变策略的规则事实（原文核对，2026-12-11）

### 7.1 exploit 标签**不否定名次**——我之前把它当成"不作数"是错的
`https://duckbench.app/guide.md` §2 与 §32 逐字：
> "**The sim is fixed; everything else is yours.** … Exploiting the sim is legal: such attempts stay
> on the board with an 'exploit' label."
> "A seed's `flags` (e.g. `penetration`, `trunk_speed`, `trunk_height`: a contact, speed or height
> past the sim's limit) put an 'exploit' label on the attempt and **don't change its rank**; only
> `unstable` (the physics broke) makes an attempt invalid."

⇒ 修正本案记录：
- #3 @astro 的 **2.222 是合法上榜成绩**；"不可复现/不可作对照"依然成立，但**理由只是权重私有**（`pull` 被拒），与标签无关。此前把标签当作分数可疑的依据，撤回。
- **`trunk_speed` 是一条开放杠杆**：越过 sim 的速度阈值只会贴标签。是否追求被贴标签的成绩是**价值选择，归用户决定**，不是规则已经关闭的方向。
- 判定杠杆是否值得试，只需一次零成本核对：**#1/#2 的 attempt 有没有 flags**（我们本地存了它们的 attempt JSON）。
  若榜首干净 ⇒ 2.17 不需要越过阈值，`trunk_speed` 只是 #3 的取巧路径；若榜首也带标 ⇒ 竞争现实已经如此。

### 7.2 动作平滑在上游是**课程项**，不是常数
上游 `microduck_velocity_env_cfg.py` 的课程注释逐字包含 **"gait/feet terms, curriculum-ramped
action-rate smoothing"**。我们的配方（`sn_chain*` / A2 / A3 全部）把 `w_smooth=0.2` 当**固定常数**。
这与 S-N1 的实测一致：`w_smooth 0.2→0.1` 在 8-39 上 **−0.009 s**，配对 CI **[−0.0199, −0.0036]**、
24/32 种子改善——即"惩罚项压低了可达步频"这一方向有显著证据，而 K68 否证的是**动作残差可达性**，
两者不冲突（不同干预）。
⇒ **DG-7**：把 `w_smooth` 做成**训练期递减调度**（0.2 → 0.1，或 →0.05）而非二选一常数，单变量臂；
判据同 K69 §7 的 16 面板配对 best-12 + K70 §10 的全名次/中位平移要求。
同时给正在跑的 A3 记录加一条限制：**A3 的 `w_smooth=0.2` 是上游认为应当退火的稳定器**，
其平坦结果不能读成"drive 段训练无效"，只能读成"该盆地 + 该平滑常数下无效"（与 §1 的 K32 同配置续训重叠）。

## 8. 作者的速度配方里有三项是我们完全没有的（`microduck_velocity_env_cfg.py` 原文）

原文入库：`kb/external/microduck-velocity-env-cfg.raw.py`（sha 见提交），
`kb/external/duckbench-guide.raw.md`。逐行证据：

| 上游项 | 原文参数 | 我们缺什么 |
|---|---|---|
| **`air_time`**（滞空时间奖励） | `weight = 3.0`，`command_threshold = 0.01`，窗口 `threshold_min = 0.125`–`0.300 s`，接触传感器 `track_air_time=True` | 我们的奖励里**没有任何滞空/摆动相项**。这正是把"走路"推向"跑/跳"的机制——而 K71 §2/§6 已说明本案需要的是**每步更大冲量 + 更长离地**，不是更大指令 |
| **`foot_slip`**（脚底滑移惩罚） | 与 `foot_clearance` 同属带 `site_names` 的足端项 | E09-P2 早测到"滑移被摩擦锥吸收"，我们**只观测、从未惩罚**。滑移直接吃掉的正是 §2 那个 26.7% 自税扭矩预算 |
| **`foot_clearance` / foot_swing_height** | mjlab 1.3.0 起存在；另注 "**the robot can only lift its feet ~1–2 cm, so steps are capped at 1.5 cm**" | 我们不知道足端行程预算，却假设过提高 `vx` 命令即可加速（K12 已否证）。作者给的 1–2 cm 上限解释了为什么步幅不是自由变量 |
| 其它：`self_collisions −1.0`、`upright`(trunk_base)、`body_ang_vel`(trunk_base)、CoM DR **±3mm→±8mm 课程**、standing_envs 课程（~25%） | 同上文件 | 我们的 DR 是关的（`act_rand=False`），且无自碰撞惩罚 |

**注意适用边界**（不得过度外推）：上游是**真机 sim2real 的速度跟踪任务**，命令 vx 是自由变量、目标是"跟住命令"；DuckBench Sprint 是"10 秒内尽量远"。所以这些项**不能整体照搬**——尤其 `air_time` 奖励在零命令时会给站立发钱，作者专门用 `command_threshold=0.01` 与站立课程压住它（原文有这段说明）。

## 9. 队列（接在 DG-1…DG-6 之后）
- **DG-7** `w_smooth` 退火调度 0.2→0.1（§7.2）。
- **DG-8** 单变量加 **`air_time`** 项（滞空奖励，窗口取我们的实测步频对应的 0.10–0.20 s），
  先做**零更新梯度检查**（E12 GEG-04 形状）确认它把梯度压到摆动/离地动作上，再谈 30 min。
- **DG-9** 单变量加 **`foot_slip`** 惩罚，**权重必须取作者的 −0.1 而不是 −1.0**：文件里两处逐字说明
  "foot_slip deliberately weak (-0.1, not -1.0): -1.0 was too restrictive"（更强的滑移惩罚会把步态锁死）。
  另需 `command_threshold=0.01`，避免站立/低速时被误罚。针对 §2 的自税预算。
- `trunk_speed` 杠杆**暂不追**：#1/#2 零 flag 证明目标分数可在不越阈值下达成（§7.1）。

## 10. DG-8 的可行性与正确形状（读 `mdv_mdp.py` 原文后重写）

**可行性**：本 kit 的观测/状态里**已有**所需列 —— `duck_rl/env.py` 的 LAYOUT 注释列出
`feet_contact`、`feet_z`、`lin_vel`、`joint_vel`（"lab columns" 行）。⇒ 加 `air_time` / `foot_slip`
**不需要改环境**，只写 `reward(s, p)` 的新项即可。

**上游不是"奖励滞空更久"**。它的函数是 `air_time_adaptive(...)`，签名逐字：
`command_threshold=0.01`（低于此不发钱：站立不给奖励）、`running_threshold=0.5`、
`walk_threshold_min/max = 0.10 / 0.25`、`run_threshold_min/max = **0.05 / 0.25**`。
即**命令越高，要求的摆动时间窗越短**（0.05–0.25 s 而非 0.10–0.25 s）——奖励的是**更快摆腿**，
惩罚"飘着不掉脚"。这与我们 K71 §2 的执行器结论一致：速度增量只能来自**每步冲量 × 步频**，
而步频恰恰是反电动势限制的那一维。

**移植时必须改的一处（否则静默失效）**：我们的 Sprint 命令是**固定 `vx=0.19`**，
`command > running_threshold(0.5)` **永远不触发** ⇒ "adaptive" 会恒取走路窗，等于没加。
正确做法是用**实测机体前向速度**（`lin_vel[0]`，或 `dmetric/DT`）替代命令做门控：
`v_now < 1.8 → 0.10–0.25`、`v_now ≥ 2.3 → 0.05–0.25`，中间线性混合。
并在文档里保留作者的另一条教训：**`foot_slip` 用 −0.1，"−1.0 was too restrictive"**。

**判据（先零成本，再训练）**：GEG-04 形状——冻结 r48、真 batch、生产 GAE+backward、不 step，
确认新项的 actor 梯度质量落在**摆动相 tick**上；不落则该项死，不花 30 分钟。

## 11. 与领先者的运动学对账（存档 .traj，nq=21，50Hz；2026-12-11）

**可比较的部分（纯关节运动学，三方同源）**：1.0–2.2 s 窗口汉宁窗 FFT 主频——
**@quacker 3.33 Hz、@bonuck 3.33 Hz、ours 3.33 Hz**（踝/膝四个信号一致，峰值/均值能量比 11–13）。
⇒ **步频不是差异来源**；提高步频的整条杠杆（含上游 `air_time` 的"跑步窗更短"逻辑）**降级**。
峰值关节转速三方都在 **12–14 rad/s**：越过 PWM 拐点 6.8、未近空载 20.2 ⇒ 三方都在同一
反电动势区间工作（该处可用扭矩只剩平台 25–54%），**没有一方靠"更省力的转速"取胜**。

**幅程结构差异（唯一稳定的形态差）**：
| | 髋俯仰幅程 | 膝幅程 L/R | 踝幅程 | 步长 v/f |
|---|---|---|---|---|
| @quacker s8 | 1.25 | 1.31 / 1.60 | 1.41 | 0.84 m |
| @bonuck s13 | 1.03 | 1.00 / 1.10 | 1.10 | 0.82 m |
| ours s8 | **1.44** | 1.26 / 1.18 | **1.10** | **0.78 m** |

⇒ 我们**髋摆得最大、踝幅程最小，而每步前进最少**（0.78 vs 0.82–0.84 m）。同频同族、每步少 6–8% ⇒
损失发生在**接触界面**（着地点位与前向滑移），不是腿摆得不够。

**接触列的证据等级（必须写清）**：`feet_on_ground` 只在 @bonuck 的记录里是 0/1/2 计数——
末段 1.16 s 内**始终为 1 或 2，从未为 0**，均值 1.29/2 ⇒ **每脚占空比 ≈0.65、完全腾空占比 0%**。
我们那份该列**恒为 0（未记录）**，#1 那份是 9–18 的另一种量 ⇒ **不可跨方比较**。
所以结论限定为：**"至少一个 2.171 s 的胜者全程无离地相"**，足以否证"需要腾空相"，不足以断言两者都无。

**已由 K70 §7 排除的一支**：`torso_reach − root_x` 在 2.0–2.2 s 恒为 +4.5…+5.2 cm ⇒
躯干前倾/姿态**不产生累积前移**，"靠姿态刷距离"不成立（一次性的 1–2 cm 偏移解释不了每步 6 cm）。

## 12. 队列修正（据 §11）
- **DG-8（air_time）退役**：奖励滞空会把步态推向胜者**不使用**的机制；改为
  **DG-10 `ANTI-BRAKE`**——用我们自己可得的接触力加
  `−w1·max(0, −Fx_foot) − w2·|ẋ_foot|²·I_contact`（着地制动冲量 + 支撑相滑移），
  从 r48 权重热启动微调（上游 foot_slip 的正确用法是 −0.1，且此处按 §11 的机制定制）。
- **DG-11（donor 相位引导，条件触发）**：仅当 DG-10 微调跳不出"大髋小膝"吸引域时才做——
  用领先者 21 维轨迹在训练前 10–15% 步数加一个**髋-膝相位/足端相对质心**的轻量模仿奖励后退火归零。
- **不做**：改 61 维输入（破坏已有权重、需从头训，且瓶颈在吸引域不在可观测性）。
