# K77 · 2026-12-15/16 四赛道赛果入册：cliff 榜一、wobbly 榜一、wheel 本地过门未上板、sumo 保守收口（+ gpu-rush 资产阻断）

> 证据等级：**MEASURED**（各轮数据读自对应 `experiments/.../RESULTS.md` / `PROBE-SETUP.md` 原文件；
> 官方回执按 RESULTS 记录原文转录，未另行联网复核，标注为 receipt-as-recorded）。
> 本篇把 2026-12-15/16 已完成的 cliff / wobbly-raft / wheel / sumo 战役轮次与 gpu-rush 探针
> 补进知识库；在此之前这些读数只存在于实验结果文件，`kb/data/*.jsonl` 无对应实体。

## 1. cliff（自博弈梯度迭代，榜一 2539）

- 基线 hard20：attempt `e2eeroyaxin3`，首 4 场 rating 1702；house:hard 32-0。
- final2：attempt `fzzmkzcp627o`，rating 1702→2001（+299）；头对头 vs 旧候选 32-0。
- final3：attempt `cfsfae83m1v7`，rating 2095，后收敛 2399（9-0）。
- final4：attempt `u1dg1erq1fwd`，rating 2339（4-0）；对 quacker-yyc 5-1（丢 1 轮），摔倒漂移 54。
- final5（selfplay4，w_up 0.1→0.2）：attempt `2l2va58de560`，**rating 2539（4-0-0，四场全 6-0）**，
  净登顶 2.3–2.4 s，house 摔倒 13/16/14（全降），头对头 32-0。
- final6：house:hard 31-1 破 32-0、摔倒超锚 → **门禁未过，不提交**；记录「模板极限」：
  自博弈推进 + w_up 固定 0.2 无法在对手推进时持续抑制漂移。
- 结论：双门（头对头 + 净时间/摔倒约束）修复了头对头 gate 对榜一失灵的问题。

## 2. wobbly-raft（混合对手自博弈，榜一 2090）

- sp1（OPPONENT=A1）：vs A1 63%/60%，house:hard 44/45 → 未过门，不提交。
- sp2（对手=sp1 镜像）：TS 0.25，镜像自博弈大量平局 → 模板修正为对 A1 迭代。
- sp3（混合对手 A1 0.8 + hard 0.2）：vs A1 56%/69%，hard 45/43 → 未过门，不提交。
- sp4（sp3 + w_up 0.1→0.2）：面板 8-31 vs A1 30-18（63%）、hard 48/48；40-63 vs A1 34-14（71%）、
  hard 46/48 → **过门禁，提交**。entry `bfro33g9ckxd`：**rating 2090（3-0-0）**，榜 #1（provisional）。
  替换 er10ycl5woty（A1 退役）。

## 3. wheel（r37c 续训：本地 G2 过门，hidden 未上板）

- wheel-r37c：configs/wheel/baseline.py + --init r37_chain ckpt-41500672（r37 best 5.1475），20 min，seed 1201。
- 冻结 G2 门（seeds 8-39，32 配对，best-16-of-32，参照 bg_212 = r17_w741）：
  bg_212 5.2812；r37c **5.138**，配对 Δ̄ **−0.1756**，t95CI [−0.2193, −0.1319] → **PASS**。
  vs r37 链 ckpt-75005952（榜面权重 5.08）：Δ̄ −0.059，CI 跨 0；best-16 改善 −0.074 s。
- 提交 attempt `h6yclfb3kvkv`：hidden 24 seeds **5.15 s**（24/24 完赛）→
  **"not your best attempt on this challenge, so not on the board"**；榜面保持 r37 链 5.08（#3）。
- 结论：本地 G2 改善（−0.07~−0.14 s）落在 hidden 池 ~0.1 s 跨池差/噪声内；最终裁决以官方 hidden 回执为准。

## 4. sumo（fc1 / ba120 预注册门禁两级 REJECT，转保守模式）

- fc1（60 min stock，场 medium 0.4 + hard 0.4 + camper 0.2，+w_up 0.2 +w_endgame 2.0）：
  TS best 0.8646；camper 0.754（76/19/17，<0.78）；hard 0.830；vs ba60 **0.419**（43/61/8）→ **REJECT**。
  说明：camper 入场假设部分有效但配方失衡（稳/钝化，挤压对抗崩坏）。
- ba120（board_aligned 120 min，seed 1201，54.67M steps，fresh stock）：
  TS 0.938（贴线过）；hard 0.844（过）；vs ba60 0.554（过）；**camper 0.705（79/112 = 75W 29L 8D，FAIL <0.78）**
  → **REJECT**（camper 低于同池 ba60 基线 0.732）。
- 结论：长训对齐 board 对手池（medium+hard），camper 盲区退化；TS 池不含 camper 故过估——第三例「pool 缺对手类 ⇒ TS 过估」。
- 处置：sumo 转保守模式（ba60 现役 + rated 轮换，不再投 sumo 训练预算）。

## 5. gpu-rush 探针（2026-12-15，资产阻断）

发射 gpurush-base20 即崩溃：`opponent 'house:medium': no such house bot for gpu-rush-1v1`；
运行时 CLI baselines/ 只有 cliff/egg-run/mamas-brood/seesaw-race/sumo/wobbly-raft 六赛道，
无 gpu-rush-1v1 house bots，也无拉取机制。判定：基线探针被缺失资产阻断，不伪造对手；Face C 改道 cliff。

## 6. 治理状态与债务

- 上述轮次均有新实测读数，按 `kb/SOP-round-close-gpt-2026-12-12.md` §1 属于必须有 GPT 总结讨论的轮次；
  目前尚无对应的 GPT 裁决原文入库 → 记为 `GPT_ROUND_UNAVAILABLE` 式欠账（`CLM:campaign:2026-12-16-rounds-gpt-debt`），
  不得以事后一句话替代。
- 未对既有 `ART:K76-...` / `ART:sumo-2026-12-16-RESULTS.md` 旧 sha256 锚点做改写（refresh_refs 报告漂移、
  按政策不静默愈合）；本篇新节点全部指向当前字节的 sha256。
