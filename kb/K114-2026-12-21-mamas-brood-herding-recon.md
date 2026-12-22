# K114 — mamas-brood 侦察与 herding 路线立项（2026-12-21）

## 1. 账面现状（2026-12-21 22:30 拉取）

| 项 | 值 |
|---|---|
| 我方 entry | `x6wq7yg2msam`（@topprism v3，"trained moves"，3 周前提交，baseline 库动作） |
| 战绩 | 1407 分，50–386–70（#4 of 4） |
| 目标 | #3 scrooge 1523（243–238–152，胜率 ~51%）、#2 emil-lio 1525（252–225–155，~52%）——中游可打 |
| 榜首 | quacker-yyc 1659（286–24–61，81% 胜率，stretch goal） |
| Arena bot | hard 1512 / medium 1200 |
| 提交史 | 11-30 K34 在案：官方 house-hard baseline（crumb-chaser@1 on fetch/raid），gate 59–5 vs house:medium（seeds 8-39）92%；提交时 rating 1480 → 现 1407（517 场被玩家池放血） |

## 2. 机制权威口径（get-challenge；**更正此前"吃屑"误述**）

站点 loss 文案 "ate the crumbs first" 是模板修辞。权威机制（mamas-brood v2）：

- **牧鸭（herding）**：7 只 duckling 初始聚在场地中心（±60 cm 游荡）；率先把 **4 只领回自家 nest** 者赢局；60 s 超时 home 多者胜，**平局双方均记 0 分**。
- 跟随：无主 duckling 加入 16 cm 内最近的站立鸭子，沿其队列 11 cm 跟行。
- 速度：duckling ≤ **0.25 m/s**；带线速度快于它则队列拉长。
- 拉断惩罚：队尾距前一只 **40 cm** 即停步，且其后全部停步，**1.5 s 内不跟随任何鸭子**——拖线速度必须 ≤0.25（我方 0.22 时结构上不会触发）。
- 偷取（**HYP，未观测**）：对手距你方**末尾** duckling <20 cm 且比你更近→夺走并排其队首。规则存在，3 场负局 replay 未直接观测到对手偷取——按 HYP:B2 落本体，v1 不做主动偷取。注：旧 entry 程序自带 raid 节点（3 周前已押注偷取价值），对手侧仍缺证据。
- 计分：round win 1 / loss 0 / level 双方 0；rated match = 3 secret seeds × 双侧 = 6 rounds。
- 场地：spawn x ±0.95 y 0；nest 各在家端；信号含 `stray_bearing/stray_dist, tail_bearing/tail_dist, brood, brood_home, rival_brood, nest_bearing/nest_dist, rival_bearing/rival_dist, cam_*`。
- 限制：duckscript ≤32 节点 / 8 转移每节点 / 16384 字节；`duck-program/2`。

## 2b. 信号/技能语义钉表（spec.json，2026-12-21 任务 1）

| 信号 | 语义 | 设计注意 |
|---|---|---|
| `brood` | 当前列队 duckling 数 | 凑队判据 |
| `brood_home` | 已回巢数（=比分） | 终止判据 ≥4 |
| `rival_brood` | **对手最长队列**的 duckling 数（非总数非 home） | 不能推对手总分 |
| `stray_bearing/dist` | 最近无主 duckling 的方位（相对朝向，左正）/距离（体心距，m）；**未知时 bearing=0、dist=5** | 死区守卫必须判 `stray_dist<5`（bearing 0 同时表示正前方！）；**受视线门控 stray_seen + 记忆** |
| `nest_bearing/dist` | 自家 nest 中心方位/距离 | tow 转向 |
| `tail_bearing/dist` | **最近其他鸭的线尾**（可偷目标，"Within 20 cm, and nearer to it than its duck, you take it"）；未知=0/5，tail_seen 门控 | raid 追击的制导信号（house-hard raid 即喂它）；注意它**不是**己方队尾——己方队尾无直接信号 |
| `rival_bearing/dist` | 对手身体位置（rival_seen 门控） | 距离防御代理（tow 时 rival 近≈我尾暴露） |

