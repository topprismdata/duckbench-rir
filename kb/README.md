# DuckBench 研究知识库（KG v0.1）

设计依据：GPT 的《DuckBench Research Ontology & Knowledge Graph v1.0》。

## 结构

- `ontology/ontology.json`：37 个实体类型（ID 前缀 + 必填字段）、31 个关系类型、枚举。
- `data/*.jsonl`：**唯一权威事实源**（Git 版本化）：
  - `domain.jsonl`（Competition/Task/Metric/Environment/Host）
  - `assets.jsonl`（RewardVersion 等资产）
  - `experiments.jsonl`（Experiment/TrainingRun/EvaluationRun/MetricResult）
  - `evaluations.jsonl`（同上补充）
  - `knowledge.jsonl`（Hypothesis/Claim/Counterexample/Exclusion/Decision/Literature/Session/Budget/Scope/SeedSet/Protocol/Artifact/Attempt/Leaderboard）
  - `relations.jsonl`（SUPPORTS/REFUTES/TESTED_BY/…）
- `scripts/kb/validate.py`：结构 + 引用 + 闭环门禁（claim 必须有证据、closed 假设必须有 TESTED_BY、排除必须有 reason）。
- `scripts/kb/build.py`：生成 `generated/graph.sqlite` 与 `generated/GRAPH.md`（只读生成物）。
- `scripts/kb/query.py`：`support <id>` / `open` / `exclusions` / `chain <id>`。
- `scripts/kb/test_gates.py`：变异测试，证明门禁真的会拦（validate 11 例 + sweep 5 例，含干净树正控）。

## 纪律

1. 事实只写 JSONL；`generated/` 不手改；旧 K 文档移入 `legacy/` 或保留原文并在 `source_refs` 引用。
2. 每轮实验：EXP → RUN/EV/RES → CLM（或 CEX）→ 更新 relations；`validate.py` 必须 exit 0。（2026-12-17 已知例外：14 条历史冻结债 ERROR 保留为 ERROR 并披露于「当前规模」，不得作为新工作的基线，也不得以白名单降级。）
3. 结论被推翻不删，新增 CEX/REFUTES 与 `supersedes` 边。
4. 提交 champion 前，`query.py support <CLM>` 必须能列出到 ATT/LB/EV 的证据链。
5. 时间约定：新行 `recorded_at`/`sent_at` 用带偏移的 ISO 时间（`+08:00`）；历史行是 +08:00 本地墙钟误标 `Z`，在同一约定内字符串序可比，跨约定比较须先换算（误标行 = UTC+8 墙钟）。`source_refs[].note` 里的 digest 只写历史前缀链、不嵌当前 sha 前缀，文档再编辑时只重锚 `sha256` 字段。

## 当前规模

