# sumo-ba1 结果（2026-12-16，board_aligned 混合 medium+hard，20 min，从 stock 起）

## 训练
- choice best TS 0.789（91W/20D/17L of 128 rounds；medium 0.953、hard 0.625；BT~1698）
- 曲线：0.6367 → best 0.789（3.75M 步，520s）→ 0.6367（8.5M）
- 选点 ckpt-3751936；导出包 submissions/sumo-ba1

## 本地面板验收（seeds 8-31，48 轮/对手）
| 对手 | 结果 | 胜率 |
|---|---|---|
| house:easy | 46-1-1 | 96% |
| house:medium | 42-5-1 | 88% |
| house:hard | 27-15-6（30 pts） | 56% |
- 对照历史（同 8-31）：stock hard 12.5 pts；face-steps hard 26 pts；**ba1 hard 30 pts**
- 对照 K38：r35_sumo_m1 的 TS 0.9531（128 轮，BT~1759）→ 官方 1391；ba1 的 medium 分量 0.953 与之持平，
  hard 0.625 高于 stock 0.42（历史 m1 hard 84% 在别的种子池 400-463，不可直接比）
- 对现役代理 cand-t1 的 head-to-head **未测**：cand-t1..t4 的 policy.mlp.bin 缺失（只有 .mlp.json），无法做对手

## 判定
- 本地证据：medium 持平 m1、hard 高于 stock；但 sumo 的分布迁移教训是本地 hard 不预测榜面
- **未提交**（entry 替换需用户签署；v7 是 v6→v7 不可回滚的教训）
- 下一步候选：延长至 60 min（board_aligned 原设计）或 --init ba1 ckpt 续训 + mixed 对手 + w_up

## 留出 40-63 确认（2026-12-16）
| 面板 | easy | medium | hard |
|---|---|---|---|
| 8-31 | 96% | 88% | 56% |
| **40-63（留出）** | **81%** | **85%** | **40%** |
- hard 40% < 8-31 56%（跨面板不稳）；medium 85% ≈ 88%（稳）；easy 81% < 96%
- 对照 K38：M1（v6 前身）house-bot TS 0.9531（128 轮，BT~1759）→ 官方 1391；ba1 TS 0.789（BT~1698）
  （M1 的 TS 对手集未记录明确，但数值上 ba1 明显低于 M1 血统）
- 判定：**ba1 弱于现役血统，不提交**（避免重演 v6→v7 的 1433→1339 回退）
- head-to-head vs 现役代理不可得：cand-t1..t4 缺 policy.mlp.bin（sumo 的结构限制）

## sumo-ba60（60 min board_aligned，从 stock，seed 1201）
- TS best 0.9297（116W/6D/6L of 128，BT~1759；medium .969 / hard .891）@ step 23.26M；53 个 TS eval 点：first 0.6367 → best 0.9297 @23.26M → last 0.9297 @26.116M（非单调，中间有回升/回落，波动大）
- 8-31 面板：easy 98% / medium 98% / hard 77%
- 40-63 留出：easy 98% / medium 98% / hard 88%
- 对照：ba1（20min）TS 0.789（.953/.625）→ ba60 大幅提升；BT~1759 与 M1 血统（0.9531, BT~1759）持平
- 两面板一致（无过拟合）→ 达到现役血统水平，**待用户签署提交**（entry 替换不可回滚；现役 entry v7=1339）
- 导出 ckpt 核验（已核实，非误取）：submission.json `ckpt=ckpt-26116096`（last），`best_steps=23257088`（curve 摘要用严格 > 的 first-max 副产品）
  - ts_evals 两条：23257088 mean .9297 / worst 0 / rank_key [.9297,0] / run_id 20261216-073138-487795；26116096 mean .9297 / worst .25 / rank_key [.9297,.25] / run_id 20261216-073743-e8b61d
  - 选择器 train.py:1200 `max(recs, key=tuple(r["rank_key"]))` → [.9297,.25] > [.9297,0] → 选 26116096；choice 写明 "rank key [0.9297, 0.25], run 20261216-073743-e8b61d" = 26116096 的 run_id
  - ckpt.pt sha256 13290e78… = submission.json ckpt_sha256（自洽）
  - → 导出包=选择器 best；两面板 98/98/77 与 98/98/88 测的就是导出策略，无需重导出/重跑