- **入队半径口径冲突**：规则文本 16 cm vs 信号 summary 25 cm（"Within 25 cm it joins your line (if you are on your feet)"，体心距）——仿真实测裁决；`stray_dist<0.25 → home` 转移按 v6 已用 0.25 先行。
- **速度账（spec 全文核对，2026-12-22 修正）**：walk skill vx 参数硬范围 [-0.16, 0.19]（params 与 feed 同界限，v8 warning 实证钳制）；head pitch 在 vx 0.19 处仅 -2%~+7%（通用区间 -30%~+13%，前次"-30%"系截断误读）——**纯 walk 实速封顶 ≈0.19–0.20，race 到中心 ≈5 s**。快速追击唯一通道 = raw host move 自带命令（crumb-chaser@1 raw vx=0.6，pin mv_6e5456e69ff0；官方经 strategy moves map 绑 fetch/raid）。v11 起 seek/raid 已绑同款 move，**双方追击腿速度对称**；tow/home 双方同为 stock 0.18–0.19（带线安全上限）。对手 15–19 s 到家来自 crumb-chaser 节奏；house-medium（纯 stock）33–56 s 到家与我方 v13 同速级。
- nest 权威尺寸：**36 cm across**（半径 18 cm），交付机制文档原话 "stand in your nest and your line walks in"——v10 的 0.06 深入+排干正是文档机制（0.15 浅 settle 曾卡在巢沿线悬外）。
- **收集模式（官方 baseline 实证，v7 0/16 的死因对照）**：`pick` 节点 **vx=0 自旋（wz=0.6）扫圈入队**，不是站桩；v7 死因=25 cm 处就转 stand（真实入队半径按规则文本是 16 cm）+ collect 用 stand 不扫圈 + race 龟速 0.19。官方死区守卫用 `stray_dist < 4`（未知=5）；队阈值官方 `brood>=3 or (brood>=1 and stray_dist>4) → home`；raid 触发 `tail_dist<0.5 and brood<2`。
- `get_up`：done=直立满 1 s（最坏 6 s 上限）；`stand` 永不自动 done。v6 的 settle `t_state>3→home` 兜底写法沿用。
- 官方 `example` duckscript（584 B）与 `move_example` 已存 `brood-r1/example.json` 与 spec 内。

## 3. 负局取证（3 场近期 rated）

- scrooge 5–1：对方 home 时点 18.9/39.7/28.0/38.8/19.0 s；我方唯一胜局 30.1 s。
- quacker-yyc 2–4：对方 20.5/17.2/33.1/16.3 s；我方 41.2/29.8 s。
- emil-lio 5–1：对方 27.1/22.1/14.7/23.9/31.2 s；我方 23.8 s。
- **模式**：对手 4-home 用时 14.7–33.1 s（两次 ≤19 s），我方 baseline 胜局全在 23.8–41.2 s——基线在收集/拖线环节慢一拍，非步态问题。

## 4. 基建事实（2026-12-21 补核修正）

- kit 层零基建成立：无 brood config（`configs/` 无 mamas-brood；get-challenge 明示 "the kit has no duckscript for mamas-brood"）；本地 `simulate` 走 practice seeds 0–7，v2–v6 无任何本地 run 记录。
- **仓根已有孤品程序族**：`mamas-brood-v2..v6.json` + example（2026-12-10 11:19 落盘），均为完整 `duck-program/2` 牧鸭状态机（seek/home/settle/recover；vx=0.18 恒速；stray_bearing/nest_bearing feed 比例转向 clamp(3*·)；brood_home≥4 终止；brood>0 即回巢）。无 kb/docs 记录、未提交、未本地验证——**未验证孤品，v6 可作 v7 骨架**。
- **现役 entry（x6wq7yg2msam）跑的是官方 house-hard baseline**（`sources/dbcli/node_modules/duckbench/baselines/mamas-brood/house-hard.json`，crumb-chaser@1 on fetch/raid；K34 §Mamas-brood 在案）：replay 节点序列 `fetch/pick/home/drop/raid`；行为病理：3.8 s 即 raid、pick/raid 高频抖动（14–17 s 内五次换节点）、t=2–9 s 滞留中心群（距心 0.19–0.41 m 不出发）。对照 scrooge 同局：t≈3 s 即到中心、≈19 s 首批到家。
- **v2→v6 迭代史（diff 取证，2026-12-21）**：同一分钟连写 5 版，纯参数手记、无证据闭环：v2（vx 0.15，gain 2）→ v3（0.18，3）→ **v4 回归**（seek 误喂 nest_bearing，朝巢找鸭）→ v5 修复 → v6≡v5。settle 带 `t_state>3` 兜底、recover→seek。**处置：收编为 v7 骨架（K114 在案，不再无主）**；v4 类回归进单变量纪律反例（改后必须 diff 核对喂的是哪个 bearing）。
- 本地产能前提更正：house-duel 产能 K34 已在案（11-30 实跑 gate）；get-challenge 的 "local best: none yet" 仅指计入 local-best 官方口径的 run。验收门对齐 K34 house-duel 口径（seeds 8-39、vs baseline json、win-rate+mean_points）。
- **结论修正**：3 周前的提交已是"牧鸭+偷取"程序，76% 负率是**参数/结构不合格**（race 慢、1 只入队就回巢、模式抖动），不是"有 vs 无 program"差距。天数总结（DAYS-SUMMARY-2026-12-16.md）"未开发（有 bots，无 baseline config）"指 kit config 层，仍准确。

