**BROOD-PSTACK-R5｜Close-out 终审裁决**

**裁决：APPROVE_WITH_CONDITIONS（暂不授权实际提交）**

五轮审查的证据与设计工作可以收口，但 S4 出现两项实质性新情况，不能无条件放行。本轮依据所提供的回执摘要独立裁决，未直接核验仓库原件及官方账户。

## 1. R4 整改与条件闭合

| 审查项 | 裁决 |
|---|---|
| R4-01 单次执行合同 | PASS |
| R4-02 W-L-BL 三元组 | PASS |
| R4-03 证据绑定 | PASS（按申报） |
| R4-04 异常状态闭合 | PASS |
| 合同 v1 `9960bdf9…` | 同意冻结，完整哈希须留档 |
| R1 计量口径 | PASS |
| R2 机制披露 | PASS，B/C 仍 OPEN |
| B′→A′ 停机与授权路径 | PASS（按所引签字原文） |
| 候选身份 `f07e4b94…` | 一致（按申报） |
| S4 执行前检查 | **BLOCKED** |

三带 64.06% / 46.88% / 55.47% 保持原定位；G1 PASS / G2 FAIL / G3 FAIL / G4 FAIL 不变。偷取收益仍为 NOT_EVALUABLE。

## 2. 两项执行阻断

**P1-R5-01｜配额未知与冻结合同冲突**

R3、R4 明确规定配额未知即 STOP。现将其改为「由提交回执记载」属于事前检查后移，不能自行豁免。须取得可用配额证据，或由 Owner 明文批准承担配额未知风险并追加合同例外。

**P1-R5-02｜首次提交前提发生实质变化**

现已确认 @topprism 存在 v3、rating 1407、50-395-73 的现役 entry。此次不是账户首次参赛，而是候选首次官方评价兼现役替换。

原 A′ 授权未明确覆盖这一新增事实，须由 Owner 确认接受替换风险。`FIRST_OFFICIAL_EVALUATION` 限定为候选级，不得再表述为账户级首次提交。

## 3. 替换风险及执行合同

平台是否支持恢复旧 entry 尚未证实，按**不可保证回滚**处置。提交前归档 v3 身份、rating、战绩、时间、可取得的源码及哈希；无法恢复的部分明确标注。提交后分别记录旧 entry 的实际状态及新 entry ID，不假定旧评级继承或历史记录删除。

两项阻断解除后，允许按以下合同单次执行，无需重开机制审查：

```yaml
verdict: APPROVE_WITH_CONDITIONS
design_review: CLOSED
performance_acceptance: NOT_PASSED
submission_authorization: BLOCKED_PENDING_OWNER
max_submit_calls: 1
retry_authorized: false
retroactive_reclassification: FORBIDDEN
```

执行前复核 SHA、账户及去重；执行后只读核对 attempt/entry ID、受理状态、配额回执，评分未形成记 PENDING；任何失败均不得自行重试。

**最终结论：五轮技术审查收口，不追加实验，不消费 104–135。仅待配额例外与现役替换两项授权闭合，当前不得调用 submit。**

BROOD-PSTACK-R5-DONE