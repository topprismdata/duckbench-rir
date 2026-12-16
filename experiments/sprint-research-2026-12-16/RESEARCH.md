# Sprint 研究方法 / 方向 / 理论（2026-12-16，只研究，不跑）

> 用户指令（priority）：Sprint 是当前压力最大且一直无法突破的赛道；**先研究方法/方向/理论，不直接跑**。
> 本文只做证据盘点、机制归因、竞争假说与零训练探针设计。任何训练/提交必须等用户批准。

## 1. 现状（实测口径）

| 项 | 值 | 来源 |
|---|---|---|
| 官方 best（现役） | **2.21735 s**（attempt `4kbudvner71w`，rank 3/12） | 榜面 |
| 现役工件 | `submissions/r7_dg11r_finish`：drive=`mv_1eb43cdeffba`（dg11r_sc60）+ finish=`mv_ce82786c9824`（r7 trained）；program `drive→finish@1.8`（vx 0.19, head_pitch 0.6） | attempt JSON |
| #1 quacker-yyc | 2.169 s（19 节点 / 10 raw move / 23 min，含 body_0 姿态槽、feed wz、参考步态 `gait_yaw/side`） | champ_quacker.json |
| #2 bonuck | 2.171 s（**3 个 walk-stand move**：launch 0.3 / drive→1.8 / finish，无 raw、无 feed，27 min） | champ_bonuck.json |
| #4 astro | 2.222 s（exploit trunk_speed，不作对照） | 榜面 |
| 当前本地 best 口径 | 组装体 8-39 best-16/32 = 2.2210 s（32/32 完赛，falls 20） | r7 证据包 |

**缺口 = 48 ms（ours 2.217 − champ 2.169）**，逐段（24 公开回放，50Hz，线性插值；ours−champ）：
0.5–1.0 m +5.3 ms / 1.0–2.0 m +16.4 / 2.0–3.0 m +9.5 / 3.0–4.0 m +14.8 / 4.0–4.5 m +2.3（和 48.3）。
→ 缺口分散在**巡航段（1.0–4.0 m，占 40.7 ms）**，不是最后半米；t=1.8 时已落后 5.8 cm（24 种子只有 3 个领先）。
速度分布 1.0–1.8 s：ours mean 2.418/p95 2.716/>2.5 占 39.6%；champ 2.460/2.800/52.2%。

**步态对账（三方同源运动学，nq=21，50Hz）**：
- 步频三方均 **3.33 Hz**（踝/膝 FFT 主频一致）；峰值关节转速三方均 12–14 rad/s（都在反电动势区，>6.8 拐点、<20.2 空载）。
- 唯一稳定形态差：**我们髋幅最大（1.44 vs 1.25/1.03）、踝幅最小（1.10 vs 1.41/1.10）、步长最短（0.78 vs 0.84/0.82 m）**。
- 接触列：bonuck `feet_on_ground` 恒 1–2（占空比 ~0.65，无腾空相）；我们该列未记录，不可跨方比。

**执行器预算（plant 原文，K71 §2/DG-4b）**：
- 平台 τ=0.641 N·m（kt·max_cur）；PWM 拐点 ω≈6.8 rad/s；空载 20.2；净可用 ~0.47 N·m；
- 已实测：finish 区 `atlim=0.472`、mech 18.5 W vs 10 腿关节包线 24–32 W（约 60–75%）；效率随速度升（0.402→0.509）。
- Froude：v=2.49→Fr 4.7，v=2.87→Fr 6.3；人类冲刺 Fr≈10 ⇒ **不是物理不可达**，但也不给 scaling 上限。
- 存档 595 导出/212 行为筛查：finish-zone vx≥2.7 = **0**；最高 2.608 m/s（r52 ckpt-47251456）；r48 自身 2.535–2.582。

## 2. 已否证路径（22 条，带数字；勿再重试）

