# RL-R3 换层方案（PREREG 草案 v1，未冻结——待 GPT 五轮评审后定稿）

标记串：RLR3-PLAN-v1 ｜ 2026-12-26 深夜 ｜ 作者：agent（duckbench-rir 战役）

## 0. 背景与证据链

### 0.1 RL-R2 已否证（2026-12-26，已入档 KB FND:rl-r2-falsified-gate）
- R2 = reward 侧-only：PBRS 塑形（w_brood 1.2 / carrying-nest clip5 w1.5 / rival -1.0 / OPPONENT+hard），obs/program 冻结不动。
- 120min、init=formal1 ckpt-10002432、+14.2M 步（计数续走 10,002,432→24,240,128）。
- 门禁（官方 CLI，run 自带导出绑定 seek/home）：baseline formal1 vs hard **0/64**；rl2 vs easy **15/64=0.234**（<0.70，<0.45 止损触发）；rl2 vs hard **4/64=0.063**。
- 训练内部 ts_eval 最后三个 ckpt result=0（result_n=None，仅作观察）。
- 结论：在 formal1 骨架上做 reward 塑形，14M 步没有产生任何超越基线的策略 → **奖励塑形不是瓶颈**。

### 0.2 任务结构（mamas-brood，程序为手写状态机，RL 只替换节点运动）
program（mamas-brood-train3.json）：
- seek：skill walk，vx=0.18（常量），wz=clamp(3×stray_bearing, -0.6, 0.6)；until：brood≥3→home｜brood≥1 且 stray_dist>4→home｜fallen→recover
- home：vx=0.18，wz=clamp(3×nest_bearing)；until：brood_home≥4→END｜brood==0→seek｜nest_dist<0.06→settle｜fallen→recover
- RL 的角色：把训练出的 move 绑在 seek/home 节点上替换底层运动；**状态机转移、速度、增益全是手写常量**。
- 观测现状：策略可见 feed 只有 stray_bearing/nest_bearing 等少数标量——**策略对最近鸭苗的方位/距离没有直接感知**（鸭苗感知靠程序层的标量间接给）。
- 携带动力学：brood≥1 后负重改变物理；formal1 的 move 是否在携带态可用，未知。

### 0.3 前轮 GPT 评审（2026-12-01）已被采纳的方法论修正
- best-half 为主指标（避免全种子均值被尾部拖死）；每挑战单设门槛（禁止统一阈值）；Duckscript 程序改动可不训练直测（零训练可证伪）；stop-loss 先于乐观续跑。

### 0.4 资源与约束
- owner 裁决：**不设预算**（budget=null，kit 原生接受）。
- 官方 CLI simulate 实测：4 seeds×8 rounds ≈ 5s——**门禁评测极廉价**，程序层假设可以大量筛。
- 评测泄漏已披露：runs 会上报本机玩家页（iso-home 无登录回落 + NO_UPLOAD 未阻断）；正式 submit 仍按 PREREG 门控。
- 并行线：sense-oppvel（对手速度感）由另一线推进中，picture.f32 编码器数据已产出——观测层有现成管线可复用。

## 1. Phase 0：诊断先行（~1h，先于一切换层决定）

在训练环境/官方 CLI 双侧打遥测，回答一个问题：**episodes 死在哪一段？**
指标（每 episode）：首次拾取用时、拾取数/episode、携带时长、送达数、摔倒数、与最近鸭苗距离轨迹。
- 若拾取率≈0 → 导航/感知失败 → 观测层（B）或程序层速度（A2）优先
- 若有拾取但送达≈0 → 携带动力学失败 → 课程层（C）或程序层（A1）
- 若送达>0 但超时输 → 流水线效率 → 程序层（A1/A3）
同时补测 formal1 vs house:easy 基线（当前缺，补齐基线表）。

## 2. 层候选与主推

### 主推 A：程序层（duckscript 状态机，零训练、可直测、天数级）
假设：状态机常量（brood≥3 才回家、vx=0.18 恒速、stray_dist>4 提前折返）浪费了大量 episode 时间；mamas-brood 的 60s 时窗内，**流水线效率是主要可塑性来源**。
- A3 参数扫描（每轮单变量）：brood 阈值 k∈{1,2,3}、stray_dist 阈值 ∈{2,4,6}、vx 剖面（常量 0.18 vs 对齐加速 0.30/转弯 0.10）。
- A1 结构重排（A3 天花板不足时）：单鸭流水线（拾 1 送 1 循环）替代攒 3 阵型；settle 后直接 re-seek。
- 门禁：8-seed 筛 → top2 → 32-seed 确认（easy≥70% 且 hard≥45% 为续跑线；hard<15% 止损）。
- 成本：每变体一次 simulate（秒级）+ 确认轮（分钟级）；无训练。

### 备选 B：观测层（brood-sense，观测升级，并行预备）
假设：策略看不到鸭苗 → 导航/拾取是根本瓶颈（Phase 0 拾取率≈0 时升级为主推）。
- 复用 sense-oppvel 管线：采鸭苗相对方位/距离的 picture 集 → 编码器训练（~2h）→ 程序 feed 读 sense 输出（wz=clamp(k×brood_bearing)）。
- 依赖：sense-oppvel 线的基础设施（另一 agent 所有——协调成本已列入风险）。

### 备选 C：动作层携带课程（仅当 A/B 天花板到顶且动作是短板）
假设：formal1 的 move 在携带态失灵（拾后掉鸭/摔倒）。
- 训练环境改动（obs/program 仍冻结）：episode 以 brood≥1 起始；奖励只留**送达事件**（brood_home 净增量），**全删邻近度 PBRS**（R2 教训）；对手 tier 课程 easy→hard 按评估门切换。

### 不做
- 继续 reward 侧微调（R2 已否证该层）；多变量混合轮（违反单变量纪律）。

## 3. 评审协议与门禁（继承 PREREG 骨架）
- 三道门不变：baseline（formal1）/ sanity（easy≥70% 续跑，<45% 止损）/ promote（hard≥55% 且配对 ≥+15pp 且 best-half 主指标）。
- 评级：≥1520 RL 成立｜1462–1520 INCONCLUSIVE｜<1462 FALSIFIED（不达 promote 不 submit）。
- 每轮单变量、每步机器可核、冻结前必须过本轮 GPT 五轮评审。
- 预算：null（owner 裁决）。

## 4. 请 GPT 评审的问题（五轮递进）
R1 因果归因：R2 全零的最可能根因排序是否同意？Phase 0 遥测设计漏了什么？
R2 层序裁决：A→B→C 的优先序在上述证据下是否正确？有没有被漏掉的第四层？
R3 实验设计：A3 扫描的变量空间/门禁阈值是否可证伪、是否够便宜？A1 单鸭流水线的反例风险？
R4 风险与依赖：B 层对 sense-oppvel 线的依赖怎么隔离？评测上页泄漏的实际代价？
R5 终审：给本方案的修改清单与最终拍板建议（可执行、可冻结成 PREREG）。
