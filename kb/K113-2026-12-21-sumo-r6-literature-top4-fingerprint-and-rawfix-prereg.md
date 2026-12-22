# K113 · Sumo R6：文献综述、榜面 Top4 特征、rawfix 预注册（2026-12-21）

> 来源：web 文献（William Chang robot-sumo / AutomataLeague sumo / OpenAI RoboSumo 1710.03748 /
> Al-Shedivat 2302.05528 / Bansal 2018）、官方 `duckbench leaderboard sumo --json`（2026-12-21 06:50Z 快照）、
> `duckbench result <entry_id> --json` 对 top4 与 v12/v13 的败局分解、`duckbench match <id> --round n --json`
> 的 edge/nodes 序列、`duckbench get-challenge sumo --json` 规则原文、`package/baselines/sumo/house-hard.json`。
> 边界：零训练改动、零提交；rawfix 训练在跑（见 §5）。

## 0. 结论（三句话）

1. **榜面 Top4 的共同特征**：全部绑定 **raw-host trained move**（rosclaw 13 moves + 4 senses；quacker 2 自训
   + base-stand-still@2 + base-crouch@2；shpq 2 raw；lenant 1 raw）；我方（walk-stand host 权重，4 节点同一 move）
   在 297+ 场的 rating 结构里对 Top4 处于下风，**败局 overwhelmingly 是 timeout 距离判定**
   （rosclaw recent 12 败局中 7 次 "further from the centre at the time-out"，quacker 8/12，lenant 10/12，shpq 9/12）。
2. **胜负的真实判据是终局（20 s）离中心距离**（或 15 s 后的红区挤出）：对局回放（vs lenant R1、vs quacker 全部）
   显示双方 t≈1 s 已贴中心（d≈0.02–0.05 m），之后 18 s 几乎不动；谁在 20 s 略远（或 15 s 后红区边界收缩）
   谁输。这解释了「程序层怎么调都只在 0.7–0.8 波动」：**真正差异在接触期的净位移与保持中心的稳定性**。
3. **rawfix 是首个公平的 raw-host 训练**（此前 R1 因单位错：walk 单位的 feed 喂给 raw 槽，push 无 vx 站着）
   ——正在训练（seed 1203，60 min，06:33 启动，~07:33 结束）；10.5M 步 TS best 0.832（medium 0.938 /
   hard 0.727），显著高于 ba60/CTRL 同期（约 0.79）。等到导出后按 §5 判据在 fresh 池（924-955）paired 评估。

## 1. 文献（用户要求多查论文）

| 来源 | 关键结论 | 对 sumo 的可用性 |
|---|---|---|
| **William Chang · robot-sumo**（williamc.me/projects/robot-sumo） | ES + PFSP 自博弈池 + domain randomization（mu 0.15–1.0, mass 0.7–2.2, lag 20–350ms, noise, delay）；**tie penalty**（纯 win/loss/tie 下学会拖时间，对 charger 99%→5% 需加 penalty 修复）；learned bots 互打 **100% 平局**（贴中心谁也不让） | 证明「贴中心僵持」是这个游戏的通病；自博弈需 tie penalty；**但我们的平台不能改 sim/随机化，只能改训练场/奖励** |
| **AutomataLeague sumo README**（GitHub） | 奖励：win 10（终局）+ push 3（**对手半径 delta，telescoping**）+ alive 2 − centre 1（整局被压边缘）+ reg 0.5；RewardConfig 拒绝 shaping > win；**self-play win rate 恒 0.5 无信息**；**last ckpt 常非 best** | 我们的 w_push=2·near·opp_out_speed 已是近似 telescoping（≤1–2 vs win 10，K111 已更正）；w_centre 积分 ≈2.5。**奖励平衡无违例** |
| **OpenAI RoboSumo / Bansal 2018 (1710.03748)** | 竞争自博弈产生 curriculum；对手多样化是关键 | 我们 OPPONENT 只能 house bots + 文件（自建 camper）；board rivals 的 duckscript 私有 |
| **Al-Shedivat 2018 (2302.05528 TripleSumo)** | 对抗接触中需要 **awareness of opponent's actions**（推断对方策略） | 对应 rosclaw 的 `sense_q_dx/q_dy`（对手速度估计）——我们只测过 cam_duck 对手位置（camduck_est），**未测对手速度 sense** |
| **RoboSumo SumoEnv（openai/robosumo）** | 奖励 ±2000 级但相对 win 归零 | 无新意 |
| **humanoid push-recovery（2104.14534 等）** | 被推时全身边缘重步/倾斜是涌现行为 | 我们平台不能改动作空间；只能通过 move 训练 |