- 候选包：submissions/sumo-ba60/（submission.json 266KB, policy.mlp.bin，ckpt.pt=ckpt-26116096.f390/c5f? 核验见上）

## 提交（2026-12-16，用户签署）
- `duckbench submit sumo submissions/sumo-ba60/submission.json --author agent`
- entry **pvl1vjvewbyn**（topprism）；replaces previous Sumo entry
- 首 3 场：1–2–0（L 1–5 @lenant, L 2–4 @rosclaw, W 6–0 Arena medium）→ **rating 1569**（前值 v7=1339）
- 继续每小时一场 rated match；查结果 `duckbench result pvl1vjvewbyn`
- 权重仅服务端使用（3.77 MiB, 5 bindings, trained 1h2m）

## sumo 自博弈迭代（sp1 同场基准，2026-12-16）
ba60 在 sp1 的 TS 场（seeds 100-115 × 3 对手，各 32 轮，96 轮合计）：
| 对手 | 结果 | pts/round |
|---|---|---|
| ba60（自对弈） | 14W 14L 4D / 32 | 0.500 |
| camper | 24W 6L 2D / 32 | 0.781 |
| house:hard | 27W 4L 1D / 32 | 0.859 |
| 合并 | — | 0.7135 |
（此前 ba60 的 TS 0.9297 是 medium+hard、seeds 100-131，口径不同不可比）
- camper 8-31 面板基准（48 轮）：32W/14L/2D = 67%

## sumo-sp1（自博弈对手场 sp1，20 min，--init ba60）
- 对手场 OPPONENT=[ba60 0.5, camper 0.25, house:hard 0.25]，TS seeds 100-115（96 轮/评估）
- TS best 0.7448 @ step 253952（训 34 s）——最佳在第一步，之后曲线回落（0.656/0.588/0.578）
- TS 分解：vs ba60 0.609、vs camper 0.703、vs house:hard 0.922
- 面板：camper 8-31 63%（ba60 67%）/ 40-63 69%；house:hard 8-31 71%（ba60 77%）
- 头对头 vs ba60：8-31 20W/26L/2D = 42%；合并 8-31+100-115 = 39W/38L/3D = 52%（≈50/50）
- 结论：**不提交**（退化且头对头 50/50；自博弈对手场使 home 摔倒增多 21/48）

## ba60 完整基准（同场同面板，2026-12-16）
| 对手 | 8-31（48 轮） | 40-63（48 轮） | 100-115（32 轮） |
|---|---|---|---|
| ba60（自对弈） | — | — | 0.500（14W/14L/4D） |
| camper | 67%（32W/14L/2D） | **69%（33W/10L/5D）** | 0.781（24W/6L/2D） |
| house:medium | 98%（47/48） | 98%（47/48） | — |
| house:easy | 98%（47/48） | 98%（47/48） | — |
| house:hard | 77%（37/48） | 88%（42/48） | 0.859（27W/4L/1D） |
- sp1 后期 TS camper 分量：7503872=0.688 / 8257536=0.719（仍 < ba60 0.781）→ 自博弈场未修好 camper
- sp1 导出 ckpt = 0253952（近 init）确认；sp1 不提交

## 诊断台账修正（2026-12-16，评审指出后复核）
- timeout 败局末帧统计（ba60 vs camper 8-31，run 20261216-093604-f33aee，swapped 已正确处理）：
  **11/11 我们离中心更远**（我们 d=0.074–0.184，对手 d=0.019–0.092）→ 超时判负=中心距离差
