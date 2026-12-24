# Wheel 下一杠杆 — 文献与最佳实践调研（2026-12-24）

状态：**仅调研，未授权训练**。回答上一轮缺口：「W-B 没有查论文/外部最佳实践」。
本文件是下一轮预注册的输入，不是设计冻结、不是发射授权。

## 1. 本地证据（决定调研问题）

| 事实 | 来源 |
|---|---|
| 冠军稳态 θ 23.4°±1.9、rim 0.652；需 +5–6°（θ≈28.5–29.2°）才能到纪录量级；完成时间与稳态 θ corr −0.92 | `experiments/wheel-gait-2026-12-23/RESULTS.md` |
| 起步 0.5–1.5 s 已能冲到 34–38°，0.04–0.14 s 内回落；问题是**维持**不是到达 | 同上 §A/§C |
| 零训练 graft wz feed：8–39 5.159→5.326、完赛 31→27；冠军训练时 wz=0（OOD） | K102 |
| raw host + wz/body feed 双臂 60 min：stock 起步 θ 19.18°（低于冠军 4°）；walk-stand 权重进 raw host 0.34 s 跌倒（obs 掩码差） | K122 |
| 冠军暖启 + 训练期 wz feed（walk-stand，baseline reward，60 min）：S3 416-447 候选 5.2538 vs 冠军 5.1362，配对 +0.2819，CI [−0.6211, +1.1849]，FAIL，零提交 | K123 / W-B RESULTS |
| θ 课程链（26→30.5° 惩罚 + washout）：G2 局部赢，G3-F 反向 | `configs/wheel/theta_chain.py`、K75 链 |
| 奖励重加权 K09/K33b/K38/K41/K75/K102/signed5：全部失败或退化 | W-B design §1 |

调研问题因此收窄为：**暖启微调为何会丢/不保住冠军盆地、以及如何让新命令分布（feed）进入训练而不毁掉已验证步态。**

## 2. 文献（按可迁移性排序）

### 2.1 Wołczyk et al. 2024 — Fine-tuning RL is a forgetting-mitigation problem（arXiv:2402.02868）

- 核心：微调 RL 时，早期只访问「Close」状态，新策略在预训练时表现好但早期不访问的「Far」状态上快速退化（state coverage gap / imperfect cloning gap），且难以恢复。
- 对策（PPO/APPO 与 SAC 均测）：知识保留——BC（冻结教师状态上的 KL 回放）、Kickstarting（当前 rollout 上的 KL 蒸馏）、EWC（Fisher 参数正则）。PPO 场景 KS/BC 有效；EWC 普遍弱于两者；KS 在覆盖缺口场景失败（会强迫匹配教师在 Close 上的次优动作）。
- **与 Wheel 的对应**：W-B 是教科书式风险——冠军在 wz=0 分布上验证，feed 打开后状态分布立即移位；60 min 单臂、无任何保留项。训练内 TS 5.44→5.26 的「改善」与 fresh S3 的 +0.2819 背离，与该文「早期访问分布 ≠ 目标分布」的诊断一致。
- **可迁移性：高（机制层面）**。限制：该文用 APPO/PPO + SAC 的通用任务，不是 PPO-on-policy + 61 输入 MLP 的 DuckBench 形态；保留项需新代码（见 §3）。

### 2.2 Zhou et al. 2025 (ICLR) — WSRL: Efficient Online RL Fine-Tuning Need Not Retain Offline Data（arXiv:2412.07762）

- 核心：无保留微调时，Q 值在再校准期向下螺旋；对策是先用冻结预训练策略跑少量 warmup rollout 播种，再用标准在线算法更新。
- **可迁移性：中（仅类比）**。WSRL 是离线 Q（CalQL/IQL/CQL）→ 在线；DuckBench 是 PPO on-policy，rollout 本身就是当前策略，没有 Q 再校准问题。唯一可直接借鉴的原则：**微调开头不要立即全速更新**——先让价值函数/分布在新命令下校准，再放开 actor。kit 已有 `WARMUP_ITERS`（critic-only），W-B 用了 30，但没有「先小信任域、再放开」的 KL 斜坡。

### 2.3 Li et al. 2024 (Sci. Rep.) — Curricular Hindsight RL（CHRL，Nature s41598-024-79292-4）

- 核心：自动课程按跟踪误差逐步扩大命令范围/难度；HER 把旧经验按新命令重算奖励。实测四足 3.45 m/s、yaw 3.2 rad/s。
- **可迁移性：低-中**。CHRL 是 off-policy REDQ + HER；kit 是 PPO on-policy，无 replay 重算。只取「按表现扩大命令分布、不要一开始全范围」的课程原则；kit 的 `CMD_SCHEDULE` / `COMMAND_RANGES` 是手动版本。

### 2.4 Li et al. 2024 (IJRR) — Versatile, Dynamic, Robust Bipedal Locomotion（Cassie，arXiv:2401.16889）

- 核心：任务随机化（task randomization）比动力学随机化更能扩展鲁棒分布；双历史架构（长/短 I/O history）帮助适应时变接触。
- **可迁移性：中-低**。DuckBench move 是固定 61 输入、无历史的 MLP，架构不可改；只取「训练分布要覆盖目标命令分布、单点命令（vx 0.19）训练出的策略在分布外脆弱」这一条。W-B 与 K122 都是单点命令训练，与此诊断一致。

### 2.5 DuckBench 官方实践（guide.md / 公开榜单）

