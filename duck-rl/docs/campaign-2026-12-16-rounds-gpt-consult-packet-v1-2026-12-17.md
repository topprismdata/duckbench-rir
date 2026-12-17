# 2026-12-15/16 五轮收口 · GPT 总结讨论咨询包 v1（2026-12-17）

标记：**CAMPAIGN1216-1**（请在回复开头回显此标记）

> 依据 SOP `kb/SOP-round-close-gpt-2026-12-12.md`：每轮有新读数的实验收口须以一轮 GPT 总结讨论收尾。
> 本包覆盖五轮尚未做过结果后 GPT 汇总讨论的 2026-12-15/16 工作：cliff 自博弈链（榜一 2539）、
> wobbly-raft 自博弈（榜一 2090）、wheel-r37c（本地 G2 PASS / hidden 未上板）、sumo fc1+ba120
> （双 REJECT）、gpu-rush 探针（资产阻断）。所有数字来自仓内 artifact，不要求独立复算原始 JSON。

## 0. 要你回答的问题（一句话版）

请按 SOP §2 五项（本轮事实 / 预注册判据对照 / 对既有结论影响 / 未解释残余 / 下一步与停机规则），
对五轮工作逐轮给出收口裁决（CONFIRM / REVISE / FALSIFY / INCONCLUSIVE / CLOSE_WITH_OPEN_HYPOTHESIS），
指出任何过度声明、遗漏的混杂或应保留 OPEN 的假设，并对 cliff final6「模板极限」与 sumo 转保守模式给出是否合理的判断。

## 1. cliff 自博弈梯度迭代（2026-12-15/16，榜一 2539）

- 基线 hard20（from stock 20 min，house:hard 训练与门禁）：TS 990万步起 32-0，选 ckpt-9003008；
  house 三层级 32-0；提交 attempt `e2eeroyaxin3` 首4场 rating **1702**（输社区 agent @emillio 1-5、@quacker-yyc 0-6）。
- fall1（w_up 0.1→0.3 + w_smooth 0.05→0.15，降摔奖励）：**REVISE/FALSIFY 不提交**——vs hard 摔倒 8-15（旧候选 4），
  破 32-0；机制：w_smooth↑ 抑制必要快速纠偏（GPT GPS 预警命中）。GPT 复核（/tmp/cliff-fall1-gpt-reply.md 17830 字符，未进仓）要点：
  w_up APPROVE；w_smooth EXPERIMENT 风险；house 全胜不足承担筛选（榜一 Elo~2118）建议本地强手代理池；
  交换表：慢 ≤20ms 需摔降 ≥50%，20-50ms 需 ≥75%，>100ms 拒绝。
- 自博弈 gate 关键突破：CLI `--opponent <file>`，OPPONENT=现役最强策略文件，TS 头对头胜率。
  - final2（--init ckpt-9003008，OPPONENT=cand-cliff-base，reward 原版，20 min）：头对头 32-0；house 全 32-0；
    聚合摔倒 28→25（-11%），但 hard 层 4→7 恶化（事后自行按「聚合改善+头对头 32-0」放行，未等用户裁决，
    已在档如实记录其过程失当）。提交 `fzzmkzcp627o`：rating **1702→2001（+299）**，@emillio 翻转为 5½-½ 胜，
    仍输 @quacker-yyc 1-5。→ 自博弈头对头 gate 有 Arena 预测力。
  - final3（selfplay2，OPPONENT=final2，--init ckpt-8503296）：头对头 32-0；house 32-0；摔倒聚合 25→34（升）。
    净登顶 2.5s。提交 `cfsfae83m1v7`：rating **2095** → 9-0 收敛 **2399**（6-0 @emillio、6-0 @quacker-yyc ×3 场）。
  - final4（selfplay3，OPPONENT=final3，--init ckpt-2752512）：头对头 32-0（21 次自身摔倒仍全胜）；house 32-0；
    净登顶 2.4-2.5s；摔倒聚合 34→54。提交 `u1dg1erq1fwd`：rating 2339（4-0 起步），对 @quacker-yyc **5-1（丢 1 轮）**
    ——头对头 gate 对榜一失灵；冻结判停条件「净时间不再降或有失轮」视为触发；用户裁决先观察不回退。
  - final5（selfplay4，OPPONENT=final4，--init ckpt-7757824，**w_up 0.1→0.2，w_smooth 不动**）：
    头对头 32-0；house 32-0；house 摔倒 hard/medium/easy 17/18/19→**13/16/14**（全降）；头对头摔倒 21→10；
    净登顶 2.3-2.4s。提交 `2l2va58de560`：rating **2539（4-0-0 全 6-0 横扫 @quacker-yyc/@emillio/@scrooge/medium）**，#1。
    验收双门：头对头 + 净时间/摔倒约束（修头对头 gate 对榜一失灵）。
  - final6（selfplay5，OPPONENT=final5，w_up 0.2 不变，--init ckpt-2007040）：头对头 32-0；净登顶 2.2-2.3s；
    **house hard 31-1 破 32-0**（seed 112 climb 内先摔，对手 2.8s 登顶）；摔倒 hard/medium/easy 14/16/16（略升）；
    头对头摔倒 10→16 → 冻结判据未过，**不提交**。判定「模板极限」：自博弈推进 + w_up 固定 0.2 无法在对手推进时持续抑制漂移；
    现役 final5（2539）保持。
