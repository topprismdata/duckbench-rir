# 独立审计包 v1（INDEPENDENT-AUDIT-GOV-FULL-1）

- 日期：2026-12-22；仓库分支 graph-decisions；HEAD `a5d6319b`（commit 链见 A-07）
- 审计授权：用户签字批准 `docs/specs/2026-12-22-independent-audit-gov-full-design.md`（sha256 `4839099a572eb86a06bb2463b513492b1a456e7bae18618fdc9a706476cc6608`）
- 审计者配置：您=判决腿（独立裁决+对抗抽查），本助手=证据腿（全部命令+输出可复核）
- **独立性诚实声明（CROSS_MODEL_AUDITED，同族）**：您与 2026-12-22 收口评审同为 GPT 系。机制事实的独立性由可复现命令承担；本标签不冒充 fully independent。
- 审计窗口外部调用面（全部由上文设计 SHA 预授权）：3 次 backend-api conversation GET（2 目标+1 对照）+ 1 次 CLI `result` 只读快照 + 本次送审本身。

## 1. 待审声明清单（A-01..A-16）

请对每条给三态判决：`VERIFIED / DISCREPANCY / NOT_VERIFIABLE`，并可对抗抽查任意条、点名要求补证（R2 轮我按点名补）。总裁决请给：`GREEN / GREEN_WITH_NOTES / FAIL`（FAIL 定义：任一实质 DISCREPANCY）。

### E1 GOV-01 授权-候选 SHA 绑定

- **A-01** 预注册文书绑定：K114:108 登记 `brood-r1/runs/r19-prereg-acquire.md` sha `75a74351`。证据腿：`shasum -a 256` 现算 = `75a7435136cbf4ff…` 前缀一致。
- **A-02** 候选工件绑定：K114:113 登记 `brood-r1/arms/x15_seekraid_08.json` sha256 `f07e4b94767fa2aabf6aed5b76d6c54ed81eed5b46d7443e43d3b579c27a60a8`。证据腿：现算输出**逐字节 64/64 一致**（本包生成时执行）。

### E2 GOV-02 调用次数

- **A-03** submit 调用次数=1：`brood-r1/pstack/` 内 receipt 唯一（`submit-receipt-20261222.json`：entry `u8872m104rom`, status entered）。无第二 receipt 文件。
- **A-04** relay 会话调用次数（收口两线各 2 轮：包→判决 + R2 回执→终裁）：**证据基座=saved frozen bytes**（四件 raw 均逐字落盘，见 A-05/A-08）。**live 佐证 NOT_AVAILABLE——自报**：2 次 conversation GET（`6b2a3a86-dc20-83e8-9245-e7fe633690ea` / `6b2a3adb-004c-83e8-ac38-ed089657d436`）均 HTTP 404；`/backend-api/me`=200（登录正常）；conversations list=200 且 n=0；**对照 GET**（K114:108 独立登记的更早会话 `6b29e83a-b184-83e8-8cfb-656ab16f44a5`）亦 404 → 判定为**账号级历史取回关闭**（排除「id 抄错」假设），非收口会话特有。建议本条按 PARTIAL 处理：saved bytes 可验 + live 佐证不可得的原因已判别。

### E4 冻结链恢复证明

- **A-05** 六产物哈希复现（K118:4-6 / K119:4-6 登记 → 现算前 16 位逐一同）：brood verdict raw `93c6519ed3b581fe`、brood verdict md `59c3745646efb663`、brood packet `a57fdce5b6d3327c`、sumo verdict raw `4b60218b33cf776b`、sumo verdict md `6e8e35dd95d998d6`、sumo packet `ec7d47a194d662a0`。**6/6 一致**。
- **A-06** K108–K114 注册债清偿：kb/data/knowledge.jsonl 内 ART 实体 7/7 在册（K108 literature-synthesis / K109 promotion-null / K110 scoring-bug-erratum / K111 goal-clause / K112 velocity-extrap / K113 literature-top4 / K114 brood-herding-recon）。
- **A-07** git 链：`06444919 → a9ccb480 → aaaf813c → 5d1a986b → a5d6319b` 五 commit 线性亲缘（`git log --oneline -5`）。
- **A-08** r2-reply 哈希补强（**自报登记缺口**：K118:74 / K119:91 仅路径登记未登记哈希）：现算 brood r2 `3b639dea30a0c785…`、sumo r2 `0cf1b2bc1756c66a…`；建议作为 K120 新登记值（补强非纠错）。

### E3 种子账