## 2. 榜面 Top4 特征（06:50Z leaderboard）

| rank | entry | rating | record | moves / senses |
|---|---|---:|---|---|
| 1 | @rosclaw v12 | 1806±20 | 213–44–40 | **13 moves**（含 stock-alpha-walking@1、base-stand-still@2、base-turn-right@2 + 9 raw trained）+ **4 senses**（sense_c_x, sense_c_y, sense_q_dx, sense_q_dy） |
| 2 | @quacker-yyc v17 | 1777±20 | 166–66–42 | 2 raw 自训 + base-stand-still@2 + **base-crouch@2**（low CoG hold） |
| 3 | @lenant v10 | 1699±10 | 609–314–89 | 1 raw 自训 |
| 4 | @shpq v14 | 1651±10 | 409–329–70 | 2 raw 自训 |
| 5 | @topprism v13 | 1538±130 | 2–4–0 | 4 节点共用同一 walk-stand 权重（无 sense） |

**解读**：单节点角色的 raw-trained move 已是 top 标配；rosclaw 额外用 senses 补对手位置/速度。我方 v12/v13 用
`walk-stand` host（vx ≤ 0.19 m/s 的 stock walk 控制器）——接触期「保持中心不退」需要更主动的步态/姿态，可能正是差距。

## 3. 败局结构（top4 近期连败）

- rosclaw recent 12 L：7 timeout-distance，2 "stayed down"，1 red_zone，2 fell。
- quacker recent 12 L：8 timeout-distance，1 red_zone，2 fell，1 down。
- lenant recent 12 L：10 timeout-distance，2 fell。
- shpq recent 12 L：9 timeout-distance，1 fell，2 其他。
- 我方 v13 对 lenant（m_kjd28rco42 1½–4½）：R1 在 18.6 s 被红区挤出，R3/R4/R5 timeout-distance 负；
  edge 序列显示双方 t=1 已 d≈0.02–0.05 m，t=8–18 我方 d 0.13–0.27 vs 对方 0.22–0.45——**我方被慢慢推出中心**。
- 我方 vs lenant 另一场（m_1pbytayrav 1–5）与 vs quacker（m_dx53bml0jb 2–4）同为 timeout-distance 负。

## 4. 平台规格要点（get-challenge sumo --json，本次实测）

- 场地 100 cm 直径，边无遮挡；跌出 (trunk 低于台面 5 cm)、倒 >3 s、15 s 起红区从 0.5 → 20 s 0.3 m；
  20 s 更近中心者胜，3 cm 内平局。
- 每个 seed 随机化：spawn ±3 cm、±5°、sole friction ×0.7–1.3、mass ±5%。
- 信号：target_*（对手头部，±3% 距、±0.03 rad 噪，±40° 可见锥）、cam_duck_*（无噪距离/方位）、
  touching/touch_bearing（全向）、goal_*（中心）、自身航位/速度/yaw_rate/height/tilt。
- `body_0…body_5` 槽、head 槽可被 feed 实时写入（raw move）；**stock walk feed 只接受 vx/vy/wz**。
- 规则：32 nodes / 8 until / 16 lets / 8 vars / 32 memory calls / 16 KB JSON；trained move ≤16 层, ≤1M MACs。

## 5. rawfix 预注册（评估判据，frozen before export）

- 配置：`configs/sumo/raw_host_fixed.py`（HOST=raw，PROGRAM=`programs/sumo-roles-raw.json`（home feed vx 0.4/-0.3，
  push vx 0.4），RAW_COMMAND={"home":{"vx":0.4},"face":{},"push":{"vx":0.4},"find":{}}，其余同 board_aligned）。
  训练：seed 1203，60 min，06:33Z 启动，导出到 submissions/sumo-rawfix。
