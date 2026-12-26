# KB 审计逐轮记录 — 2026-12-26

基线：validate.py 470 实体 / 390 关系，0 errors / 0 warnings（audit 开始时亲测）。

## R1 机械门禁与索引一致性 — PASS（附 2 个结构发现）

| 判据 | 结果 |
|---|---|
| validate.py | 0 errors / 0 warnings ✓（470/390） |
| refresh_refs.py --dry | 0 漂移 ✓ |
| 生成图时效 | graph.sqlite (1796571385) 新于 knowledge.jsonl (1796565717) ✓ |
| README 索引数 vs loader | README 29 行声明 = 470/390 ✓（用 README 自述口径核对） |
| K 编号连续性 | kb/ K1–K48（缺 27,28,29,42）；duck-rl/kb K49–K55 无缺 ⚠ 见 F2 |
| jsonl×7 文件 schema | validate 按类型校验全过 ✓ |

**F2（轻微，R1）**：`kb/K27/K28/K29/K42` 四个编号在磁盘与 README 索引中均不存在，git 无删除史（编号被跳过），README 无废弃说明。属编号连续性债，不破坏门禁（validate 不检查文档编号）。建议：README 索引加一行编号占用说明，或复用时注明。

**审计方法注记**：初测 union 计数得 471 ≠ 470 — 复查为我自己的探针误计（relations 行被我计入实体 id 集），非 KB 缺陷；KB 的 470 经 validate 口径复核成立。探针错了就修探针，不改被审对象。

**R5 伏笔**：validate.py 的规则「CompetitionAttempt rank==1 必须链 SUPPORTS claim（warning）」当前 0 warnings —— 但前提是该 attempt 已注册。未注册的 rank-1 回执（见 R2）此规则永远不触发 = 门禁盲区候选。

## R3 时效对账（PLAN.md 现状表重写）— PASS（7 行全改，2 个新发现）

Live 取证 `live-facts.json`（collected_at 2026-12-26T00:13:20Z，API 一手 + attempt 页 rank/percentile）。

| 旧表（过期项） | 实查（2026-12-26） | 处置 |
|---|---|---|
| Sprint 2.2938 第4 (wr8xtnd9wruj) | **#1 2.1651** h777dr76ypoo（12-19，24/24，worst 2.2148；99% of 103，#1 of 12）；旧回执现 36% of 103 | 改写为 #1 + 三个数分列（提交时/现百分位/记录） |
| Saucer 65.3576 曾第1现第2 | **#1 65.8626** d3d1t889953h（12-08，92% of 25，#1 of 6）；旧回执 65.3576 现 84% | 改写为 #1 + **口径 caveat**（best-12-of-24 截尾、worst 16.92 rpm ≠ 均值最优） |
| Wheel 5.2483 第5 | 记录 4.5317 @quacker-yyc（12-03，13 attempts/#1 of 5）；我回执 j923hn213ltn 5.2483 现 15%；12-25 榜面 5.08 #3 权威回执 **UNKNOWN**（未入 KB + 无 attempt id） | 改写记录持有者 + 注明我回执现状 + 训练线六轴关闭决定 |
| Hurdles、Turntable「不在当前赛事列表」 | **都在列表里**（API 可取）；**Hurdles #1 是我们**（h8fglh80dclq，2.0289 s，11-27，5 attempts 80%，#1 of 3）；Turntable 记录 12.7805 @emillio | 拆成两行，更正「不在列表」误记 |
| 对抗赛六项 | 仍无 record 字段（duel 类），补 attempt/玩家数（Sumo 90/11、Raft 21/7、Cliff 22/4、Egg 12/4、Seesaw 7/3、Mama's 13/4） | 保留 UNKNOWN + 数字 |

**F3（MED，R3）**：旧表 Hurdles/Turntable 行「不在当前赛事列表」与实查矛盾（K10/K14 文档都在）——**Hurdles 还是我们持榜 #1**。已改。
**F4（MED，R3）**：Saucer 65.86 的 record 带 worst 16.92 rpm（截尾指标）；已按 skill §4 把 caveat 写进单元格。
**F1（HIGH，R2 预登记）**：Sprint #1 回执 h777dr76ypoo 全 KB 无注册；wheel 5.08 回执无 attempt id 无注册。已写进表内决定列，交由修复单。

验证：改后 validate.py 0/0；refresh_refs --dry 无 PLAN.md 漂移（PLAN.md 未被 KG record pin）。

## R1 更正（重要，实测推翻我的初判）