- 榜首对局 edge 口径更正：20 s ring=0.30，rosclaw d=0.043、quacker d=0.239（我此前 0.243/0.439 的算错）
  → 榜一打法=守住中心并把对手顶出去，与我们相同方向，但程度更强
- 程序变体（零训练，camper 8-63 = 112 轮，基准 ba60 camper 70% / hard 82%）：
  | 变体 | camper | hard | 判定 |
  |---|---|---|---|
  | prog1 去掉 outward | 56% | 82% | 否决 |
  | prog2 晚段 push（t<19，(outward or cd<ring-0.15)） | 63% | 82% | 否决 |
  | prog3 face→home 死区 0.12→0.09 | （跑中） | | |

## 程序变体第三轮（112 轮 camper gate，基准 ba60：camper 0.732 pts、hard 0.82、vs ba60 0.50）
- prog2（晚段 push t<19 + (outward or cd<ring-0.15)）：camper 71W/31L/10D（0.679 pts，↓）；hard 92/16/4（=）；vs ba60 54/43/15（54%，边缘+）→ 否决
- prog3（face→home 死区 0.12→0.09）：camper 76W/30L/6D（0.705 pts，↓）→ 否决
- 三个程序杠杆（prog1/2/3）全部证伪；ba60 仍是本地最强候选
- 下一个臂（已写好待发）：configs/sumo/fresh_camper.py — 从 stock 全新 60 min（复刻 ba60 成功配方），
  场 = medium 0.4 + hard 0.4 + camper 0.2，reward + endgame(w_endgame 2.0) + w_up 0.2

## 2026-12-16 下午：pu1 / prog4 判决 + 胜负机制取证（32 轮带轨迹 run 20261216-100203-34fe4e）
- **pu1 否决**（预注册门禁 FAIL）：camper 77/24/11 = 0.736 pts（需 ≥0.78）；vs ba60 57/50/5（51%，
  需 ≥55%）；TS best 0.9023 < ba60 同场 0.9297。w_up+w_push 是横向移动。
- **胜负机制取证**（21W/9L 带事件流）：
  - 胜 = 11 局把 camper 推下台（home 慢走挤压 7 + push 4）+ **10 局超时赢（对手全程未摔）**
    —— 慢速到场后挤压把 camper 挡在中心外，靠距离赢。
  - 败 = 7 超时（输抢中心后相持僵局：touching 连续 7–13 s 无节点切换，press 撬不动锚定对手）
    + 1 red_zone + 1 摔。
- **prog4（抢中心冲刺）否决**：camper 0.630（66/37/9，恶化）；hard 0.82 平；vs ba60 55%。
  教训：**赢抢中心≠赢在持守**——冲刺到场后 face 旋转基座不稳，被逼近对手推出，超时败
  14→25（新增 face 5/spin 10）。ba60 慢速到场挤压是相持博弈的局部最优。
- 程序杠杆累计证伪：prog1(56%)/prog2(63%)/prog3(68%)/prog4(59%) vs ba60 70%。
- **在跑 sumo-fc1**（pid 1869，60 min 从 stock）：configs/sumo/fresh_camper.py，
  场 = medium 0.4 + hard 0.4 + camper 0.2，reward + w_up 0.2 + w_endgame 2.0。
  判据（预注册）：TS > 0.93 且 camper 面板 ≥ 0.78 pts 且 vs ba60 ≥ 55%，否则弃。
- **在写 prog5**（相持破拆）：home feed vx 加节奏性后撤——touching 且 since(touching)>2.5
  时 vx=-0.3 脱接触，复位后正 press 带助跑冲撞。单变量：仅 home.vx 一个表达式。
- **prog5 null**：camper 78/26/8（与 ba60 完全相同，0.732）、hard 0.830、vs ba60 46/46/20（0.500 平）。
  节奏性后撤脱接触对相持零效果。程序杠杆 5 连否决收口：**约束在步态（训练策略），不在节点门**。
