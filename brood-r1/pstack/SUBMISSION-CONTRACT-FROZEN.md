# BROOD-PSTACK 提交合同（冻结版 v1，2026-12-22；R4-01..04 修订已并入）

用途：未达标候选的首次官方评价（FIRST_OFFICIAL_EVALUATION），非验收通过。

## S1 候选身份
- 提交文件：`brood-r1/arms/x15_seekraid_08.json`
- sha256：`f07e4b94767fa2aabf6aed5b76d6c54ed81eed5b46d7443e43d3b579c27a60a8`
- 提交前重新 sha256 比对；不一致 STOP。

## S2 证据身份
- 对手 house-hard.json sha256：`3a3b8edc7e7717f6d048516159cf398d9a59cf3a467113111a32d629717a1913`
- CLI duckbench 0.3.87（kit 1.31.2），dist/main.js sha256：`9558b9dcb708f71f7bb2804525401bfcdc1c3fd428b52a76dcaa034168e9d997`
- sim_version：duck-arena-sim/0.5.0
- G4 三带（W-L-BL 三元组，分母全轮次）：
  - 8-39：41-21-2 = 64.06%（探索性选臂带）
  - 40-71：30-33-1 = 46.88%（校验带，项目级为延迟 sprint 已消费复用面板、仅对本批选臂未读）
  - 合并：71-54-3 = 71/128 = 55.47%（描述性）
- 门表：G1 PASS；G2 FAIL（39.62>36.7s）；G3 FAIL（54.66>45.5s）；G4 FAIL（55.47%<60%）。
- 诊断：`brood-r1/pstack/R2-M1M4-diagnostics.md` sha256 `8d7334c2ea550b7b3d4d56f87b0702d1f98234c6ee652415b081240b924741a3`
- R1–R4 裁决 sha256：R1 `3f201777…`；R2 `0f8134a2…`；R3 `e84a03e8…`；R4 `6ffdfd07…`（全文见 pstack/R*-reply.md）

## S3 授权来源
- 用户签字：B′（acquire ≤2 轮，未达门则 A′）；ACCEPTANCE.md 签字文件 sha256 `65825f65…`（内部引用以文件为准）。
- B′ 预注册 sha256 `75a74351…`（结果前冻结）；B′ 第 1 轮记录：`brood-r1/runs/r19-acquire-round1.md` sha256 `503035b6…`（10 臂全 ≤52% → FALSIFIED → 转 A′ 停机）。
- 历轮裁决：R1/R2/R3 归档；R5 裁决另行归档（避免自引用）。

## S4 提交前检查（执行前强制，不得提前标 PASS）
- whoami：@topprism（已核，2026-12-22）
- 赛道：mamas-brood（duel）
- **当前 entry：@topprism v3 rating 1407（50-395-73，trained moves）——提交会替换现有 entry（duel 规则：replaces your previous entry）**
- 每日新 entry 限额：存在，精确余量待平台；未知仍提交时由 CLI 回执记载
- 同哈希去重：本仓此前无 x15 哈希提交

## S5 单次执行（R4-01 严格口径）
- max_submit_calls: 1。一次授权仅允许一次 submit 调用；即使确认未受理且未扣配额也不得自行重试，须另获明确授权。
- 只读查询（result/runs/leaderboard/whoami）不计入提交次数。
- 超时/响应不明：先只读查询；不自动重试。

## S6 官方回执状态（R4-04）
acceptance_status: ACCEPTED | REJECTED | UNKNOWN
scoring_status: NOT_STARTED | PENDING | SCORED | FAILED
score: null
rank: null
retry_authorized: false
max_submit_calls: 1
- 受理与评分分轴；PENDING 明确下一回查时间；排名不可得保留 null；UNKNOWN 停止写操作。

## 冻结门表模板
```yaml
candidate: x15_seekraid_08
purpose: FIRST_OFFICIAL_EVALUATION
authorization_basis: OWNER_SIGNED_A_PRIME
G1: PASS
G2: FAIL  # 39.62 > 36.7s
G3: FAIL  # 54.66 > 45.5s
G4: FAIL  # 71-54-3 = 71/128 = 55.47% < 60%
performance_acceptance: NOT_PASSED
submission_authorization: PENDING_R5
retroactive_reclassification: FORBIDDEN
```

## 异常规则
(a) sha 不一致 → STOP；(b) 配额/账号不符 → STOP；(c) 超时 → 只读核实，不自动重试（R4-01）；
(d) 同哈希已提交 → 不重复；(e) 评分延迟 → PENDING + 回查时间，不以 0 代；
(f) 官方分低于 local → 如实归档，不即时重投/调参；(g) 不得反向改写本地四门结果。