**初判「refresh_refs --dry 0 漂移」是错的** — 我当时把输出 tail 截断后 grep 了不存在的关键字。复测原文：
`verified/updated: 1   unchanged: 308   missing: 12   notes rewritten: 0`。
- **1 条漂移**：`ART:chain:spend` → `duck-rl/budget-ledger.jsonl` 声称 sha256 `f9f8ddd156eb…` 实算 `ab00304cc6a9…`（文件被后续 agent 改过：`git status` 显示该文件 M）。verification 仍标 VERIFIED = 过期 pin。
- **12 条 missing**：全部 `.work/...` 路径（`.work/` 目录不存在）。`.work` 是 agent 临时工作目录，文件未入库 → 12 个 EvidenceArtifact 指向不存在的文件，verification 状态不再可信（ART:omp_st_t0/s2/s2c 的 8_71/8_39/0_7 门槛文件 + ART:rate:interference + ART:select:pick）。

→ 新增发现 **F5（MED，R1 更正）**：refresh_refs 的 missing 清单=12+updated=1 长期处红未被修（validate.py 不检查 missing；只有 refresh_refs 报）。**F6（LOW-MED）**：R1 初读误判流程缺陷（读输出必须读 summary 行，不能凭 grep 关键字）。

## R5 对抗红蓝（变异台）— PASS with 3 vacuity findings

工具：`r5_mutate.py`（沙箱复制 kb+scripts，git init 基线，注入变异后跑 validate + refresh_refs --dry，
与无变异基线对比 delta）。Baseline：validate rc=0 / upd 1 / miss 12。仓库自带 `scripts/kb/test_gates.py` 11/11 PASS（交叉验证）。

| 变异 | 结果 | 判读 |
|---|---|---|
| M1 source_ref 路径改不存在 | validate WARN 1 (missing path)，miss 12→13 | 抓（WARN 非 ERROR） |
| M2 source_ref sha 改错 | refresh upd 1→2 | 抓（pin 漂移） |
| M4 rank1 attempt 无 SUPPORTS | validate WARN「champion attempt not linked」 | 抓（WARN） |
| M7 重复 id | validate rc=1 ERROR duplicate id | 抓 |
| M8 EvidenceArtifact sha 错（正控） | refresh upd 1→2 | 抓 ✓ 台子不空转 |
| **M3 Claim 无证据/无 SUPPORTS**（真实 sha） | validate rc=0，无 WARN，upd 不变 | **caught=False** — 如果 Claim 给了 source_ref 即使 sha 真、无任何 SUPPORTS 边也放行 |
| **M5 rank1 attempt + 编造 Claim + 假 SUPPORTS 边** | validate rc=0 无 WARN | **caught=False** — 伪造回执 + 假支持边可过全部门禁（无在线回执核验，文档层不校验 attempt_id 真实性） |
| **M6 README 计数改 999** | validate rc=0 | **caught=False** — 计数陈述无人查 |

**R5-α（MED）**：Claim 孤立支持边（无 SUPPORTS 边且无证据 id）不被拦 — validate 的 rule 覆盖是「有证据但证据 id 不存在」而非「无支持」。
**R5-β（HIGH）**：编造一条 rank-1 CompetitionAttempt + 一条编造 Claim + 一条 SUPPORTS 边 → 全门禁放行。KB 的自证层无 attempt_id 真实性核验（合理——离线不能联网），但也没有「champion attempt 必须有 attempt_id + 可定位 receipt 文档」的 schema/规则；且 `ATT:sprint` 等 4 条旧记录连 attempt_id 都没有（见 R2）。**任何文档/门禁都无法区分真回执与假回执。**
**R5-γ（LOW）**：README 计数谎言无门禁（validate 不读 README）。

**R2 机械面（主代理亲测）**：已注册 21 条 CompetitionAttempt 中只有 2 条有 attempt_id（po1f7ho7z8i4 steps、x7e9ktpbcgk2 steps）；官方 6 个实查回执（rptnzds81vr8、wr8xtnd9wruj、h777dr76ypoo、ibsyzm3swq0w、d3d1t889953h、j923hn213ltn）**0 个注册**。4 条核心记录（ATT:steps/sprint/saucer/hurdles）无 attempt_id、无 source_refs、值过期（ATT:sprint score 2.4 vs 官方 2.2938/2.1651；ATT:saucer 55.699 vs 65.86）。

## R2 回执-工件对账（主代理亲测；reviewer 席位超时未产出 — 见「过程注记」）— PASS with HIGH findings

实测（python 批量 + live-facts.json + API 抽验）：