- **评估池**：fresh seeds **924-955**（32 seeds × 2 sides = 64 rounds/panel），面板 = camper + house:hard，
  paired bootstrap 10k，口径 K110（winner 'a' = own；score_panel 冻结版）。
- **参照**：ba60（同池重跑）与 CTRL.final（同池重跑，可选）。
- **判据（提交门槛）**：
  - G-camper：rawfix camper pts ≥ ba60 同池，且 paired Δ(P>0) ≥ 0.95；
  - G-hard：rawfix hard pts ≥ ba60 同池 且 Δ ≥ −0.03（不显著负）；
  - 若 G-camper 未过但 G-hard 显著正 → 不提交，记候选；
  - 若不过门 → 记录为「raw host 首次公平测试」结论（支持/否证「步态约束是瓶颈」）。
- 参考：`experiments/sumo-2026-12-21-r6/screens/eval_bc1.py` 为新池 924-955 复制修改（SUBMISSION=sumo-rawfix）。

## 6. 下一步（按性价比）

1. rawfix 导出 → fresh 池屏（§5）。
2. 若过门 → 提交 v14（entry 替换 v13）；否则：
   - **奖励层单变量**：w_endgame（t≥15 的 d_opp−d_self，AutomataLeague 的 terminal-distance 对齐）或 w_draw，
     在 raw host 训练里单变量；只改 reward 一项。
   - **sense 线**：对手速度估计 sense（label_opp_vel.py：dx,dy,vx,vy 4 输出），rosclaw 的 sense_q_* 对应；
     先 collect 数据（可复用 hard_100_115 已有 world.jsonl）→ mlp-cam train → 绑定 `senses` 读 `sense_opp_*`
     到 program（如提前量推推 / 阻挡对手回中路线）。
3. 不重复：程序层已关闭（K111/K112 §1-10）；20+ 变体 all null/负。

## 7. rawfix 评估结果（fresh 池 924-955，未过预注册门）

| 候选 | camper pts | hard pts | falls | 备注 |
|---|---:|---:|---:|---|
| rawfix（HOST=raw，feed 修正） | 0.5625 (35-27-2) | 0.8516 (53-8-3) | 23 / 24 | 败因：home fell 21/64（丢 9） |
| base_ba60 | 0.5938 (37-25-2) | 0.8828 (52-3-9) | 18 / 11 | 参照 |
| CTRL.final | 0.7422 (45-14-5) | 0.75 (47-15-2) | 7 / 13 | 与 ba60 同池 |
| rawfix vs ba60 camper | **−0.0312** CI[−0.172,+0.125] P=0.31 | | | G-camper FAIL |
| rawfix vs ba60 hard | **−0.0312** CI[−0.141,+0.078] P=0.26 | | | G-hard 未正 |
| CTRL vs ba60 camper | **+0.1484** CI[0,+0.297] P=0.97 | | | 复现 camper 正信号 |
| CTRL vs ba60 hard | **−0.1328** CI[−0.258,−0.016] P=0.013 | | | hard 显著负（新池） |

**结论（K113 §5 判据）**：rawfix 未过门 → **不提交**；「raw host 步态约束是瓶颈」的假设在 60 min
从 alpha_walking 训练下**未得到支持**（camper/hard 均 −0.031，falls 显著更多）。但 raw host 权重在 home
节点摔 21/64（ba60 7、CTRL 7）——raw host 的 home 速度 feed（vx 0.4 = command 槽，约 0.19 m/s）可能是
跌倒源；快速程序屏测试（池 956-987）见 §8。

`duckbench simulate sumo submissions/sumo-rawfix --seeds 200-231 --opponent camper.json --brief`：
rawfix 43W-15L-6D（0.672），CTRL 44W-18L-2D（0.688）——旧池同量级，rawfix 无 camper 优势。

## 8. 追加：rawfix 程序层微调屏（池 956-987，fresh）