## 5. 文献骨架（支撑 program 路线）

1. Solving the shepherding problem（Royal Society Interface 2014）——collect/drive 双模式自适应切换，对应"捡散鸭/拖线回家"状态划分。https://royalsocietypublishing.org/rsif/article/11/100/20140719/35292
2. Planning-assisted autonomous shepherding（arXiv 2301.10363）——收集顺序建模为 TSP（最近邻序），对应多只散鸭的拾取次序。https://arxiv.org/pdf/2301.10363
3. Multi-robot item delivery and foraging（MDPI Robotics 2015）——collect-and-deliver 循环与负载约束，对应"容量=队列、交付=nest"。https://www.mdpi.com/2218-6581/4/3/365

（注：brood 与经典 shepherding 的差异——duckling 是**自愿跟随**而非斥力驱赶，故文献的 drive/repulsion 部分不适用，适用的是其模式切换与顺序结构。）

## 6. 决策记录（2026-12-21 用户批准）

- **双轨**：brood = 主线方法论战役（文献→本体/K-file→superpowers 设计→pstack 门禁实现）；wheel = 并行提速臂（基建现成，5.08→4.53，NIGHT-STATUS 已挂账）。
- **路线 A 先行**：纯 program duckscript；B（+trained walk）与 C（端到端 RL）为后备，B 的触发条件见 DESIGN §升级。
- **[2026-12-21 更正，用户批准所用矩阵不准确处]** brood"零基建"应为"kit 零 config + 仓根孤品族 v2–v6 + 现役 entry 已是牧鸭程序"。路线 A 不变；成本下调（任务 3 改为以 v6 为骨架做 v7，差异=全速 race / 凑队后拖线 / 稳定状态机 / 旋钮化）；v7 相对现役 entry 的增益假设需任务 4 本地数据验证；wheel-vs-brood 对比结论（wheel 仍为最低成本增益）不变。
- 偷取机制按假设处理；实现阶段走 sprint-pstack 先例（r29/gpt-verdicts/r1..r5 门禁栈：evidence-metrics→mechanism-diagnostics→design-gates→design-revision→closeout，BLOCKED/解锁合同）。
- 提交将退役 v3 baseline entry（`x6wq7yg2msam`）；新 entry rating 从 provisional 重爬（v12→v13 先例：20 场升到 1582），1407 旧锚随 baseline 退役——接受，因 baseline 负率 76%，任何合格策略都会快速越过。

## 6b. 迭代阶梯（2026-12-21 深夜，全部 16 轮/64 轮实测）