| 检查 | 结果 |
|---|---|
| 已注册 CompetitionAttempt | 21 条；**只有 2 条带 attempt_id**（po1f7ho7z8i4 5.2339 steps、x7e9ktpbcgk2 4.6674 steps），API 实值均相符 ✓ |
| 官方实查 6 个我的回执 vs KG | **0/6 注册**：rptnzds81vr8（steps #1 4.0831）、wr8xtnd9wruj（sprint 2.2938）、h777dr76ypoo（sprint #1 2.1651）、ibsyzm3swq0w（saucer 65.3576）、d3d1t889953h（saucer #1 65.8626）、j923hn213ltn（wheel 5.2483）都不在 CompetitionAttempt 里 |
| 文档引用 attempt id vs KG | 17 个被文档引用的 id，仅 3 个在 KG 全文出现（ibsyzm3swq0w / j923hn213ltn 只作散文提及而非 ATT 实体；po1f7ho7z8i4、x7e9ktpbcgk2 是 ATT）；**cited-not-registered = 14**（含两个 #1：h777dr76ypoo、h8fglh80dclq） |
| 核心 4 条 ATT 记录 | ATT:steps/sprint/saucer/hurdles：无 attempt_id、无 source_refs、值过期（sprint 2.4 vs 2.1651；saucer 55.699 vs 65.86；steps 5.7 vs 4.0831） |
| Sprint #1 回执债 | **h777dr76ypoo / 2.1651 / 12-19 全 KB 零出现**（grep kb/ duck-rl/kb/ r29-31: 0 hit）— 12-19 的榜首提交没有任何 KB 记录；wheel 5.085 亦同（mv_d1c7ce1fb098 全仓 0 hit） |
| 门禁盲区 | validate.py 的 rank==1→SUPPORTS 规则只对已注册 ATT 生效；未注册回执永不触发（R5-β 同源） |

**F1（HIGH）**：榜首回执未入 KB — Sprint #1（h777dr76ypoo，2.1651，12-19）与 Saucer #1（d3d1t889953h，65.8626，12-08）与 Hurdles #1（h8fglh80dclq）均无 CompetitionAttempt 注册；Sprint #1 全 KB 无任何提及。
**F7（MED）**：4 条核心 ATT（steps/sprint/saucer/hurdles）无 attempt_id、无 source_refs、值过期。
**F8（MED）**：14 个被文档引用的 attempt id 未注册进 KG（文档有、KB 缺）。

## R4 内部一致性（主代理亲测）— PASS with LOW findings

| 检查 | 结果 |
|---|---|
| 计数陈述 | README 470/390 = validate 实测 470/390 ✓（唯一计数陈述处一致） |
| K 引用 vs 磁盘 | 文档引用的 K 编号全部在磁盘存在（0 缺）✓；K27-29/42 从未被引用（编号跳过 → 与 R1-F2 一致，无引用债） |
| md 交叉引用 | 5 条 `...md` 链接未命中本地文件 — 全部是 URL（https://duckbench.app/guide.md 等，正则误捕）→ 无本地死链 ✓ |
| 种子池 owner | 8-39 多文档共用（K33b/K34/K35/K41 等）— 符合「同池多臂对照」用法；无冲突声明 |
| digest pin 抽 10 | 10/10 一致 ✓（refresh_refs 的 1 条漂移是 budget-ledger，见 F5） |
| KG 关系 | validate 0 warning；query.py open/exclusions 正常；SUPPORTS 145 / REFUTES 10 合理分布 ✓ |

**F9（LOW）**：无实质发现（R4 干净）。文档 URL 链接正则误报为过程噪声，已排除。

## 过程注记（诚实）
- 首轮派出的 sdd-reviewer ×2（R2/R4）15 分钟未产出（1-3 req，本地模型座位慢），后改派 6 个 sonic 微切片同样 8 分钟无结果 → **全部 agent 席位不可用**。主代理批量 python 自测完成 R2/R4 全部检查。席位失败不改变检查内容，只改变执行者。
- R1 的 refresh_refs 初读误判已更正（F6）。
- 终末复验：validate.py 0/0；refresh_refs summary 仍为 upd=1 miss=12（F5 未修，属修复单）。

