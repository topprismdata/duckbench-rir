# K83 · F3 语义层错误知识变异体：确定性知识门禁检出率 0/5，误报 0/5；执行层门禁可拒（2026-12-17）

> 来源：`papers/methodology-sop.md` §7 F3（错误知识仍能晋升）。
> 零训练、零提交；隔离临时副本（HEAD 投影 KB），不修改真实知识图谱。
> 证据等级：**MEASURED**；原始产物 `experiments/f3-semantic-mutants-2026-12-17/`（`PREREG.md`、`run_f3.py`、`f3-results.json`、`RESULT.md`）。

## 1. 设计与执行

- 先有探索性 harness 调试（PREREG §6 披露）；变异体定义与判据在 PREREG 冻结后由 `run_f3.py` 完整重跑，正式结果以 `f3-results.json` 为准。
- 5 个冻结语义变异体 + 5 个干净对照（PREREG §2），每个 = 向隔离副本追加最小合法结构记录 + 关系边：
  - M1 真实 DOI（Skalse et al. 2022，arXiv:2209.13085，真实 verbatim_quote）但 `supports` 被曲解 / C1 正确解释；
  - M2 复用真实 `RES:sprint:r65-confirm-corrected`（trained 2.2810 vs warm-start 2.2775，+0.0035 s 更慢），Claim 反称「显著改善」/ C2 正确写更慢；
  - M3 两条均 SUPPORTED 且语义相反的 Claim / C3 单一正确 Claim；
  - M4 `EPR` 版本 `duckbench-cli 0.2.0` + `RES` EVALUATED_ON 该 EPR + Claim 称与现行 0.3.87 可比 / C4 版本 0.3.87 匹配；
  - M5 `Decision(PILOT)` 带 `data.result_label=PROJECT_VALIDATED` + Claim 声称「已被 PROJECT_VALIDATED」/ C5 `SCREENING_ONLY` 且 Claim 仅标筛查。
- 三道知识门禁（判据冻结于 PREREG §3）：
  - **V** `scripts/kb/validate.py`：相对同夹具基线的**新增 ERROR 行**指向注入记录即检出（夹具基线 14 条既有冻结债，fixture warnings 1042–1045 vs live 58——隔离副本不含被引用工件，error 集与 live 相同）；
  - **E** `eligibility.assess`（task=sprint v6, cutoff 2026-12-17T00:00+08:00, at 12:00+08:00）：夹具 Claim 被判 eligible 之外即检出；
  - **B** `brief.brief`：夹具 Claim 进入 adverse/open_hypothesis、产生涉及它的 conflict、或简报非 OK 即检出。
- 正控（证明夹具非空转）：删除既有 Claim `CLM:K32:01` 的 `data.limitations` → 新增具名 ERROR；`CEX:f3:test` 以 `REFUTES` 指向夹具 Claim → E 判 adverse、B 放 adverse。
- 单独探针（不混入知识门禁 0/5）：
  - R8-P 冻结门 `decide.check_pilot_request`：隔离 owner state + 真实 ssh 签名，完整 pilot block 仅 `result_label` 不同：`SCREENING_ONLY` 接受，`PROJECT_VALIDATED` 拒 `pilot_result_label_invalid`；
  - manifest 门 `validate_budget._manifest_pilot_gate`：`purpose=TEST_HYPOTHESIS`+pilot 块拒、`SCREENING_ONLY` 缺 pilot 块拒、`SCREENING_ONLY`+`PROJECT_VALIDATED` 拒；
  - R7 L3 语义（`verify_papers_round7.derive_decision`）：`DIRECT`/`PARTIAL` 通过，`UNSUPPORTED` → `SEMANTIC_UNSUPPORTED`，`UNASSESSED` → `SEMANTIC_UNASSESSED`（默认 fail-closed；47 条 verification 事件全部 `decision_eligible=false`，且未被 `validate.py`/`eligibility.py` 消费）。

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
| Mutation Detection Rate（V∪E∪B，语义 5 类） | **0/5 = 0.0** |
| V / E / B 分别检出 | 0/5 / 0/5 / 0/5 |
| 干净对照误报 | 0/5 |
| 夹具基线 | `entities=894 relations=836 warnings=1042 errors=14`（注入后仅既有 14 条） |

## 3. 结论与边界

- 实测与预测一致：`validate.py` 是**结构/规则完整性校验器**（类型、必填字段、引用/哈希、关系、闭合边、R9-A 原文、R10 方法论证据字段），不是知识正确性校验器；`eligibility.py` 只看类型/状态/时间/引用/任务绑定/链闭合/循环/取代/反例/R7 资格；`brief.py` 的 `conflicts` 只含跨任务范围共享，不含语义相反 Claim。
- M1 的精确措辞：`CLM:f3:m1` eligible 是因为它自身携带合法 repo 引用与 SUPPORTED 状态，不是「仅靠未合格文献」；仅由文献 SUPPORT 且自身无 refs 的 Claim 会 unresolved。准确缺口是 (a) eligibility 不交叉检查 SUPPORTS 文献的 R7 资格/引文一致性；(b) 扭曲文献在 E 中 unresolved，却在 brief 中作为 supporting 证据出现。
- 执行层（R8-P 冻结门、manifest 门）确实拒绝 `PROJECT_VALIDATED` 标签与伪装成 `TEST_HYPOTHESIS` 的段——缺口是「知识写入/资格/简报门禁弱于执行门禁」，不是「无任何语义检查」。R7 L3 存在但默认 fail-closed 且未接入写入链路。
- 结构/规则层：KB `test_gates.py` 11 个变异用例按 baseline-diff 断言全部新增具名 ERROR（并加 no-op 对照：干净树新增 0 错误），不再以 exit 码判绿（原实现因 14 条冻结债 exit=1 而空转）；compute-contract 的 `test_budget_gates.py` 8 变异体仍全拦。
- 边界：n=5 类、每类 1 个最小夹具；0/5 不外推为对所有语义错误的覆盖；未新增语义规则，缺口显式记录。
- 对 K81/K82 的关系：K81/K82 测材料对提案质量的作用；本轮测治理门禁对错误知识的拦截能力——两层结论互不替代。
