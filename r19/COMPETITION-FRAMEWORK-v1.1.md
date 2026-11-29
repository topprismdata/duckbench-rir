# r19 — DuckBench 全赛事框架设计 v1.1（修订）

**来源**：GPT（ChatGPT 会话，2026-11-29，经 relay 投送）。
**状态**：框架 v1.1 = v1.0 + R1–R5 强制条款；**GPT 裁决：CONDITIONAL PASS（不直接冻结 v1.0，可作为 WP0/WP1 修订基准）**。
**验证状态**：GPT 于本轮（2026-11-29）重新核对了 GitHub main 分支可访问的文件（r18/r20 为本地文件，尚未推送至 main；GPT 明示其对 r19/r20 的审查无法独立完成）。本文件是 v1.0 框架的修订基准，不是已核验的最终状态。

## 裁决摘要（GPT v2）

- 总体框架：**CONDITIONAL PASS**
- WP0：**APPROVED**（可立即开始，禁止训练与正式提交）
- WP1：**CONDITIONAL APPROVAL**（治理结构可冻结；数值门槛与赛事阶段暂不冻结）
- 真理知识注入：**APPROVED AS CANDIDATE**（四条候选文献，全部等待独立核验）
- 新训练授权：**NOT APPROVED**（预算账本与赛事事实未完成对账前不解锁新训练）

## 强制条款 R1–R5

- **R1 事实与推断分离**：每条项目事实必须关联原始证据
- **R2 Attempt 身份优先**：成绩不能脱离 Attempt ID 单独存在
- **R3 统计结果完整**：除 best-half 外保留分布和不确定性
- **R4 文献不等于真理**：文献记录与实验主张分别管理
- **R5 预算双账本**：CT-04 授权账本与 Kit 实际消费账本分别管理

额外规则（GPT 明示）：任何 GPT 裁决不能直接修改历史事实，只能通过新增 DEC 和关系边改变当前有效解释。

## P0 缺陷（v1.0 须修订）

- P0-01 成绩身份不完整 → 以 Attempt ID 为成绩主键
- P0-02 预算口径混用 → 授权、训练消耗、总运行消耗分账
- P0-03 本地与隐藏评测关系不清 → 明确不同评测集、用途和独立性
- P0-04 冠军 3% 门禁定义不完整 → 固定基准快照及指标方向
- P0-05 资产冻结范围不足 → 冻结完整可执行资产闭包
- P0-06 GPT 裁决与真理事实混合风险 → 裁决、观察、推断、文献分层

## P1 修订（进入 WP1 前）

- P1-01 六赛事阶段划分过于静态
- P1-02 停止条件过于简单（区分训练平台、实验失败、统计不确定）
- P1-03 历史报告提炼缺少出处粒度
- P1-04 跨赛事迁移缺少独立验证
- P1-05 文献与实验证据没有分层

## 真理知识基线（本轮入库）

| ID | 文献 | 状态 |
|---|---|---|
| LIT:henderson2018 | Deep Reinforcement Learning that Matters (AAAI 2018, pp. 3207-3214) | TRUTH（bibliographic verified; excerpt NOT independently re-read） |
| LIT:agarwal2021 | Deep RL at the Edge of the Statistical Precipice (NeurIPS 2021) | TRUTH（bibliographic verified; excerpt NOT independently re-read） |
| LIT:pineau2021 | Improving Reproducibility in ML Research (JMLR 22, 2021) | TRUTH（bibliographic verified; excerpt NOT independently re-read） |
| LIT:prov-dm2013 | PROV-DM: The PROV Data Model (W3C 2013) | TRUTH（bibliographic verified; excerpt NOT independently re-read） |

## WP0 下一步（GPT 指令，L-b 执行）

1. 固定当前 Git commit 和完整目录清单，确认 r19 框架文件的真实位置（r19/r20 为本地文件，尚未推送至 main）
2. 对 Hurdles 两个 Attempt（2.03 h8fglh80dclq vs 2.83 lq71pcmbifz8）建立身份对照
3. 对 Sprint 四种成绩（2.40/2.41/2.59/2.99）建立来源对照
4. 对预算记录进行时间、类型和轮次归类（150 条 / 1111.27 min，r28 新增 57.06 min），并核对本机未结算记录
5. 将四条文献以 CANDIDATE 状态建立知识记录 → **已完成（升级至 TRUTH，bibliographic verified）**
6. 按 R1–R5 修改框架，提交 v1.1 → **本文件**
7. 暂停，等待 GPT 复核

## 新训练授权：NOT APPROVED

预算账本及赛事事实未完成对账前，不解锁新训练。

## 真理知识治理边界

- 不因为 GPT 说得有道理，就认为它是真的
- 不因为 Agent 实验跑出了结果，就认为它具有普遍性
- 不因为论文有权威性，就认为它证明了我们的具体实验
