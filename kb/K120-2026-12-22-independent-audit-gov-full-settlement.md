# K120 — 独立审计（INDEPENDENT-AUDIT-GOV-FULL-1）结算与治理勘误

- 日期：2026-12-22
- 类型：GOVERNANCE_AUDIT_AND_ERRATA（append-only；不修改任何历史字节）
- audited_head：`a5d6319b`（送审包声明基准，冻结不变）
- 审计执行链：090b1732（审计包 v1+设计）→ f3b4b560（R1 权威 raw gen-A）→ 67cb27cb（回执 v1.0）→ 437294bf（DOM 变体 provenance）→ 9e35afea（回执 v1.1 发送版）→ c8861678（errata-07）→ 本提交
- 审计者：GPT 6.2 Sol（Default/Instant 档，会话 6b2a49c8-cf84-83e8-94ef-a387b2362ee4；收口评审 gpt-6-2 系同族）——独立性标签按审计者建议更精确登记为 **CROSS_SESSION_AUDITED_SAME_FAMILY**（同会话族独立，非跨模型家族）

## 1. 审计时间线与调用台账（attempts 记账）

| 步骤 | 会话 | 结果 |
|---|---|---|
| 包投递 #1 | 6b2a489a | 送达；生成失败（couldn't load）+Reload×2 无效 → 弃用 |
| 包投递 #2 | 6b2a49c8 | 送达；生成延迟完成 → **R1 裁决**（见 §2） |
| R2 回执投递 | 6b2a49c8 | 过期 chip 静默拦截×4 → 重传 chip 后 **送达成功**（附件核验：ZIP 文件卡 `…(1).zip`+回执全文；sha256 5d14a189…6766） |
| 终裁生成 | 6b2a49c8 | couldn't load×2 + Reload×3 → **未取得**（新轮空体）；登记 PENDING（§6） |

审计窗口外部调用面全量枚举（R2 回执 AUD-R1-10 应答原文）：3×conversation GET（2 目标+1 对照）+ GET /backend-api/me + GET /backend-api/conversations（后两项为 404 归因诊断的紧邻辅助请求，包头枚举遗漏——自报第二类）+ 1×CLI result 只读快照（1443@8）+ 2 次包投递 + 1 次 R2 投递。设计 §3/§6 引文已核验与 `docs/specs/2026-12-22-independent-audit-gov-full-design.md` 行 29/52 逐字一致。

## 2. R1 权威裁决（gen-A，f3b4b560 逐字冻结）

- 总裁决：**GREEN_WITH_NOTES（阶段性）**；material_discrepancy=0；历史两线裁决维持 CLOSED_WITH_OPEN_HYPOTHESES 不重开
- claims：1 VERIFIED（A-10 算术独立复核）/ 15 NOT_VERIFIABLE（审计者无仓字节，证据腿自报不冒充独立执行）
- consultation_loop：OPEN（gen-A）；R2 唯一回执已交（§3）
- **双代差异登记**：DOM 显示版（gen-B）claims=2V[A-10,A-15]/14NV——跨再生成计数不稳已存证（domvariant，437294bf）；权威=gen-A（结构完整、先行提交）；差异本身登记为再生成不稳定性观察
- raw 捕获注记：gen-A 首部 27 字符（`# INDEPENDENT-AUDIT-GOV-FUL`）经 DOM 切片截损后回填重建，其余逐字节

## 3. R2 证据补强（已交付 ZIP sha 5d14a189…6766，30 文件；判定待终裁）

- **A-13c 逐轮对照**（R2-04）：b3↔x15 各 64 轮、(seed,round) 对齐 64/64、胜者逐轮一致、差异 0；两三元分解均 41-21-2（W-L-BL）；两文件尾行摘要同为折叠记法「won 41, lost 23, drew 0」
- **A-10 升级**（R2-05）：v13 逐轮记录 `runs/r12-v13-vs-hard-G4.md`（run 20261221-151938-74635e）直算 24-39-1，尾行 won 24 lost 40 drew 0——不再依赖显示 quirk 推导
- **A-12**（R2-07）：mv pin=权重文件 sha256 前 12 位；base_ba60 `3e3da6044667`、CTRL.final `9270b2009a3b`，各 791584 字节，异哈希同长度
- **A-07**（R2-04/05）：git 五节点单亲链全输出（`%H %P`），窗口内无 merge
- **A-03**（R2-02）：时间链 CONTRACT 11:11:05 → receipt 11:23:39 → result 11:23:50；submit 命令 shell 日志不在档 → 按审计者降级口径登记 `accepted_entry_count=1 / observed_receipt_count=1 / submit_call_count=NOT_VERIFIABLE`
- **A-04**（R2-01）：接受 IA-02 归因降级——`common_cause_hypothesis=PLAUSIBLE / account_level_history_disabled=NOT_ESTABLISHED / id_error_excluded=false`；撤回确定性表述
- **A-15**（R2-08）：`freshness_policy=PRESERVED / actual_non_consumption=NOT_VERIFIABLE`；不运行 1148+

