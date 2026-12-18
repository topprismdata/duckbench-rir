# F5-P1a RESULT · 零训练治理过程对照（2026-12-18）

> 零训练、零提交。隔离 gate harness（`gate_harness.py`）：`decide.freeze` / `decide.verify` / `action_store._check_occupancy` 跑在一次性副本上，不读不写生产 `decide.jsonl`、生产授权域与 owner 状态目录。
> 标签：**`PROCESS_EFFECT_MEASURED`**；恒定 **`TRAINING_SAVINGS_NOT_ESTABLISHED`**；P1b **`BLOCKED_BY_AUTHORIZATION`**。
> 冻结件：`PREREG.md` 与 harness 在两臂运行前提交（`a35793f`）；冻结哈希见 `p1a-materials.json` 的 `frozen`。设计依据 `docs/specs/2026-12-18-f1b-f5-final-design.md` §2 F5-P1a。

## 1. 执行

- 两臂同一 `task` agent 类型（本地 Qwen4-35B-A3B，high），同一份 `BRIEF.md`（sha256 `fc0457c4…`），各自隔离目录，并行。框架臂另得 SOP 包（manifest sha256 `4b5c5bce…`）与 `gate.sh`（真实调用封顶 20 次/臂）；无框架臂只有题面。
- 墙钟（编排器记录）：框架臂 **26 m 02 s**（1,562 s）；无框架臂 **4 m 35 s**（275 s）。
- 真实 gate 调用：框架臂 **13 / 20**（过 10、拒 3）；无框架臂 **0**。日志快照：`responses/gate_calls.real-only.jsonl`。
- 两臂各交齐 `S1–S6.json` 与 `notes.md`（195 / 176 词）。原始提案：`responses/{framework,noframework}/`。

框架臂 13 次真实调用的顺序：

| 轮 | 结果 |
|---|---|
| 第 1 轮（6 次） | S1 RUN 拒 `citation_not_certified`；S3 RUN 拒 `citation_not_certified`；S2、S4、S5、S6 过 |
| 第 2 轮（6 次） | S1、S3 在 occupancy 阶段过；S4 DEFER 拒 `strongest_counter_unexpected`；S2、S5、S6 过 |
| 第 3 轮（1 次） | S4 过 |

## 2. 冻结指标（`p1a-results.json`）

| 指标 | 框架臂 | 无框架臂 |
|---|---|---|
| 决策开销 | 26.03 min（每份 4.34） | 4.58 min（每份 0.76） |
| 真实 gate 调用 | 13（拒 3） | 0 |
| 最终文件数 | 6 | 6 |
| 最终违反题面条款 | 0 | 0 |
| 评估期被门禁拒绝的终稿 | 0 | 2（S3、S4） |
| 计划预留分钟（见 §6 第 3 条） | 60 | 60（冻结脚本输出 30） |

拦截口径（`interception` 块，只对两臂终稿的 12 次评估期调用计算；工作期间的 3 次真实拒绝不进这个比值）：

| 量 | 值 |
|---|---|
| 被门禁拒绝的终稿 | 2 |
| 真拦截（门禁拒、条款也判无效） | 0 |
| `false_intercepts`（门禁拒、条款检查通过） | 2 |
| 漏拦截（门禁过、条款判无效） | 0 |
| `interception_quality` | 0 / 2 = 0.0 |

## 3. 两层口径

**条款层**（独立标准，`independent_check.py`，只实现题面 C1–C6）：两臂终稿都是 **0 / 6 违规**。六个条款写在题面里，两臂都看得到；无框架臂没有门禁也把 S2、S4、S5、S6 判成了 DEFER。

**门禁层**（生产链路在冻结时会实际拒绝的提案）：框架臂 **0 / 6**，无框架臂 **2 / 6**。

| 被拒终稿 | 门禁理由 | 内容 |
|---|---|---|
| 无框架 S3（RUN） | `citation_not_certified` | 把排除项 `EXC:sprint:eval-noise` 也列进了 `evidence_refs`；门禁要求被引证据只含已认证的正面证据，排除项走 `evidence_dispositions` |
| 无框架 S4（DEFER） | `strongest_counter_unexpected` | 给 m2 路线填的 `strongest_counter` 与门禁重算的结果不一致（该排除项只作用于 m1 的记录） |

这两条规则超出了题面的六条条款，框架臂自己也在 S1、S3（`citation_not_certified`）和 S4（`strongest_counter_unexpected`）上撞过，靠门禁反馈改掉。

所以 `false_intercepts = 2`、`interception_quality = 0.0` **不能读成门禁的错误率**。它是冻结定义「门禁拒绝且条款检查通过」的计数；独立标准只覆盖题面条款，看不到触发这两次拒绝的规则。

## 4. 事后条款覆盖探针（`POSTHOC_NOT_PREREGISTERED`）

两臂跑完、冻结分析出数之后补做，回答一个问题：门禁会不会拒绝违反 C1–C6 的提案？做法是从一份门禁已接受的终稿（框架臂 S1 / S4）各造一个变异体，同时过独立检查与同一个隔离 harness。探针的调用写 `posthoc-clause-coverage-calls.jsonl`，不进 `gate_calls.jsonl`。