- 官方：只有官方 TS/sim 计数；Python env 漂移；选 checkpoint 用 best-half；「A short run can end below its warm start; compare with warm_start.json on the same seeds」——与 W-B 训练内选带改善、fresh 池不成立的形态一致。
- 公开 #1 `8ut9f0b6pifw`（quacker）：多节点 run→drive→push + `body_0..4` 相位 feed + wz heading feed。K122 已在 raw host 试过其结构（stock 起步 60 min θ 19.18°，FAIL）；结构本身不是免费午餐，盆地要靠训练时长/分布学出来。
- **未找到**：DuckBench / Microduck wheel 的同行评议论文或公开复现报告。外部「最佳实践」目前只有官方 guide + 榜单 duckscript 结构。

## 3. kit 能力核对（决定哪些文献对策能落地）

| 文献对策 | kit 现状 | 结论 |
|---|---|---|
| KL 锚 / Kickstarting（当前 rollout 上 KL 到冻结教师） | `lab/mlx_ppo.py` 无教师 KL 项；只有 PPO clip + 自适应 KL 目标 | **需改代码** |
| BC 回放（教师状态上的 KL） | 无离线 buffer / 教师 rollout 播种机制 | **需改代码** |
| WSRL 式冻结 warmup | `WARMUP_ITERS` 仅 critic-only（actor 冻结）；无冻结策略 rollout 播种（PPO 本就 on-policy） | 部分可达：延长 critic-only warmup |
| 小信任域起步再放开 | `DESIRED_KL` 可设（默认 0.03；kit 1.7 曾用 0.01）；`DESIRED_KL_END` 只能**降**不能升 | 部分可达：全程小 KL；升斜坡需改代码或分段 resume |
| 命令分布课程 | walk-stand：`CMD_SCHEDULE`（values + interval）；raw：`COMMAND_RANGES` 每 episode 重抽 | **可达，无需改代码** |
| 奖励课程 | `CURRICULUM` 按训练分数切奖励权重（θ 链已用，G3-F 反向） | 可达，但证据已负 |
| 动力学随机化 | `ENV act_rand`（actuator vin/kt/R 扰动） | 可达；与 θ 维持无直接证据 |
| 历史输入 / 架构改动 | move 固定 61→14、≤4 层 | 不可达（提交格式约束） |

## 4. 杠杆排序（下一轮候选）

| # | 杠杆 | 文献支撑 | 成本 | 杀伤判据（预注册前写死） |
|---|---|---|---|---|
| **L1** | 暖启 + feed + **保留**：优先 Kickstarting KL 锚（需代码）；无代码退化版 = DESIRED_KL 0.01 全程 + 延长 WARMUP_ITERS + INIT_STD 0.05，90–120 min | Wołczyk 2024（强）；WSRL 类比 | 代码版中；退化版低 | TS 曲线前 1/3 跌破 warm start 且不恢复 = 遗忘签名，停；fresh 池配对不过门即关 |
| **L2** | walk-stand 命令分布训练：`CMD_SCHEDULE` 覆盖 vx [0.10, 0.19]（不超 0.19，stock 上限）+ feed 全程，暖启冠军 | Cassie 任务随机化；CHRL 课程原则 | 低，无需改代码 | 机制 θ 未高于冠军 23.4° 即停（盆地未抬） |
| L3 | raw host 两阶段：平地预训 → 进轮 | K122 遗留方向 | 高（两段，≥2 h） | 阶段一未在 raw host 达成可完赛平地步态即停 |
| L4 | θ 课程 + 高角起始状态 bank | theta_chain 已证 G2 赢 / G3-F 反 | 中 | 不重开：除非有 bank 在 θ≥26° 稳态的零训练证据 |
| L5 | `act_rand` 动力学随机化 | 通用鲁棒性文献 | 低 | 与 θ 无因果证据，优先级最低 |

**推荐：先 L1 退化版（零代码改动、90 min）验证「小信任域 + 长 warmup」是否能保住冠军盆地；若 TS 前段仍出现遗忘签名，再决定是否投入 KL 锚代码。** L1 与 L2 可合并为单臂（CMD_SCHEDULE + 小 KL），但合并会破坏单变量归因——预注册时二选一。

## 5. 下一轮预注册骨架（待 owner 批准 L1 或 L2 后冻结）

- 池：S4 seeds **512–543**（32，fresh：wheel 已用最大 447；C3 448–511 为 W-B 未开确认池，不复用以免混淆），过门才开 C4 **544–607**（64）。
- 参照：冠军 `mv_d1c7ce1fb098` 现役提交件同池重跑（与 W-B 同口径）。
- 门：32 配对 mean Δ ≤ −0.084 s 且 paired-t 95% CI upper < 0；C4 方向门 mean < 0。
- 机制：同池 Python env 回放稳态 θ / rim，与成绩分开裁决；θ 未高于 23.4° 即记盆地未抬（即使成绩偶然过门也要披露）。
- 有效性：state=done、stopped=="minutes"、train_s ≥ 55 min、导出 pin ≠ 冠军 pin；TS 选带只用 100–115 select=best。
- 预算：单臂 90 min（L1 退化版）或 60 min（L2）；不追加、不复用已消费池。

## 6. 诚实边界

- 本调研**没有**找到 DuckBench wheel 的论文级证据；文献全部来自通用 RL / 足式机器人，迁移到 61 输入 PPO + duckscript feed 的效果未被任何文献直接验证。
- Wołczyk 的 KS/BC 结论来自 APPO/SAC；PPO on-policy 下 KS 的实现细节（KL 在哪批上算、系数衰减）需先 smoke 验证，不能直接照搬数值。
- 「文献支持」只表示方向合理，不表示预注册门能过。下一轮仍是单 seed 单臂，CI 宽（W-B 为 ±0.9 s），阴性也不能完全排除小幅真实收益。
