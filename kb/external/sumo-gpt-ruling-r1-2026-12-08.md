# Sumo GPT 专项咨询 · 第1轮裁决（2026-12-08）

> 来源：ChatGPT 会话 `6b0fabda-7200-83ea-ab8e-bce1c1e23c8d`（"DuckBench冠军反思建议"）。
> 投递消息 user node `49940494`（1601字，ts=1796709621）→ 回复 assistant `f5856f54`（26721字）+ `ae52378f`（23566字）。
> 原始件：`sumo-gpt-r1-question-2026-12-08.md` / `sumo-gpt-r1-reply1-raw-2026-12-08.md` / `sumo-gpt-r1-reply2-raw-2026-12-08.md`（同目录）。
> ⚠️ GPT 免责声明：未直接审阅本地 kit 源码、冠军完整提交物或实际轨迹；UNBOUND 缺陷、stock 战术失效、新对手分布、奖励改进均**不能视为已证实结论**。

## 总裁决

**APPROVE_WITH_CONDITIONS — TACTICAL_FIRST**

优先级：① 修正评估体系 → ② 优化 duckscript 策略层 → ③ 针对性 policy 训练。**暂不消耗 3 次正式提交额度。**

核心战略反思：Sumo 不是纯 RL 问题 `max_θ J(θ)`，而是混合策略优化 `max_{P,θ} J(P,θ; O)`——P=duckscript 战术程序，θ=底层 NN 运动策略，O=对手分布。此前只搜索 θ，P 长期固定，O 高度依赖 house 对手。**下一步不是 M4，而是 S0–S5：固定 M1，第一次系统性优化 duckscript 战术层。**

## 10 缺口排序

| 级 | 缺口 | 裁决要点 |
|---|---|---|
| P0 | #9 checkpoint 选择门径 | 当前门禁竞技预测能力不足，必须重建（代理指标已迁移失败：K35b 实证 M1 本地 84% 胜率 vs 官方 rating 低于 baseline） |
| P0 | #7 Duckscript 战术优化 | **GO**，全新可控变量；stock 接战窗口 t<14 vs 红圈 15s 后收缩/20s 近心判定，存在人为划分 |
| P0 | #10 UNBOUND=skip | 信用分配缺陷，可能比 Gamma 更严重；P0 审计 |
| P0 | #1 对手迁移 | 需更有区分度的评估池 |
| P0 | #6 冠军策略分析 | 高价值非阻塞；冠军策略不可获得时记录一次阻塞即可 |
| P1 | #2 原生多对手 | 勿造 League（NO-GO），用原生 OPPONENT，要行为多样性 |
| P1 | #3 GAMMA=0.995 | 视野 ~4s vs 20s 赛制；先查终止语义，再 0.995 vs 0.999 单变量 |
| P1 | #8 三次提交策略 | 可立即定合同（见下） |
| P2 | #4 reward shaping | PBRS（Ng 1999），须消融，CONDITIONAL GO |
| P2 | #5 w_draw=0 | 保持不变（+10/0/−10），HOLD |

## #7 四战术族（全部用 M1 同一权重，零训练）

- **T1 Center Defender（中心防守）**：占据中心附近，减少无意义追击，让主动进攻方承担径向移动风险。验证：中心占有率、被推离中心概率、超时胜率。
- **T2 Opportunistic Push（机会进攻）**：仅在自身安全余量充足、对手处于外侧且姿态有利时接战。验证：有效向外位移、接战收益、主动出圈率。
- **T3 Endgame Controller（残局控制）**：按剩余时间、红圈收缩速度、近心优势动态切换进攻/回中心/保持姿态。验证：15–20s 失效率、终局近心差、残局翻盘率。
- **T4 Counterattack（反击）**：先保持有利站位，针对对手接近时的姿态与运动方向切换进攻。验证：被动接战胜率、反击收益、切换延迟。

要回答的问题：**完全不改变 RL policy，仅修改比赛决策逻辑，能否显著提高竞技表现？**

## #9 新竞技门 G-SUMO-PROXY（不废除 M-D0，不伪装等价）

| Gate | 验收 | 预注册候选阈值 |
|---|---|---|
| G0 | 合法性、绑定、导出、可运行性 | 全部 PASS |
| G1 | 跨对手族配对得分改善 | ≥0.05 pts/round |
| G2 | 配对增益统计检验 | 95% CI 下界 > 0 |
| G3 | 最弱对手族回归 | 降幅 ≤ 0.10 |
| G4 | House hard 基础能力 | 无实质性退化 |
| G5 | 独立战术族留出评估 | 增益方向一致 |
| G6 | 完整比赛与导出一致性 | PASS |