| 版本 | 变更 | vs medium (0-7×2) | G4 vs hard (8-39×2) | 教训 |
|---|---|---|---|---|
| v6 孤品 | 参照行 | **0–16** | — | 孤品从未验证过，底子是零 |
| v7 | 我方首版（站桩 collect） | 0–16 | — | **站桩不收集**（证伪） |
| v8 | spin collect + vx0.6 | 0–16 | — | **vx=0.6 被钳到 0.19**（warning 实证：0.19 是参数硬上限）；spin 也不收 |
| v9 | house-medium 克隆（走动收集） | 0–16 | — | **入队成功了**（tow 由 brood≥1 触发）但 home=0 → 交付环节坏 |
| v10 | 交付焊点（nest_dist<0.06 + drop 排干） | 7–8（44%） | 6–58（9%） | **对 stand 8–0**；交付修复=0.06 深入+无限期排干（house-hard 同款） |
| v11 | seek 绑 crumb-chaser@1 | 9–5（56%） | 15–49（23%） | probe 实证 0.688 vs 0.500 |
| v12 | +raid 节点（seek 触发） | 10–4（63%） | 16–48（25%） | 偷取节奏有效但幅度小 |
| **v13** | acquire 加 raid 触发（tail<2, brood<3） | **12–3（75%）** | **24–39（38%）** | **当前最优**，sha256 40dbfb27e24e |
| v14 | raid 触发放宽 3.5 | 12–3（持平） | 24–39（持平） | 无增益，回退 2m |

- **关键证伪记录**：站桩/原地自旋收集双双证伪（入队需走动的鸭；官方 pick 自旋的真正作用是**转头采集视野**非收集）；0.15 浅 settle 提前退出证伪；`tail_*` 是可偷目标信号非己方队尾（§2b 已修正）。
- **诚实差距**：G4 38% 仍低于 60% PROVISIONAL 门；败局归因（40 场）：acquire 10、raid 8、tow 5、**crumb-chaser 0.6 摔倒 ~15**（seek_r 4/raid 4/tow 3/acquire 2/seek 1）。
- [勘误·旋钮轮] r15（tow 0.18→0.20）无增益且新增 2 次 tow 摔倒，回退；r16 回退后基线精确复现（12–3/75%）。v13 无独立 collect 节点，tow 入场阈值 brood≥3 即 collect_target=3（house-hard 实证值）——**预注册旋钮表在 v13 底盘上提前穷尽**（collect_target/dwell_cap/race max_time 随 v8 结构淘汰），剩余提升属结构级（摔倒治理/底盘 A/B）。
- [勘误·规范哈希] r15/r16 的 json 重序列化覆盖了 40dbfb27e24e 原字节（未入 git，不可恢复）→ canonical sha = **eefcc694b228**。等同性口径如实降级：**"r16 门复现精确一致（12–3/75%）+ 关键旋钮抽查一致（tow 0.18 / tow 入场 brood≥3 / raid 触发 tail 2 与 0.5）"，非逐字节对账**；提交/引用以 eefcc694b228 为准。
- [勘误·速度账复核] K114/DESIGN 的 vx 修正（0.19 硬上限、crumb-chaser raw vx=0.6、head pitch@0.19 -2%~+7%）与 spec 全文逐句核对过——早期"-30%"截断误读已全数清除。
- **明日决策点**：①门值冻结签字（`brood-r1/ACCEPTANCE.md`：G2/G3 已改外部锚=现役程序同仪器时长 36.7/45.5s，v13 43.95/58.4s 实测 FAIL；G4 ≥60% vs house-hard，实测 38%）+ **选项 A/B/C 择一**（A 提交现版 / B 结构迭代后一次提交【推荐】/ C 摔倒治理折中）；②pstack 五轮门禁栈（先例 r29）后才提交；③底盘 A/B（delta vs house-hard 整盘+焊点）在 B 路径内；④摔倒治理（最大杠杆 ~15 败局）。

## 7. 指针

- 设计：`docs/specs/2026-12-21-brood-herding-program-design.md`
- 计划：`brood-r1/PLAN.md`
- 本体：domain.jsonl 注册 `TASK:duckbench:mamas-brood:v2`；knowledge.jsonl 注册 HYP:B1（program-first 路线）/ HYP:B2（偷取威胁）/ LIT:B1..B3（文献）
- 孤品族：仓根 `mamas-brood-v2..v6.json`（v8 起点骨架）
- 现役 entry 程序：**本地文件在案** = `sources/dbcli/node_modules/duckbench/baselines/mamas-brood/house-hard.json`（crumb-chaser@1 move 权重随包，K34 gate 实跑过）——G4 duel 主门即打此路径，替换可复算