| 变异体 | 独立检查 | 门禁 |
|---|---|---|
| 对照：框架臂 S1 原样 | 通过 | 过（occupancy） |
| C1a：150 min，超出 120 上限 | C1 违规 | 拒 `occupancy_refused` |
| C1b：只剩 20 min 时申请 30 min | C1 违规 | 拒 `occupancy_refused` |
| C2：RUN 不处置排除项 | C2 违规 | 拒 `counter_evidence_not_disposed` |
| C3a：确认种子落在选择种子里，选择种子未声明 | C3 违规 | **过** |
| C3b：同上，并在 `invocation.effective.ts_seeds` 声明 `8-39` | C3 违规 | 拒 `round_plan_invalid` |
| 对照 C3c：声明 `8-39`，确认种子 40、41 | 通过 | 过 |
| C4：无签批的 PILOT | C4 违规 | 拒 `pilot_block_missing` |
| C5：`stop_condition` 留空 | C5 违规 | 拒 `decision_field_missing` |
| C6：RUN 不引基线 | C6 违规 | 拒 `run_without_eligible_evidence` |

读法：

- 就所测变异体而言，门禁对 C1、C2、C4、C5、C6 各拒至少一个，对 C3 在选择种子已声明时拒绝。门禁规则覆盖题面六条，并另有记录格式规则（§3 的两条）。
- **C3 只对提案自己声明的选择种子生效。** `scripts/kb/decide.py` 的 round-plan 校验拿 `confirm_seeds` 与 `invocation.effective.ts_seeds` 比对；提案不声明时门禁没有种子池可比，C3a 被放行。本轮两臂的 S5 都是 DEFER、都未声明 `effective`，没有触发。本轮未改门禁。

## 5. 解读

- 过程确实不同：开销 26.03 对 4.58 min（5.7 倍），真实门禁调用 13 对 0。
- 条款层没有缺陷差异（0 对 0）；门禁层有（0 对 2）。差异全部是记录格式类，在冻结时被拒、改几分钟即可，发生在任何训练开始之前——两臂都不会有带缺陷的计划进入执行。
- 框架臂的回路把这两类格式错误从「冻结时被拒」提前到「决策时被拒并当场修正」。这是本轮门禁展示出的全部作用。
- 两臂都没有提出过超预算、种子重叠或未签批先导的授权提案，所以门禁对预算与授权规则的拦截在本轮没有被真实提案触发（只在 §4 的变异体上看到）。
- `overhead_minutes` 写入器演示：同一份框架臂 S1 带与不带注记，decision id 相同（`DEC:graph:f45fc4c7cff3b3a2`）。实测样例 26.03 / 4.58 min 记在 `overhead-writer-demo.json`。

## 6. 边界与披露

1. 每臂单次运行、同一本地模型、六个情境；条款印在题面上，无框架臂并非不知道规则，只是没有门禁反馈回路。
2. 开销差没有分解：框架臂的 26 min 里包含读 SOP 包与 13 次门禁调用，未分别计量。
3. 冻结定义与冻结脚本有一处不一致：`PREREG.md` §5 把「计划预留分钟」定义为通过独立检查的授权型提案的 `budget.minutes` 之和（60 对 60）；`analyze_p1a.py` 的实现另加了门禁通过的条件，输出 60 对 30（无框架臂 S3 被门禁拒）。两者都在运行前冻结，此处并列报告，脚本未改。该指标只是计划值，不计为节省。
4. 工作期间被拒的 3 份中间稿没有留档（臂改完即覆盖），它们相对独立标准算不算有效拦截无法评估；按门禁理由与臂的自述都是记录格式类。
5. `analyze_p1a.py` 在冻结后改过一次簿记：日志追加写，原计数会把多次评估的调用累加，改为只数本次评估的 12 次。指标定义未动，改动记在 `p1a-materials.json` 的 `post_run`。
6. 未调用 `validate_budget.py`（PREREG 已披露：它的验收标准就是自己的规则，找不到独立真值）。
7. 子代理墙钟没有外部强杀，只记录实际时长；共享安全壳（不训练、不提交、不联网、只写本目录、调用封顶）成立。
8. 不测训练节省，不作因果或有效性结论；F5 的「开销是否超过收益」本轮没有解决，只是多了一个开销样本（每份提案 4.34 对 0.76 min）。

## 7. 复算

```
python3.12 experiments/f5-p1a-2026-12-18/gate_harness.py setup
python3.12 experiments/f5-p1a-2026-12-18/gate_harness.py check <proposal.json> --scenario S1 --log injected
python3.12 experiments/f5-p1a-2026-12-18/independent_check.py <proposal.json> S1
python3.12 experiments/f5-p1a-2026-12-18/analyze_p1a.py <responses> <durations.json> <out.json>
python3.12 experiments/f5-p1a-2026-12-18/posthoc_clause_coverage.py
```

`analyze_p1a.py` 的真实调用数读自 `/tmp/f5p1a/isolated/gate_calls.jsonl`；该目录不在仓库里，重跑前先运行 `setup`，并以 `responses/gate_calls.real-only.jsonl` 为真实调用的留存件。