- 阈值为**预注册候选**，须先按基线复测方差与评估预算标定，不得看完结果再选。
- 评估规模：screening 每对手 16 场；confirmation 每对手 64 场；final 独立种子+留出战术族 64–128 场。
- 出生/位置不对称必须换边配对；统计以种子、换边配对、对手分层为基础。
- 本地指标只能称 `PROVISIONAL_COMPETITIVE_PROXY`，不得称已验证的 player-board 预测器。
- 本地指标集：跨对手族等权得分率（主选拔）、相对 M1 配对得分增益、独立战术族表现、最弱对手族得分、主动出圈率、15–20s 残局得分、house hard 胜率、本地 BT rating（辅助）。

## #10 UNBOUND=skip 审计（P0）

若 `push → recover` 切换直接终止训练 episode 而比赛未结束，必须确认 learner 收到什么：
1. 真正 `terminated` 还是可 bootstrap 的 `truncated`？
2. 离开训练节点时是否存在 reward？
3. 后续完整比赛胜负是否回传？
4. 再次进入训练节点是否开始全新 episode？
5. Value function 能否跨节点边界估计后续收益？

若直接结束+零奖励+禁 bootstrap → 训练任务不是完整 20s Sumo，而是被战术节点切分的局部子任务，**严重改变训练问题本身**。
不建议未经检查将全部九个节点设为训练节点（部分 library 动作如起身恢复可能已稳定，训练反而破坏）。第一优先：固定 library 动作继续执行，同时正确保留完整比赛的时间与价值传递语义；能否用 kit 原生配置完成，须查本地源码后决定。

## 路径：P0 → P1 → P2 → P3

**P0 源码审计（不启动训练）**，交付 `SUMO_P0_CONTRACT.md`，只解决八个问题、不扩展为知识图谱：

| 检查对象 | 必须回答 |
|---|---|
| `GUIDE.md` | 提交和节点绑定合同 |
| `programs/sumo-roles.json` | 全部状态转换及优先顺序 |
| `programs/sumo-medium.json` | 与 stock 策略的实际区别 |
| `configs/e4/sumo_hard.py` | 当前配置与实际生效参数 |
| Environment reward | 胜负、超时、平局判定 |
| UNBOUND 实现 | 终止、截断、价值传递 |
| Observation schema | 变量单位、方向、坐标系 |
| Submission exporter | 修改后的 program 是否完整进入提交物 |

**P1 固定 Policy 搜战术空间**：

| 实验 | Policy | Duckscript | 训练 |
|---|---|---|---|
| S0 | M1 | Stock | 0 |
| S1 | M1 | T1 中心防守 | 0 |
| S2 | M1 | T2 机会进攻 | 0 |
| S3 | M1 | T3 残局控制 | 0 |
| S4 | M1 | T4 反击 | 0 |
| S5 | M1 | Medium program | 0，条件允许时（先查 observation/动作节点/policy 绑定/模型输入兼容性） |

每实验先固定小规模种子筛选，领先两个进独立留出评估。

**P2 核心 2×2 消融**（Stock program vs 新战术 T* × 原 M1 policy vs 新训练 P*）：
Δ_tactic = B−A；Δ_policy = C−A；Δ_interaction = D−B−C+A。同一对手池、同一评估条件。B 明显优于 A → 战术层有独立价值；D 优于 B、C → 联合收益；D 更差 → 不可机械组合。

**P3 训练配方（每轮单一改变）**：

| 实验 | 单一改变 | 发射条件 |
|---|---|---|
| R0 | 修复训练边界语义 | 审计确认存在问题 |
| R1 | 对手分布 | 发现明显对手克制 |
| R2 | Gamma 0.995 → 0.999 | 完整终局价值传递成立 |
| R3 | Potential-based shaping | 已定位具体运动失败机制 |
| R4 | 新增训练节点 | 证明 library 节点是瓶颈 |

禁止同轮同改对手、奖励、Gamma、program、训练节点。

## 三次提交合同（#8）

三次额度 = 三次有明确目的的正式竞争证据，不平均分配、不占位：

1. **战术突破**：M1 + 新 duckscript，过新竞技代理门后提交。验证策略层改进能否迁移至正式玩家池。不重新提交无显著变化的 M1。
2. **联合优化**：针对性训练的新 policy + 新 program。验证运动执行层能否进一步提升战术能力。等首轮评级有足够解释价值后再决策。
3. **最终竞争候选**：综合此前证据，经新一轮独立验证的最强完整策略。不因额度未用完而强制提交。

提交前必须确认平台三规则：新版本是否继承旧评级／榜单保留最佳还是仅最新／评级需多少对局稳定。**不批准任何"先占位即可保 Rating"假设**（GPT 本轮未独立核实平台行为）。官方评级受对手构成、初始评级、对局数影响，首次提交的评级变动不能当战术改动的精确因果效应。

## 十个坑（H01–H10）