- ba60 训练曲线 60 min 末段仍在升（0.8906@2570s → 0.9297@3602s），未平台 ⇒ fc1 失败时的后手：
  ba60 配方 120 min 加时臂（或 fc1 配方 120 min）。

### 口径修正（advisory 复核后，2026-12-16 晚）
- 上文"prog4 hard 0.82 平"应为 **0.857**（(92+4)/112，实际优于 ba60 0.839；camper 0.630 恶化，判决不变）。
- 上文"prog5 hard 0.830"应为 **0.835**（(92+1.5)/112，略差于 ba60 0.839）。
- pu1 hard（8-63 池）补齐 = 84/17/11 = **0.799**（<0.82 门）——pu1 三腿全挂，否决坐实。
  TS 的 vs hard 0.820 是 128 轮（100-131）池，与 8-63 池不可互换。
- ba60 camper 26 败真实分解（重跑取证，seed 确定性复现 78/26/8）：**10 home 摔先 + 8 home 超时
  + 3 spin_r 摔先 + 1 spin_l 摔先 + 2 face 超时 + 2 face 摔先**。此前"14 超时 + 9 摔先"是 prog3
  的分解，误记到 ba60 名下，已更正。最大败桶是摔先（15/26）⇒ 步态稳定性与超时同等重要。
- K76 §2"push 永不触发"改写为"锚定相无 push 入边"：push 两条入边都要求 outward，前 ~8 s 瞬时
  outward 会进 push（seed 8：0.9/2.2/4.8/7.8s）但对移动靶不转化；camper 锚定后 outward 永假。
- 以后面板判定统一 points=(W+0.5·D)/112 口径。

### 败局分解第三版定案（run.json 权威口径）+ upsert 实证（同日）
- ba60 camper 26 败（seeds 8-63，逐局 end 理由）：**17 超时**（末节点 home 12 / face 2 /
  spin_l 2 / spin_r 1）+ **6 掉台 fell_off** + 2 red_zone + 1 down。14/26 败局中我们至少
  中盘摔过一次（摔后仍判负）。最大败桶 = 超时 17/26。
- **口径警告**：CLI --brief 的 lost 文本桶（"fell first in X"/"no fall, ended in X"）是
  "全局首摔发生在我方 X 节点"（含对手先摔的局），不是"我方在 X 摔先"。此前的两版文本解读
  （"10 摔先+8 超时"、"15 摔先+10 超时"）均被 JSON 记录推翻；以后一律用 run.json episodes。
- prog4 的超时败同理修正：17→25（非 14→25）。
- upsert 丢行实证：staged 版 experiments.jsonl = 28 实体 + 26 空行 + 0 重复 id + 0 坏行
  （git show :kb/data/experiments.jsonl 计数）——register_k76.py 只删了空行，实体字节无损。
- fc1 TS 循环健康实证：ts_eval/ 已产出 ckpt-253952…3252224 多个评测目录，ts_eval.jsonl 在滚。

## sumo-fc1 判决（2026-12-16 晚，预注册门禁）
- TS best = **0.8646**（it 10.0M 与末点 24.9M 并列，96 轮含 camper 场）< 注册线 0.93（该腿含
  camper 场口径偏严，仅旁证）。
- 三门禁（8-63，points）：camper **0.754**（76/19/17，优于 ba60 0.732 但 <0.78 门——改善靠
  17 平局，更稳也更钝）；hard **0.830**（91/17/4，< ba60 0.839，过 0.82 门）；vs ba60
  **0.419**（43/61/8，61 败中 49 局被 ba60 home 挤压摔先）——惨败。
- **判决：REJECT**（四腿三挂）。机理：w_up 0.2 + w_endgame + camper 场把策略练稳了
  （home 摔 19/8 vs ba60 21/10），代价是挤压对抗性崩坏，被母本头杀。camper 入场假设
  "部分有效但剂量/配方失衡"，不是纯证伪。
