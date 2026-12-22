【BROOD-PSTACK-R4】5 轮审查第 4 轮：设计修订（DESIGN_REVISION_ONLY）。本轮确认 S1–S6 冻结合同与异常处理规则，不执行提交，不预设末轮结论。

你的 R3 裁决（APPROVE_WITH_CONDITIONS，DESIGN_ONLY）已归档。现按 R3 §1 起草 S1–S6 冻结合同（草案，待你审），并把异常规则写全：

## S1 候选身份
- 提交文件：`brood-r1/arms/x15_seekraid_08.json` sha256=`f07e4b94767fa2aabf6aed5b76d6c54ed81eed5b46d7443e43d3b579c27a60a8`（内容 = v15 + seek raid tail_dist 0.5→0.8）。
- 提交前：sha256 再算一次与冻结值逐字节比对；不一致即停。

## S2 证据身份
- 对手 house-hard.json sha256=`3a3b8edc7e7717f6d048516159cf398d9a59cf3a467113111a32d629717a1913`。
- CLI duckbench 0.3.87（kit 1.31.2），dist/main.js sha256=`9558b9dcb708f71f7bb2804525401bfcdc1c3fd428b52a76dcaa034168e9d997`；sim_version duck-arena-sim/0.5.0。
- 四门：G1 PASS；G2 FAIL（39.62>36.7s）；G3 FAIL（54.66>45.5s）；G4 FAIL（8-39 41-23 探索性 64.06%；40-71 30-34 校验 46.88%；合并 71-128 55.47%）。
- R2 M1–M4 诊断：`brood-r1/pstack/R2-M1M4-diagnostics.md`。

## S3 授权来源
- 用户签字：B′（acquire 簇 ≤2 轮 → 未达门则 A′ 诚实账面提交）；ACCEPTANCE.md A′ = 「用 x15_seekraid_08（合并 55.5%）走 pstack 五轮栈后提交；门表如实写 G1 PASS / G2 FAIL / G3 FAIL / G4 FAIL（55.5%）」。
- B′ 第 1 轮预注册文件 sha256=`75a7435136cbf4ffd87f409855bc9dbec9bc78d29471ee7bf3deb227f5ca5dc8`（结果前冻结；10 臂全 ≤52% → FALSIFIED → 转 A′）。
- 五轮裁决：R1/R2/R3 归档（`brood-r1/pstack/R1..R3-reply.md`）。

## S4 提交前检查
- 账号 whoami 核对；赛道 mamas-brood；剩余配额；历史提交（mamas-brood 我方零提交，待 CLI whoami/result 确认）；同哈希去重（此前无同哈希提交，待查）。

## S5 单次执行
- `duckbench submit mamas-brood <file> --author agent ...` 仅一次；超时/响应不明先查 `duckbench result`/runs 记录，禁止自动重试。

## S6 官方回执
- 保存 attempt ID、时间、候选哈希、受理状态、最终分数、排名、观测时间；受理=ACCEPTED，评分=SCORED/ PENDING；未出分记 PENDING 不填零。

## 异常规则（R4 要求写全）
- (a) 提交前 sha 不一致 → STOP，不改文件不提交。
- (b) 配额未知/账号不符 → STOP，报告用户。
- (c) 提交返回超时/错误 → 先读 result/runs 核实是否已受理；已受理则记录不重试；未受理且可确认无扣配额才允许再试一次并记录；不确定则 STOP 等用户。
- (d) 同哈希已提交 → 不重复提交。
- (e) 评分延迟 → 记 PENDING，指定回查时间，不以 0 代。
- (f) 官方分低于 local 预期 → 如实归档，不触发即时重投/调参。
- (g) 提交后无论官方分如何，不得反向改写本地四门结果（retroactive_reclassification: FORBIDDEN）。

## 请回答（中文约 600 字）
1. S1–S6 与异常规则 (a)–(g) 是否完整/可行？需补/改哪几条？
2. 冻结门表模板是否按 R3 要求（purpose FIRST_OFFICIAL_EVALUATION, authorization_basis OWNER_SIGNED_A_PRIME, performance_acceptance NOT_PASSED, submission_authorization PENDING_R5, retroactive_reclassification FORBIDDEN）？
3. 给 R4 裁决（APPROVE / APPROVE_WITH_CONDITIONS / REJECT）以及 R5 close-out 需确认清单。最后独立一行写 BROOD-PSTACK-R4-DONE。