| ID | 缺陷 | 风险 |
|---|---|---|
| H01 | 训练 episode ≠ 完整比赛 | 极高 |
| H02 | Stock program 与 policy 共适应 | 极高 |
| H03 | 多 checkpoint 实属同一战术族 | 高 |
| H04 | 红圈收缩改变状态转换有效范围 | 高 |
| H05 | 状态转换频繁抖动 | 高 |
| H06 | 场地换边及出生方向不对称 | 高 |
| H07 | 对手倒地信号被误当胜利 | 中高 |
| H08 | 本地 BT 与官方 Elo 混用 | 高 |
| H09 | 导出 program 与训练 program 不一致 | 极高 |
| H10 | 缺少独立战术族留出池 | 极高 |

重点四条：
- **H01**：policy 永远看不到 `recover` 之后的终局 → 学不会避免需恢复的动作；非 reward/Gamma 能解决。
- **H02**：M1 在 stock program 特定状态分布中训练；T* 若让 M1 在更远距离/更晚时间/更差姿态进入 push，会遭遇未训练状态 → 必须 2×2 消融。
- **H04**：r(t)=0.5−0.04·max(t−15,0)，push 撤退边界 d_exit(t)=min(0.3, r(t)−0.14)；最后 5s 红圈半径 0.5→0.3、面积缩 64%。建议验证动态安全余量 m_pred = r(t+τ) − d_self(t+τ)（运动学近似即可，无需 world model；duckscript DSL 是否支持待查）。
- **H05**：抖动循环 home→face→push→home→…；记录节点驻留时间、每秒切换次数、接战后首次有效接触时间、push→home 退出原因、每次 push 净径向收益；先测分布再决定 hysteresis，不设未验证的最小驻留时间。

## 知识库应补七条（待验证状态，不提前冻结为事实）

| ID | 主题 | 初始状态 |
|---|---|---|
| K-S01 | House 指标存在 player-board 迁移缺口 | OBSERVED |
| K-S02 | Duckscript 战术层属于可优化提交物 | DECLARED，待原件绑定 |
| K-S03 | 节点切换可能截断终局信用分配 | HYPOTHESIS |
| K-S04 | Gamma 与完整比赛视野的关系 | DERIVED，频率待核验 |
| K-S05 | +10/0/−10 与 1/0.5/0 的收益映射 | DERIVED |
| K-S06 | 对手行为多样性 ≠ checkpoint 多样性 | RESEARCH_PRINCIPLE |
| K-S07 | 本地竞技代理不等价于 M-D0 | CONSTRAINT |

K-S03 不得在无源码与实际轨迹证据前声称已找到根因。

## 执行工作包：SUMO — Tactical Frontier Discovery

- P0-01 冻结 M1 原始 program、policy、配置与哈希
- P0-02 核对 UNBOUND、terminated、truncated、bootstrap
- P0-03 核对 Gamma 实际应用步频
- P0-04 核对 stock 与 medium 状态机、比赛终局规则
- P0-05 核对合法提交、版本替换和评级继承合同
- P1-01 构建原生对手收益矩阵（不造新 league 框架）
- P1-02 实现 T1/T2/T3/T4 战术候选
- P1-03 固定 M1 权重开展配对 Screening
- P1-04 对最佳战术候选执行独立留出验证
- P2-01 选择一个有证据支持的训练机制改动
- P2-02 完成策略层 × policy 的 2×2 消融
- P3-01 竞技代理门通过后审议第一次提交

资源分配建议：评估与源码审计 20%／duckscript 战术搜索 45%／定向 policy 训练 25%／最终独立验证 10%。
Anti-Loop：每个工作包有明确交付、停止条件、阻塞处理；冠军策略不可获得时记录一次阻塞即可，不允许反复检查。

## 最终裁决表

| 决策项 | 裁决 |
|---|---|
| 重复 M1/M2/M3 类续训 | HOLD |
| 自定义 duckscript | GO |
| 固定 M1 的零训练战术实验 | GO |
| 原生多对手收益矩阵 | GO |
| 新建完整 League 基础设施 | NO-GO |
| UNBOUND 信用分配审计 | P0 / GO |
| Gamma 0.999 实验 | CONDITIONAL GO |
| Potential-based shaping | CONDITIONAL GO |
| 修改 w_draw=0 | HOLD |
| 训练全部九个节点 | HOLD |
| House-only 替代 M-D0 | REJECT |
| 新建独立竞技代理门 | GO |
| 立即消耗提交额度 | HOLD |

## 与现有 KB 的张力（待评审轮澄清）

- **K08**（冠军 duckscript 结构不复杂，差异在 trained moves）来自 Wheel/Hurdles/Saucer/Turntable 冠军，**sumo 冠军脚本未经核实**（#6 冠军策略分析非阻塞）。K08 推论"不需要复杂脚本"与 T1–T4 战术族提案不必然矛盾：战术族改的是节点切换条件/接战窗口，不是脚本复杂度。
- **K35b** 实证：M1 本地 house:hard 84% 胜率、+25½ points，但官方 rating 1353 < baseline 1384 → K-S01 迁移缺口的本地证据，支持 #9 重建门禁。