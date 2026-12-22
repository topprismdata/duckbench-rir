# BROOD-PSTACK 五轮栈收口记录（2026-12-22）

会话：https://chatgpt.com/c/6b29e83a-b184-83e8-8cfb-656ab16f44a5
裁决：R1 APPROVE_WITH_CONDITIONS / R2 APPROVE_WITH_CONDITIONS / R3 APPROVE_WITH_CONDITIONS(DESIGN_ONLY) /
R4 APPROVE_WITH_CONDITIONS(DESIGN_REVISION_ONLY) / **R5 APPROVE_WITH_CONDITIONS（暂不授权提交）**。
设计审查 CLOSED；performance_acceptance = NOT_PASSED；submission_authorization = BLOCKED_PENDING_OWNER；
max_submit_calls=1；retry_authorized=false；retroactive_reclassification=FORBIDDEN。

## R5 两项阻断（必须 Owner 授权闭合）
### P1-R5-01 配额未知与冻结合同冲突
- C1/C2 规则：配额未知即 STOP；现改为由提交回执记载 = 事前检查后移。
- 需要：可用配额证据，或 Owner 明文批准承担配额未知风险并追加合同例外。

### P1-R5-02 首次提交前提变化（现役替换）
- S4 发现：@topprism 已有 v3 entry `x6wq7yg2msam` rating 1407（50–395–73，518 场，trained moves）。
- mamas-brood 为 duel 赛道：提交 = replaces your previous entry（duel 规则）。
- 原 A′ 授权未明确覆盖该新增事实；须 Owner 确认接受替换风险。
- 平台是否支持恢复旧 entry 未证实 → 按**不可保证回滚**处置。
- 提交前已归档：`entry-v3-archive/leaderboard-20261222.{txt,json}`、`whoami-20261222.json`。
- FIRST_OFFICIAL_EVALUATION 限定为**候选级**（非账户级首次）。

## 执行合同（阻断解除后）
- 候选 sha `f07e4b94…`、对手 `3a3b8edc…`、CLI `9558b9dc…`；合同 `SUBMISSION-CONTRACT-FROZEN.md` sha `9960bdf9…`。
- 一次授权仅一次 submit；失败不自重试；只读核对 attempt/entry ID、受理状态、配额回执；评分未形成记 PENDING。
- 门表：G1 PASS / G2 FAIL / G3 FAIL / G4 FAIL（71/128=55.47%）；B/C 机制 OPEN；偷取收益 NOT_EVALUABLE。
- 未消费 104–135；不追加实验。

## 授权语义（R1 终段与 Owner 豁免）
- R1 原文终段："R1 认可的是如实披露后的提交路径，不是候选性能达标，也不是立即提交授权"「若原门槛属于硬性提交禁令，须另获 Owner 明示豁免」。
- 用户 A′ 签字（选项原文已写 G2/G3/G4 FAIL）构成"诚实账面提交路径"的 Owner 批准；但 R5 检出的两项阻断（配额未知、现役替换）是签字之后的新事实，原签字未明确覆盖 → 按 R5 裁定 **BLOCKED_PENDING_OWNER**，已向用户单独请示，未提交。
- 过程缺口（如实）：本栈 R1 简报未预冻结"什么裁决=授权提交"的解锁合同（sprint pstack 先例亦以 SUBMISSION=BLOCKED 收尾）；以 R5 的独立裁决为准，未把栈绿当作提交授权。
- B′ 预注册第 2 条多臂确认漏洞（若 ≥60% 多于一个）：本轮无臂达标，条款未触发；a2 臂意图文字 "z=0.19" 为 vx 笔误（字节冻结不改，记此勘误）。
- 草稿处置证据：首页 composer 账号级残留草稿 5662 字，与已发线程 6b270bf9 首条 user 消息去空白后逐字相等（normEq=true）后才清空；新会话 6b29e83a 干净；未复用任何既有评审线程。

## 文件
R1..R5 reply（brood-r1/pstack/R*-reply.md + prompt 文件）；M1M4 诊断（R2-M1M4-diagnostics.md）；
R1 条件与冻结（R1-conditions-and-freeze.md）；合同（SUBMISSION-CONTRACT-FROZEN.md）。

## 追记（2026-12-22，提交后）

本文件为**提交前快照**：上文「已向用户单独请示，未提交」自此过期。owner 批准解除 P1-R5-01/02 后，
2026-12-22 11:28 CST 提交 `x15_seekraid_08` → entry `u8872m104rom`（@topprism v4）；配额回执实测
remaining_today=24；v3 `x6wq7yg2msam` 提交前已归档 `entry-v3-archive/`。收口记录见
`kb/K115-2026-12-22-brood-r1-closeout-and-bprime-exhausted.md`。