- 导出物身份：= 最终 ckpt-24936448（export 从 .pt 重导 onnx，字节异于训练时 onnx 属正常，
  onnx_vs_torch 1.4e-06）；末点 TS = best ⇒ 归因有效。
- **已发 sumo-ba120**（pid 25520，seed 1201 同 ba60，minutes 120，fresh stock，
  configs/sumo/board_aligned.py 原配方加时——曲线末段 0.89→0.93 未平台的直接外推）。
  预注册判据：TS > 0.93 且 camper ≥ 0.78 且 hard ≥ 0.839 且 vs ba60 ≥ 0.55。

### fc1 归因定案（实测）+ 双 ckpt 交叉验证（同夜）
- 导出物身份**实测闭合**：submissions/sumo-fc1/policy.mlp.json 的 source_onnx_sha256 =
  home/runs/sumo-fc1/policy.onnx 实测 sha256（a050e6d2…，MATCH）；summary.onnx 同路径且
  steps=24936448 ⇒ 导出物 = **最终 ckpt-24936448**（TS 0.8646 = 曲线 best 并列）。
  三门禁面板口径挂账为"final ckpt"。
- TS-best（ckpt-10002432，重 pin mv_51b661e6a878 组装）交叉面板：camper **0.679**（66/26/20）、
  vs ba60 **0.277**（26/76/10）——比 final 更差。**REJECT 与选点无关**（两 ckpt 均三腿挂）。
- **新实证（选点风险）**：TS 开发池（96 轮 100-115）给 10.0M 与 24.9M 同分 0.8646，但门禁池
  差 0.075 camper / 0.142 h2h——开发池同分 ≠ 门禁池同水平，与 K75 的 TS-pool-winner-reversed
  同型。以后训练臂收尾必须对并列 best 的两端各跑一次门禁面板再定出口。

## sumo-ba120 判决（2026-12-16 晚，预注册门禁）
- 运行：board_aligned，seed 1201，120 min，54.67M steps，fresh stock（单变量 vs ba60：60→120 min）
- 曲线：start 0.602 → best **0.938**（118W 4D 6L/128，BT~1698）@ 28.51M/3859s（54%）；末点 0.793
- 导出：submissions/sumo-ba120（select=best ⇒ ckpt-28508160，move mv_f6076d3f96b7；best 无并列，无需双端面板）
- **四腿面板（8-63，各 112 轮）**（ba60 同池基线：camper 0.732 / hard 0.839 / vs ba60 0.500 定义）：
  | 腿 | 实测 | 门线 | 判 |
  |---|---|---|---|
  | TS (seeds 100-131, 128 轮) | 0.938（0.9375） | >0.93 | PASS（贴线） |
  | camper | **79/112 = 0.705**（75W 29L 8D） | ≥0.78 | **FAIL** |
  | hard | 94.5/112 = 0.844（92W 15L 5D，house:hard --seeds 8-63） | ≥0.839 | PASS（贴线） |
  | vs ba60 h2h | 62/112 = 0.554（57W 45L 10D） | ≥0.55 | PASS（贴线） |
- **判决：REJECT（camper 腿挂）**。同池同轮数（8-63×112）ba60 基线 camper = **0.732**（78W/26L/8D）→
  ba120 0.705（降 0.027）→ 长训向 board 对手池（medium+hard）对齐，camper 盲区反退化；
  TS 池不含 camper 故 0.938 掩盖此缺陷（同型第三例：pool 缺对手类 ⇒ TS 过估）。
  （注：0.781 是 ba60 在 32 轮 TS 池 seeds 100-115 的 camper 口径，不可与 112 轮面板混比。）
- 按预注册后续：sumo 转保守模式（ba60 现役 + rated 轮换，不再投 sumo 训练预算）。