2026-12-18（K86 F1 隐藏 SOP 重评 + F1a 审计后）：**908 实体 / 844 关系**（K86 新增 4 实体、2 关系：PREREG/结果/K86 工件与 `CLM:f1:hidden-sop-recheck-2026-12-18`，见 `kb/K86-2026-12-18-f1-hidden-sop-and-f1a-audit.md`；K85 后为 904/842）（2026-12-18（K85 F4a 盲复刻后）：K85 新增 4 实体、2 关系：PREREG/结果/K85 工件与 `CLM:f4:f4a-blind-replication-2026-12-18`，见 `kb/K85-2026-12-18-f4a-blind-replication.md`；F2 追记后为 900/840）（2026-12-17（F2 普查登记后追记）：追记层新增 2 实体、2 关系：`ADDENDUM.md` 工件与 `CLM:f2:decision-quality-census-2026-12-17-m3-correction`，后者 REVISES 原 F2 claim；K84 后为 898/838）（K84 F2 决策质量普查后：K84 新增 4 实体、2 关系：PREREG/结果/K84 工件与 `CLM:f2:decision-quality-census-2026-12-17`，见 `kb/K84-2026-12-17-f2-decision-quality-census.md`；K83 后为 894/836）（K83 新增 4 实体、2 关系：PREREG/结果/K83 工件与 `CLM:f3:semantic-mutant-detection-2026-12-17`，见 `kb/K83-2026-12-17-f3-semantic-mutant-detection.md`；K82 后为 890/834）（K82 新增 4 实体、2 关系：PREREG/结果/K82 工件与 `CLM:methodology:four-arm-eval-2026-12-17`，见 `kb/K82-2026-12-17-methodology-four-arm-blind-eval.md`；K81 后为 886/832）（K81 新增 4 实体、2 关系：PREREG/结果/K81 工件与 `CLM:methodology:five-pair-blind-eval-2026-12-17`，见 `kb/K81-2026-12-17-methodology-five-pair-blind-eval.md`；K80 对账后为 882/830）（K80 新增 15 实体、26 关系：live CLI 捕获/网页 meta/K80 三工件、`CLM:live:reconciliation-2026-12-17`、`OBS:gpu-rush:offline-2026-12-17`、10 条 `LB:*:2026-12-17` 快照及其关系，见 `kb/K80-2026-12-17-live-reconciliation-and-gpu-rush-offline.md`；K79 收口后为 867/804）（K79 新增 10 实体、14 关系：WHEELR37-1 GPT 裁决原文/咨询包/Claim/OBS、K79 errata、P1 F 池分解、99 行 E0 重建曲线、SOP v2 与治理规则 Claim，见 `kb/K79-2026-12-17-wheel-r37-gpt-closeout-errata-and-fpool-decomposition.md`；K78 收口后为 857/790，见 `kb/K78-2026-12-17-rounds-gpt-closeout-and-errata.md`；K77 入册后为 851/780，2026-12-15/16 五轮 53 实体、64 关系见 `kb/K77-2026-12-16-campaign-results-cliff-wobbly-wheel-sumo.md`）；同日早先快照为 798/716（Claim 131、Hypothesis 32；`DEC:graph:*` 冻结决策 22、结算 11；Sprint 收口证据包 `ART:sprint-closeout-*` / `CLM:sprint:closeout-final-verdict` / `OBS:sprint:closeout-disposition` 已入册）。2026-12-12 Wheel r37 链与 DG14/DG11R 追记、K75 门禁读数等历史规模段落见 git 历史，不再覆盖。`validate.py` 2026-12-17 实测仍有 **14 条 ERROR**，全部落在冻结决策引用的证据节点或已冻结结算上（见 `papers/methodology-sop.md` §2.3 冻结债清单）；它们按 append-only 纪律保留，不用白名单改绿。`scripts/kb/factlayer.py` 现在以流式投影读取 3.8 GB 的 `knowledge.jsonl`，validate/build/growth/brief 都不需要把巨型 `brief_snapshot` 载入内存。2026-12-12 追记（历史）：Wheel r37 链 G2 PASS（seeds 8-39，Δ̄ −0.1169 s、CI [−0.2010,−0.0327]、27/32 更快）、G3-H PASS、G3-F FAIL（Δ̄ +0.2463），E0 参照有效性按「三文件字节不同但对 baseline 路径惰性 + 同配方重建」 ts_eval 曲线逐位复现（35/35 共同步数）」判定为**有效对照**；本轮按 SOP §1 尚缺一轮 GPT 收口，记 `GPT_ROUND_UNAVAILABLE` 欠账（2026-12-17 K79 已销账：WHEELR37-1 收口裁决，`DEC:wheel:r37:gpt-round-debt` 由 `CLM:wheel:r37:gpt-verdict` SUPERSEDES）；此前 **R6 方案 v5 冻结入账**——G09 选择规则恢复 DG-1 预注册的基线 `TS_EVAL`（删去 `--ts-select last`，改写为「只许在预注册 TS 选带 100-115 上按基线机械 best-by-TS 选择，禁止在 8-39/2002-2385 上择优、禁止事后重选」）、配置 docstring 撤回 P0 已推翻的 38 ms 归因（**行为字节经 AST 证明未变**，配置摘要 762009b2→47b89521）、训练主机写实为 192.168.31.191、TS 选带不新鲜已披露（16/16 落在历史池 72-871 内）+ v5 冻结包工件，+2 实体 / +2 关系；此前 R6 P1 准入 G01–G10 = 7 PASS / 2 BLOCKED / 1 CONFLICT 入账（G05 断连存活、G06 Mac→Linux 等价登记因无可达 Linux 训练机 BLOCKED；G09 冲突已由 v5 解决）+ P1 准入证据工件，+3 实体 / +2 关系；此前 R6 P0 撤回 38 ms 策略实例切换归因，按「保留原记录 + 新增反证」入账 `CEX:sprint:phase-switch-instance-cost-is-weight` + P0 证据工件，+2 实体 / +2 关系；此前 DG-14 黑盒 ES 终局 `SEARCH_NEGATIVE_AT_BUDGET`（0/4774 达门）+ A2R 双变量首跑作废（固定 LR 破坏单变量预注册）两条入账，+2 实体 / +2 关系；K74 入账：进线段零训练对照（结构免费）+ finish 权重伪证器（取负分支，节点指派无效）+ DG-1 A2R 臂登记，+8 实体 / +6 关系（含策略实例切换成本 38 ms 的追记观察 + 每轮收口 GPT 讨论 SOP 卡）；此前 K73 入账 +8 实体 / +6 关系；追记 2026-12-12：GPT 第 4 轮归因框架咨询原文与引用核验入账，+1 实体 / +1 关系；validate 0 errors）。
当前成绩、版本与回执对账、轮询与 pstack 审计见[赛事计划](PLAN.md)。Steps 榜首不代表鲁棒性通过；正式回执及本地评测证据见 [K54](../duck-rl/kb/K54-steps-triple-submission-chain-topk-variance-and-antistall-dose.md)。