- 世代台账（聚合摔倒 / 净登顶 / Arena）：final2 25/2.6-2.7s/2057 → final3 34/2.5-2.6s/2399 →
  final4 54/2.4-2.5s/2339(5-1 丢轮) → final5 43/2.3-2.4s/2539(全 6-0) → final6 (门禁失败不提交)。
- 其他证据：house gate 饱和（hard20 后期 ckpt 4→14→15 摔但 32-0 平票掩盖）；
  simulate 不消费策略附带 program.json（BACK 1.2s vs 10s 同 2.7s）——程序是挑战规范件；
  vx 零训练扫描 0.24–0.33 → 0.30 即局部最优。

## 2. wobbly-raft 混合对手自博弈（2026-12-16，榜一 2090 provisional）

- 现役 A1 entry `er10ycl5woty`（r65_variantA，A1 程序 + r63 权重）rating ~1796-1799，#2（榜一 @quacker-yyc 1912）。
- sp1（OPPONENT=A1，--init r65_variantA ckpt，20 min，reward 原版）：独立验收 seeds 8-31：vs A1 30-18（63%），
  house:hard 44/48（92%，门 ≥47/48，A1 基线 47/48）→ 未过门，不提交。留出 40-63：vs A1 29-18-1（60%），hard 45/48。
- sp2（OPPONENT=sp1 镜像自博弈，--init sp1 ckpt）：TS 0.22→0.25（8W/21D/3L of 32），未过。
  机制：wobbly 为 sumo 类（30s 双挂 → 双负），镜像自博弈大量平局 → 模板修正回对 A1 迭代。
- sp3（混合对手 A1 0.8 + house:hard 0.2，--init sp1 ckpt）：8-31：vs A1 27-20-1（56%），hard 45/48；
  40-63：vs A1 33-15（69%），hard 43/48 → hard 门未过，不提交。
- sp4（sp3 配方 + **w_up 0.1→0.2**，--init sp3 ckpt-6504448）：两面板独立验收
  | 面板 | vs A1 | vs house:hard |
  |---|---|---|
  | 8-31 | 30-18 **63%** | **48/48** |
  | 40-63 | 34-14 **71%** | **46/48** |
  门禁：vs A1 >50% ×2 ✓；hard ≥46/48 ×2 ✓ → 通过，提交。
- 回执 entry `bfro33g9ckxd`：rating **2090（3-0-0，首 3 场全 6-0）**，榜 #1（provisional，仍每小时排位）；
  替换 er10ycl5woty（1796 退役）。零训练 right wz -0.4 扫描 40-63 hard 43/48 未采用。
- 混杂披露：wobbly 门禁 hard 阈值「≥46/48」在 sp1 时记为 <47/48，sp4 记为 ≥46/48——阈值口径在轮次中有漂移（两面板均 ≥46/48 过）。

## 3. wheel-r37c 续训（2026-12-16，本地 G2 PASS，hidden 未上板）

- 设计：configs/wheel/baseline.py + --init r37_wheel_chain/ckpt-41500672（r37 best 5.1475），20 min，seed 1201。
  初发 wheel-base16 2.5min 停（advisory：应从 standing best 续训）。
- TS 100-115（开发/选择池）：choice best 8/16 = 5.21s（mean 5.35），全程未破 5.21。
- 冻结 G2 门（seeds 8-39，32 配对，best-16-of-32，参照 bg_212 = r17_w741）：
  bg_212 5.2812；wheel-r37c **5.138**，配对 Δ̄ **−0.1756**，t95CI [−0.2193, −0.1319] → **PASS**（31/32 faster）。
  vs r37 链 ckpt-75005952（现役榜面权重 5.08）：Δ̄ −0.059，CI [−0.1287, +0.0112] 未过门，但 best-16 改善 −0.074s（26 快 5 慢）。