候选（单变量，基于 rawfix 程序）：
- `rawfix_home_vx30`：home feed vx 0.4 → 0.3（降低 home 速度，目标减少 home fell）
- `rawfix_home_vx25`：0.4 → 0.25
- `rawfix_home_vx20`：0.4 → 0.2
- `rawfix_push_vx30`：push feed vx 0.4 → 0.3

### §8 结果（池 956-987，全 null/负）

| 候选 | camper pts | hard pts | Δ camper (P) | Δ hard (P) |
|---|---:|---:|---|---|
| rawfix_base | 0.6406 | 0.8438 | — | — |
| home_vx30 | 0.6172 | 0.8125 | −0.023 (0.23) | −0.031 (0.29) |
| home_vx25 | 0.6328 | 0.8672 | −0.008 (0.31) | +0.023 (0.62) |
| home_vx20 | 0.6250 | 0.8359 | −0.016 (0.09) | −0.008 (0.42) |
| push_vx30 | 0.6172 | 0.8281 | −0.023 (0.35) | −0.016 (0.37) |

**全部无正信号，关。** 种子暴露追加：924-955（rawfix 评估）、956-987（rawfix 程序屏）。后续 fresh 988+。

## 9. 下一步：奖励层单一变量臂（board_aligned + w_endgame）

- 依据：K113 §3 败局序列显示末 5 s（t=15→20）我方被从 d≈0.13 推至 0.30-0.37（红区边界 0.5→0.3），
  而 timeout 判据是「更近中心者胜」。现有奖励四项（win/loss/push/centre）都不含「相对中心距离」。
- 臂：`configs/sumo/ctrl_endgame.py` = board_aligned + `w_endgame=2.0`（t>=15 时 clip(d_opp−d_self) per-second rate，
  最大 5 < win 10，平衡）。单变量 vs CTRL 配方（seed 1201）/ ba60。fresh 从 stock 60 min seed 1204，label sumo-eg1。
- 判据：fresh 池 988-1019 paired vs ba60 与 CTRL.final（K110 口径）。

## 10. eg1 结果（池 988-1019，预注册失败）

| 候选 | camper pts | hard pts | Δ vs CTRL camper (P) | Δ vs CTRL hard (P) |
|---|---:|---:|---|---|
| eg1 | 0.5938 (33W21L10D, falls 18) | 0.7031 (43W17L4D, falls 21) | −0.141 (0.028) | −0.188 (0.007) |
| CTRL.final | 0.7344 (47W17L0D, falls 11) | 0.8906 (56W6L2D, falls 9) | — | — |
| ba60 | 0.6641 | 0.9219 | — | — |

**结论：eg1 失败（两项均显著负），不提交。** 训练池 TS eval 0.934 高于 CTRL 同步骤 0.789，
但 fresh 069/070 崩盘 → 距离整形奖励过拟合到 house 对手，falls 翻倍（18/21 vs 11/9），hard 对手惩罚。
学习点：**TS eval 同池提升 ≠ fresh 提升**；w_endgame 距离项在 hard 对手面前导致激进追边 → 掉落。
种子暴露追加：988-1019（eg1 评估）。后续 fresh 1020+。

## 11. 下一步：文献驱动的 sumo 获胜方法

- 用户指示：多查论文，找 sumo 获胜方法；不需要 GPT 审批，全力 sumo。
- 待读：mini-sumo 机器人策略文献（低重心/楔形/边缘检测/推挤角度/对手建模）。
- 检查 kit 对手池能力（能否训练对 ba60/CTRL/更强对手）、观察 top4 回放。

## 12. 预注册：sumo-league1（对手池升级臂）

- 单变量：`configs/sumo/league_ctrl.py` = board_aligned 配方，仅 OPPONENT 加
  `("submissions/sumo-ctrl", 0.3)` → 权重 medium 0.4 / hard 0.3 / CTRL.final 0.3；
  EVAL_OPPONENTS 保持 house:medium+hard（不破坏 eval rank key 可比性）。