| 路径 | 实测 | 判 |
|---|---|---|
| 奖励权重（hinge 40→60, q 2.35→2.40; r50_q24） | TS 2.2612 vs 2.2610（0 ms），train ret +12% | 奖励↔时钟脱耦（r≈0.19） |
| 平滑 w_smooth 梯 0.2/.1/.05/0.0 | S-N1 −9 ms CI 含 0；r65（0.05, CPU, 40 min）**+3.5 ms WORSE**；dg12（0.0）+44.5 ms | 关闭 |
| clip 上限 2.5→2.8（r9/r10） | 续训本身 +18.5 ms；60 min 暴露 0（步态仍 1.6–1.9 m/s 够不到 2.5）；B−A +9 ms | INCONCLUSIVE_AT_DOSE |
| head_pitch 0/-0.3/1.1/-0.6/head_yaw 零训练 | 步态崩（6–15/32 完赛，2.27→8–30 s） | 硬耦合；0.72/0.8 未测但 r48 训在 0.6（OOD） |
| 多相位零训练移植（feed/gait_yaw/4-phase） | 0 ms / 更差（+18~50 ms） | 关闭 |
| 三节点同权重 | 2.3355，20/32（−66 ms 结构税） | 关闭（无克隆专化前不可用） |
| 9 个 finish move 互换（DG-1 pre-spend） | 全部 ±4 ms 内 | 不是节点分配问题 |
| 3 相位 r7_3node / r7_3safe | collapse (0/24) / 2.2185 无增益（24/24） | 关闭 |
| A3 drive（控制奖励） | 首 ckpt 即退化，2.31 起 | 训练退化（奖励+LR+reset 三混杂，且非单变量） |
| A2R（r6_a2r, finish handoff） | +18.0 ms < 20 ms 门（32/32 快） | 差 2 ms HOLD |
| r7 dg11r finish（现役） | +17.0 ms < 20 ms 门，31/32 快，dwell −20 ms | FALSIFY（方向对量级不够） |
| DG-14 黑盒 ES（末层 1806 参数） | 20 ckpt 全败；唯一更快是 Mac 的 DG-11R 导出（−37.9 ms） | 关闭 |
| DG-10 lateral+slip 罚项 | −7 ms（CI [−9.4,−5.7]，16/16 chunks） | 有效但量级小（已计入口径） |
| 归档筛查 DG-6 | 212 行为 finish-zone 无 ≥2.7 | 探索族锁定（K68 H3 升级到族级） |
| 因果扰动探针 DG-?（零训练 CEM） | 稳态窗 CEM Δvx +0.004（弹回） | H3 吸引子锁死（对兜底扰动） |
| gpu-rush | 缺 house bots | 阻断，不属 sprint |

## 3. 理论：为什么这些失败指向什么

1. **速度能力够了，缺的是"维持/每步效率"**：我们峰值 2.63 m/s 已在包里（若全程 2.63 ⇒ 1.71 s）；当前是沿赛道单调加速（1.28→2.37→2.49→2.53）。gap 集中在 1–4 m 的稳态速度差（每 0.5 s 慢 0.03–0.04 m）。
2. **步频不是差异（3.33 Hz 同），关节速率不是差异（12–14 rad/s 同）** ⇒ 反电动势区不是瓶颈区分项，且再加指令/加大步幅幅程不会改（髋已最大）。
3. **每步前进少 6–8%（0.78 vs 0.84 m）** 发生**接触界面**（着地点位/前向滑移）。DG-10 只罚了 slip（脚底滑移）并拿到 −7 ms；**着地制动冲量 J− 从未测量/惩罚**（DG-4 的工具在但从未在 3.5–4.5 m 窗口跑过：e09_momentum_guard 只测过首米；m0_replay 有 `duck_contact_forces` 但无 zone 力分解输出）。
4. **全探索族锁定 ~2.6 m/s**（DG-6：212 行为零达到 2.7）⇒ 在 r48 盆地内做奖励微调的上限是几十 ms 级且已被实测吐出（DG-10 −7、r7 −17 都没过 20 ms 门）。要到 2.17 级需要 **换盆地或换形态**。
5. **bonuck 的存在否决"必须 raw/多相位"**：3 个 walk-stand 节点（与现役同类型）做到 2.171 ⇒ 可行路径是"更快的稳态步态权重"，不是结构/host 花招。
6. **训练损失结构**：DG-5 指出 hinge 是终点一次性支付，要跨 ≥1 个 bootstrap 边界（γ^64≈0.53）；上游 AGENTS.md 同样点名「no jackpots, 速率受限参考速度」——我们缺 dense 晚期速度项，而 1.0–2.0 m clip 2.5 已测无效（那扇门关闭）但 **3.2 m 之后的 dense 项从未测**。
7. **上游 microduck 速度任务缺项**：air_time（按速度门控 0.10–0.25→0.05–0.25 s）、foot_clearance/swing_height (−0.1 弱)、body 姿态槽；注意上游是 sim2real 速度跟踪，不完全照搬。
8. **冠军 10 raw move 的实质**：每相位一个权重 + body_0/1 姿态槽 + 参考步态 feed；但 bonuck 的无这些也到 2.171 ⇒ 这些是"让训练更容易"的脚手架，不是必要条件。

## 4. 竞争假说（可判定预测）