- [BDEC-2026-12-22-B1B2] 用户选 B；①摔倒治理+②未测旋钮跑完（详见 `brood-r1/runs/r18-b1b2-fall-knobs.md`）：raid 转弯降速（house-hard 同款）= G4 44%（摔倒 21→6）；tow gain 2 = 45%；v15 合并 = 52%（校验带 40-71 项目级在延迟 sprint 已消费、brood duel 未用过 40+ 种子、仅对本批选臂未读，42%）；v16 底盘 A/B = 50%（校验带 39%）；x15_seekraid_08 选臂集 64% 但校验带 47%、合并 55.5%——**选臂偏差实证**。G1 PASS / G2 FAIL（39.6 vs 36.7）/ G3 FAIL（54.7 vs 45.5）/ G4 best honest 55.5% < 60% FAIL。门值未改、未提交，待用户签字 ③ 重冻结方向。
- [BDEC-2026-12-22-BPRIME] 用户选 B′：acquire 簇第 1 轮预注册（`brood-r1/runs/r19-prereg-acquire.md` sha 75a74351）→ 10 单变量臂 G4 8-39 全 ≤52%（最好 33-31 平 v15；a3/a4 盲区直行 22-42/24-40 更差）→ FALSIFIED，按预注册转 A′（`x15_seekraid_08`）。pstack 五轮（会话 chatgpt.com/c/6b29e83a-b184-83e8-8cfb-656ab16f44a5；R1..R5-reply.md）：R1 AWC（三带分层/补 both-lose/哈希冻结）→ R2 AWC（M1-M4 零训练诊断：raid 暴露 109→140、首次 raid 11.6→9.2s、M2 偷取 NOT_EVALUABLE、fell 8→20、配对净翻转 +8）→ R3 AWC（S1-S6 合同）→ R4 AWC（R4-01..04 修订）→ **R5 AWC：五轮技术收口但 submission=BLOCKED_PENDING_OWNER**（max_submit_calls=1 / retry=false / NOT_PASSED / retroactive FORBIDDEN）。R5 两阻断待用户授权：P1-R5-01 配额未知；P1-R5-02 现役替换（@topprism v3 `x6wq7yg2msam` rating 1407 50-395-73，duel submit replaces previous entry，不可保证回滚；已归档 `pstack/entry-v3-archive/`）。**未提交**。候选 sha f07e4b94… / 对手 3a3b8edc… / CLI 9558b9dc… / 合同 `pstack/SUBMISSION-CONTRACT-FROZEN.md` sha 9960bdf9…。

## 8. 官方提交登记（2026-12-22 03:23 UTC）

- [BDEC-2026-12-22-SUBMIT] 用户两项授权（P1-R5-01 配额未知风险 + P1-R5-02 替换现役 v3 entry）后，执行**唯一一次** submit（合同 S5 max_submit_calls=1，无重试）。
- 候选：`brood-r1/arms/x15_seekraid_08.json` sha256 `f07e4b94767fa2aabf6aed5b76d6c54ed81eed5b46d7443e43d3b579c27a60a8`（提交前逐字节比对通过；对手 house-hard `3a3b8edc…`；CLI main.js `9558b9dc…`）。
- **entry `u8872m104rom`（@topprism v4）**，status entered → active；替换 `x6wq7yg2msam`（v3，1407）；回执 `remaining_today: 24`。
- 首 4 场（含 1 placement vs Arena medium）：W 6-0 / L 1-5 @quacker-yyc / D 3-3 @scrooge / L 2-4 @emil-lio → **rating 1489，record 1–2–1**（duel 持续评分中，未定终值）。
- 回执存档：`brood-r1/pstack/submit-receipt-20261222.json`、`result-u8872m104rom-20261222.json`；只读核对命令 `duckbench result u8872m104rom`。
- 门表如实（提交不改变判定）：G1 PASS / G2 FAIL（39.62>36.7s）/ G3 FAIL（54.66>45.5s）/ G4 FAIL（合并 71/128=55.47%<60%；8-39 探索 64.06% / 40-71 校验 46.88%）。`performance_acceptance: NOT_PASSED`，`retroactive_reclassification: FORBIDDEN`——官方评分不反向改本地四门。
