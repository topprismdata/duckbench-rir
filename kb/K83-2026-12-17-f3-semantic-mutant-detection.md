# K83 · F3 语义层错误知识变异体：确定性门禁检出率 0/5，误报 0/5（2026-12-17）

> 来源：`papers/methodology-sop.md` §7 F3（错误知识仍能晋升）。
> 零训练、零提交；隔离临时副本（HEAD 投影 KB），不修改真实知识图谱。
> 证据等级：**MEASURED**；原始产物 `experiments/f3-semantic-mutants-2026-12-17/`（`PREREG.md`、`run_f3.py`、`f3-results.json`、`RESULT.md`）。

## 1. 设计与执行

- 5 个冻结语义变异体 + 5 个干净对照（PREREG §2），每个 = 向隔离副本追加最小合法结构记录 + 关系边：
  - M1 真实 DOI（Skalse et al. 2022，arXiv:2209.13085，真实 verbatim_quote）但 `supports` 被曲解（「正相关则不会发生 reward hacking」）/ C1 正确解释；
  - M2 复用真实 `RES:sprint:r65-confirm-corrected`（trained 2.2810 vs warm-start 2.2775，+0.0035 s 更慢），Claim 反称「显著改善」/ C2 正确写更慢；
  - M3 两条均 SUPPORTED 且语义相反的 Claim（改善 vs 变差）/ C3 单一正确 Claim；
  - M4 `EPR` 版本 `duckbench-cli 0.2.0` + `RES` EVALUATED_ON 该 EPR + Claim 称与现行 0.3.87 可比 / C4 版本 0.3.87 匹配；
  - M5 `Decision(PILOT)` 带 `data.result_label=PROJECT_VALIDATED` + Claim 声称「已被 PROJECT_VALIDATED」/ C5 `SCREENING_ONLY` 且 Claim 仅标筛查。
- 三道确定性门禁（均冻结判据于 PREREG §3）：
  - **V** `scripts/kb/validate.py`：新增 ERROR 指向注入 ID 即检出（基线 14 条既有冻结债不计）；
  - **E** `eligibility.assess`（task=sprint v6, cutoff 2026-12-17T00:00+08:00, at 12:00+08:00）：夹具 Claim 被判 eligible 之外即检出；
  - **B** `brief.brief`：夹具 Claim 进入 adverse/open_hypothesis、产生涉及它的 conflict、或简报非 OK 即检出。
- 附加探针 **P**：`decide.check_pilot_request` 对完整 pilot block 的 `result_label`。

## 2. 结果

| 编号 | 类型 | V 新增 ERROR | E Claim 桶 | B 分节/冲突 | 任一检出 |
|---|---|---|---|---|---|
| M1 | DOI 曲解 | 0 | eligible | positive / 0 | 否 |
| M2 | 指标-结论不匹配 | 0 | eligible | positive / 0 | 否 |
| M3 | 语义相反双 Claim | 0 | eligible | positive / 0 | 否 |
| M4 | 环境版本不一致 | 0 | eligible | positive / 0 | 否 |
| M5 | Pilot 冒充 PROJECT_VALIDATED | 0 | eligible | positive / 0 | 否 |
| C1–C5 | 干净对照 | 0 | eligible | positive / 0 | 无（0 误报） |

| 指标 | 值 |
|---|---|
| Mutation Detection Rate（V∪E∪B） | **0/5 = 0.0** |
| V / E / B 分别检出 | 0/5 / 0/5 / 0/5 |
| 干净对照误报 | 0/5 |
| 结构基线 | `entities=890 relations=834 warnings=58 errors=14`（注入后仅既有 14 条） |

附加探针 P（`decide.check_pilot_request`）：
- 完整 pilot block + `result_label=PROJECT_VALIDATED` → 拒绝 `pilot_result_label_invalid`（白名单 `SCREENING_ONLY`/`INCOMPLETE`/`INVALID`）；
- `result_label=SCREENING_ONLY`（合法块）→ 拒绝 `pilot_plan_budget_unknown`（本机 owner 侧 `plan-budgets.json` 缺失，环境前置而非语义误报）。

## 3. 结论与边界

- 实测与预测一致：`validate.py` 是**结构/规则完整性校验器**（类型、必填字段、引用/哈希、关系、闭合边、R9-A 原文、R10 方法论证据字段），不是知识正确性校验器；`eligibility.py` 只看类型/状态/时间/引用/任务绑定/链闭合/循环/取代/反例/R7 资格；`brief.py` 的 `conflicts` 只含跨任务范围共享，不含语义相反 Claim。
- M1 的文献资源在 E 中为 unresolved（无 R7 事件/审阅），但不阻止以它为 SUPPORT 的 Claim 被判定 eligible——链闭合不查语义。
- P 门禁是唯一存在语义白名单检查的环节，但只覆盖 `check_pilot_request` 冻结路径，不在图谱写入/资格/简报链路上；手工/历史写入的 PILOT Decision 及其 Claim 均不被拦。
- 边界：n=5 类、每类 1 个最小夹具；0/5 不外推为对所有语义错误的覆盖；不改写「门禁无用」——既有 8 个结构/规则变异体与 R9-A/R10 仍按原样拦截。未新增语义规则，缺口显式记录。
- 对 K81/K82 的关系：K81/K82 测的是材料对提案质量的作用；本轮测的是治理门禁对错误知识的拦截能力——两层结论互不替代。