- 依据：§11 top4 取证——镜像慢推 timeout-distance 是靶场主流胜法，CTRL.final（v13，rank 5）
  是我方最强镜像；Chang/league 文献支持对更强对手训练。K112 已证激进冲中心无用，
  本臂不改行为整形，只升级对手强度。
- 运行：service sumo-league1，60 min，seed 1205，fresh 池 **1020-1051**。
- ⚠️ 步数可比性纪律：本机 OrbStack Helper + omlx-server 常驻负载，训练期 sps ~4.6-5.9k，
  低于 CTRL run card 中位 7953 sps（~27M steps/60min）。完成时必须记录 run card median sps
  与实际总步数，与本节结果并列陈述；若步数缺口 >25%，结论降级为「证据不足」而非「对手池失败」。
  （CTRL run card：50% 增益在 10M 步前落定，缺口或可容忍，但须诚实标注。）
- 判据（预注册，跑 eval 前冻结）：fresh 1020-1051 paired vs ba60 与 CTRL.final（K110 口径，
  `eval_league1.py`）。**通过 = camper pts > CTRL 且 paired P(Δ>0) ≥ 0.95，且 hard Δ ≥ −0.03。**
  否则不提交。TS eval 同池提升不作为通过依据（§10 学习点）。
- 种子暴露：1020-1051（league1 评估）。后续 fresh 1052+。

## 12a. league1 结果（池 1020-1051，预注册失败，不提交）

Run card：21,938,176 steps，median 6261 sps（vs CTRL ~27M / 7953 sps，缺口 ~19% < 25% 容差带，
结论不降级）。TS eval（house 场）best 0.871 pts @28:51（start 0.602），后 1/3 无改进。

| 候选 | camper pts (W/L/D, falls) | hard pts (W/L/D, falls) | Δ vs CTRL camper (P) | Δ vs CTRL hard (P) |
|---|---|---|---|---|
| league1 | 0.5469 (28/22/14, 6) | 0.7266 (42/13/9, 6) | −0.2344 [−0.391,−0.078] (0.002) | −0.1875 [−0.289,−0.094] (**0.000**) |
| CTRL.final | 0.7812 (47/11/6, 14) | 0.9141 (57/4/3, 6) | — | — |
| ba60 | 0.7188 (45/17/2, 11) | 0.9297 (58/3/3, 6) | — | — |

league1 vs ba60 亦显著负（camper −0.172 P=0.016，hard −0.203 P=0.0002）。
**判据三条全败 → 关闭对手池升级路线（对 CTRL 镜像训练）。**
学习点：对更强对手训练诱发被动化（camper 平局 14 vs CTRL 6，hard 9 vs 3），平局不得分。
与 eg1 同构：奖励/训练层的行为改变（无论攻击性或谨慎性）在 fresh 池都掉分。
falls 反而下降（6/6 vs 14/6）→ 掉分机制是「求稳不求分」，非「更脆」。
种子暴露：1020-1051。后续 fresh **1052+**。

## 13. 下一臂候选：push-release 末段解禁屏（程序层，未测）

- 依据（r6 advisory 取证）：sumo-roles.json home/face until-list 均 `t < 14.0` 禁 push，
  而败局都在 t≥12-20 决出（timeout 判据「更近中心者胜」）；candidates/ prog1-5/t2/fc1 全保留 t<14.0。
- 与已关闭路线的边界：K111/K112 push 三变体（cd 放宽/push_room30、max_time、删 outward 退出）
  全 null/负，但**均未碰 t<14.0 时间 gate**；K112 §226 证 push 退出多条件、别的条件先触发 →
  本屏若 null 需查是否仍有其它退出条件先于 t=14 触发。
- 设计（单变量）：ba60 submission 程序层，删 home/face push 节点的 `t < 14.0` until 边
  （或改 t<20），其余不动；现有权重，无训练。风险：被动化（league1 同构）——但本臂不训练，
  只是放开已学会的 push 行为在红区使用，与 eg1（奖励整形）机理不同。
- 判据（预注册）：fresh 池 **1052-1083**，paired vs ba60（K110 口径）。
  通过 = camper Δ > 0 且 P(Δ>0) ≥ 0.90，且 hard Δ ≥ −0.03。否则关闭。

