# GPT 评审 3 轮 · F5 净工程价值核算（2026-12-18）

- 会话：https://chatgpt.com/c/6b248e6d-3098-83e9-9fb0-1349c05f1e88 （temporary-chat 会话，未触碰用户账号级草稿；用户草稿已备份 /tmp/chatgpt_draft_backup_wheelr37_20261218.txt）
- 抓取方式：页面内 fetch `/backend-api/conversation/<id>`（HTTP 200），按 user 消息 create_time 分轮，取每轮最长 finished assistant 文本。
- 审查者：ChatGPT（外部模型），三轮递进（第 1 轮独立核算评审 → 第 2 轮追记写法/判定影响/录入文字 → 第 3 轮最终裁决）。
- 原文：`round1.txt` / `round2.txt` / `round3.txt`；投递稿：`brief-r1.md` / `brief-r2.md` / `brief-r3.md`。

## 裁决摘要

| 轮 | 标记 | 裁决/要点 |
|---|---|---|
| R1 | F5REV1 | 核算方法 **PASS**；证据分类 **PASS WITH QUALIFICATION**；实质判定 **`NET_VALUE_NOT_ESTABLISHED`**。B1 是资源消耗非收益、B2 是拦截事实非因果收益、C1/C2 是代理非成本/工时、VOID 190.0 是预留非消耗、34.2 是墙钟含等待不可相加；两侧对称证据标准。缺：P1 有/无框架配对对照、P2 决策增量开销记录、P3 治理维护工时台账 |
| R2 | F5REV2 | 认可 A3；补三项限定：B2 7 事件对应 5 唯一决策 ≠ 避免 7 次无效运行；VOID 3.7 min 尚不能归因治理增量成本；动作证据仅单日不得外推。不改变 `NET_VALUE_NOT_ESTABLISHED` 与四个 `NOT_DERIVABLE`；未来防 B3 与 B4 节省重复计入。给出 SOP F5 行定稿句 |
| R3 | F5REV3 | **最终裁定 PASS**：A3 与 SOP F5 行可直接定稿，无遗留 blocker，无需修改冻结字节，无需重新开启 F5 核算；实质判定维持 `NET_VALUE_NOT_ESTABLISHED`，本批准不代表净工程价值已获证实 |

## 落盘动作（评审后）

- `experiments/f5-cost-accounting-2026-12-18/ADDENDUM.md` 增 A3（证据语义限定，两侧对称标准）；冻结 PREREG/RESULT/f5-results.json 字节未改。
- `papers/methodology-sop.md` F5 行状态更新为评审定稿句 + A3 要点；全文件计数/日期同步；SOP sha 重新锚定。
- KB 登记：`ART:f5-cost-accounting-2026-12-18-gpt-review` + `CLM:f5:cost-accounting-2026-12-18-gpt-review-pass`；关系 SUPPORTS / DERIVES_FROM / REVISES。
