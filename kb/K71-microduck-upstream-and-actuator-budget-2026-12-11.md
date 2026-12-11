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