- **A-09** 8-39 栅格：G4 用 seeds 8-39 —— `brood-r1/ACCEPTANCE.md:9`（G4 seeds 8-39 锚 60%）/`:30`（38%（24–39，seeds 8-39 双侧））+ `pstack/R1-evidence-metrics-prompt.md:6`（同一栅格列 v13 24-39 / v15 33-31 / v16 32-32 / x15 41-23）。
- **A-10** v13 G4 三元组 24-39-1 与 38.3% 算术：ACCEPTANCE:3 头注（显示 quirk 不计 both-lose，medium 12–3 vs 12–4 先例）+ :11 门表（探索带 38% (24–39)、校验带 39% (25–38)、合并 38.3%）+ 算术：24+39+1=64、25+38+1=64、合并 W 49/128=38.28%→38.3% ✓。
- **A-11** paired 数字逐字段：`experiments/sumo-2026-12-21-r6/screens/results_ba60sense_1116_1147.json` 原文 — camper `Δ-0.0703 CI[-0.1875,0.0469] rounds 64 n_seeds 32 p_delta_gt_0=0.1065`；hard `Δ-0.0312 CI[-0.1484,0.0781] rounds 64 n_seeds 32 p_delta_gt_0=0.2737`；provenance：pool `1116-1147 first consumption at execution`、prereg sha16 `e12d51174dc4cb23`、screen script sha16 `f5c24ead487f2fd1`、verdict FAIL、criteria 原文 `camper delta>0 & P>=0.95 & hard delta>=-0.03`。**p_delta_gt_0 语义**：`screens/screen_r6_promote.py:87` = `sum(1 for x in boots if x > 0) / n`（严格正差重采样比例，n=10000）——与 K119 §2/R2 声明逐字一致（判据字符串中 `P>=0.95` 即指该量）。
- **A-12** ba60 ≠ v13/CTRL 身份：`policy.mlp.bin` pin `mv_3e3da6044667`（K116:13）≠ CTRL.final move 权重 `mv_9270b2009a3b`（K104:24 / K110:134 / K112:177「steps 28,516,352」）。登记级溯源（两 pin 源自不同训练产物）；工件级哈希重算未做——如您要求可 R2 补。

### E5 数字抽查（收口包读数 vs 源）

- **A-13** b3/x15 胜轮严格相等 41=41：**逐轮重算**（最强证据形态）— `brood-r1/runs/r20_g4_b3.md` 全文 token 计数：`round_tokens=64 W=41 L=23(含 both-lose=2)` → b3 三元分解 = **41-21-2**；x15 同带 `ACCEPTANCE.md:15` = **41-21-2**（64.06%）。同带同种子每轮胜者一致 → 胜轮 41=41 **重算为真**。**自报呈现性发现**：K118:77 把 b3 写作「41-23-0」（沿 R1-conditions:28 冻结表折叠口径：-23 含 both-lose、-0=无独立 draw），与 x15 的三元的「41-21-2」并列，两个不同显示口径并置可能误导读者以为两者败局分布不同；实质声明（胜轮相等）为真。建议 K120 以 errata 口径记录口径差异（K118 append-only 不改）。
- **A-14** 1444@7 终读数：**自报限制**——无独立 result 归档文件（pstack 仅存中间件 `result-u8872m104rom-20261222.json`=`1489@4`）；1444@7 与 1452@5 为冻结包字节内的 live 读数（packet sha `a57fdce5b6d3327c`，发送字节冻结）。佐证链：`1512@3`（submit receipt）→ `1489@4`（归档文件）→ live `1452@5`→`1444@7`（包内时间线）→ **`1443@8`（本审计窗口 1 次 CLI `result` 只读快照，1-6-1 W–L–D）延续同轨迹**。建议按「登记诚实性」裁决：读数带时间戳分列、来源如实，无虚报。
- **A-15** fresh 池 1148+ 保护：K119:13 / :81 登记 + results provenance「pool 1116-1147 first consumption」→ 下一池起点 1148 算术一致。
- **A-16** 观察线合规：OBS-R1-LADDER-01=PASSIVE_OBSERVATION，K118:51「不建自动监控」；本审计未建任何自动监控，仅设计 §6 授权的 1 次会话始只读快照（A-14 的 1443@8）。

## 2. R2 与预算

- 本会话计划：本包（1 次发送）→ 您的裁决 → 我方 R2 回执（≤1 次发送，含您点名条目的补证）→ 您的终裁（ACK 或维持）。
- 请在裁决中显式给出：`consultation_loop: OPEN|CLOSED` 与 `return_to_gpt_required: true|false`。

## 3. 审计包自身冻结

本文件连同 `SHA256SUMS`（含设计文书与全部证据文件）随 commit 入库；后续更正以 errata 追记，不改冻结字节。