## 13a. push-release 屏结果（池 1052-1083，§13 判据 FAIL）

screens/screen_push_release.py：ba60 程序层单变量，删 home/face push 入边的 `t < 14.0`
时间合取（干跑验证：仅 home/face 两节点改动，let 不变）。零训练，32 seeds × 2 面板。

| 面板 | release14 (W/L/D, falls) | ba60 (W/L/D, falls) | Δ | P(Δ>0) | CI95 |
|---|---|---|---|---|---|
| camper | 0.7969 (48/10/6, 10) | 0.7422 (45/14/5, 10) | **+0.0547** | **0.887** | [−0.023, +0.148] |
| hard | 0.7656 (48/14/2, 10) | 0.7578 (47/14/3, 9) | +0.0078 | 0.541 | [−0.070, +0.086] |

**§13 判据判定：FAIL**（camper P=0.887 < 0.90；hard Δ ≥ −0.03 满足）。
但这是程序层 20+ 变体后**首个正方向信号**，且机理探针确认假设：

camper 面板 end 分布（release14 vs ba60）：timeout 败局 5 vs 9（−4），
red_zone 胜局 5 vs 0（+5），fell_off 胜局 35 vs 35（不变），timeout 总数 18 vs 23（−5）。
→ 机理 = **残局平局败局转化为红区推出胜局**，与坠落率无关，与 §13 设计假设一致。
hard 面板：red_zone 胜 +5 但 timeout 胜 −4，净平——hard 对手攻击性强、残局存量小，
可转化空间有限。camper 增益方向真实但 32 seeds 功效差一线。

## 13b. 事后修正（写于看到 §13 FAIL 之后、跑池 2 之前）

§13 处置为「否则关闭」，且 P≥0.90 是单池判据。若以原判据再跑一个 32-seed 池、
两次看门任一次通过即接受，family-wise 假通过率 ≈ 1−0.9² ≈ 19%（两倍名义 α）——
那是移动球门，不是复制。修正内容（池 2 运行前冻结）：

- **合并 64-seed 单次检验**：池 1052-1083 + 1084-1115 的 episodes 拼接，
  paired_bootstrap 64 seeds，判据：camper Δ > 0 且 P(Δ>0) ≥ **0.95**，
  且 hard Δ ≥ −0.03。单次检验，无多重性。
- 诚实披露：池 1 结果（camper P=0.887）写于本修正之前，池 1 数据原样进入
  合并检验（不剔除、不加权）。本节是对 close-on-fail 门禁的事后修正，
  不是未触碰的预注册；修正后判据仍可证伪（合并检验可失败），§13 FAIL 判定维持。
- 通过 → 移植 CTRL 权重 + 全面评估（新的正结果，标注为修正后判据）。
  失败 → push-release 路线关闭。
- 种子暴露：1084-1115。后续 fresh 1116+。

## 13c. 合并检验结果与路线关闭（池 1052-1115 合计 64 seeds）

池 2（1084-1115）单池：camper Δ=+0.0391 P=0.803；hard Δ=+0.0312 P=0.852。
合并 64-seed（§13b 判据：camper Δ>0 且 P≥0.95，hard Δ≥−0.03）：

| 面板 | Δ | P(Δ>0) | CI95 | 判据 |
|---|---|---|---|---|
| camper | +0.0469 | **0.9384** | [−0.008, +0.109] | P < 0.95 ✗ |
| hard | +0.0195 | 0.7751 | [−0.027, +0.066] | Δ ≥ −0.03 ✓ |

**§13b 判定：FAIL → push-release 路线关闭**（按预注册处置，不再加池——
两池已看，第三池的「确认」地位已被偷看污染，继续即 fishing）。

存档观察（不作依据）：方向在两池一致为正（camper +0.055/+0.039，hard +0.008/+0.031），
机理（残局平局→红区推出转化）经 end 分布确认。效应真实但小，未达修正后判据。
若未来重启需全新预注册 + 全新种子池 + 承认真实 α 消耗。

种子暴露：1084-1115。后续 fresh **1116+**。
