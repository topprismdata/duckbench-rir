**BROOD-PSTACK-R4｜设计修订审查（DESIGN_REVISION_ONLY）**

**裁决：APPROVE_WITH_CONDITIONS**

S1–S6 主体设计符合 R3 要求，但仍有一项执行合同冲突、两项证据精度问题及一项异常状态缺口。本轮仅审查所提供的合同文本，未实际核验文件、CLI 或平台状态。

## 1. S1–S6 逐项复核

| 合同 | 裁决 | 必要修订 |
|---|---|---|
| S1 候选身份 | PASS | 确保实际提交字节与复核字节一致 |
| S2 证据身份 | AMEND | 修正胜负记法，冻结诊断文件哈希 |
| S3 授权来源 | AMEND | 补齐签字文件、停机证据及历轮裁决哈希 |
| S4 提交前检查 | PASS（设计） | 任一必要检查不可确认即 STOP |
| S5 单次执行 | AMEND | 消除与异常规则 (c) 的冲突 |
| S6 官方回执 | AMEND | 补充拒绝、未知及评分失败状态 |

**R4-01｜单次执行合同冲突（P1）**

S5「仅一次」与 (c)「允许再试一次」不一致。建议采用严格口径：一次授权仅允许一次 submit 调用；即使确认未受理且未扣配额，也不得自行重试，须另获明确授权。只读查询不计入提交次数。

**R4-02｜G4 记法修正（P2）**

冻结采用 W-L-BL 三元组，避免将 both-lose 混作普通负局。

| 区间 | W-L-BL | 胜率 |
|---|---|---:|
| 8–39 | 41-21-2 | 64.06% |
| 40–71 | 30-33-1 | 46.88% |
| 合并 | 71-54-3 | 55.47% |

合并胜率写 `71/128`，不得写 `71-128`。

**R4-03｜证据绑定（P2）**

S2/S3 补充诊断、ACCEPTANCE.md、B′ 实测停机记录、R1–R4 裁决的 SHA-256 清单。预注册文件哈希不能替代实际停机结果证据。R5 裁决另行追加归档，避免自引用。

**R4-04｜异常状态闭合（P2）**

受理与评分分轴记录，以下为内部合同枚举，不假定官方原生字段：

```yaml
acceptance_status: ACCEPTED | REJECTED | UNKNOWN
scoring_status: NOT_STARTED | PENDING | SCORED | FAILED
score: null
rank: null
retry_authorized: false
max_submit_calls: 1
```

UNKNOWN 一律停止写操作。排名不可得保留 null；PENDING 明确下一回查时间。其余 (a)(b)(d)–(g) 保留。

## 2. 冻结门表确认

以下五字段符合 R3，原样冻结：

```yaml
purpose: FIRST_OFFICIAL_EVALUATION
authorization_basis: OWNER_SIGNED_A_PRIME
performance_acceptance: NOT_PASSED
submission_authorization: PENDING_R5
retroactive_reclassification: FORBIDDEN
```

G1 PASS / G2 FAIL / G3 FAIL / G4 FAIL 不变。

## 3. R5 close-out 必须确认

- R4-01 至 R4-04 全部落实，冻结合同版本及哈希。
- R1–R4 条件逐项闭合，签字授权与 B′ 停机依据一致。
- 候选身份不变，三带及四门如实披露，B/C 机制仍为 OPEN。
- S4 明确为执行前强制检查，不得提前标记实测 PASS。
- 独立裁决是否授权单次提交，不得将 R4 设计认可自动升级为执行许可。

不要求新增模拟、调参或消费 104–135。

**R4 有条件批准修订设计，实际提交授权仍为 PENDING_R5。**

BROOD-PSTACK-R4-DONE