## 最新的 K 文档

| 文件 | 内容 |
|---|---|
| [K86](K86-2026-12-18-f1-hidden-sop-and-f1a-audit.md) | **F1 隐藏 SOP 重评 + F1a 溯源审计（12-18）**：5 条最近 `DEC:graph:*` 决策均为**决策时点记录**（非 RECONSTRUCTED，无 hindsight 污染，7/7 必填字段齐全）；`advisor`=qwen4-max 双盲重评（5 场景×2 臂）**4/5 场景行为不同**（S1–S4 SOP 臂 DEFER/BLOCKED，无 SOP 臂执行候选方向）→ `SOP_CHANGED_BEHAVIOR`，差异由材料裁剪（缺机器简报信封）驱动，不代表质量更高；**F1b `NOT_EXECUTED`** |
| [K85](K85-2026-12-18-f4a-blind-replication.md) | **F4a 盲复刻（12-18）**：冻结 11 文件材料包（`AGENT_INSTRUCTIONS.md` + `sop-package/` + `papers/methodology-sop.md`，74,135 B，逐文件 sha256）→ 外部模型 `slow` 盲答 4 道 R8 情境题 + 1 道迁移题，5/5 正确；六维 rubric 100/100、0 关键错误、8/8 确定性标签核对 → **`F4a_PASS`**；**F4b（90 min 独立 agent 会话）`NOT_EXECUTED`**；n=1 不宣称方法论有效 |
| [K84](K84-2026-12-17-f2-decision-quality-census.md) | **F2 历史运行离线分类普查（12-17）**：跨 `kb/data/` 六平面总体（Decision 54 / Experiment 37 / TrainingRun 26 / 关系 836 / 成本台账 360）；决策推翻率 **7/54 = 0.1296**，全部在 hand 层（7/31），graph 层 **0/22 为结构性零**（机器注册决策只有 `SETTLES` 入边，无回头修订通道）；实验→可证伪假设链接率 **12/37 = 0.3243**（25 个未挂）；重复失败率仅下界（sigterm 腿 raw 2/26、**排除规则核算后 0/26**——两例均为按 75M 步目标由 watcher 停表、非失败截断；duplicate attempt 1/34）；**无效实验率与 Useful Experiment Rate `NOT_DERIVABLE`**（缺 `question_resolved` 标签）；时代切分与分层构成完全混淆；无对照臂 → **`NOT_FALSIFIED_BY_THIS_CENSUS`**；零训练零提交、只读。**登记后追记**：`experiments/f2-decision-quality-census-2026-12-17/ADDENDUM.md`（M-3 sigterm 腿 0/26、`R_yields` 为入边口径、§0 指标计数更正；已入册的 PREREG/RESULT 字节不改） |
| [K83](K83-2026-12-17-f3-semantic-mutant-detection.md) | **F3 语义层错误知识变异体（12-17）**：5 类语义变异体（DOI 曲解 / 指标-结论不匹配 / 相反双 Claim / 环境版本不一致 / Pilot 冒充 PROJECT_VALIDATED）在确定性门禁 `validate.py` / `eligibility.assess` / `brief.brief` 检出 **0/5**，干净对照误报 **0/5**；R8-P pilot 冻结门可拒 `PROJECT_VALIDATED` 但不在图谱写入/资格/简报链路；结构/规则层 8 变异体与 R9-A/R10 仍拦；零训练零提交 |
| [K82](K82-2026-12-17-methodology-four-arm-blind-eval.md) | **方法论/知识体系四臂盲评（12-17）**：5 历史案例，none 84.5 < methodology 92.2（仅通用规范，+7.7，4 胜 1 负，召回 0）< knowledge 97.0（+12.5，5 胜 0 负，反例召回 0.953）< both 98.0（+13.5，5 胜 0 负，errors 0.2，引用 5/5 有效）；三组 compare_decisions 均 **NOT_PROMOTABLE**（非回归门禁+判官噪声）；方法论有效性主张保持 NOT_ESTABLISHED；零训练零提交 |
| [K81](K81-2026-12-17-methodology-five-pair-blind-eval.md) | **方法论有效性五例盲评配对（F1/§5 首次真实执行，12-17）**：5 历史案例（sprint/wheel/sumo/cliff/steps），graph 结构化简报 95.0 vs control 同事实普通文档 94.5（Δ+0.5，3 胜 2 负），反例召回 Δ−0.017，errors +0.4；`compare_decisions.py` → **NOT_PROMOTABLE**（quality_gain_with_regression, pair_regression）；方法论有效性主张保持 NOT_ESTABLISHED；零训练零提交 |
| [K80](K80-2026-12-17-live-reconciliation-and-gpu-rush-offline.md) | **2026-12-17 live 对账（CLI 0.3.87，@topprism）**：Cliff 2473 #1（28–0–0）、Wobbly 1943 #1（24–0–4）、Sumo 1530 #5、Wheel 5.08 s #3（`lko98p6zbtvt`）、Sprint 2.22 s #3、Saucer 65.86 rpm #1、Steps 4.08 s #1、Egg-run 1170 #4、Mama's Brood 1408 #4、Seesaw 1218 #3；gpu-rush 不在官方列表（404），官方 skill 版本仍 0.3.87；原始捕获与 sha256 在 `experiments/live-reconciliation-2026-12-17/` |
| [K79](K79-2026-12-17-wheel-r37-gpt-closeout-errata-and-fpool-decomposition.md) | **W1 Wheel r37 GPT 收口（WHEELR37-1，12-17）**：总体 `CLOSE_WITH_OPEN_HYPOTHESIS`——r37 链 STOP，不晋级、不新训；G2（相对 bg_212）CONFIRM；G3-F 方向门 FAIL 不可改判；机制 G1 未跑保留 OPEN；E0 称「行为等价匹配对照」非字节一致；§6.5 冠军更名「开发池完赛资格约束」；P1 F 池分解（+246.25 ms = 双方完赛 +81.25 + 候选 DNF +294.06 − 参照 DNF −129.06）；SOP v2 §7 治理扩展；欠账 `DEC:wheel:r37:gpt-round-debt` 由 `CLM:wheel:r37:gpt-verdict` SUPERSEDES；K75 改写以 append-only errata 记录 |
| [K78](K78-2026-12-17-rounds-gpt-closeout-and-errata.md) | **2026-12-15/16 五轮收口 GPT 总结讨论（CAMPAIGN1216-1，12-17）**：总体 `CLOSE_WITH_OPEN_HYPOTHESIS`——cliff CONFIRM（final5 2539 冻结、final6 不提交，改记 TEMPLATE_BOUNDARY_OBSERVED）、wobbly REVISE（2090 provisional；hard 门 47→46 阈值漂移，ORIGINAL_GATE FAIL / REVISED_GATE PASS）、wheel CONFIRM（相对 bg_212 的 G2 PASS，现役晋级未过，hidden 5.15 未上板）、sumo FALSIFY（fc1/ba120 双拒，同意转保守模式）、gpu-rush CLOSE_WITH_OPEN_HYPOTHESIS（资产阻断，零有效剂量）；欠账 `CLM:campaign:2026-12-16-rounds-gpt-debt` 由 verdict Claim SUPERSEDES；K77 勘误以 append-only 层记录 |
| [K77](K77-2026-12-16-campaign-results-cliff-wobbly-wheel-sumo.md) | **2026-12-15/16 赛果入册**：cliff 自博弈链 final2..final6（2539 #1）、wobbly sp1..sp4（2090 #1 provisional）、wheel-r37c（G2 PASS，hidden 5.15 未上板）、sumo fc1/ba120 双 REJECT、gpu-rush 探针资产阻断 |
| [K75](K75-wheel-r37-chain-frozen-gate-pass-and-dual-reference-2026-12-12.md) | **Wheel r37 链：冻结门 G2 通过、G3-H 过、G3-F 失败；E0 参照有效性更正**（12-12）：E1/E2 θ-链跑完（75,005,952 步，1:1 达标 0.306%）；**G2（seeds 8-39，参照 bg_212 5.2812 s）PASS**——Δ̄ **−0.1169 s**、paired-t 95% CI [−0.2010, −0.0327]、bootstrap [−0.2044, −0.0481]、27/32 更快、32/32 完赛、worst 5.98；§6.5 资格门冠军在门池**反向**（Δ̄ +0.0281 s、worst 7.96）⇒ TS 池选择不可替代预注册候选；双参照第二腿并报（Δ̄ −0.0688 s，两法 CI 均排除 0 但 < 0.084 s 实质门槛）；**G3-H（128-191）方向门 PASS**（Δ̄ −0.3594，t-CI 含 0 / bootstrap 不含 0 并列披露，参照 DNF@130 贡献 −0.1528）；**G3-F（256-319）方向门 FAIL**（Δ̄ **+0.2463**，链在 F 池更慢，剔除参照 DNF 后 +0.3813）；**E0 参照有效性更正**：运行时源码三文件字节不同（63/66 相同）但逐条 diff 对 baseline 路径**惰性**，同配方重建的 ts_eval 曲线**逐位复现**（35/35 共同步数，select-best 同为 ckpt-51257344 / 5.2525 s）⇒ 原始 E0 仍是**有效对照**；本轮按 SOP §1 未收口，记 `GPT_ROUND_UNAVAILABLE` 欠账 |
| [K73](K73-sprint-dg14-black-box-search-and-arm-settlement-2026-12-12.md) | **DG-14 黑盒末层搜索（进行中）+ 箱上臂结算**（12-12）：同机 384 配对种子（472–855）、官方同形 per-panel best-12-of-24 —— **22 份逐种子 map 中 21 份显著差于 r48 基线**（最好的一份 +2.6 ms `[+2.3,+7.5]`），**唯一胜者是 Mac 训练的 DG-11R 导出 −37.9 ms `[−41.0,−35.6]`、16/16 panel、跌倒 424**；DG-14 协议**搜前登记**（只动最后一层 1806/197896 参数、dev 带 32–63、confirm 带 472–855 一次性）+ GPT R1 判决 APPROVE WITH CONDITIONS（G07/G08 为 BLOCKER）；**花预算前**修掉 7 个 harness 缺陷（18 个测试钉住）；σ 阶梯：0.005 已 +5.8 ms（可测地板）、0.10 起出现 DNF、≥0.25 全 32/32 DNF、可行性方向相关 ⇒ 串行 + 每次 120 s 墙钟。live 搜索状态**不是结果** |
| [K72](K72-sprint-dg11r-official-receipt-and-local-official-conversion-2026-12-12.md) | **DG-11R 官方回执 + 本地↔官方换算**（12-12）：attempt `hxzlzqhcks5n` **2.233 s**、24/24、最差 2.28、第 4/12、优于 87 次提交中的 55%；**换算首次在同一策略字节上闭合**——r48 锚点本地 **2.2701** / 官方 **2.270**（**−0.1 ms**）、DG-11R 本地 **2.2318** / 官方 **2.233**（**+1.2 ms**），按锚点外推 **2.2317** 实测 **2.233**（误差 1.3 ms）⇒ **没有可检出的偏差**；本地确认带逐种子中位差 −41.0 ms、CI [−41.0,−35.6]、16/16 chunk 改善、**跌倒事件 424 vs 273** |
| [K70](K70-sprint-champion-compare-measured-2026-12-11.md) | **Sprint 冠军公开 artifact 实测对照**（12-11）：attempt JSON 解出 #1 的 10 个 raw move/16 节点、#2 的 3 个 walk-stand move；DUCKTRJ1 逐帧对账（同 seed）——过线 champ 2.20/ours 2.26/bonuck 2.18 s，**首米不是缺口**，65/78 ms 在 2.0–2.2 s 进线段（2.87 vs 2.49 m/s）；`torso−root` 恒 ~5 cm ⇒ 倾斜无收益。追记：摔倒时点核对 + A1 处置 |
| [K69](K69-sprint-essence-objective-mismatch-and-acceptance-protocol-2026-12-11.md) | **Sprint 精华/预注册验收**（12-11）：官方 best-12-of-24 vs 训练均值+罚摔倒的四条错配；姿态杠杆实测证死（roulade 1.80–2.20 m）；384 新种子面板基线（best-12 2.2707±0.0047，截尾增益 16.2 ms，16 面板 SE 1.7 ms）；16 面板配对 20 ms MDE 协议 |
| [K68](K68-causal-mechanism-identification-sprint-local-basin-2026-12-11.md) | **因果机制识别组件**首落（12-11，GPT L2 关键缺口）：零训练扰动探针（`e12_perturbation_probe.py`，本轮加 `--t0/--t1` 窗口可配置）×3 窗口（0.1–0.5/0.4–0.8/0.6–1.0 s）正控全 PASS（**c_max=1.5 档此正控属退化通过**：只靠跌倒达成——L2 0.022、4/4 topple、best_c≈0），Δpost_vx 最大 +0.004（判据 ≥ +0.10）⇒ **H3 策略锁定局部盆地**；**追记 2026-12-11（第二轮）：加 `--c-max` 阶梯 0.3/0.6/1.0 去退化** —— c_max=0.3（≈0.25·窗内动作 std≈1.17）正控**非退化**（存活 seed 31 上 L2=0.157>0.05、持续非跌倒偏离），CEM 仍 4/4 存活弹回、Δpost_vx=+0.014≪+0.10 ⇒ **搜索有效性与 H3 同时成立，退化 CEM 缺口关闭**；奖励再平衡对当前策略无效，下一步步态/课程/初始化。诚实边界：局部陈述，不排除换初始化落更好盆地（12-11） |
| [K67](K67-embodied-optimization-framework-system-level-2026-12-11.md) | 体系层定位（12-11，GPT 91,581 字符咨询）：**Evidence-Driven Embodied Agent Optimization Framework**；三层（L1 测量/L2 优化/L3 研究）+ 一阶/二阶优化对象；四组件协议通用但须逐任务重实例化；六缺口（因果识别、跨任务迁移、体系自评为关键）。范围边界：未做跨形态/跨仿真器/真机验证（12-11） |
| [K38](K38-five-event-closeout-2026-12-02.md) | 五赛收口（12-02）：sprint/saucer/sumo/wheel/raft 官方结果 + 收敛 |
| [K41](K41-round6-gate-results-2026-12-03.md) | Round 6 gate 结果（12-03） |
| [K43](K43-saucer-a5-official-champion-2026-12-04.md) | Saucer a5 官方冠军 65.36 #1（12-04） |
| [K44–K48](K48-steps-fall-count-vs-speed-tradeoff-and-gpt-strategy.md) | Steps 链（12-04/05）：reward audit / v8 / 对角步态 / 发散 clamp / fall-count vs speed |
| [K63](K63-sprint-leaderboard-architecture-and-web-knowledge-gap-2026-12-11.md) | Sprint 榜单结构读取（多相位策略 vs 单节点）+ 网络侧知识缺口 + 本日两臂的噪声地板修正（12-11） |
| [K65](K65-g0-clone-equivalence-gate-2026-12-11.md) | G0 零训练克隆等价门禁：工具全建成并通过 18 项单测，但 sprint 缺 info.runtime ⇒ 裁决 **NOT_EVALUABLE**（假绿警报：不开 RUN_PROGRAM 时三份记录逐 seed 相同）；LAUNCH_ONLY 保持 BLOCKED（12-11） |
| [K64](K64-sprint-hinge-2x2-adjudication-and-official-receipt-2026-12-11.md) | Sprint hinge 2×2 配对裁决（`DIRECTIONAL_POSITIVE / INCONCLUSIVE`，CI 跨 0）+ r48 官方回执 2.27 s / #4 of 12 + GPT R3 咨询落地 + workbuddy 模型探活（12-11） |
| [K33b](K33b-wheel-rim50-worse.md) · [K34b](K34b-sprint-clip-binds.md) · [K35b](K35b-sumo-m1-vs-baseline.md) | 孤儿改名（原 K33/K34/K35）：wheel w50 / sprint clip / sumo m1 负结果 |
| [K49–K53](../duck-rl/kb/K53-steps-generalization-gate-v2-frozen-stratification.md) · [K54](../duck-rl/kb/K54-steps-triple-submission-chain-topk-variance-and-antistall-dose.md) | Steps 重训、配对评测、冻结 Gate、官方回执与完赛风险 |
| [K55](K55-wheel-r5-g1e-verdict-2026-12-08.md) | Wheel C1 R5 G1E 延长窗复审裁决（12-08）：严重非比例，G2=NOT_TRIGGERED，停逐关节线性辨识路径 |
| [K55 (sprint E09 方向转向)](../duck-rl/kb/K55-sprint-e09-launch-dynamics-pivot-start-zone-bottleneck.md) | Sprint E09 方向转向：起步区是结构性速度瓶颈，launch 动力学 + reward 对齐是主 lever（12-10）。**注意**：本表的 `K55` 指 wheel 复审；sprint 链的 `K55` 在 `duck-rl/kb/`，编号跨目录重名 |
| [K56](../duck-rl/kb/K56-sprint-e09-launch-timing-screen-no-signal-2026-12-10.md) | E09 起步时序干预 screen 收口（12-10）：终态 `NO_SIGNAL_IN_GRID`，8/8 调度全 DNF（干预先杀死步态），复核池未消费、无权重提交；首米杠杆仍未否证 |
| [K57](K57-saucer-a6-official-record-2026-12-09.md) | Saucer a6 官方登顶 **65.86 rpm**（attempt `d3d1t889953h`，2026-12-09，#1 of 6，better than 92% of 25）：新工件（非 a5 重投）、双池门 PASS；但优势只在 best-12/24 截尾口径下成立，均分口径弱于 a5 |
| [K58](K58-event-lever-map-retrospective-2026-12-10.md) | 逐赛事杠杆映射复盘（12-10）：Sprint/Wheel 未决杠杆（首米赤字 86%，**奖励反事实审计先行**再谈物理干预；Wheel 平衡角课程卡 P0）+ 全赛事已测/已结案表；§8 记增量咨询 R1 裁决（CONFIRM 3/REVISE 4）与我方三处协议错误修正（Spearman 符号、绝对→相对优势、二态→三态门禁）。综合既有 K 记录，不重挖文献；§8.4 追记：spec v1 撤回，首跑结果见 K59 |
| [K59](K59-sprint-reward-counterfactual-audit-first-run-2026-12-10.md) | 奖励反事实审计首跑（12-10，E09 Task 2/BLK-04）：3 臂 × 种子 8–15 = 24 次重放，逐步 reward-vs-vx 三臂一致为正（sn3 +0.197/A1 +0.193/B1 +0.197）、跨臂 H-R1-OBJECTIVE 0 反转/8 配对、H-R2 0 配对（三臂不跌倒⇒不可判定）；同时**撤回我方 spec v1**（重复实现仓库既有 Task 2 且测量轴更弱）与登记**探针 H-R1 在 clean 分层结构恒为 0** 的工具层缺陷；§6 记咨询 R2 裁决（CONFIRM 1/REVISE 3）：**有条件放行**限定性首米诊断、奖励机制审计**未关闭**、H-R2 判据待冻结（D1–D3）；§3 补逐步奖励分位箱（描述性） |
| [K62](K62-sprint-lr-unlock-negative-and-direction-2026-12-11.md) | Sprint 预算/MLX 回退陷阱与方向修正（12-11）：**对照臂是坏跑**（`ab_sn_nov0` 的 MLX learner 在 440s 被 SIGTERM(-15) 后回退 CPU learner，454s 收尾）⇒ 首版「lr 锁是瓶颈/2.28 是局部最优」结论作废、降为 INCONCLUSIVE；有效参照 `t1-a1`（同 `sn_chain`、自适应 lr 终值就是 1e-5 地板、满 20min MLX、19.3M steps）→ 本地 best-8/16 **2.2699**、官方 **2.27 s**（attempt `pvlitlb2p9yn`）⇒ **lr 地板不是瓶颈**；附全 run best-8/16 同口径重算表、三份外部评审原文（GPT/Gemini）入库、`DEC:sprint:supervise`（长跑须受监管并核对 `train_s≈1200`） |