| ID | 假说 | 预测（可判定） | 状态 |
|---|---|---|---|
| H1 | **着地制动冲量**是每步少走 6–8% 的机制 | 3.5–4.5 m 窗口 per-foot J− 显著，J+/J− 比 < 2，且大于 champ 运动学隐含值 | **UNRESOLVED（已测，P0）**：动量闭合过门；\|J−\|/J+ 判据被稳态动量平衡混淆（净冲量→0 ⇒ 比值必然→1），无法在无冠军力数据下判定。新事实（已双仪器验证）：TS 官方回放竞速窗 duty 0.187/脚、81% 双脚腾空、只有 {0,2}（同步双足跳），vs bonuck 0.65 连续双支撑 {1,2}；锥比 p95 0.95–1.00、J−前移 |
| H2 | **晚期 dense 速度梯度**缺失是"锁在 2.6"的训练侧原因 | 冻结权重真 batch，新 dense 项 w_late·clip(vx−2.6,0,·)·[x>3.2] 的 actor 梯度质量集中在 >3.2 m ticks（E12 GEG-04 形状） | **DEAD（已测，P1 v2）**：形状对（late 0.72、focus 1.36×）但梯度饿死——gate 只在 8.2% 晚 tick 触发，\|Δg\| 仅 progress 的 0.05%（w=10 仍 0.5%），cos≈0；ramp 变体退化为已关的 clip 族 |
| H3 | 步态族锁定需**换盆地**（新 donor / BC / 形态奖励） | 存档/微调都不动 ⇒ 只有从新 init 或模仿 quacker/bonuck 轨迹（有 25 条 .traj 在 /tmp）能到 2.7 m/s | **唯一存活**；P0/P1/P2 同向指认；形态靶子见 RESULTS.md（duty/双支撑）；H3 option (a) 接触形态奖励臂已过梯度门失败（P3 DG-13，零 ALIVE）；**H3 option (b) BC 动作标签可模仿性门判 `NOT_EVALUABLE_INSTRUMENT_CANNOT_RECOVER`（P4 DG-15：合成阳性对照也失败，qpos-only 逆解装置不能恢复 14 维动作）⇒ 只剩新 donor（R7 package 已 prereg 待 plan-budgets.json）或接受 2.217**。**2026-12-17 所有者决策 c：接受 2.217，Sprint 收口；H3 剩余路径（含新 donor）关闭 —— `CLOSED_BY_OWNER_DECISION`，非科学证伪（见 CLOSEOUT-2026-12-17.md）** |
| H4 | 上游 **air_time（速度门控）** 能把步态推向更大每步冲量 | 梯度形状检查落在摆动 tick；窗参数取实测速度门控而非 command 门 | **DEAD（已测，P2）**：暴露 93%、信号 19% of progress（不小），但摆动相梯度占比 0.613 ≈ 相位翻转对照 0.614 ≈ tick 自然占比 0.640 ⇒ 无相位特异性，只是全局广播项 |
| H5 | **姿态槽 body_0/1** + 参考步态是 quacker 的加速手段（但非必要） | raw host 训练后 body_0 槽非零使用 | 未测；按 bonuck 证据降级 |

## 5. 建议的下一步（排序；**全部先零训练**，训练臂仅在零训练给出信号后报用户）

> **2026-12-16 结算**：P0/P1/P2 已跑完，判词 H1=UNRESOLVED / H2=DEAD / H4=DEAD，见
> `RESULTS.md`（产物 sha256 在档）。§5 下文的探针设计保留为历史记录；现行下一步见
> RESULTS.md「综合结论与下一步」（盆内奖励杠杆三重关闭，H3 为唯一存活路径，等所有者）。
> **2026-12-17 收口**：所有者选 c（接受 2.217），见 `CLOSEOUT-2026-12-17.md`。

**P0 — DG-4 LATE-IMPULSE（零训练，~1 分钟）**
- 用 `m0_replay`/`e09_momentum_guard` 的接触力能力，对现役 r7_dg11r_finish 与 r48 跑 seeds 8-39：
  3.5–4.5 m 窗口 per-foot signed impulse J+/J−（先分脚再加）、stance/swing 时长、per-joint |ω| vs 6.8/20.2、Σ|τ|。
- 判定：J− 大/重复 ⇒ H1 → 奖励/课程改向接触（而不是再调权重）；J+ 已近摩擦锥且 J− 小 ⇒ 振幅受限，转 H2/H3； stance 频率差异 ⇒ 换步态族。
- 成本 0 训练分钟；产出把"缺 6–8%/步"从推断变机制。