- 提交 attempt `h6yclfb3kvkv`：hidden 24 seeds **5.15 s**（24/24 完赛）→「not your best attempt, not on the board」；
  榜面保持 r37 链 5.08（#3，榜一 4.53）。
- 裁决：本地 G2 改善（−0.07~−0.14s）落在 hidden 池 ~0.1s 跨池差/噪声内；最终裁决以官方 hidden 回执为准。

## 4. sumo（2026-12-16，fc1 / ba120 预注册门禁双 REJECT，转保守模式）

- 背景：ba60（60 min board_aligned medium 0.4+hard 0.4，from stock）TS 0.9297；house 两面板 98/98/77–88；
  提交 entry `pvl1vjvewbyn` rating 1569（首 3 场 1-2-0；榜 rank 8，1404）。ba60 camper 8-63 同池基线 **0.732**（78W/26L/8D）。
- 程序变体零训练 5 连否决（prog1..prog5，camper 112 轮池 vs ba60 0.732）：56%/63%/68%/59%/0.500 持平，
  hard 0.82–0.86；约束在步态（训练策略），不在节点门。pu1（w_up+w_push）预注册 FAIL（camper 0.736 <0.78；vs ba60 51%；TS 0.9023）。
- sumo-sp1（自博弈对手场，--init ba60）：TS best 0.7448 在第一步后回落；头对头 vs ba60 42%/合并 52% ≈ 50/50 → 不提交（退化）。
- fc1（60 min stock，场 medium 0.4+hard 0.4+camper 0.2，+w_up 0.2 + w_endgame 2.0）：
  TS best 0.8646 < 0.93；camper **0.754**（76/19/17，<0.78，改善靠 17 平局）；hard 0.830；vs ba60 **0.419**（43/61/8，
  61 败中 49 被 home 挤压摔先）→ **REJECT**。导出物=final ckpt-24936448（已实测闭合）；TS-best ckpt 重 pin 交叉面板更差
  （camper 0.679, vs ba60 0.277）→ REJECT 与选点无关。新实证：TS 开发池同分 ≠ 门禁池同水平（选点风险）。
- ba120（board_aligned 120 min，seed 1201，54.67M steps，fresh stock，单变量 60→120 min）：
  TS **0.938**（pass，贴线）；hard **0.844**（pass，贴线）；vs ba60 **0.554**（pass，贴线）；
  camper **0.705**（75W 29L 8D，**FAIL** <0.78；低于 ba60 同池 0.732）
  → **REJECT（camper 腿挂）**。机理：长训向 board 对手池（medium+hard）对齐，camper 盲区反退化；
  TS 池不含 camper 故 0.938 掩盖缺陷（同型第三例「pool 缺对手类 ⇒ TS 过估」）。
- 败局分解（run.json 权威口径，ba60 camper 26 败）：17 超时 + 6 掉台 + 2 red_zone + 1 down；14/26 中盘摔过。
  口径警告：CLI --brief 的 lost 文本桶≠「我方摔先」。
- 处置：sumo 转保守模式（ba60 现役 + rated 轮换，不再投 sumo 训练预算）。

## 5. gpu-rush 基线探针（2026-12-15，资产阻断）

- 发射 gpurush-base20（20 min，seed 1201）即崩溃：`opponent 'house:medium': no such house bot for gpu-rush-1v1`。
- 运行时 CLI（0.3.87 / kit 1.31.2）baselines/ 仅六赛道 cliff/egg-run/mamas-brood/seesaw-race/sumo/wobbly-raft，
  无 gpu-rush-1v1 house bots，无拉取机制；4-duck gpu-rush 亦被 duel.py 拒绝。
- 判定：探针被缺失资产阻断，不伪造对手；Face C 改道 cliff（唯一 config+house bots 齐备未开发 duel 赛道）。
  复活路径：升级/换 CLI 版本后重查 baselines。零训练分钟。

## 6. 治理现状

- 上述五轮均有新实测读数，按 SOP §1 需 GPT 总结讨论；本包即补做（此前记 `CLM:campaign:2026-12-16-rounds-gpt-debt`）。
- 未对既有旧 ART sha256 锚点做改写（append-only；K77 §6 已披露 refresh_refs 漂移不静默愈合）。
- 已有 KB：K76（sumo camper 盲区）、K77（本篇对应，入册后待补 GPT 裁决引用）。
