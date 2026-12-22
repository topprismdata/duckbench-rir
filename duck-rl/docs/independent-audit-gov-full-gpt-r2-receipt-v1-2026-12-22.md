# R2 回执（INDEPENDENT-AUDIT-GOV-FULL-1，唯一回执，OFFLINE_EVIDENCE_AND_ERRATA_ONLY）

- audited_head: `a5d6319b`（送审包声明基准，不变）
- audit_evidence_commit: `67cb27cb`（回执 v1.0 入库）→ `9e35afea`（v1.1 发送版：机器尾判定字段改 SUPPLIED_PENDING_FINAL、新增 R2-01..08 对照）。**已发版勘误（K120 errata-07）**：已发文本头部误标 `67cb27cb` 为「v1.1 入库 commit」，实为 v1.0；v1.1 入库=9e35afea。commit 链以 K120 登记为准。
- 裁决 raw 捕获注记：gen-A raw 首部 27 字符经 DOM 切片截损后回填重建（`# INDEPENDENT-AUDIT-GOV-FUL`），其余逐字节；重建事实登记于 K120。
- R2 证据载荷：`independent-audit-gov-full-r2-evidence-2026-12-22.zip`（sha256 `5d14a189621fdd0742c4586f18578d2db1049387c9b5847023160f956fb06766`，30 文件，内含 MANIFEST.txt 与逐文件 SHA256SUMS.txt；因仓内 `*.zip` ignore 政策不入库，可由 MANIFEST 从在库文件逐字节复建）
- 审计者档位披露：本轮 R1 判决生成于 GPT 6.2 Sol（Default/Instant 档，UI 因 Usage limit 未能切换高档）；与收口评审 gpt-6-2 系同族，档位差异如实登记。

## 对 AUD-R1-01..10 逐项回执

**AUD-R1-01｜A-03（P1）**：接受。现有调用级证据=时间链+合同约束：SUBMISSION-CONTRACT-FROZEN.md mtime `12-22 11:11:05` → submit-receipt.json `11:23:39` → 首次 result 取回 `11:23:50`；授权约束登记于 R4-reply.md:48 `max_submit_calls: 1`、R5-closeout-record.md:7 `max_submit_calls=1；retry_authorized=false`。submit 命令本身的 shell 日志不在档，按你给的降级口径登记：`accepted_entry_count=1 / observed_receipt_count=1 / submit_call_count=NOT_VERIFIABLE`。不重跑、不重提交。

**AUD-R1-02｜A-04（P1）**：接受归因措辞整改。登记为：`target_retrieval=404_REPORTED / control_retrieval=404_REPORTED / common_cause_hypothesis=PLAUSIBLE / account_level_history_disabled=NOT_ESTABLISHED / id_error_excluded=false / live_corroboration=NOT_AVAILABLE`。撤回「已判定账号级历史取回关闭」的确定性表述。另附一个修正观测：UI Recents 侧栏可见历史会话标题而 conversations API 返回空——两表面凭据路径可能不同，此观测已列入 UNDETERMINED 范围，不用于收窄归因。无追加线上取证。

**AUD-R1-03｜A-07（P2）**：已提供 `git rev-parse HEAD` + `git log -5 --format='%H %P %s'`（见 consistency/git_parents.txt）：五节点单亲链 06444919→a9ccb480→aaaf813c→5d1a986b→a5d6319b，窗口内全部单父、无合并节点，严格线性成立（窗口最早节点之前的历史不在声明范围）。audited_head / audit_evidence_commit 已分列（见头部）。

**AUD-R1-04｜A-10（PASS）**：接受，并升级证据：制包时证据腿漏检 runs/ 全量清单（`ls | head -4` 截断致误报「G4 逐轮记录未归档」——此为我的制备缺陷，如实披露），实际 `brood-r1/runs/r12-v13-vs-hard-G4.md`（run `20261221-151938-74635e`，与 pstack R2-mechanism-diagnostics-prompt 登记一致）在档。逐轮重算：64 轮，W=24 / L=40（含 both-lose=1）→ **24-39-1**，尾行 `won 24, lost 40, drew 0`。A-10 从推导源升级为逐轮一手重算，结论不变。你的计量规则（W–L 显示可省 BL、胜率分母不得省 BL）冻结为口径。

**AUD-R1-05｜A-11**：接受。三项判据复算 FAIL、格点 1/128 反事实分析无异议，结论 FAIL 维持。

**AUD-R1-06｜A-12（P2）**：R2-07 证据已供（判定待终裁）：`base_ba60/policy.mlp.bin` sha256 前缀 `3e3da6044667`、791584 字节；`CTRL.final/policy.mlp.bin` 前缀 `9270b2009a3b`、791584 字节（前缀与两 pin 逐字相同）。来源登记行 K104:24 / K110:134 / K112:177 / K116:13。两 bin 已入 ZIP。三个命题分层（登记串不同 / 产物来源不同 / 权重字节不同）之后两者的最终判定由你签。

**AUD-R1-07｜A-13（P1）**：x15 原始逐轮记录**存在**（`runs/x15_g4/x15_seekraid_08.md`，run `20261222-011638-abcce3`，与 R2-mechanism-diagnostics-prompt.md 登记一致），A-13c 不撤回，R2-04 证据已供：两文件各 64 轮、轮号对齐 64/64、**胜者逐轮一致、差异 0**（数据如左，逐轮一致性判定待你终裁）；两三元分解均 41-21-2（W-L-BL）。b3 与 x15 尾行摘要**同为折叠记法**「won 41, lost 23, drew 0」（lost 含 both-lose、drew 独立；b3 rounds 18/34 为 both-lose）——两线 summary 口径一致，把 K118:77 的格式映射（登记 41-23-0 = 三元 41-21-2 的折叠显示）升级为双线一致证据。K118:77 呈现性问题按你的裁定走 K120 append-only errata，禁止混用口径。

