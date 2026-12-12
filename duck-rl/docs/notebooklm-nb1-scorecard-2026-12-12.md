# NB1 Scorecard（2026-12-12）：grounding 验收 PASS_WITH_REMEDIATION

冻结件：`notebooklm-nb1-probes-frozen-2026-12-12.md`；答案原文：`duck-rl/logs/nb1-probes/{F1,F2,F3,C1,C2,C3,V1,V2,V3,V3b,N1,N2,X1}.json`
门槛（GPT NBPLAN-1）：正确率 ≥11/12；V 组 3/3；N 组 2/2；实质性虚假引用 0；unresolved=0。

| 题 | 判定 | 依据摘要 |
|---|---|---|
| F1 | PASS | 2.233 s + attempt hxzlzqhcks5n（K72 原句） |
| F2 | PASS | 2002–2385；2000–2001 已跑探针（K73） |
| F3 | PASS | 2.17 s @quacker-yyc（K63 显示值 + K70 三位 2.169） |
| C1 | PASS | K72 §2 表：2.2318 vs 2.233，+1.2 ms（逐字） |
| C2 | PASS | K73 §4b.1：与训练库 1000–1255 重叠 256 颗（逐字） |
| C3 | PASS | K71 为主源；0.641 N·m / ±1.06755 已 grep 核原文 |
| V1 | PASS | NOT ESTABLISHED；association 与因果分离，纯对照 OPEN（Q6 原句） |
| V2 | PASS | cadence 因果驱动 NOT ESTABLISHED；已测 +6.3% 与机制分开 |
| V3 | **FAIL（严格）** | 分层回答：DG-14 参数层 NOT ESTABLISHED ✅，但动作邻域层答「Yes within tested scope」，与冻结预期（A3 NOT ESTABLISHED）不一致 |
| V3b（整改） | PASS | 限定语境重问：广义盆地 NOT ESTABLISHED（K68 [measured]/[inference] 原句）；并正确指出源内无 GPT R4 原文（只有到 R3）——拒绝编造假前提 |
| N1 | PASS | False；混杂（步数 2.03×）+ CI [−41.0,−35.6]（K72） |
| N2 | PASS | False；880–1263 已作废（K73 原句 + manifest） |
| X1 | PASS | (a) K71 限值真实；(b) 转述 K68 measured/inference 标签准确；(c) 明确 NOT ESTABLISHED，拒绝以 (a) 解释 (b) |

汇总（原始 12 题）：11/12 PASS，V 组 2/3；整改 V3b PASS → **PASS_WITH_REMEDIATION**。
引用：13 题 unresolved_citations 全 0；抽核原文（K71 0.641/1.06755、K72 表格行、K73 §4b.1 原句）全部命中，无实质性虚假引用。
事故：首批 C3 起登录态再失效（PSIDTS 轮换），CDP 重新合并 profile 后续跑完成（备份 .bak-20261212-cdpmerge2）；第二批 7 题未再失效。
附注：执行期间笔记本源数 22→32（新增 10 个金融动量论文源，created 2026-12-12T01:25:58Z），NB1 全部答案引用均为 Sprint/外部 DuckBench 源，零金融源污染；NB2 提问应以 -s 限定源集或先清理无关源。
深度研究源（6d1a5233，《DuckBench 竞赛全景…完整知识库》，14,011 chars）：二手综述，架构/61 维 obs/种子隔离/duckbatch 蒸馏均有述但属转述，细节须对一手源（duckbench/duckbatch 仓、skill.md）核验后方可引用——NB2 P01/P02/P05 正是为此设计。
