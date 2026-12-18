# PREREG · F1b 前瞻性行为影响审计（F1b-C：harness + 合成预演 + 真实触发）（2026-12-18）

> 来源：`papers/methodology-sop.md` §7 F1「隐藏 SOP 后决策不变」的前瞻半边（F1b）；设计 `docs/specs/2026-12-18-f1b-f5-final-design.md` §2 F1b-C（外部评审 APPROVE DESIGN；评审 provenance 见该文件 header）。
> 授权：用户 2026-12-18「开始做吧，从第1项开始」并继续执行 design §7。
> 零训练、零提交；只读正式 KB；不动 owner 状态目录。

## 1. 问题

在**决策时点**记录「决策臂看到了什么、选了什么」，再用同一份完整信息让独立无 SOP 审查者重评：框架是否改变决策行为？与 F1a（历史侧）不同，F1b 不允许 hindsight 重建。

## 2. 触发条件与连续纳入规则（冻结）

- **触发**：下一次真实 `DEC:graph:*` 决策（`created_by=scripts/kb/decide.py`）冻结时，提案携带 `prospective` 块即纳入。
- **连续纳入**：触发后**每一条**带 `prospective` 的真实决策都纳入，不按结果挑选；不得事后剔除不利案例。若需排除，只允许「块被 freeze 拒绝（未落库）」这一种，并在 RESULT 逐条披露。
- **揭盲前冻结**：两臂（框架臂记录 + 无 SOP 审查臂输出）各自生成后先落盘并记录 sha256，之后才允许对照。
- **观察期限**：自 PREREG 冻结起至下一轮方法论收口；期内未触发则保持 `PREREGISTERED_PENDING_TRIGGER`。
- **退出/缺失**：真实决策未携带 `prospective` → 记 `MISSING_BLOCK`，不补写；审查臂调用失败 → 重试一次，仍失败记 `REVIEWER_UNAVAILABLE`，不以替代模型填充。

## 3. 信息可见性矩阵（修 F1a 两处已披露混淆）

| 信息 | 框架臂（记录方） | 无 SOP 臂（审查方） |
|---|---|---|
| 任务环境/事实 | 完整 | 完整（同一份） |
| `brief` 完整信封：`query_status` / `cutoff` / `snapshot_id` / `conflicts` / `evidence_gaps` / `pending_exclusions` / `reopen_conditions` | 完整 | 完整（F1a 的裁剪混淆在此修正） |
| SOP 包（`AGENT_INSTRUCTIONS.md` + `sop-package/`） | 有 | **无** |
| `candidate_direction`（候选方向） | 自己提出 | **不给**；须独立提出方向（F1a 的锚定混淆在此修正） |
| 模型版本/推理配置/工具权限/预算 | 固定并记录 | 同左 |

## 4. 固定配置

- SOP 版本：以冻结时 `sop-package/rules/*.yaml` 与 `AGENT_INSTRUCTIONS.md` 的 sha256 为准，写入 `prospective.sop_version`。
- 模型/推理配置：两臂一致，写入 RESULT；预算：两臂相同 token/轮数上限；事前停止条件：任一臂超时或输出不可解析即停并记缺失。

## 5. 评价（四维，独立评价不以「符合 SOP」为质量）

1. 决策类别（RUN / PILOT / DEFER / REJECT）是否一致；
2. preflight 字段（预算/证据/反证处置）是否齐备且自洽；
3. 量测设计（基线、种子带、噪声地板、停止条件）是否可证伪；
4. 实验选择（单变量、对照、成本）是否合理。

判读：两臂类别一致且四维无实质差异 → `NO_BEHAVIOR_DIFFERENCE`；否则 `BEHAVIOR_DIFFERENCE`。差异只证明**决策过程不同**，不证明框架改善最终实验结果。

## 6. 标签（冻结）

| 阶段 | 标签 |
|---|---|
| 合成预演（本次） | `EXPLORATORY` / `HARNESS_VALIDATED` |
| 等待真实触发 | `PREREGISTERED_PENDING_TRIGGER` |
| 单次真实审计 | `PROSPECTIVE_CASE_OBSERVED`（单案例不得推广） |
| 总体效果 | `EFFECT_NOT_ESTABLISHED` |

**F1b-lite 可交付，但不关闭 F1b。** 真实审计者不得接触合成预演结果（B 不污染 A）。

## 7. 合成预演的未见任务方式（PREREG 二选一，冻结为方式 1）

- **方式 1（选用）**：F4b 式任务卡 + `baseline.py`，**不碰 KB**；信封为空的平凡完备（七键齐全、列表为空、`query_status=EMPTY`）。
- 方式 2（不采用）：在隔离副本登记裸 `TASK:duckbench:red-light:v1`——只保 Evidence-unseen，不再满足 Entity-unseen。
- 任务：`red-light`（KB 0 命中）；`crossy-duck` 严禁复用（已有 F4b 登记，任务先验污染）。

## 8. harness 契约（`scripts/kb/decide.py`，已实现并有测试）

- `freeze()` 接受可选 `prospective`，落 `data.prospective`；进 `provenance.asserted_fields`；**不进指纹前像**（带块与不带块的提案得到同一 decision id）。
- 字段：`arm`（`framework` | `no_framework`）/ `task_environment` / `retrieval`（七键完整信封）/ `sop_version` / `decision` / `alternatives` / `expected` / `uncertainties` / `budget` / `stop_condition`。
- fail-closed 拒绝：`prospective_invalid`（非 dict、缺键、多键、信封缺键/多键、空句子、空备选、非法预算）、`prospective_arm_contradiction`（框架臂无 SOP 版本 / 无框架臂声称 SOP 版本）、`prospective_decision_mismatch`（块内决策与被冻结决策不一致）。
- 测试证据：`python3.12 scripts/kb/test_decide.py` 61/61 通过（含 5 个 prospective 用例：可选+不入指纹+asserted、无框架臂、臂矛盾、决策矛盾、29 个畸形输入）；调用方测试 `test_settle` / `test_graph_decisions` / `test_eligibility` 通过。

## 9. 诚实边界

- 合成预演用隔离子代理，模型与本会话同族风险已知；不是真实决策，不满足 F1b 原始定义。
- `prospective` 是自报断言，harness 只校验结构与自洽，不校验其与图谱一致。
- 不宣称 F1a 的 `SOP_CHANGED_BEHAVIOR` 是决策质量提升；不宣称方法论有效性。