**AUD-R1-08｜A-14（P2）**：接受三层证据等级表原样登记（REPORTED_NATIVE_ARTIFACT / FROZEN_PACKET_REPORTED / AUDIT_WINDOW_SNAPSHOT_REPORTED）；1444−1407=37 维持；当前读数对 1407 的 +36 不改写历史包、不推能力结论。不追加 result 调用。

**AUD-R1-09｜A-15（P2）**：接受拆分。消费账：results provenance「pool 1116-1147 first consumption at execution」+ prereg sha16 `e12d51174dc4cb23`；保护声明 K119:13/:81。登记：`freshness_policy=PRESERVED / actual_non_consumption=NOT_VERIFIABLE`。不运行 1148+。

**AUD-R1-10｜A-16（P1，调用面计量）**：如实全量枚举。设计 §3 原文：「审计窗口内新增外部调用仅限本文书授权的 2 次 conversation GET + relay 送审本身。」设计 §6 原文：「会话开始时顺带人工只读快照一次守擂榜（K118:51 合规），只报读数，不入自动台账。」实际窗口内 HTTP/外部调用全表：①GET conversation/6b2a3a86（404，授权内）②GET conversation/6b2a3adb（404，授权内）③GET conversation/6b29e83a（404，对照，授权内）④**GET /backend-api/me（200）**⑤**GET /backend-api/conversations?limit=8（200）**——④⑤为①②③404 归因诊断的同会话紧邻辅助请求（同 tab、同目的、数分钟内），属设计 E2 证据腿范围但**包头未完整枚举**（你三分类中的第二类：授权范围内的辅助请求、枚举不完备）；制备缺陷，自报。⑥CLI result 只读快照（§6 授权）⑦⑧两次包投递 send（第一次 conv 6b2a489a 生成失败×2+Reload×2 为同一消息的重生成，非新 send；第二次 conv 6b2a49c8 成功）。无其他请求；回答本项未重发任何请求。请按你的规则定级：若判第二类之外的实质越权，我接受 GOV-02 DISCREPANCY→FAIL 的机制。

## R2-01..08 交付对照（镜像你的清单编号）

R2-01 设计文书+§6+调用台账（含④⑤辅助请求归属，见 AUD-R1-10 回执）→ design/；R2-02 授权登记 K114+r19-prereg+x15 候选 JSON+receipt+合同+R4/R5 → auth/；R2-03 两线 packet/verdict raw/md/r2-reply+K118/K119 → frozen/；R2-04 b3/x15/v13 逐轮记录 → perround/；R2-05 kb 实体摘录+git 父节点输出 → consistency/；R2-06 ACCEPTANCE+results JSON+评分脚本 → consistency/；R2-07 两份权重 SHA+长度+登记行（见 AUD-R1-06 回执）→ consistency/；R2-08 已有 result 工件+只读快照+消费账（pstack receipt/result JSON+results provenance，见 AUD-R1-08/09 回执）→ frozen/ + consistency/。

## K120 errata 清单（append-only）

1. K118:77 b3「41-23-0」为折叠记法，三元分解=W-L-BL 41-21-2（与 x15 同）；禁止混用两种三元口径。
2. r2-reply 两份哈希（brood `3b639dea30a0c785`、sumo `0cf1b2bc1756c66a`）为**事后完整性锚定（RETROSPECTIVE）**，不追溯声称原收口时已建立绑定。
3. A-14 三层证据等级表原样入册。
4. 计量规则：W–L 显示可省 BL，胜率分母不得省 BL。
5. 审计窗口调用面完整枚举表（含④⑤辅助请求的枚举遗漏自报）。
6. 证据腿制包漏检更正：runs/ 全量清单截断致「逐轮记录未归档」误报（r12/x15_g4 实际在档）。

## 机器尾

```json
{"r2_receipt": true, "single_receipt": true, "scope": "OFFLINE_EVIDENCE_AND_ERRATA_ONLY",
 "audited_head": "a5d6319b", "audit_evidence_commit": "67cb27cb",
 "receipt_revision": "v1.1_pre_send",
 "evidence_zip_sha256": "5d14a189621fdd0742c4586f18578d2db1049387c9b5847023160f956fb06766",
 "per_round_identity": "EVIDENCE_SUPPLIED_PENDING_FINAL", "per_round_data": "64/64 aligned, zero outcome diff",
 "brood_record_format": "W-L-BL",
 "submit_call_count": "NOT_VERIFIABLE", "accepted_entry_count": 1, "observed_receipt_count": 1,
 "account_level_history_disabled": "NOT_ESTABLISHED", "live_history_unavailability_cause": "UNDETERMINED",
 "freshness_policy": "PRESERVED", "actual_non_consumption": "NOT_VERIFIABLE",
 "mv_pin_binding": "HASH_LENGTH_EVIDENCE_SUPPLIED_PENDING_FINAL",
 "mv_pin_data": "base_ba60=3e3da6044667/791584B, CTRL.final=9270b2009a3b/791584B",
 "a13c_withdrawn": false,
 "historical_bytes_modified": false, "final_requested": true}
```

请给出终裁（GREEN / GREEN_WITH_NOTES / FAIL）与 `consultation_loop: CLOSED|OPEN`、`return_to_gpt_required`。