## 汇总发现（修复单）
| ID | 严重度 | 发现 | 建议修法 |
|---|---|---|---|
| F1 | HIGH | 3 个 #1 回执未入 KB（h777dr76ypoo / d3d1t889953h / h8fglh80dclq）；Sprint #1 全 KB 无提及 | 按 reconciliation skill §3+§7 写 KNN 回执文档 + 3 个 CompetitionAttempt（带 attempt_id + SUPPORTS 边）+ LB 快照；refresh_refs; 重锚 closeout |
| F5 | MED | refresh_refs：1 条过期 pin（ART:chain:spend budget-ledger，已改+未重锚）+ 12 条 missing（.work/ 路径文件不在库） | 重算 budget-ledger sha 并重锚该 ART；12 条 .work 引用标 UNVERIFIED 或改指已入库文件 |
| F7 | MED | 4 条核心 ATT 无 attempt_id / 无 source_refs / 值过期（sprint 2.4→2.1651 等） | 补 attempt_id 或标注历史值；补 source_refs |
| F8 | MED | 14 个文档引用 attempt id 未注册（含 #1） | 随 F1 一并注册或标为 prose-mention |
| F3 | MED | PLAN.md Hurdles/Turntable 行「不在赛事列表」错误（Hurdles 还是我们 #1） | 已改（R3） |
| F4 | MED | Saucer record worst=16.92 rpm（截尾指标 caveat） | 已写进 PLAN.md（R3） |
| R5-β | HIGH | 门禁无法区分真/假回执（编造 rank-1 ATT + Claim + SUPPORTS 全过） | 离线门只能加 schema 规则：rank==1 ATT 必须有 attempt_id + 至少一条 source_ref 指向含该 id 的回执文档 |
| R5-α | MED | 无支持边的 Claim 不拦（validate 只查证据 id 存在性） | 加 rule：Claim 无 SUPPORTS 入边→warn/error |
| R5-γ | LOW | README 计数谎言无门禁 | 加 closeout 计数断言 |
| F2 | LOW | K27-29/42 编号跳过无说明 | README 索引加说明 |

## 修复单执行（2026-12-26，owner 指令「四条按这个顺序一次性做完」）

按 ②→①→③→④：

- **② 门禁加固**：`scripts/kb/validate.py` 新增 R5-β 规则 — rank-1 `CompetitionAttempt` 必须带
  `data.attempt_id`，且该 id 必须出现在某条 `source_ref` 文件里（否则 ERROR）。`scripts/kb/test_gates.py`
  增 2 条变异用例（缺 attempt_id / 编造 attempt_id）→ **13/13 PASS**。R5-β 由「编造可过门」变为「编造被拦」。
- **F1/F7 回执修复**：新建 `kb/K56-official-receipts-2026-12-26.md`（9 条回执表）；修 4 条核心 ATT
  （steps→v1bp96ckz5uw、hurdles→h8fglh80dclq、sprint→g9zdgr5oxnii、saucer→uc7jcpq9fdlx，带官方值/url/worst）；
  新增 6 条 ATT（sprint:h777dr76ypoo 2.1651 #1、saucer:d3d1t889953h 65.8626 #1、steps:rptnzds81vr8 4.0831 #1、
  sprint:wr8xtnd9wruj 2.2938、wheel:j923hn213ltn 5.2483、saucer:ibsyzm3swq0w 65.3576）+ 3 条 Claim（对应新 #1）+
  4 条 SUPPORTS 边。wheel 5.08 权威回执 id 记 UNKNOWN（不猜）。
- **① freshness（F5）**：`scripts/kb/freshness_check.py`（ANF 审计语义移植，零 LLM）：ok-as-of 278 /
  source-drift 0 / missing-source 0 / contradicted-unresolved 0 / archived-unavailable 12 / unknown-freshness 189。
  refresh_refs 实跑重锚：verified/updated **1→0**；12 条 `.work/` 历史件标 `historical_unavailable=true`+
  `archived_note`（verification 仍 UNVERIFIED，不伪造哈希）。`FALSIFIED/REFUTED` 的已裁决矛盾不再标 unresolved。
- **③ 回执信封**：全部 ATT 补 `protocol_version=duckbench-ranked-api/1` + `url`；无 attempt_id 的历史 ATT 标
  `receipt_id_status=UNKNOWN`；x7e9ktpbcgk2 补 attempt_id+score。
- **④ 碎片预筛**：`scripts/kb/fragmentation_prefilter.py`（TF-IDF 标题/heading 重叠，lexical 预筛仅候选，
  `requires_human_review: true`，不自动合并）→ `kb/generated/fragmentation_candidates.json`
  （threshold 0.25 得 9 对；default 0.35 得 1 对 K47<->K48）。**仅供你审阅，未合并任何文档。**
- README：479 实体 / 394 关系 + K56 索引行 + 两个新脚本说明。
- 终验：validate 479/394 **0 errors 0 warnings**；refresh_refs --dry upd=0（missing=12 为已标 archived-unavailable 的历史件，
  非漂移）；build.py 重建 graph.sqlite（479/394）；test_gates 13/13 PASS；freshness 见上。