## 4. 勘误（errata-01..09，全部 append-only）

1. **e-01**（审计者同意）：K118:77 b3「41-23-0」为折叠记法（lost 含 both-lose），三元分解=W-L-BL **41-21-2**；与 x15 的三元口径禁止混用，统一解释以本条为准
2. **e-02**：两份 R2 reply 哈希（brood `3b639dea30a0c785`、sumo `0cf1b2bc1756c66a`）为**事后完整性锚定（RETROSPECTIVE）**，不追溯声称原收口时已建立绑定
3. **e-03**：A-14 三层证据等级表原样入册（1512@3、1489@4=REPORTED_NATIVE_ARTIFACT；1452@5、1444@7=FROZEN_PACKET_REPORTED；1443@8=AUDIT_WINDOW_SNAPSHOT_REPORTED）
4. **e-04**（IA-04 计量规则，冻结口径）：W–L 显示可省 BL，**胜率分母不得省 BL**（49/128=38.28%≈38.3%；误用显示分母得 38.89% 与冻结门表不符）
5. **e-05**：审计窗口调用面全量枚举（§1），含包头枚举遗漏的 ④⑤ 辅助 GET——自报制备缺陷，非越权意图；若审计者终裁判为实质越权，按其机制降级
6. **e-06**：证据腿制包漏检更正——`ls | head -4` 截断致误报「G4 逐轮记录未归档」；实际 r12/x15_g4 逐轮记录均在档并已随 R2 交付
7. **e-07**：已发回执两处（头部 :4 与机器尾 :48）把 `67cb27cb` 误标为「v1.1 入库 commit」——实际 67cb27cb=v1.0、v1.1=9e35afea；本条为准，仓内文件已同步修正（c8861678）
8. **e-08**：gen-A raw 回填注记（见 §2）+ 双代计数差异 + 已发 ZIP 在会话内显示为 `(1)` 重名后缀（内容同一，sha256 5d14a189 为准）
9. **e-09**：独立性标签改登记 **CROSS_SESSION_AUDITED_SAME_FAMILY**（审计者建议），原 CROSS_MODEL_AUDITED 保留为历史定义

## 5. 维持不变的治理裁定（R1 §四 原样登记）

重复提交 NOT_AUTHORIZED；新训练 NOT_AUTHORIZED；1148+ 冻结；自动监控 NOT_AUTHORIZED；追加外部取证 NOT_AUTHORIZED；K118/K119 原始字节冻结；K120 append-only；独立性不升级 fully independent。GREEN_WITH_NOTES **不得对外解释为全部治理机制已独立验证通过**。

## 6. 终裁状态（如实登记）

- **audit_final = PENDING_FINAL_RULING_NOT_OBTAINED**
- 事实：R2 唯一回执已交付（含 ZIP）；终裁生成经 couldn't load×2 + Reload×3（上限）+ 新轮空体，未渲染。按审计者规则「R2 后一次性终裁，不因不可恢复证据循环」——终裁仅可经原会话 Reload 取得（零新消息），挂起待会话/限额窗口重试
- 在终裁取得前：两线维持 CLOSED_WITH_OPEN_HYPOTHESES（R1 阶段性裁决 + §5 全部 NOT_AUTHORIZED 项有效）；本节点不预设终裁结果

## 7. 三态登记

| 事实 | 三态 |
|---|---|
| 审计包 v1 冻结与投递 | VERIFIED（commit 090b1732 + 附件核验） |
| R1 gen-A 权威裁决逐字冻结 | VERIFIED（f3b4b560） |
| R2 回执 v1.1+ZIP 交付 | VERIFIED（youSaid=2 + 附件卡） |
| 终裁取得 | **NOT_VERIFIABLE/PENDING**（生成失败×3 Reload 上限） |
| R2 补证的命题级判定（逐轮一致/权重字节/调用次数） | PENDING（终裁签发） |
| K118/K119 原始字节 | VERIFIED 未动（E4 6/6 复现） |

## 8. 校验

- validate.py 基线 20/63 零新增（本节点注册后复测）
- 引文核验：设计 §3/§6 vs 行 29/52 逐字一致
