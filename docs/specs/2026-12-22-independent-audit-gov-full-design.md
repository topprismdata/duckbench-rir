# 独立审计设计（GOV-01/02 + 种子账 + 冻结链全口径）v1

- 日期：2026-12-22
- 状态：待签字
- 前置：brood R1 / sumo R6 已 CLOSED_WITH_OPEN_HYPOTHESES（commits 06444919→a9ccb480→aaaf813c→5d1a986b→a5d6319b）；唯一 PENDING 三态 = 独立审计（K118 §4 / K119 §4 各自转出）。

## 1. 意图与为什么

两线收口判决书把「授权-SHA 绑定（GOV-01）」「调用次数（GOV-02）」转为独立审计核验。审计不过，未来任何重触发（brood 结构假设重启、sumo 冷却状态机重评）的授权合法性悬空；且 GOV-02 证据随会话压缩衰减，越晚核越贵。本审计把三态收口到全 GREEN（或如实 FAIL 并勘误）。

## 2. 目标 / 非目标 / 反目标

**目标**
- E1 GOV-01：登记的每条授权动作引用的授权文书 SHA 与现算哈希一致；`automatic_restart=false`/`automatic_submission=false` 绑定声明与登记逐字一致。
- E2 GOV-02：relay 会话调用次数（收口两会话 6b2a3a86…/6b2a3adb… 及其 R2 追加）与 K-doc 账面登记一致；证据 = 2 次只读 backend-api conversation GET，由本文书 SHA 预先授权。
- E3 种子账：v13/v15/v16 seed 声明（8-39 栅格）、G4 三元组 24-39-1（显示 quirk + 分母 64 + 38.3% 合并算术）、screens results JSON 数字（camper/hard paired 值、p_delta_gt_0=严格正差比例，screen_r6_promote.py:87）与源文件一致。
- E4 恢复证明：K108-K119 全链登记 sha256 逐一现算比对；任何漂移先查赋值源再分类（预期漂移 vs 完整性问题，R5-03 patch_sha 教训）；git 链五 commit 亲缘完整。
- E5 数字抽查：brood/sumo 收口咨询包关键读数 vs 源文件；审计者对抗抽查 ≥8 条，我按点名补证据。

**非目标**：不新训练/提交/回滚；不动冻结登记（OBS-R1-LADDER-01 保持手动快照，K118:51「不建自动监控」）；不修订任何已签文书。

**反目标**：审计包先送审后改数；无 SHA 绑定的新外部调用；把 NOT_VERIFIABLE 报成 VERIFIED。

## 3. 约束

- GPT 无代码执行能力 → 架构 = 我跑证据腿（命令+输出逐条可复核、GPT 可对抗抽查），GPT 做判决腿（sealed-evaluator 模式）。
- 独立性边界（诚实声明）：判决者与收口评审同族（GPT）。机制事实的独立性由可复现命令承担；总审计标签记 **CROSS_MODEL_AUDITED（同族审计者）**，不冒充 fully independent。
- 审计用**全新会话**（不复用收口两会话）；投包前验证 composer 为空（账号级草稿串扰教训）。
- 审计窗口内新增外部调用仅限本文书授权的 2 次 conversation GET + relay 送审本身。

## 4. 方案取舍（已定项）

| 决策 | 取值 | 落选项及原因 |
|---|---|---|
| 审计者 | GPT sealed（判决腿+证据腿） | 仅 GPT 读文件（不能跑 hash，弱）；子代理（同环境，最弱） |
| 范围 | full（E1-E5） | 窄口径 GOV-01/02（漏种子账）；+种子账（恢复证明机械成本≈0，一并收口） |
| 会话结构 | 单包单会话（跨两线治理账不可拆） | 按线拆会（把 GOV-01/02 跨线调用账撕开） |
| 预算 | GPT relay ≤4 次（包→判决→R2 回执→终裁确认） | 超支即停并报告 |
| 观察线 | 手动检查点（合规零授权） | cron（与 K118:51 冲突，已被否决） |

## 5. 判决语义与流程

- 每条声明三态：VERIFIED / DISCREPANCY / NOT_VERIFIABLE。
- 总 verdict：GREEN（全 VERIFIED）/ GREEN_WITH_NOTES（minor）/ FAIL（任一实质 DISCREPANCY → 先冻结后续 relay 使用，勘误 + 影响面重估，再谈下一步）。
- 流程：包冻结（SHA256SUMS）→ 送审 → 判决逐字落盘（md+raw+sha256）→ 我方 R2 回执 → 审计者终裁（consultation_loop CLOSED / return_to_gpt_required=false）。
- 结算：K120 文档 + KB 注册 + PLAN.md 台账 + README；validate.py 基线 20/63 零新增；commit 链延续。

## 6. 留给执行者

- 包文件名沿既有约定：`duck-rl/docs/independent-audit-gov-full-gpt-consult-packet-v1-2026-12-22.md`（+verdict/-raw/-r2-reply）。
- 证据腿每项附：命令、输出、源文件路径、行号；GPT 点名抽查的补证走同会话追加。
- 会话开始时顺带人工只读快照一次守擂榜（K118:51 合规），只报读数，不入自动台账。
