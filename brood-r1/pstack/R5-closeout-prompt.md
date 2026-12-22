【BROOD-PSTACK-R5】5 轮审查第 5 轮（末轮）：close-out 终审，请独立裁决是否授权对 x15_seekraid_08 的**单次官方提交**。

## R4 裁决与修订落实（R4-01..04）
- R4-01 单次执行严格口径已并入 S5：max_submit_calls=1；一次授权仅一次 submit 调用；即使确认未受理且未扣配额也不自行重试，须另获授权；只读查询不计次。
- R4-02 W-L-BL 三元组已改：8-39 41-21-2=64.06%；40-71 30-33-1=46.88%；合并 71-54-3=71/128=55.47%（不写 71-128）。
- R4-03 证据绑定已补：诊断 `brood-r1/pstack/R2-M1M4-diagnostics.md` sha `8d7334c2…`；ACCEPTANCE sha `d762deaa…`；B′ 停机记录 `runs/r19-acquire-round1.md` sha `503035b6…`（B′ 预注册 `runs/r19-prereg-acquire.md` sha `75a74351…`）；R1–R4 裁决 sha：`3f201777…`/`0f8134a2…`/`e84a03e8…`/`6ffdfd07…`。合同文件 `brood-r1/pstack/SUBMISSION-CONTRACT-FROZEN.md` sha `9960bdf9…`（v1 冻结版）。R5 裁决另行追加，避免自引用。
- R4-04 状态枚举已并入：acceptance_status ACCEPTED|REJECTED|UNKNOWN；scoring_status NOT_STARTED|PENDING|SCORED|FAILED；score/rank null；retry_authorized false；max_submit_calls 1；UNKNOWN 停止写操作；PENDING 设回查时间。
- 冻结门表模板五字段已原样保留：purpose FIRST_OFFICIAL_EVALUATION；authorization_basis OWNER_SIGNED_A_PRIME；performance_acceptance NOT_PASSED；submission_authorization PENDING_R5；retroactive_reclassification FORBIDDEN。

## S4 提交前检查（执行前强制，已只读核实）
- whoami：@topprism（已核）。
- 赛道：mamas-brood（duel）。
- **现有 entry：@topprism v3，rating 1407，50-395-73，trained moves；duel 规则：提交 replaces your previous entry。**（x15_sr08 将替换 v3 成为新 entry；官方 rating 由后续 rated matches 形成，不立即等同 1407 起点。）
- 每日新 entry 限额存在；精确余量未在 CLI 只读显示（未知 → 按合同由 CLI 回执记载）。
- 同哈希去重：本仓无 x15 哈希历史提交。
- 候选 sha 复核 `f07e4b94…`；对手 `3a3b8edc…`；CLI `9558b9dc…`。

## 你必须逐项确认（R4 §3）
1. R4-01..04 是否全部落实？合同版本/哈希是否可冻结？
2. R1–R4 条件闭合：三带/四门如实（G1 PASS / G2 FAIL / G3 FAIL / G4 FAIL），B/C 机制仍 OPEN（偷取收益 NOT_EVALUABLE）。
3. 候选身份不变、签字授权（B′→A′）与 B′ 停机依据一致。
4. S4 为执行前强制检查、未提前标 PASS。
5. 是否独立授权**单次提交**（APPROVE_SUBMIT / APPROVE_WITH_CONDITIONS / REJECT）？若授权，写明必须随提交执行的动作（例如提交后只读核对 attempt id/回执、失败不重试、门表模板入档）。
6. 说明提交替换现有 @topprism v3（1407）entry 的风险处置（不可逆？如何记录旧 entry 去向）。

中文约 600 字，最后独立一行写 BROOD-PSTACK-R5-DONE。