**P1 — DG-5 梯度形状检查（零训练，~2 分钟）**
- 冻结 r48，真 batch、GAE+backward、不 step：新 dense 晚期项（w_late·clip(vx−2.6,0,·)·[x>3.2]）的 actor 梯度质量是否集中在 x>3.2 的 ticks。不集中 ⇒ 该项死，不花预算。

**P2 — air_time 速度门控形状检查（零训练）**
- 同上：新项（按 v_now 门控的 swing window）梯度质量落摆动 tick？不落 ⇒ 死。

**P3 — 决策树（仅当 P0/P1/P2 有信号才报训练方案）**
- 若 H1 成立 ⇒ 接触面臂（制动/落点项，零训练先形状）。
- 若 H2 成立 ⇒ dense 晚期臂（需先过形状门）。
- 若 H3 ⇒ 换盆地方案（BC 仿 quacker 24 条轨迹 / 新 donor 从头训），预算更大需另行讨论。
- 已知不碰：再切相位、swap 节点、head_pitch 变体、clip 梯、smooth 梯、黑盒 ES。

## 6. 证据索引
- 分段/速度：`experiments/sprint-r9-clip-2026-12-14/analysis/{segment_median,speed_dist_1.0-1.8s,finish_dist}.tsv`
- 冠军对账：`kb/K70-...md`，`experiments/sprint-champion-compare/{champ_quacker,champ_bonuck}.json`，/tmp/{champ,ours}_s*.traj（各 25）
- 诊断：`kb/K66`、`kb/K68`、`kb/K71`、`kb/K72`、`kb/K74`；`docs/decisions/2026-12-11-sprint-post-A3-gates.md`（DG-1..DG-6/DG-4b/DG-5 队列）
- 最近臂：`experiments/sprint-{r9-clip,r10-facechange,r7-donor,r65-night,r8-dg12}`
- 工具：`duck-rl/tools/{m0_replay,e09_momentum_guard,archive_late_speed_screen}.py`

## 7. 治理前置（任何新训练臂必须满足；本次未触碰）

- **R10 收口至今有效**：`experiments/sprint-r10-facechange-2026-12-15/OVERRIDE-2026-12-15.md` 明文
  「不再追加、R10 彻底收口、**不开 Sprint R11**、不重开 A3、不降暴露门」，Sprint 现任 KEEP
  （2.21735 s，官方第 3）。用户 2026-12-16 的「Sprint 压力最大」是方向信号，**不构成 R11 授权**。
- **新训练臂 = 新轮（R11+）**：须（a）所有者明确授权本轮及预算上限；（b）新 prereg（单变量 + 门禁 +
  反证条件）；（c）真实 GPT relay 复审原文入册（r65 曾发生伪造 GPT verdict / 伪造 VERIFIED 证据节点，
  见 `experiments/sprint-r65-night-2026-12-14/CORRECTIONS-2026-12-14.md` S1/S5，新轮必须以实测 artifact
  + sha256 + 真实逐字交换为准）。
- **GOV-1 阻塞**：`~/.local/state/duckbench-rir/graph-decisions/plan-budgets.json` 不存在（state 目录只有
  actions.sqlite3 + identity.json）⇒ `train_gate.py` 的任何 RUN decision 都过不了 ceiling；R10 的 120 min
  来自 OWNER OVERRIDE，非预算表。**代理不得自写该文件**（= forge 授权闸）。新臂要么等所有者落盘预算表，
  要么走零训练路径（P0–P2 探针不需要决定/预算闸）。
- **数据口径修正**：b) 2.22 的照会里，4kbudvner71w（rank 3，2.21735）的 moves 正是 r7 装配 pin
  （drive mv_1eb43cdeffba + finish mv_ce82786c9824）⇒ **r7 装配已上板**（via web），不是「待提交」；
  「提交 r7」不是杠杆。
- **基线复核注**：本文 §1 分段差来自 r9 分析（24 对公开回放，段中位和 48.3 ms）；2026-12-16 独立重算
  （线性插值 50 Hz）：0.5–1 +5.2 / 1–2 +15.9 / 2–3 +9.5 / 3–3.5 +5.0 / 3.5–4 +11.4 / 4–4.5 +2.3，
  和 49.3 ms，方向与量级一致。

**2026-12-17 结算（DG-15）**：BC 路经零训练门判定为装置不可恢复（见 RESULTS.md P4）；不跑训练。
**2026-12-17 收口**：所有者决策 c —— 接受 2.217，Sprint 收口，H3 剩余路径全部关闭（`CLOSEOUT-2026-12-17.md`）。