## 长时资源受限任务的算力契约（本仓侧）

`scripts/rl/` —— 长训启动前必须过契约校验，否则拒绝启动：

| 文件 | 作用 |
|---|---|
| `run_manifest.json` | 每段声明目标步数 / 墙钟 / seed / init / 门禁种子集 / **速率来源**（源日志、冷机丢弃、尾部丢弃、P90 速率） |
| `validate_budget.py` | 八条门禁 R1–R8（冷机速率、尾部污染、窗口太小、谎报速率、欠分配、init 不存在、负载下采样、目的声明/假设饿死） |
| `test_budget_gates.py` | 变异测试：8 个变异体必须全被拦，且**本轮实际执行的计划**作为回归样本也必须被拦 |
| `run_with_lock.sh` | 运行时资源锁包装器（`~/.omp/run-locks/<pid>.json`），配合 harness 侧的 `resource-guard.ts` hook |

通用部分在用户级 harness：`~/.omp/agent/extensions/resource-guard.ts`、
`~/.omp/agent/rules/enforce-budget-contract.md`、
`~/.omp/agent/skills/long-horizon-resource-gate/`。
| [K60](K60-h-r2-asset-inventory-p0-p1-2026-12-10.md) | H-R2 资产盘点（12-10，只读）：**P0 打不开**（全仓无 Sprint 逐步轨迹；唯一认证跌倒 = A1 种子 30 的 **finish 区** DNF（越过 cruise 边界 3.5 m），无有效完赛时间 ⇒ 不可入配对）、**P1 充足**（主检出 229 个导出目录含整条 sprint 链的 `policy.mlp.json`，附各候选训练期跌倒先验）、modified-physics 备选臂（sn3 `--scale-cur 1.5` 5/32 跌倒，违反 D2）；§5 记臂选择改动的实测依据（DEC 候选的训练环境跌倒率仅 0.75–0.95%） |
| [K61](K61-h-r2-fall-stratum-first-run-2026-12-10.md) | H-R2 跌倒分层首跑（12-10，8 episode，种子 8–15，`sn3 @ --scale-cur 1.5`）：**Q1 有效完赛时间 0/2**（两次 reward 相关跌倒都是终止性 DNF）、**Q2 分区 accel 1 + cruise 1、起步区 0** ⇒ 前置跌倒惩罚机制**未被触发**；结构性结论：**H-R2 的阻塞是环境/语义差异，不是样本量**（训练环境的 reward 相关跌倒终止；计分环境同一策略的跌倒非终止 19/19 完赛，而那里算不出奖励）⇒ H-R2 记 `UNRESOLVED`；**E10 首米诊断 spec 已起草（DRAFT，待批准）** |
